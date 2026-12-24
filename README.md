# bulwark

A small MicroPython UI toolkit for framebuffer displays: widgets keep
their state, render into a framebuffer, and the framebuffer goes to
whatever driver you plug in. Keys and buttons for input.

## Layout

- `docs/design.md` — interface spec (Display, Input, Surface, Widget, App)
- `src/bulwark/` — the library (micropython dialect)
- `ports/` — platform glue (unix/SDL display + keys, board wrappers)

## Action Items

- [ ] Decide whether `Color` stays a full class or reverts to plain
      `(r,g,b)` tuples + a `pack()` function — a class only earns its
      weight if we add color math (`blend`/`dim`) for theming; see
      `src/bulwark/colors.py`
