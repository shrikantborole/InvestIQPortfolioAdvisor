from src.agents.stock_selection_agent import select_stocks


state = {
    "sector_opportunities": [
        {
            "sector": "Automobile",
            "priority": "high"
        },
        {
            "sector": "Healthcare",
            "priority": "high"
        }
    ],

    "stock_universe": [
        {
            "symbol": "AUTO1",
            "company_name": "Sample Automobile Ltd",
            "sector": "Automobile",
            "revenue_growth_pct": 18.0,
            "profit_growth_pct": 22.0,
            "roe_pct": 16.0,
            "roce_pct": 20.0,
            "debt_to_equity": 0.4,
            "cash_flow_status": "positive",
            "valuation_status": "fair",
            "key_risks": ["Raw material price fluctuations"]
        },
        {
            "symbol": "AUTO2",
            "company_name": "Sample Auto Components Ltd",
            "sector": "Automobile",
            "revenue_growth_pct": 15.0,
            "profit_growth_pct": 8.0,
            "roe_pct": 14.0,
            "roce_pct": 18.0,
            "debt_to_equity": 0.5,
            "cash_flow_status": "positive",
            "valuation_status": "attractive",
            "key_risks": ["Customer concentration"]
        },
        {
            "symbol": "HEALTH1",
            "company_name": "Sample Healthcare Ltd",
            "sector": "Healthcare",
            "revenue_growth_pct": 14.0,
            "profit_growth_pct": 16.0,
            "roe_pct": 15.0,
            "roce_pct": 19.0,
            "debt_to_equity": 0.3,
            "cash_flow_status": "positive",
            "valuation_status": "expensive",
            "key_risks": ["Regulatory changes"]
        },
        {
            "symbol": "IT1",
            "company_name": "Sample IT Ltd",
            "sector": "Information Technology",
            "revenue_growth_pct": 20.0,
            "profit_growth_pct": 25.0,
            "roe_pct": 20.0,
            "roce_pct": 25.0,
            "debt_to_equity": 0.1,
            "cash_flow_status": "positive",
            "valuation_status": "attractive",
            "key_risks": []
        }
    ],

    "analysis_results": {}
}


result = select_stocks(state)


print("\nStock Selection Status:")
print(result["analysis_results"]["stock_selection_analysis"]["status"])

print("\nEvaluated Stocks:")

for stock in result["analysis_results"]["stock_selection_analysis"]["evaluated_stocks"]:

    print("\nCompany:", stock["company_name"])
    print("Sector:", stock["sector"])
    print("Score:", stock["score"])
    print("Status:", stock["status"])
    print("Failed Criteria:", stock.get("failed_criteria", []))


print("\nShortlisted Stocks:")

for stock in result["stock_shortlist"]:

    print(
        stock["symbol"],
        "|",
        stock["company_name"],
        "| Score:",
        stock["score"]
    )
    
from pprint import pprint

from src.agents.fundamental_analysis_agent import (
    analyze_multiple_stocks
)

from src.agents.stock_selection_agent import select_stocks


stock_universe = [
    {"symbol": "TMPV.NS"},
    {"symbol": "MARUTI.NS"},
    {"symbol": "TMCV.NS"}
]

fundamental_result = analyze_multiple_stocks(stock_universe)

test_state = {
    "sector_opportunities": [
        {
            "sector": "Consumer Cyclical",
            "priority": "high"
        }
    ],
    "fundamental_analysis": fundamental_result,
    "analysis_results": {}
}

result = select_stocks(test_state)

print("\nStock Selection Result:")
print(result)
print(result)