# Changelog

## [0.2.0] - 2026-12-23

### Added

- `App` — owns Surface, root, focus, and the tick/run loop
- `events.py` — `KeyEvent` + `Key` vocabulary
- `bulwark.widgets` — `Widget`, `V_Stack`/`H_Stack` (fixed + flex
  layout), `Panel` (border, title row, padding), `Label` (padding +
  integer `scale`), `Text_Input` (editable, focusable)
- `bulwark.input` — `Script_Input` (canned events), `SDL_Input`
  (sdl_display keys)
- `SDL_Display` — `Display` over the `sdl_display` usermod (RGB565)
- `Color.lerp()` — channel-blend gradients; `Surface.text()`
- `samples/02_ui/` — interactive widgets/keyboard demo
- `test/test_widgets.py`; `scripts/run_tests.sh` runner

## [0.1.0] - 2026-12-23

### Added

- Interface spec (`docs/design.md`) — `Display`, `Input`, `Surface`,
  `Widget`, `App` protocols
- `Surface` — RGB565 framebuffer over `framebuf`
- `Color` + named palette (`colors.py`)
- `PPM_Display` — reference `Display`, dumps frames to PPM
- `samples/01_hello/` — runnable unix-port demo
- `manifest.py` + `__version__` — mip/frozen packaging
- Standards + `CLAUDE.md`

