from flask import Flask, jsonify, render_template, request
import uvicorn

from src.portfolio.upload import portfolio_bp
from src.investor.profile import build_investor_profile
from src.investor.validator import validate_investor_profile
from src.investor.risk_profiler import calculate_risk_profile
from src.api.analysis import analysis_bp

app = Flask(__name__)
app.register_blueprint(portfolio_bp)
app.register_blueprint(analysis_bp)

@app.route("/")
def home():
    return {
        "message": "Welcome to InvestIQ!",
        "status": "Application is running"
    }


@app.route("/health")
def health_check():
    return {
        "status": "healthy"
    }
    

@app.route("/investor/profile", methods=["POST"])
def create_investor_profile():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Investor information is required"
        }), 400

    # Step 1: Build investor profile
    profile = build_investor_profile(data)

    # Step 2: Validate profile
    validation = validate_investor_profile(profile)

    if not validation["is_valid"]:
        return jsonify({
            "message": "Investor profile validation failed",
            "validation": validation
        }), 422

    # Step 3: Calculate risk profile
    risk_profile = calculate_risk_profile(profile)

    # Step 4: Return combined result
    return jsonify({
        "message": "Investor profile created successfully",
        "investor_profile": profile,
        "validation": validation,
        "risk_profile": risk_profile
    }), 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)