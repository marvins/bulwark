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
#    File:    ppm.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  PPM_Display - the zero-dependency reference Display:
#              each present() writes the frame to a PPM image file.
"""PPM_Display - conforming `Display` that dumps frames to PPM.

The no-hardware reference implementation of the Display protocol
(`docs/design.md` §1): `width`/`height`/`fmt` attributes plus
`present(fb)` which unpacks RGB565 to RGB888 and writes a binary PPM.
Useful for headless testing and as the simplest possible adapter
example.
"""


class PPM_Display:
    """Display that writes each presented frame to a PPM file.

    Args:
        width:  physical pixels wide (must match the Surface).
        height: physical pixels tall.
        path:   output file; a counter is appended per present()
                (``hello.ppm``, ``hello.0001.ppm``, ...) so consecutive
                frames don't clobber each other.
    """

    fmt = "rgb565"

    def __init__(self, width: int, height: int,
                 path: str = "frame.ppm") -> None:
        self.width = width
        self.height = height
        self._path = path
        self._n = 0

    def present(self, fb) -> None:
        """Flush `fb` to disk as a P6 PPM (RGB565 -> RGB888).

        Args:
            fb: anything with `.buf` - bytes-like RGB565, tightly
                packed - i.e. a Surface (or its raw buffer).
        """
        src = fb.buf
        out = bytearray(self.width * self.height * 3)
        dst = 0
        for i in range(0, len(src), 2):
            px = src[i] | (src[i + 1] << 8)
            out[dst] = (px >> 8) & 0xF8
            out[dst + 1] = (px >> 3) & 0xFC
            out[dst + 2] = (px << 3) & 0xF8
            dst += 3

        path = self._next_path()
        with open(path, "wb") as f:
            f.write("P6\n{} {}\n255\n".format(self.width, self.height))
            f.write(out)
        print("present() -> {} ({}x{})".format(
            path, self.width, self.height))

    def _next_path(self) -> str:
        """Resolve the output path for the next frame.

        Returns:
            The configured path unchanged for the first ``present()``;
            ``name.NNNN.ext`` with a 4-digit frame counter after that.
        """
        if self._n == 0:
            self._n += 1
            return self._path
        path = "{}.{:04d}".format(self._path, self._n)
        self._n += 1
        return path

    def deinit(self) -> None:
        """No-op - satisfies the optional Display hook."""
