from unittest.mock import patch

from src.agents.technical_analysis_agent import (
    run_technical_analysis
)


sample_state = {
    "market_data": {
        "stocks": {
            "RELIANCE": {
                "status": "success",
                "historical_prices": [{"close": 100}]
            },
            "INVALIDSTOCK": {
                "status": "success",
                "historical_prices": [{"close": 100}]
            },
            "TCS": {
                "status": "success",
                "historical_prices": [{"close": 100}]
            }
        }
    },
    "analysis_results": {}
}


def mock_technical_analysis(prices):

    call_number = mock_technical_analysis.call_count
    mock_technical_analysis.call_count += 1

    # Second stock: INVALIDSTOCK
    if call_number == 1:
        raise Exception(
            "Simulated technical analysis error"
        )

    return {"status": "completed"}


mock_technical_analysis.call_count = 0


with patch(
    "src.agents.technical_analysis_agent.calculate_technical_indicators",
    side_effect=mock_technical_analysis
):
    result = run_technical_analysis(sample_state)


technical = result["technical_analysis"]

print("\n========== TECHNICAL EXCEPTION TEST ==========")
print("Overall status:", technical["status"])
print("Total stocks:", technical["total_stocks"])
print("Successful:", technical["successful_count"])
print("Failed:", technical["failed_count"])

for stock in technical["stocks"]:
    print(stock["symbol"], ":", stock["status"])


assert technical["status"] == "partial"
assert technical["total_stocks"] == 3
assert technical["successful_count"] == 2
assert technical["failed_count"] == 1

print("\nTEST PASSED: Remaining stocks continued after exception.")