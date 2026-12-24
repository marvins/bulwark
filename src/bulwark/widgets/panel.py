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
#    File:    panel.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Panel - bordered box wrapping one child.
"""bulwark `Panel` - a filled, bordered rect with an optional title.

Wraps one child: the border + padding are consumed by the panel and
the child is laid out in the inner rect.
"""

#  Project Modules
from .. import colors
from .widget import Widget


class Panel(Widget):
    """Bordered container.

    Args:
        child:  widget laid out inside the border + padding, below
            the title row.
        title:  optional text drawn in a row just inside the top
            border.
        border: border color.
        bg:     fill color.
        pad:    inner padding in pixels.
    """

    def __init__(self, child: "Widget" = None, title: str = None,
                 border=colors.FG, bg=colors.BG, pad: int = 2) -> None:
        """Create a panel."""
        super().__init__()
        self.child = None
        self.title = title
        self.border = border
        self.bg = bg
        self.pad = pad
        if child is not None:
            self.add(child)

    def add(self, child: "Widget") -> "Widget":
        """Set the inner widget.

        Args:
            child: widget to wrap (its ``parent`` is set).

        Returns:
            The child, for chaining.
        """
        child.parent = self
        self.child = child
        return child

    def min_size(self) -> tuple:
        """Return the smallest rect this panel wants.

        Returns:
            ``(width, height)`` = child size + border (1px each side)
            + padding + the title row when ``title`` is set.
        """
        cw, ch = self.child.min_size() if self.child else (0, 0)
        frame = 2 + self.pad * 2
        return (cw + frame, ch + frame + self._title_h())

    def _title_h(self) -> int:
        """Height reserved inside the border for the title row.

        Returns:
            8 + ``pad`` (one glyph row plus the gap between title and
            content) if a title is set, else 0.
        """
        return 8 + self.pad if self.title else 0

    def layout(self, x: int, y: int, w: int, h: int) -> None:
        """Assign the child the inner rect below the title row.

        Args:
            x: left edge in framebuffer pixels.
            y: top edge.
            w: width in pixels.
            h: height in pixels.
        """
        super().layout(x, y, w, h)
        if self.child:
            inner = 1 + self.pad
            title_h = self._title_h()
            self.child.layout(x + inner, y + inner + title_h,
                              max(0, w - inner * 2),
                              max(0, h - inner * 2 - title_h))

    def draw(self, fb) -> None:
        """Fill, border, optional title row, then the child.

        Args:
            fb: the shared `Surface` to paint into.
        """
        fb.fill_rect(self.x, self.y, self.w, self.h, self.bg)
        fb.rect(self.x, self.y, self.w, self.h, self.border)
        if self.title:
            fb.text(self.x + 1 + self.pad, self.y + 1 + self.pad,
                    self.title, self.border)
        if self.child:
            self.child.draw(fb)

    def focusables(self) -> list:
        """Collect the child's focusable descendants.

        Returns:
            The child's ``focusables()`` list, or ``[]`` if no child.
        """
        return self.child.focusables() if self.child else []
