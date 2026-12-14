
# ==========================================
# ATLAS STOCK UNIVERSE
# ==========================================

SECTORS = {

    "Technology": [
        "AAPL", "MSFT", "NVDA", "AMD", "AVGO",
        "ORCL", "CRM", "ADBE", "CSCO", "QCOM"
    ],

    "Healthcare": [
        "LLY", "JNJ", "ABBV", "MRK",
        "UNH", "ABT", "TMO", "ISRG"
    ],

    "Financials": [
        "JPM", "BAC", "GS", "V",
        "MA", "WFC", "MS", "BLK"
    ],

    "Consumer": [
        "AMZN", "WMT", "COST", "HD",
        "MCD", "NKE", "LOW", "PG"
    ],

    "Energy": [
        "XOM", "CVX", "COP", "SLB", "EOG"
    ],

    "Industrials": [
        "CAT", "GE", "HON", "UPS", "RTX"
    ],

    "Other": [
        "GOOGL", "META", "NFLX",
        "TSLA", "PLD", "NEE"
    ]
}


# ==========================================
# BUILD MASTER UNIVERSE
# ==========================================

def get_all_symbols():

    symbols = []

    for sector_symbols in SECTORS.values():

        symbols.extend(sector_symbols)

    return sorted(set(symbols))


# ==========================================
# SECTOR LOOKUP
# ==========================================

def get_sector(symbol):

    symbol = symbol.upper()

    for sector, symbols in SECTORS.items():

        if symbol in symbols:
            return sector

    return "UNCLASSIFIED"


# ==========================================
# SYMBOL INFORMATION
# ==========================================

def get_universe_summary():

    summary = []

    for sector, symbols in SECTORS.items():

        summary.append({
            "sector": sector,
            "stock_count": len(symbols),
            "symbols": symbols
        })

    return summary


# ==========================================
# UNIVERSE STATISTICS
# ==========================================

def get_universe_statistics():

    all_symbols = get_all_symbols()

    return {
        "total_stocks": len(all_symbols),
        "sector_count": len(SECTORS),
        "sector_distribution": {
            sector: len(symbols)
            for sector, symbols in SECTORS.items()
        }
    }
