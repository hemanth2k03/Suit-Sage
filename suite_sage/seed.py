from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from suite_sage.config import Settings
from suite_sage.database import connect


TEST_CASE_SEED = [
    {
        "case_key": "AUTH-101",
        "name": "Adaptive login with MFA recovery",
        "component": "Authentication",
        "area": "Identity",
        "test_type": "Web UI",
        "automation_level": "End-to-end",
        "owner": "QA Platform",
        "criticality": 5,
        "estimated_minutes": 8,
        "tags": ["mfa", "login", "security"],
    },
    {
        "case_key": "AUTH-205",
        "name": "Role escalation guardrails",
        "component": "Authentication",
        "area": "Authorization",
        "test_type": "API",
        "automation_level": "Integration",
        "owner": "Security QA",
        "criticality": 5,
        "estimated_minutes": 6,
        "tags": ["rbac", "permissions", "token"],
    },
    {
        "case_key": "CASE-120",
        "name": "Case creation with media attachments",
        "component": "Case Management",
        "area": "Case intake",
        "test_type": "Web UI",
        "automation_level": "End-to-end",
        "owner": "Workflow QA",
        "criticality": 5,
        "estimated_minutes": 11,
        "tags": ["media", "create", "upload"],
    },
    {
        "case_key": "CASE-240",
        "name": "Routing handoff after triage",
        "component": "Routing",
        "area": "Workflow orchestration",
        "test_type": "API",
        "automation_level": "Integration",
        "owner": "Workflow QA",
        "criticality": 4,
        "estimated_minutes": 7,
        "tags": ["triage", "routing", "handoff"],
    },
    {
        "case_key": "MEDIA-310",
        "name": "Live stream continuity during network jitter",
        "component": "Media Pipeline",
        "area": "Streaming",
        "test_type": "System",
        "automation_level": "Scenario",
        "owner": "Media QA",
        "criticality": 4,
        "estimated_minutes": 14,
        "tags": ["stream", "latency", "resilience"],
    },
    {
        "case_key": "AUDIT-410",
        "name": "Audit trail export integrity",
        "component": "Audit",
        "area": "Compliance",
        "test_type": "API",
        "automation_level": "Integration",
        "owner": "Compliance QA",
        "criticality": 4,
        "estimated_minutes": 5,
        "tags": ["audit", "export", "compliance"],
    },
    {
        "case_key": "ANL-520",
        "name": "Dashboard KPI rollup accuracy",
        "component": "Analytics",
        "area": "Reporting",
        "test_type": "Data",
        "automation_level": "Integration",
        "owner": "Insights QA",
        "criticality": 3,
        "estimated_minutes": 9,
        "tags": ["analytics", "dashboard", "aggregation"],
    },
    {
        "case_key": "SYNC-610",
        "name": "Device sync after offline recovery",
        "component": "Device Sync",
        "area": "Connectivity",
        "test_type": "System",
        "automation_level": "Scenario",
        "owner": "IoT QA",
        "criticality": 4,
        "estimated_minutes": 10,
        "tags": ["offline", "sync", "recovery"],
    },
    {
        "case_key": "NOTIFY-710",
        "name": "Pager escalation on critical event",
        "component": "Notifications",
        "area": "Escalations",
        "test_type": "API",
        "automation_level": "Integration",
        "owner": "Ops QA",
        "criticality": 4,
        "estimated_minutes": 4,
        "tags": ["alerts", "critical", "pager"],
    },
    {
        "case_key": "REPORT-810",
        "name": "Release summary PDF generation",
        "component": "Reporting",
        "area": "Exports",
        "test_type": "API",
        "automation_level": "Integration",
        "owner": "Insights QA",
        "criticality": 3,
        "estimated_minutes": 6,
        "tags": ["pdf", "report", "export"],
    },
]


def _timestamp(days_ago: int, hours_ago: int = 0) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days_ago, hours=hours_ago)).isoformat()


