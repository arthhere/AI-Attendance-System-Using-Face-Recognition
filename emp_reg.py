from tkinter import *
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk, ImageDraw, ImageOps
import cv2
import numpy as np
import pymysql
import sys
import subprocess
import os
import bcrypt
import json
import face_recognition
import time

root = Tk()
root.title("AI Smart Attendance System - Biometric Employee Registration")
root.state("zoomed")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

os.makedirs("assets/employees", exist_ok=True)

captured_image_path = None
captured_face_encoding = None

# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_db_connection():
    try:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="",  # <-- Update your MySQL password here
            database="ai_smart_attendance_system",
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn
    except Exception as e:
        print(f"Database Connection Error: {e}")
        return None

# ============================================================
# NAVIGATION & CAMERA CLEANUP
# ============================================================

def open_ep():
    if cap.isOpened():
        cap.release()
    cv2.destroyAllWindows()
    root.destroy()
    subprocess.Popen([sys.executable, "Emp_login.py"])

def on_closing():
    if cap.isOpened():
        cap.release()
    cv2.destroyAllWindows()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

# ============================================================
# BACKGROUND & OVERLAY
# ============================================================

bg_path = r"C:\Users\arthc\Pictures\attendance.jpg"

try:
    raw_img = Image.open(bg_path).convert("RGBA")
    raw_img = raw_img.resize((screen_width, screen_height))
except Exception:
    raw_img = Image.new("RGBA", (screen_width, screen_height), (11, 14, 20, 255))

tint = Image.new("RGBA", (screen_width, screen_height), (7, 10, 16, 210))
draw = ImageDraw.Draw(tint)

nav_h = 75
draw.rounded_rectangle((30, 20, screen_width - 30, nav_h + 20), radius=16, fill=(18, 24, 38, 175))

final_bg = Image.alpha_composite(raw_img, tint)
Display_Bg = ImageTk.PhotoImage(final_bg)

canvas = Canvas(root, width=screen_width, height=screen_height, highlightthickness=0, bd=0)
canvas.pack(fill=BOTH, expand=True)
canvas.create_image(0, 0, image=Display_Bg, anchor="nw")

# ============================================================
# TOP NAVBAR
# ============================================================

canvas.create_text(
    60, 58,
    text="⬡",
    font=("Segoe UI", 24, "bold"),
    fill="#00F0FF",
    anchor="w"
)

canvas.create_text(
    95, 58,
    text="AI SMART ATTENDANCE SYSTEM USING FACE RECOGNITION",
    font=("Segoe UI", 16, "bold"),
    fill="#FFFFFF",
    anchor="w"
)

clock_text_id = canvas.create_text(
    screen_width - 250, 58,
    text="",
    font=("Consolas", 12, "bold"),
    fill="#00F0FF",
    anchor="e"
)

def update_clock():
    current_time = time.strftime("%I:%M:%S %p  •  %d %b %Y")
    canvas.itemconfig(clock_text_id, text=current_time)
    root.after(1000, update_clock)

update_clock()

back_btn = Button(
    root,
    text="← RETURN TO LOGIN",
    font=("Consolas", 9, "bold"),
    bg="#111622",
    fg="#94A3B8",
    activebackground="#00F0FF",
    activeforeground="#0B0E14",
    bd=0,
    highlightthickness=1,
    highlightbackground="#1E293B",
    padx=14,
    pady=6,
    cursor="hand2",
    command=open_ep
)
back_btn.place(x=screen_width - 220, y=43)

def on_back_enter(e):
    back_btn.config(bg="#00F0FF", fg="#0B0E14", highlightbackground="#00F0FF")
def on_back_leave(e):
    back_btn.config(bg="#111622", fg="#94A3B8", highlightbackground="#1E293B")

back_btn.bind("<Enter>", on_back_enter)
back_btn.bind("<Leave>", on_back_leave)

# ============================================================
# MAIN CARD CONTAINER
# ============================================================

card_w = 1040
card_h = 560
card_x = (screen_width - card_w) // 2
card_y = int(screen_height * 0.17)

