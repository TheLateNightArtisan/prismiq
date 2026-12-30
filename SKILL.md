---
name: prismiq
description: Runs structured QA, UI/visual, content/copy, vibe-code checks, and defensive hygiene testing on Android APKs, websites, web apps, or source codebases. Captures screenshots, pauses to ask the user when login/signup/2FA blocks access so post-login flows can be tested, and generates a Markdown report with test cases, observed vs. expected results, severity ratings, and embedded screenshots. Use when the user asks to test an app, APK, website, web app, or repository/codebase, audit UI/content/bugs, or produce a QA report with screenshots.
---
# prismiq — QA, UI & Hygiene Testing Skill

Perform comprehensive, **authorized** functional QA, vibe-coded app checks, UI/layout review, content/copy review, and defensive hygiene checks across **Android APKs**, **websites / web apps**, and **source codebases**, and produce a structured Markdown report with screenshots.

## Guardrails
- Only test apps, URLs, accounts, and repositories the user owns or has explicit permission to test (prefer staging/test environments and dummy data).
- Keep all checks strictly **defensive and QA-focused**: functional bugs, crashes, UI/responsive/content issues, accessibility, configuration/code hygiene, and console/log cleanliness. Do **not** generate exploit payloads, bypass auth/2FA/CAPTCHAs/bot checks, or bypass SSL pinning/root detection.
- Never copy real-user PII or full secret values into reports (redact secrets—record only file/key location and type).

## Workflow

### 1. Identify Target(s) & Check Environment
Determine what the user provided (one or more of the following can be combined):
- **Android APK (`.apk`)**: Check `adb`, connected emulator/device (`adb devices`), and APK inspection tools (`apkanalyzer`, `aapt2`/`aapt`, `unzip`).
- **Website / Web App (URL or local server)**: Check browser automation availability (built-in browser subagent / Playwright / headless Chromium) and test both **desktop** (e.g., 1440×900) and **mobile** (e.g., 390×844) viewports.
- **Codebase / Repository (local path or repo)**: Inspect project structure, run existing build/typecheck/lint/test commands safely, inspect routes/screens/components/i18n copy, and—if runnable—start the dev server to also run live browser/UI checks and capture screenshots.

Create the output folder:
- `qa_report/report.md` (or write as a conversation artifact when appropriate)
- `qa_report/screenshots/`

If a required runtime tool is missing (e.g., no `adb` device/emulator connected for an APK), do **not** stop silently: run all available static/code/content checks and mark unavailable live cases as `BLOCKED` with exact setup steps.

### 2. Design Test Cases
Prepare a numbered test plan tailored to the target(s):
1. **Load & Launch (`TC-001`–`TC-009`)**: Clean install / initial load, page title/favicon, cold start, warm resume, core routes load without crash or 404/500.
2. **Pre-Login & Auth Flows (`TC-010`–`TC-019`)**: Landing/onboarding, navigation, signup/login validation (empty, invalid format, wrong credentials), password reset UI, logout/redirect behavior.
3. **Post-Login Core Flows (`TC-020`–`TC-039`)**: Dashboard/home, profile/settings, search/filter/sort, create/edit/delete (CRUD) with test data, navigation guards, role/permission views (if multiple test accounts exist), session persistence & logout invalidation.
4. **Edge Cases & Stability (`TC-040`–`TC-059`)**: Very long/special/unicode inputs, rapid double-click/submit, back/forward & refresh, screen rotation / viewport resize, background/foreground resume, offline/slow network, denying optional permissions.
5. **UI, Responsive & Visual Quality (`TC-060`–`TC-079`)**: Overlap, clipping/truncation, alignment, spacing, font hierarchy, color contrast, broken/blurry images or icons, keyboard obscuring inputs (mobile/APK), horizontal scroll overflow, dark/light mode (if supported).
6. **Content, Copy & Accessibility (`TC-080`–`TC-099`)**: Typos/grammar, placeholder text (`Lorem ipsum`, `TODO`, `FIXME`, `test`), raw i18n keys (e.g., `home.title`), broken links, inconsistent labels/casing/date/currency formatting, missing `alt`/`contentDescription`/form labels, basic keyboard focus order.
7. **Runtime, Console & Log Hygiene (`TC-100`–`TC-119`)**: App crashes/ANRs (`adb logcat`), uncaught JS/console errors, failed network requests (4xx/5xx), sensitive data accidentally logged.

### 3. Vibe-Coded App Checks (AI-Built Glitch Scan)
Specifically look for common issues introduced in vibe-coded / rapidly prototyped apps:
- **Dead / stubbed UI**: Buttons, links, toggles, dropdowns, or modals that do nothing, log to console, or show fake alerts.
- **Leftover mock data**: Hardcoded sample lists, dummy users (`John Doe`, `Acme Corp`, `test@example.com`), fake stats/charts not wired to real state.
- **Missing UI states**: No loading spinner/skeleton, broken or blank empty states, raw stack traces or silent failures on errors.
- **Form fragility**: Missing client/server validation, double-submit duplicates, lost state on validation error, broken keyboard/Enter submit.
- **Half-wired auth**: Protected routes/views reachable while logged out, missing redirect back after login, logout not clearing session/state.
- **Broken layout/responsiveness**: Overlapping fixed headers/navbars, cut-off cards on mobile widths, horizontal scrollbars, unstyled fallback fonts.
- **Leftover debug artifacts**: `debuggable` builds, staging/localhost URLs left in production, verbose debug logs, committed test files, or accidentally exposed keys (redacted in report).

