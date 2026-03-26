from __future__ import annotations

from datetime import datetime, timezone


FOCUS_PROFILES = {
    "balanced": {
        "component_match": 34,
        "criticality": 7,
        "risk_multiplier": 0.30,
        "recent_fail_bonus": 10,
        "flaky_penalty": 0.12,
        "duration_penalty": 0.70,
        "selection_mode": "density",
    },
    "speed": {
        "component_match": 26,
        "criticality": 5,
        "risk_multiplier": 0.22,
        "recent_fail_bonus": 8,
        "flaky_penalty": 0.22,
        "duration_penalty": 1.05,
        "selection_mode": "density",
    },
    "risk": {
        "component_match": 42,
        "criticality": 8,
        "risk_multiplier": 0.40,
        "recent_fail_bonus": 14,
        "flaky_penalty": 0.08,
        "duration_penalty": 0.45,
        "selection_mode": "score",
    },
}


def _normalize_components(components: list[str]) -> list[str]:
    clean = []
    seen = set()
    for component in components:
        normalized = component.strip()
        if not normalized:
            continue
        lowered = normalized.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        clean.append(normalized)
    return clean


def _touches_component(test_case: dict, changed_components: list[str]) -> bool:
    component = test_case["component"].lower()
    tags = {tag.lower() for tag in test_case["tags"]}
    changed = {item.lower() for item in changed_components}
    return component in changed or bool(tags & changed)


def _score_test_case(test_case: dict, changed_components: list[str], focus_mode: str) -> dict:
    profile = FOCUS_PROFILES[focus_mode]
    score = 0.0
    reasons: list[str] = []

    if _touches_component(test_case, changed_components):
        score += profile["component_match"]
        reasons.append(f"matches changed component {test_case['component']}")

    score += test_case["criticality"] * profile["criticality"]
    if test_case["criticality"] >= 4:
        reasons.append(f"criticality {test_case['criticality']} coverage")

    score += test_case["risk_score"] * profile["risk_multiplier"]
    if test_case["recent_failure_count"] > 0:
        score += profile["recent_fail_bonus"] * test_case["recent_failure_count"]
        reasons.append("recent failures make this regression-sensitive")

    flakiness_penalty = test_case["flakiness_score"] * profile["flaky_penalty"]
    if flakiness_penalty > 0:
        score -= flakiness_penalty
        if test_case["flakiness_score"] >= 40:
            reasons.append("flakiness reduces confidence")

    duration_penalty = test_case["estimated_minutes"] * profile["duration_penalty"]
    score -= duration_penalty

    density = round(score / max(test_case["estimated_minutes"], 1), 2)

    if not reasons:
        reasons.append("broad portfolio coverage")

    return {
        **test_case,
        "planner_score": round(score, 2),
        "score_density": density,
        "selection_reasons": reasons,
    }


def _pick_best_for_component(scored_cases: list[dict], component: str) -> dict | None:
    component_lower = component.lower()
    candidates = [
        case
        for case in scored_cases
        if case["component"].lower() == component_lower or component_lower in {tag.lower() for tag in case["tags"]}
    ]
    if not candidates:
        return None
    return max(candidates, key=lambda item: (item["planner_score"], -item["estimated_minutes"]))


def generate_release_plan(
    test_cases: list[dict],
    release_name: str,
    changed_components: list[str],
    available_minutes: int,
    focus_mode: str,
) -> dict:
    focus_mode = focus_mode if focus_mode in FOCUS_PROFILES else "balanced"
    normalized_components = _normalize_components(changed_components)
    scored_cases = [_score_test_case(case, normalized_components, focus_mode) for case in test_cases]

    selected: list[dict] = []
    selected_ids: set[int] = set()
    budget_remaining = available_minutes
    deferred_components: list[str] = []

    for component in normalized_components:
        candidate = _pick_best_for_component(scored_cases, component)
        if not candidate or candidate["id"] in selected_ids:
            continue
        if candidate["estimated_minutes"] <= budget_remaining:
            selected.append(candidate)
            selected_ids.add(candidate["id"])
            budget_remaining -= candidate["estimated_minutes"]
        else:
            deferred_components.append(component)

    if focus_mode == "risk":
        remainder = sorted(scored_cases, key=lambda item: (-item["planner_score"], item["estimated_minutes"]))
    else:
        remainder = sorted(scored_cases, key=lambda item: (-item["score_density"], -item["planner_score"]))

    for candidate in remainder:
        if candidate["id"] in selected_ids:
            continue
        if candidate["estimated_minutes"] <= budget_remaining:
            selected.append(candidate)
            selected_ids.add(candidate["id"])
            budget_remaining -= candidate["estimated_minutes"]

    total_minutes = sum(item["estimated_minutes"] for item in selected)
    covered_components = sorted({item["component"] for item in selected})
    uncovered_components = [
        component
        for component in normalized_components
        if component.lower() not in {covered.lower() for covered in covered_components}
    ]

    if available_minutes <= 20:
        suite_label = "Precision Smoke"
    elif available_minutes <= 45:
        suite_label = "Targeted Regression"
    else:
        suite_label = "Confidence Sweep"

    if focus_mode == "speed":
        guidance = "Optimized for fast confidence with strong score-per-minute coverage."
    elif focus_mode == "risk":
        guidance = "Optimized to attack the highest-risk surfaces first."
    else:
        guidance = "Balanced between risk coverage and efficient runtime."

    confidence_score = max(
        0,
        round(
            100
            - len(uncovered_components) * 12
            - sum(item["flakiness_score"] for item in selected[:3]) * 0.08
            - len(deferred_components) * 4,
            1,
        ),
    )

    generated_at = datetime.now(timezone.utc).isoformat()

    return {
        "release_name": release_name.strip() or "Unnamed release",
        "focus_mode": focus_mode,
        "changed_components": normalized_components,
        "available_minutes": available_minutes,
        "generated_at": generated_at,
        "selected_tests": [
            {
                "case_key": item["case_key"],
                "name": item["name"],
                "component": item["component"],
                "estimated_minutes": item["estimated_minutes"],
                "planner_score": item["planner_score"],
                "risk_score": item["risk_score"],
                "health_band": item["health_band"],
                "selection_reasons": item["selection_reasons"],
            }
            for item in selected
        ],
        "summary": {
            "suite_label": suite_label,
            "guidance": guidance,
            "selected_count": len(selected),
            "total_minutes": total_minutes,
            "budget_remaining": budget_remaining,
            "confidence_score": confidence_score,
            "covered_components": covered_components,
            "uncovered_components": uncovered_components,
            "deferred_components": deferred_components,
        },
    }