main_card = Frame(
    root,
    bg="#111622",
    highlightthickness=1,
    highlightbackground="#1E293B"
)
main_card.place(x=card_x, y=card_y, width=card_w, height=card_h)

lbl_badge = Label(
    main_card,
    text="NEW REGISTRATION",
    font=("Consolas", 9, "bold"),
    bg="#1E293B",
    fg="#00F0FF",
    padx=8,
    pady=3
)
lbl_badge.place(x=35, y=20)

lbl_title = Label(
    main_card,
    text="Employee Enrollment",
    font=("Segoe UI", 18, "bold"),
    fg="#FFFFFF",
    bg="#111622"
)
lbl_title.place(x=35, y=50)

# ============================================================
# FORM INPUT FIELDS
# ============================================================

form_frame = Frame(main_card, bg="#111622")
form_frame.place(x=35, y=90, width=640, height=435)

def create_input_field(parent, label_text, default_placeholder, x, y, width=285, is_password=False):
    lbl = Label(parent, text=label_text, font=("Consolas", 8, "bold"), fg="#94A3B8", bg="#111622")
    lbl.place(x=x, y=y)

    container = Frame(parent, bg="#1E293B", padx=1, pady=1)
    container.place(x=x, y=y + 17, width=width, height=34)

    entry = Entry(container, font=("Segoe UI", 10), bg="#0B0E14", fg="#64748B", bd=0, insertbackground="#00F0FF")
    entry.pack(fill=BOTH, expand=True, padx=8, pady=2)
    entry.insert(0, default_placeholder)

    def on_in(e):
        container.config(bg="#00F0FF")
        if entry.get() == default_placeholder:
            entry.delete(0, END)
            entry.config(fg="#FFFFFF")
            if is_password:
                entry.config(show="*")

    def on_out(e):
        container.config(bg="#1E293B")
        if entry.get().strip() == "":
            if is_password:
                entry.config(show="")
            entry.insert(0, default_placeholder)
            entry.config(fg="#64748B")

    entry.bind("<FocusIn>", on_in)
    entry.bind("<FocusOut>", on_out)
    return entry

# Column 1
name_entry = create_input_field(form_frame, "EMPLOYEE FULL NAME", "e.g. John Doe", 0, 0)
emp_id_entry = create_input_field(form_frame, "EMPLOYEE ID", "e.g. 101", 0, 62)
password_entry = create_input_field(form_frame, "PORTAL PASSWORD", "Enter secure password", 0, 124, is_password=True)

# Department Dropdown
lbl_dept = Label(form_frame, text="DEPARTMENT", font=("Consolas", 8, "bold"), fg="#94A3B8", bg="#111622")
lbl_dept.place(x=0, y=186)

dept_container = Frame(form_frame, bg="#1E293B", padx=1, pady=1)
dept_container.place(x=0, y=203, width=285, height=34)

style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Dark.TCombobox",
    fieldbackground="#0B0E14",
    background="#1E293B",
    foreground="#FFFFFF",
    darkcolor="#0B0E14",
    lightcolor="#1E293B",
    arrowcolor="#00F0FF",
    bordercolor="#1E293B"
)
style.map(
    "Dark.TCombobox",
    fieldbackground=[("readonly", "#0B0E14")],
    foreground=[("readonly", "#FFFFFF")]
)

DEPARTMENTS_LIST = [
    "COMPUTER SCIENCE",
    "AIML",
    "DATA ANALYTICS",
    "CYBER SECURITY"
]

dept_combobox = ttk.Combobox(
    dept_container,
    values=DEPARTMENTS_LIST,
    state="readonly",
    style="Dark.TCombobox",
    font=("Segoe UI", 10)
)
dept_combobox.set("Select Department")
dept_combobox.pack(fill=BOTH, expand=True, padx=1, pady=1)

root.option_add("*TCombobox*Listbox.background", "#0B0E14")
root.option_add("*TCombobox*Listbox.foreground", "#FFFFFF")
root.option_add("*TCombobox*Listbox.selectBackground", "#00F0FF")
root.option_add("*TCombobox*Listbox.selectForeground", "#0B0E14")
root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 9))

