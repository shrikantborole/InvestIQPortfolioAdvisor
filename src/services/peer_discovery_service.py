
import yfinance as yf
from typing import Any


def discover_industry_peers(
    symbol: str,
    classification: dict[str, Any],
    max_results: int = 20
) -> dict[str, Any]:

    industry = classification.get("industry")
    industry_key = classification.get("industry_key")
    sector = classification.get("sector")

    if not industry_key:
        return {
            "symbol": symbol,
            "status": "incomplete",
            "message": "Industry key is required for peer discovery.",
            "peers": []
        }

    try:
        industry_data = yf.Industry(industry_key, region="IN")

        peer_candidates = {}

        # Collect candidates from both industry lists.
        company_lists = [
            (
                "top_performing",
                industry_data.top_performing_companies
            ),
            (
                "top_growth",
                industry_data.top_growth_companies
            )
        ]

        for source_name, companies in company_lists:

            if companies is None or companies.empty:
                continue

            for peer_symbol, row in companies.iterrows():

                peer_symbol = str(peer_symbol).upper()

                if peer_symbol == symbol.upper():
                    continue

                if not peer_symbol.endswith((".NS", ".BO")):
                    continue

                if peer_symbol not in peer_candidates:
                    peer_candidates[peer_symbol] = {
                        "symbol": peer_symbol,
                        "company_name": row.get("name"),
                        "last_price": row.get("last price"),
                        "target_price": row.get("target price"),
                        "growth_estimate": row.get("growth estimate"),
                        "discovery_sources": []
                    }

                peer_candidates[peer_symbol][
                    "discovery_sources"
                ].append(source_name)

        peers = list(peer_candidates.values())[:max_results]

        return {
            "symbol": symbol,
            "industry": industry,
            "industry_key": industry_key,
            "sector": sector,
            "region": "IN",
            "peer_count": len(peers),
            "peers": peers,
            "source": "Yahoo Finance Industry API",
            "status": "completed"
        }

    except Exception as e:
        return {
            "symbol": symbol,
            "status": "failed",
            "error": str(e),
            "peers": []
        }
