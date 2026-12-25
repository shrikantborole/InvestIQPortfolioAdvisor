
VALID_RISK_APPETITES = ["conservative", "moderate", "aggressive"]

VALID_INVESTMENT_HORIZONS = [
    "less_than_1_year",
    "1-3_years",
    "3-5_years",
    "5-10_years",
    "more_than_10_years"
]

VALID_EXPERIENCE_LEVELS = [
    "beginner",
    "intermediate",
    "experienced"
]

VALID_INVESTMENT_GOALS = [
    "capital_preservation",
    "regular_income",
    "wealth_creation",
    "retirement"
]


def validate_investor_profile(profile):

    errors = []
    warnings = []

    required_fields = [
        "age",
        "annual_income",
        "monthly_expenses",
        "investment_goal",
        "investment_horizon",
        "risk_appetite",
        "investment_experience",
        "has_emergency_fund"
    ]

    # 1. Check required fields
    for field in required_fields:
        if field not in profile or profile[field] is None:
            errors.append(f"Missing required field: {field}")

    # Stop further checks if required fields are missing
    if errors:
        return {
            "is_valid": False,
            "errors": errors,
            "warnings": warnings
        }

    # 2. Validate age
    try:
        age = int(profile["age"])
        if age < 18 or age > 100:
            errors.append("Age must be between 18 and 100.")
    except (ValueError, TypeError):
        errors.append("Age must be a valid number.")

    # 3. Validate income
    try:
        income = float(profile["annual_income"])
        if income < 0:
            errors.append("Annual income cannot be negative.")
    except (ValueError, TypeError):
        errors.append("Annual income must be a valid number.")

    # 4. Validate monthly expenses
    try:
        expenses = float(profile["monthly_expenses"])
        if expenses < 0:
            errors.append("Monthly expenses cannot be negative.")
    except (ValueError, TypeError):
        errors.append("Monthly expenses must be a valid number.")

    # 5. Validate investment goal
    if profile["investment_goal"] not in VALID_INVESTMENT_GOALS:
        errors.append("Invalid investment goal.")

    # 6. Validate investment horizon
    if profile["investment_horizon"] not in VALID_INVESTMENT_HORIZONS:
        errors.append("Invalid investment horizon.")

    # 7. Validate risk appetite
    if profile["risk_appetite"] not in VALID_RISK_APPETITES:
        errors.append("Invalid risk appetite.")

    # 8. Validate investment experience
    if profile["investment_experience"] not in VALID_EXPERIENCE_LEVELS:
        errors.append("Invalid investment experience.")

    # 9. Validate emergency fund
    if not isinstance(profile["has_emergency_fund"], bool):
        errors.append("Emergency fund value must be True or False.")

    # 10. Warnings
    if isinstance(profile["annual_income"], (int, float)) and isinstance(
        profile["monthly_expenses"], (int, float)
    ):
        if profile["monthly_expenses"] * 12 > profile["annual_income"]:
            warnings.append(
                "Annual expenses exceed annual income. Please verify the figures."
            )

    if not isinstance(profile.get("existing_investments", []), list):
        errors.append("Existing investments must be a list.")

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }
