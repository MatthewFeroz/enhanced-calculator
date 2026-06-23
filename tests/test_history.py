from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.calculation import Calculation
from app.history import AutoSaveObserver, HistoryObserver, LoggingObserver


def test_history_observer_is_abstract():
    with pytest.raises(TypeError):
        HistoryObserver()


def test_logging_observer_logs(caplog):
    calculation = Calculation("add", Decimal("1"), Decimal("2"), Decimal("3"))
    LoggingObserver().update(calculation)
    assert "Calculation performed" in caplog.text


def test_logging_observer_rejects_none():
    with pytest.raises(AttributeError, match="required"):
        LoggingObserver().update(None)


def test_autosave_observer_saves_when_enabled():
    calculator = SimpleNamespace(config=SimpleNamespace(auto_save=True), save_history=Mock())
    observer = AutoSaveObserver(calculator)
    observer.update(Calculation("add", Decimal("1"), Decimal("2"), Decimal("3")))
    calculator.save_history.assert_called_once()


def test_autosave_observer_skips_when_disabled():
    calculator = SimpleNamespace(config=SimpleNamespace(auto_save=False), save_history=Mock())
    observer = AutoSaveObserver(calculator)
    observer.update(Calculation("add", Decimal("1"), Decimal("2"), Decimal("3")))
    calculator.save_history.assert_not_called()


def test_autosave_observer_rejects_bad_calculator():
    with pytest.raises(TypeError, match="config"):
        AutoSaveObserver(object())


def test_autosave_observer_rejects_none():
    calculator = SimpleNamespace(config=SimpleNamespace(auto_save=True), save_history=Mock())
    with pytest.raises(AttributeError, match="required"):
        AutoSaveObserver(calculator).update(None)

