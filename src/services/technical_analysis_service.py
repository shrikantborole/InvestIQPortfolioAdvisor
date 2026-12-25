import pandas as pd

from src.config.technical_analysis_policy import (
    TECHNICAL_ANALYSIS_POLICY
)

def find_support_resistance(
    close: pd.Series,
    latest_close: float
) -> dict:

    policy = TECHNICAL_ANALYSIS_POLICY["support_resistance"]
    lookback = policy["lookback_period"]
    minimum_touches = policy["minimum_touches"]
    swing_window = policy["swing_window"]
    tolerance_pct = policy["price_tolerance_pct"]

    recent = close.tail(lookback).reset_index(drop=True)

    swing_lows = []
    swing_highs = []

    half_window = swing_window // 2

    for i in range(half_window, len(recent) - half_window):

        window = recent.iloc[
            i - half_window:i + half_window + 1
        ]

        current_price = recent.iloc[i]

        if current_price == window.min():
            swing_lows.append(float(current_price))

        if current_price == window.max():
            swing_highs.append(float(current_price))

    def find_nearest_level(
        candidates: list[float],
        reference_price: float,
        direction: str
    ) -> dict | None:

        valid_levels = []

        for candidate in candidates:

            if direction == "support" and candidate >= reference_price:
                continue

            if direction == "resistance" and candidate <= reference_price:
                continue

            touches = sum(
                1 for price in candidates
                if abs(price - candidate) / candidate * 100 <= tolerance_pct
            )

            if touches >= minimum_touches:
                valid_levels.append({
                    "price": candidate,
                    "touches": touches
                })

        if not valid_levels:
            return None

        if direction == "support":
            selected = max(
                valid_levels,
                key=lambda item: item["price"]
            )
        else:
            selected = min(
                valid_levels,
                key=lambda item: item["price"]
            )

        return {
            "price": round(selected["price"], 2),
            "touches": selected["touches"]
        }

    return {
        "support": find_nearest_level(
            swing_lows,
            latest_close,
            "support"
        ),
        "resistance": find_nearest_level(
            swing_highs,
            latest_close,
            "resistance"
        ),
        "method": "Closing-price swing points",
        "lookback_records": len(recent)
    }

def calculate_technical_indicators(
    historical_prices: list[dict]
) -> dict:

    if not historical_prices:
        return {
            "status": "unavailable",
            "message": "Historical price data is unavailable."
        }

    df = pd.DataFrame(historical_prices)

    if "close" not in df.columns:
        return {
            "status": "unavailable",
            "message": "Closing price data is missing."
        }

    df["close"] = pd.to_numeric(
        df["close"],
        errors="coerce"
    )

    df = df.dropna(subset=["close"])
    df = df.sort_values("date").reset_index(drop=True)

    if len(df) < 200:
        return {
            "status": "insufficient_data",
            "available_records": len(df),
            "required_records": 200
        }

    close = df["close"]

    # Moving averages
    ma_policy = TECHNICAL_ANALYSIS_POLICY["moving_averages"]

    sma_20 = close.rolling(
        ma_policy["short_term"]
    ).mean()

    sma_50 = close.rolling(
        ma_policy["medium_term"]
    ).mean()

    sma_200 = close.rolling(
        ma_policy["long_term"]
    ).mean()

    # RSI
    rsi_period = TECHNICAL_ANALYSIS_POLICY["rsi"]["period"]

    delta = close.diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    average_gain = gains.ewm(
        alpha=1 / rsi_period,
        min_periods=rsi_period,
        adjust=False
    ).mean()

    average_loss = losses.ewm(
        alpha=1 / rsi_period,
        min_periods=rsi_period,
        adjust=False
    ).mean()

    rs = average_gain / average_loss

    rsi = 100 - (100 / (1 + rs))

    # MACD
    macd_policy = TECHNICAL_ANALYSIS_POLICY["macd"]

    ema_fast = close.ewm(
        span=macd_policy["fast_period"],
        adjust=False
    ).mean()

    ema_slow = close.ewm(
        span=macd_policy["slow_period"],
        adjust=False
    ).mean()

    macd_line = ema_fast - ema_slow

    signal_line = macd_line.ewm(
        span=macd_policy["signal_period"],
        adjust=False
    ).mean()

    histogram = macd_line - signal_line

    # Latest values
    latest_close = close.iloc[-1]
    support_resistance = find_support_resistance(
    close,
    float(latest_close)
    )

    return {
        "status": "completed",
        "data_points": len(df),
        "latest_close": round(float(latest_close), 2),
        "support_resistance": support_resistance,
        
        "moving_averages": {
            "sma_20": round(float(sma_20.iloc[-1]), 2),
            "sma_50": round(float(sma_50.iloc[-1]), 2),
            "sma_200": round(float(sma_200.iloc[-1]), 2)
        },

        "rsi": {
            "period": rsi_period,
            "value": round(float(rsi.iloc[-1]), 2)
        },

        "macd": {
            "macd_line": round(float(macd_line.iloc[-1]), 2),
            "signal_line": round(float(signal_line.iloc[-1]), 2),
            "histogram": round(float(histogram.iloc[-1]), 2)
        }
    }