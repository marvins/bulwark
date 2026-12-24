# bulwark

A small MicroPython UI toolkit for framebuffer displays: retained
widget tree → box-tree layout → pixel-format `Surface` → duck-typed
`Display`/`Input` HAL. Keys-and-buttons first; LCD-class targets
(RP2040/PicoCalc) and the MicroPython unix port.

## Status

Design-phase. The interface spec is
[docs/design.md](docs/design.md) — conforming drivers, inputs,
surfaces, and widgets are interchangeable ("just work"); adapters can
bridge foreign stacks like LVGL.

## Layout (planned)

- `docs/design.md` — interface spec (Display, Input, Surface, Widget, App)
- `src/bulwark/` — the library (micropython dialect)
- `ports/` — platform glue (unix/SDL display + keys, board wrappers)
