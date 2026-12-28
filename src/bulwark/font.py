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
#    File:    font.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Font contract + Vector_Font - styled unicode
#              text beyond the 8x8 builtin.
"""bulwark `Font` - the pluggable text path.

`Surface.text()` stays the fast ASCII path. `Font` implementations
decode per-codepoint, look up glyphs in a table, and draw at any
scale with `bold`/`italic` styling - the route to unicode and math
symbols (see `bulwark.fonts.hershey`).

`Vector_Font` strokes polyline tables (``char -> (advance,
[polylines])``) through `Surface.line`; missing codepoints draw a
tofu box so the gap stays visible.
"""

#  Project Modules
from .fonts import hershey

_BASE_Y = hershey.BASELINE_Y       # 22
_EM = hershey.DESCEND_Y - hershey.TOP_Y   # 32 font box height


class Vector_Font:
    """Stroke-table font with unicode coverage and styling.

    Args:
        table:   ``{char: (advance, [polyline, ...])}``; defaults to
            SIMPLEX + GREEK merged.
        space:   advance width for ``" "`` in font units.
        cap_h:   font-box height in units (em height for scaling).
    """

    def __init__(self, table: dict = None, space: int = None,
                 cap_h: int = _EM) -> None:
        """Create a vector font."""
        if table is None:
            table = {}
            table.update(hershey.SIMPLEX)
            table.update(hershey.GREEK)
        self.table = table
        self.space = hershey.SPACE_ADVANCE if space is None else space
        self.cap_h = cap_h

    def text_width(self, s: str, k: float) -> int:
        """Measure a string's advance in pixels.

        Args:
            s: text to measure.
            k: scale factor (pixels per font unit).

        Returns:
            Advance width in pixels.
        """
        w = 0
        for ch in s:
            g = self.table.get(ch)
            # The table's 'o' field is the half-advance; the full
            # cell a glyph occupies is 2*o.
            w += (2 * g[0]) if g else self.space
        return int(w * k)

    def draw(self, fb, x: int, y: int, s: str, color, k: float,
             bold: bool = False, italic: float = 0.0) -> int:
        """Stroke text into the surface.

        Args:
            fb:     `Surface` to draw into.
            x, y:   pen origin (top of the font box, unscaled px).
            s:      text; iterated per codepoint.
            color:  stroke color.
            k:      scale factor (pixels per font unit).
            bold:   double-strike at +1px x.
            italic: shear factor (0 = upright; ~0.25 reads italic).

        Returns:
            Advance used, in pixels.
        """
        x0 = x
        for ch in s:
            g = self.table.get(ch)
            if g is None:
                self._tofu(fb, x, y, color, k)
                x += int(self.space * k)
                continue
            adv, polys = g
            for poly in polys:
                for i in range(len(poly) - 1):
                    self._seg(fb, x, y, poly[i], poly[i + 1],
                              color, k, italic)
                    if bold:
                        self._seg(fb, x + 1, y, poly[i], poly[i + 1],
                                  color, k, italic)
            x += int(2 * adv * k)   # 'o' is the half-advance
        return x - x0

    def _seg(self, fb, x, y, p0, p1, color, k, italic):
        """Draw one scaled, sheared segment."""
        sx0 = x + int(p0[0] * k) + int((_BASE_Y - p0[1]) * italic * k)
        sy0 = y + int((p0[1] - hershey.TOP_Y) * k)
        sx1 = x + int(p1[0] * k) + int((_BASE_Y - p1[1]) * italic * k)
        sy1 = y + int((p1[1] - hershey.TOP_Y) * k)
        fb.line(sx0, sy0, sx1, sy1, color)

    def _tofu(self, fb, x, y, color, k):
        """Missing-glyph marker."""
        w = int(self.space * k)
        h = int(self.cap_h * k * 0.7)
        fb.rect(x, y + int(3 * k), max(2, w - int(2 * k)), h, color)
