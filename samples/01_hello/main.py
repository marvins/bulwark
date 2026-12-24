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
#    File:    main.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  01_hello - trivial bulwark sample: draw into a Surface,
#              present via PPM_Display.
#
"""01_hello — trivial bulwark sample.

Draws into a `Surface` and presents via `PPM_Display` — zero
dependencies beyond `src/bulwark` on the module path.

Run on any MicroPython unix-port build with bulwark's src/ on
MICROPYPATH:

    MICROPYPATH=src micropython samples/01_hello/main.py

(writes hello.ppm)

The point is the shape, not the pixels: app code only ever touches
Surface + Display, and swapping the Display is a one-line change.
"""

#  Project Modules
from bulwark import Surface, colors
from bulwark.display.ppm import PPM_Display

W, H = 320, 320

fb = Surface(W, H)
display = PPM_Display(W, H, path="hello.ppm")

fb.fill_rect(0, 0, W, H, colors.BG)                       # background
fb.rect(16, 16, W - 32, H - 32, colors.FG)                # border
fb.line(16, 16, W - 17, H - 17, colors.ACCENT)            # diagonals
fb.line(16, H - 17, W - 17, 16, colors.ACCENT)
fb.fill_rect(W // 2 - 40, H // 2 - 40, 80, 80,
             colors.WARN)                               # center square

display.present(fb)
