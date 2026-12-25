from unittest.mock import patch

from src.agents.valuation_analysis_agent import (
    analyze_multiple_valuations
)


sample_symbols = [
    "RELIANCE",
    "INVALIDSTOCK",
    "TCS"
]


def mock_analyze_stock(symbol):

    if symbol == "INVALIDSTOCK":
        raise Exception("Simulated unexpected valuation error")

    return {
        "symbol": symbol,
        "status": "completed"
    }


with patch(
    "src.agents.valuation_analysis_agent.analyze_stock_valuation",
    side_effect=mock_analyze_stock
):

    result = analyze_multiple_valuations(sample_symbols)


print("\n========== VALUATION EXCEPTION TEST ==========")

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

assert result["stocks"][1]["status"] == "error"

print("\nTEST PASSED: Remaining stocks continued after exception.")