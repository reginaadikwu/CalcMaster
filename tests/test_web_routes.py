"""Integration tests for CalcMaster web routes."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from config import TestingConfig
from web import create_app


class TestWebRoutes(unittest.TestCase):
    """Test CalcMaster HTTP endpoints."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test_calcmaster.db"

        # Keep the database path patched throughout the entire test.
        self.database_patcher = patch(
            "config.Config.DATABASE_PATH",
            self.database_path,
        )
        self.database_patcher.start()

        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()

    def tearDown(self):
        self.database_patcher.stop()
        self.temp_dir.cleanup()

    # --------------------------------------------------
    # Homepage
    # --------------------------------------------------

    def test_homepage_loads(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

    # --------------------------------------------------
    # Calculator API
    # --------------------------------------------------

    def test_calculate_addition(self):
        response = self.client.post(
            "/api/calculate",
            json={
                "operation": "add",
                "a": 10,
                "b": 5,
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertTrue(data["success"])
        self.assertEqual(data["result"], 15)
        self.assertEqual(data["expression"], "10 + 5")

    def test_calculate_division(self):
        response = self.client.post(
            "/api/calculate",
            json={
                "operation": "divide",
                "a": 20,
                "b": 4,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["result"], 5)

    def test_calculate_division_by_zero(self):
        response = self.client.post(
            "/api/calculate",
            json={
                "operation": "divide",
                "a": 10,
                "b": 0,
            },
        )

        self.assertEqual(response.status_code, 400)

    def test_calculate_invalid_operation(self):
        response = self.client.post(
            "/api/calculate",
            json={
                "operation": "unknown",
                "a": 10,
                "b": 5,
            },
        )

        self.assertEqual(response.status_code, 400)

    def test_calculate_rejects_non_json(self):
        response = self.client.post(
            "/api/calculate",
            data="operation=add&a=10&b=5",
            content_type="application/x-www-form-urlencoded",
        )

        self.assertEqual(response.status_code, 415)

    # --------------------------------------------------
    # History API
    # --------------------------------------------------

    def test_calculation_is_saved_to_history(self):
        self.client.post(
            "/api/calculate",
            json={
                "operation": "multiply",
                "a": 6,
                "b": 7,
            },
        )

        response = self.client.get("/api/history")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()

        self.assertTrue(data["success"])
        self.assertEqual(len(data["history"]), 1)

    def test_get_history_detail(self):
        calculate_response = self.client.post(
            "/api/calculate",
            json={
                "operation": "add",
                "a": 3,
                "b": 4,
            },
        )

        calculation_id = calculate_response.get_json()["history_id"]

        response = self.client.get(
            f"/api/history/{calculation_id}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])

    def test_get_nonexistent_history(self):
        response = self.client.get("/api/history/999999")

        self.assertEqual(response.status_code, 404)

    def test_delete_history(self):
        calculate_response = self.client.post(
            "/api/calculate",
            json={
                "operation": "add",
                "a": 8,
                "b": 2,
            },
        )

        calculation_id = calculate_response.get_json()["history_id"]

        response = self.client.delete(
            f"/api/history/{calculation_id}"
        )

        self.assertEqual(response.status_code, 200)

    def test_clear_history(self):
        for number in range(3):
            self.client.post(
                "/api/calculate",
                json={
                    "operation": "add",
                    "a": number,
                    "b": 1,
                },
            )

        response = self.client.delete("/api/history")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["deleted_count"], 3)

    # --------------------------------------------------
    # Saved Calculations API
    # --------------------------------------------------

    def test_create_saved_calculation(self):
        response = self.client.post(
            "/api/saved-calculations",
            json={
                "name": "My calculation",
                "expression": "5 + 5",
                "result": "10",
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.get_json()["success"])

    def test_get_saved_calculations(self):
        self.client.post(
            "/api/saved-calculations",
            json={
                "name": "Addition",
                "expression": "2 + 3",
                "result": "5",
            },
        )

        response = self.client.get("/api/saved-calculations")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            len(response.get_json()["calculations"]),
            1,
        )

    def test_get_saved_calculation_detail(self):
        create_response = self.client.post(
            "/api/saved-calculations",
            json={
                "name": "Test calculation",
                "expression": "9 * 9",
                "result": "81",
            },
        )

        calculation_id = create_response.get_json()["id"]

        response = self.client.get(
            f"/api/saved-calculations/{calculation_id}"
        )

        self.assertEqual(response.status_code, 200)

    def test_update_saved_calculation(self):
        create_response = self.client.post(
            "/api/saved-calculations",
            json={
                "name": "Original",
                "expression": "2 + 2",
                "result": "4",
            },
        )

        calculation_id = create_response.get_json()["id"]

        response = self.client.put(
            f"/api/saved-calculations/{calculation_id}",
            json={
                "name": "Updated",
                "expression": "3 + 3",
                "result": "6",
            },
        )

        self.assertEqual(response.status_code, 200)

    def test_delete_saved_calculation(self):
        create_response = self.client.post(
            "/api/saved-calculations",
            json={
                "name": "Delete me",
                "expression": "1 + 1",
                "result": "2",
            },
        )

        calculation_id = create_response.get_json()["id"]

        response = self.client.delete(
            f"/api/saved-calculations/{calculation_id}"
        )

        self.assertEqual(response.status_code, 200)

    def test_get_nonexistent_saved_calculation(self):
        response = self.client.get(
            "/api/saved-calculations/999999"
        )

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
