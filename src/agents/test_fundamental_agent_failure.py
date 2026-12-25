
from unittest.mock import patch

from src.agents.fundamental_analysis_agent import analyze_multiple_stocks


sample_stocks = [
    {"symbol": "RELIANCE"},
    {"symbol": "INVALIDSTOCK"},
    {"symbol": "TCS"}
]


def mock_analyze_stock(symbol):

    if symbol == "INVALIDSTOCK":
        return {
            "symbol": symbol,
            "status": "unavailable",
            "error": "Fundamental data unavailable"
        }

    return {
        "symbol": symbol,
        "status": "completed"
    }


with patch(
    "src.agents.fundamental_analysis_agent.analyze_stock_fundamentals",
    side_effect=mock_analyze_stock
):
    result = analyze_multiple_stocks(sample_stocks)


print("========== FUNDAMENTAL AGENT FAILURE TEST ==========")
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

print("\nTEST PASSED: Agent continued after one stock failed.")

# ============================================================
# TEST 2: ALL STOCKS FAIL
# ============================================================

def mock_all_fail(symbol):
    return {
        "symbol": symbol,
        "status": "unavailable",
        "error": "Fundamental data unavailable"
    }


with patch(
    "src.agents.fundamental_analysis_agent.analyze_stock_fundamentals",
    side_effect=mock_all_fail
):
    failed_result = analyze_multiple_stocks(sample_stocks)


print("\n========== ALL FUNDAMENTAL STOCKS FAILURE TEST ==========")
print("Overall status:", failed_result["status"])
print("Total stocks:", failed_result["total_stocks"])
print("Successful:", failed_result["successful_count"])
print("Failed:", failed_result["failed_count"])


assert failed_result["status"] == "failed"
assert failed_result["successful_count"] == 0
assert failed_result["failed_count"] == 3

print("\nTEST PASSED: Complete fundamental analysis failure handled.")

