import datetime
import math
import subprocess
import sys
import threading
import webbrowser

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
        self.engine.setProperty("rate", 165)
        self.bengali_voice_available = False
        try:
            for voice in self.engine.getProperty("voices"):
                voice_info = (voice.id + " " + voice.name).lower()
                if "bengali" in voice_info or "bangla" in voice_info or "bn-" in voice_info:
                    self.engine.setProperty("voice", voice.id)
                    self.bengali_voice_available = True
                    break
        except Exception:
            pass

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

        self.log_var = tk.StringVar(value="Say 'open youtube'")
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
        self.set_state("LISTENING", "LISTENING...", "Say 'open youtube'")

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

        self.set_state("LISTENING", "LISTENING...", "Speak clearly: 'open youtube'")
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
            text = self.recognizer.recognize_google(audio, language="bn-BD").lower().strip()
            print(f"Recognized text: {text}")
            self.set_state("PROCESSING", "HEARD", f"Heard: '{text}'")
            return text
        except sr.UnknownValueError:
            print("Could not understand audio.")
            self.set_state("LISTENING", "LISTENING...", "Didn't catch that. Say 'open youtube'")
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


    def handle_command(self, text):
        if not text or self.cancel_requested:
            return

        command = text.lower().strip()

        if "facebook" in command or "ফেসবুক" in command:
            self.speak("ফেসবুক খুলছি।")
            webbrowser.open("https://www.facebook.com", new=2)
        elif "subscription" in command or "সাবস্ক্রিপশন" in command:
            self.speak("ইউটিউব সাবস্ক্রিপশন খুলছি।")
            webbrowser.open("https://www.youtube.com/feed/channels", new=2)
        elif "youtube" in command or "you tube" in command or "ইউটিউব" in command:
            self.speak("ইউটিউব খুলছি।")
            webbrowser.open("https://www.youtube.com", new=2)
        elif "time" in command or "কয়টা" in command or "সময়" in command or "সময়" in command:
            self.speak("এখন সময় " + datetime.datetime.now().strftime("%I:%M %p"))
        elif "date" in command or "তারিখ" in command:
            self.speak("আজ " + datetime.datetime.now().strftime("%d %B %Y"))
        elif "notepad" in command or "নোটপ্যাড" in command:
            subprocess.Popen(["notepad.exe"])
            self.speak("নোটপ্যাড খুলছি।")
        elif "calculator" in command or "ক্যালকুলেটর" in command:
            subprocess.Popen(["calc.exe"])
            self.speak("ক্যালকুলেটর খুলছি।")
        elif "file explorer" in command or "ফাইল এক্সপ্লোরার" in command:
            subprocess.Popen(["explorer.exe"])
            self.speak("ফাইল এক্সপ্লোরার খুলছি।")
        elif "chrome" in command or "ক্রোম" in command:
            subprocess.Popen("start chrome", shell=True)
            self.speak("ক্রোম খুলছি।")
        elif "vs code" in command or "visual studio code" in command:
            subprocess.Popen("code", shell=True)
            self.speak("ভিজ্যুয়াল স্টুডিও কোড খুলছি।")
        else:
            self.speak("দুঃখিত, এই কমান্ডটি এখনো যোগ করা হয়নি।")

        self.set_state("IDLE", "STANDBY", "Heard: " + text)

    def voice_loop(self):
        self.speak("জার্ভিস প্রস্তুত।" if self.bengali_voice_available else "Jarvis is ready. Install a Bengali Windows voice for Bengali speech output.")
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