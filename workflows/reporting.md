# Triage, Deduplication & Reporting Workflow

Load this workflow during Phases 6 and 7 to triage failures, deduplicate defects, produce `qa_report/report.md`, and optionally export structured CSV/HTML outputs.

## 1. Failure Triage Classification
Classify **every** non-passing test case (`FAIL` or `BLOCKED`) into exactly one `failure_class`:
- **`APPLICATION`**: Reproducible bug, missing validation, broken UI/a11y/copy, crash, or security-hygiene defect in the target app/API/code.
- **`AUTOMATION`**: Flaky selector, script error, or automation harness limitation (not proven to be an app bug).
- **`ENVIRONMENT`**: Network outage, staging server down, missing device/emulator/browser, or third-party sandbox unavailable.
- **`PRECONDITION`**: Missing test account, seed data, role permissions, or written approval required for write/destructive actions.

Only `APPLICATION` failures count as product defects when evaluating severity-based release blockers.

## 2. Root-Cause Deduplication
Never pad the report by counting the same underlying bug multiple times across viewports or flows:
1. Group failed `TC-ID`s that share the same root cause (e.g., missing `min`/`max` validation on birth year failing on desktop, mobile, and API) into **one** defect: `DEF-001`, `DEF-002`, ...
2. In each defect card (`templates/bug-report.md`), list **all** affected `TC-ID`s.
3. In the Detailed Test Cases table, keep every individual `TC-ID` row and point its `Defect ID` / `Evidence` column back to the shared `DEF-XXX`.

## 3. Generate Markdown Report
Write `qa_report/report.md` from `templates/report.md`, including:
- Target metadata, environment, auth coverage, limitations (e.g., `NOT RUN` browsers/devices), and exact verdict from `SKILL.md`'s Release Verdict Rules.
- Executive Summary with deduplicated issue counts by severity.
- Deduplicated Defect Register (`DEF-001`, ...) referencing affected `TC-ID`s.
- Detailed Test Cases table with `Steps`, `Polarity/Validity`, `Viewport`, `Failure Class`, `Status`, `Severity`, and `Evidence`.
- Vibe-Code, UI, Responsive, Copy & Accessibility notes.
- Defensive Hygiene Checklist (`PASS` / `FAIL` / `WARN` / `N/A`).
- Prioritized Fixes & Next Steps.

Use `templates/bug-report.md` for standalone defect cards (or inline under Section 3).

## 4. `qa_report/results.json` Schema
Write `qa_report/results.json` when using structured tracking or the optional exporter:

```json
{
  "target": {
    "name": "Example App",
    "type": "Web App",
    "version": "https://staging.example.test · main@abc1234",
    "environment": "staging",
    "browser_or_device": "Chromium 131 (1440x900, 820x1180, 390x844)",
    "test_date": "2026-12-30",
    "auth_coverage": "Pre-login: Complete · Post-login: Complete",
    "limitations": "Firefox and WebKit NOT RUN."
  },
  "test_cases": [
    {
      "id": "TC-041",
      "phase": "Post-login",
      "area": "Edge Cases",
      "title": "Birth year semantic boundary check",
      "polarity": "Semantic-Impossible",
      "viewport": "1440x900",
      "steps": "Enter birth year 1 in profile form and click Save",
      "expected": "Inline validation error rejects year < 1900; API returns 400",
      "observed": "Form saved birth year 1 with HTTP 200 and no error",
      "status": "FAIL",
      "severity": "High",
      "failure_class": "APPLICATION",
      "defect_id": "DEF-001",
      "evidence": "screenshots/TC-041_desktop_birthyear.png"
    }
  ],
  "defects": [
    {
      "id": "DEF-001",
      "title": "Profile birth year accepts format-valid impossible values (e.g., 1)",
      "severity": "High",
      "failure_class": "APPLICATION",
      "category": "Validation / Form Fragility",
      "affected_tcs": ["TC-041", "TC-122"],
      "root_cause": "Both client and API check numeric type only without realistic min/max year bounds.",
      "repro_steps": "Open Profile -> set Birth Year to 1 -> click Save -> reload page.",
      "expected": "Rejected on client and server with clear range validation error.",
      "observed": "Accepted and persisted as year 1.",
      "evidence": "screenshots/TC-041_desktop_birthyear.png, src/routes/profile.ts:44",
      "recommended_fix": "Enforce realistic year bounds (e.g., 1900..currentYear) on both client and server."
    }
  ],
  "hygiene_checklist": [
    { "check": "HTTPS enforced & no mixed content", "status": "PASS", "notes": "301 redirect to HTTPS" }
  ]
}
```

Valid enum values:
- `status`: `PASS`, `FAIL`, `BLOCKED`, `NOT RUN`, `SKIPPED`
- `severity`: `Critical`, `High`, `Medium`, `Low`, `Info`, `NONE` (or `""` for passing/skipped cases)
- `failure_class`: `APPLICATION`, `AUTOMATION`, `ENVIRONMENT`, `PRECONDITION`, `""` (required when `status` is `FAIL` or `BLOCKED`)
- `polarity`: `Positive`, `Negative`, `Boundary`, `Semantic-Impossible`, `N/A`

## 5. Optional Export (`scripts/export_report.py`)
> **Note:** Python is **not** required to use `prismiq`. `qa_report/report.md` is always the primary deliverable.

If Python 3.10+ is available and you want CSV/HTML deliverables (zero external dependencies, stdlib only):

```bash
python3 scripts/export_report.py qa_report/results.json --out-dir qa_report

# Optional: compare against a previous run to report new/fixed defects and regressions
python3 scripts/export_report.py qa_report/results.json --baseline prev_report/results.json --out-dir qa_report
```

Outputs generated under `--out-dir`:
- `test-cases.csv` (CSV formula-injection escaped)
- `defects.csv` (CSV formula-injection escaped)
- `report.html` (standalone single-file HTML report with base64-embedded screenshots, plus baseline diff table when `--baseline` is provided)

The exporter also validates cross-references (`tc.defect_id` exists in `defects`, `defect.affected_tcs` exist in `test_cases`).
