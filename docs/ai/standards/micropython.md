# MicroPython standards

Scope: all of `src/bulwark/`, `ports/`, and `samples/` — everything
in this repo is intended to run under MicroPython. Host-side tooling
(scripts, doc generators) may use modern CPython.

## Where things live

- `src/bulwark/` — the library: `surface`, `events`, `widgets`, etc.
  Pure MicroPython, duck-typed against `docs/design.md`.
- `ports/` — platform glue: display/input wrappers and any user C
  modules (each with a `micropython.mk`; see
  [c.md](c.md) for the `SRC_USERMOD`/`CFLAGS_USERMOD` pattern).
- `samples/` — runnable conformance examples; `samples/01_hello/main.py`
  exercises Surface + a PPM `Display` on the unix port with zero
  hardware.
- `docs/design.md` — the interface spec the code conforms to.
- Consumers run it via their own toolchain (e.g. overboard_tui's
  `scripts/run.sh` with `lib/bulwark/src` on `MICROPYPATH`, or `mip`
  install).

## Language subset — what does NOT exist

Write device-bound code as a MicroPython dialect, not CPython:

- **No `dataclasses`, no `enum`, no `pathlib`.** Use plain classes,
  tuples-of-constants, and string paths.
- **No multiple inheritance, no `__slots__`, limited metaclass support.**
- **No `typing` enforcement** — annotations in signatures are parsed
  but meaningless; never rely on them at runtime.
- Reduced stdlib: `os` is `uos`-style (listdir/stat/mkdir/remove —
  no `os.path`), `re` is `ure` (subset), `collections` is
  deque/OrderedDict/namedtuple only. No `subprocess`, `threading`,
  `logging`, `importlib`, `venv`, `pip` (use `mpremote`/`mip` on
  hardware).
- Time API differs: `time.sleep_ms()`, `time.ticks_ms()` +
  `time.ticks_diff()` (wrap-safe), and epoch varies by port — don't
  hardcode epoch assumptions.
- Identity vs equality: small-int/string interning is not guaranteed —
  compare with `==`, not `is`.
- Exception hierarchy and messages differ subtly; catch broad
  `Exception` at real boundaries, not specific CPython-only types.

## Performance & memory model

- Heaps are tiny by CPython standards (even the unix port defaults to
  a fixed heap; grow with `-X heapsize=...`). Prefer `bytearray` +
  `memoryview` over list-of-int buffers; the display path is one
  `width*height*3` `bytearray` per frame.
- Use `micropython.const()` for true compile-time constants instead of
  module-level ints that allocate.
- `framebuf` (stdlib) is the driver-facing buffer contract —
  `Surface.view()` hands one to `Display.present()`; default format is
  RGB565 (see `docs/design.md`).
- `@micropython.native` / `@micropython.viper` decorators are available
  for hot loops; don't sprinkle them speculatively, add when profiling
  shows a need.

## User C modules

- Register with `MP_REGISTER_MODULE(MP_QSTR_name, module)`; QSTRs are
  harvested from `MP_QSTR_*` tokens in usermod sources.
- Parse args with `mp_arg_parse_all` + `mp_arg_t` tables (see
  `sdl_display_module.c`); use `MP_ARG_INT`/`MP_ARG_OBJ`, never raw
  positional unpacking for optional params.
- New modules land in `ports/<name>/` with a `micropython.mk`; a
  matching `micropython.cmake` will be needed when cmake ports
  (rp2/esp32) arrive — write the `.mk` first, mirror later.
- Vendor deps via `pkg-config`/`$(shell ...)` in the `.mk`.

## Testing & verification

- `samples/` are the headless dev loop — run any of them under the
  unix port binary and eyeball the output (`hello.py` emits a PPM).
- There is no CPython test path that validates MicroPython
  compatibility; run samples under an actual MicroPython build.
- Port differences are real: verify on the actual target arch before
  assuming behavior; unix-port green does not imply rp2 green.
