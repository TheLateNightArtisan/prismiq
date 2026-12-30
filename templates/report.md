# prismiq QA & Hygiene Report — <Target Name>

## 1. Test Summary
| Field | Value |
| --- | --- |
| Target Type | Web App / Website / Android APK / Codebase (or combination) |
| Target / Version | URL, package/version, or repo branch/commit |
| Environment | `prod` / `staging` / `local` · Browser/Device + Viewports (`1440x900`, `820x1180`, `390x844`) |
| Test Date | YYYY-MM-DD |
| Auth Coverage | Pre-login: Complete · Post-login: Complete / Blocked (reason) |
| Result Breakdown | **X** Passed · **Y** Failed · **Z** Blocked · **W** Not Run · **S** Skipped |
| **Release Verdict** | **`NOT READY` / `CONDITIONAL` / `INCOMPLETE` / `PASSED for tested scope`** |

**Limitations & Scope Notes:**
- State explicitly any untested browsers/devices, `BLOCKED` / `NOT RUN` areas, read-only prod constraints, or `ASSUMED` requirements.

## 2. Executive Summary & Top Issues
Concise quality summary + deduplicated defect counts by severity (`Critical`, `High`, `Medium`, `Low`, `Info`) and failure class (`APPLICATION`, `AUTOMATION`, `ENVIRONMENT`, `PRECONDITION`).

## 3. Deduplicated Defect Register
| Defect ID | Category | Title | Severity | Failure Class | Affected TCs | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `DEF-001` | Validation | Example defect title | High | `APPLICATION` | `TC-041`, `TC-122` | `screenshots/TC-041_...png`, `file:line` |

*(Optionally attach full defect cards using `templates/bug-report.md`.)*

## 4. Detailed Test Cases (Expected vs. Observed)
| ID | Phase | Area | Polarity / Validity | Viewport | Test Case | Steps | Expected Result | Observed Result | Status | Severity | Failure Class | Evidence / Defect |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `TC-001` | Pre-login | Load | Positive | `1440x900` | Initial load | Open `/` | Loads cleanly, zero 4xx/5xx | — | `NOT RUN` | — | — | — |

Embed screenshots for key states and all failures:
`![TC-061: Example mobile clipping](screenshots/TC-061_390x844_clip.png)`

## 5. Vibe-Code, UI, Responsive, Copy & Accessibility Issues
- **Dead / stubbed controls:**
- **Leftover mock data / debug artifacts:**
- **Missing loading / empty / error states:**
- **Form fragility (format & semantic/domain-range validation):**
- **Responsive / visual defects (Desktop `1440x900`, Tablet `820x1180`, Mobile `390x844`):**
- **Content, copy, i18n & accessibility gaps:**

## 6. Defensive Hygiene Checklist
| Check | Status | Notes |
| --- | --- | --- |
| HTTPS enforced & no mixed content / Cleartext config | `PASS` / `FAIL` / `WARN` / `N/A` | |
| Security headers (CSP, HSTS, `X-Content-Type-Options`, `X-Frame-Options`) | `PASS` / `FAIL` / `WARN` / `N/A` | |
| Cookie flags (`HttpOnly`, `Secure`, `SameSite`) / APK backup & debug flags | `PASS` / `FAIL` / `WARN` / `N/A` | |
| Build / typecheck / lint / tests / dependency audit | `PASS` / `FAIL` / `WARN` / `N/A` | |
| Redacted secret scan & PII hygiene | `PASS` / `FAIL` / `WARN` / `N/A` | |
| Server-side auth, authz & domain-range validation | `PASS` / `FAIL` / `WARN` / `N/A` | |

## 7. Prioritized Fixes & Next Steps
1. **[Critical / High]** Root-cause fix mapped to `DEF-XXX`.
2. **[Medium]** Secondary functional, state, or responsive fixes.
3. **[Low / Info]** Copy, accessibility, and hardening improvements.
4. Re-test affected `TC-ID`s and unblock any `BLOCKED` / `NOT RUN` coverage before re-evaluating verdict.
