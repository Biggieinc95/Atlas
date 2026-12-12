import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="A.T.L.A.S.",
    page_icon="📈",
    layout="wide"
)

st.title("📈 A.T.L.A.S.")
st.subheader("Autonomous Trading & Learning Analysis System")

st.caption("Version 0.1 | Paper Trading Development")

st.divider()

# System status
st.header("System Status")

col1, col2, col3 = st.columns(3)

col1.metric("Trading Mode", "PAPER")
col2.metric("Live Trading", "DISABLED")
col3.metric("System", "INITIALIZING")

st.divider()

# Watchlist
st.header("Market Watchlist")

watchlist = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]

st.dataframe(
    pd.DataFrame({
        "Symbol": watchlist,
        "Status": ["Awaiting scan"] * len(watchlist)
    }),
    use_container_width=True
)

st.divider()

# AI agents
st.header("A.T.L.A.S. Agent Network")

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
    st.write("🟡 " + agent + " — Awaiting initialization")

st.divider()

st.header("Trading Safety")

st.warning(
    "Paper trading only. No real-money orders are enabled."
)

st.write("Maximum order value: $25")
st.write("Maximum daily orders: 2")

st.caption(
    "Last dashboard update: "
    + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
)