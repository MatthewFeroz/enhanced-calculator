"""Operation strategies and factory."""

from abc import ABC, abstractmethod
from decimal import Decimal
from typing import ClassVar

from app.exceptions import OperationError, ValidationError


class Operation(ABC):
    """Strategy interface for arithmetic operations."""

    command: ClassVar[str] = "operation"

    def validate(self, left: Decimal, right: Decimal) -> None:
        """Validate operands before execution."""

    @abstractmethod
    def execute(self, left: Decimal, right: Decimal) -> Decimal:
        """Execute the operation strategy."""
        raise NotImplementedError  # pragma: no cover

    def __str__(self) -> str:
        return self.command


class Addition(Operation):
    """Add two numbers."""

    command = "add"

    def execute(self, left: Decimal, right: Decimal) -> Decimal:
        self.validate(left, right)
        return left + right


class Subtraction(Operation):
    """Subtract the second number from the first."""

    command = "subtract"

    def execute(self, left: Decimal, right: Decimal) -> Decimal:
        self.validate(left, right)
        return left - right


class Multiplication(Operation):
    """Multiply two numbers."""

    command = "multiply"

    def execute(self, left: Decimal, right: Decimal) -> Decimal:
        self.validate(left, right)
        return left * right


class Division(Operation):
    """Divide the first number by the second."""

    command = "divide"

    def validate(self, left: Decimal, right: Decimal) -> None:
        super().validate(left, right)
        if right == 0:
            raise ValidationError("Division by zero is not allowed")

    def execute(self, left: Decimal, right: Decimal) -> Decimal:
        self.validate(left, right)
        return left / right


class Power(Operation):
    """Raise a number to a non-negative power."""

    command = "power"

    def validate(self, left: Decimal, right: Decimal) -> None:
        super().validate(left, right)
        if right < 0:
            raise ValidationError("Negative exponents are not supported")

    def execute(self, left: Decimal, right: Decimal) -> Decimal:
        self.validate(left, right)
        return Decimal(str(float(left) ** float(right)))


class Root(Operation):
    """Calculate the nth root of a number."""

    command = "root"

    def validate(self, left: Decimal, right: Decimal) -> None:
        super().validate(left, right)
        if left < 0:
            raise ValidationError("Cannot calculate root of a negative number")
        if right == 0:
            raise ValidationError("Zero root is undefined")

    def execute(self, left: Decimal, right: Decimal) -> Decimal:
        self.validate(left, right)
        return Decimal(str(float(left) ** (1 / float(right))))


class OperationFactory:
    """Factory for operation strategy instances."""

    _operations: ClassVar[dict[str, type[Operation]]] = {
        "add": Addition,
        "subtract": Subtraction,
        "multiply": Multiplication,
        "divide": Division,
        "power": Power,
        "root": Root,
    }

    @classmethod
    def commands(cls) -> tuple[str, ...]:
        """Return all supported operation command names."""
        return tuple(cls._operations)

    @classmethod
    def register(cls, name: str, operation_class: type[Operation]) -> None:
        """Register a new operation strategy."""
        if not issubclass(operation_class, Operation):
            raise TypeError("operation_class must inherit from Operation")
        cls._operations[name.strip().lower()] = operation_class

    @classmethod
    def create(cls, name: str) -> Operation:
        """Create an operation from user input."""
        operation_class = cls._operations.get(name.strip().lower())
        if operation_class is None:
            raise OperationError(f"Unknown operation: {name}")
        return operation_class()
