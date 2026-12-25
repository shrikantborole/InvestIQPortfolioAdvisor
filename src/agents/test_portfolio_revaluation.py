
from src.agents.portfolio_revaluation_agent import revalue_portfolio


test_state = {

    "portfolio": {
        "holdings": [
            {
                "symbol": "RELIANCE",
                "sector": "Energy",
                "quantity": 10,
                "average_price": 1200
            },
            {
                "symbol": "TCS",
                "sector": "Information Technology",
                "quantity": 5,
                "average_price": 3000
            }
        ]
    },

    "market_data": {
        "stocks": {
            "RELIANCE": {
                "status": "success",
                "latest_close": 1300,
                "price_date": "2026-12-22"
            },
            "TCS": {
                "status": "success",
                "latest_close": 3200,
                "price_date": "2026-12-22"
            }
        }
    },

    "analysis_results": {}
}


result = revalue_portfolio(test_state)

revaluation = result["portfolio_revaluation"]

print("\nPortfolio Revaluation:")
print(revaluation)

print("\nIndividual Stock Valuation:")

for stock in revaluation["stocks"]:
    print(
        stock["symbol"],
        "Market Value:", stock["current_market_value"],
        "P&L:", stock["unrealized_pnl"],
        "Return:", stock["return_pct"],
        "Weight:", stock["portfolio_weight_pct"]
    )

print("\nSector Allocation:")
for sector in revaluation["sector_allocation"]:
    print(sector)