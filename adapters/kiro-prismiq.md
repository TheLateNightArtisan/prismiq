---
inclusion: manual
---
# prismiq — Defensive QA, UI & Hygiene Testing

Use this steering document when the user invokes **prismiq** or requests a structured QA, UI, copy, vibe-code, or defensive hygiene audit.

- **Single source of truth:** Follow `SKILL.md` inside the installed `prismiq` folder (e.g., `.kiro/skills/prismiq/SKILL.md` or `.agents/skills/prismiq/SKILL.md`) and load only the relevant file(s) from `workflows/`, `templates/`, and `references/`.
- **Sandboxed / no browser or emulator:** Load `workflows/sandbox-handoff.md` and run in **Mode C (Sandboxed / Code-Only)**—execute all safe static/codebase checks, mark live cases `BLOCKED` or `NOT RUN`, and generate `qa_report/local-evidence-steps.md` for local evidence collection.
- **Guardrails:** Read-only toward target app source code, strictly defensive (no exploits or auth/2FA/CAPTCHA/SSL-pinning bypasses), execution-only results, redact secrets/PII, write outputs strictly under `qa_report/`.