EXECUTION_SEED = [
    ("AUTH-101", "staging", "2026.03-rc1", "passed", 445, "", "", _timestamp(1)),
    ("AUTH-101", "staging", "2026.03-rc1", "failed", 462, "MFA fallback timed out", "SEC-132", _timestamp(3)),
    ("AUTH-101", "qa", "2026.03-smoke", "passed", 430, "", "", _timestamp(5)),
    ("AUTH-205", "staging", "2026.03-rc1", "passed", 280, "", "", _timestamp(2)),
    ("AUTH-205", "qa", "2026.03-smoke", "passed", 291, "", "", _timestamp(6)),
    ("CASE-120", "staging", "2026.03-rc1", "failed", 630, "Upload preview stalled", "CASE-88", _timestamp(1, 3)),
    ("CASE-120", "qa", "2026.03-regression", "passed", 598, "", "", _timestamp(4)),
    ("CASE-120", "qa", "2026.02-regression", "failed", 641, "Upload worker reset", "CASE-21", _timestamp(9)),
    ("CASE-240", "staging", "2026.03-rc1", "passed", 355, "", "", _timestamp(1, 5)),
    ("CASE-240", "qa", "2026.03-smoke", "passed", 370, "", "", _timestamp(4, 2)),
    ("MEDIA-310", "lab", "2026.03-media", "blocked", 720, "Lab bandwidth emulator unavailable", "", _timestamp(2, 4)),
    ("MEDIA-310", "lab", "2026.03-media", "passed", 788, "", "", _timestamp(8)),
    ("AUDIT-410", "staging", "2026.03-rc1", "passed", 244, "", "", _timestamp(1, 2)),
    ("AUDIT-410", "qa", "2026.03-smoke", "passed", 252, "", "", _timestamp(5, 1)),
    ("ANL-520", "staging", "2026.03-rc1", "failed", 540, "Aggregate mismatch in dashboard tiles", "AN-17", _timestamp(2, 6)),
    ("ANL-520", "qa", "2026.03-regression", "passed", 532, "", "", _timestamp(7)),
    ("SYNC-610", "lab", "2026.03-connectivity", "failed", 615, "Reconnected device missed one backlog sync", "IOT-42", _timestamp(1, 7)),
    ("SYNC-610", "lab", "2026.03-connectivity", "passed", 590, "", "", _timestamp(6, 4)),
    ("NOTIFY-710", "staging", "2026.03-rc1", "passed", 185, "", "", _timestamp(1, 8)),
    ("NOTIFY-710", "qa", "2026.03-smoke", "passed", 190, "", "", _timestamp(4, 5)),
    ("REPORT-810", "staging", "2026.03-rc1", "passed", 300, "", "", _timestamp(2, 1)),
    ("REPORT-810", "qa", "2026.03-regression", "passed", 312, "", "", _timestamp(8, 3)),
]


def seed_if_empty(settings: Settings) -> None:
    with connect(settings.db_path) as connection:
        existing = connection.execute("SELECT COUNT(*) AS count FROM test_cases").fetchone()["count"]
        if existing:
            return

        created_at = datetime.now(timezone.utc).isoformat()

        for case in TEST_CASE_SEED:
            connection.execute(
                """
                INSERT INTO test_cases (
                    case_key,
                    name,
                    component,
                    area,
                    test_type,
                    automation_level,
                    owner,
                    criticality,
                    estimated_minutes,
                    tags_json,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    case["case_key"],
                    case["name"],
                    case["component"],
                    case["area"],
                    case["test_type"],
                    case["automation_level"],
                    case["owner"],
                    case["criticality"],
                    case["estimated_minutes"],
                    json.dumps(case["tags"]),
                    created_at,
                ),
            )

        test_ids = {
            row["case_key"]: row["id"]
            for row in connection.execute("SELECT id, case_key FROM test_cases")
        }

        for case_key, environment, release_tag, result, duration_seconds, notes, defect_ticket, executed_at in EXECUTION_SEED:
            connection.execute(
                """
                INSERT INTO executions (
                    test_case_id,
                    environment,
                    release_tag,
                    result,
                    duration_seconds,
                    notes,
                    defect_ticket,
                    executed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    test_ids[case_key],
                    environment,
                    release_tag,
                    result,
                    duration_seconds,
                    notes,
                    defect_ticket,
                    executed_at,
                ),
            )

        connection.commit()
