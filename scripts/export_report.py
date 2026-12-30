#!/usr/bin/env python3
"""Optional zero-dependency exporter for prismiq QA reports.

Requires Python 3.10+ (standard library only). Validates qa_report/results.json,
computes the exact release verdict, escapes CSV formula injection, and writes:
  - test-cases.csv
  - defects.csv
  - report.html (standalone single-file report with base64-embedded screenshots)
"""

from __future__ import annotations

import argparse
import base64
import csv
import html
import json
import mimetypes
import re
import sys
from pathlib import Path
from typing import Any

VALID_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT RUN", "SKIPPED"}
VALID_SEVERITIES = {"Critical", "High", "Medium", "Low", "Info", "NONE", ""}
VALID_FAILURE_CLASSES = {"APPLICATION", "AUTOMATION", "ENVIRONMENT", "PRECONDITION", ""}
VALID_POLARITIES = {"Positive", "Negative", "Boundary", "Semantic-Impossible", "N/A", ""}

SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "Info": 4, "NONE": 5, "": 6}
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
IMAGE_REF_RE = re.compile(r"([A-Za-z0-9_./-]+\.(?:png|jpg|jpeg|webp|gif))", re.IGNORECASE)


def escape_csv_cell(value: Any) -> str:
    """Neutralize spreadsheet formula injection and normalize lists/None."""
    if value is None:
        text = ""
    elif isinstance(value, (list, tuple)):
        text = ", ".join(str(item) for item in value)
    else:
        text = str(value)
    if text.startswith(FORMULA_PREFIXES):
        return "'" + text
    return text


