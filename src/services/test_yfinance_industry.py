import yfinance as yf
from pprint import pprint

symbols = [
    "MARUTI.NS",
    "SUNPHARMA.NS",
    "HDFCBANK.NS"
]

for symbol in symbols:

    print(f"\n========== {symbol} ==========")

    info = yf.Ticker(symbol).info

    industry_key = info.get("industryKey")

    print("Industry:", info.get("industry"))
    print("Industry Key:", industry_key)
    print("Sector Key:", info.get("sectorKey"))

    if not industry_key:
        print("Industry key unavailable")
        continue

    industry = yf.Industry(
        industry_key,
        region="IN"
    )

    print("\nTop Performing Companies:")
    pprint(industry.top_performing_companies)

    print("\nTop Growth Companies:")
    pprint(industry.top_growth_companies)