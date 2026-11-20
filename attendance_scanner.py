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
import speech_recognition as sr
import pyttsx3
import threading

root = Tk()
root.title("AI Smart Attendance System - Biometric Kiosk Terminal (Anti-Spoof & Voice Enabled)")
root.state("zoomed")

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# Ensure spoof log directory exists
os.makedirs("assets/spoof_logs", exist_ok=True)

# ============================================================
# TEXT-TO-SPEECH & VOICE VERIFICATION ENGINE
# ============================================================
engine = pyttsx3.init()
engine.setProperty('rate', 160)


def speak(text):
    def run_speech():
        try:
            engine.say(text)
            engine.runAndWait()
        except:
            pass
    threading.Thread(target=run_speech, daemon=True).start()


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",  # <-- Apna MySQL password dalein
    "database": "ai_smart_attendance_system",
    "cursorclass": pymysql.cursors.DictCursor
}

def get_db_connection():
    try:
        return pymysql.connect(**DB_CONFIG)
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
        return None


# ============================================================
# CYBER SECURITY: SPOOF LOGGING AUDIT TRAIL WITH EMPLOYEE NAME
# ============================================================

def log_spoof_attempt_to_db(frame_rgb, identified_emp_name="Unknown / Intruder"):
    conn = get_db_connection()
    if not conn:
        return

    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_name = f"spoof_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    save_path = os.path.join("assets", "spoof_logs", file_name)

    try:
        bgr_img = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
        cv2.imwrite(save_path, bgr_img)

        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS security_logs (
                    log_id INT AUTO_INCREMENT PRIMARY KEY,
                    attempt_time DATETIME NOT NULL,
                    emp_name VARCHAR(100) DEFAULT 'Unknown / Intruder',
                    threat_type VARCHAR(100) DEFAULT 'Digital Screen / Photo Spoof',
                    screenshot_path VARCHAR(255) NOT NULL
                )
            """)
            conn.commit()

            query = "INSERT INTO security_logs (attempt_time, emp_name, threat_type, screenshot_path) VALUES (%s, %s, %s, %s)"
            cursor.execute(query, (timestamp_str, identified_emp_name, "Digital Screen / Photo Spoof Detected", save_path))
            conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"[ERROR] Failed to log spoof attempt: {e}")
    finally:
        conn.close()


# ============================================================
# PRE-LOAD ENCODINGS FROM MYSQL
# ============================================================

def load_registered_faces():
    conn = get_db_connection()
    if not conn:
        return [], [], []

    known_encodings, known_names, known_ids = [], [], []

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
            print(f"[INFO] Successfully loaded {len(known_encodings)} employee face encodings.")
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
    if not conn: return False, "Database Disconnected!"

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
    if cap.isOpened(): cap.release()
    cv2.destroyAllWindows()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", close_kiosk)


# ============================================================
# BACKGROUND SETUP (DARK SLATE)
# ============================================================

bg_path = r"C:\Users\arthc\Pictures\attendance.jpg"
try:
    raw_img = Image.open(bg_path).convert("RGBA").resize((screen_width, screen_height))
except Exception:
    raw_img = Image.new("RGBA", (screen_width, screen_height), (11, 14, 20, 255))

tint = Image.new("RGBA", (screen_width, screen_height), (7, 10, 16, 220))
draw = ImageDraw.Draw(tint)
nav_h = 75
draw.rounded_rectangle((30, 20, screen_width - 30, nav_h + 20), radius=16, fill=(18, 24, 38, 185))

Display_Bg = ImageTk.PhotoImage(Image.alpha_composite(raw_img, tint))
canvas = Canvas(root, width=screen_width, height=screen_height, highlightthickness=0, bd=0)
canvas.pack(fill=BOTH, expand=True)
canvas.create_image(0, 0, image=Display_Bg, anchor="nw")


# ============================================================
# TOP NAVBAR
# ============================================================

exit_btn = Button(
    root, text="✕ EXIT TERMINAL", font=("Consolas", 10, "bold"),
    bg="#111622", fg="#EF4444", activebackground="#EF4444", activeforeground="#FFFFFF",
    bd=0, highlightthickness=1, highlightbackground="#334155", padx=16, pady=6, cursor="hand2", command=close_kiosk
)
exit_btn.place(x=50, y=43)

exit_btn.bind("<Enter>", lambda e: exit_btn.config(bg="#EF4444", fg="#FFFFFF"))
exit_btn.bind("<Leave>", lambda e: exit_btn.config(bg="#111622", fg="#EF4444"))

canvas.create_text(230, 58, text="⬡", font=("Segoe UI", 24, "bold"), fill="#00F0FF", anchor="w")
canvas.create_text(265, 58, text="POLY-VISION KIOSK", font=("Segoe UI", 16, "bold"), fill="#FFFFFF", anchor="w")
canvas.create_text(480, 59, text="|  Anti-Spoof Biometric Gateway (Voice & Liveness Protected)", font=("Segoe UI", 11), fill="#64748B", anchor="w")

clock_text_id = canvas.create_text(screen_width - 60, 58, text="", font=("Consolas", 13, "bold"), fill="#00F0FF", anchor="e")

def update_clock():
    canvas.itemconfig(clock_text_id, text=time.strftime("%I:%M:%S %p  •  %d %b %Y"))
    root.after(1000, update_clock)

update_clock()


# ============================================================
# CAMERA KIOSK VIEWPORT & HUD CONTAINER
# ============================================================

kiosk_w, kiosk_h = 880, 620
kiosk_x = (screen_width - kiosk_w) // 2
kiosk_y = int(screen_height * 0.14)

kiosk_frame = Frame(root, bg="#0B0E14", highlightthickness=2, highlightbackground="#00F0FF")
kiosk_frame.place(x=kiosk_x, y=kiosk_y, width=kiosk_w, height=kiosk_h)

cam_w, cam_h = 780, 390
cam_label = Label(kiosk_frame, bg="#000000", bd=0)
cam_label.pack(pady=(12, 4))

status_lbl = Label(
    kiosk_frame, text="● SYSTEM READY: POSITION YOUR FACE DIRECTLY IN FRONT OF CAMERA",
    font=("Consolas", 10, "bold"), fg="#00F0FF", bg="#0B0E14", wraplength=840, justify="center"
)
status_lbl.pack(pady=(2, 4))

# 🎙️ NEW: Dedicated Voice Status Result HUD Banner
voice_status_lbl = Label(
    kiosk_frame, text="🎙️ VOICE STATUS: AWAITING SPOKEN EMPLOYEE ID / NAME...",
    font=("Segoe UI", 10, "bold"), fg="#F59E0B", bg="#131B2C", padx=15, pady=6
)
voice_status_lbl.pack(fill="x", padx=30, pady=(4, 8))


# ============================================================
# EYE BLINK MATHEMATICAL HELPER
# ============================================================

def calculate_ear(eye):
    p2_p6 = np.linalg.norm(np.array(eye[1]) - np.array(eye[5]))
    p3_p5 = np.linalg.norm(np.array(eye[2]) - np.array(eye[4]))
    p1_p4 = np.linalg.norm(np.array(eye[0]) - np.array(eye[3]))
    return (p2_p6 + p3_p5) / (2.0 * p1_p4)


# ============================================================
# BACKGROUND VOICE LISTENER & STATUS UPDATER
# ============================================================

def start_scanner_voice_verification():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True

    def verify_loop():
        speak("Voice verification active. Speak your Employee ID or Name to check attendance.")
        while True:
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.listen(source, timeout=6, phrase_time_limit=4)
                    spoken_text = recognizer.recognize_google(audio).lower().strip()
                    print(f"\n[🎙️ Scanner Voice Input]: {spoken_text}")

                    # Thread-safe UI update on Kiosk Screen
                    root.after(0, lambda t=spoken_text: process_voice_query(t))

            except sr.WaitTimeoutError:
                continue
            except Exception:
                continue

    threading.Thread(target=verify_loop, daemon=True).start()


def process_voice_query(spoken_text):
    conn = get_db_connection()
    if not conn:
        voice_status_lbl.config(text="❌ DATABASE CONNECTION FAILED", fg="#EF4444")
        return

    try:
        with conn.cursor() as cursor:
            today_str = datetime.now().strftime("%Y-%m-%d")
            # Query matches either emp_id or emp_name
            query = """
                SELECT e.emp_id, e.emp_name, a.status, a.time 
                FROM employees e 
                LEFT JOIN attendance a ON e.emp_id = a.emp_id AND a.date = %s
                WHERE e.emp_id = %s OR LOWER(e.emp_name) LIKE %s
            """
            cursor.execute(query, (today_str, spoken_text, f"%{spoken_text}%"))
            result = cursor.fetchone()

            if result:
                name = result["emp_name"]
                emp_id = result["emp_id"]
                status = result["status"]
                punch_time = result["time"]

                if status == "Present":
                    msg = f"✅ PRESENT: {name} (ID #{emp_id}) marked at {punch_time}"
                    voice_status_lbl.config(text=msg, fg="#10B981")
                    speak(f"Attendance verified. {name} is present, marked at {punch_time}")
                else:
                    msg = f"⚠ NOT MARKED TODAY: {name} (ID #{emp_id}) - Absent / Not Punched"
                    voice_status_lbl.config(text=msg, fg="#F59E0B")
                    speak(f"Attention. Attendance not marked yet for {name} today.")
            else:
                msg = f"❌ UNKNOWN: '{spoken_text}' not found in employee records."
                voice_status_lbl.config(text=msg, fg="#EF4444")
                speak("Employee ID or name not found in database.")
    except Exception as err:
        print(f"[ERROR] Voice query error: {err}")
    finally:
        conn.close()


# ============================================================
# STATE TRACKING & ANTI-SPOOF PROCESSING LOOP
# ============================================================

cap = cv2.VideoCapture(0)

is_verifying_liveness = False
liveness_passed = False
challenge_start_time = 0
blink_closed_frames = 0
last_frame_rgb = None


def identify_current_face(frame_to_check):
    small_frame = cv2.resize(frame_to_check, (0, 0), fx=0.25, fy=0.25)
    face_locations = face_recognition.face_locations(small_frame)
    face_encodings = face_recognition.face_encodings(small_frame, face_locations)

    if len(face_encodings) > 0 and len(known_encodings) > 0:
        distances = face_recognition.face_distance(known_encodings, face_encodings[0])
        best_idx = np.argmin(distances)
        if distances[best_idx] < 0.52:
            return known_names[best_idx]
    return "Unknown / Intruder"


def show_camera_feed():
    global last_frame_rgb, is_verifying_liveness, blink_closed_frames, liveness_passed

    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            last_frame_rgb = frame_rgb.copy()

            if is_verifying_liveness and not liveness_passed:
                elapsed_time = time.time() - challenge_start_time

                if elapsed_time > 4.5:
                    is_verifying_liveness = False
                    identified_name = "Unknown / Intruder"
                    if last_frame_rgb is not None:
                        identified_name = identify_current_face(last_frame_rgb)
                        log_spoof_attempt_to_db(last_frame_rgb, identified_name)

                    status_lbl.config(
                        text=f"❌ SPOOF DETECTED [{identified_name}]: SCREEN/PHOTO REJECTED & LOGGED!",
                        fg="#EF4444"
                    )
                    speak(f"Spoof detected for {identified_name}. Unauthorized access logged.")
                    action_btn.config(text="⚠ RETRY LIVE VERIFICATION", bg="#EF4444", fg="#FFFFFF", state=NORMAL)
                    root.after(3500, reset_to_rescan)
                else:
                    small_frame = cv2.resize(frame_rgb, (0, 0), fx=0.35, fy=0.35)
                    landmarks_list = face_recognition.face_landmarks(small_frame)

                    if landmarks_list:
                        lm = landmarks_list[0]
                        if "left_eye" in lm and "right_eye" in lm:
                            left_ear = calculate_ear(lm["left_eye"])
                            right_ear = calculate_ear(lm["right_eye"])
                            avg_ear = (left_ear + right_ear) / 2.0

                            if avg_ear < 0.20:
                                blink_closed_frames += 1
                            elif blink_closed_frames >= 1 and avg_ear > 0.24:
                                liveness_passed = True
                                is_verifying_liveness = False
                                status_lbl.config(text="✔ LIVENESS CONFIRMED: HUMAN PRESENCE VERIFIED! PROCESSING...", fg="#10B981")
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
        status_lbl.config(text="⚠ FACE TRACKING LOST! PLEASE RETRY.", fg="#EF4444")
        speak("Face tracking lost. Please retry.")
        root.after(2500, reset_to_rescan)
        return

    if len(face_encodings) > 1:
        status_lbl.config(text="⚠ MULTIPLE INDIVIDUALS DETECTED!", fg="#EF4444")
        speak("Multiple individuals detected. Only one person allowed.")
        root.after(2500, reset_to_rescan)
        return

    encoding = face_encodings[0]
    matched_name, matched_id = None, None

    if len(known_encodings) > 0:
        distances = face_recognition.face_distance(known_encodings, encoding)
        best_idx = np.argmin(distances)
        if distances[best_idx] < 0.52:
            matched_name = known_names[best_idx]
            matched_id = known_ids[best_idx]

    if matched_name:
        status_lbl.config(text=f"IDENTITY VERIFIED: #{matched_id} {matched_name.upper()} • SUBMITTING LOG...", fg="#10B981")
        success, msg = mark_attendance_in_db(matched_id, matched_name)
        if success:
            status_lbl.config(text=msg, fg="#10B981")
            speak(f"Access granted. Welcome {matched_name}. Attendance successfully logged.")
            action_btn.config(text="✔ LOGGED SUCCESSFULLY", bg="#10B981", fg="#FFFFFF", state=DISABLED)
        else:
            status_lbl.config(text=f"⚠ {msg}", fg="#F59E0B")
            speak(f"Attendance already marked today for {matched_name}.")
            action_btn.config(text="RECORD FOUND", bg="#1E293B", fg="#F59E0B", state=DISABLED)
    else:
        status_lbl.config(text="❌ UNREGISTERED BIOMETRIC PROFILE! ACCESS RESTRICTED.", fg="#EF4444")
        speak("Access restricted. Unregistered biometric profile.")
        action_btn.config(text="ACCESS RESTRICTED", bg="#EF4444", fg="#FFFFFF", state=DISABLED)

    root.after(3500, reset_to_rescan)


def reset_to_rescan():
    global is_verifying_liveness, liveness_passed, blink_closed_frames
    is_verifying_liveness = False
    liveness_passed = False
    blink_closed_frames = 0

    action_btn.config(text="📸 START PUNCH-IN & LIVENESS TEST", bg="#00F0FF", fg="#0B0E14", state=NORMAL)
    status_lbl.config(text="● SYSTEM READY: POSITION YOUR FACE DIRECTLY IN FRONT OF CAMERA", fg="#00F0FF")


def handle_action_click():
    global is_verifying_liveness, challenge_start_time, blink_closed_frames, liveness_passed

    if not is_verifying_liveness and not liveness_passed:
        blink_closed_frames = 0
        liveness_passed = False
        is_verifying_liveness = True
        challenge_start_time = time.time()

        action_btn.config(text="👁 ANALYZING LIVENESS... (BLINK ONCE)", bg="#F59E0B", fg="#0B0E14", state=DISABLED)
        status_lbl.config(text="👁 ANTI-SPOOF CHALLENGE: PLEASE BLINK NATURALLY TO PROVE PHYSICAL PRESENCE", fg="#00F0FF")
        speak("Please blink naturally for liveness verification.")


action_btn = Button(
    kiosk_frame, text="📸 START PUNCH-IN & LIVENESS TEST", font=("Segoe UI", 11, "bold"),
    bg="#00F0FF", fg="#0B0E14", activebackground="#FFFFFF", activeforeground="#0B0E14",
    bd=0, cursor="hand2", pady=8, padx=36, command=handle_action_click
)
action_btn.pack(pady=(0, 10))

canvas.create_text(
    screen_width // 2, screen_height - 35,
    text="BIOMETRIC KIOSK CORE  •  VOICE ASSISTANT & ANTI-SPOOF AUDIT TRAIL ACTIVE",
    font=("Consolas", 9), fill="#475569"
)

start_scanner_voice_verification()
show_camera_feed()
root.mainloop()
