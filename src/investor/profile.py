def build_investor_profile(data):
    """
    Converts user-provided investor information
    into a standardized investor profile.
    """

    profile = {
        "age": data.get("age"),
        "annual_income": data.get("annual_income"),
        "monthly_expenses": data.get("monthly_expenses"),

        "investment_goal": data.get("investment_goal"),
        "investment_horizon": data.get("investment_horizon"),

        "risk_appetite": data.get("risk_appetite"),
        "investment_experience": data.get("investment_experience"),

        "has_emergency_fund": data.get("has_emergency_fund"),
        "existing_investments": data.get("existing_investments", [])
    }

    return profile
