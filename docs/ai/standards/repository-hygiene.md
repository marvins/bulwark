# Repository hygiene

- Keep generated build trees, compiled artifacts, runtime databases, logs,
  caches, large fixtures, and test artifacts out of source control.
- Add narrowly scoped ignore patterns for artifacts actually produced by the
  project: `__pycache__/`, `*.pyc`, `venv/`, `*.egg-info/`, `build/`, `dist/`,
  `.DS_Store`, tool caches (`.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`).
- Do not blanket-ignore intentionally shared settings, test fixtures, or
  package metadata already tracked by the repository. Preserve existing
  conventions and review the staged diff.
- Never commit credentials, dotenv secrets, or machine-local configuration.
  Prefer ignored local overrides; an example environment file must contain
  placeholders only.
- Ignore rules do not remove already tracked files or make secrets safe.
  Report accidentally tracked sensitive files and obtain approval before
  destructive cleanup or history rewriting.
- Agent-facing documentation uses `CLAUDE.md` at the repo root that references
  shared files under `docs/ai/standards/`; do not duplicate rule content
  across files. Additional machine-triggered rules may live under
  `.devin/rules/` — they link to standards rather than restating them.
- Python virtual environments live at `venv/` — visible, never `.venv/` or
  other hidden directories — created by `scripts/create_venv.sh` and
  gitignored.
