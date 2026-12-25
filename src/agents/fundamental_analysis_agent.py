from typing import Any

from src.services.fundamental_data_service import (
    fetch_fundamental_data
)

from src.services.financial_metrics_calculator import (
    calculate_financial_metrics
)


def to_number(value):
    try:
        if value is None:
            return None

        return float(value)

    except (TypeError, ValueError):
        return None


def analyze_stock_fundamentals(symbol: str) -> dict[str, Any]:

    try:
        # Step 1: Fetch fundamental data
        fundamental_data = fetch_fundamental_data(symbol)

        if fundamental_data.get("status") != "success":
            return {
                "symbol": symbol,
                "status": "unavailable",
                "error": fundamental_data.get(
                    "error",
                    "Fundamental data unavailable"
                )
            }

        # Step 2: Calculate financial metrics
        financial_metrics = calculate_financial_metrics(
            fundamental_data
        )

        if financial_metrics.get("status") != "completed":
            return {
                "symbol": symbol,
                "status": "incomplete",
                "error": "Financial metrics calculation failed"
            }

        # Step 3: Get latest annual financial metrics
        annual_metrics = financial_metrics.get(
            "annual_metrics", []
        )

        if not annual_metrics:
            return {
                "symbol": symbol,
                "status": "incomplete",
                "error": "Annual financial metrics unavailable"
            }

        latest = annual_metrics[0]

        current_ratios = financial_metrics.get(
            "current_ratios", {}
        )

        # Step 4: Extract financial indicators
        revenue_growth = to_number(
            latest.get("revenue_growth_pct")
        )

        profit_growth = to_number(
            latest.get("profit_growth_pct")
        )

        roe = to_number(
            current_ratios.get("roe_pct")
        )

        roce_proxy = to_number(
            latest.get("roce_proxy_pct")
        )

        debt_to_equity = to_number(
            financial_metrics.get("debt_to_equity")
        )

        operating_cash_flow = to_number(
            latest.get("operating_cash_flow")
        )

        free_cash_flow = to_number(
            latest.get("free_cash_flow")
        )

        earnings_status = latest.get(
            "earnings_trend_status"
        )

        # Step 5: Identify financial strengths
        strengths = []

        if revenue_growth is not None and revenue_growth >= 10:
            strengths.append("Strong revenue growth")

        if roe is not None and roe >= 12:
            strengths.append("Healthy reported ROE")

        if debt_to_equity is not None and debt_to_equity <= 1:
            strengths.append(
                "Debt-to-equity within screening threshold"
            )

        if operating_cash_flow is not None and operating_cash_flow > 0:
            strengths.append("Positive operating cash flow")

        # Step 6: Identify financial concerns
        concerns = []

        if revenue_growth is not None and revenue_growth < 0:
            concerns.append(
                "Revenue declined in the latest financial year"
            )

        if earnings_status == "profit_to_loss":
            concerns.append(
                "Company moved from profit to loss"
            )

        if roe is not None and roe < 12:
            concerns.append(
                "ROE is below the screening threshold"
            )

        if roce_proxy is not None and roce_proxy < 15:
            concerns.append(
                "ROCE proxy is below the screening threshold"
            )

        if debt_to_equity is not None and debt_to_equity > 1:
            concerns.append(
                "Debt-to-equity exceeds the screening threshold"
            )

        if operating_cash_flow is not None and operating_cash_flow < 0:
            concerns.append("Negative operating cash flow")

        if free_cash_flow is not None and free_cash_flow < 0:
            concerns.append("Negative free cash flow")

        # Step 7: Return structured analysis
        return {
            "symbol": symbol,
            "company_name": financial_metrics.get("company_name"),
            "sector": financial_metrics.get("sector"),
            "industry": financial_metrics.get("industry"),

            "financial_period": latest.get("period"),

            "financial_metrics": {
                "revenue_growth_pct": revenue_growth,
                "profit_growth_pct": profit_growth,
                "earnings_trend_status": earnings_status,
                "roe_pct": roe,
                "roce_proxy_pct": roce_proxy,
                "debt_to_equity": debt_to_equity,
                "operating_cash_flow": operating_cash_flow,
                "free_cash_flow": free_cash_flow
            },

            "strengths": strengths,
            "concerns": concerns,

            "valuation": financial_metrics.get("valuation"),

            "data_quality": {
                "fundamental_data_status": fundamental_data.get("status"),
                "metrics_status": financial_metrics.get("status"),
                "roce_is_proxy": True,
                "roe_is_current_reported_ratio": True
            },

            "status": "completed"
        }

    except Exception as error:

        return {
            "symbol": symbol,
            "status": "error",
            "error": str(error)
        }


def analyze_multiple_stocks(
    stock_universe: list[dict[str, Any]]
) -> dict[str, Any]:

    results = []

    for stock in stock_universe:

        symbol = stock.get("symbol")

        if not symbol:
            continue

       # Analyse one stock at a time
        try:
            result = analyze_stock_fundamentals(symbol)

        except Exception as error:
            result = {
                "symbol": symbol,
                "status": "error",
                "error": str(error)
            }

        results.append(result)

    successful = [
        stock for stock in results
        if stock.get("status") == "completed"
    ]

    unavailable = [
        stock for stock in results
        if stock.get("status") != "completed"
    ]

    if successful and unavailable:
        overall_status = "partial"

    elif successful:
        overall_status = "completed"

    else:
        overall_status = "failed"

    return {
        "status": overall_status,
        "total_stocks": len(results),
        "successful_count": len(successful),
        "failed_count": len(unavailable),
        "stocks": results
    }