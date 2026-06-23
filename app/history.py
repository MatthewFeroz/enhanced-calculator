"""Observer implementations for calculation history events."""

from abc import ABC, abstractmethod
import logging
from typing import Protocol

from app.calculation import Calculation


class HistoryObserver(ABC):
    """Observer interface for calculation events."""

    @abstractmethod
    def update(self, calculation: Calculation) -> None:
        """React to a completed calculation."""
        raise NotImplementedError  # pragma: no cover


class LoggingObserver(HistoryObserver):
    """Observer that writes calculation events to the configured logger."""

    def update(self, calculation: Calculation) -> None:
        if calculation is None:
            raise AttributeError("calculation is required")
        logging.info("Calculation performed: %s", calculation)


class SavesHistory(Protocol):
    """Protocol used by the autosave observer."""

    config: object

    def save_history(self): ...


class AutoSaveObserver(HistoryObserver):
    """Observer that saves history after each calculation when enabled."""

    def __init__(self, calculator: SavesHistory) -> None:
        if not hasattr(calculator, "config") or not hasattr(calculator, "save_history"):
            raise TypeError("calculator must expose config and save_history")
        self.calculator = calculator

    def update(self, calculation: Calculation) -> None:
        if calculation is None:
            raise AttributeError("calculation is required")
        if getattr(self.calculator.config, "auto_save"):
            self.calculator.save_history()
