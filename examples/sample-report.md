# prismiq QA & Hygiene Report — TaskFlow Demo *(Sample Report)*

> **Note:** This is a **synthetic sample report** generated to demonstrate the structure, tone, and level of detail `prismiq` produces on a real vibe-coded web app and codebase. No real user data or live third-party site was tested.

---

## 1. Test Summary

| Field | Value |
| --- | --- |
| Target Type | Web App + Codebase |
| Target / Version | `https://taskflow-demo.example` · repo `main` (`a1b2c3d`) |
| Environment | Chromium (Desktop `1440×900`, Mobile `390×844`) · Node `20.x` |
| Test Date | 2026-12-30 |
| Auth Coverage | Pre-login: Complete · Post-login: Complete *(resumed after user signed in at login wall)* |
| Result Breakdown | **11** Passed · **6** Failed · **1** Blocked · **1** Skipped |

---

## 2. Executive Summary & Top Issues

TaskFlow Demo loads cleanly on desktop and supports basic task creation after login, but shows several common vibe-coded gaps before it is ready for real users: an unguarded admin settings route, a client-side secret exposed in a bundle (redacted below), a dead "Export CSV" button, leftover mock data, mobile horizontal overflow on the dashboard, and missing form/error feedback.

**Issue Counts:** `1 Critical` · `2 High` · `3 Medium` · `2 Low` · `1 Info`

| ID | Scope | Category | Issue | Severity | Evidence |
| --- | --- | --- | --- | --- | --- |
| ISS-001 | Codebase | Security Hygiene | Hardcoded third-party API key committed in client bundle (redacted) | **Critical** | `src/lib/analytics.ts:14` |
| ISS-002 | Web App | Auth / Vibe-Code | `/admin/settings` renders UI without auth check when logged out | **High** | `TC-014`, `src/routes/admin.tsx:22` |
| ISS-003 | Web App | Functional | "Create Task" allows rapid double-submit, creating duplicate tasks | **High** | `TC-042`, `src/components/TaskForm.tsx:58` |
| ISS-004 | Web App | Vibe-Code | "Export CSV" button is stubbed (`console.log` only, no download) | **Medium** | `TC-026`, `src/pages/Dashboard.tsx:109` |
| ISS-005 | Web App | Responsive / UI | Dashboard summary cards overflow horizontally at `390×844` | **Medium** | `TC-062` (`screenshots/TC-062_mobile_overflow.png`) |
| ISS-006 | Web App | Runtime / Console | Uncaught `TypeError` when opening empty project with no tasks | **Medium** | `TC-101`, `src/components/TaskList.tsx:31` |
| ISS-007 | Web App | Copy / Content | Leftover mock user `"John Doe"` / `"Acme Corp"` and raw i18n key | **Low** | `TC-081`, `TC-082`, `src/data/seed.ts:9` |
| ISS-008 | Web App | Accessibility | Icon-only delete button missing `aria-label` and low contrast hint text | **Low** | `TC-084`, `src/components/TaskRow.tsx:44` |
| ISS-009 | Web App | Headers / Config | `Content-Security-Policy` header not configured on responses | **Info** | Section 5 |

---

## 3. Detailed Test Cases (Expected vs. Observed)

