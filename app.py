import streamlit as st
import pandas as pd

from atlas.config import APP_NAME, WATCHLIST
from atlas.broker import get_account_status
from atlas.engine import analyze_symbol


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📈",
    layout="wide"
)

st.title("A.T.L.A.S.")
st.subheader("Autonomous Trading & Learning Analysis System")

st.warning(
    "PAPER TRADING ONLY — Automated order execution is disabled."
)


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("A.T.L.A.S. Controls")
st.sidebar.write("System Mode: PAPER")
st.sidebar.write("Execution: DISABLED")
st.sidebar.write("Market Data: Alpaca")


# ==========================================
# ALPACA CONNECTION
# ==========================================

st.header("Alpaca Account")

if st.button("Connect to Alpaca"):

    try:
        account = get_account_status()

        st.success("Successfully connected to Alpaca Paper Trading.")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Account Status",
            account["status"]
        )

        col2.metric(
            "Cash",
            f"${account['cash']:,.2f}"
        )

        col3.metric(
            "Portfolio Value",
            f"${account['portfolio_value']:,.2f}"
        )

    except Exception as e:
        st.error(f"Connection Error: {e}")


# ==========================================
# MARKET SCANNER
# ==========================================

st.divider()
st.header("Market Scanner")

st.write("Current Watchlist")

st.write(", ".join(WATCHLIST))


if st.button("Run Market Scan", type="primary"):

    results = []

    with st.spinner("Scanning market data..."):

        for symbol in WATCHLIST:

            try:

                result = analyze_symbol(symbol)

                indicators = result.get("indicators", {})

                status = indicators.get(
                    "data_status",
                    "UNKNOWN"
                )

                if status == "OK":

                    price = indicators.get("price")
                    sma20 = indicators.get("sma20")
                    sma50 = indicators.get("sma50")
                    rsi = indicators.get("rsi")

                    if sma20 > sma50 and rsi < 70:
                        signal = "BULLISH"

                    elif sma20 < sma50 and rsi > 30:
                        signal = "BEARISH"

                    else:
                        signal = "NEUTRAL"

                    results.append({
                        "Symbol": symbol,
                        "Price": price,
                        "SMA 20": sma20,
                        "SMA 50": sma50,
                        "RSI": rsi,
                        "Signal": signal,
                        "Records": indicators.get(
                            "records_received", 0
                        ),
                        "Details": "Analysis complete"
                    })

                elif status == "INSUFFICIENT":

                    results.append({
                        "Symbol": symbol,
                        "Price": "N/A",
                        "SMA 20": "N/A",
                        "SMA 50": "N/A",
                        "RSI": "N/A",
                        "Signal": "INSUFFICIENT DATA",
                        "Records": indicators.get(
                            "records_received", 0
                        ),
                        "Details": "Fewer than 50 records"
                    })

                elif status == "NO_DATA":

                    results.append({
                        "Symbol": symbol,
                        "Price": "N/A",
                        "SMA 20": "N/A",
                        "SMA 50": "N/A",
                        "RSI": "N/A",
                        "Signal": "NO DATA",
                        "Records": 0,
                        "Details": "No market data returned"
                    })

                elif status == "ERROR":

                    results.append({
                        "Symbol": symbol,
                        "Price": "N/A",
                        "SMA 20": "N/A",
                        "SMA 50": "N/A",
                        "RSI": "N/A",
                        "Signal": "ERROR",
                        "Records": 0,
                        "Details": indicators.get(
                            "error", "Unknown error"
                        )
                    })

                else:

                    results.append({
                        "Symbol": symbol,
                        "Price": "N/A",
                        "SMA 20": "N/A",
                        "SMA 50": "N/A",
                        "RSI": "N/A",
                        "Signal": status,
                        "Records": 0,
                        "Details": str(indicators)
                    })

            except Exception as e:

                results.append({
                    "Symbol": symbol,
                    "Price": "N/A",
                    "SMA 20": "N/A",
                    "SMA 50": "N/A",
                    "RSI": "N/A",
                    "Signal": "ERROR",
                    "Records": 0,
                    "Details": str(e)
                })

    if results:

        st.subheader("Market Scan Results")

        st.dataframe(
            pd.DataFrame(results),
            width="stretch",
            hide_index=True
        )

        st.subheader("Market Data Diagnostics")

        for item in results:

            if item["Signal"] in [
                "ERROR",
                "NO DATA",
                "INSUFFICIENT DATA"
            ]:

                st.error(
                    f"{item['Symbol']}: "
                    f"{item['Signal']} — "
                    f"{item['Details']}"
                )

            else:

                st.success(
                    f"{item['Symbol']}: "
                    f"{item['Signal']} — "
                    f"{item['Records']} records"
                )


