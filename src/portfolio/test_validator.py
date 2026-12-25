
import pandas as pd

from src.portfolio.validator import validate_portfolio


data = {
    "symbol": [
        "AFCONS",
        "AMBER",
        "ANURAS",
        "RELIANCE",
        "TCS"
    ],

    "isin": [
        "INE101I01011",
        "INE371P01015",
        "INE930P01018",
        "INE002A01018",
        "INE467B01029"
    ],

    "quantity_available": [
        20,
        1,
        -7,
        10,
        None
    ],

    "average_price": [
        463,
        7270,
        555,
        0,
        3400
    ],

    "quantity_long_term": [
        20,
        1,
        7,
        10,
        10
    ]
}

df = pd.DataFrame(data)

result = validate_portfolio(df)


print("\n========== VALIDATION REPORT ==========")

print("Valid:", result["is_valid"])

print("Total records:", result["total_records"])

print("Valid records:", result["valid_records"])

print("Invalid records:", result["invalid_records"])


print("\n========== ERRORS ==========")

for error in result["errors"]:
    print("-", error)


print("\n========== WARNINGS ==========")

for warning in result["warnings"]:
    print("-", warning)
