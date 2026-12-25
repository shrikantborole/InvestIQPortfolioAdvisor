
import pandas as pd

from flask import Blueprint, request, jsonify
from io import BytesIO

from src.portfolio.normalizer import normalize_portfolio
from src.portfolio.validator import validate_portfolio
from src.portfolio.portfolio_builder import build_portfolio

portfolio_bp = Blueprint(
    "portfolio",
    __name__,
    url_prefix="/portfolio"
)


@portfolio_bp.route("/upload", methods=["POST"])
def upload_portfolio():
    #breakpoint()
    # Step 1: Check whether file exists
    if "file" not in request.files:
        return jsonify({
            "error": "No file uploaded"
        }), 400

    file = request.files["file"]

    # Step 2: Check filename
    if file.filename == "":
        return jsonify({
            "error": "Please select a file"
        }), 400

    # Step 3: Read file extension
    filename = file.filename.lower()

    try:

        # Step 4: Read CSV
        if filename.endswith(".csv"):
            df = pd.read_csv(file)

        # Step 5: Read Excel
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file)

        else:
            return jsonify({
                "error": "Only CSV and Excel files are supported"
            }), 400

        result = normalize_portfolio(df)
        
        
        normalized_df = result["data"]
        # Check whether mandatory columns are available
        if result["missing_fields"]:
            return jsonify({
                "message": "Portfolio is incomplete",
                "broker": result["broker"],
                "missing_fields": result["missing_fields"],
                "action_required": "Please upload a report containing the missing fields"
             }), 400
        
        # Validate normalized portfolio
        validation = validate_portfolio(result["data"])
        
        if not validation["is_valid"]:
            return jsonify({
                    "message": "Portfolio validation failed",
                    "validation": {
                                    "is_valid": validation["is_valid"],
                                    "total_records": validation["total_records"],
                                    "valid_records": validation["valid_records"],
                                    "invalid_records": validation["invalid_records"],
                                    "errors": validation["errors"],
                                    "warnings": validation["warnings"]
                                },
            }), 422


        # Build standard portfolio
        portfolio_result = build_portfolio(
                            result["broker"],
                            result["data"]
        )

        # Step 6: Convert DataFrame to JSON
        records = (
            normalized_df.astype(object)
            .where(pd.notna(normalized_df), None)
            .to_dict(orient="records")
        )
        #print(records)
        # Step 7: Return response
        return jsonify({
            "message": "Portfolio uploaded successfully",

            "upload_details": {
                "broker": result["broker"],
                "filename": file.filename,
                "total_records": len(records),
                "columns": normalized_df.columns.tolist()
            },

            "validation": {
                "is_valid": validation["is_valid"],
                "total_records": validation["total_records"],
                "valid_records": validation["valid_records"],
                "invalid_records": validation["invalid_records"],
                "errors": validation["errors"],
                "warnings": validation["warnings"]
            },

            "normalized_data": records,

            "portfolio": portfolio_result["portfolio"]
        }), 200

    except Exception as e:
        return jsonify({
            "error": f"Unable to process file: {str(e)}"
        }), 400
