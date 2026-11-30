


import ast
import math
import operator
import tkinter as tk
from tkinter import ttk, messagebox


class ScientificMatrixCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Scientific & Matrix Calculator")
        self.root.geometry("460x560")
        self.root.resizable(False, False)
        self.root.configure(bg="#0d1117")

        self.angle_mode = tk.StringVar(value="DEG")  # DEG or RAD
        self.expression = ""
        self.just_evaluated = False
        self.history_text = tk.StringVar(value="")
        self.display_text = tk.StringVar(value="0")

        self.bin_ops = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Mod: operator.mod,
            ast.Pow: operator.pow,
        }
        self.unary_ops = {
            ast.UAdd: operator.pos,
            ast.USub: operator.neg,
        }

        self.setup_styles()
        self.build_notebook()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background="#0d1117", borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background="#161b22",
            foreground="#c9d1d9",
            padding=[14, 8],
            font=("Segoe UI", 10, "bold")
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#1f6feb")],
            foreground=[("selected", "#ffffff")]
        )

    def build_notebook(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(expand=True, fill=tk.BOTH, padx=8, pady=8)

        self.sci_tab = tk.Frame(notebook, bg="#0d1117")
        self.matrix_tab = tk.Frame(notebook, bg="#0d1117")

        notebook.add(self.sci_tab, text="Scientific")
        notebook.add(self.matrix_tab, text="Matrix")

        self.build_scientific_tab()
        self.build_matrix_tab()

    # =========================================================
    # TAB 1: SCIENTIFIC & ARITHMETIC CALCULATOR
    # =========================================================
    def build_scientific_tab(self):
        top_bar = tk.Frame(self.sci_tab, bg="#0d1117")
        top_bar.pack(fill=tk.X, padx=10, pady=(6, 2))

        tk.Label(
            top_bar,
            text="Angle Mode:",
            font=("Segoe UI", 9, "bold"),
            bg="#0d1117",
            fg="#8b949e"
        ).pack(side=tk.LEFT)

        mode_btn = tk.Button(
            top_bar,
            textvariable=self.angle_mode,
            font=("Consolas", 9, "bold"),
            bg="#21262d",
            fg="#58a6ff",
            activebackground="#30363d",
            activeforeground="#ffffff",
            bd=0,
            padx=10,
            pady=2,
            cursor="hand2",
            command=self.toggle_angle_mode
        )
        mode_btn.pack(side=tk.LEFT, padx=(6, 0))

        # Display Box
        disp_frame = tk.Frame(self.sci_tab, bg="#161b22", padx=12, pady=10)
        disp_frame.pack(fill=tk.X, padx=10, pady=(4, 8))

        tk.Label(
            disp_frame,
            textvariable=self.history_text,
            font=("Consolas", 10),
            bg="#161b22",
            fg="#8b949e",
            anchor="e"
        ).pack(fill=tk.X)

        tk.Label(
            disp_frame,
            textvariable=self.display_text,
            font=("Consolas", 24, "bold"),
            bg="#161b22",
            fg="#58a6ff",
            anchor="e"
        ).pack(fill=tk.X, pady=(4, 0))

        # Scientific Function Row
        sci_frame = tk.Frame(self.sci_tab, bg="#0d1117")
        sci_frame.pack(fill=tk.X, padx=10, pady=(0, 6))

        sci_buttons = [
            ("sin", "sin("),
            ("cos", "cos("),
            ("tan", "tan("),
            ("sqrt", "sqrt("),
            ("log", "log10("),
            ("ln", "log("),
        ]
        for idx, (label, token) in enumerate(sci_buttons):
            sci_frame.columnconfigure(idx, weight=1)
            tk.Button(
                sci_frame,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bg="#1f2937",
                fg="#79c0ff",
                activebackground="#374151",
                activeforeground="#ffffff",
                bd=0,
                pady=6,
                cursor="hand2",
                command=lambda t=token: self.insert_token(t)
            ).grid(row=0, column=idx, sticky="nsew", padx=2, pady=2)

        # Extra constants & parentheses row
        extra_frame = tk.Frame(self.sci_tab, bg="#0d1117")
        extra_frame.pack(fill=tk.X, padx=10, pady=(0, 6))

        extra_buttons = [
            ("(", "("),
            (")", ")"),
            ("pi", "pi"),
            ("e", "e"),
            ("x^y", "**"),
        ]
        for idx, (label, token) in enumerate(extra_buttons):
            extra_frame.columnconfigure(idx, weight=1)
            tk.Button(
                extra_frame,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bg="#1f2937",
                fg="#a5d6ff",
                activebackground="#374151",
                activeforeground="#ffffff",
                bd=0,
                pady=5,
                cursor="hand2",
                command=lambda t=token: self.insert_token(t)
            ).grid(row=0, column=idx, sticky="nsew", padx=2, pady=2)

        # Main Keypad
        pad_frame = tk.Frame(self.sci_tab, bg="#0d1117")
        pad_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=(0, 8))

        rows = [
            ["C", "DEL", "%", "/"],
            ["7", "8", "9", "*"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["00", "0", ".", "="],
        ]

        for r, row in enumerate(rows):
            pad_frame.rowconfigure(r, weight=1)
            for c, char in enumerate(row):
                pad_frame.columnconfigure(c, weight=1)

                if char == "=":
                    bg, fg, abg = "#238636", "#ffffff", "#2ea043"
                elif char in {"C", "DEL"}:
                    bg, fg, abg = "#da3633", "#ffffff", "#f85149"
                elif char in {"/", "*", "-", "+", "%"}:
                    bg, fg, abg = "#1f6feb", "#ffffff", "#388bfd"
                else:
                    bg, fg, abg = "#21262d", "#f0f6fc", "#30363d"

                tk.Button(
                    pad_frame,
                    text=char,
                    font=("Segoe UI", 14, "bold"),
                    bg=bg,
                    fg=fg,
                    activebackground=abg,
                    activeforeground="#ffffff",
                    bd=0,
                    cursor="hand2",
                    command=lambda val=char: self.on_pad_click(val)
                ).grid(row=r, column=c, sticky="nsew", padx=3, pady=3)

    def toggle_angle_mode(self):
        self.angle_mode.set("RAD" if self.angle_mode.get() == "DEG" else "DEG")

    def _trig_wrapper(self, func):
        def _inner(x):
            val = math.radians(x) if self.angle_mode.get() == "DEG" else x
            res = func(val)
            if abs(res) < 1e-12:
                return 0.0
            return res
        return _inner

    def _safe_math_eval(self, expr):
        allowed_funcs = {
            "sin": self._trig_wrapper(math.sin),
            "cos": self._trig_wrapper(math.cos),
            "tan": self._trig_wrapper(math.tan),
            "sqrt": math.sqrt,
            "log10": math.log10,
            "log": math.log,
        }
        allowed_consts = {
            "pi": math.pi,
            "e": math.e,
        }

        node = ast.parse(expr, mode="eval").body

        def _eval(n):
            if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
                return n.value
            if isinstance(n, ast.Name) and n.id in allowed_consts:
                return allowed_consts[n.id]
            if isinstance(n, ast.BinOp) and type(n.op) in self.bin_ops:
                return self.bin_ops[type(n.op)](_eval(n.left), _eval(n.right))
            if isinstance(n, ast.UnaryOp) and type(n.op) in self.unary_ops:
                return self.unary_ops[type(n.op)](_eval(n.operand))
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                fname = n.func.id
                if fname in allowed_funcs and len(n.args) == 1 and not n.keywords:
                    return allowed_funcs[fname](_eval(n.args[0]))
            raise ValueError("Invalid expression")

        return _eval(node)

    def insert_token(self, token):
        if self.just_evaluated and token not in {"+", "-", "*", "/", "%", "**"}:
            self.expression = ""
            self.history_text.set("")
        self.just_evaluated = False
        self.expression += token
        self.display_text.set(self.expression)

    def on_pad_click(self, char):
        operators_set = {"+", "-", "*", "/", "%", "**"}

        if char == "C":
            self.expression = ""
            self.just_evaluated = False
            self.history_text.set("")
            self.display_text.set("0")

        elif char == "DEL":
            if self.just_evaluated:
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
                result = self._safe_math_eval(self.expression)
                if isinstance(result, float) and result.is_integer():
                    result = int(result)
                elif isinstance(result, float):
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
            self.just_evaluated = False
            if not self.expression:
                if char == "-":
                    self.expression = "-"
                    self.display_text.set(self.expression)
                return
            if self.expression[-1] in "+-*/%":
                self.expression = self.expression[:-1] + char
            else:
                self.expression += char
            self.display_text.set(self.expression)

        else:
            if self.just_evaluated:
                self.history_text.set("")
                self.expression = "0." if char == "." else ("0" if char == "00" else char)
                self.just_evaluated = False
            else:
                if self.expression == "" and char == ".":
                    self.expression = "0."
                elif self.expression == "" and char == "00":
                    self.expression = "0"
                else:
                    self.expression += char
            self.display_text.set(self.expression)

    # =========================================================
    # TAB 2: MATRIX CALCULATOR (2x2 & 3x3)
    # =========================================================
    def build_matrix_tab(self):
        ctrl_frame = tk.Frame(self.matrix_tab, bg="#0d1117")
        ctrl_frame.pack(fill=tk.X, padx=10, pady=(6, 6))

        tk.Label(
            ctrl_frame,
            text="Matrix Size:",
            font=("Segoe UI", 10, "bold"),
            bg="#0d1117",
            fg="#c9d1d9"
        ).pack(side=tk.LEFT)

        self.mat_size_var = tk.StringVar(value="2x2")
        size_box = ttk.Combobox(
            ctrl_frame,
            textvariable=self.mat_size_var,
            values=["2x2", "3x3"],
            width=6,
            state="readonly"
        )
        size_box.pack(side=tk.LEFT, padx=(6, 12))
        size_box.bind("<<ComboboxSelected>>", lambda e: self.rebuild_matrix_inputs())

        tk.Button(
            ctrl_frame,
            text="Clear Matrices",
            font=("Segoe UI", 9, "bold"),
            bg="#30363d",
            fg="#f0f6fc",
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.clear_matrices
        ).pack(side=tk.RIGHT)

        self.grids_container = tk.Frame(self.matrix_tab, bg="#0d1117")
        self.grids_container.pack(fill=tk.X, padx=10, pady=4)

        # Operation Buttons
        ops_frame = tk.Frame(self.matrix_tab, bg="#0d1117")
        ops_frame.pack(fill=tk.X, padx=10, pady=6)

        operations = [
            ("A + B", lambda: self.compute_matrix_op("add")),
            ("A - B", lambda: self.compute_matrix_op("sub")),
            ("A x B", lambda: self.compute_matrix_op("mul")),
            ("Trans(A)", lambda: self.compute_matrix_op("trans_a")),
            ("Det(A)", lambda: self.compute_matrix_op("det_a")),
        ]
        for idx, (label, cmd) in enumerate(operations):
            ops_frame.columnconfigure(idx, weight=1)
            tk.Button(
                ops_frame,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bg="#1f6feb",
                fg="#ffffff",
                activebackground="#388bfd",
                activeforeground="#ffffff",
                bd=0,
                pady=6,
                cursor="hand2",
                command=cmd
            ).grid(row=0, column=idx, sticky="nsew", padx=2)

        # Result Area
        res_frame = tk.Frame(self.matrix_tab, bg="#161b22", padx=10, pady=8)
        res_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=(4, 10))

        tk.Label(
            res_frame,
            text="Matrix Result:",
            font=("Segoe UI", 10, "bold"),
            bg="#161b22",
            fg="#8b949e",
            anchor="w"
        ).pack(fill=tk.X)

        self.mat_result_box = tk.Text(
            res_frame,
            font=("Consolas", 11),
            bg="#0d1117",
            fg="#3fb950",
            relief=tk.FLAT,
            height=7,
            padx=8,
            pady=6,
            state=tk.DISABLED
        )
        self.mat_result_box.pack(expand=True, fill=tk.BOTH, pady=(4, 0))

        self.entries_a = []
        self.entries_b = []
        self.rebuild_matrix_inputs()

    def rebuild_matrix_inputs(self):
        for w in self.grids_container.winfo_children():
            w.destroy()

        n = 2 if self.mat_size_var.get() == "2x2" else 3
        self.entries_a = []
        self.entries_b = []

        left_box = tk.LabelFrame(
            self.grids_container,
            text="Matrix A",
            font=("Segoe UI", 9, "bold"),
            bg="#161b22",
            fg="#58a6ff",
            padx=8,
            pady=6
        )
        left_box.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(0, 5))

        right_box = tk.LabelFrame(
            self.grids_container,
            text="Matrix B",
            font=("Segoe UI", 9, "bold"),
            bg="#161b22",
            fg="#d29922",
            padx=8,
            pady=6
        )
        right_box.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(5, 0))

        for r in range(n):
            row_a, row_b = [], []
            for c in range(n):
                ea = tk.Entry(
                    left_box,
                    width=5,
                    font=("Consolas", 11),
                    bg="#0d1117",
                    fg="#f0f6fc",
                    insertbackground="#f0f6fc",
                    justify="center"
                )
                ea.grid(row=r, column=c, padx=3, pady=3)
                ea.insert(0, "0")
                row_a.append(ea)

                eb = tk.Entry(
                    right_box,
                    width=5,
                    font=("Consolas", 11),
                    bg="#0d1117",
                    fg="#f0f6fc",
                    insertbackground="#f0f6fc",
                    justify="center"
                )
                eb.grid(row=r, column=c, padx=3, pady=3)
                eb.insert(0, "0")
                row_b.append(eb)

            self.entries_a.append(row_a)
            self.entries_b.append(row_b)

    def read_matrix(self, entry_grid):
        mat = []
        for row in entry_grid:
            mat_row = []
            for cell in row:
                txt = cell.get().strip()
                if not txt:
                    raise ValueError("All matrix cells must contain numbers.")
                mat_row.append(float(txt))
            mat.append(mat_row)
        return mat

    def format_matrix(self, mat):
        lines = []
        for row in mat:
            formatted = [
                str(int(x)) if float(x).is_integer() else f"{round(float(x), 4)}"
                for x in row
            ]
            lines.append("[ " + "   ".join(f"{v:>7}" for v in formatted) + " ]")
        return "\n".join(lines)

    def determinant(self, mat):
        n = len(mat)
        if n == 1:
            return mat[0][0]
        if n == 2:
            return mat[0][0] * mat[1][1] - mat[0][1] * mat[1][0]
        det = 0.0
        for col in range(n):
            sub_mat = [r[:col] + r[col + 1:] for r in mat[1:]]
            sign = 1 if col % 2 == 0 else -1
            det += sign * mat[0][col] * self.determinant(sub_mat)
        return det

    def set_matrix_output(self, text):
        self.mat_result_box.config(state=tk.NORMAL)
        self.mat_result_box.delete("1.0", tk.END)
        self.mat_result_box.insert(tk.END, text)
        self.mat_result_box.config(state=tk.DISABLED)

    def clear_matrices(self):
        for row in self.entries_a:
            for cell in row:
                cell.delete(0, tk.END)
                cell.insert(0, "0")
        for row in self.entries_b:
            for cell in row:
                cell.delete(0, tk.END)
                cell.insert(0, "0")
        self.set_matrix_output("")

    def compute_matrix_op(self, op):
        try:
            a = self.read_matrix(self.entries_a)
            n = len(a)

            if op in {"add", "sub", "mul"}:
                b = self.read_matrix(self.entries_b)

            if op == "add":
                res = [[a[i][j] + b[i][j] for j in range(n)] for i in range(n)]
                self.set_matrix_output("A + B =\n" + self.format_matrix(res))

            elif op == "sub":
                res = [[a[i][j] - b[i][j] for j in range(n)] for i in range(n)]
                self.set_matrix_output("A - B =\n" + self.format_matrix(res))

            elif op == "mul":
                res = [
                    [sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)]
                    for i in range(n)
                ]
                self.set_matrix_output("A x B =\n" + self.format_matrix(res))

            elif op == "trans_a":
                res = [[a[j][i] for j in range(n)] for i in range(n)]
                self.set_matrix_output("Transpose(A) =\n" + self.format_matrix(res))

            elif op == "det_a":
                d = self.determinant(a)
                d_str = str(int(d)) if float(d).is_integer() else str(round(float(d), 6))
                self.set_matrix_output(f"Determinant(A) = {d_str}")

        except ValueError as err:
            messagebox.showwarning("Matrix Input Error", str(err))


if __name__ == "__main__":
    root = tk.Tk()
    app = ScientificMatrixCalculator(root)
    root.mainloop()