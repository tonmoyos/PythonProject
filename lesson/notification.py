from datetime import datetime, timedelta
import tkinter as tk
from tkinter import messagebox
import winsound


class ClockReminderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Clock Reminder")
        self.root.geometry("460x440")
        self.root.resizable(False, False)
        self.root.configure(bg="#0d1117")

        self.reminders = []  # List of dicts: {id, subject, target_dt, time_str, triggered}
        self.next_id = 1
        self.check_job = None

        self.build_ui()
        self.update_live_clock()
        self.check_reminders_loop()

    def build_ui(self):
        # Top Header with Live Clock
        header = tk.Frame(self.root, bg="#161b22", padx=14, pady=10)
        header.pack(fill=tk.X, padx=12, pady=(12, 8))

        tk.Label(
            header,
            text="Clock Reminder",
            font=("Segoe UI", 15, "bold"),
            bg="#161b22",
            fg="#f0f6fc"
        ).pack(side=tk.LEFT)

        self.live_clock_label = tk.Label(
            header,
            text="",
            font=("Consolas", 12, "bold"),
            bg="#161b22",
            fg="#58a6ff"
        )
        self.live_clock_label.pack(side=tk.RIGHT)

        # Input Card: Subject & Time (HH:MM AM/PM)
        form_card = tk.Frame(self.root, bg="#161b22", padx=14, pady=12)
        form_card.pack(fill=tk.X, padx=12, pady=4)

        tk.Label(
            form_card,
            text="Subject / Task:",
            font=("Segoe UI", 10, "bold"),
            bg="#161b22",
            fg="#c9d1d9"
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.subject_entry = tk.Entry(
            form_card,
            font=("Segoe UI", 11),
            bg="#0d1117",
            fg="#f0f6fc",
            insertbackground="#f0f6fc",
            relief=tk.FLAT,
            width=26
        )
        self.subject_entry.grid(row=0, column=1, columnspan=3, sticky="ew", padx=(8, 0), pady=(0, 8), ipady=4)
        self.subject_entry.focus_set()

        tk.Label(
            form_card,
            text="Time (12-Hr):",
            font=("Segoe UI", 10, "bold"),
            bg="#161b22",
            fg="#c9d1d9"
        ).grid(row=1, column=0, sticky="w")

        self.hour_var = tk.StringVar(value="05")
        self.minute_var = tk.StringVar(value="00")
        self.ampm_var = tk.StringVar(value="PM")

        time_box = tk.Frame(form_card, bg="#161b22")
        time_box.grid(row=1, column=1, columnspan=3, sticky="w", padx=(8, 0))

        hours = [f"{h:02d}" for h in range(1, 13)]
        minutes = [f"{m:02d}" for m in range(0, 60)]

        tk.Spinbox(
            time_box,
            values=hours,
            textvariable=self.hour_var,
            width=4,
            font=("Consolas", 11, "bold"),
            bg="#0d1117",
            fg="#79c0ff",
            buttonbackground="#21262d",
            justify="center",
            wrap=True
        ).pack(side=tk.LEFT)

        tk.Label(
            time_box,
            text=":",
            font=("Consolas", 12, "bold"),
            bg="#161b22",
            fg="#f0f6fc"
        ).pack(side=tk.LEFT, padx=3)

        tk.Spinbox(
            time_box,
            values=minutes,
            textvariable=self.minute_var,
            width=4,
            font=("Consolas", 11, "bold"),
            bg="#0d1117",
            fg="#79c0ff",
            buttonbackground="#21262d",
            justify="center",
            wrap=True
        ).pack(side=tk.LEFT)

        tk.OptionMenu(
            time_box,
            self.ampm_var,
            "AM",
            "PM"
        ).config(
            font=("Segoe UI", 9, "bold"),
            bg="#21262d",
            fg="#f0f6fc",
            activebackground="#30363d",
            activeforeground="#ffffff",
            highlightthickness=0,
            bd=0
        )
        ampm_menu = time_box.winfo_children()[-1]
        ampm_menu.pack(side=tk.LEFT, padx=(6, 0))

        tk.Button(
            time_box,
            text="Set Reminder",
            font=("Segoe UI", 10, "bold"),
            bg="#238636",
            fg="white",
            activebackground="#2ea043",
            activeforeground="white",
            bd=0,
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.add_reminder
        ).pack(side=tk.LEFT, padx=(10, 0))

        self.subject_entry.bind("<Return>", lambda event: self.add_reminder())

        # Active Reminders List
        list_card = tk.Frame(self.root, bg="#161b22", padx=14, pady=10)
        list_card.pack(expand=True, fill=tk.BOTH, padx=12, pady=(8, 12))

        top_list = tk.Frame(list_card, bg="#161b22")
        top_list.pack(fill=tk.X)

        tk.Label(
            top_list,
            text="Scheduled Reminders:",
            font=("Segoe UI", 10, "bold"),
            bg="#161b22",
            fg="#c9d1d9"
        ).pack(side=tk.LEFT)

        tk.Button(
            top_list,
            text="Delete Selected",
            font=("Segoe UI", 8, "bold"),
            bg="#da3633",
            fg="white",
            activebackground="#f85149",
            activeforeground="white",
            bd=0,
            padx=8,
            pady=2,
            cursor="hand2",
            command=self.delete_selected
        ).pack(side=tk.RIGHT)

        self.listbox = tk.Listbox(
            list_card,
            font=("Consolas", 10),
            bg="#0d1117",
            fg="#e6edf3",
            selectbackground="#1f6feb",
            selectforeground="#ffffff",
            relief=tk.FLAT,
            height=8
        )
        self.listbox.pack(expand=True, fill=tk.BOTH, pady=(6, 0))

    def update_live_clock(self):
        now_str = datetime.now().strftime("%I:%M:%S %p")
        self.live_clock_label.config(text=f"Now: {now_str}")
        self.root.after(1000, self.update_live_clock)

    def parse_target_datetime(self, h_str, m_str, ampm):
        try:
            hour_12 = int(h_str)
            minute = int(m_str)
        except ValueError:
            raise ValueError("Hour and minute must be valid numbers.")

        if not (1 <= hour_12 <= 12) or not (0 <= minute <= 59):
            raise ValueError("Enter hour between 01-12 and minute between 00-59.")

        if ampm == "AM":
            hour_24 = 0 if hour_12 == 12 else hour_12
        else:
            hour_24 = 12 if hour_12 == 12 else hour_12 + 12

        now = datetime.now()
        target = now.replace(hour=hour_24, minute=minute, second=0, microsecond=0)

        # If the selected time today has already passed, schedule for tomorrow
        if target <= now:
            target += timedelta(days=1)

        formatted_time = f"{hour_12:02d}:{minute:02d} {ampm}"
        return target, formatted_time

    def add_reminder(self):
        subject = self.subject_entry.get().strip()
        if not subject:
            messagebox.showwarning("Missing Subject", "Please enter a subject or task (e.g., porbo).")
            return

        try:
            target_dt, formatted_time = self.parse_target_datetime(
                self.hour_var.get().strip(),
                self.minute_var.get().strip(),
                self.ampm_var.get().strip()
            )
        except ValueError as err:
            messagebox.showwarning("Invalid Time", str(err))
            return

        reminder = {
            "id": self.next_id,
            "subject": subject,
            "target_dt": target_dt,
            "time_str": formatted_time,
            "triggered": False,
        }
        self.next_id += 1
        self.reminders.append(reminder)
        self.refresh_listbox()

        self.subject_entry.delete(0, tk.END)
        self.subject_entry.focus_set()

    def delete_selected(self):
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if 0 <= idx < len(self.reminders):
            self.reminders.pop(idx)
            self.refresh_listbox()

    def refresh_listbox(self):
        self.listbox.delete(0, tk.END)
        for r in self.reminders:
            status = "Done" if r["triggered"] else "Pending"
            self.listbox.insert(tk.END, f"[{r['time_str']}]  {r['subject']}  ({status})")

    def show_popup_notification(self, reminder):
        popup = tk.Toplevel(self.root)
        popup.title("Clock Reminder Alert")
        popup.geometry("360x200")
        popup.resizable(False, False)
        popup.configure(bg="#161b22")
        popup.attributes("-topmost", True)

        try:
            winsound.Beep(1100, 500)
        except Exception:
            pass

        tk.Label(
            popup,
            text="REMINDER ALERT",
            font=("Segoe UI", 13, "bold"),
            bg="#161b22",
            fg="#3fb950"
        ).pack(pady=(16, 4))

        tk.Label(
            popup,
            text=f"Time: {reminder['time_str']}",
            font=("Consolas", 12, "bold"),
            bg="#161b22",
            fg="#58a6ff"
        ).pack(pady=2)

        tk.Label(
            popup,
            text=f"Subject: {reminder['subject']}",
            font=("Segoe UI", 12, "bold"),
            bg="#161b22",
            fg="#f0f6fc",
            wraplength=320
        ).pack(pady=(4, 14))

        tk.Button(
            popup,
            text="Dismiss",
            font=("Segoe UI", 10, "bold"),
            bg="#238636",
            fg="white",
            activebackground="#2ea043",
            activeforeground="white",
            bd=0,
            padx=18,
            pady=6,
            cursor="hand2",
            command=popup.destroy
        ).pack()

    def check_reminders_loop(self):
        now = datetime.now()
        updated = False

        for r in self.reminders:
            if not r["triggered"] and now >= r["target_dt"]:
                r["triggered"] = True
                updated = True
                self.show_popup_notification(r)

        if updated:
            self.refresh_listbox()

        self.check_job = self.root.after(1000, self.check_reminders_loop)


if __name__ == "__main__":
    root = tk.Tk()
    app = ClockReminderApp(root)
    root.mainloop()