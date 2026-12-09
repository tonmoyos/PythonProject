import tkinter as tk
import ctypes
import pyautogui

class FloatingRefreshApp:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        
        # ছোট ও কমপ্যাক্ট সাইজ (44x44)
        screen_width = self.root.winfo_screenwidth()
        self.size = 44
        self.root.geometry(f"{self.size}x{self.size}+{screen_width - 62}+300")
        
        # ট্রান্সপারেন্ট ব্যাকগ্রাউন্ড
        self.bg_color = "#000001"
        self.root.config(bg=self.bg_color)
        self.root.wm_attributes("-transparentcolor", self.bg_color)

        self.canvas = tk.Canvas(
            self.root, width=self.size, height=self.size, 
            bg=self.bg_color, highlightthickness=0
        )
        self.canvas.pack()

        # কালার প্যালেট (ডার্ক গ্লাস/নিওন অ্যাকসেন্ট লুক)
        self.normal_fill = "#181C24"
        self.hover_fill = "#222936"
        self.active_fill = "#00B4D8"
        self.ring_color = "#00D8FF"
        self.arrow_color = "#E0FBFC"

        # বাইরের আউটার রিং
        self.outer_ring = self.canvas.create_oval(
            2, 2, self.size - 2, self.size - 2,
            fill=self.normal_fill, outline=self.ring_color, width=1.5
        )

        # ছোট কাস্টম রিফ্রেশ লোগো
        self.logo_items = []
        self.draw_custom_logo(self.arrow_color)

        # ইভেন্ট বাইন্ডিং
        self.canvas.bind("<Enter>", self.on_enter)
        self.canvas.bind("<Leave>", self.on_leave)
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.quit_app)

        self._drag_data = {"x": 0, "y": 0, "moved": False}

    def draw_custom_logo(self, color):
        # আগের লোগো থাকলে মুছে ফেলা
        for item in self.logo_items:
            self.canvas.delete(item)
        self.logo_items.clear()

        # উপরের আর্ক (44x44 বাটনের মাঝখানে আনুপাতিকভাবে বসানো)
        top_arc = self.canvas.create_arc(
            11, 11, 33, 33, start=20, extent=135,
            style=tk.ARC, outline=color, width=2
        )
        # উপরের অ্যারো হেড
        top_arrow = self.canvas.create_polygon(
            10.5, 15, 15, 17, 12.5, 10.5,
            fill=color, outline=color
        )

        # নিচের আর্ক
        bottom_arc = self.canvas.create_arc(
            11, 11, 33, 33, start=200, extent=135,
            style=tk.ARC, outline=color, width=2
        )
        # নিচের অ্যারো হেড
        bottom_arrow = self.canvas.create_polygon(
            33.5, 29, 29, 27, 31.5, 33.5,
            fill=color, outline=color
        )

        self.logo_items.extend([top_arc, top_arrow, bottom_arc, bottom_arrow])

    def on_enter(self, event):
        if not self._drag_data["moved"]:
            self.canvas.itemconfig(self.outer_ring, fill=self.hover_fill, width=2)
            self.draw_custom_logo("#48CAE4")

    def on_leave(self, event):
        self.canvas.itemconfig(self.outer_ring, fill=self.normal_fill, width=1.5)
        self.draw_custom_logo(self.arrow_color)

    def on_press(self, event):
        self._drag_data["x"] = event.x
        self._drag_data["y"] = event.y
        self._drag_data["moved"] = False
        self.canvas.itemconfig(self.outer_ring, fill=self.active_fill)
        self.draw_custom_logo("#03045E")

    def on_drag(self, event):
        dx = event.x - self._drag_data["x"]
        dy = event.y - self._drag_data["y"]
        if abs(dx) > 3 or abs(dy) > 3:
            self._drag_data["moved"] = True
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        self.root.geometry(f"+{x}+{y}")

    def on_release(self, event):
        self.canvas.itemconfig(self.outer_ring, fill=self.hover_fill)
        self.draw_custom_logo(self.arrow_color)
        if not self._drag_data["moved"]:
            self.refresh_desktop()

    def refresh_desktop(self):
        # ১. উইন্ডোজ শেল রিফ্রেশ
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        
        # ২. ডেস্কটপ ফোকাস করে F5 প্রেস
        try:
            hwnd = ctypes.windll.user32.FindWindowW("Progman", None)
            if hwnd:
                ctypes.windll.user32.SetForegroundWindow(hwnd)
            pyautogui.press('f5')
        except Exception:
            pass

    def quit_app(self, event):
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = FloatingRefreshApp(root)
    root.mainloop()