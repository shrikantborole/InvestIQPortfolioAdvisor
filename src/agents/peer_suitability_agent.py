
import math
from typing import Any

from src.config.peer_suitability_policy import (
    PEER_SUITABILITY_POLICY
)

from src.services.valuation_data_service import (
    fetch_valuation_data
)

from src.services.fundamental_data_service import (
    fetch_fundamental_data
)


def safe_number(value: Any) -> float | None:
    try:
        if value is None:
            return None

        number = float(value)

        if not math.isfinite(number):
            return None

        return number

    except (TypeError, ValueError):
        return None


def assess_peer_suitability(
    original_symbol: str,
    original_classification: dict[str, Any],
    validated_peers: list[dict[str, Any]]
) -> dict[str, Any]:

    policy = PEER_SUITABILITY_POLICY

    suitable_peers = []
    unsuitable_peers = []
    incomplete_peers = []

    original_industry = (
        original_classification.get("industry") or ""
    ).strip().lower()

    original_sector = (
        original_classification.get("sector") or ""
    ).strip().lower()

    for peer in validated_peers:

        symbol = peer.get("symbol")

        if not symbol or symbol == original_symbol:
            continue

        valuation = fetch_valuation_data(symbol)
        fundamental = fetch_fundamental_data(symbol)

        if (
            valuation.get("status") != "success"
            or fundamental.get("status") != "success"
        ):
            incomplete_peers.append({
                "symbol": symbol,
                "company_name": peer.get("company_name"),
                "status": "incomplete",
                "reason": "Required financial data unavailable"
            })
            continue

        valuation_metrics = valuation.get(
            "valuation_metrics", {}
        )

        annual_financials = fundamental.get(
            "annual_financials", []
        )

        latest_financials = (
            annual_financials[0]
            if annual_financials
            else {}
        )

        market_cap = safe_number(
            valuation_metrics.get("market_cap")
        )

        revenue = safe_number(
            latest_financials.get("revenue")
        )

        operating_income = safe_number(
            latest_financials.get("operating_income")
        )

        weights = policy["weights"]

        score = 0
        checks = {}

        # Industry match
        peer_industry = (
            peer.get("industry") or ""
        ).strip().lower()

        industry_match = (
            bool(original_industry)
            and bool(peer_industry)
            and original_industry == peer_industry
        )

        checks["industry_match"] = industry_match

        if industry_match:
            score += weights["industry_match"]

        # Sector match
        peer_sector = (
            peer.get("sector") or ""
        ).strip().lower()

        sector_match = (
            bool(original_sector)
            and bool(peer_sector)
            and original_sector == peer_sector
        )

        checks["sector_match"] = sector_match

        if sector_match:
            score += weights["sector_match"]

        # Business scale
        business_scale_match = (
            market_cap is not None
            and market_cap >= policy["minimum_market_cap"]
        )

        checks["business_scale"] = business_scale_match

        if business_scale_match:
            score += weights["business_scale"]

        # Revenue quality
        revenue_quality_match = (
            revenue is not None
            and revenue >= policy["minimum_revenue"]
            and (
                revenue > 0
                if policy["require_positive_revenue"]
                else True
            )
        )

        checks["revenue_quality"] = revenue_quality_match

        if revenue_quality_match:
            score += weights["revenue_quality"]

        # Profitability
        profitability_match = (
            operating_income is not None
            and (
                operating_income > 0
                if policy["require_positive_operating_income"]
                else True
            )
        )

        checks["profitability"] = profitability_match

        if profitability_match:
            score += weights["profitability"]

        # Mandatory checks
        mandatory_checks = policy["mandatory_checks"]

        failed_mandatory_checks = [
            check
            for check in mandatory_checks
            if checks.get(check) is not True
        ]

        result = {
            "symbol": symbol,
            "company_name": peer.get("company_name"),
            "industry": peer.get("industry"),
            "sector": peer.get("sector"),
            "market_cap": market_cap,
            "revenue": revenue,
            "operating_income": operating_income,
            "suitability_score": score,
            "maximum_score": sum(weights.values()),
            "checks": checks,
            "failed_mandatory_checks": failed_mandatory_checks
        }

        if not failed_mandatory_checks:
            result["status"] = "suitable"
            suitable_peers.append(result)

        else:
            result["status"] = "unsuitable"
            unsuitable_peers.append(result)

    return {
        "original_symbol": original_symbol,
        "total_evaluated": (
            len(suitable_peers)
            + len(unsuitable_peers)
            + len(incomplete_peers)
        ),
        "suitable_count": len(suitable_peers),
        "unsuitable_count": len(unsuitable_peers),
        "incomplete_count": len(incomplete_peers),
        "suitable_peers": suitable_peers,
        "unsuitable_peers": unsuitable_peers,
        "incomplete_peers": incomplete_peers,
        "status": "completed"
    }