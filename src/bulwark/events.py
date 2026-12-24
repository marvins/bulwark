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
#    File:    events.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark input events - the duck-typed KeyEvent contract.
"""bulwark input events (`docs/design.md` section 2).

`KeyEvent` is intentionally tiny: a ``key`` string, a ``kind``
("down"/"up"/"repeat"), and modifier names. Printable keys carry
their character as ``key``; named keys use the `Key` constants.
"""


class Key:
    """Named key vocabulary (non-printable keys).

    Printable keys don't appear here - their ``KeyEvent.key`` is the
    character itself (``"a"``, ``"5"``, ``" "``).
    """
    UP        = "up"
    DOWN      = "down"
    LEFT      = "left"
    RIGHT     = "right"
    ENTER     = "enter"
    ESCAPE    = "escape"
    TAB       = "tab"
    BACKSPACE = "backspace"
    DELETE    = "delete"
    HOME      = "home"
    END       = "end"
    PAGE_UP   = "page_up"
    PAGE_DOWN = "page_down"
    QUIT      = "quit"      # window-close / app-quit request


class KeyEvent:
    """One key transition.

    Args:
        key:  printable character or a `Key` constant.
        kind: "down" | "up" | "repeat".
        mods: tuple of modifier names ("shift", "ctrl", "alt").
    """

    def __init__(self, key: str, kind: str = "down",
                 mods: tuple = ()) -> None:
        """Create a key event."""
        self.key = key
        self.kind = kind
        self.mods = mods

    def __repr__(self) -> str:
        return "KeyEvent({!r}, kind={!r})".format(self.key, self.kind)
