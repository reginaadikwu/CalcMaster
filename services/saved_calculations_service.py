
"""Saved calculation management for CalcMaster."""

from database import get_connection
from core.errors import ValidationError


def save_calculation(name, expression, result):
    """Save a named calculation and return its database ID."""
    name = _validate_text(name, "Name")
    expression = _validate_text(expression, "Expression")
    result = _validate_text(result, "Result")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO saved_calculations (name, expression, result)
            VALUES (?, ?, ?)
            """,
            (name, expression, result),
        )

        return cursor.lastrowid


def get_saved_calculations():
    """Return all saved calculations, newest first."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, name, expression, result, created_at, updated_at
            FROM saved_calculations
            ORDER BY updated_at DESC, id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_saved_calculation(calculation_id):
    """Retrieve one saved calculation by ID."""
    calculation_id = _validate_id(calculation_id)

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, name, expression, result, created_at, updated_at
            FROM saved_calculations
            WHERE id = ?
            """,
            (calculation_id,),
        ).fetchone()

    return dict(row) if row else None


def update_saved_calculation(calculation_id, name, expression, result):
    """Update a saved calculation and return whether it existed."""
    calculation_id = _validate_id(calculation_id)
    name = _validate_text(name, "Name")
    expression = _validate_text(expression, "Expression")
    result = _validate_text(result, "Result")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE saved_calculations
            SET name = ?,
                expression = ?,
                result = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (name, expression, result, calculation_id),
        )

    return cursor.rowcount > 0


def delete_saved_calculation(calculation_id):
    """Delete a saved calculation and report whether it existed."""
    calculation_id = _validate_id(calculation_id)

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM saved_calculations WHERE id = ?",
            (calculation_id,),
        )

    return cursor.rowcount > 0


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
