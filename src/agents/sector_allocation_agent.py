def allocate_by_sector(state):

    # Get the latest portfolio revaluation
    revaluation = state.get("portfolio_revaluation", {})

    stocks = revaluation.get("stocks", [])

    allocation_complete = revaluation.get("allocation_complete", False)

    # Do not calculate full portfolio allocation if prices are missing
    if not allocation_complete:

        sector_allocation = {
            "status": "incomplete",
            "allocation_basis": "current_market_value",
            "allocation_complete": False,
            "message": "Sector allocation cannot be calculated because some holdings are missing market prices.",
            "sectors": []
        }

        return {
            "sector_allocation": sector_allocation,
            "analysis_results": {
                **state.get("analysis_results", {}),
                "sector_allocation": sector_allocation
            }
        }

    sector_values = {}

    total_market_value = revaluation.get("total_market_value", 0)

    for stock in stocks:

        sector = stock.get("sector") or "Unclassified"

        market_value = stock.get("current_market_value", 0)

        sector_values[sector] = (
            sector_values.get(sector, 0) + market_value
        )

    sectors = []

    for sector, market_value in sector_values.items():

        weight_pct = (
            market_value / total_market_value * 100
            if total_market_value > 0
            else 0
        )

        sectors.append({
            "sector": sector,
            "market_value": round(market_value, 2),
            "weight_pct": round(weight_pct, 2)
        })

    sectors.sort(
        key=lambda item: item["weight_pct"],
        reverse=True
    )

    sector_allocation = {
        "status": "completed",
        "allocation_basis": "current_market_value",
        "allocation_complete": True,
        "total_market_value": total_market_value,
        "total_sectors": len(sectors),
        "largest_sector": sectors[0]["sector"] if sectors else None,
        "sectors": sectors
    }

    return {
        "sector_allocation": sector_allocation,
        "analysis_results": {
            **state.get("analysis_results", {}),
            "sector_allocation": sector_allocation
        }
    }