### 4. Authentication & Post-Login Flow (Pause-and-Ask)
Always cover **pre-login / public** screens first. When you reach an authentication wall (login, signup, email verification, OTP/2FA, SSO, or CAPTCHA):
1. If login/signup can be completed with a **staging/test account already provided by the user**, sign in normally and continue testing post-login flows.
2. If you **cannot** log in or sign up (missing test account, wrong credentials, OTP/2FA, SSO, or CAPTCHA, or non-interactive sandbox browser limitation):
   - Record the pre-login test results and screenshots captured so far.
   - **Pause and ask the user** clearly what is blocking access and how they want to proceed:
     - For an attached local APK/emulator or local browser session: ask them to complete login/2FA/CAPTCHA directly, then reply to continue post-login testing.
     - For a web app in a remote environment without interactive browser sign-in: explain the limitation and ask whether to run locally, test with a staging/test API or cookie/account via a secure credential flow, or mark post-login cases `SKIPPED/BLOCKED`.
   - **Never** ask the user to paste passwords or secrets as plain text if a secure credential prompt is available, and **never** attempt to bypass auth, OTP, or CAPTCHAs.
3. Once access is available, **resume in the same report** and test all post-login screens and flows.

### 5. Static, Configuration & Code Hygiene Review
Run the applicable defensive checks for each target type:
- **APK**: Package/version/SDK metadata; `AndroidManifest.xml` (`android:debuggable`, `android:allowBackup`, `android:usesCleartextTraffic`, unnecessary `android:exported="true"`, overly broad permissions); packaged debug/test files or placeholder copy; redacted secret scan.
- **Website / Web App**: HTTPS enforcement & mixed content; standard security headers (`Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options` / `frame-ancestors`); cookie flags (`HttpOnly`, `Secure`, `SameSite`); console/network errors; broken links/assets.
- **Codebase / Repository**: Run existing build, typecheck, lint, and unit/integration tests; dependency vulnerability check (e.g., `npm audit`, `pip-audit` if available); check for hardcoded secrets (redacted), missing server-side validation/auth checks on routes, error-handling gaps, dead code, `TODO`/`FIXME` comments, and untranslated/placeholder UI strings.

### 6. Execute Tests & Capture Screenshots
- **APK**: Install (`adb install -r "<apk>"`), clear/capture `adb logcat`, inspect UI tree with `adb shell uiautomator dump`, interact via `adb shell input`, and capture screenshots:
  `adb exec-out screencap -p > qa_report/screenshots/<TC_ID>_<slug>.png`
- **Website / Web App**: Navigate key flows (pre-login and post-login), record console errors & failed requests, and capture screenshots at desktop and mobile viewports to `qa_report/screenshots/<TC_ID>_<viewport>_<slug>.png`.
- **Codebase**: Reference exact `file:line` locations for code/UI/copy/security-hygiene issues. If the app can be started locally in the workspace, launch it and run live UI screenshot checks too.
- **Visually inspect every captured screenshot** to verify layout, responsiveness, contrast, clipping, broken assets, and copy/typos.

### 7. Write the QA Report
Generate `qa_report/report.md` using this structure:

```markdown
# prismiq QA & Hygiene Report — <Target Name>

## 1. Test Summary
| Field | Value |
| --- | --- |
| Target Type | APK / Website / Web App / Codebase (or combination) |
| Target / Version | URL, package/version, or repo branch/commit |
| Environment | Device/Emulator, Browser + Viewports, OS/Runtime |
| Test Date | YYYY-MM-DD |
| Auth Coverage | Pre-login: Complete · Post-login: Complete / Blocked (reason) |
| Result Breakdown | **X** Passed · **Y** Failed · **Z** Blocked · **W** Skipped |

## 2. Executive Summary & Top Issues
Brief overview of quality + issue counts by severity (`Critical`, `High`, `Medium`, `Low`, `Info`).

| ID | Scope | Category | Issue | Severity | Evidence |
| --- | --- | --- | --- | --- | --- |

## 3. Detailed Test Cases (Expected vs. Observed)
| ID | Phase | Area | Test Case | Steps | Expected Result | Observed Result | Status | Severity | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Embed screenshots for key states and all failures:
`![TC-061: Button clipping on mobile checkout](screenshots/TC-061_mobile_clip.png)`

## 4. Vibe-Code, UI, Responsive & Content Issues
Dedicated list of dead/mocked flows, missing loading/empty/error states, visual/layout defects, mobile vs. desktop issues, typos, placeholder copy, broken links, and accessibility gaps (with exact text observed, suggested fix, and screenshot or `file:line`).

## 5. Static, Configuration & Code Hygiene Checklist
Include the rows applicable to the target (APK manifest/permissions, Web headers/TLS/cookies/console/network, Codebase build/lint/tests/deps/secrets/validation) with `PASS / FAIL / WARN / N/A` and concise recommendations.

## 6. Recommended Fixes & Next Steps
Prioritized, actionable fixes (Critical/High first, then functional bugs, then UI/content polish).
```

## Simple Prompt Examples
- "Run `prismiq` on `https://example.com` and generate a full QA report with desktop and mobile screenshots. Ask me if login is needed so you can test after-login flows too."
- "Use `prismiq` on `/path/to/app.apk` focusing on UI, copy/typos, vibe-code bugs, and post-login flows."
- "Run `prismiq` on this repo, check the code and tests, and launch the app to capture UI/content screenshots."