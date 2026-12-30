<p align="center">
  <img src="assets/prismiq-cover.jpg" alt="prismiq — QA, UI & Hygiene Testing for Vibe-Coded Apps" width="100%" />
</p>

<p align="center">
  <img src="assets/prismiq-logo.svg" alt="prismiq logo" width="84" />
</p>

<h1 align="center">prismiq</h1>

<p align="center">
  <strong>Modular, Zero-Dependency, Defensive QA Skill for Vibe-Coded Apps, APKs, Websites &amp; Codebases.</strong><br/>
  Uses progressive disclosure across <code>workflows/</code> and <code>templates/</code> to run execution-only QA, deduplicate defects, and generate structured reports.
</p>

---

## What It Does

`prismiq` turns a single prompt into a structured, **strictly defensive** QA pass across:

- **Websites & Web Apps** (`workflows/web-qa.md`) — desktop (`1440x900`), tablet (`820x1180`), and mobile (`390x844`) viewports, role × route/API matrix, read-only methods in prod, headers/TLS/cookies, optional `axe-core` JSON, and `context.json`
- **Android APKs** (`workflows/apk-qa.md`) — `adb`/API-level/density discovery, static manifest hygiene, `logcat`, `uiautomator`, `screencap`, permission denial/revoke, rotation, font scaling, process death (`am kill`), deep links, and offline handling
- **Codebases & Repositories** (`workflows/codebase-qa.md`) — read-only build/typecheck/lint/test/dep audit, `file:line` vibe-code/mock/auth/validation review, redacted secret scan, copy/i18n/a11y review, and optional live startup

### Built for Vibe-Coded Apps
Catches the classic issues left behind in rapidly shipped / AI-built apps:
- Dead buttons, stubbed handlers, and leftover mock data
- Unreplaced placeholder copy (`Acme`, `John Doe`, `Lorem ipsum`, `TODO`)
- Missing loading, empty, and error states
- Fragile forms (missing format or domain-range validation like accepting birth year `1`, double-submit bugs, silent failures)
- Half-wired auth (accessible protected routes, broken logout/redirects)
- Responsive breakage across desktop, tablet, and mobile widths & uncaught console errors
- Leftover debug flags, staging URLs, or accidentally exposed keys (redacted in reports)

### Guardrails & Pause-and-Ask Auth
- Execution-only results (no fabricated `PASS`/`FAIL`; unexecuted cases = `BLOCKED` / `NOT RUN` / `SKIPPED`)
- Prompt-injection defense (app/repo text is treated strictly as untrusted data)
- Read-only toward target app code/deps (writes strictly under `qa_report/`)
- Explicit written approval before destructive actions or production writes
- Pauses at login/signup/2FA/OTP/SSO/CAPTCHA walls and **resumes in the same report** once unblocked

---

## Repository Structure

```text
prismiq/
├── SKILL.md                   # Concise router, guardrails, 7-phase workflow, rubric & verdict rules
├── workflows/
│   ├── web-qa.md              # Website / web app testing workflow
│   ├── apk-qa.md              # Android APK testing workflow
│   ├── codebase-qa.md         # Read-only codebase & repository audit workflow
│   └── reporting.md           # Triage, deduplication, results.json schema & optional export
├── templates/
│   ├── report.md              # Full QA report template
│   └── bug-report.md          # Deduplicated defect card template (DEF-000)
├── references/
│   └── semantic-inputs.md     # Format-valid impossible & boundary input cheat sheet
├── scripts/
│   └── export_report.py       # Optional zero-dep Python 3.10+ stdlib exporter (HTML/CSV + diff)
├── tests/
│   └── test_export_report.py  # Zero-dep unittest suite for export_report.py
├── examples/
│   ├── sample-report.md       # Synthetic v2 sample report
│   └── sample-results.json    # Synthetic machine-readable sample for export_report.py
├── assets/                    # Brand logo and cover assets
├── CONTRIBUTING.md
└── LICENSE
```

---

