# Changelog

## [0.3.2] - 2026-12-26

### Added

- **`CURSOR_BG` theme slot** — a slightly-lifted background shade for
  block-caret cells; themeable via `ui.theme.cursor_bg`.

### Fixed

- **Half-advance bug in `Vector_Font`** — the Hershey table's `o`
  field is the glyph half-advance (design cell is `2*o` wide), but
  `text_width()`/`draw()` advanced only `o`, overlapping every glyph
  pair by half its cell (visible as "4ac" colliding in math-viz).
- **Theme slots aliased base colors** — `ACCENT`/`WARN`/`ERROR`
  shared the `CYAN`/`ORANGE`/`RED` `Color` objects, so mutating a
  slot recolored the base table. Slots are now distinct objects so
  themes can mutate r/g/b in place.

## [0.3.1] - 2026-12-24


### Added

- **``±`` (plus-minus) glyph** in the Hershey `SIMPLEX` table — the
  first math symbol beyond ASCII; used by overboard's math-viz.

## [0.3.0] - 2026-12-24

### Added

- `Vector_Font` + `bulwark/fonts/hershey.py` — per-codepoint vector
  stroke font (ASCII + lowercase greek); `bold`/`italic` styling,
  arbitrary scale, tofu fallback for missing codepoints
- `Surface` clipping — `set_clip`/`clear_clip`; `pixel`, `fill_rect`,
  `rect`, `line`, `text` honor it (mask/Bresenham fallback paths)
- `Panel` scrolling — content taller than the inner rect gets a
  scrollbar + arrow/PageUp/PageDown keys; panel becomes focusable
  when overflowing; `content_size(w)` child hint
- `samples/04_font_viewer/` — charset inspector: Tab_View charsets,
  scale/color/font/bold/italic keys; greek+math tabs
- `test/test_font.py`

## [0.2.1] - 2026-12-23

### Added

- `Tab_View` — named frames behind a tab bar; horizontal (top) or
  vertical (left); arrows rotate tabs, other keys forward to the
  active frame; 7x7 shrunken tab font + per-tab muted borders
- `samples/03_widget_tour/` — widget gallery as `Tab_View` frames;
  nested `Tab_View`, live `Text_Input` in a tab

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

