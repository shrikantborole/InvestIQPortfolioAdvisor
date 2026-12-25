
import pandas as pd


def build_portfolio(broker, df):

    holdings = []

    total_investment = 0
    previous_close_value = 0
    total_unrealized_pnl = 0

    has_previous_close = "previous_close" in df.columns
    has_pnl = "unrealized_pnl" in df.columns

    for _, row in df.iterrows():

        quantity = row.get("quantity_available")
        average_price = row.get("average_price")

        # Preserve original broker information
        holding = {

            "symbol": row.get("symbol"),

            "isin": row.get("isin"),

            "sector": row.get("sector"),

            "quantity": quantity,

            "quantity_discrepant": row.get(
                "quantity_discrepant"
            ),

            "quantity_long_term": row.get(
                "quantity_long_term"
            ),

            "quantity_pledged_margin": row.get(
                "quantity_pledged_margin"
            ),

            "quantity_pledged_loan": row.get(
                "quantity_pledged_loan"
            ),

            "average_price": average_price,

            "previous_close": row.get("previous_close"),

            "unrealized_pnl": row.get("unrealized_pnl"),

            "unrealized_pnl_pct": row.get(
                "unrealized_pnl_pct"
            )
        }

        holdings.append(holding)

        # Calculate invested amount
        if pd.notna(quantity) and pd.notna(average_price):

            total_investment += quantity * average_price

        # Calculate previous closing value
        previous_close = row.get("previous_close")

        if pd.notna(quantity) and pd.notna(previous_close):

            previous_close_value += quantity * previous_close

        # Use broker-reported P&L
        pnl = row.get("unrealized_pnl")

        if pd.notna(pnl):

            total_unrealized_pnl += pnl

    summary = {

        "total_stocks": len(holdings),

        "total_investment": round(total_investment, 2),

        "previous_close_value": round(
            previous_close_value, 2
        ) if has_previous_close else None,

        "total_unrealized_pnl": round(
            total_unrealized_pnl, 2
        ) if has_pnl else None

    }

    return {

        "portfolio": {

            "broker": broker,

            "holdings": holdings,

            "summary": summary

        }

    }
