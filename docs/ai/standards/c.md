# C standards

Scope: C sources under `ports/` — MicroPython user modules and the
shared `display_config.h`. (If the project later hosts plain C for the
host tooling, the same rules apply.)

## Dialect & flags

- **C99 with GNU extensions** (`-std=gnu99`): the MicroPython make
  ports compile with gnu99 + `-Wall -Werror -Wextra`, so warnings are
  build failures. Write portable C99; avoid C11+ features
  (`_Generic`, `_Static_assert` is fine via `MP_STATIC_ASSERT` instead).
- No VLAs, no `alloca`, no unbounded stack arrays — targets are
  microcontrollers.
- Keep sources deterministic about width: `stdint.h`/`stdbool.h`
  types where size matters; `mp_int_t`/`mp_uint_t`/`mp_obj_t` for the
  MicroPython boundary.

## File header

C sources use the Terminus banner wrapped in `/* ... */`, with the
`File:`/`Author:`/`Date:`/`Purpose:` metadata as `//` lines inside the
block (same template as Python, different comment syntax). The block
MUST be closed with `*/` before the first `#include` — an unterminated
`/*` breaks the build (this is caught by clang `-E` during qstr
generation, not by a friendly error).

```c
/*
############################# INTELLECTUAL PROPERTY RIGHTS #############################
##                                                                                    ##
##                          Copyright (c) 2026 Terminus LLC                           ##
##                                All Rights Reserved.                                ##
##                                                                                    ##
##              Use of this source code is governed by the MIT License.               ##
##                        See LICENSE in the repository root.                         ##
##                                                                                    ##
############################# INTELLECTUAL PROPERTY RIGHTS #############################
//
//    File:    name.c
//    Author:  Marvin Smith
//    Date:    M/D/YYYY
//
//    Purpose:  What this file does
//
//    (Optional: longer design notes - invariants, coordinate spaces,
//    ownership rules, lifecycle.)
*/
//  C/C++ Standard Libraries
#include <string.h>

//  Third-Party Libraries
#include "py/mphal.h"
#include "py/runtime.h"
#include <SDL.h>

//  Project Libraries
#include "display_config.h"
```

Group `#include`s in this order — C/C++ standard library, third-party
(MicroPython `py/*`, SDL, vendor), then project headers — mirroring
the Python import convention. Label each group with a `//` comment
and alphabetize within it (case-insensitive); do not create empty
groups.

## Naming & structure

- `snake_case` for functions, variables, macros-lower; `UPPER_CASE`
  for `#define`/`enum` constants.
- MicroPython-facing functions: `mod_<module>_<fn>` for the C impl,
  then the matching `MP_DEFINE_CONST_FUN_OBJ_*` object immediately
  after it (grep-ability matters more than header/impl separation at
  this scale).
- File-local state: `static`, prefixed `s_` (`s_window`, `s_pitch`).
  Document ownership/lifecycle near the declarations.
- Function banners follow the bash style: a dashed box with a centered
  Title Case name, plus a short paragraph above it covering the
  contract (args, ownership, failure modes) when non-obvious.

## Error handling

- At the MicroPython boundary, raise — never return a NULL/`mp_obj_t`
  error sentinel: `mp_raise_ValueError`/`mp_raise_msg(&mp_type_RuntimeError, ...)`.
  Use `MP_ERROR_TEXT` for static messages.
- On multi-step init, every failure path must tear down partial state
  (see `sdl_teardown()` in a `ports/` display module); an exception leaving SDL
  objects half-created is a leak.
- Validate buffer sizes against the live driver state
  (`s_pitch * s_height`), not just argument types.

## MicroPython API conventions

- Keyword/optional args: `mp_arg_parse_all` + an `mp_arg_t` table;
  defaults may come from `display_config.h` or `MP_ROM_QSTR`.
- Module constants exported via `MP_ROM_INT`/`MP_ROM_QSTR` in the
  globals table (this is how `sdl_display.WIDTH` reaches Python).
- Register with `MP_REGISTER_MODULE(MP_QSTR_<name>, <module>)`; the
  QSTR is harvested from the source automatically — just use
  `MP_QSTR_<name>` consistently.
- Buffer inputs: `mp_get_buffer_raise(obj, &bi, MP_BUFFER_READ)`;
  don't assume the object is a `bytearray` — accept any bytes-like.
- Use `mp_hal_delay_ms`/`mp_hal_*` for sleeps/time so the module works
  across ports.

## Dependencies & build wiring

- Each module dir gets a `micropython.mk` consumed via
  `USER_C_MODULES=<repo>/ports`; build paths off `$(USERMOD_DIR)`,
  never absolute paths.
- External libs resolve through `pkg-config` in the `.mk` (SDL2
  pattern in `bulwark_sdl/`); the same must hold on Linux (dnf/apt)
  and macOS (Homebrew).
- A matching `micropython.cmake` is added when CMake ports (rp2,
  esp32) come online — keep the `.mk` and `.cmake` in sync when both
  exist.

## Comments

- Explain **why**, not what: lifecycle rules, ownership, coordinate
  spaces, fallback order (accelerated → software renderer), and any
  invariant a future port could break.
- Keep doc comments near the thing they document; the module header
  carries the design-level narrative (API, lifecycle, how it mirrors
  the C++/LCD side).
