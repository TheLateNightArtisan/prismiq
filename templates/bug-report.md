# `DEF-000` — <Short, Specific Defect Title>

| Field | Value |
| --- | --- |
| **Defect ID** | `DEF-000` |
| **Severity** | `Critical` / `High` / `Medium` / `Low` / `Info` |
| **Failure Class** | `APPLICATION` / `AUTOMATION` / `ENVIRONMENT` / `PRECONDITION` |
| **Category** | Functional / Validation / Auth / Vibe-Code / UI / Responsive / Copy / A11y / Runtime / API / Hygiene |
| **Affected Test Cases** | `TC-XXX`, `TC-YYY` |
| **Target / Environment** | URL, APK package/version, or repo commit · `prod` / `staging` / `local` |
| **Viewports / Devices** | e.g., `1440x900`, `820x1180`, `390x844` · Android API level |
| **Source of Truth** | `Requirement` / `UI copy` / `ASSUMED` |

## Root Cause
One or two concise sentences describing the shared underlying cause across all affected `TC-ID`s.

## Steps to Reproduce
1. ...
2. ...
3. ...

## Expected Result
What should happen (citing requirement, UI copy, or standard behavior).

## Observed Result
What actually happened, including exact error message, HTTP status, or observed value.

## Evidence
- Screenshot(s): `screenshots/TC-XXX_<viewport>_<slug>.png`
- Code location(s): `path/to/file.ext:line`
- Redacted log/response snippet (never include secrets or real-user PII).

## Recommended Fix
Concrete, minimal fix targeting the root cause, plus what to re-test afterward.