# ==========================================
# AGENT NETWORK
# ==========================================

st.divider()
st.header("Agent Network")

agents = [
    "Market Scanner",
    "Research Agent",
    "Technical Analysis Agent",
    "Strategy Agent",
    "Risk Management Agent",
    "Execution Agent",
    "Portfolio Agent"
]

for agent in agents:
    st.write(f"🟢 {agent} — Initialized")


# ==========================================
# EXECUTION SAFETY
# ==========================================

st.divider()

st.header("Execution Safety")

st.error(
    "Automated order execution is disabled. "
    "A.T.L.A.S. is currently operating in analysis-only mode."
)

st.caption(
    "No live orders or paper orders are placed by this dashboard."
)


# ==========================================
# HISTORICAL DATABASE DIAGNOSTICS
# ==========================================

import sqlite3
from pathlib import Path

from atlas.database import (
    DB_PATH,
    initialize_database,
    get_database_summary,
    load_price_history
)

st.divider()
st.header("ATLAS Historical Database Diagnostics")

st.write("Database file location:")
st.code(str(DB_PATH))

st.write("Database file exists:")
st.write(DB_PATH.exists())

if DB_PATH.exists():
    st.write("Database file size:")
    st.write(f"{DB_PATH.stat().st_size:,} bytes")

if st.button("Inspect Historical Database"):

    try:
        initialize_database()

        with sqlite3.connect(DB_PATH) as connection:

            count = connection.execute(
                "SELECT COUNT(*) FROM price_history"
            ).fetchone()[0]

            symbols = connection.execute(
                "SELECT DISTINCT symbol FROM price_history"
            ).fetchall()

        st.metric("Total Stored Records", count)

        st.write("Stored Symbols:")
        st.write([item[0] for item in symbols])

        summary = get_database_summary()

        if summary.empty:
            st.warning("SQLite reports zero historical records.")

        else:
            st.success("Historical records found!")

            st.dataframe(
                summary,
                use_container_width=True,
                hide_index=True
            )

            selected_symbol = st.selectbox(
                "Select a stock",
                summary["symbol"].tolist()
            )

            history = load_price_history(selected_symbol)

            st.dataframe(
                history,
                use_container_width=True
            )

    except Exception as error:
        st.exception(error)


# ==========================================
# ATLAS BACKTESTING DASHBOARD
# ==========================================

from atlas.backtesting import run_backtest

st.divider()
st.header("ATLAS Strategy Backtesting")

st.write(
    "Test the moving-average strategy against "
    "historical market data. Simulation only."
)

