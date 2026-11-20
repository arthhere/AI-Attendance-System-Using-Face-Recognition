from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
import sys
import subprocess
import time
from voice_controller import VoiceCommander, speak

root = Tk()
root.title("AI Smart Attendance System")
root.state("zoomed")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# ============================================================
# NAVIGATION CONTROLLERS
# ============================================================

def open_admin_login():
    root.destroy()
    subprocess.Popen([sys.executable, "admin_login.py"])

def open_employee_login():
    root.destroy()
    subprocess.Popen([sys.executable, "Emp_login.py"])

def open_face_scanner():
    subprocess.Popen([sys.executable, "attendance_scanner.py"])

# ============================================================
# VOICE COMMAND MAPPINGS FOR MAIN PAGE
# ============================================================

def handle_admin_login_voice():
    speak("Opening admin login")
    root.destroy()
    subprocess.Popen([sys.executable, "admin_login.py"])

def handle_admin_reg_voice():
    speak("Opening admin register")
    root.destroy()
    subprocess.Popen([sys.executable, "admin_reg.py"])

def handle_employee_login_voice():
    speak("Opening employee login")
    root.destroy()
    subprocess.Popen([sys.executable, "Emp_login.py"])

def handle_employee_reg_voice():
    speak("Opening employee register")
    root.destroy()
    subprocess.Popen([sys.executable, "emp_reg.py"])

def handle_scanner_voice():
    speak("Opening attendance scanner")
    subprocess.Popen([sys.executable, "attendance_scanner.py"])

# Actions dictionary linked with VoiceCommander background thread
main_actions_map = {
    "admin login": handle_admin_login_voice,
    "admin register": handle_admin_reg_voice,
    "employee login": handle_employee_login_voice,
    "employee register": handle_employee_reg_voice,
    "scan attendance": handle_scanner_voice,
    "open scanner": handle_scanner_voice
}

# Initialize Global Voice Commander for Main Page
VoiceCommander(root, main_actions_map)

# ============================================================
# SHOW VOICE COMMANDS MODAL WINDOW
# ============================================================

def open_commands_modal():
    cmd_win = Toplevel(root)
    cmd_win.title("Voice Assistant Command Guide")
    cmd_win.geometry("740x520")
    cmd_win.resizable(False, False)
    cmd_win.config(bg="#0B0E14")
    cmd_win.grab_set()

    Label(
        cmd_win,
        text="🎙️ SYSTEM VOICE COMMAND DIRECTORY",
        font=("Segoe UI", 14, "bold"),
        fg="#00F0FF",
        bg="#0B0E14"
    ).pack(pady=(20, 6))

    Label(
        cmd_win,
        text="Speak these natural language commands into your microphone to control the system hands-free.",
        font=("Segoe UI", 9),
        fg="#94A3B8",
        bg="#0B0E14"
    ).pack(pady=(0, 15))

    table_frame = Frame(cmd_win, bg="#111622", highlightthickness=1, highlightbackground="#1E293B")
    table_frame.pack(fill=BOTH, expand=True, padx=25, pady=(0, 15))

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "CmdTree.Treeview",
        background="#0B0E14",
        foreground="#E2E8F0",
        fieldbackground="#0B0E14",
        rowheight=30,
        font=("Segoe UI", 9)
    )
    style.configure(
        "CmdTree.Treeview.Heading",
        background="#1E293B",
        foreground="#00F0FF",
        font=("Consolas", 9, "bold"),
        relief="flat"
    )

    columns = ("command", "description")
    cmd_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=9, style="CmdTree.Treeview")

    cmd_tree.heading("command", text="VOICE COMMAND KEYWORD")
    cmd_tree.heading("description", text="SYSTEM ACTION & EXECUTED MODULE")

    cmd_tree.column("command", width=260, anchor="w")
    cmd_tree.column("description", width=420, anchor="w")

    cmd_tree.pack(fill=BOTH, expand=True, padx=10, pady=10)

    command_data = [
        ("• Admin Login", "Launches administrator authentication portal (admin_login.py)."),
        ("• Admin Register", "Opens administrator registration interface (admin_reg.py)."),
        ("• Employee Login", "Launches employee self-service portal (Emp_login.py)."),
        ("• Employee Register", "Opens employee biometric registration interface (emp_reg.py)."),
        ("• Scan Attendance / Open Scanner", "Launches live anti-spoof biometric kiosk (attendance_scanner.py)."),
        ("• Main Page / Home Page", "Redirects and reloads main.py startup dashboard.")
    ]

    for item in command_data:
        cmd_tree.insert("", "end", values=item)

    Button(
        cmd_win,
        text="CLOSE GUIDE",
        font=("Segoe UI", 9, "bold"),
        bg="#1E293B",
        fg="#94A3B8",
        activebackground="#334155",
        activeforeground="#FFFFFF",
        bd=0,
        cursor="hand2",
        padx=20,
        pady=8,
        command=cmd_win.destroy
    ).pack(pady=(0, 20))

# ============================================================
# BACKGROUND GENERATOR & OVERLAY
# ============================================================

bg_path = r"C:\Users\arthc\Pictures\attendance.jpg"

try:
    raw_img = Image.open(bg_path).convert("RGBA")
    raw_img = raw_img.resize((screen_width, screen_height))
except Exception:
    raw_img = Image.new("RGBA", (screen_width, screen_height), (11, 14, 20, 255))

tint = Image.new("RGBA", (screen_width, screen_height), (7, 10, 16, 200))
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

