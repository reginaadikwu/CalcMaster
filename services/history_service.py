
"""Calculation history management for CalcMaster."""

from database import get_connection
from core.errors import ValidationError


def save_calculation(expression, result, operation):
    """Save a completed calculation and return its database ID."""
    expression = _validate_text(expression, "Expression")
    result = _validate_text(result, "Result")
    operation = _validate_text(operation, "Operation")

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO calculation_history
                    (expression, result, operation)
                VALUES (?, ?, ?)
                """,
                (expression, result, operation),
            )
            return cursor.lastrowid

    except Exception:
        raise


def get_history(limit=50):
    """Return the most recent calculations."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValidationError("History limit must be a positive integer.")

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, expression, result, operation, created_at
            FROM calculation_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]


def get_calculation(calculation_id):
    """Retrieve one history entry by its ID."""
    calculation_id = _validate_id(calculation_id)

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, expression, result, operation, created_at
            FROM calculation_history
            WHERE id = ?
            """,
            (calculation_id,),
        ).fetchone()

    return dict(row) if row else None


def delete_calculation(calculation_id):
    """Delete one history entry. Return True if it existed."""
    calculation_id = _validate_id(calculation_id)

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM calculation_history WHERE id = ?",
            (calculation_id,),
        )

    return cursor.rowcount > 0


def clear_history():
    """Delete all calculation history entries."""
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM calculation_history")

    return cursor.rowcount


def _validate_text(value, field_name):
    """Validate required text fields."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} must be non-empty text.")

    return value.strip()


def _validate_id(value):
    """Validate a positive database record ID."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValidationError("Calculation ID must be a positive integer.")

    return value
