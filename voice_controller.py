import speech_recognition as sr
import pyttsx3
import threading
import subprocess
import sys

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


class VoiceCommander:
    def __init__(self, root_window, actions_map):
        self.root = root_window
        self.actions_map = actions_map
        self.is_listening = True
        self.recognizer = sr.Recognizer()

        # Adjust sensitivity for better background capture
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True

        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()

    def _listen_loop(self):
        try:
            with sr.Microphone() as source:
                print("[Voice Hub] Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
                print("[Voice Hub] Listening active! Speak now...")
        except Exception as e:
            print(f"[Voice Error] Microphone initialization failed: {e}")
            return

        while self.is_listening:
            try:
                with sr.Microphone() as source:
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=4)
                    command = self.recognizer.recognize_google(audio).lower().strip()
                    print(f"\n[🎙️ Voice Detected]: '{command}'")
                    self.root.after(0, lambda c=command: self._handle_command(c))
            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                # Speech was unintelligible
                continue
            except Exception as err:
                # Network or connection glitch handling
                continue

    def _handle_command(self, command):
        if "main page" in command or "home page" in command:
            speak("Returning to main page")
            self.root.destroy()
            subprocess.Popen([sys.executable, "main.py"])

        elif "admin login" in command:
            speak("Opening admin login")
            self.root.destroy()
            subprocess.Popen([sys.executable, "admin_login.py"])

        elif "admin register" in command:
            speak("Opening admin register")
            self.root.destroy()
            subprocess.Popen([sys.executable, "admin_reg.py"])

        elif "employee login" in command:
            speak("Opening employee login")
            self.root.destroy()
            subprocess.Popen([sys.executable, "Emp_login.py"])

        elif "employee register" in command:
            speak("Opening employee register")
            self.root.destroy()
            subprocess.Popen([sys.executable, "emp_reg.py"])

        elif "scan attendance" in command or "open scanner" in command:
            speak("Opening attendance scanner")
            subprocess.Popen([sys.executable, "attendance_scanner.py"])

        for key, callback in self.actions_map.items():
            if key in command:
                callback()
                break
