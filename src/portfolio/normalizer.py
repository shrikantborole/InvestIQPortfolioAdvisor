

import pandas as pd
import re


# --------------------------------------------------
# STEP 1: Clean column names
# --------------------------------------------------

def clean_column_name(column):

    column = str(column).strip().lower()

    column = re.sub(r"[^a-z0-9]+", " ", column)

    return column.strip()


# --------------------------------------------------
# STEP 2: Broker detection
# --------------------------------------------------

def detect_broker(columns):

    cleaned_columns = {
        clean_column_name(col) for col in columns
    }

    # Actual Zerodha holdings report signature
    zerodha_columns = {
        "symbol",
        "isin",
        "sector",
        "quantity available",
        "average price",
        "previous closing price"
    }

    if len(zerodha_columns.intersection(cleaned_columns)) >= 5:
        return "Zerodha"

    # Groww - preliminary column signatures
    groww_columns = {
        "stock name",
        "quantity",
        "average price",
        "current price"
    }

    if len(groww_columns.intersection(cleaned_columns)) >= 3:
        return "Groww"

    return "Unknown"


# --------------------------------------------------
# STEP 3: Standard column mapping
# --------------------------------------------------

COLUMN_MAPPING = {

    "symbol": [
        "symbol",
        "instrument",
        "tradingsymbol",
        "trading symbol",
        "stock name"
    ],

    "isin": [
        "isin",
        "isin code"
    ],

    "sector": [
        "sector",
        "industry"
    ],

    "quantity_available": [
        "quantity available",
        "qty available",
        "quantity",
        "qty"
    ],

    "quantity_discrepant": [
        "quantity discrepant",
        "discrepant quantity"
    ],

    "quantity_long_term": [
        "quantity long term",
        "long term quantity"
    ],

    "quantity_pledged_margin": [
        "quantity pledged margin",
        "pledged quantity margin"
    ],

    "quantity_pledged_loan": [
        "quantity pledged loan",
        "pledged quantity loan"
    ],

    "average_price": [
        "average price",
        "avg price",
        "avg cost",
        "buy average price"
    ],

    "previous_close": [
        "previous closing price",
        "previous close",
        "prev closing price"
    ],

    "unrealized_pnl": [
        "unrealized p&l",
        "unrealised p&l",
        "unrealized profit loss",
        "unrealised profit loss"
    ],

    "unrealized_pnl_pct": [
        "unrealized p&l pct",
        "unrealised p&l pct",
        "unrealized p&l percentage",
        "unrealised p&l percentage"
    ]
}


# --------------------------------------------------
# STEP 4: Normalize column names
# --------------------------------------------------

def normalize_columns(df):

    rename_mapping = {}

    for original_column in df.columns:

        cleaned_column = clean_column_name(original_column)

        for standard_name, aliases in COLUMN_MAPPING.items():

            cleaned_aliases = [
                clean_column_name(alias)
                for alias in aliases
            ]

            if cleaned_column in cleaned_aliases:

                rename_mapping[original_column] = standard_name
                break

    normalized_df = df.rename(columns=rename_mapping)

    # Prevent accidental loss of data
    duplicates = normalized_df.columns[
        normalized_df.columns.duplicated()
    ].tolist()

    if duplicates:

        raise ValueError(
            f"Multiple columns mapped to the same field: {duplicates}"
        )

    return normalized_df


# --------------------------------------------------
# STEP 5: Normalize portfolio data
# --------------------------------------------------

def normalize_portfolio(df):

    # Identify broker
    broker = detect_broker(df.columns)

    # Normalize columns
    df = normalize_columns(df.copy())

    # Mandatory fields for basic holdings analysis
    mandatory_fields = [
        "symbol",
        "quantity_available",
        "average_price"
    ]

    missing_fields = [
        field for field in mandatory_fields
        if field not in df.columns
    ]

    # Numeric columns
    numeric_fields = [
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

    for field in numeric_fields:

        if field in df.columns:

            df[field] = pd.to_numeric(
                df[field].astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("₹", "", regex=False)
                .str.strip(),
                errors="coerce"
            )

    return {
        "broker": broker,
        "data": df,
        "missing_fields": missing_fields
    }
