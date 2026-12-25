
import pandas as pd

from src.portfolio.portfolio_builder import build_portfolio


data = {

    "symbol": ["AFCONS", "AMBER", "ANURAS"],

    "isin": [
        "INE101I01011",
        "INE371P01015",
        "INE930P01018"
    ],

    "sector": [
        "ENGINEERING & CAPITAL GOODS",
        "ENGINEERING & CAPITAL GOODS",
        "CHEMICALS"
    ],

    "quantity_available": [20, 1, 7],

    "average_price": [463, 7270, 555],

    "previous_close": [190.25, 6350.9, 1352],

    "unrealized_pnl": [-5455, -919.1, 5579],

    "unrealized_pnl_pct": [-58.9093, -12.6424, 143.6036]

}

df = pd.DataFrame(data)

result = build_portfolio("Zerodha", df)

print("\n========== INVESTIQ PORTFOLIO ==========")

print(result)
