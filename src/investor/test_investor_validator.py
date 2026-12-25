
from src.investor.profile import build_investor_profile
from src.investor.validator import validate_investor_profile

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

print("Investor Profile:")
print(profile)

print("\nValidation Result:")
print(validation)
