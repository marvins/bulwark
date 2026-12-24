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
#    Purpose:  03_widget_tour - widget gallery behind a Tab_View.
#
"""03_widget_tour — widget gallery as switchable frames.

The body is a `Tab_View`: each tab is a `Panel` gallery for one
widget family. Left/Right rotates tabs (when the tab strip is
focused); Tab cycles focus into the active frame — e.g. the INPUT
tab's `Text_Input` edits normally, and arrows move its cursor
instead of rotating tabs until focus moves back.

Interactive on the ``sdl_display`` usermod; headless fallback dumps
``tour.ppm``.

Run:

    MICROPYPATH=src micropython samples/03_widget_tour/main.py
"""

#  Project Modules
from bulwark import App, Key, KeyEvent, colors
from bulwark.widgets import (V_Stack, Panel, Label, Text_Input,
                             Tab_View)

root = V_Stack([
    Label("BULWARK TOUR", colors.ACCENT, padding=4, scale=2),

    Tab_View([
        ("LABELS", Panel(V_Stack([
            Label("scale 1", colors.FG),
            Label("scale 2", colors.CYAN, scale=2),
            Label("scale 3", colors.WARN, scale=3),
        ], gap=4), title="label.scale", pad=4)),

        ("PANELS", Panel(V_Stack([
            Panel(Label("pad 2", colors.MUTED),
                  title="A", pad=2, border=colors.MUTED),
            Panel(Label("pad 6", colors.GREEN),
                  title="B", pad=6, border=colors.GREEN),
            Panel(Label("no title", colors.BLUE),
                  pad=3, border=colors.BLUE),
        ], gap=4), title="panel pad/border", pad=4)),

        ("INPUT", Panel(V_Stack([
            Text_Input("edit me"),
            Label("tab moves focus back to the strip",
                  colors.MUTED, padding=2),
        ], gap=6), title="text_input", pad=4)),

        ("TABS", Panel(V_Stack([
            Label("this strip is a Tab_View", colors.FG, padding=2),
            Tab_View([("1", Label("nested one", colors.MUTED,
                                  padding=2)),
                      ("2", Label("nested two", colors.MUTED,
                                  padding=2))]),
        ], gap=6), title="tab_view", pad=4)),
    ]),

    Label("tab: focus | arrows: rotate/edit | esc: quit",
          colors.MUTED, padding=2),
], gap=2)
root.children[1].flex = 1          # the Tab_View takes the middle

try:
    from bulwark.display.sdl import SDL_Display
    from bulwark.input.sdl import SDL_Input

    display = SDL_Display(title="bulwark - 03_widget_tour")
    app = App(display, input=SDL_Input())
    app.set_root(root)
    app.run()
    display.deinit()
    print("03_widget_tour: exited")

except ImportError:
    # Headless path: scripted keys + PPM frame dump.
    from bulwark.display.ppm import PPM_Display
    from bulwark.input.script import Script_Input

    display = PPM_Display(320, 320, path="tour.ppm")
    app = App(display, input=Script_Input([KeyEvent(Key.QUIT)]))
    app.set_root(root)
    app.running = True
    while app.tick():
        pass
    print("03_widget_tour: headless run -> tour.ppm")
