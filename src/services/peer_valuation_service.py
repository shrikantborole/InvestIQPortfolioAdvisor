
import math
from statistics import median
from typing import Any

from src.services.valuation_data_service import (
    fetch_valuation_data
)


VALUATION_METRICS = [
    "pe_ratio",
    "forward_pe",
    "pb_ratio"
]


def safe_number(value: Any) -> float | None:
    try:
        if value is None:
            return None

        number = float(value)

        if not math.isfinite(number) or number <= 0:
            return None

        return number

    except (TypeError, ValueError):
        return None


def compare_with_peer_median(
    company_metrics: dict[str, Any],
    peer_median: float | None
) -> dict[str, Any]:

    company_value = safe_number(company_metrics)

    if company_value is None or peer_median is None:
        return {
            "company_value": company_value,
            "peer_median": peer_median,
            "premium_discount_pct": None,
            "status": "insufficient_data"
        }

    premium_discount = (
        (company_value / peer_median) - 1
    ) * 100

    return {
        "company_value": company_value,
        "peer_median": round(peer_median, 2),
        "premium_discount_pct": round(premium_discount, 2),
        "status": "completed"
    }


def analyze_peer_valuations(
    original_symbol: str,
    suitable_peers: list[dict[str, Any]]
) -> dict[str, Any]:

    # Fetch valuation data for the original company.
    original_data = fetch_valuation_data(original_symbol)

    if original_data.get("status") != "success":
        return {
            "symbol": original_symbol,
            "status": "failed",
            "message": "Unable to fetch original company valuation data."
        }

    original_metrics = original_data.get(
        "valuation_metrics", {}
    )

    peer_valuation_results = []

    # Only consider peers that passed suitability assessment.
    for peer in suitable_peers:

        peer_symbol = peer.get("symbol")

        if (
            not peer_symbol
            or peer_symbol == original_symbol
            or peer.get("status") != "suitable"
        ):
            continue

        peer_data = fetch_valuation_data(peer_symbol)

        if peer_data.get("status") != "success":
            peer_valuation_results.append({
                "symbol": peer_symbol,
                "status": "failed",
                "error": peer_data.get("error")
            })
            continue

        peer_valuation_results.append({
            "symbol": peer_symbol,
            "company_name": peer.get("company_name"),
            "industry": peer.get("industry"),
            "sector": peer.get("sector"),
            "suitability_score": peer.get("suitability_score"),
            "maximum_score": peer.get("maximum_score"),
            "suitability_checks": peer.get("checks", {}),
            "valuation_metrics": peer_data.get(
                "valuation_metrics", {}
            ),
            "status": "success"
        })

    # Calculate the median for each valuation metric.
    peer_medians = {}

    for metric in VALUATION_METRICS:

        values = [
            safe_number(
                peer.get("valuation_metrics", {}).get(metric)
            )
            for peer in peer_valuation_results
            if peer.get("status") == "success"
        ]

        valid_values = [
            value for value in values
            if value is not None
        ]

        peer_medians[metric] = {
            "median": (
                round(median(valid_values), 2)
                if valid_values else None
            ),
            "valid_peer_count": len(valid_values)
        }

    # Compare original company against peer medians.
    comparisons = {}

    for metric in VALUATION_METRICS:

        comparisons[metric] = compare_with_peer_median(
            original_metrics.get(metric),
            peer_medians[metric]["median"]
        )

        comparisons[metric]["valid_peer_count"] = (
            peer_medians[metric]["valid_peer_count"]
        )

    return {
        "symbol": original_symbol,
        "company_name": original_data.get("company_name"),
        "original_valuation_metrics": original_metrics,
        "peer_count": len(peer_valuation_results),
        "successful_peer_count": sum(
            1 for peer in peer_valuation_results
            if peer.get("status") == "success"
        ),
        "peer_valuation_results": peer_valuation_results,
        "peer_medians": peer_medians,
        "comparisons": comparisons,
        "status": "completed"
    }