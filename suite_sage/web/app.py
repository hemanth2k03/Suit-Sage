from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from suite_sage.config import Settings
from suite_sage.intelligence.planner import generate_release_plan
from suite_sage.services.repository import SuiteSageRepository
from suite_sage.web.templates import render_index


def run_server(settings: Settings) -> None:
    repository = SuiteSageRepository(settings.db_path)
    handler = create_request_handler(settings, repository)
    server = ThreadingHTTPServer((settings.host, settings.port), handler)

    print(f"SuiteSage running at http://{settings.host}:{settings.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down SuiteSage.")
    finally:
        server.server_close()


def create_request_handler(settings: Settings, repository: SuiteSageRepository):
    class SuiteSageHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/":
                self._send_html(render_index())
                return

            if path == "/health":
                self._send_json({"status": "ok"})
                return

            if path == "/api/dashboard":
                self._send_json(repository.dashboard_snapshot())
                return

            if path == "/api/tests":
                self._send_json(repository.list_test_cases())
                return

            if path == "/api/executions":
                self._send_json(repository.list_recent_executions(25))
                return

            if path == "/api/plans":
                self._send_json(repository.list_plan_runs(10))
                return

            if path.startswith("/static/"):
                self._serve_static(path)
                return

            self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            try:
                payload = self._read_json_body()

                if path == "/api/tests":
                    validated = validate_test_case_payload(payload)
                    created = repository.create_test_case(validated)
                    self._send_json(created, status=HTTPStatus.CREATED)
                    return

                if path == "/api/executions":
                    validated = validate_execution_payload(payload)
                    recorded = repository.record_execution(validated)
                    self._send_json(recorded, status=HTTPStatus.CREATED)
                    return

                if path == "/api/plans/generate":
                    validated = validate_plan_payload(payload)
                    plan = generate_release_plan(
                        repository.list_test_cases(),
                        validated["release_name"],
                        validated["changed_components"],
                        validated["available_minutes"],
                        validated["focus_mode"],
                    )
                    stored = repository.save_plan_run(plan)
                    self._send_json(stored, status=HTTPStatus.CREATED)
                    return

                self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            except ValueError as error:
                self._send_json({"error": str(error)}, status=HTTPStatus.BAD_REQUEST)
            except json.JSONDecodeError:
                self._send_json({"error": "Request body must be valid JSON"}, status=HTTPStatus.BAD_REQUEST)

        def _serve_static(self, request_path: str) -> None:
            static_root = settings.static_dir.resolve()
            relative = request_path.removeprefix("/static/")
            target = (static_root / relative).resolve()

            if not str(target).startswith(str(static_root)) or not target.exists():
                self._send_json({"error": "Static file not found"}, status=HTTPStatus.NOT_FOUND)
                return

            content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            body = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json_body(self) -> dict:
            content_length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(content_length).decode("utf-8")
            return json.loads(raw_body or "{}")

        def _send_html(self, body: str, status: HTTPStatus = HTTPStatus.OK) -> None:
            encoded = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def _send_json(self, payload: dict | list, status: HTTPStatus = HTTPStatus.OK) -> None:
            encoded = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def log_message(self, format: str, *args) -> None:
            return

    return SuiteSageHandler


def validate_test_case_payload(payload: dict) -> dict:
    required_fields = [
        "case_key",
        "name",
        "component",
        "area",
        "test_type",
        "automation_level",
        "owner",
        "criticality",
        "estimated_minutes",
    ]
    for field in required_fields:
        if str(payload.get(field, "")).strip() == "":
            raise ValueError(f"{field} is required")

    criticality = int(payload["criticality"])
    estimated_minutes = int(payload["estimated_minutes"])

    if criticality < 1 or criticality > 5:
        raise ValueError("criticality must be between 1 and 5")
    if estimated_minutes <= 0:
        raise ValueError("estimated_minutes must be greater than 0")

    tags = payload.get("tags", [])
    if isinstance(tags, str):
        tags = [item.strip() for item in tags.split(",")]

    return {
        **payload,
        "criticality": criticality,
        "estimated_minutes": estimated_minutes,
        "tags": tags,
    }


def validate_execution_payload(payload: dict) -> dict:
    required_fields = ["case_key", "environment", "release_tag", "result", "duration_seconds"]
    for field in required_fields:
        if str(payload.get(field, "")).strip() == "":
            raise ValueError(f"{field} is required")

    result = payload["result"].strip().lower()
    if result not in {"passed", "failed", "blocked"}:
        raise ValueError("result must be passed, failed, or blocked")

    duration_seconds = int(payload["duration_seconds"])
    if duration_seconds <= 0:
        raise ValueError("duration_seconds must be greater than 0")

    return {
        **payload,
        "result": result,
        "duration_seconds": duration_seconds,
    }


def validate_plan_payload(payload: dict) -> dict:
    release_name = str(payload.get("release_name", "")).strip()
    changed_components = payload.get("changed_components", [])
    if isinstance(changed_components, str):
        changed_components = [item.strip() for item in changed_components.split(",")]

    clean_components = [item for item in changed_components if item]
    if not clean_components:
        raise ValueError("At least one changed component is required")

    available_minutes = int(payload.get("available_minutes", 0))
    if available_minutes <= 0:
        raise ValueError("available_minutes must be greater than 0")

    focus_mode = str(payload.get("focus_mode", "balanced")).strip().lower()

    return {
        "release_name": release_name or "Unnamed release",
        "changed_components": clean_components,
        "available_minutes": available_minutes,
        "focus_mode": focus_mode,
    }
