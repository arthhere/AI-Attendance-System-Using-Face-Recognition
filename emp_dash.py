from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageDraw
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

emp_id = sys.argv[1] if len(sys.argv) > 1 else "1"

root = Tk()
root.title("AI Smart Attendance System - Employee Dashboard")
root.state("zoomed")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

os.makedirs("assets/employees", exist_ok=True)

# Force Tkinter Dropdown Listboxes to Dark Theme (Fixes white background)
root.option_add("*TCombobox*Listbox.background", "#111622")
root.option_add("*TCombobox*Listbox.foreground", "#00F0FF")
root.option_add("*TCombobox*Listbox.selectBackground", "#1E293B")
root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 9, "bold"))

# State for tracking currently selected month & year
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
            host="-----------", #your host 
            user="-------------",#your user
            password="-----------------",  # <-- Apna MySQL password dalein
            database="-------------",       # <-- Apna database name dalein
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn
    except Exception as e:
        print(f"Database Connection Error: {e}")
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

    Label(
        box,
        text="⏻",
        font=("Segoe UI", 26, "bold"),
        fg="#EF4444",
        bg="#111622"
    ).pack(pady=(18, 0))

    Label(
        box,
        text="CONFIRM TERMINATION",
        font=("Consolas", 11, "bold"),
        fg="#EF4444",
        bg="#111622"
    ).pack()

    Label(
        box,
        text="Are you sure you want to log out from\nyour session?",
        font=("Segoe UI", 9),
        fg="#94A3B8",
        bg="#111622",
        justify="center"
    ).pack(pady=(6, 16))

    btn_frame = Frame(box, bg="#111622")
    btn_frame.pack(fill="x", padx=30)

    def action_yes():
        confirm_win.destroy()
        root.destroy()
        subprocess.Popen([sys.executable, "Emp_login.py"])

    def action_cancel():
        confirm_win.destroy()

    btn_yes = Button(
        btn_frame,
        text="YES, LOGOUT",
        font=("Segoe UI", 9, "bold"),
        bg="#EF4444",
        fg="#FFFFFF",
        activebackground="#B91C1C",
        activeforeground="#FFFFFF",
        bd=0,
        cursor="hand2",
        padx=14,
        pady=6,
        command=action_yes
    )
    btn_yes.pack(side=LEFT, expand=True, fill="x", padx=(0, 6))

    btn_cancel = Button(
        btn_frame,
        text="CANCEL",
        font=("Segoe UI", 9, "bold"),
        bg="#1E293B",
        fg="#94A3B8",
        activebackground="#334155",
        activeforeground="#FFFFFF",
        bd=0,
        cursor="hand2",
        padx=14,
        pady=6,
        command=action_cancel
    )
    btn_cancel.pack(side=RIGHT, expand=True, fill="x", padx=(6, 0))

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

canvas.create_text(
    240, 59,
    text=f"|  Employee Dashboard : {emp_data.get('emp_name', 'Personnel')}",
    font=("Segoe UI", 11),
    fill="#64748B",
    anchor="w"
)