if st.button("Run Backtests on All Stocks"):

    symbols = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]

    results = []

    with st.spinner("Running historical simulations..."):

        for symbol in symbols:

            result = run_backtest(symbol)

            results.append(result)

    successful = [
        result for result in results
        if result.get("status") == "OK"
    ]

    if successful:

        st.success(
            f"Completed {len(successful)} of "
            f"{len(symbols)} backtests."
        )

        results_df = pd.DataFrame(successful)

        st.dataframe(
            results_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Strategy vs Buy-and-Hold")

        chart_df = results_df.set_index("symbol")[
            ["strategy_return", "buy_hold_return"]
        ]

        st.bar_chart(chart_df)

    else:

        st.warning(
            "No backtests completed. Check historical data."
        )

    failed = [
        result for result in results
        if result.get("status") != "OK"
    ]

    if failed:

        st.subheader("Stocks Requiring Attention")

        st.dataframe(
            pd.DataFrame(failed),
            use_container_width=True,
            hide_index=True
        )

# ==========================================
# ATLAS QUANTITATIVE RESEARCH DASHBOARD
# ==========================================

from atlas.strategy_research import research_all_symbols

st.divider()

st.header("ATLAS Quantitative Research Center")

st.write(
    "Compare RSI, MACD, and Combined strategies "
    "using historical market data and quantitative risk analysis."
)

if st.button("Run Quantitative Research"):

    symbols = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]

    with st.spinner("Running quantitative analysis..."):

        research_results = research_all_symbols(symbols)

    if research_results.empty:

        st.warning("No research results were generated.")

    else:

        successful = research_results[
            research_results["strategy"] != "ERROR"
        ].copy()

        failed = research_results[
            research_results["strategy"] == "ERROR"
        ]

        if not successful.empty:

            st.success(
                f"Research completed: {len(successful)} strategy tests."
            )

            st.subheader("Strategy Performance")

            display_columns = [
                "symbol",
                "strategy",
                "strategy_return",
                "buy_hold_return",
                "max_drawdown",
                "completed_trades",
                "win_rate"
            ]

            st.dataframe(
                successful[display_columns],
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Strategy Return Comparison")

            chart_data = successful.pivot(
                index="symbol",
                columns="strategy",
                values="strategy_return"
            )

            st.bar_chart(chart_data)

            st.subheader("Risk Comparison")

            risk_data = successful.pivot(
                index="symbol",
                columns="strategy",
                values="max_drawdown"
            )

            st.bar_chart(risk_data)

            st.subheader("Detailed Quantitative Report")

            selected_symbol = st.selectbox(
                "Choose a stock",
                sorted(successful["symbol"].unique()),
                key="quant_symbol"
            )

            selected_strategy = st.selectbox(
                "Choose a strategy",
                ["RSI", "MACD", "COMBINED"],
                key="quant_strategy"
            )

            selected = successful[
                (successful["symbol"] == selected_symbol)
                & (successful["strategy"] == selected_strategy)
            ]

            if not selected.empty:

                report = selected.iloc[0]

                st.write("Statistical Analysis")
                st.json(report["statistics"])

                st.write("Risk Analysis")
                st.json(report["risk"])

                st.write("Trade Expectancy")
                st.json(report["expectancy"])

                st.write("Monte Carlo Simulation")
                st.json(report["monte_carlo"])

        if not failed.empty:

            st.subheader("Research Errors")
            st.dataframe(failed, use_container_width=True)


# ==========================================
# ATLAS OUT-OF-SAMPLE VALIDATION DASHBOARD
# ==========================================

from atlas.validation import (
    generate_validation_report
)

st.divider()

st.header("ATLAS Strategy Validation")

st.write(
    "Test RSI, MACD, and Combined strategies "
    "using a 70/30 training and testing split, "
    "plus walk-forward validation."
)

if st.button("Run Strategy Validation"):

    symbols = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]

    strategies = ["RSI", "MACD", "COMBINED"]

    from atlas.database import load_price_history

    validation_results = []

    with st.spinner("Running out-of-sample validation..."):

        for symbol in symbols:

            history = load_price_history(symbol)

            for strategy in strategies:

                if history is None or history.empty:

                    continue

                report = generate_validation_report(
                    history,
                    strategy
                )

                if report["status"] == "OK":

                    validation = report["validation"]
                    out_sample = validation["out_of_sample"]
                    benchmark = validation["buy_hold"]
                    walk = report["walk_forward"]

                    validation_results.append({
                        "Symbol": symbol,
                        "Strategy": strategy,
                        "Test Return (%)": out_sample["total_return"],
                        "Buy & Hold (%)": benchmark["total_return"],
                        "Max Drawdown (%)": out_sample["maximum_drawdown"],
                        "Sharpe": out_sample["sharpe_ratio"],
                        "Consistency (%)": (
                            walk.get("consistency_percentage")
                            if walk.get("status") == "OK"
                            else None
                        ),
                        "P-Value": validation["p_value"],
                        "Significant": validation[
                            "statistically_significant_5pct"
                        ]
                    })

    if validation_results:

        import pandas as pd

        results_df = pd.DataFrame(validation_results)

        st.success(
            f"Completed {len(results_df)} validation tests."
        )

        st.subheader("Out-of-Sample Results")

        st.dataframe(
            results_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Testing Returns")

        st.bar_chart(
            results_df.pivot(
                index="Symbol",
                columns="Strategy",
                values="Test Return (%)"
            )
        )

        st.subheader("Walk-Forward Consistency")

        st.bar_chart(
            results_df.pivot(
                index="Symbol",
                columns="Strategy",
                values="Consistency (%)"
            )
        )

        st.caption(
            "These are historical simulations, not forecasts. "
            "Statistical significance does not establish future profitability."
        )

    else:

        st.warning(
            "No validation results were generated. "
            "Check historical data and error logs."
        )

# ==========================================
# ATLAS AUTONOMOUS STRATEGY INTELLIGENCE
# ==========================================

from atlas.strategy_intelligence import (
    evaluate_candidates,
    select_best_candidates,
    generate_intelligence_summary
)

from atlas.validation import generate_validation_report
from atlas.database import load_price_history

st.divider()

st.header("ATLAS Strategy Intelligence")

st.write(
    "ATLAS independently evaluates strategy candidates "
    "using out-of-sample returns, drawdown, consistency, "
    "and risk-adjusted performance."
)

if st.button("Run ATLAS Intelligence Engine"):

    symbols = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]
    strategies = ["RSI", "MACD", "COMBINED"]

    reports = []

    with st.spinner("ATLAS is evaluating strategy candidates..."):

        for symbol in symbols:

            history = load_price_history(symbol)

            if history is None or history.empty:
                continue

            for strategy in strategies:

                try:

                    report = generate_validation_report(
                        history,
                        strategy
                    )

                    report["symbol"] = symbol

                    reports.append(report)

                except Exception as error:

                    reports.append({
                        "status": "ERROR",
                        "symbol": symbol,
                        "strategy": strategy,
                        "error": str(error)
                    })

        results = evaluate_candidates(reports)

    if results.empty:

        st.warning("No strategy candidates were evaluated.")

    else:

        summary = generate_intelligence_summary(results)

        st.success(
            f"Evaluation complete: "
            f"{summary['candidates_evaluated']} candidates."
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Approved", summary["approved"])
        col2.metric("Watch", summary["watch"])
        col3.metric("Rejected", summary["rejected"])

        st.subheader("ATLAS Decisions")

        st.dataframe(
            results,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Strategy Score Comparison")

        st.bar_chart(
            results.set_index(
                results["symbol"] + " - " + results["strategy"]
            )["score"]
        )

        approved = select_best_candidates(results)

        st.subheader("Approved for Paper Testing")

        if approved.empty:

            st.info(
                "ATLAS found no strategies that currently meet "
                "its approval criteria. No strategy was selected."
            )

        else:

            st.dataframe(
                approved,
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            "Research decisions only. Approval does not authorize "
            "orders. Paper and live execution remain disabled."
        )

# ==========================================
# ATLAS MARKET REGIME DASHBOARD
# ==========================================

from atlas.regime_detection import (
    detect_market_regime,
    analyze_market
)

from atlas.database import load_price_history

st.divider()

st.header("ATLAS Market Regime Intelligence")

st.write(
    "ATLAS identifies market trends and volatility "
    "to understand the conditions in which strategies operate."
)

if st.button("Analyze Market Regimes"):

    symbols = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]

    market_data = {}

    with st.spinner("Analyzing market conditions..."):

        for symbol in symbols:

            market_data[symbol] = load_price_history(symbol)

        market_report = analyze_market(market_data)

    if market_report["status"] != "OK":

        st.warning("Insufficient market data.")

    else:

        st.subheader("Overall Market Conditions")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Overall Trend",
            market_report["overall_trend"]
        )

        col2.metric(
            "Bullish",
            market_report["bullish_symbols"]
        )

        col3.metric(
            "Bearish",
            market_report["bearish_symbols"]
        )

        col4.metric(
            "Sideways",
            market_report["sideways_symbols"]
        )

        regime_rows = []

        for symbol, report in market_report["symbols"].items():

            if report["status"] == "OK":

                regime_rows.append({
                    "Symbol": symbol,
                    "Regime": report["regime"],
                    "Trend": report["trend"],
                    "Volatility": report["volatility"],
                    "20-Day Return (%)": report["return_20d"],
                    "Price": report["price"],
                    "SMA 20": report["sma20"],
                    "SMA 50": report["sma50"]
                })

        regime_df = pd.DataFrame(regime_rows)

        st.subheader("Individual Stock Regimes")

        st.dataframe(
            regime_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Market Trend Distribution")

        st.bar_chart(
            pd.DataFrame({
                "Stocks": [
                    market_report["bullish_symbols"],
                    market_report["bearish_symbols"],
                    market_report["sideways_symbols"]
                ]
            }, index=["Bullish", "Bearish", "Sideways"])
        )

        st.caption(
            "Regimes are historical classifications, not predictions "
            "or trading instructions."
        )

# ==========================================
# ATLAS 50-STOCK MARKET DATA COLLECTION
# ==========================================

from atlas.data_collector import (
    collect_market_data,
    get_collection_summary
)

from atlas.universe import (
    get_all_symbols,
    get_universe_statistics
)

st.divider()

st.header("ATLAS Market-Wide Data Collection")

universe_stats = get_universe_statistics()

st.write(
    "ATLAS can now collect historical market data "
    "across its expanded 50-stock research universe."
)

st.metric(
    "Stocks in Research Universe",
    universe_stats["total_stocks"]
)

if st.button("Collect Historical Data — 50 Stocks"):

    progress_bar = st.progress(0)

    status_text = st.empty()

    def update_progress(completed, total, symbol):

        progress_bar.progress(
            min(completed / total, 1.0)
        )

        status_text.write(
            f"Processing {completed}/{total}: {symbol}"
        )

    with st.spinner("Collecting historical market data..."):

        results = collect_market_data(
            symbols=get_all_symbols(),
            days=120,
            batch_size=5,
            progress_callback=update_progress
        )

    summary = get_collection_summary(results)

    st.subheader("Collection Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Successful", summary["successful"])
    col2.metric("Failed", summary["failed"])
    col3.metric("Price Records", summary["records"])

    st.subheader("Individual Stock Results")

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )

    if summary["failed"] == 0:

        st.success(
            "All stocks successfully processed."
        )

    else:

        st.warning(
            "Some stocks could not be collected. "
            "Review the results table."
        )

    st.caption(
        "Historical data collection only. "
        "No trading orders are generated."
    )

# ==========================================
# ATLAS DATABASE VERIFICATION
# ==========================================

from atlas.database import get_database_summary

st.divider()

st.header("ATLAS Database Verification")

if st.button("Verify Stored Market Data"):

    database_summary = get_database_summary()

    if database_summary.empty:

        st.warning("No historical records found.")

    else:

        total_records = int(
            database_summary["records"].sum()
        )

        stocks_stored = len(database_summary)

        col1, col2 = st.columns(2)

        col1.metric("Stocks Stored", stocks_stored)

        col2.metric("Total Price Records", total_records)

        st.subheader("Stored Stock History")

        st.dataframe(
            database_summary,
            use_container_width=True,
            hide_index=True
        )

        st.success(
            "Database verification completed."
        )
