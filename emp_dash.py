from tkinter import *
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk, ImageDraw, ImageOps
import sys
import subprocess
import pymysql
import os
import time
import json
import cv2
import face_recognition
import calendar
from datetime import datetime
from voice_controller import VoiceCommander, speak

emp_id = sys.argv[1] if len(sys.argv) > 1 else "1"

root = Tk()
root.title("AI Smart Attendance System - Employee Dashboard")
root.state("zoomed")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

os.makedirs("assets/employees", exist_ok=True)

root.option_add("*TCombobox*Listbox.background", "#111622")
root.option_add("*TCombobox*Listbox.foreground", "#00F0FF")
root.option_add("*TCombobox*Listbox.selectBackground", "#1E293B")
root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 9, "bold"))

now_real = datetime.now()
selected_year = IntVar(value=now_real.year)
selected_month_name = StringVar(value=now_real.strftime("%B"))

MONTH_NAMES = list(calendar.month_name)[1:]
YEARS_LIST = [str(y) for y in range(now_real.year - 3, now_real.year + 4)]

# ============================================================
# DATABASE CONNECTION & DATA FETCHING
# ============================================================

def get_db_connection():
    try:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="",  #<---------- apna mysql password daalein
            database="ai_smart_attendance_system",
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn
    except Exception as e:
        print(f"[ERROR] DB Error: {e}")
        return None

def fetch_employee_base_info(e_id):
    conn = get_db_connection()
    if not conn:
        return None
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM employees WHERE emp_id = %s", (e_id,))
            return cursor.fetchone()
    except Exception as err:
        print(f"[ERROR] Query Error: {err}")
        return None
    finally:
        conn.close()

