import pandas as pd

from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame

from atlas.broker import get_data_client


def get_market_data(symbol, days=120):
    client = get_data_client()

    request = StockBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame.Day,
        limit=days
    )

    bars = client.get_stock_bars(request).df

    if bars.empty:
        return pd.DataFrame()

    if isinstance(bars.index, pd.MultiIndex):
        bars = bars.xs(symbol)

    return bars


def calculate_indicators(data):
    if data is None or len(data) < 50:
        return {}

    close = data["close"]

    sma20 = close.rolling(20).mean().iloc[-1]
    sma50 = close.rolling(50).mean().iloc[-1]

    delta = close.diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.rolling(14).mean()
    avg_loss = losses.rolling(14).mean()

    if avg_loss.iloc[-1] == 0:
        rsi = 100.0
    else:
        rs = avg_gain.iloc[-1] / avg_loss.iloc[-1]
        rsi = 100 - (100 / (1 + rs))

    return {
        "price": round(float(close.iloc[-1]), 2),
        "sma20": round(float(sma20), 2),
        "sma50": round(float(sma50), 2),
        "rsi": round(float(rsi), 2)
    }


def analyze_symbol(symbol):
    data = get_market_data(symbol)

    if data.empty:
        return {
            "symbol": symbol,
            "signal": "NO_DATA"
        }

    indicators = calculate_indicators(data)

    return {
        "symbol": symbol,
        "indicators": indicators
    }