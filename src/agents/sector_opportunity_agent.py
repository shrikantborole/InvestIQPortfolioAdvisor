from src.config.sector_research_policy import (
    SECTOR_RESEARCH_POLICY
)


def discover_sector_opportunities(state):

    sector_allocation = state.get("sector_allocation", {})

    sector_research = state.get("sector_research", [])

    # Check whether existing portfolio allocation is complete.
    if not sector_allocation.get("allocation_complete", False):

        result = {
            "status": "incomplete",
            "message": "Complete portfolio sector allocation is required.",
            "opportunities": []
        }

        return {
            "sector_opportunities": [],
            "analysis_results": {
                **state.get("analysis_results", {}),
                "sector_opportunity_analysis": result
            }
        }

    if not sector_research:

        result = {
            "status": "research_unavailable",
            "message": "No sector research data is available.",
            "opportunities": []
        }

        return {
            "sector_opportunities": [],
            "analysis_results": {
                **state.get("analysis_results", {}),
                "sector_opportunity_analysis": result
            }
        }

    # Get existing portfolio sector allocation.
    existing_sectors = {
        item["sector"]: item["weight_pct"]
        for item in sector_allocation.get("sectors", [])
    }

    policy = SECTOR_RESEARCH_POLICY

    opportunities = []

    for research in sector_research:

        sector_name = research.get("sector")

        if not sector_name:
            continue

        # Get existing portfolio exposure.
        exposure = existing_sectors.get(sector_name, 0)

        # Only research underrepresented sectors.
        if exposure >= policy["underrepresented_threshold_pct"]:
            continue

        growth = research.get("industry_growth_pct")
        profitability = research.get("profitability_trend", "").lower()
        valuation = research.get("valuation_status", "").lower()
        outlook = research.get("industry_outlook", "").lower()

        # Skip sectors with incomplete research.
        if (
            growth is None
            or profitability not in policy["accepted_profitability_trends"]
            or valuation not in policy["accepted_valuations"]
            or outlook not in policy["accepted_outlooks"]
        ):
            continue

        score = 0
        reasons = []

        # Growth score.
        strong_growth = policy["growth_thresholds"]["strong"]
        moderate_growth = policy["growth_thresholds"]["moderate"]

        if growth >= strong_growth:
            score += 2
            reasons.append("Strong industry growth")

        elif growth >= moderate_growth:
            score += 1
            reasons.append("Moderate industry growth")

        # Profitability score.
        if profitability == "improving":
            score += 2
            reasons.append("Improving profitability")

        else:
            score += 1
            reasons.append("Stable profitability")

        # Valuation score.
        if valuation == "attractive":
            score += 2
            reasons.append("Attractive valuation")

        else:
            score += 1
            reasons.append("Fair valuation")

        # Industry outlook score.
        score += 2
        reasons.append("Positive industry outlook")

        # Determine research priority.
        if score >= 7:
            priority = "high"

        elif score >= 5:
            priority = "medium"

        else:
            priority = "low"

        opportunities.append({
            "sector": sector_name,
            "existing_exposure_pct": exposure,
            "industry_growth_pct": growth,
            "profitability_trend": profitability,
            "valuation_status": valuation,
            "industry_outlook": outlook,
            "opportunity_score": score,
            "priority": priority,
            "reasons": reasons,
            "key_risks": research.get("key_risks", []),
            "recommendation": (
                "Prioritize further stock-level research."
                if priority == "high"
                else "Keep under observation and conduct further research."
            )
        })

    opportunities.sort(
        key=lambda item: item["opportunity_score"],
        reverse=True
    )

    result = {
        "status": "completed",
        "research_basis": "structured_sector_research",
        "total_sectors_researched": len(sector_research),
        "opportunities_found": len(opportunities),
        "opportunities": opportunities
    }

    return {
        "sector_opportunities": opportunities,
        "analysis_results": {
            **state.get("analysis_results", {}),
            "sector_opportunity_analysis": result
        }
    }