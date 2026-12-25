
def calculate_hhi(weights):
    """
    Calculates Herfindahl-Hirschman Index.

    Input weights must be percentages summing to 100.
    """
    return round(sum(weight ** 2 for weight in weights), 2)

def analyze_concentration(state):

    revaluation = state.get("portfolio_revaluation", {})

    sector_allocation = state.get("sector_allocation", {})

    stocks = revaluation.get("stocks", [])

    allocation_complete = (
        revaluation.get("allocation_complete", False)
        and sector_allocation.get("allocation_complete", False)
    )

    if not allocation_complete:

        concentration_result = {
            "status": "incomplete",
            "analysis_basis": "current_market_value",
            "message": "Concentration analysis requires complete market-price coverage.",
            "stock_concentration": {},
            "sector_concentration": {}
        }

        return {
            "concentration_analysis": concentration_result,
            "analysis_results": {
                **state.get("analysis_results", {}),
                "concentration_analysis": concentration_result
            }
        }

    # Stock weights
    stock_weights = [
        stock.get("portfolio_weight_pct", 0)
        for stock in stocks
    ]

    stock_weights.sort(reverse=True)

    # Sector weights
    sectors = sector_allocation.get("sectors", [])

    sector_weights = [
        sector.get("weight_pct", 0)
        for sector in sectors
    ]

    sector_weights.sort(reverse=True)

    # Concentration metrics
    stock_hhi = calculate_hhi(stock_weights)
    sector_hhi = calculate_hhi(sector_weights)

    top1_stock = sum(stock_weights[:1])
    top3_stock = sum(stock_weights[:3])
    top5_stock = sum(stock_weights[:5])

    top1_sector = sum(sector_weights[:1])
    top3_sector = sum(sector_weights[:3])

    effective_holdings = (
        round(10000 / stock_hhi, 2)
        if stock_hhi > 0 else None
    )

    effective_sectors = (
        round(10000 / sector_hhi, 2)
        if sector_hhi > 0 else None
    )

    concentration_result = {

        "status": "completed",
        "analysis_basis": "current_market_value",

        "stock_concentration": {
            "top_1_stock_weight_pct": round(top1_stock, 2),
            "top_3_stock_weight_pct": round(top3_stock, 2),
            "top_5_stock_weight_pct": round(top5_stock, 2),
            "stock_hhi": stock_hhi,
            "effective_number_of_holdings": effective_holdings
        },

        "sector_concentration": {
            "top_1_sector_weight_pct": round(top1_sector, 2),
            "top_3_sector_weight_pct": round(top3_sector, 2),
            "sector_hhi": sector_hhi,
            "effective_number_of_sectors": effective_sectors
        }
    }

    return {
        "concentration_analysis": concentration_result,
        "analysis_results": {
            **state.get("analysis_results", {}),
            "concentration_analysis": concentration_result
        }
    }