# Show Commands Ghost Label
commands_lbl = Label(
    root,
    text="📋 SHOW COMMANDS",
    font=("Consolas", 9, "bold"),
    fg="#00F0FF",
    bg="#121826",
    cursor="hand2"
)
commands_lbl.place(x=screen_width - 360, y=47)
commands_lbl.bind("<Button-1>", lambda e: open_commands_modal())
commands_lbl.bind("<Enter>", lambda e: commands_lbl.config(fg="#FFFFFF"))
commands_lbl.bind("<Leave>", lambda e: commands_lbl.config(fg="#00F0FF"))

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
# HERO HEADER
# ============================================================

hero_y = int(screen_height * 0.22)

canvas.create_text(
    screen_width // 2, hero_y,
    text="[ 128-DIMENSIONAL EUCLIDEAN FACIAL EMBEDDINGS ]",
    font=("Consolas", 11, "bold"),
    fill="#00F0FF"
)

canvas.create_text(
    screen_width // 2, hero_y + 45,
    text="BIOMETRIC ACCESS GATEWAY",
    font=("Segoe UI", 34, "bold"),
    fill="#FFFFFF"
)

canvas.create_text(
    screen_width // 2, hero_y + 85,
    text="Real-Time 3D Geometric Mesh Tracking • Zero Fingerprint Contact • Department Isolated",
    font=("Segoe UI", 12),
    fill="#94A3B8"
)

telemetry_y = hero_y + 130
canvas.create_text(
    screen_width // 2, telemetry_y,
    text="● SYSTEM ONLINE: Neural Landmark Detector v2.4  |  Vector Tolerance: < 0.6  |  DB: Synchronized",
    font=("Consolas", 9),
    fill="#22C55E"
)

# ============================================================
# THREE INTERACTIVE CARDS (FIXED WITH DEFAULT ARGS)
# ============================================================

card_w = 340
card_h = 260
gap = 45
total_w = (card_w * 3) + (gap * 2)
start_x = (screen_width - total_w) // 2
card_y = int(screen_height * 0.52)

def build_poly_card(x, y, title, subtitle, badge, badge_bg="#334155", btn_text="Action →", btn_cmd=None, is_featured=False):
    card = Frame(
        root,
        bg="#111622" if not is_featured else "#0D1B2A",
        bd=0,
        highlightthickness=1,
        highlightbackground="#1E293B" if not is_featured else "#00F0FF"
    )
    card.place(x=x, y=y, width=card_w, height=card_h)

    lbl_badge = Label(
        card,
        text=badge,
        font=("Consolas", 9, "bold"),
        bg=badge_bg,
        fg="#0B0E14" if badge_bg == "#00F0FF" else "#FFFFFF",
        padx=8,
        pady=3
    )
    lbl_badge.pack(anchor="w", padx=22, pady=(22, 10))

    lbl_title = Label(
        card,
        text=title,
        font=("Segoe UI", 16, "bold"),
        fg="#FFFFFF",
        bg=card["bg"]
    )
    lbl_title.pack(anchor="w", padx=22)

    lbl_sub = Label(
        card,
        text=subtitle,
        font=("Segoe UI", 10),
        fg="#94A3B8",
        bg=card["bg"],
        wraplength=290,
        justify="left"
    )
    lbl_sub.pack(anchor="w", padx=22, pady=(8, 15))

    btn = Button(
        card,
        text=btn_text,
        font=("Segoe UI", 11, "bold"),
        bg="#00F0FF" if is_featured else "#1E293B",
        fg="#0B0E14" if is_featured else "#FFFFFF",
        activebackground="#38BDF8",
        activeforeground="#0B0E14",
        bd=0,
        cursor="hand2",
        pady=9,
        command=btn_cmd if btn_cmd else lambda: None
    )
    btn.pack(fill="x", side="bottom", padx=22, pady=(0, 22))

    def on_enter(e):
        if is_featured:
            btn.config(bg="#FFFFFF", fg="#0B0E14")
        else:
            btn.config(bg="#00F0FF", fg="#0B0E14")
            card.config(highlightbackground="#00F0FF")

    def on_leave(e):
        if is_featured:
            btn.config(bg="#00F0FF", fg="#0B0E14")
        else:
            btn.config(bg="#1E293B", fg="#FFFFFF")
            card.config(highlightbackground="#1E293B")

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)

# 1. Admin Management Portal
build_poly_card(
    x=start_x,
    y=card_y,
    title="Department Admin",
    subtitle="Manage division rosters, approve employee leave requests, and inspect signed attendance logs.",
    badge="ADMIN PRIVILEGES",
    badge_bg="#334155",
    btn_text="Admin Console →",
    btn_cmd=open_admin_login
)

# 2. Employee Self-Service Portal
build_poly_card(
    x=start_x + card_w + gap,
    y=card_y,
    title="Employee Profile",
    subtitle="Log in to review your individual punch timestamps, monthly attendance %, and registered face record.",
    badge="EMPLOYEE ACCESS",
    badge_bg="#334155",
    btn_text="Employee Login →",
    btn_cmd=open_employee_login
)

# 3. Live 3D Facial Recognition Scanner
build_poly_card(
    x=start_x + (card_w + gap) * 2,
    y=card_y,
    title="Live Face Scanner",
    subtitle="Activate the webcam kiosk. Instant 68-landmark detection and automated cryptographic attendance logging.",
    badge="⚡ INSTANT KIOSK",
    badge_bg="#00F0FF",
    btn_text="START SCANNER 📷",
    btn_cmd=open_face_scanner,
    is_featured=True
)

# ============================================================
# FOOTER TELEMETRY
# ============================================================
canvas.create_text(
    screen_width // 2,
    screen_height - 35,
    text="ENGINE: dlib 68-Face Mesh Embedder  •  SECURITY: SHA-256 Record Signature  •  STORAGE: MySQL InnoDB",
    font=("Consolas", 9),
    fill="#475569"
)

root.mainloop()