clock_text_id = canvas.create_text(
    screen_width - 220, 58,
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

logout_btn = Button(
    root,
    text="LOGOUT ⏻",
    font=("Consolas", 9, "bold"),
    bg="#1E293B",
    fg="#EF4444",
    activebackground="#EF4444",
    activeforeground="#FFFFFF",
    bd=0,
    highlightthickness=1,
    highlightbackground="#334155",
    padx=16,
    pady=6,
    cursor="hand2",
    command=confirm_logout
)
logout_btn.place(x=screen_width - 170, y=43)

def on_log_enter(e):
    logout_btn.config(bg="#EF4444", fg="#FFFFFF", highlightbackground="#EF4444")
def on_log_leave(e):
    logout_btn.config(bg="#1E293B", fg="#EF4444", highlightbackground="#334155")

logout_btn.bind("<Enter>", on_log_enter)
logout_btn.bind("<Leave>", on_log_leave)

# ============================================================
# EDIT PROFILE MODAL
# ============================================================

def open_edit_profile():
    edit_win = Toplevel(root)
    edit_win.title("Update Employee Profile & Biometrics")
    edit_win.geometry("540x670")
    edit_win.resizable(False, False)
    edit_win.config(bg="#0B0E14")

    edit_win.grab_set()

    new_photo_state = {"path": None, "encoding": None}

    Label(
        edit_win,
        text="EDIT PROFILE & BIOMETRIC DETAILS",
        font=("Segoe UI", 14, "bold"),
        fg="#00F0FF",
        bg="#0B0E14"
    ).pack(pady=(22, 4))

    Label(
        edit_win,
        text=f"Employee ID: #{emp_data.get('emp_id')} (Fixed / System Primary Key)",
        font=("Consolas", 9),
        fg="#64748B",
        bg="#0B0E14"
    ).pack(pady=(0, 15))

    card_body = Frame(edit_win, bg="#111622", highlightthickness=1, highlightbackground="#1E293B")
    card_body.pack(fill="both", expand=True, padx=25, pady=(0, 20))

    def make_edit_field(parent, label_text, current_val):
        box = Frame(parent, bg="#111622")
        box.pack(fill="x", padx=20, pady=6)

        Label(box, text=label_text, font=("Consolas", 8, "bold"), fg="#94A3B8", bg="#111622").pack(anchor="w")
        container = Frame(box, bg="#1E293B", padx=1, pady=1)
        container.pack(fill="x", pady=(2, 0))

        entry = Entry(container, font=("Segoe UI", 10), bg="#0B0E14", fg="#FFFFFF", bd=0, insertbackground="#00F0FF")
        entry.pack(fill="x", ipady=6, padx=8)
        entry.insert(0, str(current_val) if current_val else "")

        def on_focus_in(e):
            container.config(bg="#00F0FF")
        def on_focus_out(e):
            container.config(bg="#1E293B")

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        return entry

    edit_name = make_edit_field(card_body, "FULL NAME", emp_data.get("emp_name", ""))
    edit_phone = make_edit_field(card_body, "CONTACT NUMBER", emp_data.get("phone_no", ""))
    edit_blood = make_edit_field(card_body, "BLOOD GROUP", emp_data.get("blood_group", ""))
    edit_address = make_edit_field(card_body, "RESIDENTIAL ADDRESS", emp_data.get("address", ""))

    photo_sec = Frame(card_body, bg="#131B2C", highlightthickness=1, highlightbackground="#1E293B")
    photo_sec.pack(fill="x", padx=20, pady=(12, 10))

    photo_status_lbl = Label(
        photo_sec,
        text="Using current registered face profile",
        font=("Segoe UI", 9),
        fg="#94A3B8",
        bg="#131B2C"
    )
    photo_status_lbl.pack(pady=(8, 4))

    def retake_camera_photo():
        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            messagebox.showerror("Hardware Error", "Camera device is not accessible.", parent=edit_win)
            return

        messagebox.showinfo("Camera Instructions", "Camera initialized.\nAlign face and press 'SPACEBAR' to capture.\nPress 'ESC' to exit.", parent=edit_win)

        captured_frame = None
        while True:
            ret, frame = cam.read()
            if not ret:
                break
            cv2.putText(frame, "Press SPACE to Capture | ESC to Exit", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow("Update Face Biometric", frame)
            key = cv2.waitKey(1)
            if key == 27:
                break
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
            messagebox.showerror("Biometric Error", "Multiple faces detected. Only one employee must be present.", parent=edit_win)
            return

        save_path = f"assets/employees/{emp_data.get('emp_id')}.jpg"
        cv2.imwrite(save_path, captured_frame)

        new_photo_state["path"] = save_path
        new_photo_state["encoding"] = json.dumps(encodings[0].tolist())

        photo_status_lbl.config(text="✅ New Face Photo & Vector Captured!", fg="#10B981")

    retake_btn = Button(
        photo_sec,
        text="📸 RETAKE FACIAL PHOTO",
        font=("Segoe UI", 9, "bold"),
        bg="#1E293B",
        fg="#00F0FF",
        activebackground="#00F0FF",
        activeforeground="#0B0E14",
        bd=0,
        cursor="hand2",
        pady=6,
        command=retake_camera_photo
    )
    retake_btn.pack(fill="x", padx=20, pady=(0, 8))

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

            messagebox.showinfo("Success", "Profile & ID Card details updated successfully.", parent=edit_win)
            edit_win.destroy()
            refresh_dashboard()

        except Exception as err:
            conn.rollback()
            messagebox.showerror("Database Error", f"Update failed: {err}", parent=edit_win)
        finally:
            conn.close()

    save_btn = Button(
        card_body,
        text="SAVE & UPDATE ID CARD →",
        font=("Segoe UI", 10, "bold"),
        bg="#00F0FF",
        fg="#0B0E14",
        activebackground="#FFFFFF",
        activeforeground="#0B0E14",
        bd=0,
        cursor="hand2",
        pady=8,
        command=save_profile_updates
    )
    save_btn.pack(fill="x", padx=20, pady=(6, 15))

# ============================================================
# RIGHT PANEL: EMPLOYEE ID CARD
# ============================================================

id_card_w = 360
id_card_h = 580
id_card_x = screen_width - id_card_w - 40
id_card_y = int(screen_height * 0.16)

id_card = Frame(
    root,
    bg="#0F1420",
    highlightthickness=2,
    highlightbackground="#00F0FF"
)
id_card.place(x=id_card_x, y=id_card_y, width=id_card_w, height=id_card_h)

card_top = Frame(id_card, bg="#0F1420")
card_top.pack(fill="x", pady=(24, 6))

Label(
    card_top,
    text="POLY-VISION ENTERPRISE ID",
    font=("Consolas", 10, "bold"),
    fg="#00F0FF",
    bg="#0F1420"
).pack()

Label(
    card_top,
    text="BIOMETRIC VERIFIED IDENTITY PASS",
    font=("Segoe UI", 8),
    fg="#64748B",
    bg="#0F1420"
).pack()

photo_frame = Frame(id_card, bg="#00F0FF", padx=2, pady=2)
photo_frame.pack(pady=(6, 8))

photo_path = emp_data.get("photo_path", "")
default_img = Image.new("RGB", (105, 120), (20, 28, 44))

if photo_path and os.path.exists(photo_path):
    try:
        loaded_img = Image.open(photo_path).resize((105, 120))
    except Exception:
        loaded_img = default_img
else:
    loaded_img = default_img

profile_tk = ImageTk.PhotoImage(loaded_img)
img_lbl = Label(photo_frame, image=profile_tk, bd=0)
img_lbl.image = profile_tk
img_lbl.pack()

Label(
    id_card,
    text=emp_data.get("emp_name", "Unknown").upper(),
    font=("Segoe UI", 12, "bold"),
    fg="#FFFFFF",
    bg="#0F1420"
).pack()

Label(
    id_card,
    text=emp_data.get("department", "General Staff"),
    font=("Segoe UI", 8, "bold"),
    fg="#38BDF8",
    bg="#0F1420"
).pack(pady=(1, 8))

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
    id_card,
    text="⚙️ EDIT PROFILE & PHOTO",
    font=("Segoe UI", 9, "bold"),
    bg="#1E293B",
    fg="#00F0FF",
    activebackground="#00F0FF",
    activeforeground="#0B0E14",
    bd=0,
    cursor="hand2",
    pady=8,
    command=open_edit_profile
)
edit_btn.pack(fill="x", padx=20, pady=(6, 12))

def on_edit_enter(e):
    edit_btn.config(bg="#00F0FF", fg="#0B0E14")
def on_edit_leave(e):
    edit_btn.config(bg="#1E293B", fg="#00F0FF")

edit_btn.bind("<Enter>", on_edit_enter)
edit_btn.bind("<Leave>", on_edit_leave)

# ============================================================
# LEFT PANEL: METRICS SETUP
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

# ============================================================
# SPLIT SECTION: MOBILE-STYLE CALENDAR (LEFT) & TABLE (RIGHT)
# ============================================================

workspace_y = left_y + metric_h + 16
workspace_h = id_card_h - metric_h - 16

cal_width = 390
table_width = left_w - cal_width - 16

# --- MOBILE-STYLE CALENDAR CARD ---
cal_card = Frame(root, bg="#111622", highlightthickness=1, highlightbackground="#1E293B")
cal_card.place(x=left_x, y=workspace_y, width=cal_width, height=workspace_h)

# 1. MOBILE HEADER BAR (Seamless Dark Slate Integration)
cal_top = Frame(cal_card, bg="#0F1420", padx=8, pady=8)
cal_top.pack(fill="x")

# Clean Dark Styling for Dropdowns
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "DarkCal.TCombobox",
    fieldbackground="#111622",
    background="#1E293B",
    foreground="#00F0FF",
    arrowcolor="#00F0FF",
    bordercolor="#1E293B",
    darkcolor="#111622",
    lightcolor="#111622",
    selectbackground="#1E293B",
    selectforeground="#00F0FF",
    font=("Segoe UI", 9, "bold")
)

