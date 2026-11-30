import ast
import operator
import tkinter as tk


class DigitalCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Digital Calculator")
        self.root.geometry("340x480")
        self.root.resizable(False, False)
        self.root.configure(bg="#0d1117")

        self.expression = ""
        self.just_evaluated = False
        self.history_text = tk.StringVar(value="")
        self.display_text = tk.StringVar(value="0")

        # Safe operators for evaluating expressions
        self.operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Mod: operator.mod,
            ast.Pow: operator.pow,
            ast.USub: operator.neg,
            ast.UAdd: operator.pos,
        }

        self.build_display()
        self.build_buttons()
        self.bind_keyboard()

    def build_display(self):
        display_frame = tk.Frame(self.root, bg="#161b22", padx=14, pady=14)
        display_frame.pack(fill=tk.X, padx=12, pady=(14, 10))

        history_label = tk.Label(
            display_frame,
            textvariable=self.history_text,
            font=("Consolas", 11),
            bg="#161b22",
            fg="#8b949e",
            anchor="e"
        )
        history_label.pack(fill=tk.X)

        main_display = tk.Label(
            display_frame,
            textvariable=self.display_text,
            font=("Consolas", 28, "bold"),
            bg="#161b22",
            fg="#58a6ff",
            anchor="e"
        )
        main_display.pack(fill=tk.X, pady=(6, 0))

    def build_buttons(self):
        btn_frame = tk.Frame(self.root, bg="#0d1117")
        btn_frame.pack(expand=True, fill=tk.BOTH, padx=12, pady=(0, 12))

        buttons = [
            ["C", "DEL", "%", "/"],
            ["7", "8", "9", "*"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["00", "0", ".", "="],
        ]

        for r, row in enumerate(buttons):
            btn_frame.rowconfigure(r, weight=1)
            for c, char in enumerate(row):
                btn_frame.columnconfigure(c, weight=1)

                if char == "=":
                    bg_color, fg_color, active_bg = "#238636", "#ffffff", "#2ea043"
                elif char in {"C", "DEL"}:
                    bg_color, fg_color, active_bg = "#da3633", "#ffffff", "#f85149"
                elif char in {"/", "*", "-", "+", "%"}:
                    bg_color, fg_color, active_bg = "#1f6feb", "#ffffff", "#388bfd"
                else:
                    bg_color, fg_color, active_bg = "#21262d", "#f0f6fc", "#30363d"

                btn = tk.Button(
                    btn_frame,
                    text=char,
                    font=("Segoe UI", 15, "bold"),
                    bg=bg_color,
                    fg=fg_color,
                    activebackground=active_bg,
                    activeforeground="#ffffff",
                    bd=0,
                    relief=tk.FLAT,
                    cursor="hand2",
                    command=lambda val=char: self.on_button_click(val)
                )
                btn.grid(row=r, column=c, sticky="nsew", padx=4, pady=4)

    def bind_keyboard(self):
        self.root.bind("<Key>", self.on_key_press)
        self.root.bind("<Return>", lambda event: self.on_button_click("="))
        self.root.bind("<BackSpace>", lambda event: self.on_button_click("DEL"))
        self.root.bind("<Escape>", lambda event: self.on_button_click("C"))

    def on_key_press(self, event):
        if event.char in "0123456789+-*/.%":
            self.on_button_click(event.char)

    def safe_eval(self, expr):
        node = ast.parse(expr, mode="eval").body

        def _eval(n):
            if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
                return n.value
            if isinstance(n, ast.BinOp) and type(n.op) in self.operators:
                return self.operators[type(n.op)](_eval(n.left), _eval(n.right))
            if isinstance(n, ast.UnaryOp) and type(n.op) in self.operators:
                return self.operators[type(n.op)](_eval(n.operand))
            raise ValueError("Invalid expression")

        return _eval(node)

    def on_button_click(self, char):
        operators_set = {"+", "-", "*", "/", "%"}

        if char == "C":
            self.expression = ""
            self.just_evaluated = False
            self.history_text.set("")
            self.display_text.set("0")

        elif char == "DEL":
            if self.just_evaluated:
                # Clear result if DEL is pressed right after '='
                self.expression = ""
                self.just_evaluated = False
                self.history_text.set("")
                self.display_text.set("0")
            else:
                self.expression = self.expression[:-1]
                self.display_text.set(self.expression if self.expression else "0")

        elif char == "=":
            if not self.expression:
                return
            try:
                result = self.safe_eval(self.expression)
                if isinstance(result, float) and result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 8)

                self.history_text.set(f"{self.expression} =")
                self.expression = str(result)
                self.display_text.set(self.expression)
                self.just_evaluated = True
            except ZeroDivisionError:
                self.history_text.set(self.expression)
                self.expression = ""
                self.just_evaluated = False
                self.display_text.set("Cannot divide by 0")
            except Exception:
                self.history_text.set(self.expression)
                self.expression = ""
                self.just_evaluated = False
                self.display_text.set("Error")

        elif char in operators_set:
            # Continue operation using previous result after '='
            self.just_evaluated = False
            if not self.expression:
                if char == "-":
                    self.expression = "-"
                    self.display_text.set(self.expression)
                return

            if self.expression[-1] in operators_set:
                self.expression = self.expression[:-1] + char
            else:
                self.expression += char
            self.display_text.set(self.expression)

        else:
            # Number or decimal pressed right after '=' -> start fresh operation
            if self.just_evaluated:
                self.history_text.set("")
                if char == ".":
                    self.expression = "0."
                elif char == "00":
                    self.expression = "0"
                else:
                    self.expression = char
                self.just_evaluated = False
            else:
                if self.expression == "" and char == ".":
                    self.expression = "0."
                elif self.expression == "" and char == "00":
                    self.expression = "0"
                else:
                    self.expression += char

            self.display_text.set(self.expression)


if __name__ == "__main__":
    root = tk.Tk()
    app = DigitalCalculator(root)
    root.mainloop()