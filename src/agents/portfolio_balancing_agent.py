from src.config.portfolio_policy import PORTFOLIO_POLICY


def analyze_portfolio_balance(state):

    sector_allocation = state.get("sector_allocation", {})

    sectors = sector_allocation.get("sectors", [])

    allocation_complete = sector_allocation.get(
        "allocation_complete", False
    )

    if not allocation_complete:

        result = {
            "status": "incomplete",
            "message": "Complete sector allocation is required.",
            "overweight_sectors": [],
            "warning_sectors": [],
            "underrepresented_sectors": []
        }

        return {
            "rebalancing_recommendations": result,
            "analysis_results": {
                **state.get("analysis_results", {}),
                "portfolio_balance": result
            }
        }

    max_weight = PORTFOLIO_POLICY["max_sector_weight_pct"]
    warning_weight = PORTFOLIO_POLICY["sector_warning_weight_pct"]
    min_weight = PORTFOLIO_POLICY["min_sector_weight_pct"]

    overweight_sectors = []
    warning_sectors = []
    underrepresented_sectors = []

    total_market_value = sector_allocation.get(
        "total_market_value", 0
    )

    for sector in sectors:

        sector_name = sector["sector"]
        weight = sector["weight_pct"]
        market_value = sector["market_value"]

        excess_value = max(
            0,
            market_value - (total_market_value * max_weight / 100)
        )

        sector_analysis = {
            "sector": sector_name,
            "market_value": market_value,
            "weight_pct": weight,
            "excess_value_over_limit": round(excess_value, 2)
        }

        if weight > max_weight:

            sector_analysis["status"] = "overweight"
            sector_analysis["recommendation"] = (
                "Review reducing sector exposure."
            )

            overweight_sectors.append(sector_analysis)

        elif weight > warning_weight:

            sector_analysis["status"] = "warning"
            sector_analysis["recommendation"] = (
                "Monitor sector concentration."
            )

            warning_sectors.append(sector_analysis)

        elif weight < min_weight:

            sector_analysis["status"] = "underrepresented"
            sector_analysis["recommendation"] = (
                "Research diversification opportunities."
            )

            underrepresented_sectors.append(sector_analysis)

    result = {
        "status": "completed",
        "analysis_basis": "current_market_value",

        "policy": {
            "max_sector_weight_pct": max_weight,
            "sector_warning_weight_pct": warning_weight,
            "min_sector_weight_pct": min_weight
        },

        "overweight_sectors": overweight_sectors,
        "warning_sectors": warning_sectors,
        "underrepresented_sectors": underrepresented_sectors,

        "summary": {
            "total_sectors": len(sectors),
            "overweight_count": len(overweight_sectors),
            "warning_count": len(warning_sectors),
            "underrepresented_count": len(underrepresented_sectors)
        }
    }

    return {
        "rebalancing_recommendations": result,
        "analysis_results": {
            **state.get("analysis_results", {}),
            "portfolio_balance": result
        }
    }