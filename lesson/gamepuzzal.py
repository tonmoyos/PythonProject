import random
import tkinter as tk
from tkinter import messagebox


LEVEL_CONFIG = {
    1:  {"size": 3, "shuffles": 12,  "max_moves": 35,  "time_limit": None},
    2:  {"size": 3, "shuffles": 20,  "max_moves": 50,  "time_limit": None},
    3:  {"size": 3, "shuffles": 32,  "max_moves": 70,  "time_limit": 90},
    4:  {"size": 3, "shuffles": 50,  "max_moves": 95,  "time_limit": 80},
    5:  {"size": 3, "shuffles": 80,  "max_moves": 120, "time_limit": 70},
    6:  {"size": 3, "shuffles": 120, "max_moves": 150, "time_limit": 60},
    7:  {"size": 4, "shuffles": 45,  "max_moves": 140, "time_limit": 150},
    8:  {"size": 4, "shuffles": 75,  "max_moves": 180, "time_limit": 135},
    9:  {"size": 4, "shuffles": 115, "max_moves": 220, "time_limit": 120},
    10: {"size": 4, "shuffles": 160, "max_moves": 260, "time_limit": 105},
}


class TenLevelPuzzleGame:
    def __init__(self, root):
        self.root = root
        self.root.title("10-Level Sliding Puzzle")
        self.root.resizable(False, False)

        self.current_level = 1
        self.unlocked_level = 1
        self.size = 3
        self.moves = 0
        self.max_moves = 35
        self.time_left = None
        self.timer_id = None
        self.board = []
        self.buttons = []

        # --- Top Bar: Level Selector & Restart ---
        top_frame = tk.Frame(root, padx=12, pady=10)
        top_frame.pack(fill=tk.X)

        tk.Label(top_frame, text="Level:", font=("Segoe UI", 11, "bold")).pack(side=tk.LEFT, padx=(0, 6))

        self.level_var = tk.StringVar(value="Level 1")
        self.level_menu = tk.OptionMenu(
            top_frame,
            self.level_var,
            *[f"Level {i}" for i in range(1, 11)],
            command=self.on_level_select
        )
        self.level_menu.config(font=("Segoe UI", 10), width=8)
        self.level_menu.pack(side=tk.LEFT, padx=(0, 10))

        self.unlocked_label = tk.Label(
            top_frame,
            text="Unlocked: 1/10",
            font=("Segoe UI", 10, "bold"),
            fg="#116329"
        )
        self.unlocked_label.pack(side=tk.LEFT, padx=(0, 12))

        tk.Button(
            top_frame,
            text="Restart Level",
            font=("Segoe UI", 10, "bold"),
            bg="#2ea043",
            fg="white",
            command=self.restart_level
        ).pack(side=tk.RIGHT)

        # --- Status Bar: Moves & Timer ---
        status_frame = tk.Frame(root, padx=12, pady=4)
        status_frame.pack(fill=tk.X)

        self.moves_label = tk.Label(
            status_frame,
            text="Moves: 0/35",
            font=("Segoe UI", 11, "bold"),
            fg="#1f6feb"
        )
        self.moves_label.pack(side=tk.LEFT)

        self.timer_label = tk.Label(
            status_frame,
            text="Time: Unlimited",
            font=("Segoe UI", 11, "bold"),
            fg="#cf222e"
        )
        self.timer_label.pack(side=tk.RIGHT)

        # --- Board Frame ---
        self.board_frame = tk.Frame(root, padx=12, pady=8)
        self.board_frame.pack()

        # --- Footer ---
        self.info_label = tk.Label(
            root,
            text="Complete the level within move and time limits to unlock the next level.",
            font=("Segoe UI", 9),
            fg="#57606a"
        )
        self.info_label.pack(pady=(2, 12))

        self.load_level(1)

    def cancel_timer(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def get_solved_board(self):
        total = self.size * self.size
        tiles = list(range(1, total)) + [0]
        return [tiles[i * self.size:(i + 1) * self.size] for i in range(self.size)]

    def find_empty(self, board):
        for r in range(self.size):
            for c in range(self.size):
                if board[r][c] == 0:
                    return r, c
        return 0, 0

    def shuffle_board(self, board, steps):
        empty_r, empty_c = self.find_empty(board)
        last_pos = None

        for _ in range(steps):
            neighbors = []
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = empty_r + dr, empty_c + dc
                if 0 <= nr < self.size and 0 <= nc < self.size and (nr, nc) != last_pos:
                    neighbors.append((nr, nc))

            nr, nc = random.choice(neighbors)
            board[empty_r][empty_c], board[nr][nc] = board[nr][nc], board[empty_r][empty_c]
            last_pos = (empty_r, empty_c)
            empty_r, empty_c = nr, nc

        if board == self.get_solved_board():
            return self.shuffle_board(board, steps + 2)
        return board

    def build_grid_ui(self):
        for widget in self.board_frame.winfo_children():
            widget.destroy()

        self.buttons = []
        font_size = 22 if self.size == 3 else 17
        btn_width = 5 if self.size == 3 else 4
        btn_height = 2

        for r in range(self.size):
            row_btns = []
            for c in range(self.size):
                btn = tk.Button(
                    self.board_frame,
                    text="",
                    font=("Consolas", font_size, "bold"),
                    width=btn_width,
                    height=btn_height,
                    command=lambda row=r, col=c: self.tile_clicked(row, col)
                )
                btn.grid(row=r, column=c, padx=4, pady=4)
                row_btns.append(btn)
            self.buttons.append(row_btns)

    def update_status_ui(self):
        self.moves_label.config(text=f"Moves: {self.moves}/{self.max_moves}")
        if self.time_left is None:
            self.timer_label.config(text="Time: Unlimited")
        else:
            mins, secs = divmod(max(0, self.time_left), 60)
            self.timer_label.config(text=f"Time: {mins:02d}:{secs:02d}")
        self.unlocked_label.config(text=f"Unlocked: {self.unlocked_level}/10")

    def update_board_ui(self):
        solved = self.get_solved_board()
        for r in range(self.size):
            for c in range(self.size):
                val = self.board[r][c]
                btn = self.buttons[r][c]
                if val == 0:
                    btn.config(text="", bg="#d0d7de", relief=tk.SUNKEN)
                elif val == solved[r][c]:
                    btn.config(text=str(val), bg="#dafbe1", fg="#116329", relief=tk.RAISED)
                else:
                    btn.config(text=str(val), bg="#f6f8fa", fg="#1f2328", relief=tk.RAISED)

    def start_countdown(self):
        self.cancel_timer()
        if self.time_left is None:
            return

        def tick():
            if self.time_left is None:
                return
            if self.time_left > 0:
                self.time_left -= 1
                self.update_status_ui()
                self.timer_id = self.root.after(1000, tick)
            else:
                self.fail_level("Time's up! You ran out of time.")

        self.timer_id = self.root.after(1000, tick)

    def fail_level(self, reason):
        self.cancel_timer()
        messagebox.showwarning("Level Failed", f"{reason}\nTry this level again!")
        self.load_level(self.current_level)

    def load_level(self, level_num):
        self.cancel_timer()
        cfg = LEVEL_CONFIG[level_num]

        self.current_level = level_num
        self.level_var.set(f"Level {level_num}")
        self.size = cfg["size"]
        self.moves = 0
        self.max_moves = cfg["max_moves"]
        self.time_left = cfg["time_limit"]

        self.board = self.shuffle_board(self.get_solved_board(), cfg["shuffles"])
        self.build_grid_ui()
        self.update_board_ui()
        self.update_status_ui()
        self.start_countdown()

    def on_level_select(self, choice):
        selected_num = int(choice.replace("Level ", ""))
        if selected_num > self.unlocked_level:
            messagebox.showinfo(
                "Level Locked",
                f"Complete Level {self.unlocked_level} first to unlock Level {selected_num}!"
            )
            self.level_var.set(f"Level {self.current_level}")
            return
        self.load_level(selected_num)

    def restart_level(self):
        self.load_level(self.current_level)

    def tile_clicked(self, r, c):
        if self.board[r][c] == 0:
            return

        empty_r, empty_c = self.find_empty(self.board)
        if abs(r - empty_r) + abs(c - empty_c) == 1:
            self.board[empty_r][empty_c], self.board[r][c] = self.board[r][c], self.board[empty_r][empty_c]
            self.moves += 1
            self.update_board_ui()
            self.update_status_ui()

            if self.board == self.get_solved_board():
                self.cancel_timer()
                if self.current_level < 10:
                    next_lvl = self.current_level + 1
                    if next_lvl > self.unlocked_level:
                        self.unlocked_level = next_lvl
                    messagebox.showinfo(
                        "Level Complete!",
                        f"Great job! You completed Level {self.current_level} in {self.moves} moves.\n"
                        f"Moving to Level {next_lvl}!"
                    )
                    self.load_level(next_lvl)
                else:
                    messagebox.showinfo(
                        "Champion!",
                        "Congratulations! You completed all 10 levels!"
                    )
                return

            if self.moves >= self.max_moves:
                self.fail_level("Move limit reached!")


if __name__ == "__main__":
    root = tk.Tk()
    app = TenLevelPuzzleGame(root)
    root.mainloop()