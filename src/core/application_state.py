
from typing import TypedDict, Any


class ApplicationState(TypedDict, total=False):
    investor_profile: dict[str, Any]
    risk_profile: dict[str, Any]
    portfolio: dict[str, Any]
    market_data: dict[str, Any]
    
    # Portfolio balancing
    sector_allocation: dict
    concentration_analysis: dict
    rebalancing_recommendations: dict[str, Any]
    portfolio_revaluation: dict[str, Any]
    
    # New opportunities
    sector_opportunities: list
    stock_shortlist: list

    # Averaging and entry prices
    averaging_recommendations: list
    entry_price_recommendations: dict[str, Any]

    analysis_status: str
    analysis_results: dict[str, Any]
    final_report: str
    sector_research: list[dict[str, Any]]
    stock_universe: list[dict[str, Any]]
    fundamental_analysis: dict[str, Any]
    valuation_analysis: dict[str, Any]
    technical_analysis: dict[str, Any]


def build_application_state(investor_response, portfolio_response):
    """
    Combines investor and portfolio API responses
    into one standardized application state.
    """

    # Extract investor information
    investor_profile = investor_response.get("investor_profile")
    risk_profile = investor_response.get("risk_profile")

    # Extract portfolio information
    portfolio = portfolio_response.get("portfolio")

    # Basic checks
    if not investor_profile:
        raise ValueError("Investor profile is missing.")

    if not risk_profile:
        raise ValueError("Risk profile is missing.")

    if not portfolio:
        raise ValueError("Portfolio information is missing.")

    # Build combined state
    application_state: ApplicationState = {
         "investor_profile": investor_profile,
        "risk_profile": risk_profile,
        "portfolio": portfolio,

        # Initial empty analysis results
        "market_data": {},
        "fundamental_analysis": {},
        "technical_analysis": {},

        "sector_allocation": {},
        "concentration_analysis": {},
        "correlation_analysis": {},

        "rebalancing_recommendations": {},
        "rebalancing_simulation": {},

        "sector_opportunities": [],
        "stock_shortlist": [],

        "averaging_recommendations": [],
        "entry_price_recommendations": {},

        "analysis_status": "ready",
        "analysis_results": {},
        "final_report": "",
        "sector_research":[],
        "fundamental_analysis": {},
        "valuation_analysis": {},
    }

    return application_state
