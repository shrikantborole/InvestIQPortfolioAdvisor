from src.graph.basic_graph import (
    update_overall_analysis_status
)


def create_state(market, fundamental, valuation, technical):
    return {
        "market_data": {"status": market},
        "fundamental_analysis": {"status": fundamental},
        "valuation_analysis": {"status": valuation},
        "technical_analysis": {"status": technical},
        "analysis_results": {}
    }


# TEST 1: All stages completed
state = create_state(
    "completed",
    "completed",
    "completed",
    "completed"
)

result = update_overall_analysis_status(state)

assert result["analysis_status"] == "completed"

print("Test 1 passed: All stages completed")


# TEST 2: One stage partially completed
state = create_state(
    "completed",
    "partial",
    "completed",
    "completed"
)

result = update_overall_analysis_status(state)

assert result["analysis_status"] == "partial"

print("Test 2 passed: Partial analysis")


# TEST 3: One stage failed
state = create_state(
    "completed",
    "completed",
    "failed",
    "completed"
)

result = update_overall_analysis_status(state)

assert result["analysis_status"] == "partial"

print("Test 3 passed: One stage failed")


# TEST 4: All stages failed
state = create_state(
    "failed",
    "failed",
    "failed",
    "failed"
)

result = update_overall_analysis_status(state)

assert result["analysis_status"] == "failed"

print("Test 4 passed: All stages failed")


print("\nALL OVERALL STATUS TESTS PASSED")