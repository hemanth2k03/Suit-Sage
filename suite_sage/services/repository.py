from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from suite_sage.database import connect
from suite_sage.intelligence.analytics import build_dashboard_snapshot, enrich_test_cases


class SuiteSageRepository:
    def __init__(self, db_path: Path):
        self.db_path = db_path

    def _fetch_cases(self) -> list[dict]:
        with connect(self.db_path) as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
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
                FROM test_cases
                ORDER BY component, criticality DESC, case_key
                """
            ).fetchall()
        return [self._deserialize_case(row) for row in rows]

    def _fetch_executions(self, limit: int | None = None) -> list[dict]:
        query = """
            SELECT
                executions.id,
                executions.test_case_id,
                test_cases.case_key,
                test_cases.name,
                test_cases.component,
                executions.environment,
                executions.release_tag,
                executions.result,
                executions.duration_seconds,
                executions.notes,
                executions.defect_ticket,
                executions.executed_at
            FROM executions
            INNER JOIN test_cases ON test_cases.id = executions.test_case_id
            ORDER BY executions.executed_at DESC
        """
        if limit is not None:
            query += " LIMIT ?"

        with connect(self.db_path) as connection:
            rows = connection.execute(query, (limit,) if limit is not None else ()).fetchall()

        return [dict(row) for row in rows]

    def _fetch_plans(self, limit: int = 8) -> list[dict]:
        with connect(self.db_path) as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    release_name,
                    focus_mode,
                    changed_components_json,
                    available_minutes,
                    generated_at,
                    selected_tests_json,
                    summary_json
                FROM plan_runs
                ORDER BY generated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        plans = []
        for row in rows:
            plans.append(
                {
                    "id": row["id"],
                    "release_name": row["release_name"],
                    "focus_mode": row["focus_mode"],
                    "changed_components": json.loads(row["changed_components_json"]),
                    "available_minutes": row["available_minutes"],
                    "generated_at": row["generated_at"],
                    "selected_tests": json.loads(row["selected_tests_json"]),
                    "summary": json.loads(row["summary_json"]),
                }
            )
        return plans

    @staticmethod
    def _deserialize_case(row: dict) -> dict:
        data = dict(row)
        data["tags"] = json.loads(data.pop("tags_json"))
        return data

    def list_test_cases(self) -> list[dict]:
        return enrich_test_cases(self._fetch_cases(), self._fetch_executions())

    def list_recent_executions(self, limit: int = 20) -> list[dict]:
        return self._fetch_executions(limit)

    def list_plan_runs(self, limit: int = 8) -> list[dict]:
        return self._fetch_plans(limit)

    def dashboard_snapshot(self) -> dict:
        return build_dashboard_snapshot(
            self.list_test_cases(),
            self.list_recent_executions(40),
            self.list_plan_runs(8),
        )

    def create_test_case(self, payload: dict) -> dict:
        tags = sorted({tag.strip() for tag in payload.get("tags", []) if tag.strip()})
        created_at = datetime.now(timezone.utc).isoformat()

        with connect(self.db_path) as connection:
            cursor = connection.execute(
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
                    payload["case_key"].strip().upper(),
                    payload["name"].strip(),
                    payload["component"].strip(),
                    payload["area"].strip(),
                    payload["test_type"].strip(),
                    payload["automation_level"].strip(),
                    payload["owner"].strip(),
                    int(payload["criticality"]),
                    int(payload["estimated_minutes"]),
                    json.dumps(tags),
                    created_at,
                ),
            )
            connection.commit()
            created_id = cursor.lastrowid

        return next(case for case in self.list_test_cases() if case["id"] == created_id)

    def record_execution(self, payload: dict) -> dict:
        case_key = payload["case_key"].strip().upper()

        with connect(self.db_path) as connection:
            case_row = connection.execute(
                "SELECT id FROM test_cases WHERE case_key = ?",
                (case_key,),
            ).fetchone()
            if case_row is None:
                raise ValueError(f"Unknown case key: {case_key}")

            cursor = connection.execute(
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
                    case_row["id"],
                    payload["environment"].strip(),
                    payload["release_tag"].strip(),
                    payload["result"].strip(),
                    int(payload["duration_seconds"]),
                    payload.get("notes", "").strip(),
                    payload.get("defect_ticket", "").strip(),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            execution_id = cursor.lastrowid
            connection.commit()

        execution = next(
            item for item in self.list_recent_executions(100)
            if item["id"] == execution_id
        )
        return execution

    def save_plan_run(self, plan: dict) -> dict:
        with connect(self.db_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO plan_runs (
                    release_name,
                    focus_mode,
                    changed_components_json,
                    available_minutes,
                    generated_at,
                    selected_tests_json,
                    summary_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    plan["release_name"],
                    plan["focus_mode"],
                    json.dumps(plan["changed_components"]),
                    plan["available_minutes"],
                    plan["generated_at"],
                    json.dumps(plan["selected_tests"]),
                    json.dumps(plan["summary"]),
                ),
            )
            connection.commit()
            plan_id = cursor.lastrowid

        return next(plan_run for plan_run in self.list_plan_runs(20) if plan_run["id"] == plan_id)
