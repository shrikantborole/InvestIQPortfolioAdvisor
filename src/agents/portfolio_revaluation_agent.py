def to_number(value):
    """Convert a value to float safely."""
    try:
        if value is None:
            return None

        number = float(value)

        if number != number:  # Check NaN
            return None

        return number

    except (ValueError, TypeError):
        return None


def revalue_portfolio(state):

    portfolio = state.get("portfolio", {})
    holdings = portfolio.get("holdings", [])

    market_data = state.get("market_data", {})
    market_stocks = market_data.get("stocks", {})

    stock_valuations = []
    total_invested_value = 0
    total_market_value = 0
    all_holdings_complete = True

    for holding in holdings:

        symbol = holding.get("symbol")
        sector = holding.get("sector") or "Unclassified"

        # Use the portfolio's quantity field.
        # Fall back to quantity_available if quantity is absent.
        quantity = to_number(
            holding.get("quantity", holding.get("quantity_available"))
        )

        average_price = to_number(holding.get("average_price"))

        stock_market_data = market_stocks.get(symbol, {})
        latest_close = to_number(stock_market_data.get("latest_close"))

        # Check whether the required data is available.
        if (
            not symbol
            or quantity is None
            or average_price is None
            or latest_close is None
            or stock_market_data.get("status") != "success"
        ):
            all_holdings_complete = False

            stock_valuations.append({
                "symbol": symbol,
                "sector": sector,
                "status": "incomplete",
                "message": "Required quantity, average price or market price is unavailable."
            })

            continue

        invested_value = quantity * average_price
        current_market_value = quantity * latest_close

        unrealized_pnl = current_market_value - invested_value

        return_pct = (
            (unrealized_pnl / invested_value) * 100
            if invested_value > 0
            else None
        )

        total_invested_value += invested_value
        total_market_value += current_market_value

        stock_valuations.append({
            "symbol": symbol,
            "sector": sector,
            "status": "success",
            "quantity": quantity,
            "average_price": round(average_price, 2),
            "latest_close": round(latest_close, 2),
            "price_date": stock_market_data.get("price_date"),
            "invested_value": round(invested_value, 2),
            "current_market_value": round(current_market_value, 2),
            "unrealized_pnl": round(unrealized_pnl, 2),
            "return_pct": round(return_pct, 2) if return_pct is not None else None
        })

    # Calculate portfolio weights only when every holding is valued.
    if all_holdings_complete and total_market_value > 0:

        for stock in stock_valuations:
            stock["portfolio_weight_pct"] = round(
                stock["current_market_value"] / total_market_value * 100,
                2
            )

        sector_values = {}

        for stock in stock_valuations:
            sector = stock["sector"]

            sector_values[sector] = (
                sector_values.get(sector, 0)
                + stock["current_market_value"]
            )

        sector_allocation = []

        for sector, value in sector_values.items():
            sector_allocation.append({
                "sector": sector,
                "market_value": round(value, 2),
                "weight_pct": round(value / total_market_value * 100, 2)
            })

        sector_allocation.sort(
            key=lambda item: item["weight_pct"],
            reverse=True
        )

        total_pnl = total_market_value - total_invested_value

        portfolio_return_pct = (
            total_pnl / total_invested_value * 100
            if total_invested_value > 0
            else None
        )

    else:
        sector_allocation = []
        total_pnl = None
        portfolio_return_pct = None

        for stock in stock_valuations:
            stock["portfolio_weight_pct"] = None

    revaluation_result = {
        "status": "completed" if all_holdings_complete else "partial",
        "allocation_complete": all_holdings_complete,
        "total_holdings": len(holdings),
        "successfully_valued": sum(
            1 for stock in stock_valuations
            if stock["status"] == "success"
        ),
        "total_invested_value": (
            round(total_invested_value, 2)
            if all_holdings_complete else None
        ),
        "total_market_value": (
            round(total_market_value, 2)
            if all_holdings_complete else None
        ),
        "total_unrealized_pnl": (
            round(total_pnl, 2)
            if total_pnl is not None else None
        ),
        "portfolio_return_pct": (
            round(portfolio_return_pct, 2)
            if portfolio_return_pct is not None else None
        ),
        "stocks": stock_valuations,
        "sector_allocation": sector_allocation
    }

    return {
        "portfolio_revaluation": revaluation_result,
        "analysis_results": {
            **state.get("analysis_results", {}),
            "portfolio_revaluation": revaluation_result
        }
    }