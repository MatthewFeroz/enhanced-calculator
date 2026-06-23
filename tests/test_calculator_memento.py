from decimal import Decimal

from app.calculation import Calculation
from app.calculator_memento import CalculatorMemento


def test_memento_serializes_and_restores():
    calculation = Calculation("subtract", Decimal("5"), Decimal("2"), Decimal("3"))
    memento = CalculatorMemento([calculation])
    restored = CalculatorMemento.from_dict(memento.to_dict())
    assert restored.history == [calculation]
    assert restored.timestamp == memento.timestamp

