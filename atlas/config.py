import os

APP_NAME = "A.T.L.A.S."

# Trading mode
PAPER_TRADING = True
ENABLE_PAPER_ORDERS = (
    os.getenv("ENABLE_PAPER_ORDERS", "false").lower() == "true"
)

# Risk limits
MAX_ORDER_NOTIONAL_USD = float(
    os.getenv("MAX_ORDER_NOTIONAL_USD", "25")
)

MAX_DAILY_ORDERS = int(
    os.getenv("MAX_DAILY_ORDERS", "2")
)

# Market watchlist
WATCHLIST = [
    symbol.strip()
    for symbol in os.getenv(
        "WATCHLIST",
        "SPY,QQQ,AAPL,MSFT,NVDA"
    ).split(",")
    if symbol.strip()
]

# Safety checks
if not PAPER_TRADING:
    raise RuntimeError("Live trading is not supported.")

if MAX_ORDER_NOTIONAL_USD <= 0:
    raise ValueError("Order limit must be positive.")

if MAX_DAILY_ORDERS < 0:
    raise ValueError("Daily order limit cannot be negative.")