def validate_results(data: Any) -> list[str]:
    """Return a list of schema/enum validation error messages."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Root JSON value must be an object."]

    target = data.get("target")
    if not isinstance(target, dict) or not str(target.get("name", "")).strip():
        errors.append("`target` must be an object with a non-empty `name`.")

    test_cases = data.get("test_cases")
    if not isinstance(test_cases, list):
        errors.append("`test_cases` must be a list.")
        test_cases = []

    seen_tc_ids: set[str] = set()
    for idx, tc in enumerate(test_cases):
        loc = f"test_cases[{idx}]"
        if not isinstance(tc, dict):
            errors.append(f"{loc} must be an object.")
            continue
        tc_id = str(tc.get("id", "")).strip()
        if not tc_id:
            errors.append(f"{loc}.id must be a non-empty string.")
        elif tc_id in seen_tc_ids:
            errors.append(f"Duplicate test case id: {tc_id}")
        else:
            seen_tc_ids.add(tc_id)

        status = str(tc.get("status", "")).strip()
        if status not in VALID_STATUSES:
            errors.append(f"{loc}.status {status!r} must be one of {sorted(VALID_STATUSES)}.")

        severity = str(tc.get("severity", "") or "").strip()
        if severity not in VALID_SEVERITIES:
            errors.append(f"{loc}.severity {severity!r} must be one of {sorted(VALID_SEVERITIES)}.")

        failure_class = str(tc.get("failure_class", "") or "").strip()
        if failure_class not in VALID_FAILURE_CLASSES:
            errors.append(
                f"{loc}.failure_class {failure_class!r} must be one of {sorted(VALID_FAILURE_CLASSES)}."
            )
        if status in {"FAIL", "BLOCKED"} and not failure_class:
            errors.append(f"{loc}.failure_class is required when status is {status!r}.")

        polarity = str(tc.get("polarity", "") or "").strip()
        if polarity not in VALID_POLARITIES:
            errors.append(f"{loc}.polarity {polarity!r} must be one of {sorted(VALID_POLARITIES)}.")

    defects = data.get("defects")
    if not isinstance(defects, list):
        errors.append("`defects` must be a list.")
        defects = []

    seen_def_ids: set[str] = set()
    for idx, defect in enumerate(defects):
        loc = f"defects[{idx}]"
        if not isinstance(defect, dict):
            errors.append(f"{loc} must be an object.")
            continue
        def_id = str(defect.get("id", "")).strip()
        if not def_id:
            errors.append(f"{loc}.id must be a non-empty string.")
        elif def_id in seen_def_ids:
            errors.append(f"Duplicate defect id: {def_id}")
        else:
            seen_def_ids.add(def_id)

        severity = str(defect.get("severity", "") or "").strip()
        if severity not in VALID_SEVERITIES - {"", "NONE"}:
            errors.append(f"{loc}.severity {severity!r} must be Critical/High/Medium/Low/Info.")

        failure_class = str(defect.get("failure_class", "") or "").strip()
        if failure_class not in VALID_FAILURE_CLASSES - {""}:
            errors.append(
                f"{loc}.failure_class {failure_class!r} must be APPLICATION/AUTOMATION/ENVIRONMENT/PRECONDITION."
            )

        affected = defect.get("affected_tcs", [])
        if not isinstance(affected, list):
            errors.append(f"{loc}.affected_tcs must be a list.")

    checklist = data.get("hygiene_checklist")
    if checklist is not None and not isinstance(checklist, list):
        errors.append("`hygiene_checklist` must be a list when provided.")

    # Cross-reference validation between test_cases and defects
    for idx, tc in enumerate(test_cases):
        if not isinstance(tc, dict):
            continue
        ref_def = str(tc.get("defect_id", "") or "").strip()
        if ref_def and ref_def not in seen_def_ids:
            errors.append(
                f"test_cases[{idx}].defect_id {ref_def!r} does not exist in `defects`."
            )

    for idx, defect in enumerate(defects):
        if not isinstance(defect, dict):
            continue
        affected = defect.get("affected_tcs", [])
        if not isinstance(affected, list):
            continue
        for tc_ref in affected:
            tc_ref_str = str(tc_ref).strip()
            if tc_ref_str and tc_ref_str not in seen_tc_ids:
                errors.append(
                    f"defects[{idx}].affected_tcs entry {tc_ref_str!r} does not exist in `test_cases`."
                )

    return errors


def compute_verdict(data: dict[str, Any]) -> tuple[str, str]:
    """Compute exact release verdict and short rationale per SKILL.md rules."""
    test_cases: list[dict[str, Any]] = data.get("test_cases", [])
    defects: list[dict[str, Any]] = data.get("defects", [])

    has_crit_high_app = any(
        d.get("failure_class") == "APPLICATION" and d.get("severity") in {"Critical", "High"}
        for d in defects
    ) or any(
        tc.get("status") == "FAIL"
        and tc.get("failure_class") == "APPLICATION"
        and tc.get("severity") in {"Critical", "High"}
        for tc in test_cases
    )
    if has_crit_high_app:
        return "NOT READY", "One or more Critical/High APPLICATION defects exist."

    incomplete_count = sum(1 for tc in test_cases if tc.get("status") in {"BLOCKED", "NOT RUN"})
    if incomplete_count:
        return "INCOMPLETE", f"{incomplete_count} test case(s) are BLOCKED or NOT RUN."

    has_medium_app = any(
        d.get("failure_class") == "APPLICATION" and d.get("severity") == "Medium"
        for d in defects
    ) or any(
        tc.get("status") == "FAIL"
        and tc.get("failure_class") == "APPLICATION"
        and tc.get("severity") == "Medium"
        for tc in test_cases
    )
    has_non_app_fail = any(
        tc.get("status") == "FAIL"
        and tc.get("failure_class") in {"AUTOMATION", "ENVIRONMENT", "PRECONDITION"}
        for tc in test_cases
    ) or any(
        d.get("failure_class") in {"AUTOMATION", "ENVIRONMENT", "PRECONDITION"}
        for d in defects
    )
    if has_medium_app or has_non_app_fail:
        return (
            "CONDITIONAL",
            "No Critical/High APPLICATION defects or incomplete cases, but Medium APPLICATION or non-application failures remain.",
        )

    return (
        "PASSED for tested scope",
        "No Critical/High/Medium APPLICATION defects, no BLOCKED/NOT RUN cases, and no unresolved non-application failures.",
    )


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: escape_csv_cell(row.get(k, "")) for k in fieldnames})


def resolve_safe_image(base_dir: Path, raw_ref: str) -> Path | None:
    """Resolve an image path strictly within base_dir (prevents path traversal)."""
    base_resolved = base_dir.resolve()
    candidate = (base_resolved / raw_ref).resolve()
    try:
        candidate.relative_to(base_resolved)
    except ValueError:
        return None
    if candidate.is_file():
        return candidate
    return None


def embed_images_html(evidence_text: str, base_dir: Path) -> str:
    """Return HTML img tags for any local image paths found in evidence_text."""
    tags: list[str] = []
    seen: set[str] = set()
    for match in IMAGE_REF_RE.findall(evidence_text or ""):
        if match in seen:
            continue
        seen.add(match)
        img_path = resolve_safe_image(base_dir, match)
        if img_path is None:
            continue
        mime, _ = mimetypes.guess_type(img_path.name)
        mime = mime or "image/png"
        b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
        alt = html.escape(match)
        tags.append(
            f'<figure class="evidence-fig">'
            f'<img src="data:{mime};base64,{b64}" alt="{alt}" />'
            f"<figcaption>{alt}</figcaption></figure>"
        )
    return "".join(tags)


def verdict_badge_color(verdict: str) -> str:
    return {
        "NOT READY": "#EF4444",
        "INCOMPLETE": "#F59E0B",
        "CONDITIONAL": "#6366F1",
        "PASSED for tested scope": "#10B981",
    }.get(verdict, "#22D3EE")


def compute_diff(baseline: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    """Compare a previous results.json baseline against the current run."""
    base_defects = {str(d.get("id", "")) for d in baseline.get("defects", []) if d.get("id")}
    curr_defects = {str(d.get("id", "")) for d in current.get("defects", []) if d.get("id")}

    base_tcs = {
        str(tc.get("id", "")): str(tc.get("status", ""))
        for tc in baseline.get("test_cases", [])
        if tc.get("id")
    }
    curr_tcs = {
        str(tc.get("id", "")): str(tc.get("status", ""))
        for tc in current.get("test_cases", [])
        if tc.get("id")
    }

    regressed_tcs: list[str] = []
    newly_passing_tcs: list[str] = []
    unchanged_tcs: list[str] = []
    new_tcs: list[str] = []
    for tc_id, curr_status in sorted(curr_tcs.items()):
        if tc_id not in base_tcs:
            new_tcs.append(tc_id)
            continue
        prev_status = base_tcs[tc_id]
        if prev_status == "PASS" and curr_status == "FAIL":
            regressed_tcs.append(tc_id)
        elif prev_status in {"FAIL", "BLOCKED", "NOT RUN"} and curr_status == "PASS":
            newly_passing_tcs.append(tc_id)
        elif prev_status == curr_status:
            unchanged_tcs.append(tc_id)

    removed_tcs = sorted(tc_id for tc_id in base_tcs if tc_id not in curr_tcs)
    base_verdict, _ = compute_verdict(baseline)
    curr_verdict, _ = compute_verdict(current)

    return {
        "baseline_name": str(baseline.get("target", {}).get("name", "Baseline")),
        "baseline_date": str(baseline.get("target", {}).get("test_date", "")),
        "baseline_verdict": base_verdict,
        "current_verdict": curr_verdict,
        "new_defects": sorted(curr_defects - base_defects),
        "fixed_defects": sorted(base_defects - curr_defects),
        "regressed_tcs": regressed_tcs,
        "newly_passing_tcs": newly_passing_tcs,
        "new_tcs": new_tcs,
        "removed_tcs": removed_tcs,
        "unchanged_tcs": unchanged_tcs,
    }


def render_html(
    data: dict[str, Any],
    base_dir: Path,
    verdict: str,
    rationale: str,
    diff: dict[str, Any] | None = None,
) -> str:
    target = data.get("target", {})
    test_cases: list[dict[str, Any]] = data.get("test_cases", [])
    defects: list[dict[str, Any]] = sorted(
        data.get("defects", []),
        key=lambda d: (SEVERITY_ORDER.get(str(d.get("severity", "")), 9), str(d.get("id", ""))),
    )
    checklist: list[dict[str, Any]] = data.get("hygiene_checklist", []) or []

    counts = {s: 0 for s in ("PASS", "FAIL", "BLOCKED", "NOT RUN", "SKIPPED")}
    for tc in test_cases:
        status = tc.get("status", "")
        if status in counts:
            counts[status] += 1

    sev_counts = {s: 0 for s in ("Critical", "High", "Medium", "Low", "Info")}
    for d in defects:
        sev = d.get("severity", "")
        if sev in sev_counts:
            sev_counts[sev] += 1

    esc = html.escape
    badge_color = verdict_badge_color(verdict)

    defect_cards: list[str] = []
    for d in defects:
        evidence = str(d.get("evidence", ""))
        imgs = embed_images_html(evidence, base_dir)
        affected = ", ".join(str(x) for x in d.get("affected_tcs", []))
        defect_cards.append(
            f"""<article class="card">
  <div class="card-head">
    <strong>{esc(str(d.get("id", "")))} — {esc(str(d.get("title", "")))}</strong>
    <span class="pill">{esc(str(d.get("severity", "")))}</span>
    <span class="pill muted">{esc(str(d.get("failure_class", "")))}</span>
  </div>
  <p><strong>Category:</strong> {esc(str(d.get("category", "")))} · <strong>Affected TCs:</strong> {esc(affected)}</p>
  <p><strong>Root Cause:</strong> {esc(str(d.get("root_cause", "")))}</p>
  <p><strong>Repro Steps:</strong> {esc(str(d.get("repro_steps", "")))}</p>
  <p><strong>Expected:</strong> {esc(str(d.get("expected", "")))}</p>
  <p><strong>Observed:</strong> {esc(str(d.get("observed", "")))}</p>
  <p><strong>Evidence:</strong> {esc(evidence)}</p>
  <p><strong>Recommended Fix:</strong> {esc(str(d.get("recommended_fix", "")))}</p>
  {imgs}
