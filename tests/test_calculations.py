from datetime import datetime
from decimal import Decimal

import pytest

from app.calculation import Calculation
from app.exceptions import OperationError


def test_calculation_serializes_and_formats():
    calculation = Calculation("add", Decimal("2"), Decimal("3"), Decimal("5"))
    data = calculation.to_dict()
    assert data["operation"] == "add"
    assert str(calculation) == "add(2, 3) = 5"


def test_calculation_deserializes():
    timestamp = datetime.now().isoformat()
    calculation = Calculation.from_dict(
        {
            "operation": "multiply",
            "operand1": "2",
            "operand2": "4",
            "result": "8",
            "timestamp": timestamp,
        }
    )
    assert calculation.operation == "multiply"
    assert calculation.timestamp == datetime.fromisoformat(timestamp)


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"operation": "add", "operand1": "x", "operand2": "2", "result": "2", "timestamp": "now"},
        {"operation": "add", "operand1": "1", "operand2": "2", "result": "3", "timestamp": "bad"},
    ],
)
def test_calculation_rejects_invalid_data(data):
    with pytest.raises(OperationError, match="Invalid calculation data"):
        Calculation.from_dict(data)

