import yfinance as yf
from typing import Any

def normalize_yahoo_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()

    if symbol.endswith((".NS", ".BO")):
        return symbol

    return f"{symbol}.NS"

def fetch_valuation_data(symbol: str) -> dict[str, Any]:

    try:
        ticker_symbol = normalize_yahoo_symbol(symbol)
        ticker = yf.Ticker(ticker_symbol)

        info = ticker.info or {}

        if not info:
            return {
                "symbol": symbol,
                "status": "unavailable",
                "error": "Valuation data unavailable from Yahoo Finance"
            }

        valuation_data = {
            "symbol": symbol,
            "company_name": info.get("longName") or info.get("shortName"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),

            "valuation_metrics": {
                "current_price": info.get("currentPrice"),
                "market_cap": info.get("marketCap"),

                "pe_ratio": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "pb_ratio": info.get("priceToBook"),

                "peg_ratio": info.get("pegRatio"),
                "enterprise_value": info.get("enterpriseValue"),
                "ev_to_ebitda": info.get("enterpriseToEbitda"),

                "earnings_growth": info.get("earningsGrowth"),
                "revenue_growth": info.get("revenueGrowth")
            },

            "source": "Yahoo Finance",
            "status": "success"
        }

        return valuation_data

    except Exception as e:

        return {
            "symbol": symbol,
            "status": "failed",
            "error": str(e)
        }