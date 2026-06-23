from decimal import Decimal

import pytest

from app.calculator import Calculator
from app.calculator_config import CalculatorConfig


@pytest.fixture
def config(tmp_path):
    return CalculatorConfig(
        base_dir=tmp_path,
        max_history_size=3,
        auto_save=False,
        precision=4,
        max_input_value=Decimal("1000"),
    )


@pytest.fixture
def calculator(config):
    return Calculator(config)


def feed_input(monkeypatch, values):
    iterator = iter(values)

    def fake_input(prompt=""):
        value = next(iterator)
        if isinstance(value, type) and issubclass(value, BaseException):
            raise value
        return value

    monkeypatch.setattr("builtins.input", fake_input)

