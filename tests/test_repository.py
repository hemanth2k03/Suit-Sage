from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from suite_sage.config import Settings
from suite_sage.database import initialize_database
from suite_sage.services.repository import SuiteSageRepository


class RepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        root = Path(self.temp_dir.name)
        (root / "data").mkdir(parents=True, exist_ok=True)
        self.settings = Settings(
            root_dir=root,
            data_dir=root / "data",
            db_path=root / "data" / "suite_sage.db",
            host="127.0.0.1",
            port=8765,
        )
        schema_source = Path(__file__).resolve().parents[1] / "suite_sage" / "schema.sql"
        (root / "suite_sage").mkdir(parents=True, exist_ok=True)
        (root / "suite_sage" / "schema.sql").write_text(schema_source.read_text(encoding="utf-8"), encoding="utf-8")
        initialize_database(self.settings)
        self.repository = SuiteSageRepository(self.settings.db_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_create_test_case_and_record_execution_updates_dashboard(self) -> None:
        created = self.repository.create_test_case(
            {
                "case_key": "API-100",
                "name": "Release gate health probe",
                "component": "Release Gateway",
                "area": "Health",
                "test_type": "API",
                "automation_level": "Integration",
                "owner": "Platform QA",
                "criticality": 4,
                "estimated_minutes": 5,
                "tags": ["health", "gate"],
            }
        )

        self.assertEqual(created["case_key"], "API-100")
        self.assertEqual(created["execution_count"], 0)

        execution = self.repository.record_execution(
            {
                "case_key": "API-100",
                "environment": "staging",
                "release_tag": "2026.03-smoke",
                "result": "passed",
                "duration_seconds": 180,
                "notes": "Healthy response under load",
                "defect_ticket": "",
            }
        )

        self.assertEqual(execution["case_key"], "API-100")
        dashboard = self.repository.dashboard_snapshot()
        self.assertEqual(dashboard["summary"]["total_tests"], 1)
        self.assertEqual(dashboard["summary"]["execution_count"], 1)
        self.assertEqual(dashboard["tests"][0]["last_result"], "passed")


if __name__ == "__main__":
    unittest.main()
