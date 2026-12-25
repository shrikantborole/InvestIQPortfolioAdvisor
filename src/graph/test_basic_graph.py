
from src.graph.basic_graph import build_basic_graph
from src.core.application_state import build_application_state
from src.services.technical_analysis_service import (
    calculate_technical_indicators
)
from pprint import pprint

# ============================================================
# 1. SAMPLE INVESTOR PROFILE
# ============================================================

investor_response = {
    "investor_profile": {
        "age": 32,
        "investment_goal": "wealth_creation",
        "investment_horizon": "3-5_years",
        "risk_appetite": "moderate"
    },
    "risk_profile": {
        "risk_category": "moderate"
    }
}


# ============================================================
# 2. SAMPLE PORTFOLIO
# ============================================================

portfolio_response = {
    "portfolio": {
        "broker": "Zerodha",
        "holdings": [
            {
                "symbol": "RELIANCE",
                "quantity": 10,
                "average_price": 1200,
                "previous_close": 1250,
                "sector": "Energy"
            },
            {
                "symbol": "TCS",
                "sector": "Information Technology",
                "quantity": 5,
                "average_price": 3000,
                "previous_close": 3100
            }
        ]
    }
}


# ============================================================
# 3. BUILD INITIAL APPLICATION STATE
# ============================================================

initial_state = build_application_state(
    investor_response,
    portfolio_response
)


# ============================================================
# 4. STOCK UNIVERSE
# ============================================================

initial_state["stock_universe"] = [
    {
        "symbol": "TMPV.NS",
        "sector": "Automobile"
    },
    {
        "symbol": "MARUTI.NS",
        "sector": "Automobile"
    },
    {
        "symbol": "TMCV.NS",
        "sector": "Automobile"
    }
]


# ============================================================
# 5. SECTOR RESEARCH
# ============================================================

initial_state["sector_research"] = [
    {
        "sector": "Automobile",
        "industry_growth_pct": 15.0,
        "profitability_trend": "improving",
        "valuation_status": "attractive",
        "industry_outlook": "positive",
        "key_risks": [
            "Commodity price volatility"
        ]
    },
    {
        "sector": "Healthcare",
        "industry_growth_pct": 14.0,
        "profitability_trend": "improving",
        "valuation_status": "fair",
        "industry_outlook": "positive",
        "key_risks": [
            "Regulatory changes"
        ]
    }
]


# ============================================================
# 6. BUILD AND EXECUTE LANGGRAPH
# ============================================================

app = build_basic_graph()

result = app.invoke(initial_state)


# ============================================================
# 7. FINAL ANALYSIS STATUS
# ============================================================

print("\n========== FINAL ANALYSIS STATUS ==========")

print("Status:", result.get("analysis_status"))


# ============================================================
# 8. PORTFOLIO SUMMARY
# ============================================================

print("\n========== PORTFOLIO SUMMARY ==========")

print(
    result.get("analysis_results", {}).get(
        "portfolio_summary"
    )
)


# ============================================================
# 9. PORTFOLIO DIAGNOSIS
# ============================================================

print("\n========== PORTFOLIO DIAGNOSIS ==========")

diagnosis = result.get(
    "analysis_results", {}
).get("portfolio_diagnosis", {})

print(
    "Total Invested Value:",
    diagnosis.get("total_invested_value")
)

print(
    "Reference Market Value:",
    diagnosis.get("total_reference_market_value")
)

print(
    "Top 5 Portfolio Weight:",
    diagnosis.get("top_5_invested_weight_pct"),
    "%"
)

print("\nIndividual Stock Analysis:")

for stock in diagnosis.get("stocks", []):
    print(stock)


# ============================================================
# 10. MARKET DATA ANALYSIS
# ============================================================

print("\n========== MARKET DATA ANALYSIS ==========")

market_result = result.get("market_data", {})

print("Overall Status:", market_result.get("status"))
print("Total Requested:", market_result.get("total_requested"))
print("Successful:", market_result.get("successful"))
print("Failed:", market_result.get("failed"))

print("\nIndividual Stock Market Data:")

