
import numpy as np
import pandas as pd

from scipy import stats


# ==========================================
# ATLAS VALIDATION ENGINE
# ==========================================

TRAIN_RATIO = 0.70
FEE_RATE = 0.001


def calculate_strategy_returns(data, strategy):

    data = data.copy()

    close = pd.to_numeric(
        data["close"], errors="coerce"
    )

    if strategy == "RSI":

        delta = close.diff()

        gains = delta.clip(lower=0)
        losses = -delta.clip(upper=0)

        avg_gain = gains.rolling(14).mean()
        avg_loss = losses.rolling(14).mean()

        rs = avg_gain / avg_loss.replace(0, np.nan)

        rsi = 100 - (100 / (1 + rs))

        signal = np.where(
            rsi < 30, 1,
            np.where(rsi > 70, 0, np.nan)
        )

        signal = pd.Series(
            signal, index=data.index
        ).ffill().fillna(0)

    elif strategy == "MACD":

        ema12 = close.ewm(
            span=12, adjust=False
        ).mean()

        ema26 = close.ewm(
            span=26, adjust=False
        ).mean()

        macd = ema12 - ema26

        macd_signal = macd.ewm(
            span=9, adjust=False
        ).mean()

        signal = (
            macd > macd_signal
        ).astype(int)

    elif strategy == "COMBINED":

        delta = close.diff()

        gains = delta.clip(lower=0)
        losses = -delta.clip(upper=0)

        avg_gain = gains.rolling(14).mean()
        avg_loss = losses.rolling(14).mean()

        rs = avg_gain / avg_loss.replace(0, np.nan)

        rsi = 100 - (100 / (1 + rs))

        ema12 = close.ewm(
            span=12, adjust=False
        ).mean()

        ema26 = close.ewm(
            span=26, adjust=False
        ).mean()

        macd = ema12 - ema26

        macd_signal = macd.ewm(
            span=9, adjust=False
        ).mean()

        sma20 = close.rolling(20).mean()
        sma50 = close.rolling(50).mean()

        signal = (
            (rsi > 50)
            & (macd > macd_signal)
            & (sma20 > sma50)
        ).astype(int)

    else:
        raise ValueError("Unknown strategy")

    position = pd.Series(
        signal, index=data.index
    ).shift(1).fillna(0)

    market_returns = close.pct_change().fillna(0)

    position_changes = position.diff().abs().fillna(
        position.abs()
    )

    strategy_returns = (
        position * market_returns
        - position_changes * FEE_RATE
    )

    return strategy_returns


# ==========================================
# PERFORMANCE METRICS
# ==========================================

def evaluate_returns(returns):

    returns = pd.Series(returns).dropna()

    if len(returns) < 2:
        return {"status": "INSUFFICIENT_DATA"}

    equity = (1 + returns).cumprod()

    peak = equity.cummax()

    drawdown = equity / peak - 1

    total_return = (equity.iloc[-1] - 1) * 100

    volatility = returns.std(ddof=1)

    annualized_volatility = volatility * np.sqrt(252)

    sharpe = (
        returns.mean() * 252 / annualized_volatility
        if annualized_volatility > 0 else 0
    )

    positive_periods = (
        returns > 0
    ).mean() * 100

    return {
        "status": "OK",
        "observations": len(returns),
        "total_return": round(float(total_return), 2),
        "annualized_volatility": round(
            float(annualized_volatility * 100), 2
        ),
        "sharpe_ratio": round(float(sharpe), 3),
        "maximum_drawdown": round(
            float(drawdown.min() * 100), 2
        ),
        "positive_day_percentage": round(
            float(positive_periods), 2
        )
    }


# ==========================================
# TRAINING / TESTING SPLIT
# ==========================================

def validate_strategy(data, strategy):

    data = data.copy().sort_index()

    data["close"] = pd.to_numeric(
        data["close"], errors="coerce"
    )

    data = data.dropna(subset=["close"])

    if len(data) < 100:
        return {
            "status": "INSUFFICIENT_DATA",
            "strategy": strategy,
            "observations": len(data)
        }

    split_index = int(len(data) * TRAIN_RATIO)

    # Use training period for diagnostics only
    training_data = data.iloc[:split_index]

    # Test the strategy using unseen future observations.
    # Indicators use historical data available at each point.
    all_returns = calculate_strategy_returns(
        data, strategy
    )

    testing_returns = all_returns.iloc[split_index:]

    # Benchmark over the same testing period
    testing_prices = data["close"].iloc[split_index:]

    buy_hold_returns = testing_prices.pct_change().fillna(0)

    strategy_metrics = evaluate_returns(testing_returns)

    benchmark_metrics = evaluate_returns(buy_hold_returns)

    if (
        strategy_metrics["status"] != "OK"
        or benchmark_metrics["status"] != "OK"
    ):
        return {
            "status": "INSUFFICIENT_TEST_DATA",
            "strategy": strategy
        }

    # One-sample t-test against zero daily return
    if testing_returns.std(ddof=1) > 0:

        test_result = stats.ttest_1samp(
            testing_returns,
            popmean=0
        )

        p_value = float(test_result.pvalue)

    else:
        p_value = 1.0

    return {
        "status": "OK",
        "strategy": strategy,
        "training_observations": len(training_data),
        "testing_observations": len(testing_returns),
        "training_percentage": 70,
        "testing_percentage": 30,
        "out_of_sample": strategy_metrics,
        "buy_hold": benchmark_metrics,
        "p_value": round(p_value, 6),
        "statistically_significant_5pct": p_value < 0.05
    }


# ==========================================
# WALK-FORWARD VALIDATION
# ==========================================

def walk_forward_validation(data, strategy, windows=4):

    data = data.copy().sort_index()

    if len(data) < 120:
        return {"status": "INSUFFICIENT_DATA"}

    results = []

    # Each window tests a later section of history.
    # Prior history is available to calculate indicators.
    for i in range(windows):

        end = int(len(data) * (i + 1) / windows)

        start = int(len(data) * i / windows)

        if end - start < 20:
            continue

        segment = data.iloc[:end]

        if len(segment) < 60:
            continue

        returns = calculate_strategy_returns(
            segment, strategy
        )

        test_returns = returns.iloc[
            max(start, 50):end
        ]

        metrics = evaluate_returns(test_returns)

        if metrics["status"] == "OK":
            results.append(metrics)

    if not results:
        return {"status": "INSUFFICIENT_DATA"}

    profitable_windows = sum(
        result["total_return"] > 0
        for result in results
    )

    return {
        "status": "OK",
        "windows_tested": len(results),
        "profitable_windows": profitable_windows,
        "consistency_percentage": round(
            profitable_windows / len(results) * 100, 2
        ),
        "window_results": results
    }


# ==========================================
# COMPLETE VALIDATION REPORT
# ==========================================

def generate_validation_report(data, strategy):

    validation = validate_strategy(data, strategy)

    if validation["status"] != "OK":
        return validation

    walk_forward = walk_forward_validation(
        data, strategy
    )

    return {
        "status": "OK",
        "strategy": strategy,
        "validation": validation,
        "walk_forward": walk_forward
    }
