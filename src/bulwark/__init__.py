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
#    File:    __init__.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark - a small MicroPython UI toolkit for
#              framebuffer displays. Interface spec: docs/design.md.
"""bulwark - MicroPython UI toolkit.

Top-level package: re-exports the pieces most apps need first
(`Surface`); Display drivers live under `bulwark.display`.

`__version__` mirrors `manifest.py`'s metadata(version=...) and the
top CHANGELOG.md entry — all three bump together (see CLAUDE.md).
"""

__version__ = "0.3.0"

#  Project Modules
from . import colors
from .app import App
from .events import Key, KeyEvent
from .font import Vector_Font
from .surface import Surface

__all__ = ["Surface", "colors", "App", "Key", "KeyEvent", "Vector_Font"]
