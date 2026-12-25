
from unittest.mock import patch

from src.agents.market_data_agent import fetch_portfolio_market_data


# Sample portfolio with two holdings and one candidate
sample_state = {
    "portfolio": {
        "holdings": [
            {"symbol": "RELIANCE"},
            {"symbol": "INVALIDSTOCK"}
        ]
    },
    "stock_universe": [
        {"symbol": "TCS"},
        {"symbol": "RELIANCE"}  # Duplicate test
    ]
}


# Simulate one failed stock and two successful stocks
def mock_fetch_stock_market_data(symbol):

    if symbol == "INVALIDSTOCK":
        return {
            "symbol": symbol,
            "status": "unavailable",
            "message": "No historical market data found."
        }

    return {
        "symbol": symbol,
        "status": "success",
        "latest_close": 1000
    }


with patch(
    "src.agents.market_data_agent.fetch_stock_market_data",
    side_effect=mock_fetch_stock_market_data
):
    result = fetch_portfolio_market_data(sample_state)


market_data = result["market_data"]

print("========== MARKET DATA AGENT FAILURE TEST ==========")
print("Overall status:", market_data["status"])
print("Total requested:", market_data["total_requested"])
print("Successful:", market_data["successful"])
print("Failed:", market_data["failed"])

print("\nIndividual stock results:")

for symbol, data in market_data["stocks"].items():
    print(symbol, ":", data["status"])


# Verify expected results
assert market_data["status"] == "partial"
assert market_data["total_requested"] == 3
assert market_data["successful"] == 2
assert market_data["failed"] == 1

print("\nTEST PASSED: Agent continued after one stock failed.")


# ============================================================
# TEST 2: ALL STOCKS FAIL
# ============================================================

def mock_all_fail(symbol):
    return {
        "symbol": symbol,
        "status": "unavailable",
        "message": "No historical market data found."
    }


with patch(
    "src.agents.market_data_agent.fetch_stock_market_data",
    side_effect=mock_all_fail
):
    failed_result = fetch_portfolio_market_data(sample_state)


failed_market_data = failed_result["market_data"]

print("\n========== ALL STOCKS FAILURE TEST ==========")
print("Overall status:", failed_market_data["status"])
print("Total requested:", failed_market_data["total_requested"])
print("Successful:", failed_market_data["successful"])
print("Failed:", failed_market_data["failed"])

assert failed_market_data["status"] == "failed"
assert failed_market_data["successful"] == 0
assert failed_market_data["failed"] == 3

print("\nTEST PASSED: Complete market data failure handled correctly.")
