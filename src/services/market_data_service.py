
import yfinance as yf


def normalize_yahoo_symbol(symbol: str) -> str:
    """
    Normalize NSE/BSE symbols for Yahoo Finance.
    Examples:
        RELIANCE -> RELIANCE.NS
        RELIANCE.NS -> RELIANCE.NS
        BSE stock ending in .BO remains unchanged.
    """

    symbol = symbol.strip().upper()

    if symbol.endswith((".NS", ".BO")):
        return symbol

    return f"{symbol}.NS"


def fetch_stock_market_data(symbol, period="1y"):
    """
    Fetches daily historical market data.

    Returns latest available daily close and
    historical daily closing prices.
    """

    ticker_symbol = normalize_yahoo_symbol(symbol)

    try:
        ticker = yf.Ticker(ticker_symbol)

        history = ticker.history(
            period=period,
            interval="1d",
            auto_adjust=False
        )

        if history.empty:
            return {
                "symbol": symbol,
                "ticker": ticker_symbol,
                "status": "unavailable",
                "message": "No historical market data found."
            }

        history = history.dropna(subset=["Close"])

        if history.empty:
            return {
                "symbol": symbol,
                "ticker": ticker_symbol,
                "status": "unavailable",
                "message": "No valid closing prices found."
            }

        latest_row = history.iloc[-1]
        latest_date = history.index[-1]

        historical_prices = []

        for date, row in history.iterrows():
            historical_prices.append({
                "date": date.strftime("%Y-%m-%d"),
                "close": round(float(row["Close"]), 2)
            })

        return {
            "symbol": symbol,
            "ticker": ticker_symbol,
            "status": "success",
            "data_source": "Yahoo Finance",
            "price_type": "daily_close",
            "latest_close": round(
                float(latest_row["Close"]), 2
            ),
            "price_date": latest_date.strftime("%Y-%m-%d"),
            "historical_prices": historical_prices
        }

    except Exception as error:

        return {
            "symbol": symbol,
            "ticker": ticker_symbol,
            "status": "error",
            "message": str(error)
        }
