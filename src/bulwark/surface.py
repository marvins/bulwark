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

    def pixel(self, x: int, y: int, color) -> None:
        """Set one pixel.

        Args:
            x:     column, 0-based.
            y:     row, 0-based.
            color: `Color`, (r,g,b) tuple, or packed int.
        """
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
        self._view.rect(x, y, w, h, self._to_packed(color))

    def line(self, x0: int, y0: int, x1: int, y1: int,
             color) -> None:
        """Draw a Bresenham line between two points (inclusive).

        Args:
            x0:    start column.
            y0:    start row.
            x1:    end column.
            y1:    end row.
            color: `Color`, (r,g,b) tuple, or packed int.
        """
        self._view.line(x0, y0, x1, y1, self._to_packed(color))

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

    def text(self, x: int, y: int, s: str, color) -> None:
        """Draw a string in framebuf's built-in 8x8 monospace font.

        Args:
            x:     left edge of the first glyph.
            y:     top edge.
            s:     text; glyphs are fixed 8x8, single row.
            color: `Color`, (r,g,b) tuple, or packed int.
        """
        self._view.text(s, x, y, self._to_packed(color))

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
