from pprint import pprint

from src.agents.fundamental_analysis_agent import (
    analyze_stock_fundamentals
)

result = analyze_stock_fundamentals("TMPV.NS")

print("\nFundamental Analysis Result:")
pprint(result)


from pprint import pprint

from src.agents.fundamental_analysis_agent import (
    analyze_multiple_stocks
)

stock_universe = [
    {"symbol": "TMPV.NS", "sector": "Automobile"},
    {"symbol": "MARUTI.NS", "sector": "Automobile"},
    {"symbol": "TMCV.NS", "sector": "Automobile"}
]

result = analyze_multiple_stocks(stock_universe)

print("\nMultiple Stock Fundamental Analysis:")
pprint(result)
