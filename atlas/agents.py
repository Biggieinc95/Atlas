class MarketScanner:
    name = "Market Scanner"

    def analyze(self, symbol, data):
        if data is None or data.empty:
            return {"agent": self.name, "signal": "NO_DATA"}

        return {
            "agent": self.name,
            "symbol": symbol,
            "signal": "DATA_RECEIVED",
            "observations": len(data)
        }


class ResearchAgent:
    name = "Research Agent"

    def analyze(self, symbol):
        return {
            "agent": self.name,
            "symbol": symbol,
            "status": "RESEARCH_PENDING"
        }


class TechnicalAgent:
    name = "Technical Analysis Agent"

    def analyze(self, indicators):
        if not indicators:
            return {"agent": self.name, "signal": "NO_DATA"}

        return {
            "agent": self.name,
            "indicators": indicators
        }


class StrategyAgent:
    name = "Strategy Agent"

    def decide(self, indicators):
        if not indicators:
            return "HOLD"

        if (
            indicators.get("sma20", 0)
            > indicators.get("sma50", 0)
            and 45 <= indicators.get("rsi", 0) <= 68
        ):
            return "BUY_CANDIDATE"

        if (
            indicators.get("sma20", 0)
            < indicators.get("sma50", 0)
            or indicators.get("rsi", 0) > 75
        ):
            return "EXIT_CANDIDATE"

        return "HOLD"


class RiskAgent:
    name = "Risk Management Agent"

    def approve(self, signal, order_value, max_order_value):
        if signal != "BUY_CANDIDATE":
            return False

        if order_value <= 0:
            return False

        if order_value > max_order_value:
            return False

        return True


class ExecutionAgent:
    name = "Execution Agent"

    def status(self):
        return "DISABLED"


class PortfolioAgent:
    name = "Portfolio Manager"

    def summarize(self, account):
        return {
            "portfolio_value": account.get("portfolio_value", 0),
            "cash": account.get("cash", 0)
        }