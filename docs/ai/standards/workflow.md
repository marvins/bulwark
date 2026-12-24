# Engineering workflow

- Read the repository's rules, neighboring code, and relevant tests before
  editing. Preserve project-specific behavior and existing public APIs unless
  the task requires changes.
- Keep changes scoped. Do not reformat unrelated code, discard local work, or
  replace project-specific rules during common-rule updates.
- Preserve existing copyright/license banners and comments. New source files
  use the Terminus banner and file metadata with accurate dates and
  attribution, not copied example names or years.
- Use the shared environment: `venv/` at the repo root, created by
  `scripts/create_venv.sh`, with the package installed editable.
- Reproduce failures before fixing them. Verify changes through Textual's
  headless `app.run_test()` pilot harness — render the widget, capture the
  framebuffer, and assert on pixel content rather than trusting "it ran".
- Verify relevant checks and `git diff --check`; report the platform /
  configuration tested and anything not verified. Do not describe mocked
  runs as real runs.
- Keep dependency pins consistent; verify which source/package revisions a
  build actually consumes. Prefer versions published at least 7 days ago for
  new dependencies.
- Never commit credentials, caches, generated binaries, runtime data, or test
  output. Do not commit or push unless requested.
- When porting behavior from the C++ `overboard` repo, check the corresponding
  `src/` tree for the original implementation before inventing semantics —
  this repo mirrors its architecture, so matching structure aids the port.
