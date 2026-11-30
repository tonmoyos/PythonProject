import math
import subprocess
import sys
import threading
import webbrowser
import datetime

import pyttsx3
import speech_recognition as sr
import tkinter as tk


class JarvisVoiceHUD:
    def __init__(self, root):
        self.root = root
        self.root.title("J.A.R.V.I.S. Voice HUD")
        self.root.geometry("360x430")
        self.root.resizable(False, False)
        self.root.configure(bg="#050a14")
        self.root.attributes("-topmost", True)

        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 175)

        self.recognizer = sr.Recognizer()
        # More sensitive voice detection settings
        self.recognizer.dynamic_energy_threshold = False
        self.recognizer.energy_threshold = 250
        self.recognizer.pause_threshold = 0.6
        self.recognizer.non_speaking_duration = 0.4

        self.running = True
        self.listening_active = True
        self.cancel_requested = False
        self.muted = False
        self.calibrated = False

        self.state = "IDLE"
        self.angle = 0.0
        self.pulse = 0.0

        self.build_ui()
        self.animate_hud()

        self.worker_thread = threading.Thread(target=self.voice_loop, daemon=True)
        self.worker_thread.start()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def build_ui(self):
        tk.Label(
            self.root,
            text="J.A.R.V.I.S.",
            font=("Consolas", 18, "bold"),
            bg="#050a14",
            fg="#38bdf8"
        ).pack(pady=(14, 2))

        self.status_var = tk.StringVar(value="STANDBY")
        tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Consolas", 10, "bold"),
            bg="#050a14",
            fg="#7dd3fc"
        ).pack()

        self.canvas = tk.Canvas(
            self.root,
            width=220,
            height=220,
            bg="#050a14",
            highlightthickness=0
        )
        self.canvas.pack(pady=8)

        self.log_var = tk.StringVar(value="Say 'open youtube' or 'ফেসবুক খোলো'")
        tk.Label(
            self.root,
            textvariable=self.log_var,
            font=("Segoe UI", 10),
            bg="#0c1628",
            fg="#e2e8f0",
            wraplength=320,
            padx=10,
            pady=8
        ).pack(fill=tk.X, padx=16, pady=(2, 10))

        btn_row = tk.Frame(self.root, bg="#050a14")
        btn_row.pack(pady=(0, 12))

        tk.Button(
            btn_row,
            text="Start",
            font=("Segoe UI", 9, "bold"),
            bg="#16a34a",
            fg="white",
            activebackground="#15803d",
            activeforeground="white",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.on_start_clicked
        ).pack(side=tk.LEFT, padx=5)

        self.mute_btn = tk.Button(
            btn_row,
            text="Mute",
            font=("Segoe UI", 9, "bold"),
            bg="#0284c7",
            fg="white",
            activebackground="#0369a1",
            activeforeground="white",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.on_mute_clicked
        )
        self.mute_btn.pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_row,
            text="Cancel",
            font=("Segoe UI", 9, "bold"),
            bg="#dc2626",
            fg="white",
            activebackground="#b91c1c",
            activeforeground="white",
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.on_cancel_clicked
        ).pack(side=tk.LEFT, padx=5)

    def set_state(self, new_state, status_text, log_text=None):
        def _update():
            self.state = new_state
            self.status_var.set(status_text)
            if log_text is not None:
                self.log_var.set(log_text)
        self.root.after(0, _update)

    def speak(self, message):
        print(f"Assistant: {message}")
        if self.muted or self.cancel_requested:
            self.set_state("IDLE", "STANDBY", message)
            return

        self.set_state("SPEAKING", "SPEAKING...", message)
        try:
            self.engine.say(message)
            self.engine.runAndWait()
        except Exception as exc:
            print(f"TTS error: {exc}")

    def on_start_clicked(self):
        self.cancel_requested = False
        self.listening_active = True
        self.set_state("LISTENING", "LISTENING...", "Say 'open youtube' or 'ফেসবুক খোলো'")

    def on_mute_clicked(self):
        self.muted = not self.muted
        if self.muted:
            self.mute_btn.config(text="Unmute", bg="#d97706", activebackground="#b45309")
            self.log_var.set("Voice output muted.")
        else:
            self.mute_btn.config(text="Mute", bg="#0284c7", activebackground="#0369a1")
            self.log_var.set("Voice output unmuted.")

    def on_cancel_clicked(self):
        self.cancel_requested = True
        self.listening_active = False
        try:
            self.engine.stop()
        except Exception:
            pass
        self.set_state("IDLE", "CANCELLED", "Action cancelled. Click Start to listen again.")

    def animate_hud(self):
        if not self.running:
            return

        self.canvas.delete("all")
        cx, cy = 110, 110

        speed_map = {
            "IDLE": 1.2,
            "LISTENING": 5.5,
            "PROCESSING": 10.0,
            "SPEAKING": 7.0,
        }
        color_map = {
            "IDLE": "#38bdf8" if not self.muted else "#94a3b8",
            "LISTENING": "#22d3ee",
            "PROCESSING": "#f59e0b",
            "SPEAKING": "#34d399",
        }

        speed = speed_map.get(self.state, 1.5)
        accent = color_map.get(self.state, "#38bdf8")

        self.angle = (self.angle + speed) % 360
        self.pulse += 0.14

        self.canvas.create_oval(cx - 88, cy - 88, cx + 88, cy + 88, outline="#1e3a5f", width=2)
        self.canvas.create_arc(
            cx - 76, cy - 76, cx + 76, cy + 76,
            start=self.angle, extent=110, style=tk.ARC, outline=accent, width=4
        )
        self.canvas.create_arc(
            cx - 76, cy - 76, cx + 76, cy + 76,
            start=self.angle + 180, extent=90, style=tk.ARC, outline=accent, width=3
        )

        pulse_offset = math.sin(self.pulse) * (10 if self.state in {"LISTENING", "SPEAKING"} else 3)
        r_core = 38 + pulse_offset
        self.canvas.create_oval(
            cx - r_core, cy - r_core, cx + r_core, cy + r_core,
            fill="#0b192c", outline=accent, width=3
        )

        core_icon = {
            "IDLE": "MUTE" if self.muted else "AI",
            "LISTENING": "((o))",
            "PROCESSING": "***",
            "SPEAKING": ">>>",
        }.get(self.state, "AI")

        self.canvas.create_text(
            cx, cy,
            text=core_icon,
            fill=accent,
            font=("Consolas", 13, "bold")
        )

        self.root.after(30, self.animate_hud)

    def listen_command(self):
        if not self.listening_active or self.cancel_requested:
            return ""

        self.set_state("LISTENING", "LISTENING...", "Speak clearly: 'open youtube' or 'ফেসবুক খোলো'")
        try:
            with sr.Microphone() as source:
                if not self.calibrated:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                    # Keep threshold sensitive even in quiet/moderate rooms
                    self.recognizer.energy_threshold = max(180, min(self.recognizer.energy_threshold, 350))
                    self.calibrated = True

                if not self.listening_active or self.cancel_requested:
                    return ""

                audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=7)
        except sr.WaitTimeoutError:
            return ""
        except Exception as exc:
            print(f"Microphone error: {exc}")
            self.set_state("IDLE", "MIC ERROR", "Check microphone permission or device.")
            return ""

        if not self.listening_active or self.cancel_requested:
            return ""

        self.set_state("PROCESSING", "PROCESSING...", "Converting speech to text...")
        try:
            try:
                text = self.recognizer.recognize_google(audio, language="bn-BD").lower().strip()
            except sr.UnknownValueError:
                text = self.recognizer.recognize_google(audio, language="en-US").lower().strip()

            print(f"Recognized text: {text}")
            self.set_state("PROCESSING", "HEARD", f"Heard: '{text}'")
            return text
        except sr.UnknownValueError:
            print("Could not understand audio.")
            self.set_state("LISTENING", "LISTENING...", "Didn't catch that. Try again.")
            return ""
        except sr.RequestError as exc:
            print(f"Google Speech API error: {exc}")
            self.set_state("IDLE", "NET ERROR", "Check internet connection for voice recognition.")
            return ""

    def open_youtube(self):
        self.speak("Opening YouTube")
        opened = webbrowser.open("https://www.youtube.com", new=2)
        if not opened and sys.platform.startswith("win"):
            subprocess.Popen(["cmd", "/c", "start", "https://www.youtube.com"])

    def open_facebook(self):
        self.speak("Opening Facebook")
        webbrowser.open("https://www.facebook.com", new=2)

    def open_youtube_subscriptions(self):
        self.speak("Opening YouTube subscriptions")
        webbrowser.open("https://www.youtube.com/feed/channels", new=2)

    def open_notepad(self):
        self.speak("Opening Notepad")
        if sys.platform.startswith("win"):
            subprocess.Popen(["notepad.exe"])
        else:
            self.speak("Notepad is available on Windows only.")

    def tell_time(self):
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        self.speak(f"The current time is {current_time}")

    def tell_date(self):
        current_date = datetime.datetime.now().strftime("%d %B %Y")
        self.speak(f"Today's date is {current_date}")

    def handle_command(self, text):
        if not text or self.cancel_requested:
            return

        text = text.lower()

        if "subscription" in text or "সাবস্ক্রিপশন" in text or "সাবস্ক্রাইব" in text:
            self.open_youtube_subscriptions()

        elif "youtube" in text or "you tube" in text or "ইউটিউব" in text:
            self.open_youtube()

        elif "facebook" in text or "ফেসবুক" in text:
            self.open_facebook()

        elif "notepad" in text or "নোটপ্যাড" in text:
            self.open_notepad()

        elif "time" in text or "সময়" in text or "সময়" in text or "কয়টা বাজে" in text or "কটা বাজে" in text:
            self.tell_time()

        elif "date" in text or "তারিখ" in text or "আজকে কত তারিখ" in text:
            self.tell_date()

        else:
            self.speak("Command not added yet.")

        self.set_state("IDLE", "STANDBY", f"Heard: '{text}'")

    def voice_loop(self):
        self.speak("Ready.")
        while self.running:
            if not self.listening_active or self.cancel_requested:
                threading.Event().wait(0.2)
                continue

            cmd = self.listen_command()
            if not self.running:
                break
            if cmd:
                self.handle_command(cmd)

    def on_close(self):
        self.running = False
        self.listening_active = False
        try:
            self.engine.stop()
        except Exception:
            pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = JarvisVoiceHUD(root)
    root.mainloop()