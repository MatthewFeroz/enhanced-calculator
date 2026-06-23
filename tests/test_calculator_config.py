from decimal import Decimal

import pytest

from app.calculator_config import CalculatorConfig
from app.exceptions import ConfigurationError


def test_config_defaults(monkeypatch):
    for name in [
        "CALCULATOR_BASE_DIR",
        "CALCULATOR_MAX_HISTORY_SIZE",
        "CALCULATOR_AUTO_SAVE",
        "CALCULATOR_PRECISION",
        "CALCULATOR_MAX_INPUT_VALUE",
        "CALCULATOR_DEFAULT_ENCODING",
    ]:
        monkeypatch.delenv(name, raising=False)
    config = CalculatorConfig()
    assert config.max_history_size == 100
    assert config.auto_save is True
    assert config.precision == 10


def test_config_reads_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("CALCULATOR_BASE_DIR", str(tmp_path))
    monkeypatch.setenv("CALCULATOR_MAX_HISTORY_SIZE", "7")
    monkeypatch.setenv("CALCULATOR_AUTO_SAVE", "no")
    monkeypatch.setenv("CALCULATOR_PRECISION", "3")
    monkeypatch.setenv("CALCULATOR_MAX_INPUT_VALUE", "99")
    monkeypatch.setenv("CALCULATOR_DEFAULT_ENCODING", "utf-8")
    config = CalculatorConfig()
    assert config.base_dir == tmp_path.resolve()
    assert config.max_history_size == 7
    assert config.auto_save is False
    assert config.precision == 3
    assert config.max_input_value == Decimal("99")


def test_config_accepts_true_boolean_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("CALCULATOR_AUTO_SAVE", "yes")
    assert CalculatorConfig(base_dir=tmp_path).auto_save is True


def test_config_explicit_values_override_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("CALCULATOR_AUTO_SAVE", "false")
    config = CalculatorConfig(base_dir=tmp_path, max_history_size=2, auto_save=True)
    assert config.auto_save is True
    assert config.max_history_size == 2


def test_config_property_overrides(monkeypatch, tmp_path):
    monkeypatch.setenv("CALCULATOR_LOG_DIR", str(tmp_path / "custom_logs"))
    monkeypatch.setenv("CALCULATOR_LOG_FILE", str(tmp_path / "custom.log"))
    monkeypatch.setenv("CALCULATOR_HISTORY_DIR", str(tmp_path / "custom_history"))
    monkeypatch.setenv("CALCULATOR_HISTORY_FILE", str(tmp_path / "history.csv"))
    config = CalculatorConfig(base_dir=tmp_path)
    assert config.log_dir == (tmp_path / "custom_logs").resolve()
    assert config.log_file == (tmp_path / "custom.log").resolve()
    assert config.history_dir == (tmp_path / "custom_history").resolve()
    assert config.history_file == (tmp_path / "history.csv").resolve()


@pytest.mark.parametrize(
    "kwargs,message",
    [
        ({"max_history_size": 0}, "history"),
        ({"precision": 0}, "precision"),
        ({"max_input_value": "0"}, "positive"),
        ({"max_input_value": "Infinity"}, "finite"),
        ({"max_input_value": "abc"}, "numeric"),
        ({"default_encoding": "not-a-codec"}, "codec"),
    ],
)
def test_config_rejects_invalid_values(tmp_path, kwargs, message):
    with pytest.raises(ConfigurationError, match=message):
        CalculatorConfig(base_dir=tmp_path, **kwargs)


def test_config_rejects_invalid_boolean(monkeypatch, tmp_path):
    monkeypatch.setenv("CALCULATOR_AUTO_SAVE", "sometimes")
    with pytest.raises(ConfigurationError, match="boolean"):
        CalculatorConfig(base_dir=tmp_path)
