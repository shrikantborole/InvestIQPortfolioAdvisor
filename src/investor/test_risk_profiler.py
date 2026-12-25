
from src.investor.profile import build_investor_profile
from src.investor.validator import validate_investor_profile
from src.investor.risk_profiler import calculate_risk_profile

investor_data = {
    "age": 32,
    "annual_income": 1200000,
    "monthly_expenses": 40000,
    "investment_goal": "wealth_creation",
    "investment_horizon": "3-5_years",
    "risk_appetite": "moderate",
    "investment_experience": "intermediate",
    "has_emergency_fund": True,
    "existing_investments": ["stocks", "mutual_funds", "fd"]
}

profile = build_investor_profile(investor_data)

validation = validate_investor_profile(profile)

if validation["is_valid"]:
    risk_result = calculate_risk_profile(profile)
    print("Risk Profile:")
    print(risk_result)
else:
    print("Invalid Profile:")
    print(validation["errors"])
