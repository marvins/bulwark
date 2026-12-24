# Bulwark — Design

Bulwark is a small MicroPython UI toolkit: a retained widget tree whose
widgets emit box-subtrees, rasterized by a shared layout engine into a
pixel-format-policy framebuffer, flushed through a duck-typed display
HAL. It targets microcontrollers (RP2040/PicoCalc-class hardware) and
the MicroPython unix port for development.

## Goals

- **App-shell vocabulary** — header/status bars, scrollable
  transcript, text input, pixel canvas — not a general touch toolkit.
- **Spec-first** — the Interface below is the contract. Conforming
  drivers, inputs, surfaces, and widgets are interchangeable without
  code changes; conforming adapters make foreign stacks (e.g. LVGL)
  "just work".
- **Pure MicroPython core** — no dataclasses, no enum, no ABCs.
  Everything is duck-typed against this document.
- **Drivers own transport** — bulwark never writes device drivers;
  it hands a `framebuf`-compatible view to whatever the board vendor
  or community already ships.

## Non-goals

- CSS/theming engines, compositors, dirty-region tracking (v1).
- Touch-first widgets (menus, sliders, dialogs) — input is
  keys/buttons until a use case appears.
- Real-time rendering — a calculator UI repaints on state change.

## Architecture

```mermaid
flowchart TD
    subgraph input_path["Input path"]
        HW[keys / buttons] --> POLL["Input.poll()"]
        POLL --> DISP["Screen dispatch"]
        DISP --> KEY["Widget.on_key()"]
    end

    subgraph render_path["Render path"]
        WT[widget tree] --> RND["Widget.render()"]
        RND --> BT[box tree]
        BT --> ENG[Layout_Engine]
        ENG --> FB["Surface / FrameBuffer(fmt)"]
    end

    KEY -->|state change, mark dirty| RND
    FB -->|view| VBUF["framebuf.FrameBuffer"]
    VBUF --> PRES["Display.present(fb)"]
    PRES --> OUT["LCD / SDL window"]
```

## Interface

Versioned as `bulwark.INTERFACE_VERSION` (currently `1`). Breaking a
rule here is a spec change; additive changes bump minor.

### Conventions

- **Duck typing only** — no `abc`, no registration; an object conforms
  by providing the listed names. A `//` comment marks each member
  Required or Optional.
- **Units** are physical pixels. Origin is top-left; `x` right, `y`
  down. Rects are `(x, y, w, h)` tuples.
- **Colors** are `(r, g, b)` tuples of ints `0..255` at every API
  boundary; packing to the surface format happens at write time, never
  in widgets.
- **Errors** raise `ValueError` for contract violations (bad rect,
  wrong buffer size), `RuntimeError` for driver/transport failures.
- **Dialect** is the MicroPython subset: no `dataclasses`, `enum`,
  `pathlib`, `typing` reliance, or multiple inheritance.

### 1. `Display` — output HAL

The transport end. One instance per screen.

```python
display.width          # Required int — physical pixels
display.height         # Required int
display.fmt            # Required str — "rgb565" | "rgb24" | "mono_hlsb"

display.present(fb)    # Required — flush a Surface (or its buf view)
                       # to hardware. May block (vsync/DMA).
display.deinit()       # Optional — release resources; called on exit.
```

`present()` accepts anything exposing `.buf` (bytes-like,
`width*height*bpp` tightly packed) OR a `framebuf.FrameBuffer`.
Implementations: `sdl_display` wrapper (unix), thin wrappers over
stock `st7789`-family drivers (boards).

### 2. `Input` — event source

```python
input.poll()           # Required — return the next KeyEvent, or None.
                       # Non-blocking; the App calls it each tick.
input.wait(timeout_ms) # Optional — blocking poll for idle loops.
input.deinit()         # Optional
```

`KeyEvent` is a small object (or named-tuple-like) with:

```python
event.key              # str — see key vocabulary below
event.kind             # "down" | "up" | "repeat"  (v1 apps may treat
                       #   non-"down" as no-op)
event.mods             # frozenset|tuple of {"shift","ctrl","alt"} —
                       # may be empty
```

Standard key vocabulary (implementations map platform keys onto these):

- Printable characters as themselves: `"a"`, `"1"`, `"+"`, `" "`
- `"enter"`, `"esc"`, `"tab"`, `"backspace"`, `"del"`
- `"up"`, `"down"`, `"left"`, `"right"`
- `"home"`, `"end"`, `"pageup"`, `"pagedown"`
- `"f1"` … `"f12"`

### 3. `Surface` — the framebuffer widget-facing target

