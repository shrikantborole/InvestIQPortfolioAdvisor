import yfinance as yf

symbol = "TMPV.NS"

ticker = yf.Ticker(symbol)

print("\nCompany Information:")
info = ticker.info

print("Company:", info.get("longName"))
print("Sector:", info.get("sector"))
print("Industry:", info.get("industry"))
print("ROE:", info.get("returnOnEquity"))
print("Debt to Equity:", info.get("debtToEquity"))
print("PE Ratio:", info.get("trailingPE"))
print("PB Ratio:", info.get("priceToBook"))

print("\nIncome Statement:")
print(ticker.financials)

print("\nCash Flow Statement:")
print(ticker.cashflow)

print("\nBalance Sheet:")
print(ticker.balance_sheet)