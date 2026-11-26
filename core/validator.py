"""Input validation utilities for CalcMaster."""

import math

from core.errors import ValidationError


def validate_number(value, name="number"):
    """Validate and convert a value to a finite float."""

    if isinstance(value, bool):
        raise ValidationError(f"{name} must be a valid number.")

    if value is None:
        raise ValidationError(f"{name} cannot be empty.")

    if isinstance(value, str):
        value = value.strip()

        if not value:
            raise ValidationError(f"{name} cannot be empty.")

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{name} must be a valid number.") from None

    if not math.isfinite(number):
        raise ValidationError(f"{name} must be a finite number.")

    return number


def validate_operands(a, b):
    """Validate two operands and return them as floats."""

    return (
        validate_number(a, "First operand"),
        validate_number(b, "Second operand"),
    )
