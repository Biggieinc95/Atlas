
import numpy as np
import pandas as pd


# ==========================================
# ATLAS MARKET REGIME DETECTION
# ==========================================

MINIMUM_RECORDS = 60


def detect_market_regime(data):

    if data is None or data.empty:
        return {
            "status": "NO_DATA",
            "regime": "UNKNOWN"
        }

    frame = data.copy()

    if "close" not in frame.columns:
        return {
            "status": "MISSING_CLOSE",
            "regime": "UNKNOWN"
        }

    frame["close"] = pd.to_numeric(
        frame["close"],
        errors="coerce"
    )

    frame = frame.dropna(
        subset=["close"]
    ).sort_index()

    if len(frame) < MINIMUM_RECORDS:
        return {
            "status": "INSUFFICIENT_DATA",
            "regime": "UNKNOWN",
            "records": len(frame)
        }

    close = frame["close"]

    # ======================================
    # TREND ANALYSIS
    # ======================================

    sma20 = close.rolling(20).mean()
    sma50 = close.rolling(50).mean()

    latest_price = float(close.iloc[-1])
    latest_sma20 = float(sma20.iloc[-1])
    latest_sma50 = float(sma50.iloc[-1])

    return_20d = (
        latest_price / float(close.iloc[-21]) - 1
    ) * 100

    if (
        latest_price > latest_sma50
        and latest_sma20 > latest_sma50
        and return_20d > 0
    ):
        trend = "BULLISH"

    elif (
        latest_price < latest_sma50
        and latest_sma20 < latest_sma50
        and return_20d < 0
    ):
        trend = "BEARISH"

    else:
        trend = "SIDEWAYS"

    # ======================================
    # VOLATILITY ANALYSIS
    # ======================================

    daily_returns = close.pct_change()

    rolling_volatility = (
        daily_returns.rolling(20).std()
        * np.sqrt(252)
        * 100
    ).dropna()

    if len(rolling_volatility) < 20:
        volatility_level = "UNKNOWN"
        volatility_percentile = None
    else:
        latest_volatility = float(
            rolling_volatility.iloc[-1]
        )

        historical_volatility = (
            rolling_volatility.iloc[:-1]
        )

        volatility_percentile = float(
            (
                historical_volatility
                <= latest_volatility
            ).mean() * 100
        )

        if volatility_percentile >= 75:
            volatility_level = "HIGH"

        elif volatility_percentile <= 25:
            volatility_level = "LOW"

        else:
            volatility_level = "NORMAL"

    # ======================================
    # MARKET REGIME CLASSIFICATION
    # ======================================

    if volatility_level == "HIGH":
        regime = f"{trend}_HIGH_VOLATILITY"

    elif volatility_level == "LOW":
        regime = f"{trend}_LOW_VOLATILITY"

    else:
        regime = trend

    return {
        "status": "OK",
        "regime": regime,
        "trend": trend,
        "volatility": volatility_level,
        "volatility_percentile": (
            round(volatility_percentile, 2)
            if volatility_percentile is not None
            else None
        ),
        "price": round(latest_price, 2),
        "sma20": round(latest_sma20, 2),
        "sma50": round(latest_sma50, 2),
        "return_20d": round(return_20d, 2),
        "records": len(frame)
    }


# ==========================================
# MARKET-WIDE REGIME
# ==========================================

def analyze_market(data_by_symbol):

    results = {}

    for symbol, data in data_by_symbol.items():

        try:
            results[symbol] = detect_market_regime(data)

        except Exception as error:
            results[symbol] = {
                "status": "ERROR",
                "regime": "UNKNOWN",
                "error": str(error)
            }

    successful = [
        result
        for result in results.values()
        if result.get("status") == "OK"
    ]

    if not successful:
        return {
            "status": "NO_VALID_MARKET_DATA",
            "symbols": results
        }

    bullish = sum(
        result["trend"] == "BULLISH"
        for result in successful
    )

    bearish = sum(
        result["trend"] == "BEARISH"
        for result in successful
    )

    sideways = sum(
        result["trend"] == "SIDEWAYS"
        for result in successful
    )

    total = len(successful)

    if bullish / total >= 0.60:
        overall_trend = "BULLISH"

    elif bearish / total >= 0.60:
        overall_trend = "BEARISH"

    else:
        overall_trend = "MIXED"

    return {
        "status": "OK",
        "overall_trend": overall_trend,
        "bullish_symbols": bullish,
        "bearish_symbols": bearish,
        "sideways_symbols": sideways,
        "symbols_analyzed": total,
        "symbols": results
    }
