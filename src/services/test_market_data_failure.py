
from unittest.mock import patch
import pandas as pd

from src.services.market_data_service import fetch_stock_market_data


# Simulate Yahoo Finance returning empty historical data
class MockTicker:
    def history(self, **kwargs):
        return pd.DataFrame()


with patch(
    "src.services.market_data_service.yf.Ticker",
    return_value=MockTicker()
):
    result = fetch_stock_market_data("INVALIDSTOCK")

print("========== MARKET DATA FAILURE TEST ==========")
print(result)

assert result["status"] == "unavailable"
assert result["symbol"] == "INVALIDSTOCK"
assert result["ticker"] == "INVALIDSTOCK.NS"

print("\nTEST PASSED: Unavailable stock handled correctly.")
