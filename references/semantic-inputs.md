# Semantic & Domain-Range Input Cheat Sheet

Use this table during **Phase 2 (Plan)** and **Phase 3 (Vibe-Code Glitch Scan)** to probe every input field with at least one **format-valid but semantically impossible** or **boundary** value. Confirm both client UI **and** server/API reject invalid values cleanly without corrupting state or throwing raw errors.

> **Guardrail:** Strictly defensive QA values only — never use exploit payloads, SQL/script injection strings, or destructive inputs. Tag synthetic staging records with `prismiq-test-<timestamp>`.

| Field Type | Format-Valid, Impossible / Implausible Values | Boundary Values to Probe | Common Vibe-Code Bug |
| --- | --- | --- | --- |
| **Birth Year / DOB** | Year `1`, `0`, `1800`, tomorrow / future date (`2099-01-01`), age `< 0` | Exact min age cutoff (e.g., 13th/18th birthday ±1 day), leap day `2024-02-29`, non-leap `2025-02-29` | Checks numeric/date format only; accepts and persists year `1` or future DOB |
| **Dates & Scheduling** | End date before start date, appointment in the past, duration `0` or `-30` min | Month end (`30`/`31`), DST spring-forward/fall-back hour, timezone offset flip (UTC vs local) | Off-by-one day shift, negative duration, `Invalid Date` saved to DB |
| **Money / Price / Discount** | Negative price (`-10.00`), discount `> 100%` (e.g., `150%`), refund `> paid amount`, `NaN` | `0`, `0.00`, `0.01`, `0.001` (3 decimals), `999999999.99`, floating-point `0.1 + 0.2` | Free/negative totals, float rounding drift (`$19.990000000000002`), client-only price trust |
| **Quantity / Count / Seats** | `0`, `-1`, fractional count (`1.5` items), count exceeding stock/seat limit | `1`, exact stock/limit, limit `+ 1`, empty string `""` | Allows `0`/negative order quantities or silently coerces to `NaN`/`0` |
| **Percentages / Ratings** | `-5%`, `101%`, star rating `0` or `6` (on a 1–5 scale) | `0%`, `100%`, `1`, `5` | Unclamped progress bars or invalid ratings accepted by API |
| **Name / Text Fields** | Whitespace-only (`"   "`), digits-only where disallowed, zero-width space | 1 char, max length, max length `+ 1`, accented/Unicode (`José`, `日本語`), RTL (`مرحبا`), emoji | `.trim()` missing, layout overflow, broken truncation or UTF-8 corruption |
| **Email / Phone / URL** | Missing domain part, internal whitespace, trailing dot, phone `0000000000` / 3 digits, non-HTTP scheme typo (`htp://`) | `+alias@domain.com`, uppercase email (`USER@EXAMPLE.COM`), international E.164 (`+91...`) | Duplicate accounts due to missing case normalization; overly strict regex rejecting valid emails |
| **Address / Postal / Tax ID** | All zeros (`00000`), negative ZIP, country/state mismatch | Leading zeros (`01234`), alphanumeric postal codes (UK/CA) | Strips leading zero when stored as integer instead of string |
| **IDs / Slugs / Handles** | Reserved words (`admin`, `api`, `new`), spaces/uppercase where lowercase required, nonexistent valid-format ID | Very short (1 char), max length, duplicate existing slug | Route collision, unhandled 500 instead of 404, silent overwrite |
| **Pagination / Search / Filter** | `page=0`, `page=-1`, `limit=0`, `limit=999999`, `min > max` price filter | `page=1`, last page `+ 1`, empty search `""`, query with `%` or `_` | Unbounded DB query, blank crash on out-of-range page, broken sort order |
| **State / Workflow Transitions** | Skip required step (e.g., pay → shipped without paid), submit empty multi-step form, edit locked/archived record | Rapid double-click submit, refresh mid-flow, browser Back after submit | Duplicate records, stuck spinner, stale client state after mutation |
| **File Upload (Metadata)** | Wrong extension renamed, 0-byte empty file, huge filename | Exact max size, max size `+ 1 byte`, spaces/Unicode in filename | UI hangs silently or exposes raw server path on rejection |

## How to Report Findings
- Tag each test case's `polarity` as **`Semantic-Impossible`** (for format-valid impossible values) or **`Boundary`** (for min/max/off-by-one checks).
- If the client rejects the value but the API accepts it (or vice versa), report **one** deduplicated `DEF-XXX` linking both the UI `TC-ID` and the API `TC-ID`, and note the client/server parity gap.
- Severity guidance: silently accepting impossible values in **financial, auth, age/compliance, or core data** fields is typically **`High`**; cosmetic/low-impact fields are typically **`Medium`**.
