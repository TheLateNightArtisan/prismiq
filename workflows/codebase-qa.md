# Codebase & Repository QA Workflow

Load this workflow when auditing a local repository or source codebase. Follow all guardrails in `SKILL.md`: **do not edit target app code or dependencies**—write outputs only under `qa_report/`.

## 1. Discovery & Read-Only Checks
Record language/framework, package manager, commit/branch, entry points, routes, API handlers, and test tooling in `qa_report/discovery.md`.

Run existing **read-only** verification commands where available (skip and mark `NOT RUN` / `BLOCKED` if missing, never install/upgrade target deps without approval):
- Build / compile
- Typecheck (e.g., `tsc --noEmit`, `mypy`)
- Lint (e.g., `eslint`, `ruff`, `clippy`)
- Automated unit/integration tests
- Dependency vulnerability audit (e.g., `npm audit`, `pip-audit`, `cargo audit`)

Record exact exit codes, pass/fail counts, and concise summaries (no raw log dumps full of noise).

## 2. Static Review (`file:line` Evidence)
Cite exact `file:line` locations for every finding:
1. **Vibe-Code Glitches**:
   - Dead/stubbed handlers (`onClick={() => {}}`, `console.log("TODO")`, fake `alert()`s).
   - Leftover mock data (`John Doe`, `Acme Corp`, `test@example.com`, hardcoded seed arrays in production paths).
   - Missing UI states: no loading skeleton/spinner, unsafe `.map()` / null crashes on empty lists, silent `catch {}` blocks, raw stack traces returned to UI.
   - `TODO` / `FIXME` / `HACK` / commented-out production logic.
2. **Auth & Route Hygiene**:
   - Client-only redirects protecting admin/private pages without server/API enforcement.
   - Missing role/ownership checks on mutation and read endpoints.
   - Logout handlers that fail to clear cookies/tokens/local state.
3. **Validation, Polarity & Domain Boundaries**:
   - Missing server-side validation or client/server validation mismatch.
   - Format-only checks that allow **semantically impossible values** (e.g., birth year `1`, future DOB, negative price/quantity, impossible dates, unbounded pagination/array sizes).
   - Missing double-submit/idempotency protection on create/payment/submit forms.
4. **Redacted Secret Scan**:
   - Search for committed API keys, private keys, JWT secrets, hardcoded credentials, `.env` files, or production tokens.
   - **Always redact**: report only file/line, variable/key name, secret type, and masked prefix (e.g., `sk_live_***REDACTED***`).
5. **Content, Copy, i18n & Accessibility Review**:
   - Typos, placeholder copy (`Lorem ipsum`), raw i18n keys missing from locale files, inconsistent date/currency formatting.
   - Missing `alt` / `aria-label` / `contentDescription` / form `<label>` associations, heading hierarchy gaps, low-contrast hardcoded colors.

## 3. Optional Live Startup
If the repository can be safely started locally with existing dependencies and without mutating production data:
- Start the dev server pointing at a local/mock/test environment.
- Route into `workflows/web-qa.md` (or `workflows/apk-qa.md` if an Android project builds cleanly) to execute live flows and capture/inspect screenshots.
- Stop background server cleanly after testing. If startup fails due to missing env vars or external services, record exact blocker and mark live cases `BLOCKED`.
