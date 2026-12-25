
from src.config.stock_screening_policy import STOCK_SCREENING_POLICY

from src.config.valuation_policy import VALUATION_POLICY

from src.config.valuation_screening_policy import (
    VALUATION_SCREENING_POLICY
)


def normalize_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()

    if symbol.endswith(".NS"):
        return symbol[:-3]

    if symbol.endswith(".BO"):
        return symbol[:-3]

    return symbol


def generate_entry_price_recommendations(state: dict) -> dict:
    """
    Generate:
    1. New investment entry-price recommendations.
    2. Existing holding averaging assessments.

    This agent evaluates available data. It does not execute trades
    or automatically recommend averaging based on price decline.
    """

    # --------------------------------------------------
    # 1. Read application state
    # --------------------------------------------------

    stock_shortlist = state.get("stock_shortlist", [])

    portfolio = state.get("portfolio", {})
    portfolio_holdings = portfolio.get("holdings", [])

    technical_analysis = state.get("technical_analysis", {})
    market_data = state.get("market_data", {})

    fundamental_analysis = state.get("fundamental_analysis", {})
    valuation_analysis = state.get("valuation_analysis", {})

    market_stocks = market_data.get("stocks", {})

    # --------------------------------------------------
    # 2. Build normalized lookup dictionaries
    # --------------------------------------------------

    fundamental_by_symbol = {
        normalize_symbol(stock["symbol"]): stock
        for stock in fundamental_analysis.get("stocks", [])
        if stock.get("symbol")
    }

    valuation_by_symbol = {
        normalize_symbol(stock["symbol"]): stock
        for stock in valuation_analysis.get("stocks", [])
        if stock.get("symbol")
    }

    technical_by_symbol = {
        normalize_symbol(stock["symbol"]): stock
        for stock in technical_analysis.get("stocks", [])
        if stock.get("symbol")
    }

    market_by_symbol = {
        normalize_symbol(symbol): data
        for symbol, data in market_stocks.items()
        if symbol
    }

    # --------------------------------------------------
    # 3. New investment entry recommendations
    # --------------------------------------------------

    recommendations = []

    for stock in stock_shortlist:

        symbol = stock.get("symbol")

        if not symbol:
            continue

        normalized_symbol = normalize_symbol(symbol)

        technical = technical_by_symbol.get(normalized_symbol, {})
        market = market_by_symbol.get(normalized_symbol, {})

        if (
            technical.get("status") != "completed"
            or market.get("status") != "success"
        ):
            continue

        latest_close = technical.get("latest_close")

        support_data = (
            technical.get("support_resistance", {}).get("support")
        )

        resistance_data = (
            technical.get("support_resistance", {}).get("resistance")
        )

        moving_averages = technical.get("moving_averages", {})

        if latest_close is None or not support_data:
            continue

        support = support_data.get("price")

        resistance = (
            resistance_data.get("price")
            if resistance_data else None
        )

        if support is None or support <= 0 or latest_close <= 0:
            continue

        entry_zone_low = round(support * 0.99, 2)
        entry_zone_high = round(support * 1.02, 2)

        if entry_zone_low > latest_close:
            continue

        stop_loss = round(support * 0.97, 2)

        recommendations.append({
            "symbol": symbol,
            "latest_close": latest_close,
            "support": support,
            "resistance": resistance,
            "entry_zone": {
                "low": entry_zone_low,
                "high": entry_zone_high
            },
            "stop_loss_reference": stop_loss,
            "sma_20": moving_averages.get("sma_20"),
            "sma_50": moving_averages.get("sma_50"),
            "method": "Support-based staged entry",
            "status": "calculated"
        })

    # --------------------------------------------------
    # 4. Collect existing portfolio holding data
    # --------------------------------------------------

    averaging_recommendations = []

    for holding in portfolio_holdings:

        symbol = holding.get("symbol")

        if not symbol:
            continue

        normalized_symbol = normalize_symbol(symbol)

        fundamental = fundamental_by_symbol.get(
            normalized_symbol, {}
        )

        valuation = valuation_by_symbol.get(
            normalized_symbol, {}
        )

        technical = technical_by_symbol.get(
            normalized_symbol, {}
        )

        average_price = holding.get("average_price")
        quantity = holding.get("quantity")

        current_price = (
            technical.get("latest_close")
            if technical.get("status") == "completed"
            else None
        )

        if (
            average_price is None
            or quantity is None
            or average_price <= 0
            or quantity <= 0
        ):
            continue

        unrealized_pnl = None
        unrealized_pnl_pct = None

        if current_price is not None and current_price > 0:

            unrealized_pnl = round(
                (current_price - average_price) * quantity, 2
            )

            unrealized_pnl_pct = round(
                ((current_price - average_price) / average_price) * 100,
                2
            )

        financial_metrics = fundamental.get(
            "financial_metrics", {}
        )

        valuation_metrics = valuation.get(
            "valuation_metrics", {}
        )

        support_data = technical.get(
            "support_resistance", {}
        ).get("support")

        moving_averages = technical.get(
            "moving_averages", {}
        )

        peer_comparison = valuation.get(
            "peer_comparison", {}
        )

        averaging_recommendations.append({
            "symbol": symbol,
            "average_price": average_price,
            "current_price": current_price,
            "quantity": quantity,

            "unrealized_pnl": unrealized_pnl,
            "unrealized_pnl_pct": unrealized_pnl_pct,

            "fundamental_data_status": fundamental.get("status"),
            "valuation_data_status": valuation.get("status"),
            "technical_status": technical.get("status"),

            "financial_metrics": financial_metrics,
            "valuation_metrics": valuation_metrics,

            "peer_comparison_status": peer_comparison.get("status"),
            "peer_comparison": peer_comparison,

            "support": (
                support_data.get("price")
                if support_data else None
            ),

            "sma_20": moving_averages.get("sma_20"),
            "sma_50": moving_averages.get("sma_50"),

            "analysis_status": "data_collected"
        })

    # --------------------------------------------------
    # 5. Fundamental eligibility checks
    # --------------------------------------------------

    for recommendation in averaging_recommendations:

        metrics = recommendation.get(
            "financial_metrics", {}
        )

        revenue_growth = metrics.get("revenue_growth_pct")
        profit_growth = metrics.get("profit_growth_pct")
        roe = metrics.get("roe_pct")
        roce = metrics.get("roce_proxy_pct")
        debt_to_equity = metrics.get("debt_to_equity")

        fundamental_checks = {
            "revenue_growth": (
                revenue_growth is not None
                and revenue_growth >=
                STOCK_SCREENING_POLICY["minimum_revenue_growth_pct"]
            ),

            "profit_growth": (
                profit_growth is not None
                and profit_growth >=
                STOCK_SCREENING_POLICY["minimum_profit_growth_pct"]
            ),

            "roe": (
                roe is not None
                and roe >=
                STOCK_SCREENING_POLICY["minimum_roe_pct"]
            ),

            "roce": (
                roce is not None
                and roce >=
                STOCK_SCREENING_POLICY["minimum_roce_pct"]
            ),

            "debt_to_equity": (
                debt_to_equity is not None
                and debt_to_equity <=
                STOCK_SCREENING_POLICY["maximum_debt_to_equity"]
            )
        }

        recommendation["fundamental_checks"] = fundamental_checks

        recommendation["fundamental_pass_count"] = sum(
            fundamental_checks.values()
        )

        recommendation["fundamental_eligibility"] = (
            "qualified"
            if all(fundamental_checks.values())
            else "not_qualified"
        )

    # --------------------------------------------------
    # 6. Valuation eligibility and attractiveness checks
    # --------------------------------------------------

    for recommendation in averaging_recommendations:

        valuation_metrics = recommendation.get(
            "valuation_metrics", {}
        )

        valuation = valuation_by_symbol.get(
            normalize_symbol(recommendation["symbol"]), {}
        )

        data_quality = valuation.get("data_quality", {})

        peer_comparison = recommendation.get(
            "peer_comparison", {}
        )

        comparisons = peer_comparison.get("comparisons", {})

        available_metric_count = data_quality.get(
            "available_metric_count", 0
        )

        required_metric_count = data_quality.get(
            "required_metric_count", 2
        )

        minimum_peer_count = VALUATION_SCREENING_POLICY[
            "minimum_peer_count"
        ]

        pe_comparison = comparisons.get("pe_ratio", {})
        pb_comparison = comparisons.get("pb_ratio", {})
        forward_pe_comparison = comparisons.get("forward_pe", {})

        pe_premium = pe_comparison.get("premium_discount_pct")
        pb_premium = pb_comparison.get("premium_discount_pct")

        forward_pe_premium = forward_pe_comparison.get(
            "premium_discount_pct"
        )

        pe_peer_count = pe_comparison.get("valid_peer_count", 0)
        pb_peer_count = pb_comparison.get("valid_peer_count", 0)

        peer_data_available = (
            pe_peer_count >= minimum_peer_count
            and pb_peer_count >= minimum_peer_count
        )

        valuation_checks = {
            "valuation_data_available": (
                recommendation.get("valuation_data_status")
                == "completed"
            ),

            "minimum_metrics_available": (
                available_metric_count >= required_metric_count
            ),

            "pe_available": (
                valuation_metrics.get("pe_ratio") is not None
                and valuation_metrics.get("pe_ratio") > 0
            ),

            "pb_available": (
                valuation_metrics.get("pb_ratio") is not None
                and valuation_metrics.get("pb_ratio") > 0
            ),

            "peer_comparison_available": peer_data_available
        }

        recommendation["valuation_checks"] = valuation_checks

        if all(valuation_checks.values()):

            expensive_reasons = []
            valuation_warnings = []

            if (
                pe_premium is not None
                and pe_premium >
                VALUATION_SCREENING_POLICY["maximum_pe_premium_pct"]
            ):
                expensive_reasons.append(
                    "PE significantly above peer median"
                )

            if (
                pb_premium is not None
                and pb_premium >
                VALUATION_SCREENING_POLICY["maximum_pb_premium_pct"]
            ):
                expensive_reasons.append(
                    "PB significantly above peer median"
                )

            if (
                forward_pe_premium is not None
                and forward_pe_premium >
                VALUATION_SCREENING_POLICY[
                    "maximum_forward_pe_premium_pct"
                ]
            ):
                expensive_reasons.append(
                    "Forward PE significantly above peer median"
                )

            peg_ratio = valuation_metrics.get("peg_ratio")

            if (
                peg_ratio is not None
                and peg_ratio >
                VALUATION_POLICY["maximum_peg_attractive"]
            ):
                valuation_warnings.append(
                    "PEG is above the attractive valuation threshold"
                )

            if (
                peg_ratio is not None
                and peg_ratio >
                VALUATION_POLICY["maximum_peg_fair"]
            ):
                valuation_warnings.append(
                    "PEG is above the fair valuation threshold"
                )

            if expensive_reasons:

                valuation_status = "expensive"

            elif (
                pe_premium is not None
                and pb_premium is not None
                and pe_premium <= 0
                and pb_premium <= 0
                and (
                    peg_ratio is None
                    or peg_ratio <=
                    VALUATION_POLICY["maximum_peg_attractive"]
                )
            ):

                valuation_status = "attractive"

            else:

                valuation_status = "fair"

        else:

            valuation_status = "insufficient_data"

            expensive_reasons = []

            valuation_warnings = [
                "Insufficient reliable valuation or peer comparison data"
            ]

        recommendation["valuation_data_eligibility"] = (
            "available"
            if all(valuation_checks.values())
            else "incomplete"
        )

        recommendation["valuation_status"] = valuation_status

        recommendation["valuation_assessment"] = {
            "status": valuation_status,
            "pe_premium_pct": pe_premium,
            "pb_premium_pct": pb_premium,
            "forward_pe_premium_pct": forward_pe_premium,
            "peg_ratio": valuation_metrics.get("peg_ratio"),
            "peer_data_available": peer_data_available,
            "reasons": expensive_reasons,
            "warnings": valuation_warnings
        }

    # --------------------------------------------------
    # 7. Technical eligibility checks
    # --------------------------------------------------

    for recommendation in averaging_recommendations:

        support = recommendation.get("support")
        current_price = recommendation.get("current_price")

        sma_20 = recommendation.get("sma_20")
        sma_50 = recommendation.get("sma_50")

        technical_checks = {
            "support_available": (
                support is not None and support > 0
            ),

            "current_price_available": (
                current_price is not None and current_price > 0
            ),

            "above_support": (
                support is not None
                and current_price is not None
                and current_price >= support
            ),

            "moving_averages_available": (
                sma_20 is not None and sma_50 is not None
            )
        }

        recommendation["technical_checks"] = technical_checks

        recommendation["technical_eligibility"] = (
            "qualified"
            if all(technical_checks.values())
            else "not_qualified"
        )

    # --------------------------------------------------
    # 8. Make the averaging decision for EVERY holding
    # --------------------------------------------------

    for recommendation in averaging_recommendations:

        failed_fundamental_checks = [
            check_name
            for check_name, passed in recommendation.get(
                "fundamental_checks", {}
            ).items()
            if passed is False
        ]

        data_is_incomplete = (
            recommendation.get("fundamental_data_status") != "completed"
            or recommendation.get("fundamental_eligibility") is None
            or recommendation.get("valuation_data_eligibility") != "available"
            or recommendation.get("technical_status") != "completed"
            or recommendation.get("technical_eligibility") is None
        )

        decision_reasons = []

        if data_is_incomplete:

            decision_status = "insufficient_data"

            if recommendation.get("fundamental_data_status") != "completed":
                decision_reasons.append(
                    "Fundamental data is incomplete or unavailable."
                )

            if recommendation.get("fundamental_eligibility") is None:
                decision_reasons.append(
                    "Fundamental eligibility could not be determined."
                )

            if recommendation.get("valuation_data_eligibility") != "available":
                decision_reasons.append(
                    "Required valuation data is incomplete or unavailable."
                )

            if recommendation.get("technical_status") != "completed":
                decision_reasons.append(
                    "Technical data is incomplete or unavailable."
                )

            if recommendation.get("technical_eligibility") is None:
                decision_reasons.append(
                    "Technical eligibility could not be determined."
                )

        elif (
            recommendation.get("fundamental_eligibility") != "qualified"
            or recommendation.get("valuation_status") == "expensive"
        ):

            decision_status = "do_not_average"

            if failed_fundamental_checks:
                decision_reasons.append(
                    "Fundamental checks failed: "
                    + ", ".join(failed_fundamental_checks)
                )

            if recommendation.get("valuation_status") == "expensive":
                decision_reasons.append(
                    "Valuation is expensive compared with industry peers."
                )

        elif (
            recommendation.get("fundamental_eligibility") == "qualified"
            and recommendation.get("valuation_status") in ("attractive", "fair")
            and recommendation.get("technical_eligibility") == "qualified"
        ):

            decision_status = "eligible_for_averaging_review"

            decision_reasons.append(
                "Fundamental, valuation and technical screening checks passed. "
                "Proceed to final review before considering an additional purchase."
            )

        else:

            decision_status = "hold_and_monitor"

            decision_reasons.append(
                "The stock has not passed all conditions for averaging review. "
                "Monitor price action and technical conditions."
            )

        recommendation["averaging_decision"] = {
            "status": decision_status,
            "reasons": decision_reasons,
            "failed_fundamental_checks": failed_fundamental_checks,
            "valuation_status": recommendation.get("valuation_status"),
            "technical_eligibility": recommendation.get(
                "technical_eligibility"
            )
        }

        recommendation["averaging_screening_status"] = (
            "ready_for_final_review"
            if decision_status == "eligible_for_averaging_review"
            else "not_qualified_or_insufficient_data"
        )

    # --------------------------------------------------
    # 9. Final output
    # --------------------------------------------------

    return {
        "entry_price_recommendations": {
            "status": (
                "completed"
                if recommendations or averaging_recommendations
                else "unavailable"
            ),

            "total_stocks": len(stock_shortlist),
            "successful_count": len(recommendations),
            "recommendations": recommendations,

            "averaging_analysis": {
                "status": (
                    "completed"
                    if averaging_recommendations
                    else "unavailable"
                ),

                "total_holdings": len(portfolio_holdings),

                "evaluated_count": len(averaging_recommendations),

                "recommendations": averaging_recommendations
            }
        }
    }