for symbol, data in market_result.get("stocks", {}).items():

    print("\nStock:", symbol)
    print("Status:", data.get("status"))

    if data.get("status") == "success":

        print("Latest Close:", data.get("latest_close"))
        print("Price Date:", data.get("price_date"))

        print(
            "Historical Records:",
            len(data.get("historical_prices", []))
        )

    else:
        print("Message:", data.get("message"))


# ============================================================
# 11. PORTFOLIO REVALUATION
# ============================================================

print("\n========== PORTFOLIO REVALUATION ==========")

revaluation = result.get("portfolio_revaluation", {})

print("Status:", revaluation.get("status"))
print("Total Holdings:", revaluation.get("total_holdings"))
print(
    "Successfully Valued:",
    revaluation.get("successfully_valued")
)

print(
    "Total Invested Value:",
    revaluation.get("total_invested_value")
)

print(
    "Total Market Value:",
    revaluation.get("total_market_value")
)

print(
    "Unrealized P&L:",
    revaluation.get("total_unrealized_pnl")
)

print(
    "Portfolio Return:",
    revaluation.get("portfolio_return_pct")
)

print("\nStock-wise Valuation:")

for stock in revaluation.get("stocks", []):

    print(
        stock.get("symbol"),
        "| Market Value:", stock.get("current_market_value"),
        "| P&L:", stock.get("unrealized_pnl"),
        "| Weight:", stock.get("portfolio_weight_pct")
    )


# ============================================================
# 12. SECTOR ALLOCATION
# ============================================================

print("\n========== SECTOR ALLOCATION ==========")

sector_result = result.get("sector_allocation", {})

print("Status:", sector_result.get("status"))
print("Allocation Basis:", sector_result.get("allocation_basis"))

for sector in sector_result.get("sectors", []):

    print(
        sector.get("sector"),
        "| Market Value:", sector.get("market_value"),
        "| Weight:", sector.get("weight_pct"),
        "%"
    )


# ============================================================
# 13. CONCENTRATION ANALYSIS
# ============================================================

print("\n========== CONCENTRATION ANALYSIS ==========")

concentration = result.get("concentration_analysis", {})

print("Status:", concentration.get("status"))
print("Analysis Basis:", concentration.get("analysis_basis"))

print("Stock Concentration:")
print(concentration.get("stock_concentration"))

print("Sector Concentration:")
print(concentration.get("sector_concentration"))


# ============================================================
# 14. PORTFOLIO BALANCING
# ============================================================

print("\n========== PORTFOLIO BALANCING ==========")

balance = result.get("rebalancing_recommendations", {})

print("Status:", balance.get("status"))

print("\nOverweight Sectors:")

for sector in balance.get("overweight_sectors", []):

    print(
        sector.get("sector"),
        "| Weight:", sector.get("weight_pct"),
        "| Excess:", sector.get("excess_value_over_limit")
    )

print("\nWarning Sectors:")

for sector in balance.get("warning_sectors", []):
    print(sector)

print("\nUnderrepresented Sectors:")

for sector in balance.get("underrepresented_sectors", []):
    print(sector)

print("\nSummary:")
print(balance.get("summary"))


# ============================================================
# 15. SECTOR OPPORTUNITY ANALYSIS
# ============================================================

print("\n========== SECTOR OPPORTUNITY ANALYSIS ==========")

opportunities = result.get("sector_opportunities", [])

for opportunity in opportunities:

    print("\nSector:", opportunity.get("sector"))

    print(
        "Existing Exposure:",
        opportunity.get("existing_exposure_pct")
    )

    print(
        "Opportunity Score:",
        opportunity.get("opportunity_score")
    )

    print("Priority:", opportunity.get("priority"))
    print("Reasons:", opportunity.get("reasons"))
    print("Risks:", opportunity.get("key_risks"))

    print(
        "Recommendation:",
        opportunity.get("recommendation")
    )


# ============================================================
# 16. FUNDAMENTAL ANALYSIS
# ============================================================

print("\n========== FUNDAMENTAL ANALYSIS ==========")

fundamental = result.get("fundamental_analysis", {})

print("Status:", fundamental.get("status"))
print("Total Stocks:", fundamental.get("total_stocks"))
print("Successful:", fundamental.get("successful_count"))
print("Failed:", fundamental.get("failed_count"))

