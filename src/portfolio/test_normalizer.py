
import pandas as pd

from src.portfolio.normalizer import normalize_portfolio


data = {
    "Symbol": ["AFCONS", "AMBER", "ANURAS"],
    "ISIN": [
        "INE101I01011",
        "INE371P01015",
        "INE930P01018"
    ],
    "Sector": [
        "ENGINEERING & CAPITAL GOODS",
        "ENGINEERING & CAPITAL GOODS",
        "CHEMICALS"
    ],
    "Quantity Available": [20, 1, 7],
    "Quantity Discrepant": [0, 0, 0],
    "Quantity Long Term": [20, 1, 7],
    "Quantity Pledged (Margin)": [0, 0, 0],
    "Quantity Pledged (Loan)": [0, 0, 0],
    "Average Price": [463, 7270, 555],
    "Previous Closing Price": [190.25, 6350.9, 1352],
    "Unrealized P&L": [-5455, -919.1, 5579],
    "Unrealized P&L Pct.": [-58.9093, -12.6424, 143.6036]
}

df = pd.DataFrame(data)

result = normalize_portfolio(df)

print("Detected Broker:", result["broker"])

print("\nMissing Fields:", result["missing_fields"])

print("\nNormalized Portfolio:")

print(result["data"].to_string(index=False))