style.map(
    "DarkCal.TCombobox",
    fieldbackground=[("readonly", "#111622")],
    foreground=[("readonly", "#00F0FF")],
    background=[("readonly", "#1E293B")],
    bordercolor=[("focus", "#00F0FF")]
)

def on_nav_change(event=None):
    m_name = selected_month_name.get()
    m_idx = MONTH_NAMES.index(m_name) + 1
    y_val = selected_year.get()
    render_month_view(y_val, m_idx)

def step_prev_month():
    m_idx = MONTH_NAMES.index(selected_month_name.get()) + 1
    y_val = selected_year.get()
    if m_idx == 1:
        m_idx = 12
        y_val -= 1
    else:
        m_idx -= 1
    selected_year.set(y_val)
    selected_month_name.set(MONTH_NAMES[m_idx - 1])
    render_month_view(y_val, m_idx)

def step_next_month():
    m_idx = MONTH_NAMES.index(selected_month_name.get()) + 1
    y_val = selected_year.get()
    if m_idx == 12:
        m_idx = 1
        y_val += 1
    else:
        m_idx += 1
    selected_year.set(y_val)
    selected_month_name.set(MONTH_NAMES[m_idx - 1])
    render_month_view(y_val, m_idx)

btn_arrow_left = Button(
    cal_top,
    text="◀",
    font=("Segoe UI", 9, "bold"),
    bg="#1E293B",
    fg="#00F0FF",
    activebackground="#00F0FF",
    activeforeground="#0B0E14",
    bd=0,
    cursor="hand2",
    padx=7,
    pady=2,
    command=step_prev_month
)
btn_arrow_left.pack(side=LEFT, padx=(2, 6))

