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
#    File:    test_widgets.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  MicroPython tests for bulwark widgets, events, and App
#              dispatch. Plain asserts (no unittest dep); run via
#              scripts/run_tests.sh.
"""Widget/App tests - run under MicroPython via scripts/run_tests.sh."""

#  Project Modules
from bulwark import App, Key, KeyEvent, Surface, colors
from bulwark.display.ppm import PPM_Display
from bulwark.input.script import Script_Input
from bulwark.widgets import (V_Stack, H_Stack, Panel, Label,
                             Text_Input, Tab_View)


class _Mem_Display:
    """Minimal Display contract impl - counts presents, keeps size."""

    def __init__(self, w, h):
        self.width, self.height, self.fmt = w, h, "rgb565"
        self.presents = 0

    def present(self, fb):
        assert fb.width == self.width and fb.height == self.height
        self.presents += 1


def main() -> None:
    # --- KeyEvent --------------------------------------------------
    e = KeyEvent("a")
    assert e.key == "a" and e.kind == "down" and e.mods == ()

    # --- Stack layout ----------------------------------------------
    a, b, c = Label("x"), Label("y"), Label("z")
    stack = V_Stack([a, b, c])
    stack.layout(0, 0, 100, 60)
    # labels want 8px each; none flex -> top-packed
    assert a.y == 0 and b.y == 8 and c.y == 16

    b.flex = 1
    stack.layout(0, 0, 100, 60)
    assert a.h == 8 and c.h == 8
    assert b.y == 8 and b.h == 44          # flex eats the remainder

    hstack = H_Stack([Label("ab"), Label("cd")])
    hstack.layout(0, 0, 100, 60)
    assert hstack.children[0].w == 16 and hstack.children[1].x == 16

    # --- Panel inner rect ------------------------------------------
    inner = Label("hi")
    p = Panel(inner, title="T", pad=2)
    p.layout(10, 10, 50, 30)
    assert (inner.x, inner.y) == (13, 23)     # title row = 8 + pad
    assert (inner.w, inner.h) == (44, 14)

    # --- Text_Input editing ----------------------------------------
    ti = Text_Input()
    ti.focused = True
    for ch in "abc":
        assert ti.on_key(KeyEvent(ch)) is True
    assert ti.text == "abc" and ti.cursor == 3
    assert ti.on_key(KeyEvent(Key.LEFT))
    assert ti.on_key(KeyEvent(Key.BACKSPACE))
    assert ti.text == "ac" and ti.cursor == 1
    assert ti.on_key(KeyEvent(Key.END))
    assert ti.on_key(KeyEvent(Key.DELETE)) is False
    # enter/escape bubble - NOT consumed by the field
    assert ti.on_key(KeyEvent(Key.ENTER)) is False
    assert ti.on_key(KeyEvent(Key.ESCAPE)) is False

    # --- App: focus, dispatch, quit --------------------------------
    disp = _Mem_Display(64, 64)
    script = [KeyEvent("h"), KeyEvent("i"),
              KeyEvent(Key.TAB), KeyEvent(Key.QUIT)]
    app = App(disp, input=Script_Input(script))
    ti2 = Text_Input()
    app.set_root(V_Stack([ti2]))
    assert app.focused is ti2 and ti2.focused
    app.running = True
    while app.tick():
        pass
    assert ti2.text == "hi"               # chars reached the field
    assert disp.presents == 1             # queued events coalesce
                                          # into one repaint per tick
    assert not app.running                # quit stopped the loop

    # --- Tab_View ----------------------------------------------------
    f1, f2 = Label("one"), Text_Input()
    tv = Tab_View([("A", f1), ("B", f2)])
    tv.layout(0, 0, 100, 50)
    # top bar = 7px tab font + pad*2 + 1 separator = 12; frames
    # get the remainder
    assert (f1.y, f1.h) == (12, 38) and f1.x == 0
    assert tv.active == 0 and tv.focusable
    assert tv.on_key(KeyEvent(Key.RIGHT))          # rotate to B
    assert tv.active == 1
    assert tv.on_key(KeyEvent(Key.RIGHT))          # wraps to A
    assert tv.active == 0
    # non-arrow keys forward to the active frame
    tv.next()
    assert tv.active == 1 and tv.on_key(KeyEvent("z"))
    assert f2.text == "z"
    # focusables: self + active frame's
    assert tv.focusables()[0] is tv and f2 in tv.focusables()

    tvv = Tab_View([("A", f1), ("B", f2)], vertical=True)
    tvv.layout(0, 0, 100, 50)
    assert tvv.on_key(KeyEvent(Key.DOWN)) and tvv.active == 1

    # --- Panel scrolling ---------------------------------------------
    tall = V_Stack([Label("row%d" % i) for i in range(10)])
    sp = Panel(tall, title="L", pad=1)
    sp.layout(0, 0, 100, 40)
    assert sp._overflow > 0 and sp.focusable
    first_y = tall.children[0].y
    sp.on_key(KeyEvent(Key.DOWN))
    assert sp.scroll_y == 8 and tall.children[0].y < first_y
    sp.on_key(KeyEvent(Key.END))
    assert sp.scroll_y == sp._overflow
    # scrollbar: a focused scrollable panel is focusable
    assert sp in sp.focusables()
    # non-overflowing panel stays unfocusable
    fp = Panel(Label("x"))
    fp.layout(0, 0, 60, 30)
    assert not fp.focusable

    # --- draw smoke: everything renders into one Surface -----------
    fb = Surface(64, 64)
    root = V_Stack([Panel(Text_Input("ok"), title="P"),
                    Label("tail", colors.WARN)])
    root.layout(0, 0, 64, 64)
    root.draw(fb)
    assert any(fb.get_pixel(x, 0) for x in range(64))  # border drawn

    print("test_widgets: ok")


main()
