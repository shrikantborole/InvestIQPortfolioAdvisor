from pprint import pprint

from src.agents.fundamental_analysis_agent import analyze_multiple_stocks
from src.agents.stock_selection_agent import select_stocks


# Step 1: Define candidate stocks
stock_universe = [
    {"symbol": "TMPV.NS", "sector": "Automobile"},
    {"symbol": "MARUTI.NS", "sector": "Automobile"},
    {"symbol": "TMCV.NS", "sector": "Automobile"}
]


# Step 2: Run fundamental analysis
fundamental_result = analyze_multiple_stocks(stock_universe)


# Step 3: Prepare state
test_state = {
    "stock_universe": stock_universe,

    "sector_opportunities": [
        {"sector": "Automobile", "priority": "high"}
    ],

    "fundamental_analysis": fundamental_result,

    "analysis_results": {}
}


# Step 4: Run stock selection
result = select_stocks(test_state)


# Step 5: Display result
print("\n========== STOCK SELECTION RESULT ==========")

pprint(result)

print("\n========== EVALUATED STOCKS ==========")

pprint(
    result["analysis_results"]
    ["stock_selection_analysis"]
    ["evaluated_stocks"]
)

print("\n========== PRELIMINARY CANDIDATES ==========")

pprint(
    result["analysis_results"]
    ["stock_selection_analysis"]
    ["preliminary_candidates"]
)