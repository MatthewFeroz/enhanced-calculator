import pytest

from app.exceptions import CalculatorError, ConfigurationError, OperationError, ValidationError


@pytest.mark.parametrize(
    "exception_class",
    [ConfigurationError, OperationError, ValidationError],
)
def test_custom_exceptions_inherit_from_calculator_error(exception_class):
    assert issubclass(exception_class, CalculatorError)
    with pytest.raises(CalculatorError):
        raise exception_class("message")

