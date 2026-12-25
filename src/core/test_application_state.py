
from src.core.application_state import build_application_state


# Simulated Investor API response
investor_response = {
    "investor_profile": {
        "age": 32,
        "annual_income": 1200000,
        "monthly_expenses": 40000,
        "investment_goal": "wealth_creation",
        "investment_horizon": "3-5_years",
        "risk_appetite": "moderate",
        "investment_experience": "intermediate",
        "has_emergency_fund": True,
        "existing_investments": ["stocks", "mutual_funds", "fd"]
    },
    "risk_profile": {
        "risk_tolerance": "moderate",
        "risk_tolerance_score": 2,
        "risk_capacity_score": 9,
        "risk_capacity": "aggressive",
        "final_risk_profile": "moderate",
        "financial_surplus": 720000
    }
}


# Simulated Portfolio API response
portfolio_response = {
    "portfolio": {
        "broker": "Zerodha",
        "holdings": [
            {
                "symbol": "AFCONS",
                "quantity": 20,
                "average_price": 463,
                "previous_close": 190.25,
                "unrealized_pnl": -5455
            },
            {
                "symbol": "AMBER",
                "quantity": 1,
                "average_price": 7270,
                "previous_close": 6350.90,
                "unrealized_pnl": -919.10
            }
        ],
        "summary": {
            "total_stocks": 2,
            "total_investment": 16530,
            "previous_close_value": 10155.90,
            "total_unrealized_pnl": -6374.10
        }
    }
}


# Build combined application state
state = build_application_state(
    investor_response,
    portfolio_response
)

print("Combined Application State:")
print(state)

print("\nInvestor Risk Profile:")
print(state["risk_profile"]["final_risk_profile"])

print("\nPortfolio Broker:")
print(state["portfolio"]["broker"])

print("\nTotal Holdings:")
print(len(state["portfolio"]["holdings"]))

print(
    "\nFundamental Analysis:",
    state["fundamental_analysis"]
)