| ID | Phase | Area | Test Case | Steps | Expected Result | Observed Result | Status | Severity | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-001 | Pre-login | Load | Initial landing page load | Open `/` at `1440×900` | Page loads `<2s`, valid title, favicon, no 4xx/5xx | Loaded in `0.8s`; valid title & favicon; zero failed requests | **PASS** | — | `screenshots/TC-001_desktop_landing.png` |
| TC-002 | Pre-login | Load | Mobile landing layout | Open `/` at `390×844` | Clean stack, no horizontal scroll | Clean responsive layout, no overflow | **PASS** | — | `screenshots/TC-002_mobile_landing.png` |
| TC-010 | Pre-login | Auth | Login empty-field validation | Click "Sign In" with blank email/password | Inline validation errors shown; no request sent | Inline errors displayed for both fields | **PASS** | — | `screenshots/TC-010_desktop_login_val.png` |
| TC-011 | Pre-login | Auth | Invalid credentials message | Submit wrong password | Generic error message shown without leaking account existence | Displayed `"Invalid email or password"` | **PASS** | — | — |
| TC-014 | Pre-login | Auth | Protected route guard (logged out) | Navigate directly to `/admin/settings` while signed out | Redirect to `/login` with return URL | Page shell rendered with empty toggles before redirecting only on save | **FAIL** | **High** | `src/routes/admin.tsx:22` |
| TC-020 | Post-login | Core | Dashboard loads user tasks | Sign in via user-completed pause-and-ask flow → open `/dashboard` | Authenticated user's tasks load with loading state | Tasks loaded after `420ms` *(note: blank flash, no skeleton)* | **PASS** | — | `screenshots/TC-020_desktop_dashboard.png` |
| TC-022 | Post-login | Core | Create, edit, delete task (CRUD) | Create `"QA smoke test"`, edit title, then delete | Task persists across refresh and deletes cleanly | Create, edit, refresh, and delete all worked | **PASS** | — | — |
| TC-026 | Post-login | Core | Export CSV button | Click `"Export CSV"` on dashboard | Downloads `tasks.csv` or shows clear status | Nothing happens visually; console logs `"export clicked"` | **FAIL** | **Medium** | `src/pages/Dashboard.tsx:109` |
| TC-030 | Post-login | Auth | Logout clears session | Click `"Log out"` then hit browser Back | Session cleared; Back redirects to `/login` | Session cleared; Back redirected to `/login` | **PASS** | — | — |
| TC-034 | Post-login | Auth | SSO login flow | Click `"Continue with SAML SSO"` | Completes SSO flow | No staging SSO tenant configured | **BLOCKED** | — | — |
| TC-042 | Post-login | Edge | Rapid double-submit on Create Task | Double-click `"Add Task"` quickly | Button disabled while pending; 1 task created | 2 identical tasks created in list | **FAIL** | **High** | `src/components/TaskForm.tsx:58` |
| TC-045 | Post-login | Edge | Long/unicode task title | Enter 180-char title with emojis | Wraps or truncates cleanly without breaking layout | Truncated cleanly with ellipsis | **PASS** | — | — |
| TC-048 | Post-login | Edge | Offline banner check | Throttle offline and refresh | Graceful offline message shown | Skipped per quick-pass scope | **SKIPPED** | — | — |
| TC-062 | Post-login | UI | Dashboard cards at mobile width | Open `/dashboard` at `390×844` | Cards stack vertically; `scrollWidth <= innerWidth` | `scrollWidth: 512px` vs `innerWidth: 390px`; right card clipped | **FAIL** | **Medium** | `screenshots/TC-062_mobile_overflow.png` |
| TC-065 | Post-login | UI | Dark mode contrast check | Toggle dark mode | All text readable with clear contrast | Readable except muted timestamp hint | **PASS** | — | — |
| TC-081 | Post-login | Copy | Placeholder / mock data scan | Inspect dashboard & sidebar text | Real user name/workspace shown | Sidebar displays `"John Doe · Acme Corp"` from seed fallback | **FAIL** | **Low** | `src/data/seed.ts:9` |
| TC-082 | Post-login | Copy | Raw i18n keys / typos | Inspect empty project state | Human-readable copy, no typos | Button renders raw key `"dashboard.empty_cta"` | **FAIL** | **Low** | `screenshots/TC-082_desktop_empty.png` |
| TC-084 | Post-login | A11y | Keyboard focus & labels | Tab through task list rows | Clear focus ring & accessible names | Delete icon button announces as unlabelled `"button"` | **PASS** | — | Logged as `ISS-008` |
| TC-101 | Post-login | Runtime | Console errors on empty project | Open newly created empty project | Zero uncaught console errors | `TypeError: Cannot read properties of undefined (reading 'map')` | **FAIL** | **Medium** | `src/components/TaskList.tsx:31` |

> **Screenshot embedding format in real runs:**
> When `prismiq` executes against a live app/APK, it saves PNGs under `qa_report/screenshots/` and embeds them directly in this section using standard Markdown, e.g.:
> `![TC-062: Horizontal overflow on mobile dashboard](screenshots/TC-062_mobile_overflow.png)`

