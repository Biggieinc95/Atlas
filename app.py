import streamlit as st
import pandas as pd

from atlas.config import APP_NAME, WATCHLIST
from atlas.broker import get_account_status
from atlas.engine import analyze_symbol


st.set_page_config(
    page_title=APP_NAME,
    page_icon="📈",
    layout="wide"
)

st.title("A.T.L.A.S.")
st.caption("Autonomous Trading & Learning Analysis System")

st.warning("PAPER TRADING ONLY — No live orders are enabled.")

st.sidebar.header("System Controls")
st.sidebar.write("Trading Mode: PAPER")
st.sidebar.write("Order Execution: DISABLED")

# ACCOUNT CONNECTION

st.header("Alpaca Connection")

if st.button("Connect to Alpaca"):
    try:
        account = get_account_status()

        st.success("Connected to Alpaca Paper Trading")

        col1, col2, col3 = st.columns(3)

        col1.metric("Account Status", account["status"])
        col2.metric("Cash", f"${account['cash']:,.2f}")
        col3.metric(
            "Portfolio Value",
            f"${account['portfolio_value']:,.2f}"
        )

    except Exception as e:
        st.error(f"Connection failed: {e}")


# MARKET SCANNER

st.divider()
st.header("Market Scanner")

st.write("Watchlist:", ", ".join(WATCHLIST))

if st.button("Run Market Scan", type="primary"):

    results = []

    with st.spinner("Analyzing market data..."):

        for symbol in WATCHLIST:

            try:
                result = analyze_symbol(symbol)

                indicators = result.get("indicators", {})

                if indicators and indicators.get("price") is not None:

                    results.append({
                        "Symbol": symbol,
                        "Price": indicators["price"],
                        "SMA 20": indicators["sma20"],
                        "SMA 50": indicators["sma50"],
                        "RSI": indicators["rsi"],
                        "Signal": "ANALYZED",
                        "Details": "Data received"
                    })

                elif indicators.get("data_status") == "INSUFFICIENT":

                    results.append({
                        "Symbol": symbol,
                        "Price": "N/A",
                        "SMA 20": "N/A",
                        "SMA 50": "N/A",
                        "RSI": "N/A",
                        "Signal": "INSUFFICIENT DATA",
                        "Details": (
                            f"Records received: "
                            f"{indicators.get('records_received', 0)}"
                        )
                    })

                else:

                    results.append({
                        "Symbol": symbol,
                        "Price": "N/A",
                        "SMA 20": "N/A",
                        "SMA 50": "N/A",
                        "RSI": "N/A",
                        "Signal": result.get("signal", "NO DATA"),
                        "Details": "No usable market data"
                    })

            except Exception as e:

                results.append({
                    "Symbol": symbol,
                    "Price": "N/A",
                    "SMA 20": "N/A",
                    "SMA 50": "N/A",
                    "RSI": "N/A",
                    "Signal": "ERROR",
                    "Details": str(e)
                })

    if results:
        st.subheader("Market Scan Results")

        st.dataframe(
            pd.DataFrame(results),
            width="stretch",
            hide_index=True
        )

        st.subheader("Diagnostics")

        for result in results:
            if result["Signal"] != "ANALYZED":
                st.warning(
                    f"{result['Symbol']}: {result['Signal']} — "
                    f"{result['Details']}"
                )


# AGENT NETWORK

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


# SAFETY

st.divider()
st.header("Execution Safety")

st.error(
    "Automated order execution is disabled. "
    "A.T.L.A.S. currently operates in analysis mode only."
)