email_entry = create_input_field(form_frame, "OFFICIAL EMAIL ID", "e.g. john.doe@company.com", 0, 248)

# Column 2
dob_entry = create_input_field(form_frame, "DATE OF BIRTH", "YYYY-MM-DD", 320, 0)
phone_entry = create_input_field(form_frame, "CONTACT NUMBER", "e.g. +91 9876543210", 320, 62)
blood_entry = create_input_field(form_frame, "BLOOD GROUP", "e.g. O+ / B+", 320, 124)
address_entry = create_input_field(form_frame, "RESIDENTIAL ADDRESS", "City, State", 320, 186)

# ============================================================
# CAMERA HUD & BIOMETRIC CAPTURE (WITH UPLOAD OPTION)
# ============================================================

cam_frame = Frame(
    main_card,
    bg="#0D1B2A",
    highlightthickness=1,
    highlightbackground="#00F0FF"
)
cam_frame.place(x=710, y=55, width=290, height=470)

lbl_cam_title = Label(
    cam_frame,
    text="FACIAL EMBEDDER",
    font=("Consolas", 10, "bold"),
    fg="#00F0FF",
    bg="#0D1B2A"
)
lbl_cam_title.pack(pady=(14, 4))

camera_label = Label(cam_frame, bd=0, bg="#000000")
camera_label.pack(pady=2)

photo_status = Label(
    cam_frame,
    text="● Awaiting Biometric Data",
    font=("Consolas", 8, "bold"),
    fg="#F59E0B",
    bg="#0D1B2A"
)
photo_status.pack(pady=(4, 2))

cap = cv2.VideoCapture(0)

def show_camera():
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_resized = cv2.resize(frame_rgb, (200, 180))
            img_camera = Image.fromarray(frame_resized)
            img_tk = ImageTk.PhotoImage(image=img_camera)
            camera_label.img_tk = img_tk
            camera_label.config(image=img_tk)
    camera_label.after(15, show_camera)

def click_photo():
    global captured_image_path, captured_face_encoding

    if not cap.isOpened():
        messagebox.showerror("Hardware Error", "Camera device is not accessible.")
        return

    ret, frame = cap.read()
    if not ret:
        messagebox.showerror("Capture Error", "Failed to grab video frame.")
        return

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    gray = cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2GRAY)

    brightness = np.mean(gray)
    if brightness < 30:
        photo_status.config(text="❌ Too Dark / Low Light!", fg="#EF4444")
        messagebox.showerror("Lighting Error", "Frame is under-exposed or too dark.\nPlease position under adequate lighting.")
        return

    encodings = face_recognition.face_encodings(rgb_frame)
    face_locations = face_recognition.face_locations(rgb_frame)

    if len(encodings) == 0:
        photo_status.config(text="❌ No Face Detected!", fg="#EF4444")
        messagebox.showerror("Biometric Error", "No facial landmark detected.\nPlease face the camera directly.")
        return
    elif len(encodings) > 1:
        photo_status.config(text="❌ Multiple Faces Detected!", fg="#EF4444")
        messagebox.showerror("Biometric Error", "Multiple faces detected in frame.\nOnly one employee must be enrolled at a time.")
        return

    top, right, bottom, left = face_locations[0]
    face_roi = gray[top:bottom, left:right]
    blur_score = cv2.Laplacian(face_roi, cv2.CV_64F).var()

    if blur_score < 25.0:
        photo_status.config(text="❌ Blurry Frame Detected!", fg="#EF4444")
        messagebox.showerror("Focus Error", "Facial region is blurry or out of focus.\nPlease remain still during capture.")
        return

    temp_id = emp_id_entry.get().strip()
    if not temp_id or temp_id == "e.g. 101":
        temp_id = f"temp_{int(time.time())}"

    temp_path = f"assets/employees/{temp_id}.jpg"
    cv2.imwrite(temp_path, frame)

    captured_image_path = temp_path
    captured_face_encoding = json.dumps(encodings[0].tolist())

    photo_status.config(text="✅ Live Face Vector Captured", fg="#10B981")
    messagebox.showinfo("Biometrics Verified", "Live facial embedding vector successfully encoded.")

