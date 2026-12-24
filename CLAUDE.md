# CLAUDE.md — bulwark

A small MicroPython UI toolkit for framebuffer displays: widgets keep
their state, render into a framebuffer, and the framebuffer goes to
whatever driver you plug in. Keys and buttons for input.

## Standards (read before editing)

- [docs/ai/standards/python.md](docs/ai/standards/python.md) — Terminus IP banner (MIT), import grouping, `Snake_Case` naming, docstring contract
- [docs/ai/standards/micropython.md](docs/ai/standards/micropython.md) — MicroPython dialect rules (no dataclasses/enum/pathlib), framebuf contract, usermod pattern
- [docs/ai/standards/c.md](docs/ai/standards/c.md) — C99/gnu99, banner template, include grouping, `mp_arg_parse_all`/`MP_REGISTER_MODULE` conventions, error/teardown rules
- [docs/ai/standards/bash.md](docs/ai/standards/bash.md) — `set -euo pipefail`, functions + `main`, `BASH_SOURCE` paths
- [docs/ai/standards/markdown.md](docs/ai/standards/markdown.md) — headings/tables spacing, relative links
- [docs/ai/standards/repository-hygiene.md](docs/ai/standards/repository-hygiene.md) — ignore rules, secrets
- [docs/ai/standards/workflow.md](docs/ai/standards/workflow.md) — verification, headless testing, dependency policy

## Layout

- `docs/design.md` — interface spec: duck-typed `Display`, `Input`,
  `Surface`, `Widget`, `App` protocols. The contract everything
  conforms to; keep code and spec in sync.
- `src/bulwark/` — the library (pure MicroPython).
- `ports/` — platform glue: display/input wrappers, user C modules
  (`micropython.mk` per module).
- `samples/` — runnable conformance examples (the dev loop).

## Versioning

- `bulwark.__version__` (`src/bulwark/__init__.py`), `manifest.py`'s
  `metadata(version=...)`, and `CHANGELOG.md`'s top entry are **one
  version** — every bump updates all three in the same change. Never
  bump one without the others.

## Commands

- `scripts/run_tests.sh [--binary PATH]` — run `test/test_*.py` under
  a unix-port micropython (auto-detects the overboard_tui submodule
  build; override with `--binary` or `MICROPY=`)
- Run a sample under a unix-port MicroPython build:
  `micropython samples/01_hello/main.py` (writes `hello.ppm`; e.g. use
  overboard_tui's `lib/micropython/ports/unix/build-standard/micropython`)
- Consumers embed this repo as a submodule or `mip` install; bulwark
  itself has no build step — it's source.

## Architecture context

The render model is retained-widget-tree → `Widget.render()` → box
tree → `Layout_Engine` → `Surface` (RGB565 `framebuf`) →
`Display.present()`. Widgets never call `present()` — the App owns the
flush. Input is a key/button queue (`Input.poll()`); no touch.
Upstream target is `micropython-lib` once the API settles.
