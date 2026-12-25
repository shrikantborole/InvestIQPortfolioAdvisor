
from src.core.application_state import ApplicationState
from langgraph.graph import StateGraph, START, END

from src.agents.sector_allocation_agent import allocate_by_sector
from src.agents.portfolio_diagnosis_agent import diagnose_portfolio
from src.agents.concentration_analysis_agent import (
    analyze_concentration
)
from src.agents.market_data_agent import (
    fetch_portfolio_market_data
)
from src.agents.portfolio_revaluation_agent import revalue_portfolio
from src.agents.portfolio_balancing_agent import (
    analyze_portfolio_balance
)
from src.agents.sector_opportunity_agent import (
    discover_sector_opportunities
)
from src.agents.stock_selection_agent import select_stocks

from src.agents.fundamental_analysis_agent import (
    analyze_multiple_stocks
)

from src.agents.valuation_analysis_agent import (
    analyze_multiple_valuations
)
from src.agents.technical_analysis_agent import (
    run_technical_analysis
)

from src.agents.entry_price_recommendation_agent import (
    generate_entry_price_recommendations
)

from src.agents.final_report_agent import run_final_report_agent

def run_final_report(state: ApplicationState):
    return run_final_report_agent(state)

def run_technical_analysis_node(state: dict) -> dict:
    return run_technical_analysis(state)

def run_fundamental_analysis(state: ApplicationState):

    # Get existing portfolio holdings
    portfolio = state.get("portfolio", {})
    holdings = portfolio.get("holdings", [])

    # Get candidate stocks
    stock_universe = state.get("stock_universe", [])

    # Combine holdings and candidates without duplicates
    combined_stocks = []
    seen_symbols = set()

    for stock in holdings + stock_universe:
        symbol = stock.get("symbol")

        if symbol and symbol not in seen_symbols:
            combined_stocks.append({"symbol": symbol})
            seen_symbols.add(symbol)

    # Analyse all stocks
    result = analyze_multiple_stocks(combined_stocks)

    # Preserve existing analysis results
    analysis_results = state.get("analysis_results", {}).copy()
    analysis_results["fundamental_analysis"] = result

    return {
        "fundamental_analysis": result,
        "analysis_results": analysis_results
    }

def run_valuation_analysis(state: ApplicationState):

    # Get existing portfolio holdings
    portfolio = state.get("portfolio", {})
    holdings = portfolio.get("holdings", [])

    # Get candidate stocks
    stock_universe = state.get("stock_universe", [])

    # Combine holdings and candidates without duplicates
    symbols = []
    seen_symbols = set()

    for stock in holdings + stock_universe:
        symbol = stock.get("symbol")

        if symbol and symbol not in seen_symbols:
            symbols.append(symbol)
            seen_symbols.add(symbol)

    # Analyse valuations and industry peers
    result = analyze_multiple_valuations(symbols)

    # Preserve existing analysis results
    analysis_results = state.get("analysis_results", {}).copy()
    analysis_results["valuation_analysis"] = result

    return {
        "valuation_analysis": result,
        "analysis_results": analysis_results
    }
 
def update_overall_analysis_status(state: ApplicationState):

    # Collect status from all four analysis stages
    stage_statuses = {
        "market_data": state.get("market_data", {}).get("status"),
        "fundamental_analysis": state.get(
            "fundamental_analysis", {}
        ).get("status"),
        "valuation_analysis": state.get(
            "valuation_analysis", {}
        ).get("status"),
        "technical_analysis": state.get(
            "technical_analysis", {}
        ).get("status")
    }

    statuses = list(stage_statuses.values())

    # All four stages failed or were unavailable
    failure_statuses = {"failed", "error", "unavailable"}

    if all(status in failure_statuses for status in statuses):
        overall_status = "failed"

    # At least one stage is incomplete, partial, or failed
    elif any(status != "completed" for status in statuses):
        overall_status = "partial"

    else:
        overall_status = "completed"

    # Preserve existing analysis results
    analysis_results = state.get(
        "analysis_results", {}
    ).copy()

    analysis_results["overall_analysis_status"] = {
        "status": overall_status,
        "stage_statuses": stage_statuses
    }

    return {
        "analysis_status": overall_status,
        "analysis_results": analysis_results
    }
    
