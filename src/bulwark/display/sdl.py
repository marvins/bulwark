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
#    File:    sdl.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark SDL_Display - Display contract over sdl_display.
"""bulwark `SDL_Display` - satisfies the `Display` contract using the
``sdl_display`` user C module (unix port reference driver).

``present()`` hands the Surface's RGB565 bytearray straight to the
streaming texture - the Surface and the wire share one format, no
conversion.
"""


class SDL_Display:
    """SDL2-window `Display`.

    Args:
        width/height: framebuffer size; defaults to the module's
            compiled-in `DISPLAY_*` geometry.
        scale:        window pixel scale.
        title:        window title.
    """

    def __init__(self, width: int = None, height: int = None,
                 scale: int = None, title: str = "bulwark") -> None:
        """Create the window/renderer via `sdl_display.init()`."""
        import sdl_display
        self._sdl = sdl_display
        kw = {"title": title}
        if width is not None:
            kw["width"] = width
        if height is not None:
            kw["height"] = height
        if scale is not None:
            kw["scale"] = scale
        self._sdl.init(**kw)
        self.width = kw.get("width", self._sdl.WIDTH)
        self.height = kw.get("height", self._sdl.HEIGHT)
        self.fmt = "rgb565"

    def present(self, fb) -> None:
        """Upload the framebuffer and show it.

        Args:
            fb: `Surface` (or anything with a ``buf`` of
                width*height*2 bytes).
        """
        self._sdl.present(fb.buf)

    def deinit(self) -> None:
        """Close the window and release SDL resources."""
        self._sdl.close()