for stock in fundamental.get("stocks", []):

    print(
        stock.get("symbol"),
        "| Status:", stock.get("status"),
        "| Company:", stock.get("company_name")
    )


# ============================================================
# 17. VALUATION ANALYSIS
# ============================================================

print("\n========== VALUATION ANALYSIS ==========")

valuation = result.get("valuation_analysis", {})

print("Status:", valuation.get("status"))
print("Total Stocks:", valuation.get("total_stocks"))
print("Successful:", valuation.get("successful_count"))
print("Failed:", valuation.get("failed_count"))

for stock in valuation.get("stocks", []):

    print("\nSymbol:", stock.get("symbol"))
    print("Status:", stock.get("status"))

    print(
        "Valuation Status:",
        stock.get("valuation_status")
    )

    print(
        "Peer Comparison:",
        stock.get("peer_comparison", {}).get("status")
    )


# ============================================================
# 18. TECHNICAL ANALYSIS AGENT
# ============================================================

print("\n========== GRAPH TECHNICAL ANALYSIS ==========")

technical_result = result.get("technical_analysis", {})

print("Status:", technical_result.get("status"))
print("Total Stocks:", technical_result.get("total_stocks"))
print("Successful:", technical_result.get("successful_count"))
print("Failed:", technical_result.get("failed_count"))

for stock in technical_result.get("stocks", []):

    print("\nSymbol:", stock.get("symbol"))
    print("Status:", stock.get("status"))
    print("Latest Close:", stock.get("latest_close"))
    print("Moving Averages:", stock.get("moving_averages"))
    print("RSI:", stock.get("rsi"))
    print("MACD:", stock.get("macd"))
    print("Support/Resistance:", stock.get("support_resistance"))


# ============================================================
# 19. STANDALONE TECHNICAL CALCULATION TEST
# ============================================================

print("\n========== STANDALONE TECHNICAL TEST ==========")

for symbol, data in market_result.get("stocks", {}).items():

    if data.get("status") == "success":

        technical_test = calculate_technical_indicators(
            data.get("historical_prices", [])
        )

        print("\nSymbol:", symbol)
        print("Technical Result:", technical_test)

        break


# ============================================================
# 20. STOCK SELECTION ANALYSIS
# ============================================================

print("\n========== FINAL STOCK SELECTION ==========")

selection = result.get(
    "analysis_results", {}
).get("stock_selection_analysis", {})

print("Status:", selection.get("status"))
print("Evaluated Count:", selection.get("evaluated_count"))

print(
    "Preliminary Candidates:",
    selection.get("preliminary_candidate_count")
)

print(
    "Final Shortlisted:",
    selection.get("final_shortlisted_count")
)

print("\nEvaluated Stocks:")

for stock in selection.get("evaluated_stocks", []):

    print("\nSymbol:", stock.get("symbol"))

    print(
        "Fundamental Score:",
        stock.get("score")
    )

    print(
        "Valuation Status:",
        stock.get("valuation_status")
    )

    print(
        "Final Status:",
        stock.get("final_selection_status")
    )

    print(
        "Technical Analysis:",
        stock.get("technical_analysis")
    )


# ============================================================
# 21. FINAL SHORTLIST WITH TECHNICAL SIGNALS
# ============================================================

print("\n========== FINAL SHORTLIST WITH TECHNICAL SIGNALS ==========")

shortlisted_stocks = selection.get("shortlisted_stocks", [])

if not shortlisted_stocks:

    print("No stocks qualified for the final shortlist.")

else:

    for stock in shortlisted_stocks:

        print("\nSymbol:", stock.get("symbol"))
        print("Company:", stock.get("company_name"))

        print(
            "Fundamental Score:",
            stock.get("score")
        )

        print(
            "Valuation Status:",
            stock.get("valuation_status")
        )

        print(
            "Final Status:",
            stock.get("final_selection_status")
        )

        print(
            "Technical Analysis:",
            stock.get("technical_analysis")
        )


# ============================================================
# 22. FINAL ANALYSIS RESULT KEYS
# ============================================================

print("\n========== FINAL ANALYSIS RESULT KEYS ==========")

print("State Keys:")
print(list(result.keys()))

print("\nAnalysis Result Keys:")
print(list(result.get("analysis_results", {}).keys()))

