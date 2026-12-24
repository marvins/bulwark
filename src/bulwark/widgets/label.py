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
#    File:    label.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Label - a static text line.
"""bulwark `Label` - draws a text line, no input."""

#  Project Modules
from .. import colors
from ..surface import Surface
from .widget import Widget

_GLYPH = 8    # framebuf's built-in font cell


class Label(Widget):
    """Static text.

    Args:
        text:    string to display (may exceed the rect - clipping
            is by convention).
        color:   glyph color.
        bg:      optional fill behind the text.
        padding: left/top inset in pixels.
        scale:   integer glyph scale (1 = native 8x8); larger values
            stamp each font pixel as a ``scale x scale`` block.
    """

    def __init__(self, text: str, color=colors.FG, bg=None,
                 padding: int = 0, scale: int = 1) -> None:
        """Create a label."""
        super().__init__()
        self.text = text
        self.color = color
        self.bg = bg
        self.padding = padding
        self.scale = max(1, scale)

    def min_size(self) -> tuple:
        """Return ``(len(text) * 8*scale, 8*scale)`` plus padding.

        Returns:
            ``(width, height)`` in pixels.
        """
        g = _GLYPH * self.scale
        return (len(self.text) * g + self.padding * 2,
                g + self.padding * 2)

    def draw(self, fb) -> None:
        """Fill (optional) then draw the text.

        Args:
            fb: the shared `Surface` to paint into.
        """
        if self.bg is not None:
            fb.fill_rect(self.x, self.y, self.w, self.h, self.bg)
        x = self.x + self.padding
        y = self.y + self.padding
        if self.scale == 1:
            fb.text(x, y, self.text, self.color)
            return
        # Scaled path: render each glyph to an 8x8 mask, then stamp
        # lit pixels as scale x scale blocks.
        mask = Surface(_GLYPH, _GLYPH)
        for ch in self.text:
            mask.fill_rect(0, 0, _GLYPH, _GLYPH, 0)
            mask.text(0, 0, ch, colors.WHITE)
            for row in range(_GLYPH):
                for col in range(_GLYPH):
                    if mask.get_pixel(col, row):
                        fb.fill_rect(x + col * self.scale,
                                     y + row * self.scale,
                                     self.scale, self.scale,
                                     self.color)
            x += _GLYPH * self.scale
