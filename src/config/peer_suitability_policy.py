
PEER_SUITABILITY_POLICY = {
    "minimum_market_cap": 1_000_000_000,  # ₹100 crore
    "minimum_revenue": 500_000_000,       # ₹50 crore

    "require_positive_revenue": True,
    "require_positive_operating_income": True,

    # Mandatory requirements: failure means unsuitable.
    "mandatory_checks": [
        "industry_match",
        "sector_match",
        "business_scale",
        "revenue_quality",
        "profitability"
    ],

    "minimum_suitability_score": 5,

    "weights": {
        "industry_match": 1,
        "sector_match": 1,
        "business_scale": 1,
        "revenue_quality": 1,
        "profitability": 1
    }
}
