
import pandas as pd
import numpy as np

from atlas.database import load_price_history

from atlas.quantitative import (
    calculate_statistics,
    calculate_risk,
    calculate_expectancy,
    monte_carlo_simulation
)


def prepare_data(symbol):

    data = load_price_history(symbol)

    if data is None or data.empty:
        return None

    if "close" not in data.columns:
        return None

    data = data.copy()

    data["close"] = pd.to_numeric(
        data["close"], errors="coerce"
    )

    data = data.dropna(subset=["close"]).sort_index()

    if len(data) < 60:
        return None

    close = data["close"]

    # RSI
    delta = close.diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.rolling(14).mean()
    avg_loss = losses.rolling(14).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    data["rsi"] = 100 - (100 / (1 + rs))

    # MACD
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()

    data["macd"] = ema12 - ema26

    data["macd_signal"] = data["macd"].ewm(
        span=9, adjust=False
    ).mean()

    # Moving averages
    data["sma20"] = close.rolling(20).mean()
    data["sma50"] = close.rolling(50).mean()

    return data.dropna()


def evaluate_strategy(data, strategy_name):

    data = data.copy()

    if strategy_name == "RSI":

        data["signal"] = np.where(
            data["rsi"] < 30, 1,
            np.where(data["rsi"] > 70, 0, np.nan)
        )

        data["signal"] = pd.Series(
            data["signal"], index=data.index
        ).ffill().fillna(0)

    elif strategy_name == "MACD":

        data["signal"] = (
            data["macd"] > data["macd_signal"]
        ).astype(int)

    elif strategy_name == "COMBINED":

        bullish = (
            (data["rsi"] > 50)
            & (data["macd"] > data["macd_signal"])
            & (data["sma20"] > data["sma50"])
        )

        data["signal"] = bullish.astype(int)

    else:
        raise ValueError("Unknown strategy")

    # Signals execute on the next trading day
    data["position"] = data["signal"].shift(1).fillna(0)

    data["market_return"] = (
        data["close"].pct_change().fillna(0)
    )

    fee_rate = 0.001

    data["position_change"] = (
        data["position"].diff().abs().fillna(
            data["position"].abs()
        )
    )

    data["strategy_return"] = (
        data["position"] * data["market_return"]
        - data["position_change"] * fee_rate
    )

    # Portfolio growth
    data["equity"] = (
        1 + data["strategy_return"]
    ).cumprod()

    peak = data["equity"].cummax()

    drawdown = data["equity"] / peak - 1

    # Identify completed trades
    changes = data["position"].diff().fillna(
        data["position"].iloc[0]
    )

    entries = data.index[changes == 1]
    exits = data.index[changes == -1]

    trade_returns = []

    for entry in entries:

        future_exits = exits[exits > entry]

        if len(future_exits) == 0:
            continue

        exit_date = future_exits[0]

        entry_price = data.loc[entry, "close"]
        exit_price = data.loc[exit_date, "close"]

        trade_return = (
            (exit_price / entry_price)
            * ((1 - fee_rate) ** 2)
            - 1
        )

        trade_returns.append(trade_return)

    # Quantitative analysis
    statistics = calculate_statistics(
        data["strategy_return"]
    )

    risk = calculate_risk(
        data["strategy_return"]
    )

    expectancy = calculate_expectancy(
        trade_returns
    )

    monte_carlo = monte_carlo_simulation(
        data["strategy_return"]
    )

    return {
        "strategy": strategy_name,
        "strategy_return": round(
            float((data["equity"].iloc[-1] - 1) * 100), 2
        ),
        "buy_hold_return": round(
            float(((1 + data["market_return"]).prod() - 1) * 100), 2
        ),
        "max_drawdown": round(
            float(drawdown.min() * 100), 2
        ),
        "completed_trades": len(trade_returns),
        "win_rate": round(
            float(
                sum(r > 0 for r in trade_returns)
                / len(trade_returns) * 100
            ) if trade_returns else 0,
            2
        ),
        "statistics": statistics,
        "risk": risk,
        "expectancy": expectancy,
        "monte_carlo": monte_carlo
    }


def research_symbol(symbol):

    data = prepare_data(symbol)

    if data is None or data.empty:
        return []

    strategies = ["RSI", "MACD", "COMBINED"]

    results = []

    for strategy in strategies:

        result = evaluate_strategy(data, strategy)

        result["symbol"] = symbol

        results.append(result)

    return results


def research_all_symbols(symbols):

    all_results = []

    for symbol in symbols:

        try:
            results = research_symbol(symbol)
            all_results.extend(results)

        except Exception as error:

            all_results.append({
                "symbol": symbol,
                "strategy": "ERROR",
                "error": str(error)
            })

    return pd.DataFrame(all_results)
