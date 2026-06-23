from types import SimpleNamespace
from unittest.mock import Mock
import runpy

import pytest

import main
from app.calculator import Calculator
from app.calculator_config import CalculatorConfig
from app.calculator_repl import (
    HELP_TEXT,
    ExitREPL,
    _print_history,
    _prompt,
    _read_operand,
    calculator_repl,
)
from tests.conftest import feed_input


def test_prompt_returns_stripped_input(monkeypatch):
    feed_input(monkeypatch, ["  hello  "])
    assert _prompt("? ") == "hello"


def test_prompt_eof_raises_exit(monkeypatch):
    feed_input(monkeypatch, [EOFError])
    with pytest.raises(ExitREPL):
        _prompt("? ")


def test_read_operand_can_cancel(monkeypatch):
    feed_input(monkeypatch, ["cancel"])
    assert _read_operand("number: ") is None


def test_print_history_empty(capsys, calculator):
    _print_history(calculator)
    assert "No calculations" in capsys.readouterr().out


def test_repl_help_blank_unknown_and_exit(monkeypatch, capsys, calculator):
    feed_input(monkeypatch, ["", "help", "wat", "exit"])
    calculator_repl(calculator)
    output = capsys.readouterr().out
    assert HELP_TEXT in output
    assert "Unknown command" in output
    assert "Goodbye" in output


def test_repl_operation_history_save_load_clear(monkeypatch, capsys, config):
    calculator = Calculator(config)
    feed_input(
        monkeypatch,
        ["add", "2", "3", "history", "save", "clear", "load", "history", "exit"],
    )
    calculator_repl(calculator)
    output = capsys.readouterr().out
    assert "Result: 5" in output
    assert "Calculation History" in output
    assert "Loaded 1 calculation" in output


def test_repl_undo_and_redo(monkeypatch, capsys, calculator):
    feed_input(monkeypatch, ["undo", "add", "1", "1", "undo", "redo", "exit"])
    calculator_repl(calculator)
    output = capsys.readouterr().out
    assert "Nothing to undo" in output
    assert "Operation undone" in output
    assert "Operation redone" in output


def test_repl_cancel_first_operand(monkeypatch, capsys, calculator):
    feed_input(monkeypatch, ["add", "cancel", "exit"])
    calculator_repl(calculator)
    assert "Operation cancelled" in capsys.readouterr().out


def test_repl_cancel_second_operand(monkeypatch, capsys, calculator):
    feed_input(monkeypatch, ["add", "1", "cancel", "exit"])
    calculator_repl(calculator)
    assert "Operation cancelled" in capsys.readouterr().out


def test_repl_prints_calculator_errors(monkeypatch, capsys, calculator):
    feed_input(monkeypatch, ["divide", "1", "0", "exit"])
    calculator_repl(calculator)
    assert "Division by zero" in capsys.readouterr().out


def test_repl_keyboard_interrupt_continues(monkeypatch, capsys, calculator):
    feed_input(monkeypatch, [KeyboardInterrupt, "exit"])
    calculator_repl(calculator)
    output = capsys.readouterr().out
    assert "Operation cancelled" in output
    assert "Goodbye" in output


def test_repl_eof_exits(monkeypatch, capsys, calculator):
    feed_input(monkeypatch, [EOFError])
    calculator_repl(calculator)
    assert "Goodbye" in capsys.readouterr().out


def test_repl_can_construct_calculator(monkeypatch, capsys):
    fake = SimpleNamespace(
        show_history=Mock(return_value=[]),
        save_history=Mock(),
        clear_history=Mock(),
        undo=Mock(return_value=False),
        redo=Mock(return_value=False),
        load_history=Mock(return_value=0),
        calculate=Mock(return_value=3),
    )
    monkeypatch.setattr("app.calculator_repl.Calculator", Mock(return_value=fake))
    feed_input(monkeypatch, ["exit"])
    calculator_repl()
    fake.save_history.assert_called_once()
    assert "Goodbye" in capsys.readouterr().out


def test_main_calls_repl(monkeypatch):
    repl = Mock()
    monkeypatch.setattr(main, "calculator_repl", repl)
    main.main()
    repl.assert_called_once()


def test_main_module_guard_runs_repl(monkeypatch):
    repl = Mock()
    monkeypatch.setattr("app.calculator_repl.calculator_repl", repl)
    runpy.run_module("main", run_name="__main__")
    repl.assert_called_once()
