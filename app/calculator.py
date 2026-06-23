"""Calculator facade coordinating validation, operations, history, and storage."""

from decimal import Decimal, ROUND_HALF_UP
import logging
from pathlib import Path

import pandas as pd

from app.calculation import Calculation
from app.calculator_config import CalculatorConfig
from app.calculator_memento import CalculatorMemento
from app.exceptions import OperationError
from app.history import AutoSaveObserver, HistoryObserver, LoggingObserver
from app.input_validators import InputValidator
from app.operations import Operation, OperationFactory


class Calculator:
    """Facade for the enhanced calculator subsystem."""

    history_columns = ["operation", "operand1", "operand2", "result", "timestamp"]

    def __init__(self, config: CalculatorConfig | None = None) -> None:
        self.config = config or CalculatorConfig()
        self.config.log_dir.mkdir(parents=True, exist_ok=True)
        self.config.history_dir.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(
            filename=self.config.log_file,
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
            force=True,
        )
        self.history: list[Calculation] = []
        self.undo_stack: list[CalculatorMemento] = []
        self.redo_stack: list[CalculatorMemento] = []
        self.operation_strategy: Operation | None = None
        self.observers: list[HistoryObserver] = [LoggingObserver()]
        if self.config.auto_save:
            self.observers.append(AutoSaveObserver(self))
        self.load_history()

    def add_observer(self, observer: HistoryObserver) -> None:
        """Register an observer."""
        self.observers.append(observer)

    def remove_observer(self, observer: HistoryObserver) -> None:
        """Remove an observer."""
        self.observers.remove(observer)

    def notify_observers(self, calculation: Calculation) -> None:
        """Notify observers of a completed calculation."""
        for observer in self.observers:
            observer.update(calculation)

    def set_operation(self, operation: Operation) -> None:
        """Set the strategy used by ``perform_operation``."""
        self.operation_strategy = operation

    def calculate(self, operation_name: str, operand1, operand2) -> Decimal:
        """Factory-backed facade method used by the REPL and tests."""
        self.set_operation(OperationFactory.create(operation_name))
        return self.perform_operation(operand1, operand2)

    def perform_operation(self, operand1, operand2) -> Decimal:
        """Validate input, execute the current strategy, and record history."""
        if self.operation_strategy is None:
            raise OperationError("No operation set")
        left = InputValidator.validate_number(operand1, self.config)
        right = InputValidator.validate_number(operand2, self.config)
        result = self._round(self.operation_strategy.execute(left, right))
        calculation = Calculation(str(self.operation_strategy), left, right, result)
        self._remember()
        self.redo_stack.clear()
        self.history.append(calculation)
        self.history = self.history[-self.config.max_history_size :]
        self.notify_observers(calculation)
        return result

    def _round(self, value: Decimal) -> Decimal:
        quantum = Decimal("1").scaleb(-self.config.precision)
        return value.quantize(quantum, rounding=ROUND_HALF_UP).normalize()

    def _remember(self) -> None:
        self.undo_stack.append(CalculatorMemento(self.history.copy()))

    def get_history_dataframe(self) -> pd.DataFrame:
        """Return history as a pandas DataFrame."""
        rows = [calculation.to_dict() for calculation in self.history]
        return pd.DataFrame(rows, columns=self.history_columns)

    def save_history(self) -> Path:
        """Persist calculation history to CSV with pandas."""
        self.config.history_dir.mkdir(parents=True, exist_ok=True)
        self.get_history_dataframe().to_csv(
            self.config.history_file,
            index=False,
            encoding=self.config.default_encoding,
        )
        return self.config.history_file

    def load_history(self) -> int:
        """Load existing calculation history from CSV with pandas."""
        if not self.config.history_file.exists():
            self.history = []
            return 0
        try:
            frame = pd.read_csv(self.config.history_file, encoding=self.config.default_encoding)
            self.history = [
                Calculation.from_dict(row)
                for row in frame.to_dict(orient="records")
            ][-self.config.max_history_size :]
            self.undo_stack.clear()
            self.redo_stack.clear()
            return len(self.history)
        except Exception as exc:
            raise OperationError(f"Failed to load history: {exc}") from exc

    def show_history(self) -> list[str]:
        """Return formatted history entries."""
        return [str(calculation) for calculation in self.history]

    def clear_history(self) -> None:
        """Clear history and preserve the previous state for undo."""
        self._remember()
        self.redo_stack.clear()
        self.history.clear()

    def undo(self) -> bool:
        """Restore the previous history state."""
        if not self.undo_stack:
            return False
        self.redo_stack.append(CalculatorMemento(self.history.copy()))
        self.history = self.undo_stack.pop().history.copy()
        return True

    def redo(self) -> bool:
        """Restore a state that was undone."""
        if not self.redo_stack:
            return False
        self.undo_stack.append(CalculatorMemento(self.history.copy()))
        self.history = self.redo_stack.pop().history.copy()
        return True
