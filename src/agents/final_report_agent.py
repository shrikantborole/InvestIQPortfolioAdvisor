
from datetime import datetime


def run_final_report_agent(state: dict) -> dict:
    """
    Generate a consolidated portfolio analysis report
    using outputs from the existing agents.
    """

    portfolio = state.get("portfolio", {})
    analysis_results = state.get("analysis_results", {})

    # Read outputs from the correct state locations
    summary = analysis_results.get("portfolio_summary", {})
    diagnosis = analysis_results.get("portfolio_diagnosis", {})

    sector_allocation = state.get("sector_allocation", {})
    concentration = state.get("concentration_analysis", {})
    balancing = state.get("rebalancing_recommendations", {})

    sector_opportunities = state.get("sector_opportunities", [])
    stock_shortlist = state.get("stock_shortlist", [])

    fundamental = state.get("fundamental_analysis", {})
    valuation = state.get("valuation_analysis", {})
    technical = state.get("technical_analysis", {})

    entry_data = state.get("entry_price_recommendations", {})
    averaging = entry_data.get("averaging_analysis", {})
    new_entries = entry_data.get("recommendations", [])

    lines = []

    def add_section(title):
        lines.append("")
        lines.append("=" * 70)
        lines.append(title)
        lines.append("=" * 70)

    def format_currency(value):
        if value is None:
            return "Not available"
        return f"₹{value:,.2f}"

    def format_value(value):
        if value is None:
            return "Not available"
        return str(value)

    # --------------------------------------------------
    # 1. Report heading
    # --------------------------------------------------

    lines.append("INVESTIQ PORTFOLIO ANALYSIS REPORT")
    lines.append(
        f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
    )
    lines.append(f"Broker: {portfolio.get('broker', 'Not available')}")

    # --------------------------------------------------
    # 2. Portfolio summary
    # --------------------------------------------------

    add_section("1. PORTFOLIO SUMMARY")

    lines.append(
        f"Total holdings: {summary.get('total_stocks', len(portfolio.get('holdings', [])))}"
    )

    lines.append(
        f"Total investment: "
        f"{format_currency(summary.get('total_investment'))}"
    )

    lines.append(
        f"Reference market value: "
        f"{format_currency(diagnosis.get('total_reference_market_value'))}"
    )

    lines.append(
        f"Top 5 invested weight: "
        f"{format_value(diagnosis.get('top_5_invested_weight_pct'))}%"
    )

    # --------------------------------------------------
    # 3. Sector allocation
    # --------------------------------------------------

    add_section("2. SECTOR ALLOCATION")

    sectors = sector_allocation.get("sectors", [])

    if sectors:
        for sector in sectors:
            lines.append(
                f"{sector.get('sector', 'Unknown')}: "
                f"{format_value(sector.get('weight_pct'))}% "
                f"| Market value: "
                f"{format_currency(sector.get('market_value'))}"
            )
    else:
        lines.append("Sector allocation data unavailable.")

    # --------------------------------------------------
    # 4. Concentration analysis
    # --------------------------------------------------

    add_section("3. CONCENTRATION ANALYSIS")

    lines.append(
        f"Concentration status: "
        f"{concentration.get('status', 'Not available')}"
    )

    lines.append(
        f"Analysis basis: "
        f"{concentration.get('analysis_basis', 'Not available')}"
    )

    lines.append("\nStock concentration:")
    lines.append(
        str(concentration.get("stock_concentration", "Not available"))
    )

    lines.append("\nSector concentration:")
    lines.append(
        str(concentration.get("sector_concentration", "Not available"))
    )

    # --------------------------------------------------
    # 5. Portfolio balancing
    # --------------------------------------------------

    add_section("4. PORTFOLIO BALANCING")

    if balancing:
        lines.append(f"Status: {balancing.get('status', 'Not available')}")
        lines.append(
            f"Analysis basis: "
            f"{balancing.get('analysis_basis', 'Not available')}"
        )

        lines.append("\nOverweight sectors:")

        for sector in balancing.get("overweight_sectors", []):
            lines.append(
                f"- {sector.get('sector')}: "
                f"Weight={format_value(sector.get('weight_pct'))}%, "
                f"Excess={format_currency(sector.get('excess_value_over_limit'))}"
            )
            lines.append(
                f"  Recommendation: {sector.get('recommendation', 'Not available')}"
            )

        lines.append("\nWarning sectors:")

        for sector in balancing.get("warning_sectors", []):
            lines.append(f"- {sector}")

        lines.append("\nUnderrepresented sectors:")

        for sector in balancing.get("underrepresented_sectors", []):
            lines.append(f"- {sector}")

        lines.append(
            f"\nSummary: {balancing.get('summary', 'Not available')}"
        )
    else:
        lines.append("Portfolio balancing recommendations unavailable.")

    # --------------------------------------------------
    # 6. Sector opportunities
    # --------------------------------------------------

    add_section("5. SECTOR OPPORTUNITIES")

    if sector_opportunities:
        for opportunity in sector_opportunities:
            lines.append(
                f"\nSector: {opportunity.get('sector', 'Unknown')}"
            )
            lines.append(
                f"Existing exposure: "
                f"{format_value(opportunity.get('existing_exposure_pct'))}%"
            )
            lines.append(
                f"Opportunity score: "
                f"{format_value(opportunity.get('opportunity_score'))}"
            )
            lines.append(
                f"Priority: {format_value(opportunity.get('priority'))}"
            )
            lines.append(
                f"Recommendation: "
                f"{format_value(opportunity.get('recommendation'))}"
            )
            lines.append(
                f"Reasons: {format_value(opportunity.get('reasons'))}"
            )
            lines.append(
                f"Risks: {format_value(opportunity.get('key_risks'))}"
            )
    else:
        lines.append("No sector opportunity data available.")

    # --------------------------------------------------
    # 7. Stock shortlist
    # --------------------------------------------------

    add_section("6. SHORTLISTED STOCKS")

    if stock_shortlist:
        for stock in stock_shortlist:
            lines.append(
                f"- {stock.get('symbol', 'Unknown')}: "
                f"{stock.get('status', stock.get('final_selection_status', 'Not available'))}"
            )
    else:
        lines.append("No stocks shortlisted.")

    # --------------------------------------------------
    # 8. Fundamental analysis
    # --------------------------------------------------

    add_section("7. FUNDAMENTAL ANALYSIS")

    fundamental_stocks = fundamental.get("stocks", [])

    if fundamental_stocks:
        for stock in fundamental_stocks:
            metrics = stock.get("financial_metrics", {})

            lines.append(
                f"{stock.get('symbol')}: "
                f"Revenue growth={format_value(metrics.get('revenue_growth_pct'))}%, "
                f"Profit growth={format_value(metrics.get('profit_growth_pct'))}%, "
                f"ROE={format_value(metrics.get('roe_pct'))}%, "
                f"ROCE proxy={format_value(metrics.get('roce_proxy_pct'))}%"
            )
    else:
        lines.append("Fundamental analysis unavailable.")

    # --------------------------------------------------
    # 9. Valuation analysis
    # --------------------------------------------------

    add_section("8. VALUATION ANALYSIS")

    valuation_stocks = valuation.get("stocks", [])

    if valuation_stocks:
        for stock in valuation_stocks:
            metrics = stock.get("valuation_metrics", {})

            lines.append(
                f"{stock.get('symbol')}: "
                f"PE={format_value(metrics.get('pe_ratio'))}, "
                f"PB={format_value(metrics.get('pb_ratio'))}, "
                f"PEG={format_value(metrics.get('peg_ratio'))}, "
                f"Status={stock.get('valuation_status', 'Not available')}"
            )
    else:
        lines.append("Valuation analysis unavailable.")

    # --------------------------------------------------
    # 10. Technical analysis
    # --------------------------------------------------

    add_section("9. TECHNICAL ANALYSIS")

    technical_stocks = technical.get("stocks", [])

    if technical_stocks:
        for stock in technical_stocks:
            moving_averages = stock.get("moving_averages", {})

            lines.append(
                f"{stock.get('symbol')}: "
                f"Latest close={format_currency(stock.get('latest_close'))}, "
                f"SMA20={format_currency(moving_averages.get('sma_20'))}, "
                f"SMA50={format_currency(moving_averages.get('sma_50'))}"
            )
    else:
        lines.append("Technical analysis unavailable.")

    # --------------------------------------------------
    # 11. New entry recommendations
    # --------------------------------------------------

    add_section("10. NEW INVESTMENT ENTRY RECOMMENDATIONS")

    if new_entries:
        for entry in new_entries:
            zone = entry.get("entry_zone", {})

            lines.append(
                f"{entry.get('symbol')}: "
                f"Entry zone={format_currency(zone.get('low'))} "
                f"to {format_currency(zone.get('high'))}, "
                f"Support={format_currency(entry.get('support'))}, "
                f"Stop-loss reference="
                f"{format_currency(entry.get('stop_loss_reference'))}"
            )
    else:
        lines.append("No new entry recommendations available.")

    # --------------------------------------------------
    # 12. Averaging analysis
    # --------------------------------------------------

    add_section("11. EXISTING HOLDING AVERAGING ANALYSIS")

    averaging_stocks = averaging.get("recommendations", [])

    if averaging_stocks:
        for stock in averaging_stocks:
            decision = stock.get("averaging_decision", {})

            lines.append(
                f"{stock.get('symbol')}: "
                f"Decision={decision.get('status', 'Not available')}, "
                f"Average price={format_currency(stock.get('average_price'))}, "
                f"Current price={format_currency(stock.get('current_price'))}, "
                f"P&L={format_currency(stock.get('unrealized_pnl'))}"
            )

            for reason in decision.get("reasons", []):
                lines.append(f"  Reason: {reason}")
    else:
        lines.append("Averaging analysis unavailable.")

    # --------------------------------------------------
    # 13. Important notes
    # --------------------------------------------------

   
    # --------------------------------------------------
    # 13. Data quality and analysis status
    # --------------------------------------------------

    add_section("12. DATA QUALITY AND ANALYSIS STATUS")

    market_data = state.get("market_data", {})

    analysis_modules = [
        ("Market Data", market_data),
        ("Fundamental Analysis", fundamental),
        ("Valuation Analysis", valuation),
        ("Technical Analysis", technical)
    ]

    for module_name, module_data in analysis_modules:
        lines.append(f"\n{module_name}:")
        lines.append(
            f"  Status: {module_data.get('status', 'Not available')}"
        )
        lines.append(
            f"  Total requested: "
            f"{module_data.get('total_requested', module_data.get('total_stocks', 'Not available'))}"
        )
        lines.append(
            f"  Successful: "
            f"{module_data.get('successful', module_data.get('successful_count', 'Not available'))}"
        )
        lines.append(
            f"  Failed: "
            f"{module_data.get('failed', module_data.get('failed_count', 'Not available'))}"
        )

    # --------------------------------------------------
    # 14. Important notes
    # --------------------------------------------------

    add_section("13. IMPORTANT NOTES")

    lines.append(
        "This report is generated from available market and financial data."
    )
    lines.append(
        "Market prices may be delayed and historical daily prices are not live intraday prices."
    )
    lines.append(
        "Missing or incomplete financial data may affect screening results."
    )
    lines.append(
        "ROCE is a proxy where explicitly identified; it is not necessarily "
        "the company's reported ROCE."
    )
    lines.append(
        "Peer comparisons depend on the availability and suitability of peer data."
    )
    lines.append(
        "Entry prices and technical levels are calculated references, "
        "not guaranteed trading prices."
    )
    lines.append(
        "All investment decisions require independent review."
    )
    
    final_report = "\n".join(lines)

    return {
        "final_report": final_report
    }