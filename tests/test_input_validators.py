from decimal import Decimal

import pytest

from app.exceptions import ValidationError
from app.input_validators import InputValidator


@pytest.mark.parametrize(
    "value,expected",
    [
        (" 2.50 ", Decimal("2.50")),
        (3, Decimal("3")),
        (Decimal("4.2"), Decimal("4.2")),
    ],
)
def test_validate_number_accepts_numeric_values(config, value, expected):
    assert InputValidator.validate_number(value, config) == expected


@pytest.mark.parametrize(
    "value,message",
    [
        ("", "required"),
        ("abc", "Invalid number"),
        ("NaN", "finite"),
        ("1001", "exceeds"),
    ],
)
def test_validate_number_rejects_bad_values(config, value, message):
    with pytest.raises(ValidationError, match=message):
        InputValidator.validate_number(value, config)

