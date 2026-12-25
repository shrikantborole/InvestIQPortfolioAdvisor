
from pprint import pprint

from src.services.industry_classification_service import (
    classify_stock_industry
)

from src.services.peer_discovery_service import (
    discover_industry_peers
)

from src.services.peer_validation_service import (
    validate_industry_peers
)

from src.services.peer_valuation_service import (
    analyze_peer_valuations
)

from src.agents.peer_suitability_agent import (
    assess_peer_suitability
)


symbol = "MARUTI.NS"

# Step 1: Classify the original company.
classification_result = classify_stock_industry(symbol)

if classification_result["status"] != "completed":
    raise RuntimeError("Industry classification failed")

classification = classification_result["classification"]

# Step 2: Discover industry peers.
discovery_result = discover_industry_peers(
    symbol,
    classification
)

if discovery_result["status"] != "completed":
    raise RuntimeError("Peer discovery failed")

# Step 3: Validate discovered peers.
validation_result = validate_industry_peers(
    symbol,
    classification,
    discovery_result["peers"]
)
#print("____________________________")
#print(validation_result)
# Step 4: Compare peer valuations.
# Step 4: Assess peer suitability.
suitability_result = assess_peer_suitability(
    symbol,
    classification,
    validation_result["validated_peers"]
)

print("\n========== PEER SUITABILITY ANALYSIS ==========")
pprint(suitability_result)

valuation_result = analyze_peer_valuations(
    symbol,
    suitability_result["suitable_peers"]
)

print("\n========== PEER VALUATION ANALYSIS ==========")
pprint(valuation_result)
