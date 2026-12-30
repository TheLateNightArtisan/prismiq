# Web & Web App QA Workflow

Load this workflow when testing a website, SPA, SaaS app, or local web server. Follow all guardrails in `SKILL.md` (read-only on target app, untrusted-data handling, no auth/CAPTCHA bypass).

## 1. Environment & Viewports
Verify browser automation availability (built-in browser agent, Playwright, or headless Chromium). Record browser version, OS, target URL, and environment (`prod`, `staging`, `local`) in `qa_report/discovery.md`.

Test across three canonical viewports:
- **Desktop**: `1440x900`
- **Tablet**: `820x1180`
- **Mobile**: `390x844`

**Cross-browser note**: If only Chromium is available, state clearly in Limitations that Firefox/WebKit were **NOT RUN** (never claim cross-browser coverage without executing it).

## 2. Discovery & Role × Route / API Matrix
Map discovered public and authenticated routes plus key XHR/fetch endpoints into `qa_report/discovery.md`:
- List each role in scope (e.g., `anonymous`, `user`, `admin`).
- Tag every expected behavior as **`Requirement`**, **`UI copy`**, or **`ASSUMED`**.
- **Production safety**: On production targets, use **read-only HTTP methods (`GET`, `HEAD`, `OPTIONS`) only** unless the user provides explicit written approval for writes. In staging/local, tag synthetic records with `prismiq-test-<timestamp>`.

## 3. Execution Checklist
1. **Load & Launch (`TC-001`–`TC-009`)**: Measure load sanity, check `<title>`, favicon, broken assets, redirects, and 4xx/5xx responses.
2. **Pre-Login & Auth (`TC-010`–`TC-019`)**: Public nav, login/signup validation (empty, invalid format, wrong credentials), password reset UI, direct access to protected routes while logged out. Pause-and-ask at auth/2FA/SSO/CAPTCHA walls; resume in the same report once signed in.
3. **Post-Login Core Flows (`TC-020`–`TC-039`)**: Primary navigation, CRUD (staging/approved only), search/filter/sort, role boundaries, logout invalidation + browser Back check.
4. **Edge Cases, Polarity/Validity & Boundaries (`TC-040`–`TC-059`)**:
   - Positive, negative, and boundary inputs (min, max, off-by-one, empty/whitespace).
   - **Format-valid, semantically impossible values** per field (e.g., birth year `1`, future DOB, negative price/quantity, impossible calendar date).
   - Long/special/unicode inputs, rapid double-submit, reload/back-forward state, offline/slow network throttling.
5. **UI, Responsive & Visual (`TC-060`–`TC-079`)**: Capture and visually inspect screenshots at `1440x900`, `820x1180`, and `390x844`. Check horizontal overflow (`scrollWidth <= innerWidth`), overlap, truncation, contrast, keyboard focus ring, dark/light mode (if supported).
6. **Content, Copy & Accessibility (`TC-080`–`TC-099`)**: Typos, placeholder copy (`Lorem ipsum`, `TODO`, `John Doe`, `Acme`), raw i18n keys, broken links, missing `alt`/labels, tab order.
   - **Optional `axe-core` scan**: If `axe-core` is already available or explicitly approved to inject in a non-prod test context, save raw JSON output to `qa_report/axe-results.json` and map violations to `TC-ID`s. Do **not** pull external scripts if offline or restricted.
7. **Runtime, Console & Network Hygiene (`TC-100`–`TC-119`)**: Record uncaught JS errors, console errors/warnings, failed network calls (4xx/5xx), and any accidental secrets/PII in console or responses (redact immediately).
8. **Defensive Web Security & API Hygiene (`TC-120`–`TC-139`)**:
   - HTTPS enforcement & mixed content check.
   - Response headers: `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options` (or `frame-ancestors`), `Referrer-Policy`.
   - Session cookie flags: `HttpOnly`, `Secure`, `SameSite`.
   - API contract/status codes, role authz checks, client vs. server validation parity, reload persistence (read-only in prod).

## 4. Evidence Capture
- Screenshots: `qa_report/screenshots/<TC_ID>_<viewport>_<slug>.png` (visually inspect every file).
- Run metadata: write `qa_report/context.json` capturing target URL, environment, timestamp (ISO 8601), browser/version, viewports tested, auth coverage, and counts of console/network errors (with all secrets/tokens/PII redacted).

```json
{
  "target": "https://example.test",
  "environment": "staging",
  "timestamp": "2026-12-30T00:00:00Z",
  "browser": "Chromium <version>",
  "viewports": ["1440x900", "820x1180", "390x844"],
  "cross_browser_note": "Firefox/WebKit NOT RUN",
  "auth_coverage": { "pre_login": "complete", "post_login": "complete" },
  "console_errors": 0,
  "failed_requests": 0
}
```
