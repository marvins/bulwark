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
#    File:    tab_view.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Tab_View - named frames behind a tab strip.
"""bulwark `Tab_View` - switchable frames with a tab bar.

The bar runs along the top edge (``vertical=False``) or the left
edge (``vertical=True``). Left/Right (or Up/Down when vertical)
rotate the active tab; every other key is forwarded to the active
frame's widget, so inputs inside a frame keep working.
"""
#  Project Modules
from .. import colors
from ..events import Key
from ..surface import Surface
from .widget import Widget

_GLYPH = 7    # tab font: the 8x8 builtin downsampled to 7x7


class Tab_View(Widget):
    """Tabbed frames.

    Args:
        tabs:     list of ``(title, widget)`` pairs.
        vertical: True -> tab bar down the left edge; False -> along
            the top (default).
        pad:      padding inside each tab label in pixels.
        fg/bg:    frame colors.
        accent:   active-tab color.
        muted:    inactive-tab color.
    """

    focusable = True

    def __init__(self, tabs: list = None, vertical: bool = False,
                 pad: int = 2, fg=colors.FG, bg=colors.BG,
                 accent=colors.ACCENT, muted=colors.MUTED) -> None:
        """Create a tab view."""
        super().__init__()
        self.vertical = vertical
        self.pad = pad
        self.fg = fg
        self.bg = bg
        self.accent = accent
        self.muted = muted
        self.titles = []
        self.frames = []
        self.active = -1
        self._mask = Surface(8, 8)
        for title, frame in tabs or []:
            self.add_tab(title, frame)

    def add_tab(self, title: str, frame: "Widget") -> "Widget":
        """Append a frame under ``title``.

        Args:
            title: tab label text.
            frame: widget shown when the tab is active.

        Returns:
            The frame, for chaining.
        """
        frame.parent = self
        self.titles.append(title)
        self.frames.append(frame)
        if self.active < 0:
            self.active = 0
        return frame

    def next(self, step: int = 1) -> None:
        """Rotate the active tab.

        Args:
            step: +1 forward, -1 backward (wraps).
        """
        if self.frames:
            self.active = (self.active + step) % len(self.frames)

    def _tab_text(self, fb, x: int, y: int, s: str, color) -> None:
        """Draw tab text in the shrunken 7x7 font.

        Args:
            fb:    the shared `Surface`.
            x, y:  top-left of the text cell.
            s:     tab title.
            color: glyph color.
        """
        m = self._mask
        for ch in s:
            m.fill_rect(0, 0, 8, 8, 0)
            m.text(0, 0, ch, colors.WHITE)
            for row in range(_GLYPH):
                for col in range(_GLYPH):
                    if m.get_pixel(col * 8 // _GLYPH,
                                   row * 8 // _GLYPH):
                        fb.pixel(x + col, y + row, color)
            x += _GLYPH

    def _bar_size(self) -> tuple:
        """(w, h) of the tab strip."""
        if self.vertical:
            widest = max((len(t) for t in self.titles), default=0)
            return (widest * _GLYPH + self.pad * 2 + 1, 0)
        return (0, _GLYPH + self.pad * 2 + 1)

    def min_size(self) -> tuple:
        """Return bar size + largest frame's min_size."""
        bw, bh = self._bar_size()
        cw = ch = 0
        for f in self.frames:
            fw, fh = f.min_size()
            cw, ch = max(cw, fw), max(ch, fh)
        return (max(bw, cw), bh + ch) if not self.vertical \
            else (bw + cw, ch)

    def layout(self, x: int, y: int, w: int, h: int) -> None:
        """Bar gets its strip; the active frame gets the rest."""
        super().layout(x, y, w, h)
        bw, bh = self._bar_size()
        if self.vertical:
            fx, fy, fw, fh = x + bw, y, max(0, w - bw), h
        else:
            fx, fy, fw, fh = x, y + bh, w, max(0, h - bh)
        for f in self.frames:
            f.layout(fx, fy, fw, fh)

    def draw(self, fb) -> None:
        """Draw the tab strip and the active frame.

        Args:
            fb: the shared `Surface` to paint into.
        """
        fb.fill_rect(self.x, self.y, self.w, self.h, self.bg)
        pad = self.pad
        if self.vertical:
            # Left column: titles stacked, separator on the right.
            bw, _ = self._bar_size()
            ty = self.y
            row_h = _GLYPH + pad * 2
            for i, t in enumerate(self.titles):
                on = i == self.active
                if on:
                    fb.fill_rect(self.x, ty, bw - 1, row_h, self.accent)
                fb.rect(self.x, ty, bw - 1, row_h, self.muted)
                self._tab_text(fb, self.x + pad, ty + pad, t,
                               self.bg if on else self.muted)
                ty += row_h
            fb.fill_rect(self.x + bw - 1, self.y, 1, self.h, self.muted)
        else:
            # Top row: titles side by side, separator underneath.
            _, bh = self._bar_size()
            tx = self.x
            for i, t in enumerate(self.titles):
                on = i == self.active
                tw = len(t) * _GLYPH + pad * 2
                if on:
                    fb.fill_rect(tx, self.y, tw, bh - 1, self.accent)
                fb.rect(tx, self.y, tw, bh - 1, self.muted)
                self._tab_text(fb, tx + pad, self.y + pad, t,
                               self.bg if on else self.muted)
                tx += tw
            fb.fill_rect(self.x, self.y + bh - 1, self.w, 1, self.muted)
        if 0 <= self.active < len(self.frames):
            self.frames[self.active].draw(fb)

    def on_key(self, evt) -> bool:
        """Arrows rotate tabs; everything else goes to the active
        frame.

        Args:
            evt: key event.

        Returns:
            True if consumed (tab switch, or the frame handled it).
        """
        if evt.kind == "down":
            if self.vertical:
                if evt.key == Key.UP:
                    self.next(-1)
                    return True
                if evt.key == Key.DOWN:
                    self.next(1)
                    return True
            else:
                if evt.key == Key.LEFT:
                    self.next(-1)
                    return True
                if evt.key == Key.RIGHT:
                    self.next(1)
                    return True
        if 0 <= self.active < len(self.frames):
            return self.frames[self.active].on_key(evt)
        return False

    def focusables(self) -> list:
        """Self plus the active frame's focusables."""
        out = [self]
        if 0 <= self.active < len(self.frames):
            out.extend(self.frames[self.active].focusables())
        return out
