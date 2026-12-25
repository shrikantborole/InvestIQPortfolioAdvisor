import math

from typing import Any

from src.config.stock_screening_policy import STOCK_SCREENING_POLICY
from src.config.valuation_screening_policy import (
    VALUATION_SCREENING_POLICY
)
from src.config.technical_analysis_policy import (
    TECHNICAL_ANALYSIS_POLICY
)

def to_number(value: Any) -> float | None:
    """Safely convert a value into a finite float."""

    try:
        number = float(value)

        if not math.isfinite(number):
            return None

        return number

    except (TypeError, ValueError):
        return None

def evaluate_valuation(stock_valuation: dict) -> dict:
    """Evaluate stock valuation against suitable industry peers."""

    policy = VALUATION_SCREENING_POLICY

    peer_comparison = stock_valuation.get("peer_comparison", {})

    if (
        stock_valuation.get("status") != "completed"
        or peer_comparison.get("status") != "completed"
    ):
        return {
            "status": "unavailable",
            "reason": "Valuation or peer comparison is incomplete."
        }

    comparisons = peer_comparison.get("comparisons", {})

    thresholds = {
        "pe_ratio": policy["maximum_pe_premium_pct"],
        "forward_pe": policy["maximum_forward_pe_premium_pct"],
        "pb_ratio": policy["maximum_pb_premium_pct"]
    }

    evaluated_metrics = []
    failed_metrics = []

    for metric, maximum_premium in thresholds.items():

        comparison = comparisons.get(metric, {})

        premium = to_number(
            comparison.get("premium_discount_pct")
        )

        peer_count = comparison.get("valid_peer_count", 0)

        if (
            comparison.get("status") != "completed"
            or premium is None
            or peer_count < policy["minimum_peer_count"]
        ):
            continue

        metric_result = {
            "metric": metric,
            "premium_discount_pct": premium,
            "peer_count": peer_count,
            "maximum_allowed_premium_pct": maximum_premium,
            "passed": premium <= maximum_premium
        }

        evaluated_metrics.append(metric_result)

        if not metric_result["passed"]:
            failed_metrics.append(metric_result)

    if len(evaluated_metrics) < 2:
        return {
            "status": "incomplete",
            "reason": "Insufficient comparable valuation metrics.",
            "evaluated_metrics": evaluated_metrics
        }

    return {
        "status": (
            "qualified"
            if not failed_metrics
            else "not_qualified"
        ),
        "evaluated_metric_count": len(evaluated_metrics),
        "evaluated_metrics": evaluated_metrics,
        "failed_metrics": failed_metrics
    }

def evaluate_technical_analysis(stock_technical: dict) -> dict:
    """Classify technical trend and momentum."""

    if stock_technical.get("status") != "completed":
        return {
            "status": "unavailable",
            "technical_signal": "not_evaluated"
        }

    moving_averages = stock_technical.get(
        "moving_averages", {}
    )

    latest_close = to_number(
        stock_technical.get("latest_close")
    )

    sma_20 = to_number(moving_averages.get("sma_20"))
    sma_50 = to_number(moving_averages.get("sma_50"))
    sma_200 = to_number(moving_averages.get("sma_200"))

    rsi = to_number(
        stock_technical.get("rsi", {}).get("value")
    )

    macd = stock_technical.get("macd", {})
    histogram = to_number(macd.get("histogram"))

    if any(value is None for value in [
        latest_close, sma_20, sma_50, sma_200, rsi, histogram
    ]):
        return {
            "status": "incomplete",
            "technical_signal": "not_evaluated"
        }

    if latest_close > sma_20 > sma_50 > sma_200:
        trend = "bullish"
    elif latest_close < sma_20 < sma_50 < sma_200:
        trend = "bearish"
    else:
        trend = "mixed"

    if rsi <= TECHNICAL_ANALYSIS_POLICY["rsi"]["oversold"]:
        rsi_signal = "oversold"
    elif rsi >= TECHNICAL_ANALYSIS_POLICY["rsi"]["overbought"]:
        rsi_signal = "overbought"
    else:
        rsi_signal = "neutral"

    macd_signal = (
        "bullish" if histogram > 0
        else "bearish" if histogram < 0
        else "neutral"
    )

    return {
        "status": "completed",
        "trend": trend,
        "rsi": rsi,
        "rsi_signal": rsi_signal,
        "macd_signal": macd_signal,
        "support_resistance": stock_technical.get(
            "support_resistance", {}
        )
    }
    

