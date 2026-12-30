# prismiq QA Skill (Codex / Generic Agent Adapter)

When asked to run QA, UI/visual review, content/copy checks, vibe-code glitch scans, or defensive hygiene audits:

1. Read and follow `SKILL.md` in the installed `prismiq` skill directory (e.g., `.codex/skills/prismiq/SKILL.md` or `~/.codex/skills/prismiq/SKILL.md`).
2. Use progressive disclosure: load only the needed files from `workflows/`, `templates/`, and `references/`.
3. **If this environment is sandboxed** (no browser, no network, or no `adb` emulator):
   - Follow `workflows/sandbox-handoff.md`.
   - Run all available static/codebase/manifest checks without modifying target source code.
   - Mark unexecuted live cases `BLOCKED` / `NOT RUN` (never fabricate `PASS`/`FAIL`) and provide local evidence collection steps in `qa_report/local-evidence-steps.md`.
4. Strictly defensive only: no exploit payloads, no auth/2FA/CAPTCHA/SSL-pinning bypasses, and redact all secrets and PII in `qa_report/`.
