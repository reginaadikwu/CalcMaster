"""HTTP routes for CalcMaster."""

from flask import jsonify, render_template, request

from core.calculator import calculate
from core.errors import CalcMasterError
from config import Config

from services.history_service import (
    save_calculation as save_history,
    get_history,
    get_calculation,
    delete_calculation,
    clear_history,
)

from services.saved_calculations_service import (
    save_calculation as save_saved_calculation,
    get_saved_calculations,
    get_saved_calculation,
    update_saved_calculation,
    delete_saved_calculation,
)


def register_routes(app):
    """Register all CalcMaster web routes."""

    # --------------------------------------------------
    # Homepage
    # --------------------------------------------------

    @app.get("/")
    def index():
        return render_template("index.html")

    # --------------------------------------------------
    # Arithmetic calculator API
    # --------------------------------------------------

    @app.post("/api/calculate")
    def calculate_endpoint():
        if not request.is_json:
            return jsonify({
                "error": "Request must contain JSON data."
            }), 415

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Invalid JSON request body."
            }), 400

        operation = data.get("operation")
        a = data.get("a")
        b = data.get("b")

        try:
            result = calculate(operation, a, b)

            operation = operation.strip().lower()

            symbols = {
                "add": "+",
                "subtract": "-",
                "multiply": "*",
                "divide": "/",
            }

            expression = f"{a} {symbols[operation]} {b}"

            history_id = save_history(
                expression=expression,
                result=str(result),
                operation=operation,
            )

            return jsonify({
                "success": True,
                "expression": expression,
                "result": result,
                "history_id": history_id,
            }), 200

        except CalcMasterError as exc:
            return jsonify({
                "success": False,
                "error": str(exc),
            }), 400

    # --------------------------------------------------
    # Calculation history API
    # --------------------------------------------------

    @app.get("/api/history")
    def history_endpoint():
        history = get_history(
            limit=app.config.get("HISTORY_LIMIT", 100)
        )

        return jsonify({
            "success": True,
            "history": history,
        }), 200

    @app.get("/api/history/<int:calculation_id>")
    def history_detail_endpoint(calculation_id):
        calculation = get_calculation(calculation_id)

        if calculation is None:
            return jsonify({
                "success": False,
                "error": "Calculation not found.",
            }), 404

        return jsonify({
            "success": True,
            "calculation": calculation,
        }), 200

    @app.delete("/api/history/<int:calculation_id>")
    def delete_history_endpoint(calculation_id):
        deleted = delete_calculation(calculation_id)

        if not deleted:
            return jsonify({
                "success": False,
                "error": "Calculation not found.",
            }), 404

        return jsonify({
            "success": True,
            "message": "Calculation deleted.",
        }), 200

    @app.delete("/api/history")
    def clear_history_endpoint():
        deleted_count = clear_history()

        return jsonify({
            "success": True,
            "deleted_count": deleted_count,
        }), 200

    # --------------------------------------------------
    # Saved calculations API
    # --------------------------------------------------

    @app.get("/api/saved-calculations")
    def saved_calculations_endpoint():
        calculations = get_saved_calculations()

        return jsonify({
            "success": True,
            "calculations": calculations,
        }), 200

    @app.post("/api/saved-calculations")
    def create_saved_calculation_endpoint():
        if not request.is_json:
            return jsonify({
                "error": "Request must contain JSON data."
            }), 415

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Invalid JSON request body."
            }), 400

        try:
            calculation_id = save_saved_calculation(
                name=data.get("name"),
                expression=data.get("expression"),
                result=data.get("result"),
            )

            return jsonify({
                "success": True,
                "id": calculation_id,
                "message": "Calculation saved.",
            }), 201

        except CalcMasterError as exc:
            return jsonify({
                "success": False,
                "error": str(exc),
            }), 400

    @app.get("/api/saved-calculations/<int:calculation_id>")
    def saved_calculation_detail_endpoint(calculation_id):
        calculation = get_saved_calculation(calculation_id)

        if calculation is None:
            return jsonify({
                "success": False,
                "error": "Saved calculation not found.",
            }), 404

        return jsonify({
            "success": True,
            "calculation": calculation,
        }), 200

    @app.put("/api/saved-calculations/<int:calculation_id>")
    def update_saved_calculation_endpoint(calculation_id):
        if not request.is_json:
            return jsonify({
                "error": "Request must contain JSON data."
            }), 415

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Invalid JSON request body."
            }), 400

        try:
            updated = update_saved_calculation(
                calculation_id=calculation_id,
                name=data.get("name"),
                expression=data.get("expression"),
                result=data.get("result"),
            )

            if not updated:
                return jsonify({
                    "success": False,
                    "error": "Saved calculation not found.",
                }), 404

            return jsonify({
                "success": True,
                "message": "Saved calculation updated.",
            }), 200

        except CalcMasterError as exc:
            return jsonify({
                "success": False,
                "error": str(exc),
            }), 400

    @app.delete("/api/saved-calculations/<int:calculation_id>")
    def delete_saved_calculation_endpoint(calculation_id):
        deleted = delete_saved_calculation(calculation_id)

        if not deleted:
            return jsonify({
                "success": False,
                "error": "Saved calculation not found.",
            }), 404

        return jsonify({
            "success": True,
            "message": "Saved calculation deleted.",
        }), 200