def select_stocks(state: dict) -> dict:

    sector_opportunities = state.get("sector_opportunities", [])
    stock_universe = state.get("stock_universe", [])

    fundamental_analysis = state.get("fundamental_analysis", {})
    fundamental_stocks = fundamental_analysis.get("stocks", [])

    valuation_analysis = state.get("valuation_analysis", {})
    valuation_stocks = valuation_analysis.get("stocks", [])

    technical_analysis = state.get("technical_analysis", {})
    technical_stocks = technical_analysis.get("stocks", [])

    technical_by_symbol = {
        stock["symbol"]: stock
        for stock in technical_stocks
        if stock.get("symbol")
    }

    valuation_by_symbol = {
        stock["symbol"]: stock
        for stock in valuation_stocks
        if stock.get("symbol")
    }

    candidate_by_symbol = {
        stock["symbol"]: stock
        for stock in stock_universe
        if stock.get("symbol")
    }

    policy = STOCK_SCREENING_POLICY

    opportunity_sectors = {
        item["sector"]
        for item in sector_opportunities
        if item.get("priority") in ["high", "medium"]
    }

    preliminary_candidates = []
    evaluated_stocks = []
    final_shortlisted_stocks = []

    for stock in fundamental_stocks:

        symbol = stock.get("symbol")

        candidate = candidate_by_symbol.get(symbol, {})

        screening_sector = (
            candidate.get("sector")
            or stock.get("sector")
            or "Unclassified"
        )

        base_result = {
            "symbol": symbol,
            "company_name": stock.get("company_name"),
            "sector": screening_sector,
            "company_sector": stock.get("sector"),
            "status": "pending",
            "score": None,
            "maximum_score": policy["maximum_fundamental_score"],
            "valuation_status": "not_evaluated",
            "technical_analysis": {
                "status": "not_evaluated"
            },
            "final_selection_status": "pending"
        }

        # Check fundamental data availability.
        if stock.get("status") != "completed":

            base_result.update({
                "status": "unavailable",
                "reason": stock.get(
                    "error",
                    "Fundamental data unavailable"
                ),
                "final_selection_status": "incomplete_fundamentals"
            })

            evaluated_stocks.append(base_result)
            continue

        # Check whether the sector is an identified opportunity.
        if screening_sector not in opportunity_sectors:

            base_result.update({
                "status": "not_evaluated",
                "reason": "Sector is not currently a high or medium priority opportunity.",
                "final_selection_status": "not_evaluated_sector"
            })

            evaluated_stocks.append(base_result)
            continue

        metrics = stock.get("financial_metrics", {})

        revenue_growth = to_number(
            metrics.get("revenue_growth_pct")
        )

        profit_growth = to_number(
            metrics.get("profit_growth_pct")
        )

        roe = to_number(metrics.get("roe_pct"))
        roce = to_number(metrics.get("roce_proxy_pct"))

        debt_to_equity = to_number(
            metrics.get("debt_to_equity")
        )

        operating_cash_flow = to_number(
            metrics.get("operating_cash_flow")
        )

        free_cash_flow = to_number(
            metrics.get("free_cash_flow")
        )

        # Classify cash flow.
        if operating_cash_flow is None or free_cash_flow is None:
            cash_flow_status = None

        elif operating_cash_flow > 0 and free_cash_flow > 0:
            cash_flow_status = "positive"

        elif operating_cash_flow > 0:
            cash_flow_status = "weak"

        else:
            cash_flow_status = "negative"

        required_metrics = {
            "revenue_growth_pct": revenue_growth,
            "profit_growth_pct": profit_growth,
            "roe_pct": roe,
            "roce_proxy_pct": roce,
            "debt_to_equity": debt_to_equity,
            "cash_flow_status": cash_flow_status
        }

        missing_fields = [
            field
            for field, value in required_metrics.items()
            if value is None
        ]

        if missing_fields:

            base_result.update({
                "status": "incomplete",
                "missing_fields": missing_fields,
                "financial_metrics": metrics,
                "final_selection_status": "incomplete_fundamentals"
            })

            evaluated_stocks.append(base_result)
            continue

        # Evaluate six fundamental criteria.
        checks = [
            (
                "Revenue growth",
                revenue_growth >= policy["minimum_revenue_growth_pct"]
            ),
            (
                "Profit growth",
                profit_growth >= policy["minimum_profit_growth_pct"]
            ),
            (
                "ROE",
                roe >= policy["minimum_roe_pct"]
            ),
            (
                "ROCE proxy",
                roce >= policy["minimum_roce_pct"]
            ),
            (
                "Debt-to-equity",
                debt_to_equity <= policy["maximum_debt_to_equity"]
            ),
            (
                "Cash flow",
                cash_flow_status in policy["accepted_cash_flow_status"]
            )
        ]

        score = sum(
            1 for _, passed in checks if passed
        )

        passed_criteria = [
            name for name, passed in checks if passed
        ]

        failed_criteria = [
            name for name, passed in checks if not passed
        ]

        status = (
            "preliminary_candidate"
            if score >= policy["minimum_fundamental_score"]
            else "not_qualified"
        )

        base_result.update({
            "status": status,
            "score": score,
            "passed_criteria": passed_criteria,
            "failed_criteria": failed_criteria,
            "financial_metrics": metrics
        })

        # Fundamental screening failed.
        if status == "not_qualified":

            base_result["final_selection_status"] = (
                "rejected_fundamentals"
            )

            evaluated_stocks.append(base_result)
            continue

        preliminary_candidates.append(base_result)

        # Valuation screening.
        stock_valuation = valuation_by_symbol.get(symbol)

        if not stock_valuation:

            base_result["valuation_status"] = "unavailable"

            base_result["final_selection_status"] = (
                "pending_valuation_data"
            )

            evaluated_stocks.append(base_result)
            continue

        valuation_result = evaluate_valuation(stock_valuation)

        base_result["valuation_analysis"] = valuation_result
        base_result["valuation_status"] = valuation_result["status"]

        if valuation_result["status"] != "qualified":

            base_result["final_selection_status"] = (
                "rejected_valuation"
                if valuation_result["status"] == "not_qualified"
                else "pending_valuation_data"
            )

            evaluated_stocks.append(base_result)
            continue

        # Technical analysis is supporting information.
        stock_technical = technical_by_symbol.get(symbol)

        if stock_technical:

            technical_result = evaluate_technical_analysis(
                stock_technical
            )

        else:

            technical_result = {
                "status": "unavailable",
                "technical_signal": "not_evaluated"
            }

        base_result["technical_analysis"] = technical_result

        # Technical analysis does not automatically reject
        # a fundamentally and valuation-qualified stock.
        base_result["final_selection_status"] = "shortlisted"

        final_shortlisted_stocks.append(base_result)

        evaluated_stocks.append(base_result)

    # Build result AFTER processing all stocks.
    result = {
        "status": "completed",
        "evaluated_count": len(evaluated_stocks),
        "preliminary_candidate_count": len(preliminary_candidates),
        "final_shortlisted_count": len(final_shortlisted_stocks),
        "evaluated_stocks": evaluated_stocks,
        "preliminary_candidates": preliminary_candidates,
        "shortlisted_stocks": final_shortlisted_stocks,
        "message": (
            "Fundamental and valuation screening completed."
            if final_shortlisted_stocks
            else "Screening completed. No stocks qualified for the final shortlist."
        )
    }

    return {
        "stock_shortlist": final_shortlisted_stocks,
        "analysis_results": {
            **state.get("analysis_results", {}),
            "stock_selection_analysis": result
        }
    }
