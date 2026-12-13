
import sqlite3
from pathlib import Path

import pandas as pd


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "atlas_data.db"
)


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def initialize_database():

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS price_history (

                symbol TEXT NOT NULL,
                date TEXT NOT NULL,

                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume REAL,

                PRIMARY KEY (symbol, date)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_price_symbol
            ON price_history(symbol)
        """)

        connection.commit()


# ==========================================
# SAVE HISTORICAL PRICE DATA
# ==========================================

def save_price_history(symbol, data):

    if data is None or data.empty:
        return 0

    frame = data.copy()

    frame.columns = [
        str(column).lower()
        for column in frame.columns
    ]

    required = [
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    for column in required:
        if column not in frame.columns:
            frame[column] = None

    frame = frame.reset_index()

    date_column = frame.columns[0]

    frame["date"] = pd.to_datetime(
        frame[date_column]
    ).dt.strftime("%Y-%m-%d")

    frame["symbol"] = symbol.upper()

    records = []

    for _, row in frame.iterrows():

        records.append((
            row["symbol"],
            row["date"],
            row["open"],
            row["high"],
            row["low"],
            row["close"],
            row["volume"]
        ))

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:

        connection.executemany("""
            INSERT OR REPLACE INTO price_history
            (
                symbol,
                date,
                open,
                high,
                low,
                close,
                volume
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, records)

        connection.commit()

print(f"ATLAS DATABASE: Saved {len(records)} records for {symbol}")
return len(records)


# ==========================================
# LOAD HISTORICAL PRICE DATA
# ==========================================

def load_price_history(symbol):

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:

        data = pd.read_sql_query(
            """
            SELECT *
            FROM price_history
            WHERE symbol = ?
            ORDER BY date ASC
            """,
            connection,
            params=(symbol.upper(),)
        )

    if not data.empty:

        data["date"] = pd.to_datetime(data["date"])

        data = data.set_index("date")

    return data


# ==========================================
# DATABASE SUMMARY
# ==========================================

def get_database_summary():

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:

        summary = pd.read_sql_query(
            """
            SELECT
                symbol,
                COUNT(*) AS records,
                MIN(date) AS first_date,
                MAX(date) AS latest_date

            FROM price_history

            GROUP BY symbol

            ORDER BY symbol
            """,
            connection
        )

    return summary
