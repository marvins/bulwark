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
from ..events import Key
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
        self.scroll_y = 0
        self._overflow = 0
        self._inner = (0, 0, 0, 0)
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

        Note:
            If the child's content is taller than the inner rect it
            is laid out at full height with a negative-y offset and
            clipped during ``draw()`` - the panel becomes scrollable
            (``scroll_y``) and focusable so arrows/PgUp/PgDn scroll.
        """
        super().layout(x, y, w, h)
        if self.child:
            inner = 1 + self.pad
            title_h = self._title_h()
            iw = max(0, w - inner * 2)
            ih = max(0, h - inner * 2 - title_h)
            ch = self._content_h(iw)
            self._overflow = max(0, ch - ih)
            self._inner = (x + inner, y + inner + title_h, iw, ih)
            self.scroll_y = min(self.scroll_y, self._overflow)
            self.focusable = self._overflow > 0
            self.child.layout(x + inner,
                              y + inner + title_h - self.scroll_y,
                              iw, max(ih, ch))

    def _content_h(self, inner_w: int) -> int:
        """Child content height: ``content_size(w)`` if the child
        implements it, else ``min_size()``."""
        cs = getattr(self.child, "content_size", None)
        if cs is not None:
            return cs(inner_w)[1]
        return self.child.min_size()[1] if self.child else 0

    def scroll_by(self, dy: int) -> None:
        """Adjust ``scroll_y`` clamped to the overflow range and
        re-offset the child.

        Args:
            dy: pixels to scroll (positive = content moves up).
        """
        self.scroll_y = max(0, min(self.scroll_y + dy,
                                 getattr(self, "_overflow", 0)))
        if self.child:
            # Re-layout shifts the whole subtree to the new offset.
            ix, iy, iw, ih = self._inner
            self.child.layout(ix, iy - self.scroll_y, iw,
                              self.child.h)

    def draw(self, fb) -> None:
        """Fill, border, title row, clipped child, scrollbar.

        Args:
            fb: the shared `Surface` to paint into.
        """
        fb.fill_rect(self.x, self.y, self.w, self.h, self.bg)
        fb.rect(self.x, self.y, self.w, self.h, self.border)
        if self.title:
            fb.text(self.x + 1 + self.pad, self.y + 1 + self.pad,
                    self.title, self.border)
        if self.child:
            ix, iy, iw, ih = self._inner
            fb.set_clip(ix, iy, iw, ih)
            self.child.draw(fb)
            fb.clear_clip()
            if getattr(self, "_overflow", 0):
                self._scrollbar(fb, ix, iy, iw, ih)

    def _scrollbar(self, fb, ix: int, iy: int, iw: int,
                   ih: int) -> None:
        """Track + thumb at the right inner edge (2px)."""
        sx = ix + iw - 2
        fb.fill_rect(sx, iy, 2, ih, colors.MUTED)
        thumb = max(4, ih * ih // (ih + self._overflow))
        ty = iy + (self.scroll_y * (ih - thumb)
                   // self._overflow)
        fb.fill_rect(sx, ty, 2, thumb, self.border)

    def on_key(self, evt) -> bool:
        """Scroll on Up/Down/PageUp/PageDown when overflowing.

        Args:
            evt: key event.

        Returns:
            True if the key scrolled (or no scroll is possible).
        """
        if evt.kind != "down" or not getattr(self, "_overflow", 0):
            return False
        ih = self._inner[3]
        if evt.key == Key.UP:
            self.scroll_by(-8)
        elif evt.key == Key.DOWN:
            self.scroll_by(8)
        elif evt.key == Key.PAGE_UP:
            self.scroll_by(-ih)
        elif evt.key == Key.PAGE_DOWN:
            self.scroll_by(ih)
        elif evt.key == Key.HOME:
            self.scroll_y = 0
        elif evt.key == Key.END:
            self.scroll_y = self._overflow
        else:
            return False
        return True

    def focusables(self) -> list:
        """Self (when scrollable) plus the child's focusables.

        Returns:
            ``[self]`` if overflowing + the child's
            ``focusables()``, else just the child's.
        """
        out = [self] if self.focusable else []
        if self.child:
            out.extend(self.child.focusables())
        return out
