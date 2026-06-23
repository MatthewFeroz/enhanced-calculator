"""Memento objects for restoring calculator history."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from app.calculation import Calculation


@dataclass
class CalculatorMemento:
    """Snapshot of calculator history for undo and redo."""

    history: list[Calculation]
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, Any]:
        """Serialize this snapshot."""
        return {
            "history": [calculation.to_dict() for calculation in self.history],
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CalculatorMemento":
        """Restore a snapshot from serialized data."""
        return cls(
            history=[Calculation.from_dict(item) for item in data["history"]],
            timestamp=datetime.fromisoformat(str(data["timestamp"])),
        )
