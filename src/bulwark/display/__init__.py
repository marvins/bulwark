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
#    File:    __init__.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark.display - Display protocol implementations
#              (docs/design.md). Each module is one driver backend:
#              `ppm` (file dump, no hardware) and `sdl` (the
#              sdl_display user C module) today; st7789 later.
"""bulwark.display - Display protocol implementations.

Import the backend you need, e.g.::

    from bulwark.display.ppm import PPM_Display
    from bulwark.display.sdl import SDL_Display
"""
