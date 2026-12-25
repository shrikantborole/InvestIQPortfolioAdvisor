
from pprint import pprint

from src.services.industry_classification_service import (
    classify_stock_industry
)

from src.services.peer_discovery_service import (
    discover_industry_peers
)


symbols = [
    "MARUTI.NS",
    "SUNPHARMA.NS",
    "HDFCBANK.NS"
]


for symbol in symbols:

    print(f"\n========== {symbol} ==========")

    # Step 1: Identify the company's industry
    classification_result = classify_stock_industry(symbol)

    if classification_result["status"] != "completed":
        print("Industry classification failed:")
        pprint(classification_result)
        continue

    # Step 2: Discover companies in the same industry
    peer_result = discover_industry_peers(
        symbol,
        classification_result["classification"]
    )

    print("\nPeer Discovery Result:")
    pprint(peer_result)
