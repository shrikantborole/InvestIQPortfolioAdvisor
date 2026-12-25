from unittest.mock import patch

from src.agents.market_data_agent import (
    fetch_portfolio_market_data
)


sample_state = {
    "portfolio": {
        "holdings": [
            {"symbol": "RELIANCE"},
            {"symbol": "TCS"}
        ]
    },
    "stock_universe": [
        {"symbol": "MARUTI"},
        {"symbol": "TCS"}
    ]
}


def mock_market_data(symbol):

    if symbol == "TCS":
        raise Exception("Simulated unexpected API exception")

    return {
        "symbol": symbol,
        "status": "success",
        "latest_close": 1200
    }


with patch(
    "src.agents.market_data_agent.fetch_stock_market_data",
    side_effect=mock_market_data
):

    result = fetch_portfolio_market_data(sample_state)


market_data = result["market_data"]

print("\n========== MARKET DATA EXCEPTION TEST ==========")

print("Overall status:", market_data["status"])
print("Total requested:", market_data["total_requested"])
print("Successful:", market_data["successful"])
print("Failed:", market_data["failed"])

for symbol, data in market_data["stocks"].items():
    print(symbol, ":", data["status"])

assert market_data["status"] == "partial"
assert market_data["total_requested"] == 3
assert market_data["successful"] == 2
assert market_data["failed"] == 1

assert market_data["stocks"]["TCS"]["status"] == "error"
assert market_data["stocks"]["RELIANCE"]["status"] == "success"
assert market_data["stocks"]["MARUTI"]["status"] == "success"

print("\nTEST PASSED: Agent continued after unexpected exception.")