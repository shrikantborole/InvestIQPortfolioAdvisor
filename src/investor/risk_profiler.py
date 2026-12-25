
def calculate_risk_profile(profile):

    # Risk tolerance score: based on declared appetite
    tolerance_scores = {
        "conservative": 1,
        "moderate": 2,
        "aggressive": 3
    }

    tolerance_score = tolerance_scores.get(
        profile["risk_appetite"].lower(), 0
    )

    # Risk capacity score: based on financial circumstances
    capacity_score = 0

    age = int(profile["age"])
    income = float(profile["annual_income"])
    expenses = float(profile["monthly_expenses"])
    horizon = profile["investment_horizon"]

    # Investment horizon
    horizon_scores = {
        "less_than_1_year": 0,
        "1-3_years": 1,
        "3-5_years": 2,
        "5-10_years": 3,
        "more_than_10_years": 4
    }

    capacity_score += horizon_scores.get(horizon, 0)

    # Financial surplus
    annual_expenses = expenses * 12
    surplus = income - annual_expenses

    if income > 0:
        savings_ratio = surplus / income

        if savings_ratio >= 0.30:
            capacity_score += 3
        elif savings_ratio >= 0.15:
            capacity_score += 2
        elif savings_ratio > 0:
            capacity_score += 1

    # Emergency fund
    if profile["has_emergency_fund"]:
        capacity_score += 2

    # Investment experience
    experience_scores = {
        "beginner": 0,
        "intermediate": 1,
        "experienced": 2
    }

    capacity_score += experience_scores.get(
        profile["investment_experience"].lower(), 0
    )

    # Age adjustment
    if age < 35:
        capacity_score += 2
    elif age <= 50:
        capacity_score += 1

    # Convert capacity score into classification
    if capacity_score <= 4:
        capacity_class = "conservative"
    elif capacity_score <= 8:
        capacity_class = "moderate"
    else:
        capacity_class = "aggressive"

    # Final classification: use the more cautious of the two
    risk_order = {
        "conservative": 1,
        "moderate": 2,
        "aggressive": 3
    }

    final_score = min(
        tolerance_score,
        risk_order[capacity_class]
    )

    classifications = {
        1: "conservative",
        2: "moderate",
        3: "aggressive"
    }

    return {
        "risk_tolerance": profile["risk_appetite"],
        "risk_tolerance_score": tolerance_score,
        "risk_capacity_score": capacity_score,
        "risk_capacity": capacity_class,
        "final_risk_profile": classifications[final_score],
        "financial_surplus": round(surplus, 2)
    }
