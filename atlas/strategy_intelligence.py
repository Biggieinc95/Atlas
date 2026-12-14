
import pandas as pd
import numpy as np


# ==========================================
# ATLAS STRATEGY INTELLIGENCE ENGINE
# ==========================================

MIN_TEST_OBSERVATIONS = 30
MIN_CONSISTENCY = 60.0
MAX_DRAWDOWN = 20.0


def score_strategy(report):

    if report is None or report.get("status") != "OK":
        return {
            "decision": "REJECT",
            "score": 0,
            "reason": "Validation failed."
        }

    validation = report["validation"]

    performance = validation["out_of_sample"]
    benchmark = validation["buy_hold"]

    walk = report["walk_forward"]

    if walk.get("status") != "OK":
        return {
            "decision": "WATCH",
            "score": 0,
            "reason": "Insufficient walk-forward evidence."
        }

    observations = performance["observations"]

    strategy_return = performance["total_return"]
    drawdown = abs(performance["maximum_drawdown"])
    sharpe = performance["sharpe_ratio"]

    consistency = walk["consistency_percentage"]

    p_value = validation["p_value"]

    benchmark_return = benchmark["total_return"]

    # Insufficient data
    if observations < MIN_TEST_OBSERVATIONS:
        return {
            "decision": "WATCH",
            "score": 0,
            "reason": "Not enough testing observations."
        }

    # Risk limits
    if drawdown > MAX_DRAWDOWN:
        return {
            "decision": "REJECT",
            "score": 0,
            "reason": "Maximum drawdown exceeded."
        }

    # Score individual components
    return_score = np.clip(
        50 + strategy_return * 2,
        0,
        100
    )

    risk_score = np.clip(
        100 - drawdown * 3,
        0,
        100
    )

    consistency_score = np.clip(
        consistency,
        0,
        100
    )

    sharpe_score = np.clip(
        (sharpe + 1) * 33.33,
        0,
        100
    )

    benchmark_score = (
        100 if strategy_return > benchmark_return else 0
    )

    # Weighted total score
    total_score = (
        return_score * 0.25
        + risk_score * 0.25
        + consistency_score * 0.25
        + sharpe_score * 0.15
        + benchmark_score * 0.10
    )

    total_score = round(float(total_score), 2)

    # Independent decision
    if (
        total_score >= 75
        and strategy_return > 0
        and consistency >= MIN_CONSISTENCY
        and p_value < 0.05
    ):
        decision = "APPROVE_FOR_PAPER_TESTING"
        reason = "Strong research score and preliminary statistical evidence."

    elif total_score >= 50:
        decision = "WATCH"
        reason = "Promising, but additional evidence is needed."

    else:
        decision = "REJECT"
        reason = "Insufficient risk-adjusted performance."

    return {
        "decision": decision,
        "score": total_score,
        "strategy_return": strategy_return,
        "benchmark_return": benchmark_return,
        "maximum_drawdown": drawdown,
        "sharpe_ratio": sharpe,
        "consistency": consistency,
        "p_value": p_value,
        "reason": reason
    }


# ==========================================
# MULTI-STRATEGY EVALUATION
# ==========================================

def evaluate_candidates(reports):

    decisions = []

    for report in reports:

        try:

            result = score_strategy(report)

            decisions.append({
                "symbol": report.get("symbol", "UNKNOWN"),
                "strategy": report.get("strategy", "UNKNOWN"),
                **result
            })

        except Exception as error:

            decisions.append({
                "symbol": report.get("symbol", "UNKNOWN"),
                "strategy": report.get("strategy", "UNKNOWN"),
                "decision": "ERROR",
                "score": 0,
                "reason": str(error)
            })

    results = pd.DataFrame(decisions)

    if results.empty:
        return results

    results = results.sort_values(
        by="score",
        ascending=False
    ).reset_index(drop=True)

    return results


# ==========================================
# BEST CANDIDATE SELECTION
# ==========================================

def select_best_candidates(results):

    if results is None or results.empty:
        return pd.DataFrame()

    approved = results[
        results["decision"] == "APPROVE_FOR_PAPER_TESTING"
    ].copy()

    if approved.empty:
        return approved

    return approved.sort_values(
        by="score",
        ascending=False
    ).reset_index(drop=True)


# ==========================================
# INTELLIGENCE SUMMARY
# ==========================================

def generate_intelligence_summary(results):

    if results is None or results.empty:
        return {
            "status": "NO_RESULTS",
            "message": "No strategy candidates were evaluated."
        }

    return {
        "status": "OK",
        "candidates_evaluated": len(results),
        "approved": int(
            (results["decision"] == "APPROVE_FOR_PAPER_TESTING").sum()
        ),
        "watch": int(
            (results["decision"] == "WATCH").sum()
        ),
        "rejected": int(
            (results["decision"] == "REJECT").sum()
        ),
        "errors": int(
            (results["decision"] == "ERROR").sum()
        ),
        "best_candidate": (
            results.iloc[0]["strategy"]
            if not results.empty else None
        )
    }