## Install

Copy the **full folder** (not just `SKILL.md`) into your skills directory so progressive-disclosure routing to `workflows/`, `templates/`, and `scripts/` works:

```bash
# Global (all projects)
mkdir -p ~/.gemini/config/skills
cp -r prismiq ~/.gemini/config/skills/prismiq

# Single workspace/project
mkdir -p .agents/skills
cp -r prismiq .agents/skills/prismiq
```

### Multi-Agent & Sandboxed Tools (Claude Code, Codex, Kiro)
Use the zero-dependency POSIX installer to install for other agents without duplicating rules:

```bash
# Choose: antigravity | claude | codex | kiro | all
# Scope: global | workspace (add --dry-run to preview)
./scripts/install.sh --target claude --scope global
./scripts/install.sh --target codex --scope workspace
./scripts/install.sh --target kiro --scope workspace
./scripts/install.sh --target all --scope global
```

- **Adapters:** `adapters/AGENTS.md` (Codex / generic agent pointer) and `adapters/kiro-prismiq.md` (Kiro manual steering file)
- **Sandboxed / no browser or emulator?** Load `workflows/sandbox-handoff.md` to run static/codebase checks safely, mark live cases `BLOCKED` / `NOT RUN`, and generate `qa_report/local-evidence-steps.md` for a two-pass collect-locally → analyze-in-sandbox workflow.

---

## Usage (Copy-Paste Prompt Samples)

Replace the `<PLACEHOLDER>` values and paste any template straight into your agent. All runs write strictly under `qa_report/` and never modify your app source code.

### 1. Website / Web App (Pre-Login + Post-Login)
```text
Run prismiq on <https://staging.example.com> (environment: <staging | prod | local>).
Viewports: desktop (1440x900), tablet (820x1180), and mobile (390x844).
Pre-login scope: <landing page, pricing, signup/login validation, broken links, headers/cookies, mobile layout, copy/typos>.
Post-login scope: <dashboard, search/filter, profile/settings, CRUD flows, logout/back-button guard>.
Auth handling: test all pre-login screens first, then pause and ask me before post-login (do not bypass login, 2FA/OTP, SSO, or CAPTCHA).
Write safety: <read-only GET/HEAD only (prod) | synthetic writes tagged prismiq-test-<timestamp> (staging/local)>.
Output: qa_report/report.md with screenshots, Expected vs. Observed cases, semantic-input checks (e.g. birth year 1, "1e3"), and deduplicated defect cards.
```

### 2. Android APK (Static + Live Device / Emulator)
```text
Run prismiq on </path/to/app.apk> (environment: <staging | test>).
Target device: <attached emulator/device via adb>.
Pre-login scope: <cold/warm launch, onboarding, login/signup validation, back button, manifest/permission hygiene>.
Post-login scope: <home/tabs, settings, profile, search/filter, CRUD flows, logout clearing back-stack>.
Auth handling: run static APK checks and pre-login flows first, then pause and ask me to sign in (or handle OTP/2FA/CAPTCHA) so you can resume post-login in the same report.
Edge checks: permission deny/revoke, portrait/landscape rotation, font scaling, process death, deep links, and offline handling.
Output: qa_report/report.md with screenshots, redacted logcat findings, and deduplicated defects.
```

### 3. Source Codebase / Repository (Read-Only Audit + Optional Live UI)
```text
Run prismiq on </path/to/repo> (branch: <main | dev>).
Do NOT modify target source files or dependencies; write all artifacts under qa_report/.
Static checks: build, typecheck, lint, existing tests, dependency audit, redacted secret scan, validation/auth guards, placeholder/TODO copy, and vibe-code glitch scan.
Live UI check: <yes — start dev server locally on http://localhost:PORT and capture 1440/820/390 screenshots | no — static audit only>.
Pre-login vs. post-login: <public routes only | pause and ask me if login is needed>.
Output: qa_report/report.md with file:line evidence and prioritized fixes.
```