def fetch_month_attendance(e_id, target_year, target_month):
    conn = get_db_connection()
    if not conn:
        return [], {}

    attendance_records = []
    present_day_map = {}

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT date, time, status 
                FROM attendance 
                WHERE emp_id = %s 
                  AND YEAR(date) = %s 
                  AND MONTH(date) = %s
                ORDER BY date DESC, time DESC
            """, (e_id, target_year, target_month))
            attendance_records = cursor.fetchall()

            for rec in attendance_records:
                if rec.get("status") == "Present" and rec.get("date"):
                    day_val = rec["date"].day
                    present_day_map[day_val] = rec
    except Exception as err:
        print(f"[ERROR] Month Attendance Query Error: {err}")
    finally:
        conn.close()

    return attendance_records, present_day_map

emp_data = fetch_employee_base_info(emp_id)

if not emp_data:
    emp_data = {
        "emp_id": emp_id,
        "emp_name": "Personnel",
        "department": "General Staff",
        "email_id": "Not Available",
        "blood_group": "N/A",
        "phone_no": "N/A",
        "address": "N/A",
        "photo_path": ""
    }

# ============================================================
# LOGOUT CONFIRMATION POPUP
# ============================================================

def confirm_logout():
    confirm_win = Toplevel(root)
    confirm_win.title("Confirm Sign Out")
    confirm_win.overrideredirect(True)
    confirm_win.config(bg="#0B0E14")

    modal_w, modal_h = 360, 200
    pos_x = (screen_width - modal_w) // 2
    pos_y = (screen_height - modal_h) // 2
    confirm_win.geometry(f"{modal_w}x{modal_h}+{pos_x}+{pos_y}")
    confirm_win.grab_set()

    box = Frame(confirm_win, bg="#111622", highlightthickness=2, highlightbackground="#EF4444")
    box.pack(fill=BOTH, expand=True)

    Label(box, text="⏻", font=("Segoe UI", 26, "bold"), fg="#EF4444", bg="#111622").pack(pady=(18, 0))
    Label(box, text="CONFIRM TERMINATION", font=("Consolas", 11, "bold"), fg="#EF4444", bg="#111622").pack()
    Label(box, text="Are you sure you want to log out from\nyour session?", font=("Segoe UI", 9), fg="#94A3B8", bg="#111622", justify="center").pack(pady=(6, 16))

    btn_frame = Frame(box, bg="#111622")
    btn_frame.pack(fill="x", padx=30)

    def action_yes():
        confirm_win.destroy()
        root.destroy()
        subprocess.Popen([sys.executable, "Emp_login.py"])

    Button(btn_frame, text="YES, LOGOUT", font=("Segoe UI", 9, "bold"), bg="#EF4444", fg="#FFFFFF", bd=0, cursor="hand2", padx=14, pady=6, command=action_yes).pack(side=LEFT, expand=True, fill="x", padx=(0, 6))
    Button(btn_frame, text="CANCEL", font=("Segoe UI", 9, "bold"), bg="#1E293B", fg="#94A3B8", bd=0, cursor="hand2", padx=14, pady=6, command=confirm_win.destroy).pack(side=RIGHT, expand=True, fill="x", padx=(6, 0))

def refresh_dashboard():
    root.destroy()
    subprocess.Popen([sys.executable, "emp_dash.py", str(emp_id)])

# ============================================================
# BACKGROUND SETUP
# ============================================================

bg_path = r"C:\Users\arthc\Pictures\attendance.jpg"

try:
    raw_img = Image.open(bg_path).convert("RGBA")
    raw_img = raw_img.resize((screen_width, screen_height))
except Exception:
    raw_img = Image.new("RGBA", (screen_width, screen_height), (11, 14, 20, 255))

tint = Image.new("RGBA", (screen_width, screen_height), (7, 10, 16, 220))
draw = ImageDraw.Draw(tint)

nav_h = 75
draw.rounded_rectangle((30, 20, screen_width - 30, nav_h + 20), radius=16, fill=(18, 24, 38, 185))

final_bg = Image.alpha_composite(raw_img, tint)
Display_Bg = ImageTk.PhotoImage(final_bg)

canvas = Canvas(root, width=screen_width, height=screen_height, highlightthickness=0, bd=0)
canvas.pack(fill=BOTH, expand=True)
canvas.create_image(0, 0, image=Display_Bg, anchor="nw")

# ============================================================
# TOP NAVBAR
# ============================================================

canvas.create_text(60, 58, text="⬡", font=("Segoe UI", 24, "bold"), fill="#00F0FF", anchor="w")
canvas.create_text(95, 58, text="AI SMART ATTENDANCE SYSTEM USING FACE RECOGNITION", font=("Segoe UI", 16, "bold"), fill="#FFFFFF", anchor="w")
canvas.create_text(240, 59, text=f"|  Employee Dashboard : {emp_data.get('emp_name', 'Personnel')}", font=("Segoe UI", 11), fill="#64748B", anchor="w")

clock_text_id = canvas.create_text(screen_width - 220, 58, text="", font=("Consolas", 12, "bold"), fill="#00F0FF", anchor="e")

def update_clock():
    canvas.itemconfig(clock_text_id, text=time.strftime("%I:%M:%S %p  •  %d %b %Y"))
    root.after(1000, update_clock)

update_clock()

logout_btn = Button(
    root, text="LOGOUT ⏻", font=("Consolas", 9, "bold"), bg="#1E293B", fg="#EF4444",
    activebackground="#EF4444", activeforeground="#FFFFFF", bd=0, highlightthickness=1,
    highlightbackground="#334155", padx=16, pady=6, cursor="hand2", command=confirm_logout
)
logout_btn.place(x=screen_width - 170, y=43)

logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg="#EF4444", fg="#FFFFFF", highlightbackground="#EF4444"))
logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg="#1E293B", fg="#EF4444", highlightbackground="#334155"))

# ============================================================
# EDIT PROFILE MODAL (FIXED ORIENTATION & UPLOAD)
# ============================================================

def open_edit_profile():
    edit_win = Toplevel(root)
    edit_win.title("Update Employee Profile & Biometrics")
    edit_win.geometry("540x720")
    edit_win.resizable(False, False)
    edit_win.config(bg="#0B0E14")
    edit_win.grab_set()

    new_photo_state = {"path": None, "encoding": None}

    Label(edit_win, text="EDIT PROFILE & BIOMETRIC DETAILS", font=("Segoe UI", 14, "bold"), fg="#00F0FF", bg="#0B0E14").pack(pady=(18, 4))
    Label(edit_win, text=f"Employee ID: #{emp_data.get('emp_id')} (Fixed Primary Key)", font=("Consolas", 9), fg="#64748B", bg="#0B0E14").pack(pady=(0, 10))

    card_body = Frame(edit_win, bg="#111622", highlightthickness=1, highlightbackground="#1E293B")
    card_body.pack(fill="both", expand=True, padx=25, pady=(0, 15))

    def make_edit_field(parent, label_text, current_val):
        box = Frame(parent, bg="#111622")
        box.pack(fill="x", padx=20, pady=5)
        Label(box, text=label_text, font=("Consolas", 8, "bold"), fg="#94A3B8", bg="#111622").pack(anchor="w")
        container = Frame(box, bg="#1E293B", padx=1, pady=1)
        container.pack(fill="x", pady=(2, 0))
        entry = Entry(container, font=("Segoe UI", 10), bg="#0B0E14", fg="#FFFFFF", bd=0, insertbackground="#00F0FF")
        entry.pack(fill="x", ipady=5, padx=8)
        entry.insert(0, str(current_val) if current_val else "")
        entry.bind("<FocusIn>", lambda e: container.config(bg="#00F0FF"))
        entry.bind("<FocusOut>", lambda e: container.config(bg="#1E293B"))
        return entry

    edit_name = make_edit_field(card_body, "FULL NAME", emp_data.get("emp_name", ""))
    edit_phone = make_edit_field(card_body, "CONTACT NUMBER", emp_data.get("phone_no", ""))
    edit_blood = make_edit_field(card_body, "BLOOD GROUP", emp_data.get("blood_group", ""))
    edit_address = make_edit_field(card_body, "RESIDENTIAL ADDRESS", emp_data.get("address", ""))

    photo_sec = Frame(card_body, bg="#131B2C", highlightthickness=1, highlightbackground="#1E293B")
    photo_sec.pack(fill="x", padx=20, pady=(10, 8))

    photo_status_lbl = Label(photo_sec, text="Using current registered face profile", font=("Segoe UI", 9), fg="#94A3B8", bg="#131B2C")
    photo_status_lbl.pack(pady=(6, 4))

    # Folder Upload Handler with EXIF Auto-Orientation Fix
    def upload_photo_from_folder():
        file_path = filedialog.askopenfilename(
            title="Select Passport Size Photo",
            filetypes=[("Image Files", "*.jpg *.jpeg *.JPG *.JPEG *.png *.PNG")],
            parent=edit_win
        )
        if not file_path:
            return

        try:
            # Fix rotation using PIL ImageOps (handles camera metadata rotation)
            pil_img = Image.open(file_path)
            pil_img = ImageOps.exif_transpose(pil_img)
            pil_img = pil_img.resize((300, 350))

            save_path = f"assets/employees/{emp_data.get('emp_id')}.jpg"
            pil_img.save(save_path)

            # Convert back to cv2 for face encoding check
            img_cv = cv2.imread(save_path)
            rgb_frame = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
            encodings = face_recognition.face_encodings(rgb_frame)

            if len(encodings) == 0:
                messagebox.showerror("Biometric Error", "No face detected in the selected image. Please upload a clear portrait.", parent=edit_win)
                return
            elif len(encodings) > 1:
                messagebox.showerror("Biometric Error", "Multiple faces detected. Please upload a single-person photo.", parent=edit_win)
                return

            new_photo_state["path"] = save_path
            new_photo_state["encoding"] = json.dumps(encodings[0].tolist())

            photo_status_lbl.config(text="✅ Photo Uploaded, Corrected & Extracted!", fg="#10B981")
        except Exception as err:
            messagebox.showerror("Error", f"Failed to process image: {err}", parent=edit_win)

    # Camera Retake Handler
    def retake_camera_photo():
        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            messagebox.showerror("Hardware Error", "Camera device is not accessible.", parent=edit_win)
            return

        messagebox.showinfo("Camera Instructions", "Align face and press 'SPACEBAR' to capture.\nPress 'ESC' to exit.", parent=edit_win)
        captured_frame = None
        while True:
            ret, frame = cam.read()
            if not ret:
                break
            # Flip frame horizontally to act like a natural mirror view
            frame = cv2.flip(frame, 1)
            cv2.putText(frame, "Press SPACE to Capture | ESC to Exit", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow("Update Face Biometric", frame)
            key = cv2.waitKey(1)
            if key == 27: break
            elif key == 32:
                captured_frame = frame
                break

        cam.release()
        cv2.destroyAllWindows()

        if captured_frame is None:
            return

        rgb_frame = cv2.cvtColor(captured_frame, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(rgb_frame)

        if len(encodings) == 0:
            messagebox.showerror("Biometric Error", "No face detected. Ensure adequate lighting and retry.", parent=edit_win)
            return
        elif len(encodings) > 1:
            messagebox.showerror("Biometric Error", "Multiple faces detected.", parent=edit_win)
            return

        save_path = f"assets/employees/{emp_data.get('emp_id')}.jpg"
        cv2.imwrite(save_path, captured_frame)

        new_photo_state["path"] = save_path
        new_photo_state["encoding"] = json.dumps(encodings[0].tolist())
        photo_status_lbl.config(text="✅ New Face Photo & Vector Captured!", fg="#10B981")

    btn_f_frame = Frame(photo_sec, bg="#131B2C")
    btn_f_frame.pack(fill="x", padx=15, pady=(0, 8))

    Button(
        btn_f_frame, text="📁 UPLOAD FROM FOLDER", font=("Segoe UI", 8, "bold"),
        bg="#00F0FF", fg="#0B0E14", bd=0, cursor="hand2", pady=5,
        command=upload_photo_from_folder
    ).pack(side=LEFT, expand=True, fill="x", padx=(0, 4))

    Button(
        btn_f_frame, text="📸 LIVE RETAKE", font=("Segoe UI", 8, "bold"),
        bg="#1E293B", fg="#00F0FF", bd=0, cursor="hand2", pady=5,
        command=retake_camera_photo
    ).pack(side=RIGHT, expand=True, fill="x", padx=(4, 0))

    def save_profile_updates():
        u_name = edit_name.get().strip()
        u_phone = edit_phone.get().strip()
        u_blood = edit_blood.get().strip()
        u_addr = edit_address.get().strip()

        if not u_name:
            messagebox.showerror("Validation Error", "Full Name cannot be left blank.", parent=edit_win)
            return

        conn = get_db_connection()
        if not conn:
            messagebox.showerror("Database Error", "Failed to connect to MySQL server.", parent=edit_win)
            return

        try:
            with conn.cursor() as cursor:
                if new_photo_state["path"] and new_photo_state["encoding"]:
                    query = """
                        UPDATE employees 
                        SET emp_name = %s, phone_no = %s, blood_group = %s, 
                            address = %s, photo_path = %s, face_encoding = %s
                        WHERE emp_id = %s
                    """
                    values = (u_name, u_phone, u_blood, u_addr, new_photo_state["path"], new_photo_state["encoding"], emp_data.get("emp_id"))
                else:
                    query = """
                        UPDATE employees 
                        SET emp_name = %s, phone_no = %s, blood_group = %s, address = %s
                        WHERE emp_id = %s
                    """
                    values = (u_name, u_phone, u_blood, u_addr, emp_data.get("emp_id"))

                cursor.execute(query, values)
                conn.commit()

            messagebox.showinfo("Success", "Profile & ID Card updated successfully.", parent=edit_win)
            edit_win.destroy()
            refresh_dashboard()
        except Exception as err:
            conn.rollback()
            messagebox.showerror("Database Error", f"Update failed: {err}", parent=edit_win)
        finally:
            conn.close()

    Button(
        card_body, text="SAVE & UPDATE ID CARD →", font=("Segoe UI", 9, "bold"),
        bg="#00F0FF", fg="#0B0E14", bd=0, cursor="hand2", pady=7,
        command=save_profile_updates
    ).pack(fill="x", padx=20, pady=(4, 12))

# ============================================================
# RIGHT PANEL: EMPLOYEE ID CARD
# ============================================================

id_card_w = 360
id_card_h = 580
id_card_x = screen_width - id_card_w - 40
id_card_y = int(screen_height * 0.16)

id_card = Frame(root, bg="#0F1420", highlightthickness=2, highlightbackground="#00F0FF")
id_card.place(x=id_card_x, y=id_card_y, width=id_card_w, height=id_card_h)

card_top = Frame(id_card, bg="#0F1420")
card_top.pack(fill="x", pady=(24, 6))

Label(card_top, text="POLY-VISION ENTERPRISE ID", font=("Consolas", 10, "bold"), fg="#00F0FF", bg="#0F1420").pack()
Label(card_top, text="BIOMETRIC VERIFIED IDENTITY PASS", font=("Segoe UI", 8), fg="#64748B", bg="#0F1420").pack()

photo_frame = Frame(id_card, bg="#00F0FF", padx=2, pady=2)
photo_frame.pack(pady=(6, 8))

photo_path = emp_data.get("photo_path", "")
default_img = Image.new("RGB", (105, 120), (20, 28, 44))

if photo_path and os.path.exists(photo_path):
    try:
        # Load and correct orientation for ID display as well
        loaded_img = Image.open(photo_path)
        loaded_img = ImageOps.exif_transpose(loaded_img)
        loaded_img = loaded_img.resize((105, 120))
    except Exception:
        loaded_img = default_img
else:
    loaded_img = default_img

profile_tk = ImageTk.PhotoImage(loaded_img)
img_lbl = Label(photo_frame, image=profile_tk, bd=0)
img_lbl.image = profile_tk
img_lbl.pack()

Label(id_card, text=emp_data.get("emp_name", "Unknown").upper(), font=("Segoe UI", 12, "bold"), fg="#FFFFFF", bg="#0F1420").pack()
Label(id_card, text=emp_data.get("department", "General Staff"), font=("Segoe UI", 8, "bold"), fg="#38BDF8", bg="#0F1420").pack(pady=(1, 8))

details_frame = Frame(id_card, bg="#131B2C", highlightthickness=1, highlightbackground="#1E293B")
details_frame.pack(fill="x", padx=16, pady=(0, 14))

def add_id_row(parent, label, value):
    row = Frame(parent, bg="#131B2C")
    row.pack(fill="x", padx=10, pady=3)
    Label(row, text=label, font=("Consolas", 8, "bold"), fg="#64748B", bg="#131B2C", width=11, anchor="w").pack(side=LEFT)
    Label(row, text=f":  {value}", font=("Segoe UI", 8, "bold"), fg="#E2E8F0", bg="#131B2C", anchor="w").pack(side=LEFT)

add_id_row(details_frame, "EMP ID", f"#{emp_data.get('emp_id', 'N/A')}")
add_id_row(details_frame, "DEPARTMENT", emp_data.get("department", "N/A"))
add_id_row(details_frame, "BLOOD GRP", emp_data.get("blood_group", "N/A"))
add_id_row(details_frame, "PHONE NO", emp_data.get("phone_no", "N/A"))
add_id_row(details_frame, "EMAIL", emp_data.get("email_id", "N/A"))
add_id_row(details_frame, "ADDRESS", emp_data.get("address", "N/A"))

edit_btn = Button(
    id_card, text="⚙️ EDIT PROFILE & PHOTO", font=("Segoe UI", 9, "bold"),
    bg="#1E293B", fg="#00F0FF", activebackground="#00F0FF", activeforeground="#0B0E14",
    bd=0, cursor="hand2", pady=8, command=open_edit_profile
)
edit_btn.pack(fill="x", padx=20, pady=(6, 12))

edit_btn.bind("<Enter>", lambda e: edit_btn.config(bg="#00F0FF", fg="#0B0E14"))
edit_btn.bind("<Leave>", lambda e: edit_btn.config(bg="#1E293B", fg="#00F0FF"))

# ============================================================
# LEFT PANEL: METRICS & WORKSPACE SETUP
# ============================================================

left_x = 40
left_w = id_card_x - left_x - 30
left_y = id_card_y

metric_w = (left_w - 30) // 3
metric_h = 105

today_str = time.strftime("%Y-%m-%d")
initial_month_recs, _ = fetch_month_attendance(emp_id, now_real.year, now_real.month)
today_punch = next((r for r in initial_month_recs if str(r.get("date")) == today_str), None)

today_status_val = "PRESENT" if today_punch else "NOT MARKED"
today_status_color = "#10B981" if today_punch else "#EF4444"
punch_time_val = str(today_punch.get("time")) if today_punch else "--:--:--"

def make_metric(x, title, value, subtext, val_color="#FFFFFF"):
    card = Frame(root, bg="#111622", highlightthickness=1, highlightbackground="#1E293B")
    card.place(x=x, y=left_y, width=metric_w, height=metric_h)
    Label(card, text=title, font=("Consolas", 8, "bold"), fg="#64748B", bg="#111622").pack(anchor="w", padx=18, pady=(12, 2))
    lbl_val = Label(card, text=value, font=("Segoe UI", 16, "bold"), fg=val_color, bg="#111622")
    lbl_val.pack(anchor="w", padx=18)
    lbl_sub = Label(card, text=subtext, font=("Segoe UI", 8), fg="#94A3B8", bg="#111622")
    lbl_sub.pack(anchor="w", padx=18, pady=(2, 8))
    return lbl_val, lbl_sub

make_metric(left_x, "TODAY'S STATUS", today_status_val, f"Date: {today_str}", today_status_color)
make_metric(left_x + metric_w + 15, "TODAY'S PUNCH TIME", punch_time_val, "Terminal: Facial Kiosk", "#00F0FF")
metric_month_val, metric_month_sub = make_metric(left_x + (metric_w + 15) * 2, "MONTHLY LOG SUMMARY", "--", "--", "#F59E0B")

workspace_y = left_y + metric_h + 16
workspace_h = id_card_h - metric_h - 16

cal_width = 390
toggle_width = left_w - cal_width - 16

# --- MOBILE-STYLE CALENDAR CARD (LEFT) ---
cal_card = Frame(root, bg="#111622", highlightthickness=1, highlightbackground="#1E293B")
cal_card.place(x=left_x, y=workspace_y, width=cal_width, height=workspace_h)

cal_top = Frame(cal_card, bg="#0F1420", padx=8, pady=8)
cal_top.pack(fill="x")

style = ttk.Style()
style.theme_use("clam")
style.configure(
    "DarkCal.TCombobox", fieldbackground="#111622", background="#1E293B",
    foreground="#00F0FF", arrowcolor="#00F0FF", bordercolor="#1E293B",
    font=("Segoe UI", 9, "bold")
)

def on_nav_change(event=None):
    m_name = selected_month_name.get()
    render_month_view(selected_year.get(), MONTH_NAMES.index(m_name) + 1)

def step_prev_month():
    m_idx = MONTH_NAMES.index(selected_month_name.get()) + 1
    y_val = selected_year.get()
    if m_idx == 1: m_idx = 12; y_val -= 1
    else: m_idx -= 1
    selected_year.set(y_val)
    selected_month_name.set(MONTH_NAMES[m_idx - 1])
    render_month_view(y_val, m_idx)

def step_next_month():
    m_idx = MONTH_NAMES.index(selected_month_name.get()) + 1
    y_val = selected_year.get()
    if m_idx == 12: m_idx = 1; y_val += 1
    else: m_idx += 1
    selected_year.set(y_val)
    selected_month_name.set(MONTH_NAMES[m_idx - 1])
    render_month_view(y_val, m_idx)

Button(cal_top, text="◀", font=("Segoe UI", 9, "bold"), bg="#1E293B", fg="#00F0FF", bd=0, cursor="hand2", padx=7, pady=2, command=step_prev_month).pack(side=LEFT, padx=(2, 6))
month_combo = ttk.Combobox(cal_top, textvariable=selected_month_name, values=MONTH_NAMES, state="readonly", width=11, style="DarkCal.TCombobox")
month_combo.pack(side=LEFT, padx=3)
month_combo.bind("<<ComboboxSelected>>", on_nav_change)

year_combo = ttk.Combobox(cal_top, textvariable=selected_year, values=YEARS_LIST, state="readonly", width=6, style="DarkCal.TCombobox")
year_combo.pack(side=LEFT, padx=3)
year_combo.bind("<<ComboboxSelected>>", on_nav_change)

Button(cal_top, text="▶", font=("Segoe UI", 9, "bold"), bg="#1E293B", fg="#00F0FF", bd=0, cursor="hand2", padx=7, pady=2, command=step_next_month).pack(side=LEFT, padx=(6, 2))

def jump_today():
    today = datetime.now()
    selected_year.set(today.year)
    selected_month_name.set(today.strftime("%B"))
    render_month_view(today.year, today.month)

Button(cal_top, text="TODAY", font=("Consolas", 8, "bold"), bg="#111622", fg="#38BDF8", bd=0, highlightthickness=1, highlightbackground="#1E293B", cursor="hand2", padx=8, pady=2, command=jump_today).pack(side=RIGHT, padx=2)

cal_grid = Frame(cal_card, bg="#111622")
cal_grid.pack(fill="x", padx=12, pady=(10, 4))
for col in range(7): cal_grid.grid_columnconfigure(col, weight=1, minsize=48)

for col_idx, d_name in enumerate(["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]):
    Label(cal_grid, text=d_name, font=("Consolas", 8, "bold"), fg="#64748B", bg="#111622").grid(row=0, column=col_idx, pady=(0, 6), sticky="nsew")

days_matrix_frame = Frame(cal_grid, bg="#111622")
days_matrix_frame.grid(row=1, column=0, columnspan=7, sticky="nsew")
for col in range(7): days_matrix_frame.grid_columnconfigure(col, weight=1, minsize=48)

cal_footer = Frame(cal_card, bg="#0F1420", padx=12, pady=8)
cal_footer.pack(side=BOTTOM, fill="x")
legend_f = Frame(cal_footer, bg="#0F1420")
legend_f.pack(side=LEFT)
Label(legend_f, text="● Present", font=("Segoe UI", 8, "bold"), fg="#10B981", bg="#0F1420").pack(side=LEFT, padx=(0, 10))
Label(legend_f, text="● Absent", font=("Segoe UI", 8, "bold"), fg="#EF4444", bg="#0F1420").pack(side=LEFT)
Label(cal_footer, text="Click date", font=("Segoe UI", 7), fg="#64748B", bg="#0F1420").pack(side=RIGHT)

# --- TOGGLE CARD (RIGHT: GRAPH <-> HISTORY TABLE) ---
toggle_card = Frame(root, bg="#111622", highlightthickness=1, highlightbackground="#1E293B")
toggle_card.place(x=left_x + cal_width + 16, y=workspace_y, width=toggle_width, height=workspace_h)

toggle_header = Frame(toggle_card, bg="#111622")
toggle_header.pack(fill="x", padx=16, pady=(12, 4))

view_title_lbl = Label(toggle_header, text="MONTHLY ATTENDANCE TRENDS & ANALYTICS", font=("Segoe UI", 11, "bold"), fg="#FFFFFF", bg="#111622")
view_title_lbl.pack(side=LEFT)

current_view_mode = {"mode": "graph"}
content_container = Frame(toggle_card, bg="#111622")
content_container.pack(fill=BOTH, expand=True, padx=16, pady=(0, 16))

graph_sub_frame = Frame(content_container, bg="#111622")
graph_canvas = Canvas(graph_sub_frame, bg="#0B0E14", highlightthickness=1, highlightbackground="#1E293B")
graph_canvas.pack(fill=BOTH, expand=True)

table_sub_frame = Frame(content_container, bg="#111622")
style.configure("ToggleTree.Treeview", background="#0B0E14", foreground="#E2E8F0", fieldbackground="#0B0E14", rowheight=26, font=("Segoe UI", 9))
style.configure("ToggleTree.Treeview.Heading", background="#1E293B", foreground="#00F0FF", font=("Consolas", 9, "bold"), relief="flat")

toggle_columns = ("date", "time", "status")
toggle_tree = ttk.Treeview(table_sub_frame, columns=toggle_columns, show="headings", height=10, style="ToggleTree.Treeview")
for col in toggle_columns: toggle_tree.heading(col, text=col.upper())
for col in toggle_columns: toggle_tree.column(col, width=110, anchor="center")
toggle_tree.pack(fill=BOTH, expand=True)

def toggle_view_mode():
    if current_view_mode["mode"] == "graph":
        current_view_mode["mode"] = "history"
        graph_sub_frame.pack_forget()
        table_sub_frame.pack(fill=BOTH, expand=True)
        view_title_lbl.config(text="COMPLETE ATTENDANCE LOG HISTORY")
        switch_btn.config(text="📊 VIEW GRAPH")
    else:
        current_view_mode["mode"] = "graph"
        table_sub_frame.pack_forget()
        graph_sub_frame.pack(fill=BOTH, expand=True)
        view_title_lbl.config(text="MONTHLY ATTENDANCE TRENDS & ANALYTICS")
        switch_btn.config(text="📋 SHOW HISTORY")

switch_btn = Button(toggle_header, text="📋 SHOW HISTORY", font=("Consolas", 9, "bold"), bg="#1E293B", fg="#00F0FF", activebackground="#00F0FF", activeforeground="#0B0E14", bd=0, cursor="hand2", padx=12, pady=5, command=toggle_view_mode)
switch_btn.pack(side=RIGHT)
switch_btn.bind("<Enter>", lambda e: switch_btn.config(bg="#00F0FF", fg="#0B0E14"))
switch_btn.bind("<Leave>", lambda e: switch_btn.config(bg="#1E293B", fg="#00F0FF"))

graph_sub_frame.pack(fill=BOTH, expand=True)

def draw_visual_graph(present_count, total_days):
    graph_canvas.delete("all")
    c_width, c_height = graph_canvas.winfo_width(), graph_canvas.winfo_height()
    if c_width < 50: c_width = 400
    if c_height < 50: c_height = 220

    absent_count = max(0, total_days - present_count)
    for i in range(1, 5):
        graph_canvas.create_line(40, int(c_height * i / 5), c_width - 20, int(c_height * i / 5), fill="#1E293B", dash=(2, 2))

    graph_canvas.create_line(40, c_height - 35, c_width - 20, c_height - 35, fill="#64748B", width=2)
    graph_canvas.create_line(40, 25, 40, c_height - 35, fill="#64748B", width=2)

    categories, values, colors = ["Present", "Absent", "Working Days"], [present_count, absent_count, total_days], ["#10B981", "#EF4444", "#38BDF8"]
    chart_max = max(total_days, 10) * 1.25
    bar_width = 45
    spacing = (c_width - 80 - (len(categories) * bar_width)) // (len(categories) + 1)

    for idx, (cat, val, col) in enumerate(zip(categories, values, colors)):
        x1 = 40 + spacing + idx * (bar_width + spacing)
        x2 = x1 + bar_width
        bar_h = int((val / chart_max) * (c_height - 70))
        y1, y2 = (c_height - 35) - bar_h, c_height - 35
        graph_canvas.create_rectangle(x1, y1, x2, y2, fill=col, outline="")
        graph_canvas.create_text((x1 + x2) // 2, y1 - 12, text=str(val), font=("Consolas", 10, "bold"), fill=col)
        graph_canvas.create_text((x1 + x2) // 2, c_height - 20, text=cat, font=("Segoe UI", 9), fill="#94A3B8")

def render_month_view(target_year, target_month):
    records, present_map = fetch_month_attendance(emp_id, target_year, target_month)
    rec_count = len(records)
    today_dt = datetime.now()

    if target_year < today_dt.year or (target_year == today_dt.year and target_month < today_dt.month):
        total_working_days = calendar.monthrange(target_year, target_month)[1]
    elif target_year == today_dt.year and target_month == today_dt.month:
        total_working_days = today_dt.day
    else:
        total_working_days = 0

    rate_val = f"{(rec_count / total_working_days * 100):.1f}%" if total_working_days > 0 else "0.0%"
    metric_month_val.config(text=f"{rec_count} Days ({rate_val})")
    metric_month_sub.config(text=f"Selected: {calendar.month_name[target_month]} {target_year}".upper())

    for widget in days_matrix_frame.winfo_children(): widget.destroy()
    month_matrix = calendar.monthcalendar(target_year, target_month)

    for r_idx, week in enumerate(month_matrix):
        for c_idx, day_num in enumerate(week):
            if day_num == 0:
                Label(days_matrix_frame, text="", bg="#111622", width=4, height=1).grid(row=r_idx, column=c_idx, padx=2, pady=2)
            else:
                is_sunday = (c_idx == 6)
                is_past_day = (target_year < today_dt.year or (target_year == today_dt.year and target_month < today_dt.month) or (target_year == today_dt.year and target_month == today_dt.month and day_num < today_dt.day))
                is_today = (target_year == today_dt.year and target_month == today_dt.month and day_num == today_dt.day)

                if day_num in present_map:
                    cell_bg, cell_fg, border_col = "#064E3B", "#34D399", "#10B981"
                elif is_past_day and not is_sunday:
                    cell_bg, cell_fg, border_col = "#450A0A", "#F87171", "#EF4444"
                elif is_today:
                    cell_bg, cell_fg, border_col = "#111E2E", "#00F0FF", "#00F0FF"
                else:
                    cell_bg, cell_fg, border_col = "#0B0E14", ("#475569" if is_sunday else "#64748B"), "#1E293B"

                day_box = Frame(days_matrix_frame, bg=cell_bg, highlightthickness=1, highlightbackground=border_col, width=42, height=28, cursor="hand2")
                day_box.grid_propagate(False)
                day_box.grid(row=r_idx, column=c_idx, padx=2, pady=2)

                lbl = Label(day_box, text=str(day_num), font=("Consolas", 9, "bold"), bg=cell_bg, fg=cell_fg, cursor="hand2")
                lbl.place(relx=0.5, rely=0.5, anchor="center")

                date_str = f"{target_year}-{target_month:02d}-{day_num:02d}"
                def on_date_click(e, d_str=date_str):
                    if current_view_mode["mode"] == "graph": toggle_view_mode()
                    for item in toggle_tree.get_children():
                        if toggle_tree.item(item, "values")[0] == d_str:
                            toggle_tree.selection_set(item)
                            toggle_tree.see(item)

                day_box.bind("<Button-1>", on_date_click)
                lbl.bind("<Button-1>", on_date_click)

    for item in toggle_tree.get_children(): toggle_tree.delete(item)
    if records:
        for rec in records: toggle_tree.insert("", "end", values=(rec.get("date"), rec.get("time"), rec.get("status", "Present")))
    else:
        toggle_tree.insert("", "end", values=("-", "--:--:--", "No Records"))

    root.after(100, lambda: draw_visual_graph(rec_count, max(total_working_days, 1)))

render_month_view(selected_year.get(), MONTH_NAMES.index(selected_month_name.get()) + 1)

canvas.create_text(screen_width // 2, screen_height - 35, text="EMPLOYEE TELEMETRY HUB  •  AUTO-ORIENTED PHOTO UPLOAD & VIEW TOGGLE  •  128-d", font=("Consolas", 9), fill="#475569")


#---------------------------------------------------------------------------------
#VOICE CONTROL

# Actions map for Dashboards (History, Graph, Logout)
def setup_dashboard_voice():
    def trigger_history():
        speak("Showing history table")
        if current_view_mode["mode"] == "graph":
            toggle_view_mode()  # Aapke dashboard ka toggle function

    def trigger_graph():
        speak("Showing analytics graph")
        if current_view_mode["mode"] == "history":
            toggle_view_mode()

    def trigger_logout():
        speak("Initiating logout")
        confirm_logout()  # Aapka logout popup function

    actions = {
        "history": trigger_history,
        "show history": trigger_history,
        "graph": trigger_graph,
        "show graph": trigger_graph,
        "logout": trigger_logout,
        "sign out": trigger_logout
    }

    # Initialize Voice Commander
    VoiceCommander(root, actions)


# Dashboard load hone par voice listener start karein
setup_dashboard_voice()


root.mainloop()
