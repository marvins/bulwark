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
#    Purpose:  02_ui - first real UI: widgets, focus, key input, App.
#
"""02_ui — bulwark widget/input demo.

A header `Label`, a `Panel`-wrapped status `Label`, and a focused
`Text_Input` at the bottom. Type to edit; Enter commits the line to
the status label; Tab cycles focus; Esc (or closing the window)
quits.

Interactive path uses the ``sdl_display`` user C module (window +
keyboard). Without it the sample falls back to a scripted headless
run that types "hi" into the field and dumps ``ui.ppm``.

Run:

    MICROPYPATH=src micropython samples/02_ui/main.py
"""

#  Project Modules
from bulwark import App, Key, KeyEvent, colors
from bulwark.widgets import V_Stack, Panel, Label, Text_Input

status = Label("status: (empty)", colors.MUTED)
entry = Text_Input()


def commit():
    """Enter pressed: move the field's text into the status label."""
    status.text = "status: " + (entry.text or "(empty)")
    entry.text = ""
    entry.cursor = 0


class _Root(V_Stack):
    """V_Stack that grabs Enter when it bubbles up from the field."""

    def on_key(self, evt):
        if evt.kind == "down" and evt.key == Key.ENTER:
            commit()
            return True
        return False


root = _Root([
    Label("BULWARK UI DEMO", colors.ACCENT, padding=4),
    Panel(status, title="LOG", pad=8),
    entry,
], gap=2)
root.children[1].flex = 1          # Panel takes the middle space

try:
    from bulwark.display.sdl import SDL_Display
    from bulwark.input.sdl import SDL_Input

    display = SDL_Display(title="bulwark - 02_ui")
    app = App(display, input=SDL_Input())
    app.set_root(root)
    app.run()
    display.deinit()
    print("02_ui: exited")

except ImportError:
    # Headless path: scripted keys + PPM frame dump.
    from bulwark.display.ppm import PPM_Display
    from bulwark.input.script import Script_Input

    display = PPM_Display(320, 320, path="ui.ppm")
    script = [KeyEvent(ch) for ch in "hi"] + [
        KeyEvent(Key.ENTER),
        KeyEvent(Key.QUIT),
    ]
    app = App(display, input=Script_Input(script))
    app.set_root(root)
    app.running = True
    while app.tick():
        pass
    print("02_ui: headless run -> ui.ppm")
