from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw
import sys
import subprocess
import pymysql
import bcrypt
import time

root = Tk()
root.title("AI Smart Attendance System - Employee Portal")
root.state("zoomed")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# ============================================================
# DATABASE CONNECTION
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

# ============================================================
# NAVIGATION
# ============================================================

def open_home():
    root.destroy()
    subprocess.Popen([sys.executable, "main.py"])

def open_reg():
    root.destroy()
    subprocess.Popen([sys.executable, "emp_reg.py"])

# ============================================================
# 3D POLYGON MESH BACKGROUND & GLASS OVERLAY
# ============================================================

bg_path = r"C:\Users\arthc\Pictures\attendance.jpg"

try:
    raw_img = Image.open(bg_path).convert("RGBA")
    raw_img = raw_img.resize((screen_width, screen_height))
except Exception:
    raw_img = Image.new("RGBA", (screen_width, screen_height), (11, 14, 20, 255))

# Dark polygonal tint overlay
tint = Image.new("RGBA", (screen_width, screen_height), (7, 10, 16, 205))
draw = ImageDraw.Draw(tint)

# Glassmorphism Top Nav
nav_h = 75
draw.rounded_rectangle((30, 20, screen_width - 30, nav_h + 20), radius=16, fill=(18, 24, 38, 175))

final_bg = Image.alpha_composite(raw_img, tint)
Display_Bg = ImageTk.PhotoImage(final_bg)

canvas = Canvas(root, width=screen_width, height=screen_height, highlightthickness=0, bd=0)
canvas.pack(fill=BOTH, expand=True)
canvas.create_image(0, 0, image=Display_Bg, anchor="nw")

# ============================================================
# TOP NAVBAR (NON-OVERLAPPING LAYOUT)
# ============================================================

# 1. Back Button (Left Corner inside Nav Bar)
back_btn = Button(
    root,
    text="← RETURN TO MAIN",
    font=("Consolas", 10, "bold"),
    bg="#111622",
    fg="#94A3B8",
    activebackground="#00F0FF",
    activeforeground="#0B0E14",
    bd=0,
    highlightthickness=1,
    highlightbackground="#1E293B",
    padx=16,
    pady=6,
    cursor="hand2",
    command=open_home
)
back_btn.place(x=50, y=43)

def on_back_enter(e):
    back_btn.config(bg="#00F0FF", fg="#0B0E14", highlightbackground="#00F0FF")

def on_back_leave(e):
    back_btn.config(bg="#111622", fg="#94A3B8", highlightbackground="#1E293B")

back_btn.bind("<Enter>", on_back_enter)
back_btn.bind("<Leave>", on_back_leave)

# 2. System Branding (Next to Back Button)
canvas.create_text(
    240, 58,
    text="⬡",
    font=("Segoe UI", 22, "bold"),
    fill="#00F0FF",
    anchor="w"
)

canvas.create_text(
    270, 58,
    text="AI SMART ATTENDANCE SYSTEM USING FACE RECOGNITION",
    font=("Segoe UI", 15, "bold"),
    fill="#FFFFFF",
    anchor="w"
)

#canvas.create_text(
 #   400, 59,
  #  text="|  Employee Identity Verification Terminal",
   # font=("Segoe UI", 11),
    #fill="#64748B",
    #anchor="w"
#)

