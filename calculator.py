"""A small Tkinter calculator app with testable arithmetic logic."""

from __future__ import annotations

import operator
import tkinter as tk
from dataclasses import dataclass
from decimal import Decimal, DivisionByZero, InvalidOperation
from tkinter import ttk


@dataclass
class CalculatorState:
    """Track the current calculator entry and pending operation."""

    current: str = "0"
    stored_value: Decimal | None = None
    pending_operator: str | None = None
    should_reset_entry: bool = False


class CalculatorEngine:
    """Stateful calculator logic separated from the Tkinter user interface."""

    OPERATIONS = {
        "+": operator.add,
        "-": operator.sub,
        "×": operator.mul,
        "÷": operator.truediv,
    }

    def __init__(self) -> None:
        self.state = CalculatorState()

    @property
    def display(self) -> str:
        return self.state.current

    def clear(self) -> str:
        self.state = CalculatorState()
        return self.display

    def input_digit(self, digit: str) -> str:
        if digit not in "0123456789":
            raise ValueError("digit must be one of 0-9")

        if self.state.should_reset_entry or self.state.current == "0":
            self.state.current = digit
            self.state.should_reset_entry = False
        else:
            self.state.current += digit
        return self.display

    def input_decimal(self) -> str:
        if self.state.should_reset_entry:
            self.state.current = "0"
            self.state.should_reset_entry = False
        if "." not in self.state.current:
            self.state.current += "."
        return self.display

    def toggle_sign(self) -> str:
        if self.state.current.startswith("-"):
            self.state.current = self.state.current[1:]
        elif self.state.current != "0":
            self.state.current = f"-{self.state.current}"
        return self.display

    def percent(self) -> str:
        value = self._current_decimal() / Decimal("100")
        self.state.current = self._format_decimal(value)
        return self.display

    def set_operator(self, symbol: str) -> str:
        if symbol not in self.OPERATIONS:
            raise ValueError("unsupported operator")

        if self.state.pending_operator and not self.state.should_reset_entry:
            self.equals()

        self.state.stored_value = self._current_decimal()
        self.state.pending_operator = symbol
        self.state.should_reset_entry = True
        return self.display

    def equals(self) -> str:
        if not self.state.pending_operator or self.state.stored_value is None:
            return self.display

        left = self.state.stored_value
        right = self._current_decimal()
        operation = self.OPERATIONS[self.state.pending_operator]

        try:
            result = operation(left, right)
        except DivisionByZero:
            self.state.current = "Error"
            self.state.stored_value = None
            self.state.pending_operator = None
            self.state.should_reset_entry = True
            return self.display

        self.state.current = self._format_decimal(result)
        self.state.stored_value = None
        self.state.pending_operator = None
        self.state.should_reset_entry = True
        return self.display

    def backspace(self) -> str:
        if self.state.should_reset_entry or self.state.current == "Error":
            self.state.current = "0"
            self.state.should_reset_entry = False
        elif len(self.state.current) <= 1 or (
            self.state.current.startswith("-") and len(self.state.current) == 2
        ):
            self.state.current = "0"
        else:
            self.state.current = self.state.current[:-1]
        return self.display

    def _current_decimal(self) -> Decimal:
        try:
            return Decimal(self.state.current)
        except InvalidOperation:
            return Decimal("0")

    @staticmethod
    def _format_decimal(value: Decimal) -> str:
        if value == value.to_integral_value():
            return str(value.quantize(Decimal("1")))
        return format(value.normalize(), "f")


class CalculatorApp(ttk.Frame):
    """Tkinter UI for the calculator."""

    BUTTONS = [
        ("C", 0, 0), ("⌫", 0, 1), ("%", 0, 2), ("÷", 0, 3),
        ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("×", 1, 3),
        ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("-", 2, 3),
        ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("+", 3, 3),
        ("±", 4, 0), ("0", 4, 1), (".", 4, 2), ("=", 4, 3),
    ]

    def __init__(self, master: tk.Tk) -> None:
        super().__init__(master, padding=12)
        self.engine = CalculatorEngine()
        self.display_var = tk.StringVar(value=self.engine.display)
        self._build_widgets()
        self._bind_keyboard()

    def _build_widgets(self) -> None:
        self.grid(sticky="nsew")
        self.master.title("Python Calculator")
        self.master.resizable(False, False)

        display = ttk.Entry(
            self,
            textvariable=self.display_var,
            justify="right",
            font=("TkDefaultFont", 24),
            state="readonly",
            width=14,
        )
        display.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 10))

        for label, row, column in self.BUTTONS:
            button = ttk.Button(self, text=label, command=lambda value=label: self._press(value))
            button.grid(row=row + 1, column=column, sticky="nsew", padx=3, pady=3, ipadx=8, ipady=8)

        for index in range(4):
            self.columnconfigure(index, weight=1)

    def _bind_keyboard(self) -> None:
        for digit in "0123456789":
            self.master.bind(digit, lambda event, value=digit: self._press(value))
        key_map = {
            ".": ".",
            "+": "+",
            "-": "-",
            "*": "×",
            "/": "÷",
            "%": "%",
            "<Return>": "=",
            "<KP_Enter>": "=",
            "<BackSpace>": "⌫",
            "<Escape>": "C",
        }
        for key, label in key_map.items():
            self.master.bind(key, lambda event, value=label: self._press(value))

    def _press(self, label: str) -> None:
        if label.isdigit():
            value = self.engine.input_digit(label)
        elif label == ".":
            value = self.engine.input_decimal()
        elif label in CalculatorEngine.OPERATIONS:
            value = self.engine.set_operator(label)
        elif label == "=":
            value = self.engine.equals()
        elif label == "C":
            value = self.engine.clear()
        elif label == "⌫":
            value = self.engine.backspace()
        elif label == "±":
            value = self.engine.toggle_sign()
        elif label == "%":
            value = self.engine.percent()
        else:
            value = self.engine.display
        self.display_var.set(value)


def main() -> None:
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
