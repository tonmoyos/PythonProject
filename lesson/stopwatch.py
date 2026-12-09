
import tkinter as tk
from tkinter import messagebox
import winsound


class CountdownApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Countdown Stopwatch")
        self.root.geometry("380x300")
        self.root.resizable(False, False)

        self.remaining_seconds = 0
        self.is_running = False
        self.timer_id = None

        # --- Title ---
        tk.Label(
            root,
            text="Countdown Timer",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=(15, 5))

        # --- Time Input Frame (Minutes & Seconds) ---
        input_frame = tk.Frame(root)
        input_frame.pack(pady=8)

        tk.Label(input_frame, text="Minutes:", font=("Segoe UI", 11)).grid(row=0, column=0, padx=5)
        self.min_entry = tk.Entry(input_frame, width=6, font=("Segoe UI", 12), justify="center")
        self.min_entry.grid(row=0, column=1, padx=(0, 12))
        self.min_entry.insert(0, "2")  # Default 2 minutes

        tk.Label(input_frame, text="Seconds:", font=("Segoe UI", 11)).grid(row=0, column=2, padx=5)
        self.sec_entry = tk.Entry(input_frame, width=6, font=("Segoe UI", 12), justify="center")
        self.sec_entry.grid(row=0, column=3)
        self.sec_entry.insert(0, "0")  # Default 0 seconds

        # Focus minutes input immediately on launch
        self.min_entry.focus_set()
        self.min_entry.select_range(0, tk.END)

        # Press Enter to start the timer
        self.root.bind("<Return>", lambda event: self.start_timer())

        # --- Countdown Display ---
        self.time_label = tk.Label(
            root,
            
            text="02:00",
            font=("Consolas", 42, "bold"),
            fg="#1f6feb"
        )
        self.time_label.pack(pady=10)

        # --- Control Buttons ---
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)

        self.start_btn = tk.Button(
            btn_frame,
            text="Start",
            font=("Segoe UI", 11, "bold"),
            bg="#2ea043",
            fg="white",
            width=8,
            command=self.start_timer
        )
        self.start_btn.grid(row=0, column=0, padx=6)

        self.pause_btn = tk.Button(
            btn_frame,
            text="Pause",
            font=("Segoe UI", 11, "bold"),
            bg="#d29922",
            fg="white",
            width=8,
            command=self.pause_timer
        )
        self.pause_btn.grid(row=0, column=1, padx=6)

        self.reset_btn = tk.Button(
            btn_frame,
            text="Reset",
            font=("Segoe UI", 11, "bold"),
            bg="#da3633",
            fg="white",
            width=8,
            command=self.reset_timer
        )
        self.reset_btn.grid(row=0, column=2, padx=6)

    def format_time(self, total_sec):
        mins, secs = divmod(max(0, total_sec), 60)
        return f"{mins:02d}:{secs:02d}"

    def get_input_seconds(self):
        min_text = self.min_entry.get().strip()
        sec_text = self.sec_entry.get().strip()

        mins = int(min_text) if min_text else 0
        secs = int(sec_text) if sec_text else 0

        if mins < 0 or secs < 0:
            raise ValueError("Negative time values are not allowed.")

        return mins * 60 + secs

    def start_timer(self):
        if not self.is_running:
            try:
                if self.remaining_seconds == 0:
                    total_sec = self.get_input_seconds()
                    if total_sec <= 0:
                        messagebox.showwarning("Warning", "Please enter a time greater than 0.")
                        return
                    self.remaining_seconds = total_sec
                    self.time_label.config(text=self.format_time(self.remaining_seconds))

                self.is_running = True
                self.min_entry.config(state="disabled")
                self.sec_entry.config(state="disabled")
                self.count_down()

            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid numbers for minutes and seconds.")

    def count_down(self):
        if not self.is_running:
            return

        self.time_label.config(text=self.format_time(self.remaining_seconds))

        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.timer_id = self.root.after(1000, self.count_down)
        else:
            self.is_running = False
            self.min_entry.config(state="normal")
            self.sec_entry.config(state="normal")
            try:
                winsound.Beep(1000, 700)
            except Exception:
                pass
            messagebox.showinfo("Time's Up", "Countdown has finished!")

    def pause_timer(self):
        if self.is_running:
            self.is_running = False
            if self.timer_id is not None:
                self.root.after_cancel(self.timer_id)
                self.timer_id = None

    def reset_timer(self):
        self.is_running = False
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        self.remaining_seconds = 0
        self.min_entry.config(state="normal")
        self.sec_entry.config(state="normal")

        try:
            total_sec = self.get_input_seconds()
            self.time_label.config(text=self.format_time(max(0, total_sec)))
        except ValueError:
            self.time_label.config(text="00:00")


if __name__ == "__main__":
    root = tk.Tk()
    app = CountdownApp(root)
    root.mainloop()