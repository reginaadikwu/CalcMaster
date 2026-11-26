"""Custom exceptions for CalcMaster's calculation engine."""


class CalcMasterError(Exception):
    """Base exception for CalcMaster errors."""


class CalculationError(CalcMasterError):
    """Raised when a mathematical calculation cannot be completed."""


class ValidationError(CalcMasterError):
    """Raised when calculation input is invalid."""