def validate_application_state(state: ApplicationState):
    """
    Validates whether investor and portfolio information
    are available before starting analysis.
    """

    investor_profile = state.get("investor_profile")
    risk_profile = state.get("risk_profile")
    portfolio = state.get("portfolio")

    errors = []

    if not investor_profile:
        errors.append("Investor profile is missing.")

    if not risk_profile:
        errors.append("Risk profile is missing.")

    if not portfolio:
        errors.append("Portfolio information is missing.")

    if errors:
        return {
            "analysis_status": "failed",
            "analysis_results": {
                "validation_errors": errors
            }
        }

    return {
        "analysis_status": "validated",
        "analysis_results": {
            "validation_errors": []
        }
    }


def generate_portfolio_summary(state: ApplicationState):
    """
    Generates a basic summary of the uploaded portfolio.
    """

    portfolio = state.get("portfolio", {})
    holdings = portfolio.get("holdings", [])

    total_stocks = len(holdings)

    total_investment = 0

    for holding in holdings:
        quantity = holding.get("quantity")
        average_price = holding.get("average_price")

        if quantity is not None and average_price is not None:
            total_investment += quantity * average_price

    summary = {
        "total_stocks": total_stocks,
        "total_investment": round(total_investment, 2),
        "broker": portfolio.get("broker")
    }

    return {
        "analysis_results": {
            **state.get("analysis_results", {}),
            "portfolio_summary": summary
        },
        "analysis_status": "completed"
    }


def route_after_validation(state: ApplicationState):
    """
    Decides the next node based on validation status.
    """

    if state.get("analysis_status") == "validated":
        return "continue_analysis"

    return "stop_analysis"


def build_basic_graph():

    # Create graph using our ApplicationState schema
    graph = StateGraph(ApplicationState)

    # Register nodes
    graph.add_node(
        "validate_state",
        validate_application_state
    )

    graph.add_node(
        "portfolio_summary",
        generate_portfolio_summary
    )
    
    graph.add_node(
    "portfolio_diagnosis",
    diagnose_portfolio
    )
    
    graph.add_node(
    "sector_allocation",
    allocate_by_sector
    )
    
    graph.add_node(
        "concentration_analysis",
        analyze_concentration
    )
    
    graph.add_node(
    "market_data",
    fetch_portfolio_market_data
    )
    
    graph.add_node("portfolio_revaluation", revalue_portfolio)
    
    graph.add_node(
    "portfolio_balancing",
    analyze_portfolio_balance
    )
    
    graph.add_node(
    "sector_opportunity",
    discover_sector_opportunities
    )
    
    graph.add_node(
    "stock_selection",
    select_stocks
    )
    
    graph.add_node(
        "fundamental_analysis",
        run_fundamental_analysis
    )
    
    graph.add_node(
    "valuation_analysis",
    run_valuation_analysis
    )
    
    graph.add_node(
    "technical_analysis",
    run_technical_analysis_node
    )
    graph.add_node(
    "entry_price_recommendations",
    generate_entry_price_recommendations
    )
    graph.add_node(
    "final_report",
    run_final_report
    )
    graph.add_node(
    "overall_analysis_status",
    update_overall_analysis_status
    )
    # Define execution flow
    graph.add_edge(START, "validate_state")

    # Conditional routing
    graph.add_conditional_edges(
        "validate_state",
        route_after_validation,
        {
            "continue_analysis": "portfolio_summary",
            "stop_analysis": END
        }
    )

    graph.add_edge(
    "portfolio_summary",
    "portfolio_diagnosis"
    )

    graph.add_edge(
        "portfolio_diagnosis",
        "market_data"
    )

    graph.add_edge(
        "market_data",
        "portfolio_revaluation"
    )

    graph.add_edge(
        "portfolio_revaluation",
        "sector_allocation"
    )

    graph.add_edge("sector_allocation", "concentration_analysis")
    graph.add_edge("concentration_analysis", "portfolio_balancing")
    graph.add_edge("portfolio_balancing", "sector_opportunity")
    graph.add_edge("sector_opportunity", "fundamental_analysis")
    graph.add_edge(
    "fundamental_analysis",
    "valuation_analysis"
    )

    graph.add_edge("valuation_analysis", "technical_analysis")
    graph.add_edge("technical_analysis", "stock_selection")
    graph.add_edge(
    "stock_selection",
    "entry_price_recommendations"
    )
    graph.add_edge(
    "entry_price_recommendations",
    "overall_analysis_status"
    )

    graph.add_edge(
        "overall_analysis_status",
        "final_report"
    )

    graph.add_edge(
        "final_report",
        END
    )
        # Compile graph
    return graph.compile()
