
"""Unit tests for CalcMaster saved calculations service."""

import unittest
from unittest.mock import patch

from core.errors import ValidationError
from services.saved_calculations_service import (
    save_calculation,
    get_saved_calculations,
    get_saved_calculation,
    update_saved_calculation,
    delete_saved_calculation,
)


class TestSavedCalculationsService(unittest.TestCase):

    def setUp(self):
        self.connection_patcher = patch(
            "services.saved_calculations_service.get_connection"
        )
        self.mock_get_connection = self.connection_patcher.start()

        self.connection = (
            self.mock_get_connection.return_value.__enter__.return_value
        )
        self.cursor = self.connection.execute.return_value

    def tearDown(self):
        self.connection_patcher.stop()

    def test_save_calculation(self):
        self.cursor.lastrowid = 1

        result = save_calculation("My sum", "5 + 3", "8")

        self.assertEqual(result, 1)
        self.assertEqual(
            self.connection.execute.call_args.args[1],
            ("My sum", "5 + 3", "8"),
        )

    def test_save_calculation_trims_text(self):
        save_calculation(" My sum ", " 5 + 3 ", " 8 ")

        self.assertEqual(
            self.connection.execute.call_args.args[1],
            ("My sum", "5 + 3", "8"),
        )

    def test_save_calculation_rejects_empty_fields(self):
        invalid_inputs = [
            (" ", "5 + 3", "8"),
            ("My sum", " ", "8"),
            ("My sum", "5 + 3", " "),
        ]

        for values in invalid_inputs:
            with self.subTest(values=values):
                with self.assertRaises(ValidationError):
                    save_calculation(*values)

    def test_get_saved_calculations(self):
        self.cursor.fetchall.return_value = [
            {
                "id": 1,
                "name": "My sum",
                "expression": "5 + 3",
                "result": "8",
                "created_at": "2026-11-26 10:00:00",
                "updated_at": "2026-11-26 10:00:00",
            }
        ]

        result = get_saved_calculations()

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "My sum")

    def test_get_saved_calculations_empty(self):
        self.cursor.fetchall.return_value = []

        self.assertEqual(get_saved_calculations(), [])

    def test_get_saved_calculation_found(self):
        self.cursor.fetchone.return_value = {
            "id": 1,
            "name": "My sum",
            "expression": "5 + 3",
            "result": "8",
            "created_at": "2026-11-26 10:00:00",
            "updated_at": "2026-11-26 10:00:00",
        }

        result = get_saved_calculation(1)

        self.assertEqual(result["id"], 1)

    def test_get_saved_calculation_not_found(self):
        self.cursor.fetchone.return_value = None

        self.assertIsNone(get_saved_calculation(99))

    def test_get_saved_calculation_rejects_invalid_id(self):
        for value in (0, -1, True, "1", 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    get_saved_calculation(value)

    def test_update_saved_calculation(self):
        self.cursor.rowcount = 1

        result = update_saved_calculation(
            1, "Updated sum", "10 + 5", "15"
        )

        self.assertTrue(result)
        self.assertEqual(
            self.connection.execute.call_args.args[1],
            ("Updated sum", "10 + 5", "15", 1),
        )

    def test_update_saved_calculation_not_found(self):
        self.cursor.rowcount = 0

        self.assertFalse(
            update_saved_calculation(99, "Missing", "1 + 1", "2")
        )

    def test_update_saved_calculation_rejects_invalid_id(self):
        with self.assertRaises(ValidationError):
            update_saved_calculation(0, "Name", "1 + 1", "2")

    def test_update_saved_calculation_rejects_empty_fields(self):
        invalid_inputs = [
            (1, " ", "1 + 1", "2"),
            (1, "Name", " ", "2"),
            (1, "Name", "1 + 1", " "),
        ]

        for values in invalid_inputs:
            with self.subTest(values=values):
                with self.assertRaises(ValidationError):
                    update_saved_calculation(*values)

    def test_delete_saved_calculation(self):
        self.cursor.rowcount = 1

        self.assertTrue(delete_saved_calculation(1))

    def test_delete_saved_calculation_not_found(self):
        self.cursor.rowcount = 0

        self.assertFalse(delete_saved_calculation(99))

    def test_delete_saved_calculation_rejects_invalid_id(self):
        with self.assertRaises(ValidationError):
            delete_saved_calculation(0)


if __name__ == "__main__":
    unittest.main()
