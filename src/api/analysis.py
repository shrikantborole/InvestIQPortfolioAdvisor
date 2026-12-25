
from flask import Blueprint, request, jsonify

from src.core.application_state import build_application_state
from src.graph.basic_graph import build_basic_graph
import json

from src.investor.profile import build_investor_profile
from src.investor.validator import validate_investor_profile
from src.investor.risk_profiler import calculate_risk_profile
import pandas as pd

from src.portfolio.normalizer import normalize_portfolio
from src.portfolio.validator import validate_portfolio
from src.portfolio.portfolio_builder import build_portfolio

analysis_bp = Blueprint(
    "analysis",
    __name__,
    url_prefix="/analysis"
)


@analysis_bp.route("/initialize", methods=["POST"])
def initialize_analysis():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "message": "Request body is required."
        }), 400

    investor_response = data.get("investor_response")
    portfolio_response = data.get("portfolio_response")

    if not isinstance(investor_response, dict):
        return jsonify({
            "message": "Valid investor_response is required."
        }), 400

    if not isinstance(portfolio_response, dict):
        return jsonify({
            "message": "Valid portfolio_response is required."
        }), 400

    try:
        application_state = build_application_state(
            investor_response,
            portfolio_response
        )

        return jsonify({
            "message": "Analysis initialized successfully.",
            "application_state": application_state
        }), 200

    except ValueError as e:
        return jsonify({
            "message": str(e)
        }), 422

    except Exception:
        return jsonify({
            "message": "Unable to initialize analysis."
        }), 500

@analysis_bp.route("/run", methods=["POST"])
def run_analysis():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "message": "Request body is required."
        }), 400

    investor_response = data.get("investor_response")
    portfolio_response = data.get("portfolio_response")

    if not isinstance(investor_response, dict):
        return jsonify({
            "message": "Valid investor_response is required."
        }), 400

    if not isinstance(portfolio_response, dict):
        return jsonify({
            "message": "Valid portfolio_response is required."
        }), 400

    try:
        # 1. Build initial application state
        application_state = build_application_state(
            investor_response,
            portfolio_response
        )

        # 2. Add optional research inputs
        application_state["stock_universe"] = data.get(
            "stock_universe", []
        )

        application_state["sector_research"] = data.get(
            "sector_research", []
        )

        # 3. Build LangGraph
        graph = build_basic_graph()

        # 4. Execute complete portfolio analysis
        result = graph.invoke(application_state)

        # 5. Return analysis response
        return jsonify({
            "message": "Portfolio analysis completed.",
            "analysis_status": result.get("analysis_status"),

            "portfolio_summary": result.get(
                "analysis_results", {}
            ).get("portfolio_summary"),

            "analysis_results": result.get(
                "analysis_results", {}
            ),

            "entry_price_recommendations": result.get(
                "entry_price_recommendations", {}
            ),

            "final_report": result.get("final_report")
        }), 200

    except ValueError as error:
        return jsonify({
            "message": str(error)
        }), 422

    except Exception as error:
        return jsonify({
            "message": "Unable to execute portfolio analysis.",
            "error": str(error)
        }), 500

@analysis_bp.route("/upload-and-run", methods=["POST"])
def upload_and_run_analysis():

    # Step 1: Check uploaded file
    if "file" not in request.files:
        return jsonify({"message": "Portfolio file is required."}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"message": "Please select a file."}), 400

    # Step 2: Read investor information
    investor_data = request.form.get("investor_data")

    if not investor_data:
        return jsonify({"message": "Investor information is required."}), 400

    try:
        investor_data = json.loads(investor_data)

        if not isinstance(investor_data, dict):
            return jsonify({"message": "Investor information must be a JSON object."}), 400

        # Step 3: Read portfolio file
        filename = file.filename.lower()

        if filename.endswith(".csv"):
            df = pd.read_csv(file)

        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file)

        else:
            return jsonify({
                "message": "Only CSV and Excel files are supported."
            }), 400

        # Step 4: Normalize portfolio
        normalized_result = normalize_portfolio(df)

        if normalized_result["missing_fields"]:
            return jsonify({
                "message": "Portfolio is incomplete.",
                "broker": normalized_result["broker"],
                "missing_fields": normalized_result["missing_fields"]
            }), 400

        # Step 5: Validate portfolio
        validation = validate_portfolio(normalized_result["data"])

        if not validation["is_valid"]:
            return jsonify({
                "message": "Portfolio validation failed.",
                "validation": validation
            }), 422

        # Step 6: Build standard portfolio
        portfolio_result = build_portfolio(
            normalized_result["broker"],
            normalized_result["data"]
        )

        portfolio_response = {
            "portfolio": portfolio_result["portfolio"]
        }

        # Step 7: Build investor profile
        investor_profile = build_investor_profile(investor_data)

        profile_validation = validate_investor_profile(investor_profile)

        if not profile_validation["is_valid"]:
            return jsonify({
                "message": "Investor profile validation failed.",
                "validation": profile_validation
            }), 422

        risk_profile = calculate_risk_profile(investor_profile)

        investor_response = {
            "investor_profile": investor_profile,
            "risk_profile": risk_profile
        }

        # Step 8: Build application state
        application_state = build_application_state(
            investor_response,
            portfolio_response
        )

        application_state["stock_universe"] = []
        application_state["sector_research"] = []

        # Step 9: Execute LangGraph
        graph = build_basic_graph()
        result = graph.invoke(application_state)

        # Step 10: Return final report
        return jsonify({
            "message": "Portfolio analysis completed successfully.",
            "broker": normalized_result["broker"],
            "analysis_status": result.get("analysis_status"),
            "portfolio_summary": result.get("analysis_results", {}).get("portfolio_summary"),
            "analysis_results": result.get("analysis_results", {}),
            "entry_price_recommendations": result.get("entry_price_recommendations", {}),
            "final_report": result.get("final_report")
        }), 200

    except json.JSONDecodeError:
        return jsonify({
            "message": "Investor information contains invalid JSON."
        }), 400

    except ValueError as error:
        return jsonify({"message": str(error)}), 422

    except Exception as error:
        return jsonify({
            "message": "Unable to execute portfolio analysis.",
            "error": str(error)
        }), 500