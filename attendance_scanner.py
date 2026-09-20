from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw
import cv2
import face_recognition
import numpy as np
import pymysql
import json
import time
from datetime import datetime
import os
import sys

root = Tk()
root.title("AI Smart Attendance System - Biometric Kiosk Terminal (Anti-Spoof Shielded)")
root.state("zoomed")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# ============================================================
# DATABASE CONFIGURATION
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
# PRE-LOAD ENCODINGS FROM MYSQL
# ============================================================

def load_registered_faces():
    conn = get_db_connection()
    if not conn:
        print("[ERROR] Could not connect to database for pre-loading faces.")
        return [], [], []

    known_encodings = []
    known_names = []
    known_ids = []

    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT emp_id, emp_name, face_encoding FROM employees WHERE face_encoding IS NOT NULL")
            rows = cursor.fetchall()
            for row in rows:
                try:
                    encoding_list = json.loads(row["face_encoding"])
                    known_encodings.append(np.array(encoding_list))
                    known_names.append(row["emp_name"])
                    known_ids.append(row["emp_id"])
                except Exception as ex:
                    print(f"[WARN] Parsing error on ID #{row['emp_id']}: {ex}")

            print(f"[INFO] Successfully loaded {len(known_encodings)} employee face encodings from database.")
    except Exception as err:
        print(f"[ERROR] Query failed: {err}")
    finally:
        conn.close()

    return known_encodings, known_names, known_ids


known_encodings, known_names, known_ids = load_registered_faces()


# ============================================================
# ATTENDANCE LOGGING LOGIC
# ============================================================

