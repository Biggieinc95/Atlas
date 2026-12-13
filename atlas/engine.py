import pandas as pd
import yfinance as yf

==========================================

HISTORICAL MARKET DATA

==========================================

def get_market_data(symbol, days=120):data = yf.download(
    symbol,
    period=f"{days * 2}d",
    interval="1d",
    auto_adjust=True,
    progress=False,
    threads=False
)

if data is None or data.empty:
    return pd.DataFrame()

if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

data = data.dropna(subset=["Close"])

data.columns = [str(col).lower() for col in data.columns]

return data.sort_index()
==========================================

TECHNICAL INDICATORS

==========================================

def calculate_indicators(data):if data is None or data.empty:
    return {
        "data_status": "NO_DATA",
        "records_received": 0
    }

records = len(data)

if records < 50:
    return {
        "data_status": "INSUFFICIENT",
        "records_received": records
    }

close = data["close"]

sma20 = close.rolling(window=20).mean().iloc[-1]
sma50 = close.rolling(window=50).mean().iloc[-1]

delta = close.diff()

gains = delta.clip(lower=0)
losses = -delta.clip(upper=0)

avg_gain = gains.rolling(window=14).mean().iloc[-1]
avg_loss = losses.rolling(window=14).mean().iloc[-1]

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
==========================================

SYMBOL ANALYSIS

==========================================

def analyze_symbol(symbol):
try:

    data = get_market_data(symbol)

    indicators = calculate_indicators(data)

    return {
        "symbol": symbol,
        "indicators": indicators
    }

except Exception as error:

    return {
        "symbol": symbol,
        "indicators": {
            "data_status": "ERROR",
            "error": str(error)
        }
    }