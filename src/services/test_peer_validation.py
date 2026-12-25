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


symbol = "MARUTI.NS"

# Step 1: Get original company classification
classification_result = classify_stock_industry(symbol)

classification = classification_result.get(
    "classification", {}
)

# Step 2: Discover potential peers
discovery_result = discover_industry_peers(
    symbol=symbol,
    classification=classification
)

# Step 3: Validate discovered peers
validation_result = validate_industry_peers(
    original_symbol=symbol,
    original_classification=classification,
    discovered_peers=discovery_result.get("peers", [])
)

pprint(validation_result)