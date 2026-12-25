
from math import isfinite


def to_number(value):
    """
    Converts a value to a valid finite float.
    Returns None for missing or invalid values.
    """
    if value is None:
        return None

    try:
        number = float(value)

        if not isfinite(number):
            return None

        return number

    except (TypeError, ValueError):
        return None


def diagnose_portfolio(state):
    """
    Performs basic portfolio diagnosis.

    Uses:
    - Quantity
    - Average price
    - Previous closing price

    Note: Previous closing price is a reference price,
    not necessarily the latest market price.
    """

    portfolio = state.get("portfolio", {})
    holdings = portfolio.get("holdings", [])

    if not holdings:
        return {
            "analysis_status": "failed",
            "analysis_results": {
                **state.get("analysis_results", {}),
                "portfolio_diagnosis": {
                    "error": "No portfolio holdings available."
                }
            }
        }

    stock_analysis = []

    total_invested_value = 0.0
    total_reference_market_value = 0.0

    reference_value_complete = True
    cost_data_complete = True

    for holding in holdings:

        symbol = holding.get("symbol")

        quantity = to_number(holding.get("quantity"))
        average_price = to_number(holding.get("average_price"))
        previous_close = to_number(holding.get("previous_close"))

        invested_value = None
        reference_market_value = None
        unrealized_pnl = None

        # Calculate invested value
        if (
            quantity is not None
            and average_price is not None
            and quantity >= 0
            and average_price > 0
        ):
            invested_value = quantity * average_price
            total_invested_value += invested_value
        else:
            cost_data_complete = False

        # Calculate reference market value
        if (
            quantity is not None
            and previous_close is not None
            and quantity >= 0
            and previous_close >= 0
        ):
            reference_market_value = quantity * previous_close
            total_reference_market_value += reference_market_value

            if invested_value is not None:
                unrealized_pnl = reference_market_value - invested_value
        else:
            reference_value_complete = False

        stock_analysis.append({
            "symbol": symbol,
            "sector": holding.get("sector"),
            "quantity": quantity,
            "average_price": average_price,
            "reference_price": previous_close,
            "invested_value": round(invested_value, 2)
                if invested_value is not None else None,
            "reference_market_value": round(reference_market_value, 2)
                if reference_market_value is not None else None,
            "unrealized_pnl": round(unrealized_pnl, 2)
                if unrealized_pnl is not None else None
        })

    # Calculate portfolio weights
    for stock in stock_analysis:

        invested_value = stock["invested_value"]

        if (
            cost_data_complete
            and total_invested_value > 0
            and invested_value is not None
        ):
            stock["invested_weight_pct"] = round(
                invested_value / total_invested_value * 100, 2
            )
        else:
            stock["invested_weight_pct"] = None

        reference_value = stock["reference_market_value"]

        if (
            reference_value_complete
            and total_reference_market_value > 0
            and reference_value is not None
        ):
            stock["reference_market_weight_pct"] = round(
                reference_value / total_reference_market_value * 100, 2
            )
        else:
            stock["reference_market_weight_pct"] = None

    # Rank stocks by invested value
    ranked_stocks = sorted(
        stock_analysis,
        key=lambda x: x["invested_value"] or 0,
        reverse=True
    )

    top_5_invested_weight = (sum(
        stock["invested_weight_pct"] or 0
        for stock in ranked_stocks[:5]
    )
    if cost_data_complete and total_invested_value > 0
    else None
    )

    diagnosis = {
        "total_stocks": len(stock_analysis),
        "total_invested_value": round(total_invested_value, 2),
        "total_reference_market_value": (
            round(total_reference_market_value, 2)
            if reference_value_complete else None
        ),
        "reference_market_value_complete": reference_value_complete,
        "pnl_calculation_basis": (
            "previous_close_minus_average_price"
        ),
        "top_5_invested_weight_pct": round(
            top_5_invested_weight, 2
        ),
        "stocks": ranked_stocks
    }

    return {
        "concentration_analysis": {
            "top_5_invested_weight_pct": round(
                top_5_invested_weight, 2
            ),
            "largest_holdings": ranked_stocks[:5]
        },
        "analysis_results": {
            **state.get("analysis_results", {}),
            "portfolio_diagnosis": diagnosis
        }
    }
