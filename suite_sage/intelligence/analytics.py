from __future__ import annotations

from collections import Counter, defaultdict
from statistics import mean


def _safe_divide(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return numerator / denominator


def calculate_flakiness(results: list[str]) -> float:
    if len(results) < 2:
        return 0.0

    transitions = sum(1 for previous, current in zip(results, results[1:]) if previous != current)
    transition_rate = _safe_divide(transitions, len(results) - 1)
    failure_ratio = _safe_divide(results.count("failed"), len(results))
    balance = max(0.0, 1 - abs(failure_ratio - 0.5) * 2)
    blocked_pressure = min(_safe_divide(results.count("blocked"), len(results)) * 20, 12)
    return round(min(100.0, ((transition_rate * 0.65) + (balance * 0.35)) * 100 + blocked_pressure), 1)


def enrich_test_cases(test_cases: list[dict], executions: list[dict]) -> list[dict]:
    execution_map: dict[int, list[dict]] = defaultdict(list)
    for execution in executions:
        execution_map[execution["test_case_id"]].append(execution)

    enriched: list[dict] = []

    for case in test_cases:
        case_executions = sorted(
            execution_map.get(case["id"], []),
            key=lambda item: item["executed_at"],
            reverse=True,
        )
        results = [item["result"] for item in case_executions]
        execution_count = len(case_executions)
        pass_count = sum(1 for item in case_executions if item["result"] == "passed")
        fail_count = sum(1 for item in case_executions if item["result"] == "failed")
        blocked_count = sum(1 for item in case_executions if item["result"] == "blocked")
        fail_rate = round(_safe_divide(fail_count, execution_count), 3)
        pass_rate = round(_safe_divide(pass_count, execution_count), 3)
        flakiness_score = calculate_flakiness(results)
        recent_failure_count = sum(1 for item in case_executions[:3] if item["result"] == "failed")
        average_duration_seconds = round(
            mean(item["duration_seconds"] for item in case_executions),
            1,
        ) if case_executions else 0.0

        risk_score = min(
            100.0,
            round(
                case["criticality"] * 12
                + fail_rate * 36
                + flakiness_score * 0.34
                + recent_failure_count * 6
                + blocked_count * 2,
                1,
            ),
        )

        if risk_score >= 70:
            health_band = "watch"
        elif risk_score >= 45:
            health_band = "caution"
        else:
            health_band = "healthy"

        enriched.append(
            {
                **case,
                "execution_count": execution_count,
                "pass_count": pass_count,
                "fail_count": fail_count,
                "blocked_count": blocked_count,
                "pass_rate": pass_rate,
                "fail_rate": fail_rate,
                "flakiness_score": flakiness_score,
                "recent_failure_count": recent_failure_count,
                "last_result": case_executions[0]["result"] if case_executions else "not-run",
                "last_executed_at": case_executions[0]["executed_at"] if case_executions else None,
                "average_duration_seconds": average_duration_seconds,
                "risk_score": risk_score,
                "health_band": health_band,
            }
        )

    return sorted(enriched, key=lambda item: (-item["risk_score"], item["case_key"]))


def build_dashboard_snapshot(
    test_cases: list[dict],
    executions: list[dict],
    plans: list[dict],
) -> dict:
    latest_results = Counter(case["last_result"] for case in test_cases)
    total_minutes = sum(case["estimated_minutes"] for case in test_cases)
    total_executions = len(executions)
    failed_executions = sum(1 for execution in executions if execution["result"] == "failed")
    components: dict[str, list[dict]] = defaultdict(list)

    for case in test_cases:
        components[case["component"]].append(case)

    component_heatmap = [
        {
            "component": component,
            "case_count": len(component_cases),
            "average_risk": round(mean(case["risk_score"] for case in component_cases), 1),
            "fail_pressure": round(mean(case["fail_rate"] for case in component_cases) * 100, 1),
        }
        for component, component_cases in components.items()
    ]
    component_heatmap.sort(key=lambda item: (-item["average_risk"], item["component"]))

    flakiest_test = max(
        test_cases,
        key=lambda item: item["flakiness_score"],
        default=None,
    )

    summary = {
        "total_tests": len(test_cases),
        "component_count": len(components),
        "portfolio_minutes": total_minutes,
        "execution_count": total_executions,
        "failure_rate": round(_safe_divide(failed_executions, total_executions) * 100, 1),
        "high_risk_tests": sum(1 for case in test_cases if case["risk_score"] >= 70),
        "stable_tests": latest_results.get("passed", 0),
        "watch_tests": latest_results.get("failed", 0) + latest_results.get("blocked", 0),
        "flakiest_test": flakiest_test["name"] if flakiest_test else "None yet",
        "latest_plan": plans[0]["release_name"] if plans else "No plans generated yet",
    }

    return {
        "summary": summary,
        "component_heatmap": component_heatmap,
        "watchlist": test_cases[:5],
        "tests": test_cases,
        "executions": executions[:20],
        "plans": plans[:8],
    }
