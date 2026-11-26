"""Core arithmetic operations for CalcMaster."""

import math

from core.errors import CalculationError, ValidationError
from core.validator import validate_operands


def _calculate_result(result):
    """Ensure calculation results remain finite."""
    if not math.isfinite(result):
        raise CalculationError("The result is outside the supported numeric range.")

    return result


def add(a, b):
    """Return the sum of two numbers."""
    a, b = validate_operands(a, b)
    return _calculate_result(a + b)


def subtract(a, b):
    """Return the difference between two numbers."""
    a, b = validate_operands(a, b)
    return _calculate_result(a - b)


def multiply(a, b):
    """Return the product of two numbers."""
    a, b = validate_operands(a, b)
    return _calculate_result(a * b)


def divide(a, b):
    """Return the quotient of two numbers."""
    a, b = validate_operands(a, b)

    if b == 0:
        raise CalculationError("Cannot divide by zero.")

    return _calculate_result(a / b)


def calculate(operation, a, b):
    """Execute an arithmetic operation by its name."""

    if not isinstance(operation, str):
        raise ValidationError("Operation must be text.")

    operation = operation.strip().lower()

    operations = {
        "add": add,
        "subtract": subtract,
        "multiply": multiply,
        "divide": divide,
    }

    if operation not in operations:
        raise ValidationError(f"Unsupported operation: {operation}")

    return operations[operation](a, b)
