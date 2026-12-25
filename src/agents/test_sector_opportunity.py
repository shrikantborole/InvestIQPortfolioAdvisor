from src.agents.sector_opportunity_agent import (
    discover_sector_opportunities
)


test_state = {

    "sector_allocation": {
        "allocation_complete": True,
        "total_market_value": 100000,

        "sectors": [
            {
                "sector": "Information Technology",
                "weight_pct": 50.0
            },
            {
                "sector": "Energy",
                "weight_pct": 30.0
            },
            {
                "sector": "Healthcare",
                "weight_pct": 15.0
            },
            {
                "sector": "FMCG",
                "weight_pct": 5.0
            }
        ]
    },

    "sector_research": [

        {
            "sector": "Healthcare",
            "industry_growth_pct": 14.0,
            "profitability_trend": "improving",
            "valuation_status": "fair",
            "industry_outlook": "positive",
            "key_risks": ["Regulatory changes", "Pricing pressure"]
        },

        {
            "sector": "Automobile",
            "industry_growth_pct": 15.0,
            "profitability_trend": "improving",
            "valuation_status": "attractive",
            "industry_outlook": "positive",
            "key_risks": ["Commodity price volatility"]
        },

        {
            "sector": "FMCG",
            "industry_growth_pct": 8.0,
            "profitability_trend": "stable",
            "valuation_status": "fair",
            "industry_outlook": "positive",
            "key_risks": ["Input cost inflation"]
        },

        {
            "sector": "Real Estate",
            "industry_growth_pct": 10.0,
            "profitability_trend": "declining",
            "valuation_status": "attractive",
            "industry_outlook": "positive",
            "key_risks": ["Interest rate sensitivity"]
        }
    ],

    "analysis_results": {}
}


result = discover_sector_opportunities(test_state)

print("\nSector Opportunity Analysis:")

for opportunity in result["sector_opportunities"]:

    print("\nSector:", opportunity["sector"])
    print("Existing Exposure:", opportunity["existing_exposure_pct"])
    print("Opportunity Score:", opportunity["opportunity_score"])
    print("Priority:", opportunity["priority"])
    print("Reasons:", opportunity["reasons"])
    print("Risks:", opportunity["key_risks"])
    print("Recommendation:", opportunity["recommendation"])