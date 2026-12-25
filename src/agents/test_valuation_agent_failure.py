
from unittest.mock import patch

from src.agents.valuation_analysis_agent import analyze_multiple_valuations


sample_symbols = [
    "RELIANCE",
    "INVALIDSTOCK",
    "TCS"
]


def mock_analyze_stock_valuation(symbol):

    if symbol == "INVALIDSTOCK":
        return {
            "symbol": symbol,
            "status": "unavailable",
            "error": "Valuation data unavailable"
        }

    return {
        "symbol": symbol,
        "status": "completed"
    }


with patch(
    "src.agents.valuation_analysis_agent.analyze_stock_valuation",
    side_effect=mock_analyze_stock_valuation
):
    result = analyze_multiple_valuations(sample_symbols)


print("========== VALUATION AGENT FAILURE TEST ==========")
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

print("\nTEST PASSED: Valuation agent continued after one stock failed.")

def mock_all_failed(symbol):
    return {
        "symbol": symbol,
        "status": "unavailable",
        "error": "Valuation data unavailable"
    }


with patch(
    "src.agents.valuation_analysis_agent.analyze_stock_valuation",
    side_effect=mock_all_failed
):
    result = analyze_multiple_valuations(sample_symbols)

print("\n========== VALUATION ALL-FAILED TEST ==========")
print("Overall status:", result["status"])
print("Total stocks:", result["total_stocks"])
print("Successful:", result["successful_count"])
print("Failed:", result["failed_count"])

assert result["status"] == "failed"
assert result["total_stocks"] == 3
assert result["successful_count"] == 0
assert result["failed_count"] == 3

print("\nTEST PASSED: Valuation agent handles all stocks failing.")