</article>"""
        )

    tc_rows: list[str] = []
    for tc in test_cases:
        ev = str(tc.get("evidence", ""))
        imgs = embed_images_html(ev, base_dir)
        ref_parts = [p for p in [tc.get("defect_id", ""), ev] if p]
        ref_text = " · ".join(str(p) for p in ref_parts)
        tc_rows.append(
            f"""<tr>
  <td><code>{esc(str(tc.get("id", "")))}</code></td>
  <td>{esc(str(tc.get("phase", "")))}</td>
  <td>{esc(str(tc.get("area", "")))}</td>
  <td>{esc(str(tc.get("polarity", "")))}</td>
  <td>{esc(str(tc.get("viewport", "")))}</td>
  <td>{esc(str(tc.get("title", "")))}</td>
  <td>{esc(str(tc.get("steps", "")))}</td>
  <td>{esc(str(tc.get("expected", "")))}</td>
  <td>{esc(str(tc.get("observed", "")))}</td>
  <td><strong>{esc(str(tc.get("status", "")))}</strong></td>
  <td>{esc(str(tc.get("severity", "")))}</td>
  <td>{esc(str(tc.get("failure_class", "")))}</td>
  <td>{esc(ref_text)}{imgs}</td>
</tr>"""
        )

    hygiene_rows = [
        f"<tr><td>{esc(str(h.get('check', '')))}</td>"
        f"<td><strong>{esc(str(h.get('status', '')))}</strong></td>"
        f"<td>{esc(str(h.get('notes', '')))}</td></tr>"
        for h in checklist
    ]

    summary_items = [
        ("Target Type", target.get("type", "")),
        ("Version / Ref", target.get("version", "")),
        ("Environment", target.get("environment", "")),
        ("Browser / Device", target.get("browser_or_device", "")),
        ("Test Date", target.get("test_date", "")),
        ("Auth Coverage", target.get("auth_coverage", "")),
        ("Limitations", target.get("limitations", "")),
    ]
    summary_rows = "".join(
        f"<tr><th>{esc(label)}</th><td>{esc(str(val))}</td></tr>" for label, val in summary_items
    )

    defects_html = "".join(defect_cards) or "<p class='muted-text'>No defects recorded.</p>"
    hygiene_html = (
        f"<table><thead><tr><th>Check</th><th>Status</th><th>Notes</th></tr></thead>"
        f"<tbody>{''.join(hygiene_rows)}</tbody></table>"
        if hygiene_rows
        else "<p class='muted-text'>No hygiene checklist items provided.</p>"
    )

    diff_section = ""
    if diff is not None:
        def fmt_list(items: list[str]) -> str:
            return ", ".join(f"<code>{esc(x)}</code>" for x in items) if items else "None"

        diff_section = f"""