def upload_passport_photo():
    global captured_image_path, captured_face_encoding

    file_path = filedialog.askopenfilename(
        title="Select Passport Size Photo",
        filetypes=[("Image Files", "*.jpg *.jpeg *.JPG *.JPEG *.png *.PNG")]
    )
    if not file_path:
        return

    try:
        pil_img = Image.open(file_path)
        pil_img = ImageOps.exif_transpose(pil_img)
        pil_img = pil_img.resize((300, 350))

        temp_id = emp_id_entry.get().strip()
        if not temp_id or temp_id == "e.g. 101":
            temp_id = f"temp_{int(time.time())}"

        save_path = f"assets/employees/{temp_id}.jpg"
        pil_img.save(save_path)

        img_cv = cv2.imread(save_path)
        rgb_frame = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(rgb_frame)

        if len(encodings) == 0:
            photo_status.config(text="❌ No Face in Uploaded Image!", fg="#EF4444")
            messagebox.showerror("Biometric Error", "No face detected in the selected image. Please upload a clear passport photo.")
            return
        elif len(encodings) > 1:
            photo_status.config(text="❌ Multiple Faces in Upload!", fg="#EF4444")
            messagebox.showerror("Biometric Error", "Multiple faces detected. Please upload an image with a single person.")
            return

        captured_image_path = save_path
        captured_face_encoding = json.dumps(encodings[0].tolist())

        # Update preview on camera label
        img_resized = pil_img.resize((200, 180))
        img_tk = ImageTk.PhotoImage(image=img_resized)
        camera_label.img_tk = img_tk
        camera_label.config(image=img_tk)

        photo_status.config(text="✅ Uploaded Photo Encoded", fg="#10B981")
        messagebox.showinfo("Success", "Passport photo uploaded, corrected & face vector extracted!")

    except Exception as err:
        messagebox.showerror("Error", f"Failed to process image: {err}")

capture_btn = Button(
    cam_frame,
    text="📸 CAPTURE LIVE BIOMETRIC",
    font=("Segoe UI", 9, "bold"),
    bg="#00F0FF",
    fg="#0B0E14",
    activebackground="#FFFFFF",
    activeforeground="#0B0E14",
    bd=0,
    cursor="hand2",
    pady=6,
    command=click_photo
)
capture_btn.pack(fill="x", padx=15, pady=(4, 2))

upload_btn = Button(
    cam_frame,
    text="📁 UPLOAD PASSPORT PHOTO",
    font=("Segoe UI", 9, "bold"),
    bg="#1E293B",
    fg="#00F0FF",
    activebackground="#00F0FF",
    activeforeground="#0B0E14",
    bd=0,
    cursor="hand2",
    pady=6,
    command=upload_passport_photo
)
upload_btn.pack(fill="x", padx=15, pady=(2, 6))

# ============================================================
# RESET FIELDS
# ============================================================

def clear_fields():
    global captured_image_path, captured_face_encoding

    fields = [
        (name_entry, "e.g. John Doe", False),
        (emp_id_entry, "e.g. 101", False),
        (password_entry, "Enter secure password", True),
        (email_entry, "e.g. john.doe@company.com", False),
        (dob_entry, "YYYY-MM-DD", False),
        (phone_entry, "e.g. +91 9876543210", False),
        (blood_entry, "e.g. O+ / B+", False),
        (address_entry, "City, State", False)
    ]

    for entry, placeholder, is_pwd in fields:
        entry.delete(0, END)
        if is_pwd:
            entry.config(show="")
        entry.insert(0, placeholder)
        entry.config(fg="#64748B")

    dept_combobox.set("Select Department")
    captured_image_path = None
    captured_face_encoding = None
    photo_status.config(text="● Awaiting Biometric Data", fg="#F59E0B")

# ============================================================
# REGISTRATION LOGIC WITH BCRYPT & MYSQL
# ============================================================

