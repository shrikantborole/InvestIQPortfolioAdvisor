from typing import Any


def calculate_growth(current, previous):

    if current is None or previous is None:
        return None

    if previous <= 0:
        return None

    return round(
        ((current - previous) / abs(previous)) * 100,
        2
    )


def calculate_financial_metrics(
    fundamental_data: dict[str, Any]
) -> dict[str, Any]:

    annual_data = fundamental_data.get(
        "annual_financials", []
    )

    ratios = fundamental_data.get("ratios", {})

    # Remove records without revenue.
    valid_records = [
        record for record in annual_data
        if record.get("revenue") is not None
    ]

    metrics = []

    for index, current in enumerate(valid_records):

        previous = (
            valid_records[index + 1]
            if index + 1 < len(valid_records)
            else None
        )

        revenue_growth = None
        profit_growth = None

        if previous:

            revenue_growth = calculate_growth(
                current.get("revenue"),
                previous.get("revenue")
            )

            profit_growth = calculate_growth(
                current.get("net_income_continuing"),
                previous.get("net_income_continuing")
            )

        ebit = current.get("ebit")
        debt = current.get("total_debt")
        equity = current.get("stockholders_equity")

        capital_employed_proxy = None
        roce_proxy = None

        if (
            ebit is not None
            and debt is not None
            and equity is not None
        ):

            capital_employed_proxy = debt + equity

            if capital_employed_proxy > 0:

                roce_proxy = round(
                    (ebit / capital_employed_proxy) * 100,
                    2
                )
        
        current_profit = current.get("net_income_continuing")
        previous_profit = previous.get("net_income_continuing") if previous else None

        if current_profit is None:
            earnings_trend_status = "unavailable"

        elif previous_profit is None:
            earnings_trend_status = "insufficient_history"

        elif previous_profit > 0 and current_profit < 0:
            earnings_trend_status = "profit_to_loss"

        elif previous_profit < 0 and current_profit > 0:
            earnings_trend_status = "loss_to_profit"

        elif current_profit < 0:
            earnings_trend_status = "continued_loss"

        else:
            earnings_trend_status = "profitable"

        metrics.append({
            "period": current.get("period"),

            "revenue": current.get("revenue"),

            "revenue_growth_pct": revenue_growth,

            "net_income_continuing": current.get(
                "net_income_continuing"
            ),

            "profit_growth_pct": profit_growth,

            "ebit": ebit,

            # "roe_pct": (
            #     round(ratios["roe"] * 100, 2)
            #     if ratios.get("roe") is not None
            #     else None
            # ),

            "roce_proxy_pct": roce_proxy,

            "capital_employed_proxy": capital_employed_proxy,

            "total_debt": debt,

            "stockholders_equity": equity,

            "operating_cash_flow": current.get(
                "operating_cash_flow"
            ),

            "free_cash_flow": current.get(
                "free_cash_flow"
            ),
            "earnings_trend_status": earnings_trend_status
        })

    # Yahoo Finance commonly expresses debt/equity as a percentage.
    debt_to_equity_raw = ratios.get("debt_to_equity_raw")

    debt_to_equity = (
        round(debt_to_equity_raw / 100, 4)
        if debt_to_equity_raw is not None
        else None
    )

    return {
        "symbol": fundamental_data.get("symbol"),

        "company_name": fundamental_data.get(
            "company_name"
        ),

        "sector": fundamental_data.get("sector"),

        "industry": fundamental_data.get("industry"),

        "debt_to_equity_raw": debt_to_equity_raw,

        "debt_to_equity": debt_to_equity,

        "valuation": {
            "pe_ratio": ratios.get("pe_ratio"),
            "pb_ratio": ratios.get("pb_ratio")
        },

        "annual_metrics": metrics,

        "roe_source": "Yahoo Finance reported ROE",

        "roce_method": (
            "Proxy: EBIT / (Total Debt + Shareholders Equity)"
        ),

        "status": "completed",
        "current_ratios": {
            "roe_pct": round(ratios["roe"] * 100, 2)
            if ratios.get("roe") is not None else None
        }
    }