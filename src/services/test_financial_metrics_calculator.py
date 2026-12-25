from pprint import pprint

from src.services.fundamental_data_service import (
    fetch_fundamental_data
)

from src.services.financial_metrics_calculator import (
    calculate_financial_metrics
)


fundamental_data = fetch_fundamental_data("TMPV.NS")

if fundamental_data["status"] == "success":

    result = calculate_financial_metrics(
        fundamental_data
    )

    print("\nCalculated Financial Metrics:")
    pprint(result)

else:
    print("Fundamental data unavailable:")
    pprint(fundamental_data)