from pprint import pprint

from src.services.industry_classification_service import (
    classify_stock_industry
)


symbols = [
    "MARUTI.NS",
    "TMPV.NS",
    "TMCV.NS",
    "HDFCBANK.NS",
    "SUNPHARMA.NS"
]

for symbol in symbols:

    print(f"\n========== {symbol} ==========")

    result = classify_stock_industry(symbol)

    pprint(result)