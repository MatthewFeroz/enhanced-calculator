"""Calculation value object."""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from app.exceptions import OperationError


@dataclass
class Calculation:
    """A completed calculation that can be stored in history."""

    operation: str
    operand1: Decimal
    operand2: Decimal
    result: Decimal
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, str]:
        """Serialize the calculation for pandas CSV persistence."""
        return {
            "operation": self.operation,
            "operand1": str(self.operand1),
            "operand2": str(self.operand2),
            "result": str(self.result),
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Calculation":
        """Deserialize a calculation from a CSV row-like mapping."""
        try:
            return cls(
                operation=str(data["operation"]),
                operand1=Decimal(str(data["operand1"])),
                operand2=Decimal(str(data["operand2"])),
                result=Decimal(str(data["result"])),
                timestamp=datetime.fromisoformat(str(data["timestamp"])),
            )
        except (KeyError, InvalidOperation, ValueError) as exc:
            raise OperationError(f"Invalid calculation data: {exc}") from exc

    def __str__(self) -> str:
        return f"{self.operation}({self.operand1}, {self.operand2}) = {self.result}"
