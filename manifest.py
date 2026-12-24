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

metadata(version="0.1.0",
         description="Small MicroPython UI toolkit for framebuffer displays",
         license="MIT")

package("bulwark", (
    "__init__.py",
    "surface.py",
    "colors.py",
    "display/__init__.py",
    "display/ppm.py",
), base_path="src")
