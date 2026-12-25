
from unittest.mock import patch

from src.services.valuation_data_service import fetch_valuation_data


# Simulate Yahoo Finance returning empty information
class MockTicker:
    @property
    def info(self):
        return {}


with patch(
    "src.services.valuation_data_service.yf.Ticker",
    return_value=MockTicker()
):
    result = fetch_valuation_data("INVALIDSTOCK")


print("========== VALUATION DATA FAILURE TEST ==========")
print(result)

assert result["status"] == "unavailable"
assert result["error"] == "Valuation data unavailable from Yahoo Finance"

print("\nTEST PASSED: Missing valuation data handled correctly.")

# ============================================================
# TEST 2: YAHOO FINANCE EXCEPTION
# ============================================================

with patch(
    "src.services.valuation_data_service.yf.Ticker",
    side_effect=Exception("Simulated Yahoo Finance connection error")
):
    error_result = fetch_valuation_data("INVALIDSTOCK")


print("\n========== VALUATION DATA EXCEPTION TEST ==========")
print(error_result)

assert error_result["status"] == "failed"
assert "Simulated Yahoo Finance connection error" in error_result["error"]

print("\nTEST PASSED: Valuation exception handled correctly.")