month_combo = ttk.Combobox(
    cal_top,
    textvariable=selected_month_name,
    values=MONTH_NAMES,
    state="readonly",
    width=11,
    style="DarkCal.TCombobox"
)
month_combo.pack(side=LEFT, padx=3)
month_combo.bind("<<ComboboxSelected>>", on_nav_change)

year_combo = ttk.Combobox(
    cal_top,
    textvariable=selected_year,
    values=YEARS_LIST,
    state="readonly",
    width=6,
    style="DarkCal.TCombobox"
)
year_combo.pack(side=LEFT, padx=3)
year_combo.bind("<<ComboboxSelected>>", on_nav_change)

btn_arrow_right = Button(
    cal_top,
    text="▶",
    font=("Segoe UI", 9, "bold"),
    bg="#1E293B",
    fg="#00F0FF",
    activebackground="#00F0FF",
    activeforeground="#0B0E14",
    bd=0,
    cursor="hand2",
    padx=7,
    pady=2,
    command=step_next_month
)
btn_arrow_right.pack(side=LEFT, padx=(6, 2))

def jump_to_today():
    today = datetime.now()
    selected_year.set(today.year)
    selected_month_name.set(today.strftime("%B"))
    render_month_view(today.year, today.month)

btn_today = Button(
    cal_top,
    text="TODAY",
    font=("Consolas", 8, "bold"),
    bg="#111622",
    fg="#38BDF8",
    activebackground="#38BDF8",
    activeforeground="#0B0E14",
    bd=0,
    highlightthickness=1,
    highlightbackground="#1E293B",
    cursor="hand2",
    padx=8,
    pady=2,
    command=jump_to_today
)
btn_today.pack(side=RIGHT, padx=2)

