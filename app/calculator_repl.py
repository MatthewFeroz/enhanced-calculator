"""Interactive command-line calculator REPL."""

from app.calculator import Calculator
from app.exceptions import CalculatorError
from app.operations import OperationFactory


class ExitREPL(Exception):
    """Raised internally to end the REPL."""


HELP_TEXT = """Available commands:
  add, subtract, multiply, divide, power, root
  history, clear, undo, redo, save, load
  help, exit"""


def _prompt(message: str) -> str:
    try:
        return input(message).strip()
    except EOFError as exc:
        raise ExitREPL from exc


def _read_operand(label: str) -> str | None:
    value = _prompt(label)
    if value.lower() == "cancel":
        return None
    return value


def _print_history(calculator: Calculator) -> None:
    history = calculator.show_history()
    if not history:
        print("No calculations in history.")
        return
    print("Calculation History:")
    for index, entry in enumerate(history, start=1):
        print(f"{index}. {entry}")


def calculator_repl(calculator: Calculator | None = None) -> None:
    """Run the calculator until the user exits."""
    calc = calculator or Calculator()
    print("Enhanced Calculator started. Type 'help' for commands.")
    operations = set(OperationFactory.commands())

    while True:
        try:
            command = _prompt("\nEnter command: ").lower()
            if command == "":
                continue
            if command == "help":
                print(HELP_TEXT)
            elif command == "exit":
                calc.save_history()
                print("History saved.")
                print("Goodbye!")
                break
            elif command == "history":
                _print_history(calc)
            elif command == "clear":
                calc.clear_history()
                print("History cleared.")
            elif command == "undo":
                print("Operation undone." if calc.undo() else "Nothing to undo.")
            elif command == "redo":
                print("Operation redone." if calc.redo() else "Nothing to redo.")
            elif command == "save":
                calc.save_history()
                print("History saved.")
            elif command == "load":
                count = calc.load_history()
                print(f"Loaded {count} calculation(s).")
            elif command in operations:
                print("Enter numbers, or type 'cancel' to abort.")
                left = _read_operand("First number: ")
                if left is None:
                    print("Operation cancelled.")
                    continue
                right = _read_operand("Second number: ")
                if right is None:
                    print("Operation cancelled.")
                    continue
                result = calc.calculate(command, left, right)
                print(f"Result: {result}")
            else:
                print(f"Unknown command: {command}. Type 'help' for commands.")
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
        except ExitREPL:
            print("\nGoodbye!")
            break
        except CalculatorError as exc:
            print(f"Error: {exc}")
