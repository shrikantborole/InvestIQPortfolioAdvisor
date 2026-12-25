
import pandas as pd
import re


# Mandatory fields required for basic portfolio analysis

REQUIRED_FIELDS = [
    "symbol",
    "quantity_available",
    "average_price"
]


# Fields expected to contain numeric values

NUMERIC_FIELDS = [
    "quantity_available",
    "quantity_discrepant",
    "quantity_long_term",
    "quantity_pledged_margin",
    "quantity_pledged_loan",
    "average_price",
    "previous_close",
    "unrealized_pnl",
    "unrealized_pnl_pct"
]


# --------------------------------------------------
# STEP 1: Validate ISIN
# --------------------------------------------------

def is_valid_isin(isin):

    if pd.isna(isin):
        return False

    isin = str(isin).strip().upper()

    # Indian ISIN: 12 alphanumeric characters
    pattern = r"^[A-Z]{2}[A-Z0-9]{10}$"

    return bool(re.match(pattern, isin))


# --------------------------------------------------
# STEP 2: Validate portfolio
# --------------------------------------------------

def validate_portfolio(df):

    errors = []
    warnings = []

    # Check mandatory columns
    missing_columns = [
        field for field in REQUIRED_FIELDS
        if field not in df.columns
    ]

    if missing_columns:

        return {
            "is_valid": False,
            "errors": [
                f"Missing mandatory columns: {missing_columns}"
            ],
            "warnings": [],
            "total_records": len(df),
            "valid_records": 0,
            "invalid_records": len(df),
            "data": []
        }

    df = df.copy()

    # ----------------------------------------------
    # STEP 3: Validate each row
    # ----------------------------------------------

    invalid_rows = set()

    for index, row in df.iterrows():

        excel_row = index + 2

        symbol = row.get("symbol")

        quantity = row.get("quantity_available")

        average_price = row.get("average_price")

        # Check stock symbol
        if pd.isna(symbol) or not str(symbol).strip():

            errors.append(
                f"Row {excel_row}: Stock symbol is missing"
            )

            invalid_rows.add(index)

        # Check quantity
        if pd.isna(quantity):

            errors.append(
                f"Row {excel_row}: Quantity is missing or non-numeric"
            )

            invalid_rows.add(index)

        elif quantity < 0:

            errors.append(
                f"Row {excel_row}: Negative quantity"
            )

            invalid_rows.add(index)

        # Check average price
        if pd.isna(average_price):

            errors.append(
                f"Row {excel_row}: Average price is missing or non-numeric"
            )

            invalid_rows.add(index)

        elif average_price <= 0:

            errors.append(
                f"Row {excel_row}: Average price must be greater than zero"
            )

            invalid_rows.add(index)

        # Check ISIN
        isin = row.get("isin")

        if pd.notna(isin) and str(isin).strip():

            if not is_valid_isin(isin):

                warnings.append(
                    f"Row {excel_row}: Invalid ISIN format"
                )

        else:

            warnings.append(
                f"Row {excel_row}: ISIN is missing"
            )

        # Check long-term quantity
        long_term_qty = row.get("quantity_long_term")

        if pd.notna(long_term_qty) and pd.notna(quantity):

            if long_term_qty < 0:

                warnings.append(
                    f"Row {excel_row}: Negative long-term quantity"
                )

            elif long_term_qty > quantity:

                warnings.append(
                    f"Row {excel_row}: Long-term quantity exceeds available quantity"
                )

        # Check pledged quantities
        for field in [
            "quantity_pledged_margin",
            "quantity_pledged_loan"
        ]:

            value = row.get(field)

            if pd.notna(value) and value < 0:

                warnings.append(
                    f"Row {excel_row}: Negative value in {field}"
                )

    # ----------------------------------------------
    # STEP 4: Check duplicate stocks
    # ----------------------------------------------

    if "symbol" in df.columns:

        duplicate_mask = df["symbol"].astype(str).str.strip().str.upper().duplicated(
            keep=False
        )

        duplicate_symbols = (
            df.loc[duplicate_mask, "symbol"]
            .dropna()
            .unique()
            .tolist()
        )

        for symbol in duplicate_symbols:

            warnings.append(
                f"Duplicate holding found: {symbol}"
            )

    # ----------------------------------------------
    # STEP 5: Check optional numeric fields
    # ----------------------------------------------

    for field in NUMERIC_FIELDS:

        if field in df.columns:

            invalid_values = df[field].isna()

            # Optional numeric fields can be missing.
            # We report them as warnings.
            if field not in REQUIRED_FIELDS:

                missing_count = int(invalid_values.sum())

                if missing_count > 0:

                    warnings.append(
                        f"{field}: Missing or non-numeric values in "
                        f"{missing_count} records"
                    )

    # ----------------------------------------------
    # STEP 6: Generate final report
    # ----------------------------------------------

    valid_records = len(df) - len(invalid_rows)

    return {

        "is_valid": len(errors) == 0,

        "errors": errors,

        "warnings": warnings,

        "total_records": len(df),

        "valid_records": valid_records,

        "invalid_records": len(invalid_rows),

        "data": df.to_dict(orient="records")

    }
