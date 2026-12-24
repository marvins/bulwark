# bulwark

A small MicroPython UI toolkit for framebuffer displays: widgets keep
their state, render into a framebuffer, and the framebuffer goes to
whatever driver you plug in. Keys and buttons for input.

## Layout

- `docs/design.md` — interface spec (Display, Input, Surface, Widget, App)
- `src/bulwark/` — the library (micropython dialect)
- `ports/` — platform glue (unix/SDL display + keys, board wrappers)

## Action Items

- [ ] **1 — Expand `samples/` with per-feature demos**
  - [x] 1.1 `03_widget_tour` — one static frame showing every widget:
        `Panel` variants, `Label` at several `scale`s, nested stacks
  - [ ] 1.2 `04_menu_nav` — selectable list menu; up/down moves a
        highlight, Enter selects — exercises focus dispatch
  - [ ] 1.3 `05_form` — several `Text_Input` fields; Tab/Shift-Tab
        focus cycling, Enter commits all — exercises `focus_next()`
  - [ ] 1.4 `06_log_view` — scrollable log of text lines;
        PageUp/PageDown + arrows — exercises `Surface.scroll`
  - [ ] 1.5 `07_paint` — arrow-key pixel cursor drawing into the
        framebuffer — exercises per-pixel ops + key repeat
- [ ] **2 — `04_font_viewer` sample**: a `Panel` preview of a
      character set plus controls (font size, bold/italic, style,
      color); `Tab_View` per charset (letters, numbers, greek,
      symbols)
  - [x] 2.1 Text attributes — `Vector_Font.draw(bold=, italic=)`
        landed; builtin `text()` stays plain-only
  - [x] 2.2 Extended charset data — `fonts/hershey.py` ported from
        overboard (SIMPLEX ASCII + lowercase GREEK); uppercase greek
        + math-symbol glyphs still needed
  - [ ] 2.3 A controls widget for the options list — e.g. `Select`
        (arrows cycle a value: size/color/style) or checkbox rows;
        only `Text_Input` is interactive today
- [ ] **3 — Decide whether `Color` stays a full class or reverts to
      plain `(r,g,b)` tuples + a `pack()` function** — a class only
      earns its weight if we add color math (`lerp` landed, but
      `blend`/`dim` for theming would settle it); see
      `src/bulwark/colors.py`
