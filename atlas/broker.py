import os
from alpaca.trading.client import TradingClient
from alpaca.data.historical import StockHistoricalDataClient


def get_credentials():
    api_key = os.getenv("ALPACA_API_KEY")
    secret_key = os.getenv("ALPACA_SECRET_KEY")

    if not api_key or not secret_key:
        raise ValueError("Alpaca API credentials are not configured.")

    return api_key, secret_key


def get_trading_client():
    api_key, secret_key = get_credentials()

    # Paper mode is permanently enabled.
    return TradingClient(
        api_key,
        secret_key,
        paper=True
    )


def get_data_client():
    api_key, secret_key = get_credentials()

    return StockHistoricalDataClient(
        api_key,
        secret_key
    )


def get_account_status():
    client = get_trading_client()
    account = client.get_account()

    return {
        "status": account.status,
        "cash": float(account.cash),
        "portfolio_value": float(account.portfolio_value),
        "buying_power": float(account.buying_power)
    }