from pprint import pprint

from src.services.fundamental_data_service import (
    fetch_fundamental_data
)


result = fetch_fundamental_data("TMPV.NS")

print("\nFundamental Data Status:")
print(result["status"])

pprint(result)