The drawing API widgets see. RGB565 is the default `fmt`; a conforming
Surface MUST provide a `framebuf`-compatible view.

```python
fb = Surface(width, height, fmt="rgb565")

fb.width / fb.height   # Required ints
fb.fmt                 # Required str
fb.buf                 # Required bytearray (viewable; may be the
                       #  backing of view())
fb.pitch               # Required int — bytes per row

fb.pack(r, g, b)       # Required -> int — format-packed pixel
fb.pixel(x, y, color)  # Required — color is (r,g,b) tuple OR packed
fb.fill_rect(x,y,w,h,color)   # Required
fb.line(x0,y0,x1,y1,color)    # Required
fb.rect(x,y,w,h,color)        # Required — outline only
fb.blit(src, x, y)     # Required — draw another Surface (or framebuf
                       #  view) at offset; key/transparent handling TBD
fb.scroll(dx, dy)      # Required — hardware-style shift; vacated
                       #  region is undefined
fb.view()              # Required -> framebuf.FrameBuffer — the object
                       #  handed to Display.present() / drivers
fb.get_pixel(x, y)     # Optional -> packed int
fb.circle / fb.text    # Optional conveniences; widgets may feature-
                       # check before using
```

Rationale: `view()` is what lets the "drivers own it" rule hold — a
Surface is our API, a `framebuf` is the driver's.

### 4. `Widget` — UI element

```python
w.min_size()           # Required -> (w, h) ints — preferred pixels
w.layout(x, y, w, h)   # Required — assign final rect; widget stores it
w.draw(surface)        # Required — paint inside its assigned rect
                       #  (widgets MUST NOT draw outside it)
w.on_key(event)        # Required -> bool — True = consumed
w.focusable            # Required bool attr
w.focus() / w.blur()   # Optional — focus enter/exit hooks
w.invalidate()         # Optional — mark dirty for partial repaints
w.render()             # Optional -> box-tree node (Layout_Box-ish) —
                       # box-tree widgets let the engine position text/
                       # math instead of hand-drawing
```

Rules:

- `draw()` is only ever called with a `Surface`; widgets that emit box
  trees may implement `render()` instead and let a `Box_Container`
  rasterize them.
- `on_key` returning `False` lets the event propagate to the parent /
  focus next — the only event-routing rule in v1.
- No widget may `present()` — flushing belongs to the App alone.

### 5. `App` / `Screen` — composition root

```python
app = App(root_widget, display, input, fps=30)

app.tick()             # pump input -> dispatch -> repaint if dirty
app.run()              # tick loop until app.quit()
app.quit()             # exit run() after current tick
app.focus(widget)      # set focus chain head (optional manual)
app.screen             # the root Screen (a Widget subclass)
```

`App` owns the full-frame `Surface`, calls `draw()`/`present()`, and
routes `KeyEvent`s to the focused widget (bubble-on-False upward).

## Conformance checklist

An implementation conforms to v1 if it:

- [ ] provides every Required member of the protocols it implements
- [ ] accepts `(r,g,b)` tuples anywhere a color is documented
- [ ] raises only `ValueError`/`RuntimeError` (or subclasses)
- [ ] runs on the unix port **and** on at least one board port without
      source changes
- [ ] performs no I/O or timing dependence outside `Input`/`Display`

## Adapter sketches

- **`sdl_display` → Display:** trivial wrapper — `fmt="rgb565"`,
  `present()` calls the C module; `pump()` becomes `Input.poll()`
  mapping SDL keys onto the vocabulary.
- **`st7789` (russhughes) → Display:** `present()` =
  `blit_buffer`/window write of `fb.view()`; `fmt="rgb565"`.
- **LVGL adapter:** `lv.disp_t` draw-buffer callback → write into a
  bulwark `Surface`; `lv.indev_t` keypad type → `Input`. An LVGL
  screen root becomes a `Widget` whose `draw()` runs
  `lv.timer_handler()` + captures its fb region. Conforming via the
  same two protocols — "just works" because the contract is the seam.

## Open questions

- `blit` key/transparency semantics (needed for cursor/sprites) —
  defer until a widget needs it.
- Partial repaint (`invalidate` + region clip) — v1 is full-frame;
  the Surface interface already supports it.
- uasyncio vs. poll-loop `App.run()` — decided when a second event
  source (timers, animation) justifies it.
- `KeyEvent.mods` representation (tuple vs. small-int bitmask) — pick
  when the first real keyboard driver lands.
- Where `Layout_Engine`/`Layout_Box` live: inside bulwark (ported to
  the mpy dialect) or imported from overboard — probably the former.
