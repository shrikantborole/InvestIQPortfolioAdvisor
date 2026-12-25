from src.services.technical_analysis_service import (
    calculate_technical_indicators
)


def run_technical_analysis(state: dict) -> dict:

    # 1. Get market data
    market_data = state.get("market_data", {})
    market_stocks = market_data.get("stocks", {})

    technical_stocks = []

    successful_count = 0
    failed_count = 0

    # 2. Analyse each stock
    for symbol, stock_data in market_stocks.items():

        try:
            # Skip stocks whose market data is unavailable
            if stock_data.get("status") != "success":
                failed_count += 1
                continue

            historical_prices = stock_data.get(
                "historical_prices", []
            )

            # Calculate technical indicators
            result = calculate_technical_indicators(
                historical_prices
            )

            if not isinstance(result, dict):
                raise ValueError(
                    "Technical analysis returned invalid response."
                )

            technical_stocks.append({
                "symbol": symbol,
                **result
            })

            if result.get("status") == "completed":
                successful_count += 1
            else:
                failed_count += 1

        except Exception as error:

            technical_stocks.append({
                "symbol": symbol,
                "status": "error",
                "error": str(error)
            })

            failed_count += 1

    # 3. Determine overall analysis status
    if successful_count > 0 and failed_count > 0:
        overall_status = "partial"

    elif successful_count > 0:
        overall_status = "completed"

    else:
        overall_status = "failed"

    # 4. Prepare technical analysis result
    technical_analysis = {
        "status": overall_status,
        "total_stocks": len(market_stocks),
        "successful_count": successful_count,
        "failed_count": failed_count,
        "stocks": technical_stocks
    }

    # 5. Update analysis results
    analysis_results = state.get(
        "analysis_results", {}
    )

    analysis_results["technical_analysis"] = (
        technical_analysis
    )

    # 6. Return updated state
    return {
        "technical_analysis": technical_analysis,
        "analysis_results": analysis_results
    }