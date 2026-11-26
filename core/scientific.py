"""Scientific mathematical operations for CalcMaster."""

import math

from core.errors import CalculationError, ValidationError
from core.validator import validate_number


def _safe_result(result):
    """Ensure a result is a finite real number."""
    if isinstance(result, complex) or not math.isfinite(result):
        raise CalculationError("The result is outside the supported numeric range.")

    return result


def power(base, exponent):
    """Raise a base to a given exponent."""
    base = validate_number(base, "Base")
    exponent = validate_number(exponent, "Exponent")

    try:
        result = math.pow(base, exponent)
    except (ValueError, OverflowError):
        raise CalculationError("Invalid or out-of-range power operation.") from None

    return _safe_result(result)


def square_root(value):
    """Return the square root of a non-negative number."""
    value = validate_number(value)

    if value < 0:
        raise CalculationError("Cannot calculate the square root of a negative number.")

    return _safe_result(math.sqrt(value))


def logarithm(value, base=10):
    """Calculate a logarithm using a specified base."""
    value = validate_number(value, "Value")
    base = validate_number(base, "Base")

    if value <= 0:
        raise CalculationError("Logarithm value must be greater than zero.")

    if base <= 0 or base == 1:
        raise CalculationError("Logarithm base must be positive and cannot equal 1.")

    return _safe_result(math.log(value, base))


def natural_log(value):
    """Calculate the natural logarithm (ln)."""
    value = validate_number(value)

    if value <= 0:
        raise CalculationError("Logarithm value must be greater than zero.")

    return _safe_result(math.log(value))


def _to_radians(angle, mode):
    """Convert an angle into radians."""
    angle = validate_number(angle, "Angle")

    if not isinstance(mode, str):
        raise ValidationError("Angle mode must be text.")

    mode = mode.strip().lower()

    if mode == "degrees":
        return math.radians(angle)

    if mode == "radians":
        return angle

    raise ValidationError("Angle mode must be degrees or radians.")


def sine(angle, mode="degrees"):
    """Calculate the sine of an angle."""
    radians = _to_radians(angle, mode)
    return _safe_result(math.sin(radians))


def cosine(angle, mode="degrees"):
    """Calculate the cosine of an angle."""
    radians = _to_radians(angle, mode)
    return _safe_result(math.cos(radians))


def tangent(angle, mode="degrees"):
    """Calculate the tangent of an angle."""
    radians = _to_radians(angle, mode)

    if math.isclose(math.cos(radians), 0.0, abs_tol=1e-12):
        raise CalculationError("Tangent is undefined at this angle.")

    return _safe_result(math.tan(radians))


def factorial(value):
    """Calculate the factorial of a non-negative integer."""
    value = validate_number(value, "Value")

    if not value.is_integer():
        raise CalculationError("Factorial requires a whole number.")

    value = int(value)

    if value < 0:
        raise CalculationError("Factorial cannot be negative.")

    if value > 170:
        raise CalculationError("Value is too large for factorial calculation.")

    return math.factorial(value)


def get_constant(name):
    """Return a supported mathematical constant."""
    if not isinstance(name, str):
        raise ValidationError("Constant name must be text.")

    constants = {
        "pi": math.pi,
        "e": math.e,
    }

    name = name.strip().lower()

    if name not in constants:
        raise ValidationError(f"Unsupported constant: {name}")

    return constants[name]