# ============================================================
# UNIFIED GRID CONTAINER (PERFECT VERTICAL ALIGNMENT)
# ============================================================
cal_grid = Frame(cal_card, bg="#111622")
cal_grid.pack(fill="x", padx=12, pady=(10, 4))

for col in range(7):
    cal_grid.grid_columnconfigure(col, weight=1, minsize=48)

day_headers = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
for col_idx, d_name in enumerate(day_headers):
    Label(
        cal_grid,
        text=d_name,
        font=("Consolas", 8, "bold"),
        fg="#64748B",
        bg="#111622"
    ).grid(row=0, column=col_idx, pady=(0, 6), sticky="nsew")

days_matrix_frame = Frame(cal_grid, bg="#111622")
days_matrix_frame.grid(row=1, column=0, columnspan=7, sticky="nsew")

for col in range(7):
    days_matrix_frame.grid_columnconfigure(col, weight=1, minsize=48)

# 4. Legend Bar (ONLY Present & Absent)
cal_footer = Frame(cal_card, bg="#0F1420", padx=12, pady=8)
cal_footer.pack(side=BOTTOM, fill="x")

legend_f = Frame(cal_footer, bg="#0F1420")
legend_f.pack(side=LEFT)
Label(legend_f, text="● Present", font=("Segoe UI", 8, "bold"), fg="#10B981", bg="#0F1420").pack(side=LEFT, padx=(0, 10))
Label(legend_f, text="● Absent", font=("Segoe UI", 8, "bold"), fg="#EF4444", bg="#0F1420").pack(side=LEFT)

Label(
    cal_footer,
    text="Click date to view details",
    font=("Segoe UI", 7),
    fg="#64748B",
    bg="#0F1420"
).pack(side=RIGHT)

# --- RECENT LOGS TABLE CONTAINER (RIGHT) ---
table_card = Frame(root, bg="#111622", highlightthickness=1, highlightbackground="#1E293B")
table_card.place(x=left_x + cal_width + 16, y=workspace_y, width=table_width, height=workspace_h)

table_title_lbl = Label(
    table_card,
    text="",
    font=("Segoe UI", 11, "bold"),
    fg="#FFFFFF",
    bg="#111622"
)
table_title_lbl.pack(anchor="w", padx=16, pady=(12, 6))

style.configure(
    "Treeview",
    background="#0B0E14",
    foreground="#E2E8F0",
    fieldbackground="#0B0E14",
    rowheight=28,
    font=("Segoe UI", 9)
)
style.configure(
    "Treeview.Heading",
    background="#1E293B",
    foreground="#00F0FF",
    font=("Consolas", 9, "bold"),
    relief="flat"
)
style.map("Treeview", background=[("selected", "#1E293B")])

columns = ("date", "time", "status")
tree = ttk.Treeview(table_card, columns=columns, show="headings", height=11)

tree.heading("date", text="DATE")
tree.heading("time", text="TIMESTAMP")
tree.heading("status", text="STATUS")

tree.column("date", width=105, anchor="center")
tree.column("time", width=105, anchor="center")
tree.column("status", width=95, anchor="center")

tree.pack(fill=BOTH, expand=True, padx=14, pady=(0, 12))

# ============================================================
# SYNCHRONIZATION & DATE CLICK LOGIC
# ============================================================

