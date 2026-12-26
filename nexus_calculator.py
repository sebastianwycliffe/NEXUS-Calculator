import ast
import math
import operator
import tkinter as tk
from tkinter import messagebox

try:
    import customtkinter as ctk
except ImportError:
    raise SystemExit("Install the interface library first: pip install customtkinter")

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#0B1020"
PANEL = "#111A2E"
DISPLAY = "#080D18"
ACCENT = "#4F8CFF"
TEXT = "#F4F7FC"
MUTED = "#8B98AD"
DANGER = "#E45B70"


class SafeMath:
    """Evaluate arithmetic expressions without Python's eval()."""

    BIN_OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
    }
    UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
    FUNCTIONS = {
        "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos,
        "tan": math.tan, "log": math.log10, "ln": math.log,
        "abs": abs, "factorial": math.factorial,
    }
    CONSTANTS = {"pi": math.pi, "e": math.e}

    @classmethod
    def evaluate(cls, expression):
        expression = expression.replace("×", "*").replace("÷", "/").replace("^", "**")
        tree = ast.parse(expression, mode="eval")
        return cls._visit(tree.body)

    @classmethod
    def _visit(cls, node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in cls.BIN_OPS:
            left, right = cls._visit(node.left), cls._visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent is too large")
            return cls.BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in cls.UNARY_OPS:
            return cls.UNARY_OPS[type(node.op)](cls._visit(node.operand))
        if isinstance(node, ast.Name) and node.id in cls.CONSTANTS:
            return cls.CONSTANTS[node.id]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name not in cls.FUNCTIONS or len(node.args) != 1 or node.keywords:
                raise ValueError("Unsupported function")
            value = cls._visit(node.args[0])
            if name == "factorial" and (value < 0 or int(value) != value or value > 170):
                raise ValueError("Factorial requires an integer from 0 to 170")
            return cls.FUNCTIONS[name](value)
        raise ValueError("Invalid expression")


class NexusCalculator(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("NEXUS Calculator")
        self.geometry("900x650")
        self.minsize(760, 560)
        self.configure(fg_color=BG)

        self.expression = ""
        self.answer = ""
        self.history = []
        self.memory = 0.0
        self.degrees = True

        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_calculator()
        self._build_history()
        self.bind_all("<Key>", self._on_key)
        self._refresh()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(20, 10))
        ctk.CTkLabel(header, text="NEXUS", font=("Segoe UI", 25, "bold"),
                     text_color=TEXT).pack(side="left")
        ctk.CTkLabel(header, text="SCIENTIFIC CALCULATOR", font=("Segoe UI", 10, "bold"),
                     text_color=MUTED).pack(side="left", padx=12, pady=(8, 0))
        self.mode_btn = ctk.CTkButton(
            header, text="DEG", width=65, height=30, corner_radius=9,
            fg_color=PANEL, hover_color="#1B2943", command=self._toggle_mode
        )
        self.mode_btn.pack(side="right")

    def _build_calculator(self):
        main = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=20)
        main.grid(row=1, column=0, sticky="nsew", padx=(24, 12), pady=(8, 22))
        main.grid_columnconfigure(tuple(range(5)), weight=1)
        main.grid_rowconfigure(1, weight=1)

        display = ctk.CTkFrame(main, fg_color=DISPLAY, corner_radius=15)
        display.grid(row=0, column=0, columnspan=5, sticky="ew", padx=16, pady=16)
        self.expression_label = ctk.CTkLabel(
            display, text="", anchor="e", font=("Segoe UI", 17),
            text_color=MUTED, height=35
        )
        self.expression_label.pack(fill="x", padx=16, pady=(10, 0))
        self.result_label = ctk.CTkLabel(
            display, text="0", anchor="e", font=("Segoe UI", 34, "bold"),
            text_color=TEXT, height=58
        )
        self.result_label.pack(fill="x", padx=16, pady=(0, 8))

        buttons = [
            [("AC", "clear"), ("⌫", "back"), ("(", "("), (")", ")"), ("÷", "÷")],
            [("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("√", "sqrt("), ("×", "×")],
            [("7", "7"), ("8", "8"), ("9", "9"), ("x²", "^2"), ("−", "-")],
            [("4", "4"), ("5", "5"), ("6", "6"), ("log", "log("), ("+", "+")],
            [("1", "1"), ("2", "2"), ("3", "3"), ("ln", "ln("), ("%", "%")],
            [("±", "sign"), ("0", "0"), (".", "."), ("π", "pi"), ("=", "equals")],
        ]
        for r, row in enumerate(buttons):
            for c, (label, action) in enumerate(row):
                is_equal = action == "equals"
                is_clear = action == "clear"
                color = ACCENT if is_equal else (DANGER if is_clear else "#1B2943")
                hover = "#3975E8" if is_equal else ("#C84960" if is_clear else "#263958")
                btn = ctk.CTkButton(
                    main, text=label, height=52, corner_radius=12,
                    font=("Segoe UI", 16, "bold" if is_equal else "normal"),
                    fg_color=color, hover_color=hover, text_color=TEXT,
                    command=lambda a=action: self._press(a)
                )
                btn.grid(row=r + 1, column=c, sticky="nsew", padx=5, pady=5)

        memory = ctk.CTkFrame(main, fg_color="transparent")
        memory.grid(row=7, column=0, columnspan=5, sticky="ew", padx=8, pady=(5, 12))
        for label, action in [("MC", "mc"), ("MR", "mr"), ("M+", "mplus"), ("M−", "mminus"), ("COPY", "copy")]:
            ctk.CTkButton(
                memory, text=label, height=30, corner_radius=8,
                fg_color="#17243B", hover_color="#263958",
                font=("Segoe UI", 11, "bold"),
                command=lambda a=action: self._press(a)
            ).pack(side="left", expand=True, fill="x", padx=3)

    def _build_history(self):
        panel = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=20, width=230)
        panel.grid(row=1, column=1, sticky="nsew", padx=(12, 24), pady=(8, 22))
        panel.grid_propagate(False)
        ctk.CTkLabel(panel, text="HISTORY", font=("Segoe UI", 13, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=16, pady=(18, 4))
        ctk.CTkLabel(panel, text="Your recent calculations", font=("Segoe UI", 10),
                     text_color=MUTED).pack(anchor="w", padx=16, pady=(0, 12))
        self.history_box = ctk.CTkScrollableFrame(panel, fg_color="transparent")
        self.history_box.pack(fill="both", expand=True, padx=8, pady=4)
        ctk.CTkButton(panel, text="Clear history", height=32, fg_color="#1B2943",
                      hover_color="#263958", command=self._clear_history).pack(
                          fill="x", padx=12, pady=12)

    def _toggle_mode(self):
        self.degrees = not self.degrees
        self.mode_btn.configure(text="DEG" if self.degrees else "RAD")

    def _prepare_expression(self):
        expr = self.expression.replace("π", "pi")
        if self.degrees:
            # Convert the argument of trig functions from degrees to radians.
            for fn in ("sin", "cos", "tan"):
                expr = expr.replace(fn + "(", fn + "((")
                # Closing parentheses are balanced by wrapping the full expression below
                # only for simple single-argument entries; use RAD for compound expressions.
            # For reliable DEG mode, transform direct function calls using a safe AST layer.
            expr = self._convert_trig_degrees(expr)
        return expr

    @staticmethod
    def _convert_trig_degrees(expr):
        # Replace sin(x), cos(x), tan(x) with the equivalent function call in radians.
        for fn in ("sin", "cos", "tan"):
            start = 0
            token = fn + "(("
            while True:
                i = expr.find(token, start)
                if i < 0:
                    break
                depth, j = 1, i + len(fn) + 2
                while j < len(expr) and depth:
                    if expr[j] == "(":
                        depth += 1
                    elif expr[j] == ")":
                        depth -= 1
                    j += 1
                if depth == 0:
                    inner = expr[i + len(fn) + 2:j - 1]
                    expr = expr[:i] + fn + "(math.radians(" + inner + "))" + expr[j:]
                    start = i + len(fn) + 20
                else:
                    break
        return expr

    def _calculate(self):
        expr = self.expression.replace("π", "pi").replace("×", "*").replace("÷", "/")
        if not expr.strip():
            return None
        # Convert trig calls in DEG mode without evaluating arbitrary Python.
        if self.degrees:
            expr = self._degree_transform(expr)
        value = SafeMath.evaluate(expr)
        if isinstance(value, complex) or not math.isfinite(float(value)):
            raise ValueError("Result is outside the supported range")
        return value

    @staticmethod
    def _degree_transform(expr):
        # Parse and transform trig calls by converting their numeric argument.
        class DegreeTransformer(ast.NodeTransformer):
            def visit_Call(self, node):
                self.generic_visit(node)
                if isinstance(node.func, ast.Name) and node.func.id in ("sin", "cos", "tan"):
                    node.args[0] = ast.Call(
                        func=ast.Name(id="radians", ctx=ast.Load()),
                        args=[node.args[0]], keywords=[]
                    )
                return node
        tree = ast.parse(expr, mode="eval")
        tree = DegreeTransformer().visit(tree)
        ast.fix_missing_locations(tree)
        # SafeMath supports radians through a private, controlled function.
        SafeMath.FUNCTIONS["radians"] = math.radians
        return ast.unparse(tree.body)

    def _press(self, action):
        try:
            if action == "clear":
                self.expression = ""
                self.answer = ""
            elif action == "back":
                self.expression = self.expression[:-1]
            elif action == "equals":
                self._equals()
            elif action == "sign":
                if self.expression:
                    self.expression = f"-({self.expression})"
            elif action == "mc":
                self.memory = 0.0
            elif action == "mr":
                self.expression += str(self.memory)
            elif action in ("mplus", "mminus"):
                value = self._calculate()
                if value is None:
                    value = float(self.answer or 0)
                self.memory += value if action == "mplus" else -value
            elif action == "copy":
                value = self.answer or self.expression
                self.clipboard_clear()
                self.clipboard_append(value)
            elif action == "%":
                self.expression += "/100"
            elif action == "^2":
                self.expression += "**2"
            else:
                self.expression += action
        except ZeroDivisionError:
            self._show_error("Cannot divide by zero")
        except Exception as exc:
            self._show_error(str(exc) if str(exc) else "Invalid expression")
        self._refresh()

    def _equals(self):
        value = self._calculate()
        if value is None:
            return
        formatted = self._format(value)
        old = self.expression
        self.answer = formatted
        self.history.insert(0, (old, formatted))
        self.history = self.history[:40]
        self.expression = formatted
        self._render_history()

    @staticmethod
    def _format(value):
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return f"{value:.12g}"

    def _show_error(self, message):
        self.result_label.configure(text="Error", text_color=DANGER)
        self.expression_label.configure(text=message[:65])

    def _refresh(self):
        self.expression_label.configure(text=self.expression or " ")
        self.result_label.configure(text=self.answer if self.answer and self.expression == self.answer else "0",
                                     text_color=TEXT)

    def _render_history(self):
        for child in self.history_box.winfo_children():
            child.destroy()
        for expr, result in self.history:
            item = ctk.CTkButton(
                self.history_box, text=f"{expr}\n= {result}", anchor="w",
                height=55, fg_color="#17243B", hover_color="#263958",
                font=("Segoe UI", 11), command=lambda e=expr: self._load_history(e)
            )
            item.pack(fill="x", padx=3, pady=4)

    def _load_history(self, expression):
        self.expression = expression
        self.answer = ""
        self._refresh()

    def _clear_history(self):
        self.history.clear()
        self._render_history()

    def _on_key(self, event):
        char = event.char
        if char in "0123456789.+-*/()%":
            self._press(char)
        elif event.keysym in ("Return", "KP_Enter"):
            self._press("equals")
        elif event.keysym == "BackSpace":
            self._press("back")
        elif event.keysym == "Escape":
            self._press("clear")


if __name__ == "__main__":
    app = NexusCalculator()
    app.mainloop()