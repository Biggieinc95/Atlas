import pandas as pd

from datetime import datetime, timedelta, timezone

from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import DataFeed

from atlas.broker import get_data_client


def get_market_data(symbol, days=120):

    client = get_data_client()

    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days * 2)

    request = StockBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame.Day,
        start=start,
        end=end,
        limit=days,
        feed=DataFeed.IEX
    )

    bars = client.get_stock_bars(request).df

    if bars.empty:
        return pd.DataFrame()

    if isinstance(bars.index, pd.MultiIndex):
        try:
            bars = bars.xs(symbol)
        except KeyError:
            return pd.DataFrame()

    return bars


def calculate_indicators(data):

    if data is None:
        return {
            "data_status": "NO_DATA",
            "records_received": 0
        }

    records = len(data)

    if records == 0:
        return {
            "data_status": "NO_DATA",
            "records_received": 0
        }

    if records < 50:
        return {
            "data_status": "INSUFFICIENT",
            "records_received": records
        }

    close = data["close"]

    sma20 = close.rolling(20).mean().iloc[-1]
    sma50 = close.rolling(50).mean().iloc[-1]

    delta = close.diff()
    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.rolling(14).mean().iloc[-1]
    avg_loss = losses.rolling(14).mean().iloc[-1]

    if avg_loss == 0:
        rsi = 100.0
    else:
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

    return {
        "data_status": "OK",
        "records_received": records,
        "price": round(float(close.iloc[-1]), 2),
        "sma20": round(float(sma20), 2),
        "sma50": round(float(sma50), 2),
        "rsi": round(float(rsi), 2)
    }


def analyze_symbol(symbol):

    try:
        data = get_market_data(symbol)

        indicators = calculate_indicators(data)

        return {
            "symbol": symbol,
            "indicators": indicators
        }

    except Exception as e:

        return {
            "symbol": symbol,
            "indicators": {
                "data_status": "ERROR",
                "error": str(e)
            }
        }