print("\n========== ENTRY PRICE RECOMMENDATIONS ==========")

pprint(
    result.get("entry_price_recommendations", {})
)

pprint(
    [
        stock
        for stock in fundamental.get("stocks", [])
        if stock.get("symbol") in ["RELIANCE", "TCS"]
    ]
)

print("\n========== SAMPLE PORTFOLIO HOLDING ==========")
pprint(result["portfolio"]["holdings"][0])

print("\n========== SAMPLE FUNDAMENTAL RECORD ==========")
pprint(
    result["fundamental_analysis"]["stocks"][0]
)

print("\n========== SAMPLE VALUATION RECORD ==========")
pprint(
    result["valuation_analysis"]["stocks"][0]
)

print("\n========== FUNDAMENTAL ANALYSIS STRUCTURE ==========")
pprint(result.get("fundamental_analysis"))

print("\n========== VALUATION ANALYSIS STRUCTURE ==========")
pprint(result.get("valuation_analysis"))


print(
    "\n========== NEW ENTRY RECOMMENDATIONS =========="
)

print(
    pprint(result.get("entry_price_recommendations", {}).get(
        "recommendations", []
    ))
)

print(
    "\n========== AVERAGING ANALYSIS =========="
)

print(
    pprint(result.get("entry_price_recommendations", {}).get(
        "averaging_analysis", {}
    ))
)

print("\n========== NEW ENTRY RECOMMENDATIONS ==========")

pprint(
    result.get("entry_price_recommendations", {})
          .get("recommendations", [])
)

print("\n========== AVERAGING ANALYSIS ==========")

pprint(
    result.get("entry_price_recommendations", {})
          .get("averaging_analysis", {})
)

from src.agents.final_report_agent import run_final_report_agent

print("\n========== FINAL REPORT AGENT TEST ==========")

report_result = run_final_report_agent(result)

print("Report keys:", report_result.keys())

print("\n========== GENERATED FINAL REPORT ==========")
print(report_result.get("final_report"))

print("\n========== LANGGRAPH FINAL REPORT ==========")

print(result.get("final_report", "Final report not generated"))

print("\n========== INTEGRATION TEST SUMMARY ==========")

print("Analysis Status:", result.get("analysis_status"))

for key in [
    "market_data",
    "fundamental_analysis",
    "valuation_analysis",
    "technical_analysis"
]:
    data = result.get(key, {})
    print(
        f"{key}:",
        data.get("status"),
        "| Successful:",
        data.get("successful_count"),
        "| Failed:",
        data.get("failed_count")
    )

print(
    "Entry Price Recommendations:",
    result.get("entry_price_recommendations", {}).get("status")
)

print(
    "Final Report Generated:",
    bool(result.get("final_report"))
)
print("\n========== COMPACT GRAPH SUMMARY ==========")

print("Analysis Status:", result.get("analysis_status"))

for key in [
    "market_data",
    "fundamental_analysis",
    "valuation_analysis",
    "technical_analysis"
]:
    data = result.get(key, {})
    print(
        f"{key}: {data.get('status')} | "
        f"Successful: {data.get('successful_count', data.get('successful'))} | "
        f"Failed: {data.get('failed_count', data.get('failed'))}"
    )

print(
    "Entry Price Recommendations:",
    result.get("entry_price_recommendations", {}).get("status")
)

print(
    "Overall Analysis Status:",
    result.get("analysis_results", {})
    .get("overall_analysis_status", {})
    .get("status")
)

print("Final Report Generated:", bool(result.get("final_report")))
# ============================================================
# 23. INVALID APPLICATION STATE TEST (OPTIONAL)
# ============================================================

# Uncomment this section when testing validation.

# invalid_state = {
#     "investor_profile": {},
#     "risk_profile": {},
#     "portfolio": {
#         "broker": "Zerodha",
#         "holdings": []
#     },
#     "analysis_status": "ready",
#     "analysis_results": {}
# }

# invalid_result = app.invoke(invalid_state)

# print("\n========== INVALID STATE TEST ==========")
# print("Status:", invalid_result.get("analysis_status"))
# print(
#     "Validation Errors:",
#     invalid_result.get("analysis_results", {}).get(
#         "validation_errors"
#     )
# )
