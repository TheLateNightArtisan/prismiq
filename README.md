<p align="center">
  <img src="assets/prismiq-cover.jpg" alt="prismiq — QA, UI & Hygiene Testing for Vibe-Coded Apps" width="100%" />
</p>

<p align="center">
  <img src="assets/prismiq-logo.svg" alt="prismiq logo" width="84" />
</p>

<h1 align="center">prismiq</h1>

<p align="center">
  <strong>QA, UI, Content &amp; Hygiene Testing Skill for Vibe-Coded Apps, APKs, Websites &amp; Codebases.</strong><br/>
  Generates structured Markdown reports with screenshots, Expected vs. Observed test cases, and post-login testing.
</p>

---

## What It Does

`prismiq` turns a single prompt into a thorough, defensive QA pass across:

- **Android APKs** (`.apk`) — manifest/permission hygiene, `adb logcat` checks, UI flows, and device/emulator screenshots
- **Websites & Web Apps** — desktop & mobile viewport screenshots, broken links/assets, console/network errors, headers/TLS/cookies
- **Codebases & Repositories** — build/lint/test runs, redacted secret scan, validation/auth hygiene, placeholder/TODO copy, plus live UI checks when runnable

### Built for Vibe-Coded Apps
Catches the classic issues left behind in rapidly shipped / AI-built apps:
- Dead buttons, stubbed handlers, and leftover mock data
- Unreplaced placeholder copy (`Acme`, `John Doe`, `Lorem ipsum`, `TODO`)
- Missing loading, empty, and error states
- Fragile forms (no validation, double-submit bugs, silent failures)
- Half-wired auth (accessible protected routes, broken logout/redirects)
- Responsive breakage on mobile widths & uncaught console errors
- Leftover debug flags, staging URLs, or accidentally exposed keys (redacted in reports)

### Pause-and-Ask Post-Login Testing
`prismiq` tests all **pre-login / public** screens first. When it hits a login, signup, 2FA/OTP, SSO, or CAPTCHA wall:
1. It saves pre-login findings and screenshots.
2. It **pauses and asks you** to complete login or provide approved staging/test access.
3. Once signed in, it **resumes in the same report** and tests post-login screens and flows.

---

## Install

Clone or copy this folder into your skills directory:

```bash
# Global (all projects)
mkdir -p ~/.gemini/config/skills/prismiq
cp SKILL.md ~/.gemini/config/skills/prismiq/SKILL.md

# Single workspace/project
mkdir -p .agents/skills/prismiq
cp SKILL.md .agents/skills/prismiq/SKILL.md
```

---

## Usage (Simple Prompts)

```text
Run prismiq on https://example.com and generate a full QA report with desktop and mobile screenshots. Ask me if login is needed so you can test after-login flows too.
```

```text
Use prismiq on /path/to/app.apk focusing on UI, copy/typos, vibe-code bugs, and post-login flows.
```

```text
Run prismiq on this repo, check the code and tests, and launch the app to capture UI/content screenshots.
```

---

## Output Report Structure

Each run produces `qa_report/report.md` and `qa_report/screenshots/` (see a synthetic [sample report](examples/sample-report.md)):
1. **Test Summary** — target info, environment, auth coverage (pre-login vs. post-login), pass/fail/blocked counts
2. **Executive Summary & Top Issues** — sorted by severity (`Critical`, `High`, `Medium`, `Low`, `Info`)
3. **Detailed Test Cases** — Steps, **Expected vs. Observed**, Status, Severity, and embedded screenshots
4. **Vibe-Code, UI, Responsive & Content Issues** — dead/mocked flows, layout bugs, typos, accessibility gaps
5. **Static, Configuration & Code Hygiene Checklist**
6. **Recommended Fixes & Next Steps**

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
- Strictly defensive and QA-focused: no exploit payloads, no auth/2FA/CAPTCHA bypassing, and all discovered secrets are redacted.

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
