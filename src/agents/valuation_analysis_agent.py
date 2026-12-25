import math
from typing import Any

from src.config.valuation_policy import VALUATION_POLICY

from src.services.valuation_data_service import (
    fetch_valuation_data
)

from src.services.industry_classification_service import (
    classify_stock_industry
)

from src.services.peer_discovery_service import (
    discover_industry_peers
)

from src.services.peer_validation_service import (
    validate_industry_peers
)

from src.agents.peer_suitability_agent import (
    assess_peer_suitability
)

from src.services.peer_valuation_service import (
    analyze_peer_valuations
)


def to_number(value: Any) -> float | None:
    try:
        number = float(value)

        if not math.isfinite(number):
            return None

        return number

    except (TypeError, ValueError):
        return None


def analyze_stock_valuation(symbol: str) -> dict[str, Any]:

    try:
        # Step 1: Fetch valuation data
        valuation_data = fetch_valuation_data(symbol)

        if valuation_data.get("status") != "success":
            return {
                "symbol": symbol,
                "status": "unavailable",
                "error": valuation_data.get("error")
            }

        metrics = valuation_data.get(
            "valuation_metrics", {}
        )

        # Step 2: Extract valuation metrics
        pe = to_number(metrics.get("pe_ratio"))
        forward_pe = to_number(metrics.get("forward_pe"))
        pb = to_number(metrics.get("pb_ratio"))
        peg = to_number(metrics.get("peg_ratio"))

        earnings_growth = to_number(
            metrics.get("earnings_growth")
        )

        # Yahoo Finance reports growth as a decimal.
        earnings_growth_pct = (
            earnings_growth * 100
            if earnings_growth is not None
            else None
        )

        # Step 3: Validate available metrics
        available_metrics = {
            "pe_ratio": pe,
            "forward_pe": forward_pe,
            "pb_ratio": pb,
            "peg_ratio": peg,
            "earnings_growth_pct": earnings_growth_pct
        }

        valid_metrics = {
            key: value
            for key, value in available_metrics.items()
            if value is not None
        }

        if len(valid_metrics) < VALUATION_POLICY[
            "minimum_valuation_data_points"
        ]:

            return {
                "symbol": symbol,
                "company_name": valuation_data.get(
                    "company_name"
                ),
                "status": "incomplete",
                "valuation_metrics": available_metrics,
                "message": "Insufficient valuation data"
            }

        # Step 4: Identify valuation observations
        observations = []
        concerns = []

        if pe is not None:
            if pe <= 0:
                concerns.append(
                    "Trailing earnings are negative or unavailable"
                )
            elif pe > 40:
                concerns.append("High trailing P/E")

        if forward_pe is not None:
            if forward_pe <= 0:
                concerns.append(
                    "Forward earnings are negative or unavailable"
                )

        if pb is not None and pb <= 0:
            concerns.append(
                "Price-to-book ratio is non-positive"
            )

        # PEG should only be interpreted when earnings growth is positive
        if peg is not None and peg > 0:

            if earnings_growth_pct is None:
                concerns.append(
                    "PEG is available but earnings growth could not be verified"
                )

            elif earnings_growth_pct <= 0:
                concerns.append(
                    "PEG is not reliable for classification because earnings growth is non-positive"
                )

            else:
                if peg <= VALUATION_POLICY[
                    "maximum_peg_attractive"
                ]:
                    observations.append(
                        "PEG indicates potentially attractive valuation"
                    )

                elif peg <= VALUATION_POLICY[
                    "maximum_peg_fair"
                ]:
                    observations.append(
                        "PEG indicates potentially fair valuation"
                    )

                else:
                    concerns.append(
                        "PEG indicates potentially expensive valuation"
                    )

        if earnings_growth_pct is not None:

            if earnings_growth_pct < 0:
                concerns.append(
                    "Negative earnings growth creates valuation risk"
                )

            elif earnings_growth_pct >= VALUATION_POLICY[
                "minimum_earnings_growth_pct"
            ]:
                observations.append(
                    "Positive earnings growth supports valuation"
                )

        # Step 5: Dynamic peer analysis
        peer_comparison = {
            "status": "unavailable",
            "message": "Peer comparison not completed"
        }

        try:
            # Classify original company
            classification_result = classify_stock_industry(
                symbol
            )

            if classification_result.get("status") != "completed":
                raise ValueError(
                    "Industry classification failed"
                )

            classification = classification_result[
                "classification"
            ]

            # Discover peers
            discovery_result = discover_industry_peers(
                symbol,
                classification
            )

            if discovery_result.get("status") != "completed":
                raise ValueError("Peer discovery failed")

            # Validate peers
            validation_result = validate_industry_peers(
                symbol,
                classification,
                discovery_result["peers"]
            )

            # Assess peer suitability
            suitability_result = assess_peer_suitability(
                symbol,
                classification,
                validation_result["validated_peers"]
            )

            # Compare valuation using suitable peers only
            peer_comparison = analyze_peer_valuations(
                symbol,
                suitability_result["suitable_peers"]
            )

        except Exception as error:
            peer_comparison = {
                "status": "failed",
                "error": str(error)
            }

        # Step 6: Return analysis
        return {
            "symbol": symbol,
            "company_name": valuation_data.get(
                "company_name"
            ),
            "sector": valuation_data.get("sector"),
            "industry": valuation_data.get("industry"),

            "valuation_metrics": available_metrics,

            "observations": observations,
            "concerns": concerns,

            "valuation_status": (
                "peer_comparison_completed"
                if peer_comparison.get("status") == "completed"
                else "peer_comparison_unavailable"
            ),

            "status": "completed",
            "peer_comparison": peer_comparison,

            "data_quality": {
                "source": valuation_data.get("source"),
                "available_metric_count": len(valid_metrics),
                "required_metric_count": VALUATION_POLICY[
                    "minimum_valuation_data_points"
                ]
            }
        }

    except Exception as error:

        return {
            "symbol": symbol,
            "status": "error",
            "error": str(error)
        }


def analyze_multiple_valuations(
    stock_symbols: list[str]
) -> dict[str, Any]:

    results = []

    for symbol in stock_symbols:

        try:
            result = analyze_stock_valuation(symbol)

        except Exception as error:
            result = {
                "symbol": symbol,
                "status": "error",
                "error": str(error)
            }

        results.append(result)

    successful = [
        stock for stock in results
        if stock.get("status") == "completed"
    ]

    failed_count = len(results) - len(successful)

    if successful and failed_count > 0:
        overall_status = "partial"

    elif successful:
        overall_status = "completed"

    else:
        overall_status = "failed"

    return {
        "status": overall_status,
        "total_stocks": len(results),
        "successful_count": len(successful),
        "failed_count": failed_count,
        "stocks": results
    }