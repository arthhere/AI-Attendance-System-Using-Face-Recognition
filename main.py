from tkinter import *
from PIL import Image, ImageTk, ImageDraw
import sys
import subprocess
import time

root = Tk()
root.title("AI Smart Facial Attendance System")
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
    # Launches the dedicated facial recognition camera module
    subprocess.Popen([sys.executable, "attendance_scanner.py"])

# ============================================================
# 3D POLYGON MESH BACKGROUND GENERATOR & OVERLAY
# ============================================================

bg_path = r"C:\Users\arthc\Pictures\attendance.jpg"

try:
    raw_img = Image.open(bg_path).convert("RGBA")
    raw_img = raw_img.resize((screen_width, screen_height))
except Exception:
    # Deep Cyber/Polygonal Navy Base Fallback
    raw_img = Image.new("RGBA", (screen_width, screen_height), (11, 14, 20, 255))

# Dark polygonal tint overlay (75% opacity dark slate to bring contrast)
tint = Image.new("RGBA", (screen_width, screen_height), (7, 10, 16, 200))
draw = ImageDraw.Draw(tint)

# Glassmorphism Top Navigation Bar
nav_h = 75
draw.rounded_rectangle((30, 20, screen_width - 30, nav_h + 20), radius=16, fill=(18, 24, 38, 175))

final_bg = Image.alpha_composite(raw_img, tint)
Display_Bg = ImageTk.PhotoImage(final_bg)

canvas = Canvas(root, width=screen_width, height=screen_height, highlightthickness=0, bd=0)
canvas.pack(fill=BOTH, expand=True)
canvas.create_image(0, 0, image=Display_Bg, anchor="nw")

# ============================================================
# TOP NAVBAR (SYSTEM IDENTITY & TELEMETRY)
# ============================================================

# Hexagonal icon / Modern bullet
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

#canvas.create_text(
 #   240, 59,
  #  text="|  3D Facial Mesh Attendance System",
   # font=("Segoe UI", 11),
  #  fill="#64748B",
   # anchor="w"
#)

# Live Clock & Engine Status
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
# HERO HEADER (CYBER RECOGNITION VIBE)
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

# ============================================================
# TELEMETRY STATUS PILL
# ============================================================

telemetry_y = hero_y + 130
canvas.create_text(
    screen_width // 2, telemetry_y,
    text="● SYSTEM ONLINE: Neural Landmark Detector v2.4  |  Vector Tolerance: < 0.6  |  DB: Synchronized",
    font=("Consolas", 9),
    fill="#22C55E"
)

# ============================================================
# THREE INTERACTIVE CARDS (SLATE & NEON ACCENTS)
# ============================================================

card_w = 340
card_h = 260
gap = 45
total_w = (card_w * 3) + (gap * 2)
start_x = (screen_width - total_w) // 2
card_y = int(screen_height * 0.52)

def build_poly_card(x, y, title, subtitle, badge, badge_bg, btn_text, btn_cmd, is_featured=False):
    # Card Outer Container
    card = Frame(
        root,
        bg="#111622" if not is_featured else "#0D1B2A",
        bd=0,
        highlightthickness=1,
        highlightbackground="#1E293B" if not is_featured else "#00F0FF"
    )
    card.place(x=x, y=y, width=card_w, height=card_h)

    # Top Tag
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

    # Title
    lbl_title = Label(
        card,
        text=title,
        font=("Segoe UI", 16, "bold"),
        fg="#FFFFFF",
        bg=card["bg"]
    )
    lbl_title.pack(anchor="w", padx=22)

    # Subtitle / Description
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

    # Action Button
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
        command=btn_cmd
    )
    btn.pack(fill="x", side="bottom", padx=22, pady=(0, 22))

    # Hover Glow Effects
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

# 3. Live 3D Facial Recognition Scanner (Featured Kiosk)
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