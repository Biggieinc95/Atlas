
import numpy as np
import pandas as pd


# ==========================================
# ATLAS QUANTITATIVE ENGINE
# ==========================================

TRADING_DAYS = 252


def calculate_returns(prices):

    prices = pd.Series(prices).dropna().astype(float)

    return prices.pct_change().dropna()


# ==========================================
# STATISTICAL ANALYSIS
# ==========================================

def calculate_statistics(returns):

    returns = pd.Series(returns).dropna().astype(float)

    if len(returns) < 2:
        return {"status": "INSUFFICIENT_DATA"}

    mean_return = returns.mean()
    volatility = returns.std(ddof=1)

    standard_error = volatility / np.sqrt(len(returns))

    confidence_low = (
        mean_return - 1.96 * standard_error
    )

    confidence_high = (
        mean_return + 1.96 * standard_error
    )

    return {
        "status": "OK",
        "observations": len(returns),
        "mean_daily_return": round(float(mean_return), 6),
        "daily_volatility": round(float(volatility), 6),
        "annualized_volatility": round(
            float(volatility * np.sqrt(TRADING_DAYS)), 4
        ),
        "confidence_interval_95": [
            round(float(confidence_low), 6),
            round(float(confidence_high), 6)
        ],
        "positive_day_probability": round(
            float((returns > 0).mean() * 100), 2
        )
    }


# ==========================================
# RISK ANALYSIS
# ==========================================

def calculate_risk(returns):

    returns = pd.Series(returns).dropna().astype(float)

    if len(returns) < 2:
        return {"status": "INSUFFICIENT_DATA"}

    volatility = returns.std(ddof=1)

    downside = returns[returns < 0]

    downside_deviation = (
        downside.std(ddof=1)
        if len(downside) > 1 else 0.0
    )

    annual_return = (
        (1 + returns.mean()) ** TRADING_DAYS - 1
    )

    annual_volatility = volatility * np.sqrt(TRADING_DAYS)

    sharpe = (
        (returns.mean() * TRADING_DAYS)
        / annual_volatility
        if annual_volatility > 0 else 0
    )

    sortino = (
        annual_return
        / (downside_deviation * np.sqrt(TRADING_DAYS))
        if downside_deviation > 0 else 0
    )

    historical_var = np.percentile(returns, 5)

    historical_cvar = (
        returns[returns <= historical_var].mean()
        if (returns <= historical_var).any()
        else historical_var
    )

    equity = (1 + returns).cumprod()

    drawdown = equity / equity.cummax() - 1

    return {
        "status": "OK",
        "annualized_return": round(float(annual_return * 100), 2),
        "annualized_volatility": round(
            float(annual_volatility * 100), 2
        ),
        "sharpe_ratio": round(float(sharpe), 3),
        "sortino_ratio": round(float(sortino), 3),
        "historical_var_95": round(float(historical_var * 100), 2),
        "historical_cvar_95": round(float(historical_cvar * 100), 2),
        "maximum_drawdown": round(float(drawdown.min() * 100), 2)
    }


# ==========================================
# TRADE EXPECTANCY
# ==========================================

def calculate_expectancy(trade_returns):

    trades = np.asarray(trade_returns, dtype=float)
    trades = trades[np.isfinite(trades)]

    if len(trades) == 0:
        return {"status": "NO_TRADES"}

    wins = trades[trades > 0]
    losses = trades[trades < 0]

    win_probability = len(wins) / len(trades)
    loss_probability = len(losses) / len(trades)

    average_win = (
        float(wins.mean()) if len(wins) else 0.0
    )

    average_loss = (
        abs(float(losses.mean())) if len(losses) else 0.0
    )

    expectancy = (
        win_probability * average_win
        - loss_probability * average_loss
    )

    return {
        "status": "OK",
        "trade_count": len(trades),
        "win_probability": round(win_probability * 100, 2),
        "loss_probability": round(loss_probability * 100, 2),
        "average_win": round(average_win * 100, 3),
        "average_loss": round(average_loss * 100, 3),
        "expectancy": round(expectancy * 100, 3)
    }


# ==========================================
# MONTE CARLO SIMULATION
# ==========================================

def monte_carlo_simulation(
    returns,
    simulations=1000,
    periods=252
):

    returns = np.asarray(returns, dtype=float)
    returns = returns[np.isfinite(returns)]

    if len(returns) < 30:
        return {"status": "INSUFFICIENT_DATA"}

    if simulations < 1 or periods < 1:
        return {"status": "INVALID_PARAMETERS"}

    if np.any(returns <= -1):
        return {"status": "INVALID_RETURNS"}

    rng = np.random.default_rng(42)

    paths = np.empty((simulations, periods))

    for i in range(simulations):

        sampled_returns = rng.choice(
            returns,
            size=periods,
            replace=True
        )

        paths[i] = np.cumprod(1 + sampled_returns)

    final_values = paths[:, -1]

    return {
        "status": "OK",
        "simulations": simulations,
        "periods": periods,
        "probability_of_profit": round(
            float(np.mean(final_values > 1) * 100), 2
        ),
        "median_final_value": round(
            float(np.median(final_values)), 4
        ),
        "worst_5_percent": round(
            float(np.percentile(final_values, 5)), 4
        ),
        "best_5_percent": round(
            float(np.percentile(final_values, 95)), 4
        )
    }


# ==========================================
# COMPLETE QUANTITATIVE REPORT
# ==========================================

def generate_quantitative_report(prices):

    returns = calculate_returns(prices)

    if len(returns) < 30:
        return {"status": "INSUFFICIENT_DATA"}

    return {
        "status": "OK",
        "statistics": calculate_statistics(returns),
        "risk": calculate_risk(returns),
        "monte_carlo": monte_carlo_simulation(returns)
    }