def register_employee():
    global captured_image_path, captured_face_encoding

    def get_val(entry, placeholder):
        val = entry.get().strip()
        return "" if val == placeholder else val

    name = get_val(name_entry, "e.g. John Doe")
    emp_id = get_val(emp_id_entry, "e.g. 101")
    raw_pwd = get_val(password_entry, "Enter secure password")
    dept = dept_combobox.get().strip()
    email = get_val(email_entry, "e.g. john.doe@company.com")
    dob = get_val(dob_entry, "YYYY-MM-DD")
    phone = get_val(phone_entry, "e.g. +91 9876543210")
    blood = get_val(blood_entry, "e.g. O+ / B+")
    addr = get_val(address_entry, "City, State")

    if not emp_id:
        messagebox.showerror("Input Validation", "Employee ID is required.")
        return

    if not name or not raw_pwd or not email:
        messagebox.showerror("Input Validation", "Name, Password, and Official Email fields are required.")
        return

    if dept == "Select Department" or not dept:
        messagebox.showerror("Input Validation", "Please select a valid Department from the dropdown.")
        return

    if not captured_image_path or not captured_face_encoding:
        messagebox.showerror("Biometric Required", "Please capture facial biometric or upload a passport photo prior to submission.")
        return

    salt = bcrypt.gensalt()
    hashed_pwd = bcrypt.hashpw(raw_pwd.encode('utf-8'), salt).decode('utf-8')

    conn = get_db_connection()
    if not conn:
        messagebox.showerror("Database Error", "Failed to connect to the MySQL database server.")
        return

    try:
        with conn.cursor() as cursor:
            query = """
                INSERT INTO employees (
                    emp_id, password, emp_name, department, email_id, 
                    dob, phone_no, blood_group, address, photo_path, face_encoding
                ) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            values = (emp_id, hashed_pwd, name, dept, email,
                      dob if dob else None, phone, blood, addr,
                      captured_image_path, captured_face_encoding)

            cursor.execute(query, values)
            conn.commit()

            permanent_photo_path = f"assets/employees/{emp_id}.jpg"
            if os.path.exists(captured_image_path) and captured_image_path != permanent_photo_path:
                if os.path.exists(permanent_photo_path):
                    os.remove(permanent_photo_path)
                os.rename(captured_image_path, permanent_photo_path)

                cursor.execute("UPDATE employees SET photo_path = %s WHERE emp_id = %s", (permanent_photo_path, emp_id))
                conn.commit()

            messagebox.showinfo("Enrollment Success", f"Employee Biometric Registration Successful.\nEmployee ID: {emp_id}\nDepartment: {dept}")
            clear_fields()

    except pymysql.MySQLError as e:
        conn.rollback()
        err = str(e)
        if "Duplicate entry" in err:
            if "PRIMARY" in err or "emp_id" in err:
                messagebox.showerror("Record Conflict", "This Employee ID is already registered.")
            elif "email_id" in err:
                messagebox.showerror("Record Conflict", "This Email Address is already registered.")
            else:
                messagebox.showerror("Record Conflict", "Duplicate record detected in database.")
        else:
            messagebox.showerror("Database Error", f"Registration Failed:\n{err}")
    finally:
        conn.close()

# Submit Button
submit_btn = Button(
    form_frame,
    text="SUBMIT ENROLLMENT DATA →",
    font=("Segoe UI", 11, "bold"),
    bg="#00F0FF",
    fg="#0B0E14",
    activebackground="#FFFFFF",
    activeforeground="#0B0E14",
    bd=0,
    cursor="hand2",
    command=register_employee
)
submit_btn.place(x=0, y=320, width=605, height=40)

def on_submit_enter(e):
    submit_btn.config(bg="#FFFFFF")
def on_submit_leave(e):
    submit_btn.config(bg="#00F0FF")

submit_btn.bind("<Enter>", on_submit_enter)
submit_btn.bind("<Leave>", on_submit_leave)

# Footer
canvas.create_text(
    screen_width // 2,
    screen_height - 35,
    text="POLY-VISION ENROLLMENT PROTOCOL  •  DLIB 68-LANDMARK VECTORIZATION  •  BCRYPT SALT 12",
    font=("Consolas", 9),
    fill="#475569"
)

show_camera()
root.mainloop()