---

## 4. Vibe-Code, UI, Responsive & Content Issues

- **Dead / stubbed handler (`ISS-004`):** `"Export CSV"` in `src/pages/Dashboard.tsx:109` only runs `console.log("export clicked")`. *Fix:* Implement CSV generation/download or hide/disable the control with a `"Coming soon"` tooltip.
- **Leftover mock data (`ISS-007`):** Profile fallback in `src/data/seed.ts:9` renders `"John Doe · Acme Corp"` before user profile hydration completes. *Fix:* Show a neutral skeleton/placeholder until auth state resolves.
- **Missing empty/loading states (`TC-020`, `ISS-006`):** Dashboard flashes blank during initial fetch; empty projects crash `tasks.map(...)` in `src/components/TaskList.tsx:31`. *Fix:* Guard with `tasks ?? []` and render an explicit empty state card.
- **Form fragility (`ISS-003`):** `TaskForm` does not disable submit while the POST request is in flight. *Fix:* Track `isSubmitting` state and add server-side idempotency if needed.
- **Mobile overflow (`ISS-005`):** Summary KPI row uses fixed `min-w-[160px]` flex children without `flex-wrap`. *Fix:* Switch to `grid-cols-1 sm:grid-cols-3`.
- **Copy & raw i18n key (`TC-082`):** Observed `"dashboard.empty_cta"` instead of `"Create your first task"`. *Fix:* Add missing key in `src/locales/en.json`.
- **Accessibility (`ISS-008`):** Delete button in `src/components/TaskRow.tsx:44` lacks `aria-label="Delete task"`. *Fix:* Add `aria-label` and bump helper text color to meet `4.5:1` contrast.

---

## 5. Static, Configuration & Code Hygiene Checklist

| Check | Status | Notes |
| --- | --- | --- |
| HTTPS enforced & no mixed content | **PASS** | HTTP redirects `301` to HTTPS; zero mixed-content warnings |
| `Strict-Transport-Security` header | **PASS** | `max-age=31536000; includeSubDomains` |
| `X-Content-Type-Options: nosniff` | **PASS** | Present on app and static asset responses |
| `Content-Security-Policy` header | **WARN** | Missing — add a baseline CSP (`default-src 'self'`) |
| Session cookie flags (`HttpOnly`, `Secure`, `SameSite`) | **PASS** | `HttpOnly; Secure; SameSite=Lax` |
| Build & TypeScript check | **PASS** | `npm run build` exited `0` |
| Lint check | **WARN** | 4 unused-variable warnings in `src/components/` |
| Automated unit tests | **PASS** | `14/14` passing |
| Redacted secret scan | **FAIL** | Found 1 hardcoded key (`analytics_key` prefix `ak_live_***REDACTED***`) in `src/lib/analytics.ts:14` |
| Server-side auth & validation | **WARN** | `/admin/settings` relies on client redirect rather than route/API guard |

---

## 6. Recommended Fixes & Next Steps

1. **[Critical] Remove and rotate hardcoded API key** in `src/lib/analytics.ts:14`; move to server-side environment config and invalidate the exposed key.
2. **[High] Enforce auth guard on `/admin/settings`** both on route load (before render) and on backend mutations.
3. **[High] Prevent double-submit in `TaskForm.tsx`** by disabling the submit button while submitting.
4. **[Medium] Fix empty-state crash** in `src/components/TaskList.tsx:31` (`tasks ?? []`) and add a loading skeleton.
5. **[Medium] Fix mobile KPI overflow** (`grid-cols-1 sm:grid-cols-3`) and verify again at `390×844`.
6. **[Medium] Wire up or hide `"Export CSV"`** in `src/pages/Dashboard.tsx:109`.
7. **[Low] Polish copy & a11y:** remove `"John Doe · Acme Corp"` fallback, translate `dashboard.empty_cta`, and add `aria-label` to icon buttons.
8. **[Info] Add baseline `Content-Security-Policy`** header and re-run `prismiq` as a regression pass.
