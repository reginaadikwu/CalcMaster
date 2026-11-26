
"""Integration tests for calculation history using real SQLite."""

import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.db import initialize_database
from services.history_service import (
    save_calculation,
    get_history,
    get_calculation,
    delete_calculation,
    clear_history,
)


class TestHistoryIntegration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.db"

        with patch("database.db.Config.DATABASE_PATH", self.database_path):
            initialize_database()

        self.connection_patcher = patch(
            "services.history_service.get_connection",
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
        calculation_id = save_calculation("5 + 3", "8", "addition")

        calculation = get_calculation(calculation_id)

        self.assertEqual(calculation["expression"], "5 + 3")
        self.assertEqual(calculation["result"], "8")

    def test_history_returns_newest_first(self):
        first_id = save_calculation("2 + 2", "4", "addition")
        second_id = save_calculation("3 + 3", "6", "addition")

        history = get_history()

        self.assertEqual(history[0]["id"], second_id)
        self.assertEqual(history[1]["id"], first_id)

    def test_history_respects_limit(self):
        save_calculation("1 + 1", "2", "addition")
        save_calculation("2 + 2", "4", "addition")
        save_calculation("3 + 3", "6", "addition")

        self.assertEqual(len(get_history(2)), 2)

    def test_delete_calculation(self):
        calculation_id = save_calculation("5 * 2", "10", "multiplication")

        self.assertTrue(delete_calculation(calculation_id))
        self.assertIsNone(get_calculation(calculation_id))

    def test_clear_history(self):
        save_calculation("1 + 1", "2", "addition")
        save_calculation("2 + 2", "4", "addition")

        deleted_count = clear_history()

        self.assertEqual(deleted_count, 2)
        self.assertEqual(get_history(), [])


if __name__ == "__main__":
    unittest.main()