# 3. Live Clock (Extreme Right Corner)
clock_text_id = canvas.create_text(
    screen_width - 60, 58,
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

# ============================================================
# FLOATING DARK SLATE LOGIN CARD
# ============================================================

card_w = 480
card_h = 490
card_x = (screen_width - card_w) // 2
card_y = int(screen_height * 0.22)

card_frame = Frame(
    root,
    bg="#111622",
    highlightthickness=1,
    highlightbackground="#1E293B"
)
card_frame.place(x=card_x, y=card_y, width=card_w, height=card_h)

# Badge Pill
lbl_badge = Label(
    card_frame,
    text="STAFF AUTHENTICATION",
    font=("Consolas", 9, "bold"),
    bg="#1E293B",
    fg="#00F0FF",
    padx=10,
    pady=4
)
lbl_badge.pack(pady=(28, 6))

# Card Heading
lbl_title = Label(
    card_frame,
    text="Employee Portal",
    font=("Segoe UI", 20, "bold"),
    fg="#FFFFFF",
    bg="#111622"
)
lbl_title.pack()

lbl_subtitle = Label(
    card_frame,
    text="Sign in to view your attendance history and profile logs",
    font=("Segoe UI", 10),
    fg="#94A3B8",
    bg="#111622"
)
lbl_subtitle.pack(pady=(4, 25))

# ============================================================
# INPUT FIELDS (DARK THEMING)
# ============================================================

# 1. EMPLOYEE ID / EMAIL
user_lbl = Label(
    card_frame,
    text="EMPLOYEE ID OR EMAIL",
    font=("Consolas", 9, "bold"),
    fg="#94A3B8",
    bg="#111622"
)
user_lbl.pack(anchor="w", padx=45)

user_container = Frame(card_frame, bg="#1E293B", padx=1, pady=1)
user_container.pack(fill="x", padx=45, pady=(4, 15))

user_entry = Entry(
    user_container,
    font=("Segoe UI", 11),
    bg="#0B0E14",
    fg="#64748B",
    bd=0,
    insertbackground="#00F0FF"
)
user_entry.pack(fill="x", ipady=8, padx=10)
user_entry.insert(0, "e.g. 101 or john@company.com")

def user_focus_in(event):
    user_container.config(bg="#00F0FF")
    if user_entry.get() == "e.g. 101 or john@company.com":
        user_entry.delete(0, END)
        user_entry.config(fg="#FFFFFF")

def user_focus_out(event):
    user_container.config(bg="#1E293B")
    if user_entry.get().strip() == "":
        user_entry.insert(0, "e.g. 101 or john@company.com")
        user_entry.config(fg="#64748B")

user_entry.bind("<FocusIn>", user_focus_in)
user_entry.bind("<FocusOut>", user_focus_out)

# 2. PASSWORD
pass_lbl = Label(
    card_frame,
    text="PASSWORD",
    font=("Consolas", 9, "bold"),
    fg="#94A3B8",
    bg="#111622"
)
pass_lbl.pack(anchor="w", padx=45)

pass_container = Frame(card_frame, bg="#1E293B", padx=1, pady=1)
pass_container.pack(fill="x", padx=45, pady=(4, 10))

pass_entry = Entry(
    pass_container,
    font=("Segoe UI", 11),
    bg="#0B0E14",
    fg="#64748B",
    bd=0,
    insertbackground="#00F0FF"
)
pass_entry.pack(fill="x", ipady=8, padx=10)
pass_entry.insert(0, "Enter Your Password")

def pass_focus_in(event):
    pass_container.config(bg="#00F0FF")
    if pass_entry.get() == "Enter Your Password":
        pass_entry.delete(0, END)
        pass_entry.config(fg="#FFFFFF", show="*")

def pass_focus_out(event):
    pass_container.config(bg="#1E293B")
    if pass_entry.get().strip() == "":
        pass_entry.config(show="")
        pass_entry.insert(0, "Enter Your Password")
        pass_entry.config(fg="#64748B")

pass_entry.bind("<FocusIn>", pass_focus_in)
pass_entry.bind("<FocusOut>", pass_focus_out)

# Inline Status Feedback Label
status_lbl = Label(
    card_frame,
    text="",
    font=("Segoe UI", 9, "bold"),
    bg="#111622",
    fg="#EF4444"
)
status_lbl.pack(pady=(2, 6))

# ============================================================
# LOGIN AUTHENTICATION LOGIC
# ============================================================
def perform_login():
    entered_user = user_entry.get().strip()
    entered_pass = pass_entry.get().strip()

    status_lbl.config(text="")

    if entered_user in ("", "e.g. 101 or john@company.com") or entered_pass in ("", "Enter Your Password"):
        status_lbl.config(text="⚠ Please enter both ID/Email and Password!", fg="#F59E0B")
        return

    conn = get_db_connection()
    if not conn:
        status_lbl.config(text="❌ Database connection failed!", fg="#EF4444")
        return

    try:
        with conn.cursor() as cursor:
            # Query supports login with either emp_id or email_id
            query = """
                SELECT emp_id, emp_name, password, department 
                FROM employees 
                WHERE emp_id = %s OR email_id = %s
            """
            cursor.execute(query, (entered_user, entered_user))
            user_data = cursor.fetchone()

            if not user_data:
                status_lbl.config(text="❌ Account not found. Please register!", fg="#EF4444")
                return

            stored_hash = user_data["password"].encode("utf-8")
            provided_pass = entered_pass.encode("utf-8")

            if bcrypt.checkpw(provided_pass, stored_hash):
                emp_name = user_data["emp_name"]
                emp_id = user_data["emp_id"]

                messagebox.showinfo("Login Success", f"Welcome back, {emp_name}!")
                root.destroy()
                subprocess.Popen([sys.executable, "emp_dash.py", str(emp_id)])
            else:
                status_lbl.config(text="❌ Invalid password! Try again.", fg="#EF4444")

    except Exception as e:
        status_lbl.config(text=f"❌ Error: {str(e)}", fg="#EF4444")
    finally:
        conn.close()
# ============================================================
# ACTION BUTTON & SIGNUP LINK
# ============================================================

login_btn = Button(
    card_frame,
    text="SIGN IN →",
    font=("Segoe UI", 11, "bold"),
    bg="#00F0FF",
    fg="#0B0E14",
    activebackground="#38BDF8",
    activeforeground="#0B0E14",
    bd=0,
    cursor="hand2",
    pady=9,
    command=perform_login
)
login_btn.pack(fill="x", padx=45, pady=(2, 14))

def on_login_enter(e):
    login_btn.config(bg="#FFFFFF", fg="#0B0E14")

def on_login_leave(e):
    login_btn.config(bg="#00F0FF", fg="#0B0E14")

login_btn.bind("<Enter>", on_login_enter)
login_btn.bind("<Leave>", on_login_leave)

signup_box = Frame(card_frame, bg="#111622")
signup_box.pack(pady=4)

Label(signup_box, text="Don't have an account?", font=("Segoe UI", 9), fg="#94A3B8", bg="#111622").pack(side=LEFT)

signup_link = Label(
    signup_box,
    text=" Register here",
    font=("Segoe UI", 9, "bold"),
    fg="#00F0FF",
    bg="#111622",
    cursor="hand2"
)
signup_link.pack(side=LEFT)

signup_link.bind("<Enter>", lambda e: signup_link.config(fg="#FFFFFF"))
signup_link.bind("<Leave>", lambda e: signup_link.config(fg="#00F0FF"))
signup_link.bind("<Button-1>", lambda e: open_reg())

# ============================================================
# FOOTER TELEMETRY
# ============================================================

canvas.create_text(
    screen_width // 2,
    screen_height - 35,
    text="SECURE LOGIN PROTOCOL  •  128-BIT HASH VERIFICATION  •  ROLE-BASED ISOLATION",
    font=("Consolas", 9),
    fill="#475569"
)
root.mainloop()
