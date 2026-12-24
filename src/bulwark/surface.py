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
#    File:    surface.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Surface - the widget-facing framebuffer (RGB565)
"""bulwark `Surface` - the framebuffer widgets draw into.

Implements the Surface protocol from `docs/design.md`: (r,g,b) tuples
or `Color` instances at the API edge, RGB565 packed `bytearray`
inside, and a `framebuf`-compatible `view()` so stock display drivers
own transport.
"""

#  Micropython Libraries
import framebuf


class Surface:
    """Framebuffer of `width` x `height` packed RGB565 pixels.

    `buf` is a plain tightly-packed bytearray (pitch = width*2);
    `view()` exposes it through MicroPython's stdlib `framebuf` so any
    `framebuf`-aware driver can be handed the object directly.
    """

    def __init__(self, width: int, height: int,
                 fmt: str = "rgb565") -> None:
        """Create a framebuffer.

        Args:
            width:  surface width in pixels.
            height: surface height in pixels.
            fmt:    pixel format; only ``"rgb565"`` supported.

        Raises:
            ValueError: unsupported ``fmt``.
        """
        if fmt != "rgb565":
            raise ValueError("Surface: only 'rgb565' is supported")
        self.width = width
        self.height = height
        self.fmt = fmt
        self.pitch = width * 2
        self.buf = bytearray(self.pitch * height)
        self._view = framebuf.FrameBuffer(self.buf, width, height,
                                          framebuf.RGB565)
        self._clip = None

    @staticmethod
    def pack(r: int, g: int, b: int) -> int:
        """Pack (r,g,b) channels to RGB565.

        Args:
            r: red channel, 0-255.
            g: green channel, 0-255.
            b: blue channel, 0-255.

        Returns:
            The packed pixel value (RRRRRGGGGGGBBBBB).
        """
        return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

    def _to_packed(self, color) -> int:
        """Normalize a color argument to a packed pixel.

        Args:
            color: packed int, `Color` (packs itself), or (r,g,b)
                tuple.

        Returns:
            The packed RGB565 pixel value.
        """
        if isinstance(color, int):
            return color
        if isinstance(color, tuple):
            return self.pack(*color)
        return color.pack()

    def view(self) -> "framebuf.FrameBuffer":
        """Return the driver-facing framebuffer view.

        Returns:
            The `framebuf.FrameBuffer` sharing this Surface's `buf` -
            hand this object to `Display.present()` and stock drivers.
        """
        return self._view

    def set_clip(self, x: int, y: int, w: int, h: int) -> None:
        """Restrict drawing to a rect (widget panels, scroll views).

        Args:
            x, y: top-left of the clip rect in pixels.
            w, h: clip rect size; intersected with the surface bounds.

        Note:
            `pixel`, `fill_rect`, `rect`, `line`, and `text` honor the
            clip; `blit`/`scroll` are whole-buffer ops and do not.
        """
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        self._clip = (x0, y0, max(0, x1 - x0), max(0, y1 - y0))

    def clear_clip(self) -> None:
        """Remove the clip rect (draw to the whole surface)."""
        self._clip = None

    def pixel(self, x: int, y: int, color) -> None:
        """Set one pixel.

        Args:
            x:     column, 0-based.
            y:     row, 0-based.
            color: `Color`, (r,g,b) tuple, or packed int.
        """
        if self._clip is not None:
            cx, cy, cw, ch = self._clip
            if not (cx <= x < cx + cw and cy <= y < cy + ch):
                return
        self._view.pixel(x, y, self._to_packed(color))

    def get_pixel(self, x: int, y: int) -> int:
        """Read one pixel.

        Args:
            x: column, 0-based.
            y: row, 0-based.

        Returns:
            The packed RGB565 value at (x, y).
        """
        return self._view.pixel(x, y)

    def fill_rect(self, x: int, y: int, w: int, h: int,
                  color) -> None:
        """Draw a filled rectangle.

        Args:
            x:     left edge.
            y:     top edge.
            w:     width in pixels.
            h:     height in pixels.
            color: `Color`, (r,g,b) tuple, or packed int.
        """
        if self._clip is not None:
            cx, cy, cw, ch = self._clip
            x0, y0 = max(x, cx), max(y, cy)
            w = min(x + w, cx + cw) - x0
            h = min(y + h, cy + ch) - y0
            x, y = x0, y0
            if w <= 0 or h <= 0:
                return
        self._view.fill_rect(x, y, w, h, self._to_packed(color))

    def rect(self, x: int, y: int, w: int, h: int,
             color) -> None:
        """Draw a rectangle outline.

        Args:
            x:     left edge.
            y:     top edge.
            w:     width in pixels.
            h:     height in pixels.
            color: `Color`, (r,g,b) tuple, or packed int.
        """
        if self._clip is not None:
            # Four clipped edges.
            self.fill_rect(x, y, w, 1, color)
            self.fill_rect(x, y + h - 1, w, 1, color)
            self.fill_rect(x, y, 1, h, color)
            self.fill_rect(x + w - 1, y, 1, h, color)
            return
        self._view.rect(x, y, w, h, self._to_packed(color))

    def scroll(self, dx: int, dy: int) -> None:
        """Shift the whole buffer by (dx, dy) pixels.

        Args:
            dx: horizontal shift (positive = right).
            dy: vertical shift (positive = down).

        Note:
            The vacated region's contents are undefined (framebuf
            semantics); repaint it if it matters.
        """
        self._view.scroll(dx, dy)

    def line(self, x0: int, y0: int, x1: int, y1: int,
             color) -> None:
        """Draw a Bresenham line between two points (inclusive).

        Args:
            x0:    start column.
            y0:    start row.
            x1:    end column.
            y1:    end row.
            color: `Color`, (r,g,b) tuple, or packed int.

        Note:
            With a clip set this falls back to a per-pixel Python
            walk (slower) so strokes clip exactly.
        """
        packed = self._to_packed(color)
        if self._clip is None:
            self._view.line(x0, y0, x1, y1, packed)
            return
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.pixel(x0, y0, packed)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def text(self, x: int, y: int, s: str, color) -> None:
        """Draw a string in framebuf's built-in 8x8 monospace font.

        Args:
            x:     left edge of the first glyph.
            y:     top edge.
            s:     text; glyphs are fixed 8x8, single row.
            color: `Color`, (r,g,b) tuple, or packed int.
        """
        if self._clip is not None:
            # Stamp through a mask so glyphs clip mid-cell.
            self._clipped_text(x, y, s, color)
            return
        self._view.text(s, x, y, self._to_packed(color))

    def _clipped_text(self, x: int, y: int, s: str, color) -> None:
        """Clip-aware builtin-font draw (mask + stamped pixels)."""
        packed = self._to_packed(color)
        mask = framebuf.FrameBuffer(bytearray(8), 8, 8,
                                    framebuf.MONO_HLSB)
        for ch in s:
            for i in range(8):
                mask.hline(0, i, 8, 0)
            mask.text(ch, 0, 0, 1)
            for row in range(8):
                for col in range(8):
                    if mask.pixel(col, row):
                        self.pixel(x + col, y + row, packed)
            x += 8

    def blit(self, src, x: int, y: int) -> None:
        """Draw another framebuffer at offset (x, y).

        Args:
            src: source - another `Surface`, or any
                `framebuf.FrameBuffer`-compatible object.
            x:   destination left edge.
            y:   destination top edge.
        """
        self._view.blit(src.view() if hasattr(src, "view") else src,
                        x, y)