def mark_attendance_in_db(emp_id, emp_name):
    conn = get_db_connection()
    if not conn:
        return False, "Database Disconnected!"

    today_str = datetime.now().strftime("%Y-%m-%d")
    current_time_str = datetime.now().strftime("%H:%M:%S")

    try:
        with conn.cursor() as cursor:
            check_query = "SELECT attendance_id FROM attendance WHERE emp_id = %s AND date = %s"
            cursor.execute(check_query, (emp_id, today_str))
            existing_record = cursor.fetchone()

            if existing_record:
                return False, f"ALREADY MARKED TODAY: {emp_name} (ID #{emp_id})"

            insert_query = """
                INSERT INTO attendance (emp_id, date, time, status)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(insert_query, (emp_id, today_str, current_time_str, "Present"))
            conn.commit()

            return True, f"✅ ATTENDANCE LOGGED: {emp_name} at {current_time_str}"

    except Exception as e:
        conn.rollback()
        return False, f"DB Error: {str(e)}"
    finally:
        conn.close()


# ============================================================
# NAVIGATION & CAMERA CLEANUP
# ============================================================

def close_kiosk():
    if cap.isOpened():
        cap.release()
    cv2.destroyAllWindows()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_kiosk)

# ============================================================
# BACKGROUND SETUP (DARK SLATE)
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

exit_btn = Button(
    root,
    text="✕ EXIT TERMINAL",
    font=("Consolas", 10, "bold"),
    bg="#111622",
    fg="#EF4444",
    activebackground="#EF4444",
    activeforeground="#FFFFFF",
    bd=0,
    highlightthickness=1,
    highlightbackground="#334155",
    padx=16,
    pady=6,
    cursor="hand2",
    command=close_kiosk
)
exit_btn.place(x=50, y=43)


def on_exit_enter(e):
    exit_btn.config(bg="#EF4444", fg="#FFFFFF", highlightbackground="#EF4444")


def on_exit_leave(e):
    exit_btn.config(bg="#111622", fg="#EF4444", highlightbackground="#334155")


exit_btn.bind("<Enter>", on_exit_enter)
exit_btn.bind("<Leave>", on_exit_leave)

canvas.create_text(
    230, 58,
    text="⬡",
    font=("Segoe UI", 24, "bold"),
    fill="#00F0FF",
    anchor="w"
)

canvas.create_text(
    265, 58,
    text="POLY-VISION KIOSK",
    font=("Segoe UI", 16, "bold"),
    fill="#FFFFFF",
    anchor="w"
)

canvas.create_text(
    480, 59,
    text="|  Anti-Spoof Biometric Gateway (Liveness Protected)",
    font=("Segoe UI", 11),
    fill="#64748B",
    anchor="w"
)

clock_text_id = canvas.create_text(
    screen_width - 60, 58,
    text="",
    font=("Consolas", 13, "bold"),
    fill="#00F0FF",
    anchor="e"
)


def update_clock():
    current_time = time.strftime("%I:%M:%S %p  •  %d %b %Y")
    canvas.itemconfig(clock_text_id, text=current_time)
    root.after(1000, update_clock)


update_clock()

# ============================================================
# CAMERA KIOSK VIEWPORT & HUD CONTAINER
# ============================================================

kiosk_w = 880
kiosk_h = 590
kiosk_x = (screen_width - kiosk_w) // 2
kiosk_y = int(screen_height * 0.15)

kiosk_frame = Frame(
    root,
    bg="#0B0E14",
    highlightthickness=2,
    highlightbackground="#00F0FF"
)
kiosk_frame.place(x=kiosk_x, y=kiosk_y, width=kiosk_w, height=kiosk_h)

cam_w, cam_h = 780, 430
cam_label = Label(kiosk_frame, bg="#000000", bd=0)
cam_label.pack(pady=(14, 6))

status_lbl = Label(
    kiosk_frame,
    text="● SYSTEM READY: POSITION YOUR FACE DIRECTLY IN FRONT OF CAMERA",
    font=("Consolas", 10, "bold"),
    fg="#00F0FF",
    bg="#0B0E14",
    wraplength=840,
    justify="center"
)
status_lbl.pack(pady=(2, 8))

# ============================================================
# EYE BLINK MATHEMATICAL HELPER
# ============================================================

def calculate_ear(eye):
    # Euclidean distance between vertical eye coordinates
    p2_p6 = np.linalg.norm(np.array(eye[1]) - np.array(eye[5]))
    p3_p5 = np.linalg.norm(np.array(eye[2]) - np.array(eye[4]))
    # Euclidean distance between horizontal eye coordinates
    p1_p4 = np.linalg.norm(np.array(eye[0]) - np.array(eye[3]))
    return (p2_p6 + p3_p5) / (2.0 * p1_p4)


# ============================================================
# STATE TRACKING & ANTI-SPOOF PROCESSING LOOP
# ============================================================

cap = cv2.VideoCapture(0)

# Liveness states
is_verifying_liveness = False
liveness_passed = False
challenge_start_time = 0
blink_closed_frames = 0
last_frame_rgb = None


def show_camera_feed():
    global last_frame_rgb, is_verifying_liveness, blink_closed_frames, liveness_passed

    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            last_frame_rgb = frame_rgb.copy()

            # LIVE LIVENESS EVALUATION
            if is_verifying_liveness and not liveness_passed:
                elapsed_time = time.time() - challenge_start_time

                # 4.5 Seconds timeout for anti-spoof check
                if elapsed_time > 4.5:
                    is_verifying_liveness = False
                    status_lbl.config(
                        text="❌ SPOOF DETECTED: DIGITAL SCREEN / PHOTO REJECTED! DO NOT USE ELECTRONIC DEVICES FOR ATTENDANCE.",
                        fg="#EF4444"
                    )
                    action_btn.config(
                        text="⚠ RETRY LIVE VERIFICATION",
                        bg="#EF4444",
                        fg="#FFFFFF",
                        state=NORMAL
                    )
                    root.after(3500, reset_to_rescan)
                else:
                    # Resize for fast landmark calculations
                    small_frame = cv2.resize(frame_rgb, (0, 0), fx=0.35, fy=0.35)
                    landmarks_list = face_recognition.face_landmarks(small_frame)

                    if landmarks_list:
                        lm = landmarks_list[0]
                        if "left_eye" in lm and "right_eye" in lm:
                            left_ear = calculate_ear(lm["left_eye"])
                            right_ear = calculate_ear(lm["right_eye"])
                            avg_ear = (left_ear + right_ear) / 2.0

                            # Eye closure detected (blink dip)
                            if avg_ear < 0.20:
                                blink_closed_frames += 1
                            elif blink_closed_frames >= 1 and avg_ear > 0.24:
                                # Natural blink cycle verified
                                liveness_passed = True
                                is_verifying_liveness = False
                                status_lbl.config(
                                    text="✔ LIVENESS CONFIRMED: HUMAN PRESENCE VERIFIED! PROCESSING BIOMETRIC...",
                                    fg="#10B981"
                                )
                                root.after(400, lambda: process_face_match(frame_rgb))

            frame_resized = cv2.resize(frame_rgb, (cam_w, cam_h))
            img_tk = ImageTk.PhotoImage(image=Image.fromarray(frame_resized))
            cam_label.img_tk = img_tk
            cam_label.config(image=img_tk)

    cam_label.after(15, show_camera_feed)


# ============================================================
# BIOMETRIC IDENTIFICATION & SUBMISSION
# ============================================================

def process_face_match(frame_to_verify):
    small_frame = cv2.resize(frame_to_verify, (0, 0), fx=0.25, fy=0.25)
    face_locations = face_recognition.face_locations(small_frame)
    face_encodings = face_recognition.face_encodings(small_frame, face_locations)

    if len(face_encodings) == 0:
        status_lbl.config(text="⚠ FACE TRACKING LOST! PLEASE RETRY POSITIONING.", fg="#EF4444")
        root.after(2500, reset_to_rescan)
        return

    if len(face_encodings) > 1:
        status_lbl.config(text="⚠ MULTIPLE INDIVIDUALS DETECTED! ONLY ONE PERSON AT A TIME.", fg="#EF4444")
        root.after(2500, reset_to_rescan)
        return

    encoding = face_encodings[0]
    matched_name = None
    matched_id = None

    if len(known_encodings) > 0:
        distances = face_recognition.face_distance(known_encodings, encoding)
        best_idx = np.argmin(distances)
        min_dist = distances[best_idx]
        print(f"[DEBUG] Euclidean Distance: {min_dist:.4f} with Employee ID: {known_ids[best_idx]}")

        # Strict Euclidean threshold (0.52 prevents false positives)
        if min_dist < 0.52:
            matched_name = known_names[best_idx]
            matched_id = known_ids[best_idx]

    if matched_name:
        status_lbl.config(
            text=f"IDENTITY VERIFIED: #{matched_id} {matched_name.upper()}  •  SUBMITTING LOG...",
            fg="#10B981"
        )
        success, msg = mark_attendance_in_db(matched_id, matched_name)
        if success:
            status_lbl.config(text=msg, fg="#10B981")
            action_btn.config(text="✔ LOGGED SUCCESSFULLY", bg="#10B981", fg="#FFFFFF", state=DISABLED)
        else:
            status_lbl.config(text=f"⚠ {msg}", fg="#F59E0B")
            action_btn.config(text="RECORD FOUND", bg="#1E293B", fg="#F59E0B", state=DISABLED)
    else:
        status_lbl.config(
            text="❌ UNREGISTERED BIOMETRIC PROFILE! ACCESS RESTRICTED.",
            fg="#EF4444"
        )
        action_btn.config(text="ACCESS RESTRICTED", bg="#EF4444", fg="#FFFFFF", state=DISABLED)

    root.after(3500, reset_to_rescan)


def reset_to_rescan():
    global is_verifying_liveness, liveness_passed, blink_closed_frames
    is_verifying_liveness = False
    liveness_passed = False
    blink_closed_frames = 0

    action_btn.config(
        text="📸 START PUNCH-IN & LIVENESS TEST",
        bg="#00F0FF",
        fg="#0B0E14",
        state=NORMAL
    )
    status_lbl.config(
        text="● SYSTEM READY: POSITION YOUR FACE DIRECTLY IN FRONT OF CAMERA",
        fg="#00F0FF"
    )


def handle_action_click():
    global is_verifying_liveness, challenge_start_time, blink_closed_frames, liveness_passed

    if not is_verifying_liveness and not liveness_passed:
        blink_closed_frames = 0
        liveness_passed = False
        is_verifying_liveness = True
        challenge_start_time = time.time()

        action_btn.config(
            text="👁 ANALYZING LIVENESS... (BLINK ONCE)",
            bg="#F59E0B",
            fg="#0B0E14",
            state=DISABLED
        )
        status_lbl.config(
            text="👁 ANTI-SPOOF CHALLENGE: PLEASE BLINK NATURALLY TO PROVE PHYSICAL PRESENCE",
            fg="#00F0FF"
        )


action_btn = Button(
    kiosk_frame,
    text="📸 START PUNCH-IN & LIVENESS TEST",
    font=("Segoe UI", 11, "bold"),
    bg="#00F0FF",
    fg="#0B0E14",
    activebackground="#FFFFFF",
    activeforeground="#0B0E14",
    bd=0,
    cursor="hand2",
    pady=10,
    padx=36,
    command=handle_action_click
)
action_btn.pack(pady=(0, 12))


def on_act_enter(e):
    if action_btn["state"] == NORMAL and not is_verifying_liveness:
        action_btn.config(bg="#FFFFFF", fg="#0B0E14")


def on_act_leave(e):
    if action_btn["state"] == NORMAL and not is_verifying_liveness:
        action_btn.config(bg="#00F0FF", fg="#0B0E14")


action_btn.bind("<Enter>", on_act_enter)
action_btn.bind("<Leave>", on_act_leave)

# Footer Telemetry
canvas.create_text(
    screen_width // 2,
    screen_height - 35,
    text="BIOMETRIC KIOSK CORE  •  REAL-TIME EYE BLINK LIVENESS CHECK  •  ANTI-DEVICE SPOOF ACTIVE",
    font=("Consolas", 9),
    fill="#475569"
)

show_camera_feed()
root.mainloop()
