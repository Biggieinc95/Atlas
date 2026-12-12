import streamlit as st
import pandas as pd

from atlas.config import WATCHLIST
from atlas.broker import get_account_status
from atlas.engine import analyze_symbol
from atlas.agents import StrategyAgent

st.set_page_config(
    page_title="A.T.L.A.S.",
    page_icon="📈",
    layout="wide"
)

st.title("📈 A.T.L.A.S.")
st.subheader("Autonomous Trading & Learning Analysis System")

st.warning("PAPER TRADING DEVELOPMENT — ORDER EXECUTION DISABLED")

strategy = StrategyAgent()

# Account information
st.header("Account Overview")

if st.button("Connect to Alpaca"):
    try:
        account = get_account_status()

        col1, col2, col3 = st.columns(3)

        col1.metric("Account Status", account["status"])
        col2.metric("Cash", f"${account['cash']:,.2f}")
        col3.metric(
            "Portfolio Value",
            f"${account['portfolio_value']:,.2f}"
        )

    except Exception as error:
        st.error(f"Connection error: {error}")

st.divider()

# Market scanner
st.header("Market Scanner")

if st.button("Run Market Scan"):
    results = []

    with st.spinner("Analyzing markets..."):
        for symbol in WATCHLIST:
            try:
                analysis = analyze_symbol(symbol)

                indicators = analysis.get("indicators", {})
                
if indicators and indicators.get("price") is not None:
    st.write(f"Price: ${indicators['price']}")
    st.write(f"SMA 20: {indicators['sma20']}")
    st.write(f"SMA 50: {indicators['sma50']}")
    st.write(f"RSI: {indicators['rsi']}")

elif indicators and indicators.get("data_status") == "INSUFFICIENT":
    st.warning(
        f"Only {indicators['records_received']} market-data records received. "
        "At least 50 are needed."
    )

else:
    st.warning("No usable market data received.")  

                else:
                    results.append({
                        "Symbol": symbol,
                        "Signal": "INSUFFICIENT DATA"
                    })

            except Exception as error:
                results.append({
                    "Symbol": symbol,
                    "Signal": f"ERROR: {error}"
                })

    st.session_state["scan_results"] = results

if "scan_results" in st.session_state:
    st.dataframe(
        pd.DataFrame(st.session_state["scan_results"]),
        use_container_width=True
    )

st.divider()

# Agent network
st.header("Agent Network")

agents = [
    "Market Scanner",
    "Research Agent",
    "Technical Analysis Agent",
    "Strategy Agent",
    "Risk Management Agent",
    "Execution Agent",
    "Portfolio Manager"
]

for agent in agents:
    st.write(f"🟢 {agent}")

st.divider()

st.header("Safety Controls")

st.write("Trading mode: PAPER")
st.write("Live trading: DISABLED")
st.write("Order execution: DISABLED")

st.caption(
    "A.T.L.A.S. is experimental software. "
    "Signals are educational and do not guarantee profitability."
)