from pprint import pprint

from src.agents.valuation_analysis_agent import analyze_multiple_valuations


symbols = [
    "MARUTI.NS",
    "TMPV.NS",
    "TMCV.NS"
]

result = analyze_multiple_valuations(symbols)

print("\n========== VALUATION ANALYSIS ==========")

pprint(result)

valuation_analysis = result

print("\nVALUATION ANALYSIS KEYS:")
print(valuation_analysis.keys())

print("\nFIRST STOCK VALUATION:")
if valuation_analysis.get("stocks"):
    pprint(valuation_analysis["stocks"][0])