<section>
  <h2>Run Comparison vs. Baseline ({esc(diff["baseline_name"])} {esc(diff["baseline_date"])})</h2>
  <table>
    <tbody>
      <tr><th>Verdict Change</th><td>{esc(diff["baseline_verdict"])} &rarr; <strong>{esc(diff["current_verdict"])}</strong></td></tr>
      <tr><th>New Defects ({len(diff["new_defects"])})</th><td>{fmt_list(diff["new_defects"])}</td></tr>
      <tr><th>Fixed Defects ({len(diff["fixed_defects"])})</th><td>{fmt_list(diff["fixed_defects"])}</td></tr>
      <tr><th>Regressed TCs ({len(diff["regressed_tcs"])})</th><td>{fmt_list(diff["regressed_tcs"])}</td></tr>
      <tr><th>Newly Passing TCs ({len(diff["newly_passing_tcs"])})</th><td>{fmt_list(diff["newly_passing_tcs"])}</td></tr>
      <tr><th>New / Removed TCs</th><td>+{len(diff["new_tcs"])} / -{len(diff["removed_tcs"])}</td></tr>
      <tr><th>Unchanged TCs</th><td>{len(diff["unchanged_tcs"])}</td></tr>
    </tbody>
  </table>
</section>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>prismiq QA Report — {esc(str(target.get("name", "Report")))}</title>
<style>
  :root {{
    --bg: #0B0F19;
    --surface: #131929;
    --border: #25304A;
    --text: #E5E7EB;
    --muted: #9CA3AF;
    --indigo: #6366F1;
    --cyan: #22D3EE;
    --emerald: #10B981;
    --amber: #F59E0B;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 24px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.5;
  }}
  header {{
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
    gap: 16px; border-bottom: 1px solid var(--border); padding-bottom: 16px; margin-bottom: 24px;
  }}
  h1 {{ margin: 0; font-size: 1.6rem; color: #fff; }}
  h2 {{ margin: 28px 0 12px; font-size: 1.2rem; color: var(--cyan); }}
  .verdict {{
    display: inline-block; padding: 8px 14px; border-radius: 999px;
    font-weight: 700; color: #fff; background: {badge_color};
  }}
  .rationale {{ color: var(--muted); margin: 6px 0 0; font-size: 0.92rem; }}
  .kpis {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: 12px; margin: 16px 0 24px;
  }}
  .kpi {{
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px;
  }}
  .kpi .val {{ font-size: 1.4rem; font-weight: 700; color: #fff; }}
  .kpi .lbl {{ font-size: 0.8rem; color: var(--muted); text-transform: uppercase; }}
  .table-wrap {{ overflow-x: auto; }}
  table {{
    width: 100%; border-collapse: collapse; background: var(--surface);
    border: 1px solid var(--border); font-size: 0.88rem;
  }}
  th, td {{
    border: 1px solid var(--border); padding: 8px 10px; text-align: left; vertical-align: top;
  }}
  th {{ background: #182138; color: var(--cyan); }}
  .card {{
    background: var(--surface); border: 1px solid var(--border); border-left: 4px solid var(--indigo);
    border-radius: 8px; padding: 14px 16px; margin-bottom: 14px;
  }}
  .card-head {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 8px; }}
  .pill {{
    background: var(--amber); color: #0B0F19; font-size: 0.75rem; font-weight: 700;
    padding: 2px 8px; border-radius: 999px;
  }}
  .pill.muted {{ background: #25304A; color: var(--text); }}
  .muted-text {{ color: var(--muted); }}
  .evidence-fig {{ margin: 8px 0 0; }}
  .evidence-fig img {{
    max-width: 280px; max-height: 200px; border: 1px solid var(--border);
    border-radius: 6px; display: block; background: #000;
  }}
  .evidence-fig figcaption {{ font-size: 0.75rem; color: var(--muted); margin-top: 4px; }}
  code {{ color: var(--cyan); }}
</style>
</head>
<body>
<header>
  <div>
    <h1>prismiq QA &amp; Hygiene Report — {esc(str(target.get("name", "Target")))}</h1>
    <p class="rationale">{esc(rationale)}</p>
  </div>
  <div class="verdict">{esc(verdict)}</div>
</header>

<section>
  <h2>1. Test Summary</h2>
  <table><tbody>{summary_rows}</tbody></table>
  <div class="kpis">
    <div class="kpi"><div class="val" style="color:var(--emerald)">{counts["PASS"]}</div><div class="lbl">Passed</div></div>
    <div class="kpi"><div class="val" style="color:#EF4444">{counts["FAIL"]}</div><div class="lbl">Failed</div></div>
    <div class="kpi"><div class="val" style="color:var(--amber)">{counts["BLOCKED"]}</div><div class="lbl">Blocked</div></div>
    <div class="kpi"><div class="val" style="color:var(--muted)">{counts["NOT RUN"]}</div><div class="lbl">Not Run</div></div>
    <div class="kpi"><div class="val">{counts["SKIPPED"]}</div><div class="lbl">Skipped</div></div>
    <div class="kpi"><div class="val" style="color:var(--indigo)">{len(defects)}</div><div class="lbl">Defects</div></div>
  </div>
  <p class="muted-text">
    Deduplicated Defects by Severity:
    Critical: {sev_counts["Critical"]} · High: {sev_counts["High"]} ·
    Medium: {sev_counts["Medium"]} · Low: {sev_counts["Low"]} · Info: {sev_counts["Info"]}
  </p>
</section>
{diff_section}

<section>
  <h2>2. Deduplicated Defect Register</h2>
  {defects_html}
</section>

<section>
  <h2>3. Detailed Test Cases</h2>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>ID</th><th>Phase</th><th>Area</th><th>Polarity</th><th>Viewport</th>
          <th>Test Case</th><th>Steps</th><th>Expected</th><th>Observed</th>
          <th>Status</th><th>Severity</th><th>Failure Class</th><th>Evidence / Defect</th>
        </tr>
      </thead>
      <tbody>{"".join(tc_rows)}</tbody>
    </table>
  </div>
</section>

<section>
  <h2>4. Defensive Hygiene Checklist</h2>
  {hygiene_html}
</section>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate qa_report/results.json and export CSVs + standalone HTML report."
    )
    parser.add_argument("results_json", type=Path, help="Path to results.json")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (defaults to results_json parent directory).",
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        default=None,
        help="Optional previous results.json to diff against (new/fixed defects, regressions).",
    )
    args = parser.parse_args(argv)

    results_path = args.results_json.resolve()
    if not results_path.is_file():
        print(f"Error: file not found: {results_path}", file=sys.stderr)
        return 1

    try:
        data = json.loads(results_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON in {results_path}: {exc}", file=sys.stderr)
        return 1

    errors = validate_results(data)
    if errors:
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    diff: dict[str, Any] | None = None
    if args.baseline is not None:
        baseline_path = args.baseline.resolve()
        if not baseline_path.is_file():
            print(f"Error: baseline file not found: {baseline_path}", file=sys.stderr)
            return 1
        try:
            baseline_data = json.loads(baseline_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"Error: invalid JSON in baseline {baseline_path}: {exc}", file=sys.stderr)
            return 1
        baseline_errors = validate_results(baseline_data)
        if baseline_errors:
            print("Baseline validation failed:", file=sys.stderr)
            for err in baseline_errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        diff = compute_diff(baseline_data, data)

    verdict, rationale = compute_verdict(data)
    out_dir = (args.out_dir or results_path.parent).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    tc_fields = [
        "id",
        "phase",
        "area",
        "polarity",
        "viewport",
        "title",
        "steps",
        "expected",
        "observed",
        "status",
        "severity",
        "failure_class",
        "defect_id",
        "evidence",
    ]
    defect_fields = [
        "id",
        "title",
        "severity",
        "failure_class",
        "category",
        "affected_tcs",
        "root_cause",
        "repro_steps",
        "expected",
        "observed",
        "evidence",
        "recommended_fix",
    ]

    write_csv(out_dir / "test-cases.csv", tc_fields, data.get("test_cases", []))
    write_csv(out_dir / "defects.csv", defect_fields, data.get("defects", []))
    html_out = render_html(data, results_path.parent, verdict, rationale, diff=diff)
    (out_dir / "report.html").write_text(html_out, encoding="utf-8")

    print(f"Verdict: {verdict}")
    if diff is not None:
        print(
            f"Diff vs baseline: {diff['baseline_verdict']} -> {diff['current_verdict']} | "
            f"+{len(diff['new_defects'])} new defects, -{len(diff['fixed_defects'])} fixed defects, "
            f"{len(diff['regressed_tcs'])} regressed TCs, {len(diff['newly_passing_tcs'])} newly passing TCs"
        )
    print(f"Wrote: {out_dir / 'test-cases.csv'}")
    print(f"Wrote: {out_dir / 'defects.csv'}")
    print(f"Wrote: {out_dir / 'report.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
