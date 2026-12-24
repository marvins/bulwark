# Python standards

- **Baseline: MicroPython** — this project's code runs under
  MicroPython; [micropython.md](micropython.md) defines the dialect
  (no dataclasses/enum/`pathlib`). Type annotations are decorative
  only; never rely on them at runtime. Host-side tooling (build
  scripts, doc generators) may use modern CPython freely.
- **Annotate method signatures and document outputs** — every public
  method gets typed parameters and a `->` return annotation, plus a
  `Returns:`/`Raises:` docstring section. MicroPython compiles them
  away; they exist for IDEs, type checkers, LLMs, and readers.
- Executable Python scripts start with `#!/usr/bin/env python3`. Use the
  repository's Terminus IP banner and file metadata for new source files;
  preserve existing attribution and comments.
- Group imports in this order: standard library, third-party packages, then
  project modules. Alphabetize within each group unless a dependency requires
  a different order. Label groups (e.g. `#  Python Standard Libraries`,
  `#  Third-Party Libraries`, `#  Project Modules`) and do not create empty
  groups.
- Naming convention: `Snake_Case` (capitalized snake, a project convention
  over PEP 8 `CapWords`) for classes, types, and type aliases
  (`class Layout_Engine`); `snake_case` for functions, methods, variables,
  and modules; `SCREAMING_SNAKE_CASE` for module-level constants; leading
  underscore for private members. Acronyms in class names stay fully
  uppercase (`SDL_Display`, `RGB_Buffer`).
- **Docstring standard — every method documents its contract:**
  - Modules get a one-paragraph docstring (purpose + non-obvious conventions).
  - Classes get a docstring covering responsibility and invariants
    (ownership, units, coordinate spaces).
  - Public methods/functions get a summary line plus `Args:`/`Returns:`/
    `Raises:` sections in Google style — name types and edge cases, not just
    names.
  - `async def` docstrings state what is awaited and what happens on
    timeout/cancellation when not obvious; document whether callbacks may be
    sync or coroutine.
  - Private helpers may use a single-line docstring, but still get one — no
    undocumented defs.
- Resolve resource paths explicitly — MicroPython has no `pathlib`
  and a limited `os`; pass paths in from the caller rather than
  assuming cwd or a home dir.
- Handle failures at useful boundaries; do not wrap every expression in a
  broad catch. Match the surrounding module's error style.
- Keep argument parsing, orchestration, and reusable logic separate.
- 4-space indentation, 100-character line limit, PEP 8 otherwise.

## New file header template

```python
#
############################# INTELLECTUAL PROPERTY RIGHTS #############################
##                                                                                    ##
##                          Copyright (c) 2026 Terminus LLC                           ##
##                                All Rights Reserved.                                ##
##                                                                                    ##
##              Use of this source code is governed by the MIT License.               ##
##                        See LICENSE in the repository root.                         ##
##                                                                                    ##
############################# INTELLECTUAL PROPERTY RIGHTS #############################
#
#    File:    name.py
#    Author:  Marvin Smith
#    Date:    M/D/YYYY
#
#    Purpose:  What this file does

"""Module docstring."""

#  Python Standard Libraries
import logging
from pathlib import Path

#  Third-Party Libraries
import framebuf

#  Project Modules
from bulwark.surface import Surface
```
