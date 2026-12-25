import yfinance as yf
from typing import Any

def normalize_yahoo_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()

    if symbol.endswith((".NS", ".BO")):
        return symbol

    return f"{symbol}.NS"

def classify_stock_industry(symbol: str) -> dict[str, Any]:

    try:
        ticker_symbol = normalize_yahoo_symbol(symbol)
        ticker = yf.Ticker(ticker_symbol)
        info = ticker.info

        sector = info.get("sector")
        industry = info.get("industry")
        business_summary = info.get("longBusinessSummary")

        # Check whether sufficient classification data exists
        if not sector and not industry:
            return {
                "symbol": symbol,
                "status": "incomplete",
                "error": "Industry classification data unavailable"
            }

        return {
            "symbol": symbol,

            "company_name": (
                info.get("longName")
                or info.get("shortName")
            ),

            "classification": {
                "sector": sector,
                "industry": industry,
                "sector_key": info.get("sectorKey"),
                "industry_key": info.get("industryKey")
            },

            "business_profile": {
                "business_summary": business_summary,
                "country": info.get("country"),
                "website": info.get("website"),
                "exchange": info.get("exchange"),
                "quote_type": info.get("quoteType")
            },

            "source": "Yahoo Finance",
            "status": "completed"
        }

    except Exception as e:

        return {
            "symbol": symbol,
            "status": "failed",
            "error": str(e)
        }