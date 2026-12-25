from unittest.mock import patch

from src.agents.fundamental_analysis_agent import (
    analyze_multiple_stocks
)


sample_stocks = [
    {"symbol": "RELIANCE"},
    {"symbol": "INVALIDSTOCK"},
    {"symbol": "TCS"}
]


def mock_analyze_stock(symbol):

    if symbol == "INVALIDSTOCK":
        raise Exception("Simulated unexpected fundamental error")

    return {
        "symbol": symbol,
        "status": "completed"
    }


with patch(
    "src.agents.fundamental_analysis_agent.analyze_stock_fundamentals",
    side_effect=mock_analyze_stock
):

    result = analyze_multiple_stocks(sample_stocks)


print("\n========== FUNDAMENTAL EXCEPTION TEST ==========")

print("Overall status:", result["status"])
print("Total stocks:", result["total_stocks"])
print("Successful:", result["successful_count"])
print("Failed:", result["failed_count"])

for stock in result["stocks"]:
    print(stock["symbol"], ":", stock["status"])


assert result["status"] == "partial"
assert result["total_stocks"] == 3
assert result["successful_count"] == 2
assert result["failed_count"] == 1

print("\nTEST PASSED: Remaining stocks continued after exception.")