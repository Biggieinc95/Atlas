
import pandas as pd

from atlas.universe import get_all_symbols
from atlas.engine import get_market_data


# ==========================================
# ATLAS MARKET DATA COLLECTOR
# ==========================================

DEFAULT_DAYS = 120
DEFAULT_BATCH_SIZE = 5


def collect_market_data(
    symbols=None,
    days=DEFAULT_DAYS,
    batch_size=DEFAULT_BATCH_SIZE,
    progress_callback=None
):

    if symbols is None:
        symbols = get_all_symbols()

    symbols = sorted(set(
        symbol.upper().strip()
        for symbol in symbols
        if symbol and symbol.strip()
    ))

    results = []

    total = len(symbols)

    if total == 0:
        return pd.DataFrame()

    if batch_size < 1:
        raise ValueError("Batch size must be positive.")

    # Process stocks in smaller groups
    for batch_start in range(0, total, batch_size):

        batch = symbols[
            batch_start:batch_start + batch_size
        ]

        for symbol in batch:

            try:

                data = get_market_data(
                    symbol,
                    days=days
                )

                if data is None or data.empty:

                    results.append({
                        "symbol": symbol,
                        "status": "NO_DATA",
                        "records": 0,
                        "latest_date": None,
                        "error": None
                    })

                else:

                    results.append({
                        "symbol": symbol,
                        "status": "SUCCESS",
                        "records": len(data),
                        "latest_date": str(data.index[-1]),
                        "error": None
                    })

            except Exception as error:

                results.append({
                    "symbol": symbol,
                    "status": "ERROR",
                    "records": 0,
                    "latest_date": None,
                    "error": str(error)
                })

            # Optional dashboard progress update
            if progress_callback is not None:

                progress_callback(
                    len(results),
                    total,
                    symbol
                )

    return pd.DataFrame(results)


# ==========================================
# COLLECTION SUMMARY
# ==========================================

def get_collection_summary(results):

    if results is None or results.empty:

        return {
            "total": 0,
            "successful": 0,
            "failed": 0,
            "records": 0
        }

    return {
        "total": len(results),

        "successful": int(
            (results["status"] == "SUCCESS").sum()
        ),

        "failed": int(
            (results["status"] != "SUCCESS").sum()
        ),

        "records": int(
            results["records"].sum()
        )
    }
