import yfinance as yf


def safe_value(value):
    try:
        if value is None:
            return None

        if value != value:
            return None

        return float(value)

    except (TypeError, ValueError):
        return None


def get_financial_value(statement, row_name, period):

    if statement is None or statement.empty:
        return None

    if row_name not in statement.index:
        return None

    if period not in statement.columns:
        return None

    try:
        value = statement.loc[row_name, period]

        return safe_value(value)

    except (KeyError, TypeError, ValueError):
        return None

def normalize_yahoo_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()

    if symbol.endswith((".NS", ".BO")):
        return symbol

    return f"{symbol}.NS"

def fetch_fundamental_data(symbol: str) -> dict:
    try:
        ticker_symbol = normalize_yahoo_symbol(symbol)
        ticker = yf.Ticker(ticker_symbol)
        info = ticker.info or {}

        income_statement = ticker.financials
        cashflow_statement = ticker.cashflow
        balance_sheet = ticker.balance_sheet

        if income_statement.empty:
            return {
                "symbol": symbol,
                "status": "incomplete",
                "error": "Income statement unavailable"
            }

        periods = income_statement.columns

        annual_financials = []

        for period in periods:

            annual_financials.append({
                "period": period.strftime("%Y-%m-%d"),

                "revenue": get_financial_value(
                    income_statement,
                    "Total Revenue",
                    period
                ),

                "operating_income": get_financial_value(
                    income_statement,
                    "Operating Income",
                    period
                ),

                "ebit": get_financial_value(
                    income_statement,
                    "EBIT",
                    period
                ),

                "net_income_continuing": get_financial_value(
                    income_statement,
                    "Net Income Continuous Operations",
                    period
                ),

                "eps": get_financial_value(
                    income_statement,
                    "Basic EPS",
                    period
                ),

                "operating_cash_flow": get_financial_value(
                    cashflow_statement,
                    "Operating Cash Flow",
                    period
                ),

                "free_cash_flow": get_financial_value(
                    cashflow_statement,
                    "Free Cash Flow",
                    period
                ),

                "total_debt": get_financial_value(
                    balance_sheet,
                    "Total Debt",
                    period
                ),

                "stockholders_equity": get_financial_value(
                    balance_sheet,
                    "Stockholders Equity",
                    period
                )
            })

        result = {
            "symbol": symbol,
            "company_name": info.get("longName"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),

            "ratios": {
                "roe": safe_value(
                    info.get("returnOnEquity")
                ),

                "debt_to_equity_raw": safe_value(
                    info.get("debtToEquity")
                ),

                "pe_ratio": safe_value(
                    info.get("trailingPE")
                ),

                "pb_ratio": safe_value(
                    info.get("priceToBook")
                )
            },

            "annual_financials": annual_financials,

            "source": "Yahoo Finance via yfinance",

            "status": "success"
        }

        return result

    except Exception as error:

        return {
            "symbol": symbol,
            "status": "error",
            "error": str(error)
        }