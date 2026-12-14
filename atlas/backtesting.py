
import pandas as pd

from atlas.database import load_price_history


def run_backtest(symbol, fast_period=20, slow_period=50, fee_rate=0.001):

    data = load_price_history(symbol)

    if data is None or data.empty:
        return {"status": "NO_DATA", "symbol": symbol}

    if "close" not in data.columns:
        return {"status": "MISSING_CLOSE", "symbol": symbol}

    data = data.copy()
    data["close"] = pd.to_numeric(
        data["close"], errors="coerce"
    )
    data = data.dropna(subset=["close"]).sort_index()

    if len(data) < slow_period + 2:
        return {
            "status": "INSUFFICIENT_DATA",
            "symbol": symbol,
            "records": len(data)
        }

    # Calculate moving averages
    data["fast_sma"] = data["close"].rolling(
        window=fast_period
    ).mean()

    data["slow_sma"] = data["close"].rolling(
        window=slow_period
    ).mean()

    # Signal calculated at today's close
    data["signal"] = (
        data["fast_sma"] > data["slow_sma"]
    ).astype(int)

    # Execute signal on the following trading day
    data["position"] = data["signal"].shift(1).fillna(0)

    # Daily market returns
    data["market_return"] = data["close"].pct_change().fillna(0)

    # Charge simulated fees when position changes
    data["position_change"] = (
        data["position"].diff().abs().fillna(
            data["position"].abs()
        )
    )

    data["strategy_return"] = (
        data["position"] * data["market_return"]
        - data["position_change"] * fee_rate
    )

    # Calculate portfolio growth
    data["strategy_equity"] = (
        1 + data["strategy_return"]
    ).cumprod()

    data["buy_hold_equity"] = (
        1 + data["market_return"]
    ).cumprod()

    # Maximum drawdown
    running_peak = data["strategy_equity"].cummax()

    drawdown = (
        data["strategy_equity"] / running_peak
    ) - 1

    max_drawdown = float(drawdown.min() * 100)

    # Identify completed trades
    trades = []
    entry_price = None

    for i in range(1, len(data)):
        previous_position = data["position"].iloc[i - 1]
        current_position = data["position"].iloc[i]

        if previous_position == 0 and current_position == 1:
            entry_price = data["close"].iloc[i - 1]

        elif previous_position == 1 and current_position == 0:
            exit_price = data["close"].iloc[i]

            if entry_price is not None:
                trade_return = (
                    (exit_price / entry_price)
                    * ((1 - fee_rate) ** 2)
                    - 1
                )

                trades.append(trade_return)

            entry_price = None

    # Exclude an unfinished trade from win rate
    completed_trades = len(trades)

    wins = sum(1 for trade in trades if trade > 0)

    win_rate = (
        wins / completed_trades * 100
        if completed_trades > 0 else 0
    )

    return {
        "status": "OK",
        "symbol": symbol,
        "records": len(data),
        "strategy_return": round(
            (data["strategy_equity"].iloc[-1] - 1) * 100, 2
        ),
        "buy_hold_return": round(
            (data["buy_hold_equity"].iloc[-1] - 1) * 100, 2
        ),
        "completed_trades": completed_trades,
        "win_rate": round(win_rate, 2),
        "max_drawdown": round(max_drawdown, 2),
        "final_equity": round(
            float(data["strategy_equity"].iloc[-1]), 4
        )
    }
