
from src.services.market_data_service import (
    fetch_stock_market_data
)


symbols = ["RELIANCE", "TCS"]

for symbol in symbols:

    print(f"\nFetching data for {symbol}")

    result = fetch_stock_market_data(symbol)

    print("Status:", result["status"])

    if result["status"] == "success":

        print("Ticker:", result["ticker"])
        print("Latest Close:", result["latest_close"])
        print("Price Date:", result["price_date"])

        print(
            "Historical Records:",
            len(result["historical_prices"])
        )

    else:
        print("Message:", result.get("message"))
