"""Calculator exception hierarchy."""


class CalculatorError(Exception):
    """Base class for calculator-specific exceptions."""


class ConfigurationError(CalculatorError):
    """Raised when configuration values are invalid."""


class OperationError(CalculatorError):
    """Raised when an operation cannot be completed."""


class ValidationError(CalculatorError):
    """Raised when user input fails validation."""
