"""Input validation helpers."""

from decimal import Decimal, InvalidOperation
from typing import Any

from app.calculator_config import CalculatorConfig
from app.exceptions import ValidationError


class InputValidator:
    """Validate and normalize user-provided numeric input."""

    @staticmethod
    def validate_number(value: Any, config: CalculatorConfig) -> Decimal:
        """Return ``value`` as a Decimal after bounds and format checks."""
        if isinstance(value, str):
            value = value.strip()
            if value == "":
                raise ValidationError("A number is required")
        try:
            number = Decimal(str(value))
        except (InvalidOperation, ValueError) as exc:
            raise ValidationError(f"Invalid number: {value}") from exc
        if not number.is_finite():
            raise ValidationError("Number must be finite")
        if abs(number) > config.max_input_value:
            raise ValidationError(f"Value exceeds maximum allowed: {config.max_input_value}")
        return number
