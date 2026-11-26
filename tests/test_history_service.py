
"""Tests for CalcMaster calculation history service."""

import unittest
from unittest.mock import patch

from core.errors import ValidationError
from services.history_service import (
    save_calculation,
    get_history,
    get_calculation,
    delete_calculation,
    clear_history,
)


class TestHistoryService(unittest.TestCase):

    def setUp(self):
        self.connection_patcher = patch(
            "services.history_service.get_connection"
        )
        self.mock_get_connection = self.connection_patcher.start()

        self.connection = self.mock_get_connection.return_value.__enter__.return_value
        self.cursor = self.connection.execute.return_value

    def tearDown(self):
        self.connection_patcher.stop()

    def test_save_calculation(self):
        self.cursor.lastrowid = 1

        result = save_calculation("5 + 3", "8", "addition")

        self.assertEqual(result, 1)
        self.connection.execute.assert_called_once()
        self.assertEqual(
            self.connection.execute.call_args.args[1],
            ("5 + 3", "8", "addition"),
        )

    def test_save_calculation_trims_text(self):
        save_calculation(" 5 + 3 ", " 8 ", " addition ")

        self.assertEqual(
            self.connection.execute.call_args.args[1],
            ("5 + 3", "8", "addition"),
        )

    def test_save_calculation_rejects_empty_expression(self):
        with self.assertRaises(ValidationError):
            save_calculation(" ", "8", "addition")

    def test_save_calculation_rejects_empty_result(self):
        with self.assertRaises(ValidationError):
            save_calculation("5 + 3", " ", "addition")

    def test_save_calculation_rejects_empty_operation(self):
        with self.assertRaises(ValidationError):
            save_calculation("5 + 3", "8", " ")

    def test_get_history(self):
        self.cursor.fetchall.return_value = [
            {
                "id": 1,
                "expression": "5 + 3",
                "result": "8",
                "operation": "addition",
                "created_at": "2026-11-26 10:00:00",
            }
        ]

        result = get_history()

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["result"], "8")

    def test_get_history_custom_limit(self):
        self.cursor.fetchall.return_value = []

        get_history(10)

        self.assertEqual(
            self.connection.execute.call_args.args[1],
            (10,),
        )

    def test_get_history_rejects_invalid_limit(self):
        for value in (0, -1, True, "10", 2.5):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    get_history(value)

    def test_get_calculation_found(self):
        self.cursor.fetchone.return_value = {
            "id": 1,
            "expression": "5 + 3",
            "result": "8",
            "operation": "addition",
            "created_at": "2026-11-26 10:00:00",
        }

        result = get_calculation(1)

        self.assertEqual(result["id"], 1)

    def test_get_calculation_not_found(self):
        self.cursor.fetchone.return_value = None

        self.assertIsNone(get_calculation(99))

    def test_get_calculation_rejects_invalid_id(self):
        for value in (0, -1, True, "1", 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    get_calculation(value)

    def test_delete_calculation_found(self):
        self.cursor.rowcount = 1

        self.assertTrue(delete_calculation(1))

    def test_delete_calculation_not_found(self):
        self.cursor.rowcount = 0

        self.assertFalse(delete_calculation(99))

    def test_delete_calculation_rejects_invalid_id(self):
        with self.assertRaises(ValidationError):
            delete_calculation(0)

    def test_clear_history(self):
        self.cursor.rowcount = 3

        self.assertEqual(clear_history(), 3)


if __name__ == "__main__":
    unittest.main()
