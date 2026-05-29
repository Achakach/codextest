from calculator import CalculatorEngine


def press(engine, sequence):
    for item in sequence:
        if item.isdigit():
            engine.input_digit(item)
        elif item == ".":
            engine.input_decimal()
        elif item in engine.OPERATIONS:
            engine.set_operator(item)
        elif item == "=":
            engine.equals()
        elif item == "C":
            engine.clear()
        elif item == "⌫":
            engine.backspace()
        elif item == "±":
            engine.toggle_sign()
        elif item == "%":
            engine.percent()
    return engine.display


def test_addition():
    assert press(CalculatorEngine(), ["1", "2", "+", "7", "="]) == "19"


def test_chained_operation():
    assert press(CalculatorEngine(), ["4", "+", "5", "×", "3", "="]) == "27"


def test_decimal_division():
    assert press(CalculatorEngine(), ["7", ".", "5", "÷", "2", "="]) == "3.75"


def test_divide_by_zero_shows_error():
    assert press(CalculatorEngine(), ["9", "÷", "0", "="]) == "Error"


def test_percent_and_sign_toggle():
    engine = CalculatorEngine()
    press(engine, ["5", "0", "%", "±"])
    assert engine.display == "-0.5"