### 4. Sandboxed / Offline Agents (Codex Web, Kiro without Browser / Emulator)
```text
Run prismiq in sandbox mode (workflows/sandbox-handoff.md) on </path/to/repo> (and/or </path/to/app.apk>).
Do not modify source code. Run all available static/codebase/manifest checks, mark unexecuted live UI/device cases as BLOCKED or NOT RUN (never fabricate PASS/FAIL), and generate qa_report/local-evidence-steps.md so I can collect screenshots/logs locally and send them back for Pass 2.
```

### 5. All-in-One Template (URL + Repo + APK)
```text
Run prismiq with:
- Web URL: <https://staging.example.com> (env: <staging | prod | local>)
- Repo path: </path/to/repo>
- APK path: </path/to/app.apk | N/A>
- Pre-login checks: <public routes, forms, validation, copy/typos, responsive layout, headers/manifest>
- Post-login checks: <core flows, roles (user/admin), CRUD with synthetic data, logout/session guard>
- Auth policy: <pause and ask me at login/2FA/SSO/CAPTCHA | use env var TEST_USER_EMAIL / TEST_USER_PASSWORD>
- Write policy: <read-only only | allow staging writes tagged prismiq-test-<timestamp>>
- Extra focus: <semantic/parser inputs (birth year 1, "1e3", 2026-02-31), accessibility, vibe-code bugs>
Generate qa_report/discovery.md, qa_report/report.md, screenshots, and optional qa_report/results.json.
```

---

## Outputs

Each run writes strictly under `qa_report/` (see a synthetic [sample report](examples/sample-report.md)):
1. `qa_report/discovery.md` — target inventory, Role × Route/API matrix, and `Requirement` / `UI copy` / `ASSUMED` tags
2. `qa_report/report.md` — structured report with **Release Verdict**, limitations, deduplicated Defect Register (`DEF-001`…), Detailed Test Cases (`TC-001`–`TC-139`), vibe-code/UI/copy/a11y findings, defensive hygiene checklist, and prioritized fixes
3. `qa_report/screenshots/` — captured screenshots (visually inspected before scoring)
4. `qa_report/context.json` (web) / redacted logs (optional `qa_report/axe-results.json` when `axe-core` is available)
5. `qa_report/results.json` *(optional)* — structured machine-readable results

### Optional Exporter (Not Required)
Python is **not** required to use `prismiq`. If you have Python 3.10+ and want CSVs plus a single-file HTML report with base64-embedded screenshots (zero external dependencies, stdlib only):

```bash
python3 scripts/export_report.py qa_report/results.json --out-dir qa_report

# Optional: diff against a previous run (new/fixed defects, regressions)
python3 scripts/export_report.py qa_report/results.json --baseline prev_report/results.json --out-dir qa_report
```

This validates `results.json` (including `defect_id` ↔ `affected_tcs` cross-references), computes the exact release verdict, escapes CSV formula injection, and writes `test-cases.csv`, `defects.csv`, and `report.html`. Try it right away with `examples/sample-results.json`.

---

## Brand Assets

| File | Description |
| --- | --- |
| `assets/prismiq-logo.svg` | Scalable vector SVG logo mark |
| `assets/prismiq-logo.jpg` | 1:1 logo icon (avatar / social) |
| `assets/prismiq-cover.jpg` | 16:9 repository cover banner |

## Brand Palette

| Role | Hex | Represents |
| --- | --- | --- |
| Background | `#0B0F19` | Midnight Slate |
| Indigo | `#6366F1` | Functional Flows |
| Cyan | `#22D3EE` | UI & Visuals |
| Emerald | `#10B981` | Copy & Accessibility |
| Amber | `#F59E0B` | Hygiene & Security |

---

## Guardrails

- Only test apps, URLs, accounts, and repositories you own or have explicit permission to test.
- Strictly defensive and QA-focused: no exploit payloads, no auth/2FA/CAPTCHA/SSL-pinning bypasses, and all discovered secrets/PII are redacted.

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
