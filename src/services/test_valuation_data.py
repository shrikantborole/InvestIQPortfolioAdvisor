from pprint import pprint

from src.services.valuation_data_service import fetch_valuation_data


symbols = [
    "MARUTI.NS",
    "TMPV.NS",
    "TMCV.NS"
]

for symbol in symbols:

    print(f"\n========== {symbol} ==========")

    result = fetch_valuation_data(symbol)

    pprint(result)