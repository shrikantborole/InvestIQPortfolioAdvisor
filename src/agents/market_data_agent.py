from src.services.market_data_service import (
    fetch_stock_market_data
)


def fetch_portfolio_market_data(state):

    """
    Fetches historical market data for:
    1. Existing portfolio holdings.
    2. Additional candidate stocks in stock_universe.

    Duplicate symbols are fetched only once.
    Unexpected stock-level exceptions are captured
    so that remaining stocks can still be processed.
    """

    # --------------------------------------------------
    # 1. Collect portfolio holdings and candidate stocks
    # --------------------------------------------------

    portfolio = state.get("portfolio", {})
    holdings = portfolio.get("holdings", [])

    stock_universe = state.get("stock_universe", [])

    symbols = []
    seen_symbols = set()

    for stock in holdings + stock_universe:

        symbol = stock.get("symbol")

        if symbol and symbol not in seen_symbols:
            symbols.append(symbol)
            seen_symbols.add(symbol)

    # --------------------------------------------------
    # 2. Fetch market data for each stock
    # --------------------------------------------------

    market_data = {}

    successful_count = 0
    failed_count = 0

    for symbol in symbols:

        try:
            result = fetch_stock_market_data(symbol)

            if not isinstance(result, dict):
                raise ValueError(
                    "Market data service returned invalid response."
                )

        except Exception as error:

            result = {
                "symbol": symbol,
                "status": "error",
                "message": str(error)
            }

        market_data[symbol] = result

        if result.get("status") == "success":
            successful_count += 1
        else:
            failed_count += 1

    # --------------------------------------------------
    # 3. Determine overall status
    # --------------------------------------------------

    if successful_count > 0 and failed_count == 0:
        overall_status = "completed"

    elif successful_count > 0:
        overall_status = "partial"

    else:
        overall_status = "failed"

    # --------------------------------------------------
    # 4. Return updated market data
    # --------------------------------------------------

    return {
        "market_data": {
            "status": overall_status,
            "data_source": "Yahoo Finance",
            "price_type": "daily_close",
            "total_requested": len(market_data),
            "successful": successful_count,
            "failed": failed_count,
            "stocks": market_data
        }
    }