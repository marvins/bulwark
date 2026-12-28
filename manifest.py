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
#    File:    manifest.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  micropython-lib-style package manifest for bulwark -
#              what mip installs, what FROZEN_MANIFEST freezes.
#              metadata(version=...) mirrors bulwark.__version__ and
#              the top CHANGELOG.md entry - all three bump together.

metadata(version="0.3.2",
         description="Small MicroPython UI toolkit for framebuffer displays",
         license="MIT")

package("bulwark", (
    "__init__.py",
    "app.py",
    "colors.py",
    "events.py",
    "font.py",
    "surface.py",
    "fonts/__init__.py",
    "fonts/hershey.py",
    "display/__init__.py",
    "display/ppm.py",
    "display/sdl.py",
    "input/__init__.py",
    "input/script.py",
    "input/sdl.py",
    "widgets/__init__.py",
    "widgets/widget.py",
    "widgets/stack.py",
    "widgets/panel.py",
    "widgets/label.py",
    "widgets/text_input.py",
    "widgets/tab_view.py",
), base_path="src")
