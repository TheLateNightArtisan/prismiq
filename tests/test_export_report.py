"""Zero-dependency unittest suite for scripts/export_report.py."""

from __future__ import annotations

import base64
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import export_report  # noqa: E402

PNG_1X1_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/p9sAAAAASUVORK5CYII="
)


class ExportReportTests(unittest.TestCase):
    def test_sample_results_validates_and_is_not_ready(self) -> None:
        sample_path = REPO_ROOT / "examples" / "sample-results.json"
        data = json.loads(sample_path.read_text(encoding="utf-8"))
        self.assertEqual(export_report.validate_results(data), [])
        verdict, _ = export_report.compute_verdict(data)
        self.assertEqual(verdict, "NOT READY")

    def test_cross_reference_validation_catches_dangling_links(self) -> None:
        bad = {
            "target": {"name": "X"},
            "test_cases": [
                {
                    "id": "TC-001",
                    "status": "FAIL",
                    "severity": "High",
                    "failure_class": "APPLICATION",
                    "defect_id": "DEF-999",
                }
            ],
            "defects": [
                {
                    "id": "DEF-001",
                    "title": "Mismatch",
                    "severity": "High",
                    "failure_class": "APPLICATION",
                    "affected_tcs": ["TC-999"],
                }
            ],
        }
        errors = export_report.validate_results(bad)
        self.assertTrue(any("DEF-999" in e for e in errors), errors)
        self.assertTrue(any("TC-999" in e for e in errors), errors)

    def test_verdict_precedence(self) -> None:
        self.assertEqual(
            export_report.compute_verdict(
                {
                    "target": {"name": "t"},
                    "test_cases": [
                        {"id": "TC-1", "status": "BLOCKED", "failure_class": "ENVIRONMENT"}
                    ],
                    "defects": [
                        {
                            "id": "DEF-1",
                            "severity": "High",
                            "failure_class": "APPLICATION",
                        }
                    ],
                }
            )[0],
            "NOT READY",
        )
        self.assertEqual(
            export_report.compute_verdict(
                {
                    "target": {"name": "t"},
                    "test_cases": [
                        {"id": "TC-1", "status": "BLOCKED", "failure_class": "ENVIRONMENT"}
                    ],
                    "defects": [],
                }
            )[0],
            "INCOMPLETE",
        )
        self.assertEqual(
            export_report.compute_verdict(
                {
                    "target": {"name": "t"},
                    "test_cases": [
                        {
                            "id": "TC-1",
                            "status": "FAIL",
                            "severity": "Medium",
                            "failure_class": "APPLICATION",
                        }
                    ],
                    "defects": [],
                }
            )[0],
            "CONDITIONAL",
        )
        self.assertEqual(
            export_report.compute_verdict(
                {
                    "target": {"name": "t"},
                    "test_cases": [{"id": "TC-1", "status": "PASS"}],
                    "defects": [],
                }
            )[0],
            "PASSED for tested scope",
        )

    def test_csv_formula_escaping(self) -> None:
        self.assertEqual(export_report.escape_csv_cell("=SUM(A1:A2)"), "'=SUM(A1:A2)")
        self.assertEqual(export_report.escape_csv_cell("+cmd"), "'+cmd")
        self.assertEqual(export_report.escape_csv_cell("-1"), "'-1")
        self.assertEqual(export_report.escape_csv_cell("@evil"), "'@evil")
        self.assertEqual(export_report.escape_csv_cell(["TC-1", "TC-2"]), "TC-1, TC-2")
        self.assertEqual(export_report.escape_csv_cell("safe"), "safe")

    def test_compute_diff(self) -> None:
        baseline = {
            "target": {"name": "Demo", "test_date": "2026-12-20"},
            "test_cases": [
                {"id": "TC-001", "status": "PASS"},
                {"id": "TC-002", "status": "FAIL", "severity": "High", "failure_class": "APPLICATION"},
                {"id": "TC-003", "status": "PASS"},
            ],
            "defects": [
                {"id": "DEF-001", "severity": "High", "failure_class": "APPLICATION", "affected_tcs": ["TC-002"]}
            ],
        }
        current = {
            "target": {"name": "Demo", "test_date": "2026-12-30"},
            "test_cases": [
                {"id": "TC-001", "status": "PASS"},
                {"id": "TC-002", "status": "PASS"},
                {"id": "TC-003", "status": "FAIL", "severity": "Medium", "failure_class": "APPLICATION"},
                {"id": "TC-004", "status": "PASS"},
            ],
            "defects": [
                {"id": "DEF-002", "severity": "Medium", "failure_class": "APPLICATION", "affected_tcs": ["TC-003"]}
            ],
        }
        diff = export_report.compute_diff(baseline, current)
        self.assertEqual(diff["baseline_verdict"], "NOT READY")
        self.assertEqual(diff["current_verdict"], "CONDITIONAL")
        self.assertEqual(diff["fixed_defects"], ["DEF-001"])
        self.assertEqual(diff["new_defects"], ["DEF-002"])
        self.assertEqual(diff["newly_passing_tcs"], ["TC-002"])
        self.assertEqual(diff["regressed_tcs"], ["TC-003"])
        self.assertEqual(diff["new_tcs"], ["TC-004"])
        self.assertEqual(diff["unchanged_tcs"], ["TC-001"])

    def test_cli_export_with_baseline_and_embedded_png(self) -> None:
        with tempfile.TemporaryDirectory(prefix="prismiq_unit_") as tmp_str:
            tmp = Path(tmp_str)
            shots = tmp / "screenshots"
            shots.mkdir()
            (shots / "TC-041.png").write_bytes(base64.b64decode(PNG_1X1_B64))

            baseline = {
                "target": {"name": "App <v1>", "test_date": "2026-12-01"},
                "test_cases": [{"id": "TC-041", "status": "PASS"}],
                "defects": [],
            }
            current = {
                "target": {"name": "App <v2>", "test_date": "2026-12-30"},
                "test_cases": [
                    {
                        "id": "TC-041",
                        "title": "=HYPERLINK('http://x','y')",
                        "status": "FAIL",
                        "severity": "High",
                        "failure_class": "APPLICATION",
                        "defect_id": "DEF-001",
                        "evidence": "screenshots/TC-041.png",
                    }
                ],
                "defects": [
                    {
                        "id": "DEF-001",
                        "title": "@Impossible birth year",
                        "severity": "High",
                        "failure_class": "APPLICATION",
                        "affected_tcs": ["TC-041"],
                        "evidence": "screenshots/TC-041.png",
                    }
                ],
            }
            base_path = tmp / "baseline.json"
            curr_path = tmp / "results.json"
            base_path.write_text(json.dumps(baseline), encoding="utf-8")
            curr_path.write_text(json.dumps(current), encoding="utf-8")

            rc = export_report.main([str(curr_path), "--baseline", str(base_path), "--out-dir", str(tmp)])
            self.assertEqual(rc, 0)

            with (tmp / "test-cases.csv").open(encoding="utf-8", newline="") as fh:
                tc_rows = list(csv.DictReader(fh))
            self.assertTrue(tc_rows[0]["title"].startswith("'="))

            with (tmp / "defects.csv").open(encoding="utf-8", newline="") as fh:
                def_rows = list(csv.DictReader(fh))
            self.assertTrue(def_rows[0]["title"].startswith("'@"))

            html_text = (tmp / "report.html").read_text(encoding="utf-8")
            self.assertIn(f"data:image/png;base64,{PNG_1X1_B64}", html_text)
            self.assertIn("App &lt;v2&gt;", html_text)
            self.assertIn("Run Comparison vs. Baseline", html_text)
            self.assertIn("PASSED for tested scope &rarr; <strong>NOT READY</strong>", html_text)


if __name__ == "__main__":
    unittest.main()
