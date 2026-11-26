
"""Integration tests for saved calculations using real SQLite."""

import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.db import initialize_database
from services.saved_calculations_service import (
    save_calculation,
    get_saved_calculations,
    get_saved_calculation,
    update_saved_calculation,
    delete_saved_calculation,
)


class TestSavedCalculationsIntegration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.db"

        with patch("database.db.Config.DATABASE_PATH", self.database_path):
            initialize_database()

        self.connection_patcher = patch(
            "services.saved_calculations_service.get_connection",
            self.get_test_connection,
        )
        self.connection_patcher.start()

    def tearDown(self):
        self.connection_patcher.stop()
        self.temp_dir.cleanup()

    def get_test_connection(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def test_save_and_retrieve_calculation(self):
        calculation_id = save_calculation("My sum", "5 + 3", "8")

        saved = get_saved_calculation(calculation_id)

        self.assertEqual(saved["name"], "My sum")
        self.assertEqual(saved["expression"], "5 + 3")
        self.assertEqual(saved["result"], "8")

    def test_retrieve_all_saved_calculations(self):
        save_calculation("First", "1 + 1", "2")
        save_calculation("Second", "2 + 2", "4")

        saved = get_saved_calculations()

        self.assertEqual(len(saved), 2)
        self.assertEqual(saved[0]["name"], "Second")

    def test_update_saved_calculation(self):
        calculation_id = save_calculation("Old name", "2 + 2", "4")

        updated = update_saved_calculation(
            calculation_id, "New name", "3 + 3", "6"
        )

        saved = get_saved_calculation(calculation_id)

        self.assertTrue(updated)
        self.assertEqual(saved["name"], "New name")
        self.assertEqual(saved["expression"], "3 + 3")
        self.assertEqual(saved["result"], "6")

    def test_delete_saved_calculation(self):
        calculation_id = save_calculation("Temporary", "4 + 4", "8")

        self.assertTrue(delete_saved_calculation(calculation_id))
        self.assertIsNone(get_saved_calculation(calculation_id))

    def test_delete_nonexistent_calculation(self):
        self.assertFalse(delete_saved_calculation(999))

    def test_empty_saved_calculations(self):
        self.assertEqual(get_saved_calculations(), [])


if __name__ == "__main__":
    unittest.main()
