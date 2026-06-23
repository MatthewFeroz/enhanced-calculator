from decimal import Decimal

import pytest

from app.exceptions import OperationError, ValidationError
from app.operations import (
    Addition,
    Division,
    Multiplication,
    Operation,
    OperationFactory,
    Power,
    Root,
    Subtraction,
)


@pytest.mark.parametrize(
    "operation,left,right,expected",
    [
        (Addition(), "2", "3", Decimal("5")),
        (Subtraction(), "2", "3", Decimal("-1")),
        (Multiplication(), "2", "3", Decimal("6")),
        (Division(), "6", "3", Decimal("2")),
        (Power(), "2", "3", Decimal("8.0")),
        (Root(), "9", "2", Decimal("3.0")),
    ],
)
def test_operations_execute(operation, left, right, expected):
    assert operation.execute(Decimal(left), Decimal(right)) == expected


@pytest.mark.parametrize(
    "operation,left,right,message",
    [
        (Division(), "1", "0", "Division by zero"),
        (Power(), "2", "-1", "Negative exponents"),
        (Root(), "-9", "2", "negative"),
        (Root(), "9", "0", "Zero root"),
    ],
)
def test_operation_validation_errors(operation, left, right, message):
    with pytest.raises(ValidationError, match=message):
        operation.execute(Decimal(left), Decimal(right))


def test_operation_base_is_abstract():
    with pytest.raises(TypeError):
        Operation()


def test_operation_str_uses_command():
    assert str(Addition()) == "add"


def test_factory_lists_and_creates_operations():
    assert "add" in OperationFactory.commands()
    assert isinstance(OperationFactory.create(" ADD "), Addition)


def test_factory_rejects_unknown_operation():
    with pytest.raises(OperationError, match="Unknown operation"):
        OperationFactory.create("mod")


def test_factory_registers_operation():
    class Modulo(Operation):
        command = "mod"

        def execute(self, left, right):
            return left % right

    OperationFactory.register("mod", Modulo)
    assert isinstance(OperationFactory.create("mod"), Modulo)


def test_factory_rejects_non_operation_class():
    with pytest.raises(TypeError, match="inherit"):
        OperationFactory.register("bad", object)

