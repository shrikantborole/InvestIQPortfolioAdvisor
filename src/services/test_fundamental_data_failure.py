
from unittest.mock import patch
import pandas as pd

from src.services.fundamental_data_service import fetch_fundamental_data


# Simulate an unavailable income statement
class MockTicker:

    @property
    def info(self):
        return {}

    @property
    def financials(self):
        return pd.DataFrame()

    @property
    def cashflow(self):
        return pd.DataFrame()

    @property
    def balance_sheet(self):
        return pd.DataFrame()


with patch(
    "src.services.fundamental_data_service.yf.Ticker",
    return_value=MockTicker()
):
    result = fetch_fundamental_data("INVALIDSTOCK")


print("========== FUNDAMENTAL DATA FAILURE TEST ==========")
print(result)

assert result["status"] == "incomplete"
assert result["error"] == "Income statement unavailable"

print("\nTEST PASSED: Missing income statement handled correctly.")

# ============================================================
# TEST 2: YAHOO FINANCE EXCEPTION
# ============================================================

with patch(
    "src.services.fundamental_data_service.yf.Ticker",
    side_effect=Exception("Simulated Yahoo Finance connection error")
):
    error_result = fetch_fundamental_data("INVALIDSTOCK")


print("\n========== FUNDAMENTAL DATA EXCEPTION TEST ==========")
print(error_result)

assert error_result["status"] == "error"
assert "Simulated Yahoo Finance connection error" in error_result["error"]

print("\nTEST PASSED: Yahoo Finance exception handled correctly.")
