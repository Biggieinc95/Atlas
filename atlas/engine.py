import pandas as pd
import yfinance as yf

from atlas.database import save_price_history


# ==========================================
# HISTORICAL MARKET DATA
# ==========================================

def get_market_data(symbol, days=120):
    """
    Download historical daily stock data from Yahoo Finance.
    """

    data = yf.download(
        tickers=symbol,
        period=f"{days * 2}d",
        interval="1d",
        auto_adjust=True,
        progress=False,
        threads=False
    )

    if data is None or data.empty:
        return pd.DataFrame()

    # Handle Yahoo Finance MultiIndex columns
    if isinstance(data.columns, pd.MultiIndex):

        if "Close" in data.columns.get_level_values(0):
            data.columns = data.columns.get_level_values(0)

        elif "Close" in data.columns.get_level_values(1):
            data.columns = data.columns.get_level_values(1)

        else:
            raise ValueError(
                "Could not identify Yahoo Finance price columns."
            )

    # Standardize column names
    data.columns = [
        str(column).lower()
        for column in data.columns
    ]

    if "close" not in data.columns:
        raise ValueError("Closing price data is missing.")

    data = data.dropna(subset=["close"])

    data = data.sort_index()

    saved_records = save_price_history(symbol, data)
    data = data.sort_index()

saved_records = save_price_history(symbol, data)

print("ATLAS DATABASE TEST:", symbol, saved_records)

print(
    f"ATLAS: {symbol} downloaded {len(data)} "
    f"records and saved {saved_records} records."
)

return data

    print(
        f"ATLAS: {symbol} downloaded {len(data)} "
        f"records and saved {saved_records} records."
    )

    return data


# ==========================================
# TECHNICAL INDICATORS
# ==========================================

def calculate_indicators(data):
    """
    Calculate moving averages and RSI.
    """

    if data is None or data.empty:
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

    close = pd.to_numeric(
        data["close"],
        errors="coerce"
    ).dropna()

    if len(close) < 50:
        return {
            "data_status": "INSUFFICIENT",
            "records_received": len(close)
        }

    # Moving averages
    sma20 = close.rolling(window=20).mean().iloc[-1]
    sma50 = close.rolling(window=50).mean().iloc[-1]

    # RSI calculation
    delta = close.diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.rolling(window=14).mean().iloc[-1]
    avg_loss = losses.rolling(window=14).mean().iloc[-1]

    if avg_loss == 0 and avg_gain == 0:
        rsi = 50.0

    elif avg_loss == 0:
        rsi = 100.0

    else:
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

    # Validate calculations
    if pd.isna(sma20) or pd.isna(sma50) or pd.isna(rsi):
        return {
            "data_status": "CALCULATION_ERROR",
            "records_received": records
        }

    return {
        "data_status": "OK",
        "records_received": records,
        "price": round(float(close.iloc[-1]), 2),
        "sma20": round(float(sma20), 2),
        "sma50": round(float(sma50), 2),
        "rsi": round(float(rsi), 2)
    }


# ==========================================
# SYMBOL ANALYSIS
# ==========================================

def analyze_symbol(symbol):
    """
    Download and analyze one stock symbol.
    """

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
