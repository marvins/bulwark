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
#    File:    sdl.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark SDL_Input - keys from the sdl_display module.
"""bulwark `SDL_Input` - adapts the `sdl_display` user C module's
``poll()`` (int key codes) to `KeyEvent`s.

Key codes: ``0`` none, ``-1`` window-close, ASCII values for
printable keys, SDL2 scancode-based keysyms (``1<<30 | scancode``)
for navigation keys. Unknown codes are dropped.
"""

#  Project Modules
from ..events import Key, KeyEvent

# SDL2 keysyms for navigation keys: SDL_SCANCODE_* | (1 << 30).
_KMOD = 1 << 30
_KEY_MAP = {
    8:            Key.BACKSPACE,
    9:            Key.TAB,
    13:           Key.ENTER,
    27:           Key.ESCAPE,
    127:          Key.DELETE,
    _KMOD | 74:   Key.HOME,
    _KMOD | 75:   Key.PAGE_UP,
    _KMOD | 76:   Key.DELETE,
    _KMOD | 77:   Key.END,
    _KMOD | 78:   Key.PAGE_DOWN,
    _KMOD | 79:   Key.RIGHT,
    _KMOD | 80:   Key.LEFT,
    _KMOD | 81:   Key.DOWN,
    _KMOD | 82:   Key.UP,
}


class SDL_Input:
    """Keyboard input via `sdl_display.poll()`.

    Requires a build with the ``sdl_display`` user module and a live
    `sdl_display.init()`.
    """

    def __init__(self) -> None:
        """Bind to the sdl_display module."""
        import sdl_display
        self._sdl = sdl_display

    def poll(self):
        """Return the next `KeyEvent`, or None if nothing pending."""
        while True:
            code = self._sdl.poll()
            if code == 0:
                return None
            if code < 0:
                return KeyEvent(Key.QUIT)
            if 32 <= code <= 126:
                return KeyEvent(chr(code))
            if code in _KEY_MAP:
                return KeyEvent(_KEY_MAP[code])
            # Unknown key code - keep draining rather than wedge the
            # queue.
