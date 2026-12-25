
from src.agents.portfolio_balancing_agent import (
    analyze_portfolio_balance
)

test_state = {
    "sector_allocation": {
        "allocation_complete": True,
        "total_market_value": 100000,
        "sectors": [
            {
                "sector": "Information Technology",
                "market_value": 50000,
                "weight_pct": 50.0
            },
            {
                "sector": "Energy",
                "market_value": 30000,
                "weight_pct": 30.0
            },
            {
                "sector": "Healthcare",
                "market_value": 15000,
                "weight_pct": 15.0
            },
            {
                "sector": "FMCG",
                "market_value": 5000,
                "weight_pct": 5.0
            }
        ]
    },
    "analysis_results": {}
}

result = analyze_portfolio_balance(test_state)

balance = result["rebalancing_recommendations"]

print("\nPortfolio Balance Analysis:")
print("Status:", balance["status"])

print("\nOverweight Sectors:")
for sector in balance["overweight_sectors"]:
    print(sector)

print("\nWarning Sectors:")
for sector in balance["warning_sectors"]:
    print(sector)

print("\nUnderrepresented Sectors:")
for sector in balance["underrepresented_sectors"]:
    print(sector)

print("\nSummary:")
print(balance["summary"])