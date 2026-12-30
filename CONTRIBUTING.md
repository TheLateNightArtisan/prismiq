# Contributing to prismiq

Thanks for wanting to improve **prismiq**! Contributions that make QA testing clearer, safer, and more useful for vibe-coded apps, APKs, websites, and codebases are very welcome.

## Ways to Contribute
- Keep `SKILL.md` concise as the routing hub, severity rubric, and verdict contract.
- Add target-specific test procedures and edge cases inside **`workflows/`** (`web-qa.md`, `apk-qa.md`, `codebase-qa.md`, `reporting.md`).
- Refine report structure or defect card fields inside **`templates/`** (`report.md`, `bug-report.md`).
- Expand domain/boundary test inputs in **`references/semantic-inputs.md`**.
- Improve the optional exporter in **`scripts/export_report.py`** while keeping it strictly zero-dependency (Python 3.10+ standard library only).
- Share sanitized example reports/JSON in `examples/` or report issues via GitHub Issues.

## Guidelines
1. **Strictly defensive and QA-focused**: Do not add exploit payloads, offensive tooling, or auth/2FA/CAPTCHA/SSL-pinning/root-detection bypass steps.
2. **Progressive disclosure**: Put detailed platform/tool commands in `workflows/` and input lookup tables in `references/`, not inline in `SKILL.md`.
3. **Zero dependencies**: `scripts/export_report.py` and `tests/test_export_report.py` must stay Python 3.10+ stdlib only, keep CSV formula-injection escaping and HTML escaping intact, and remain optional.
4. **Template consistency**: If you change `qa_report/results.json` fields, enums, or verdict rules, update `SKILL.md`, `workflows/reporting.md`, `templates/report.md`, `examples/sample-results.json`, and `scripts/export_report.py` together.
5. **Preserve brand assets**: Keep `assets/` intact and follow the palette documented in `README.md`.
6. **Verify changes**: Run `python3 -B -m unittest discover -s tests -v` before opening a Pull Request.
