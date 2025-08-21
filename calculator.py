# calculator.py
import tkinter as tk
from tkinter import messagebox
import ast
import operator as op

# --- Safe evaluator (only arithmetic) ---
ALLOWED_BINOPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
    ast.FloorDiv: op.floordiv
}

def _eval_ast(node):
    """Recursively evaluate allowed AST nodes."""
    if isinstance(node, ast.BinOp):
        left = _eval_ast(node.left)
        right = _eval_ast(node.right)
        oper_type = type(node.op)
        if oper_type in ALLOWED_BINOPS:
            return ALLOWED_BINOPS[oper_type](left, right)
        raise ValueError("Operator not allowed")
    elif isinstance(node, ast.UnaryOp):
        val = _eval_ast(node.operand)
        if isinstance(node.op, ast.UAdd):
            return +val
        if isinstance(node.op, ast.USub):
            return -val
        raise ValueError("Unary operator not allowed")
    elif isinstance(node, ast.Constant):  # Python 3.8+
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric constants allowed")
    elif hasattr(ast, "Num") and isinstance(node, ast.Num):  # older Python
        return node.n
    else:
        raise ValueError("Expression contains unsupported elements")

def safe_eval(expr: str):
    """Evaluate arithmetic expression safely.
       Supports + - * / // % ** and parentheses.
    """
    if not expr or expr.strip() == "":
        raise ValueError("Empty expression")
    # normalize common unicode characters
    expr = expr.replace("×", "*").replace("÷", "/").replace("−", "-")
    parsed = ast.parse(expr, mode="eval")
    return _eval_ast(parsed.body)

# --- Tkinter UI ---
class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("OutriX — Basic Calculator")
        self.resizable(False, False)
        self._expr = ""          # current expression string
        self._history = []       # optional calc history

        self._build_ui()
        self._bind_keys()

    def _build_ui(self):
        # Display / entry
        self.display = tk.Entry(self, font=("Segoe UI", 20), bd=4, relief=tk.RIDGE, justify="right")
        self.display.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=6, pady=6)
        self.display.insert(0, "0")

        # Button layout (rows of 4)
        buttons = [
            ["C", "⌫", "(", ")"],
            ["7", "8", "9", "÷"],
            ["4", "5", "6", "×"],
            ["1", "2", "3", "−"],
            ["0", ".", "=", "+"]
        ]

        for r, row in enumerate(buttons, start=1):
            for c, ch in enumerate(row):
                b = tk.Button(self, text=ch, font=("Segoe UI", 16), width=5, height=2,
                              command=lambda ch=ch: self._on_button(ch))
                b.grid(row=r, column=c, padx=4, pady=4)

    def _bind_keys(self):
        # Digits and operators
        for key in "0123456789":
            self.bind(key, lambda e, k=key: self._append(k))
        for k in (".", "+", "-", "*", "/", "(", ")"):
            self.bind(k, lambda e, k=k: self._append(k))
        # some alternative keys
        self.bind("<Return>", lambda e: self._on_button("="))
        self.bind("<BackSpace>", lambda e: self._on_button("⌫"))
        self.bind("<Escape>", lambda e: self._on_button("C"))

    # UI actions
    def _on_button(self, ch):
        if ch == "C":
            self._clear()
        elif ch == "⌫":
            self._backspace()
        elif ch == "=":
            self._calculate()
        else:
            # map unicode symbols to python operators
            if ch == "×":
                ch = "*"
            elif ch == "÷":
                ch = "/"
            elif ch == "−":
                ch = "-"
            self._append(ch)

    def _append(self, s):
        if self.display.get() == "0" and s not in (".", "+", "-", "*", "/"):
            self.display.delete(0, tk.END)
            self.display.insert(0, s)
        else:
            self.display.insert(tk.END, s)

    def _clear(self):
        self.display.delete(0, tk.END)
        self.display.insert(0, "0")

    def _backspace(self):
        cur = self.display.get()
        if cur and cur != "0":
            new = cur[:-1]
            self.display.delete(0, tk.END)
            self.display.insert(0, new if new else "0")

    def _calculate(self):
        expr = self.display.get()
        try:
            res = safe_eval(expr)
        except ZeroDivisionError:
            messagebox.showerror("Error", "Division by zero")
            return
        except Exception:
            messagebox.showerror("Error", "Invalid expression")
            return

        # format result: drop trailing .0
        if isinstance(res, float) and res.is_integer():
            res = int(res)
        self._history.append((expr, res))
        self.display.delete(0, tk.END)
        self.display.insert(0, str(res))

if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
