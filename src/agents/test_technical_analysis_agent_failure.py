from unittest.mock import patch

from src.agents.technical_analysis_agent import (
    run_technical_analysis
)


sample_state = {
    "market_data": {
        "stocks": {
            "RELIANCE": {
                "status": "success",
                "historical_prices": [{"close": 1200}]
            },
            "TCS": {
                "status": "success",
                "historical_prices": [{"close": 3500}]
            },
            "INVALIDSTOCK": {
                "status": "unavailable",
                "historical_prices": []
            }
        }
    }
}


def mock_successful_analysis(prices):
    return {
        "status": "completed",
        "sma_20": 1200,
        "rsi_14": 55
    }


def mock_failed_analysis(prices):
    return {
        "status": "failed",
        "error": "Insufficient historical data"
    }


# ==================================================
# TEST 1: ALL STOCKS SUCCESSFUL
# ==================================================

successful_state = {
    "market_data": {
        "stocks": {
            "RELIANCE": {
                "status": "success",
                "historical_prices": [{"close": 1200}]
            },
            "TCS": {
                "status": "success",
                "historical_prices": [{"close": 3500}]
            }
        }
    }
}

with patch(
    "src.agents.technical_analysis_agent.calculate_technical_indicators",
    side_effect=mock_successful_analysis
):
    result = run_technical_analysis(successful_state)

print("\n========== TECHNICAL ALL-SUCCESS TEST ==========")
print(result["technical_analysis"])

assert result["technical_analysis"]["status"] == "completed"
assert result["technical_analysis"]["successful_count"] == 2
assert result["technical_analysis"]["failed_count"] == 0

print("TEST 1 PASSED")


# ==================================================
# TEST 2: ONE STOCK FAILED
# ==================================================

def mock_mixed_analysis(prices):
    if prices[0]["close"] == 1200:
        return mock_successful_analysis(prices)

    return mock_failed_analysis(prices)


with patch(
    "src.agents.technical_analysis_agent.calculate_technical_indicators",
    side_effect=mock_mixed_analysis
):
    result = run_technical_analysis(sample_state)

print("\n========== TECHNICAL PARTIAL-FAILURE TEST ==========")
print(result["technical_analysis"])

assert result["technical_analysis"]["status"] == "partial"
assert result["technical_analysis"]["successful_count"] == 1
assert result["technical_analysis"]["failed_count"] == 2

print("TEST 2 PASSED")


# ==================================================
# TEST 3: ALL STOCKS FAILED
# ==================================================

all_failed_state = {
    "market_data": {
        "stocks": {
            "RELIANCE": {
                "status": "success",
                "historical_prices": [{"close": 1200}]
            },
            "TCS": {
                "status": "success",
                "historical_prices": [{"close": 3500}]
            }
        }
    }
}

with patch(
    "src.agents.technical_analysis_agent.calculate_technical_indicators",
    side_effect=mock_failed_analysis
):
    result = run_technical_analysis(all_failed_state)

print("\n========== TECHNICAL ALL-FAILED TEST ==========")
print(result["technical_analysis"])

assert result["technical_analysis"]["status"] == "failed"
assert result["technical_analysis"]["successful_count"] == 0
assert result["technical_analysis"]["failed_count"] == 2

print("TEST 3 PASSED")


print("\nALL TECHNICAL ANALYSIS FAILURE TESTS PASSED!")