def highlight_date_in_table(target_date_str):
    for item in tree.get_children():
        row_vals = tree.item(item, "values")
        if row_vals and row_vals[0] == target_date_str:
            tree.selection_set(item)
            tree.see(item)
            return

def render_month_view(target_year, target_month):
    month_name_full = f"{calendar.month_name[target_month]} {target_year}".upper()
    table_title_lbl.config(text=f"{month_name_full} PUNCH-IN LOGS")

    records, present_map = fetch_month_attendance(emp_id, target_year, target_month)

    rec_count = len(records)
    rate_val = f"{(rec_count / 22 * 100):.1f}%" if rec_count > 0 else "0.0%"
    metric_month_val.config(text=f"{rec_count} Days ({rate_val})")
    metric_month_sub.config(text=f"Selected: {month_name_full}")

    for widget in days_matrix_frame.winfo_children():
        widget.destroy()

    month_matrix = calendar.monthcalendar(target_year, target_month)
    today_dt = datetime.now()

    for r_idx, week in enumerate(month_matrix):
        for c_idx, day_num in enumerate(week):
            if day_num == 0:
                empty_lbl = Label(days_matrix_frame, text="", bg="#111622", width=4, height=1)
                empty_lbl.grid(row=r_idx, column=c_idx, padx=2, pady=2)
            else:
                is_sunday = (c_idx == 6)
                is_past_day = False

                if target_year < today_dt.year or (target_year == today_dt.year and target_month < today_dt.month):
                    is_past_day = True
                elif target_year == today_dt.year and target_month == today_dt.month:
                    if day_num < today_dt.day:
                        is_past_day = True

                is_today = (target_year == today_dt.year and target_month == today_dt.month and day_num == today_dt.day)

                if day_num in present_map:
                    cell_bg = "#064E3B"
                    cell_fg = "#34D399"
                    border_col = "#10B981"
                elif is_past_day and not is_sunday:
                    cell_bg = "#450A0A"
                    cell_fg = "#F87171"
                    border_col = "#EF4444"
                elif is_today:
                    cell_bg = "#111E2E"
                    cell_fg = "#00F0FF"
                    border_col = "#00F0FF"
                else:
                    cell_bg = "#0B0E14"
                    cell_fg = "#475569" if is_sunday else "#64748B"
                    border_col = "#1E293B"

                day_box = Frame(
                    days_matrix_frame,
                    bg=cell_bg,
                    highlightthickness=1,
                    highlightbackground=border_col,
                    width=42,
                    height=28,
                    cursor="hand2"
                )
                day_box.grid_propagate(False)
                day_box.grid(row=r_idx, column=c_idx, padx=2, pady=2)

                lbl = Label(
                    day_box,
                    text=str(day_num),
                    font=("Consolas", 9, "bold"),
                    bg=cell_bg,
                    fg=cell_fg,
                    cursor="hand2"
                )
                lbl.place(relx=0.5, rely=0.5, anchor="center")

                date_str = f"{target_year}-{target_month:02d}-{day_num:02d}"
                def on_date_click(e, d_str=date_str):
                    highlight_date_in_table(d_str)

                day_box.bind("<Button-1>", on_date_click)
                lbl.bind("<Button-1>", on_date_click)

    for item in tree.get_children():
        tree.delete(item)

    if records:
        for rec in records:
            tree.insert("", "end", values=(
                rec.get("date"),
                rec.get("time"),
                rec.get("status", "Present")
            ))
    else:
        tree.insert("", "end", values=("-", "--:--:--", "No Attendance Records"))

render_month_view(selected_year.get(), MONTH_NAMES.index(selected_month_name.get()) + 1)

# ============================================================
# FOOTER TELEMETRY
# ============================================================

canvas.create_text(
    screen_width // 2,
    screen_height - 35,
    text="EMPLOYEE TELEMETRY HUB  •  MOBILE-STYLE CALENDAR ARCHIVE  •  128-d BIOMETRIC VERIFIED",
    font=("Consolas", 9),
    fill="#475569"
)
root.mainloop()
