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
#    File:    colors.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  Color type + named default colors for bulwark.
"""`Color` plus the named default palette.

API edges take `Color` instances (or plain `(r,g,b)` tuples, which a
Surface accepts for convenience); packing to the display format
happens at write time, never in widgets.

Two layers of names:

- Common colors: `BLACK`, `WHITE`, `RED`, ... (the usual suspects)
- Semantic theme slots: `BG`, `FG`, `ACCENT`, `MUTED`, `WARN`,
  `ERROR` — what widgets should use so a theme can restyle the whole
  app by rebinding this module's names.
"""


class Color:
    """An (r,g,b) color with format packing.

    Tuple-compatible: `*c` unpacking, `c[0]`, `len(c)` all behave like
    a 3-tuple, so `Surface.pack(*c)` keeps working and `Color` drops
    into the same API slots a tuple would.
    """

    __slots__ = ("r", "g", "b")

    def __init__(self, r: int, g: int, b: int) -> None:
        self.r = r
        self.g = g
        self.b = b

    def pack(self, fmt: str = "rgb565") -> int:
        """Pack to a display-format int.

        Args:
            fmt: pixel format name; only ``"rgb565"`` for now.

        Returns:
            The packed pixel value (RGB565: RRRRRGGGGGGBBBBB).

        Raises:
            ValueError: unsupported ``fmt``.
        """
        if fmt != "rgb565":
            raise ValueError("Color.pack: only 'rgb565' supported")
        return ((self.r & 0xF8) << 8) | ((self.g & 0xFC) << 3) \
            | (self.b >> 3)

    @staticmethod
    def lerp(a, b, t: float) -> "Color":
        """Linear blend between two colors.

        Args:
            a: start `Color` (or (r,g,b) tuple).
            b: end `Color` (or (r,g,b) tuple).
            t: blend position, 0.0 = ``a`` .. 1.0 = ``b``.

        Returns:
            A new `Color` with each channel interpolated and
            truncated to int.
        """
        ar, ag, ab = a
        br, bg, bb = b
        return Color(int(ar + (br - ar) * t),
                     int(ag + (bg - ag) * t),
                     int(ab + (bb - ab) * t))

    def __iter__(self):
        yield self.r
        yield self.g
        yield self.b

    def __getitem__(self, i: int) -> int:
        return (self.r, self.g, self.b)[i]

    def __len__(self) -> int:
        return 3

    def __eq__(self, other) -> bool:
        if isinstance(other, Color):
            return (self.r, self.g, self.b) == (other.r, other.g, other.b)
        if isinstance(other, tuple):
            return (self.r, self.g, self.b) == tuple(other)
        return NotImplemented

    def __repr__(self) -> str:
        return "Color({}, {}, {})".format(self.r, self.g, self.b)


#  Common colors
BLACK   = Color(0, 0, 0)
WHITE   = Color(255, 255, 255)
RED     = Color(255, 0, 0)
GREEN   = Color(0, 200, 0)
BLUE    = Color(60, 120, 235)
CYAN    = Color(88, 209, 235)
MAGENTA = Color(200, 60, 200)
YELLOW  = Color(235, 220, 60)
ORANGE  = Color(255, 160, 60)
GRAY    = Color(128, 128, 128)

#  Semantic theme slots (overboard-ish defaults). Each slot is its
#  own Color object - never an alias of a base color - so a theme can
#  mutate a slot's r/g/b in place without recoloring the base table.
BG      = Color(24, 24, 40)          # app background
FG      = Color(235, 235, 245)       # primary text/borders
ACCENT  = Color(88, 209, 235)        # rules, highlights, cursor
MUTED   = Color(130, 130, 150)       # dimmed text/inactive chrome
WARN    = Color(255, 160, 60)        # warnings, prompt markers
ERROR   = Color(255, 0, 0)           # errors
CURSOR_BG = Color(36, 40, 62)        # caret cell background (lifted BG)
