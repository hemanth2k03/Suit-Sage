from __future__ import annotations

import unittest

from suite_sage.intelligence.planner import generate_release_plan


class PlannerTests(unittest.TestCase):
    def test_generate_release_plan_prioritizes_changed_components_within_budget(self) -> None:
        test_cases = [
            {
                "id": 1,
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
                "risk_score": 82.0,
                "fail_rate": 0.33,
                "pass_rate": 0.67,
                "flakiness_score": 28.0,
                "recent_failure_count": 1,
                "health_band": "watch",
                "last_result": "failed",
            },
            {
                "id": 2,
                "case_key": "CASE-240",
                "name": "Routing handoff after triage",
                "component": "Routing",
                "area": "Workflow orchestration",
                "test_type": "API",
                "automation_level": "Integration",
                "owner": "Workflow QA",
                "criticality": 4,
                "estimated_minutes": 7,
                "tags": ["routing", "triage"],
                "risk_score": 58.0,
                "fail_rate": 0.10,
                "pass_rate": 0.90,
                "flakiness_score": 8.0,
                "recent_failure_count": 0,
                "health_band": "healthy",
                "last_result": "passed",
            },
            {
                "id": 3,
                "case_key": "REPORT-810",
                "name": "Release summary PDF generation",
                "component": "Reporting",
                "area": "Exports",
                "test_type": "API",
                "automation_level": "Integration",
                "owner": "Insights QA",
                "criticality": 3,
                "estimated_minutes": 6,
                "tags": ["report", "export"],
                "risk_score": 34.0,
                "fail_rate": 0.00,
                "pass_rate": 1.00,
                "flakiness_score": 0.0,
                "recent_failure_count": 0,
                "health_band": "healthy",
                "last_result": "passed",
            },
        ]

        plan = generate_release_plan(
            test_cases=test_cases,
            release_name="RC confidence sweep",
            changed_components=["Authentication", "Routing"],
            available_minutes=15,
            focus_mode="risk",
        )

        selected_keys = [item["case_key"] for item in plan["selected_tests"]]
        self.assertIn("AUTH-101", selected_keys)
        self.assertIn("CASE-240", selected_keys)
        self.assertLessEqual(plan["summary"]["total_minutes"], 15)
        self.assertEqual(plan["summary"]["uncovered_components"], [])


if __name__ == "__main__":
    unittest.main()
