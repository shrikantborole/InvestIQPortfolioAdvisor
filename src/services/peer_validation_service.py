import yfinance as yf
from typing import Any


def validate_industry_peers(
    original_symbol: str,
    original_classification: dict[str, Any],
    discovered_peers: list[dict[str, Any]]
) -> dict[str, Any]:

    original_industry = (
        original_classification.get("industry") or ""
    ).lower()

    original_sector = (
        original_classification.get("sector") or ""
    ).lower()

    validated_peers = []
    rejected_peers = []

    for peer in discovered_peers:

        peer_symbol = peer.get("symbol")

        if not peer_symbol:
            continue

        try:
            peer_info = yf.Ticker(peer_symbol).info

            peer_industry = (
                peer_info.get("industry") or ""
            ).lower()

            peer_sector = (
                peer_info.get("sector") or ""
            ).lower()

            peer_quote_type = peer_info.get("quoteType")

            validation_reasons = []

            # Industry validation
            industry_match = (
                original_industry == peer_industry
                and bool(original_industry)
            )

            if not industry_match:
                validation_reasons.append(
                    "Industry does not match"
                )

            # Sector validation
            sector_match = (
                original_sector == peer_sector
                and bool(original_sector)
            )

            if not sector_match:
                validation_reasons.append(
                    "Sector does not match"
                )

            # Company type validation
            company_type_match = (
                peer_quote_type == "EQUITY"
            )

            if not company_type_match:
                validation_reasons.append(
                    "Company is not classified as equity"
                )

            # Accept only companies matching both industry and sector.
            is_valid = (
                industry_match
                and sector_match
                and company_type_match
            )
            
            peer_country = peer_info.get("country")
            country_match = peer_country == "India"
            if not country_match:
                validation_reasons.append(
                    "Company is not based in India"
                )

            peer_result = {
                "symbol": peer_symbol,
                "company_name": (
                    peer_info.get("longName")
                    or peer_info.get("shortName")
                ),
                "industry": peer_info.get("industry"),
                "sector": peer_info.get("sector"),
                "country": peer_info.get("country"),
                "quote_type": peer_quote_type,
                "industry_match": industry_match,
                "sector_match": sector_match,
                "company_type_match": company_type_match,
                "validation_reasons": validation_reasons
            }

            if is_valid:
                peer_result["validation_status"] = "accepted"
                validated_peers.append(peer_result)
            else:
                peer_result["validation_status"] = "rejected"
                rejected_peers.append(peer_result)

        except Exception as e:

            rejected_peers.append({
                "symbol": peer_symbol,
                "validation_status": "failed",
                "validation_reasons": [
                    f"Unable to retrieve peer information: {str(e)}"
                ]
            })

    return {
        "original_symbol": original_symbol,
        "original_industry": original_classification.get("industry"),
        "original_sector": original_classification.get("sector"),
        "total_discovered": len(discovered_peers),
        "accepted_count": len(validated_peers),
        "rejected_count": len(rejected_peers),
        "validated_peers": validated_peers,
        "rejected_peers": rejected_peers,
        "status": "completed"
    }