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
#    File:    test_font.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  Vector_Font tests - unicode glyphs, styling, tofu.
"""Font tests - run under MicroPython via scripts/run_tests.sh."""
from bulwark import Surface, Vector_Font, colors


def main() -> None:
    f = Vector_Font()
    fb = Surface(160, 40)

    # ASCII + greek both draw real strokes
    w = f.draw(fb, 0, 0, "A", colors.WHITE, 0.8)
    assert w > 0
    a_lit = sum(1 for y in range(40) for x in range(20)
                if fb.get_pixel(x, y))
    assert a_lit > 10

    fb2 = Surface(160, 40)
    g_w = f.draw(fb2, 0, 0, "α", colors.WHITE, 0.8)
    g_lit = sum(1 for y in range(40) for x in range(20)
                if fb2.get_pixel(x, y))
    assert g_w > 0 and g_lit > 10          # real greek, not a box

    # plus-minus: real glyph, wider than a lone bar, no tofu
    fb_pm = Surface(160, 40)
    f.draw(fb_pm, 0, 0, "±", colors.WHITE, 0.8)
    assert f.text_width("±", 1.0) == 26   # 2 * half-advance 13
    assert sum(1 for y in range(40) for x in range(20)
               if fb_pm.get_pixel(x, y)) > 30

    # missing codepoint -> tofu box (a rect outline)
    fb3 = Surface(160, 40)
    f.draw(fb3, 0, 0, "√", colors.WHITE, 0.8)
    assert sum(1 for y in range(40) for x in range(20)
               if fb3.get_pixel(x, y)) > 4

    # bold adds ink; italic shifts top pixels right
    fb4, fb5 = Surface(160, 40), Surface(160, 40)
    f.draw(fb4, 0, 0, "M", colors.WHITE, 0.8)
    f.draw(fb5, 0, 0, "M", colors.WHITE, 0.8, bold=True)
    plain = sum(1 for y in range(40) for x in range(40)
                if fb4.get_pixel(x, y))
    bold_ = sum(1 for y in range(40) for x in range(40)
                if fb5.get_pixel(x, y))
    assert bold_ > plain

    fb6, fb7 = Surface(160, 40), Surface(160, 40)
    f.draw(fb6, 20, 0, "H", colors.WHITE, 0.8)
    f.draw(fb7, 20, 0, "H", colors.WHITE, 0.8, italic=0.3)
    # italic top row should sit further right than upright's
    def topmost(fb):
        for y in range(40):
            xs = [x for x in range(60) if fb.get_pixel(x, y)]
            if xs:
                return min(xs)
    assert topmost(fb7) > topmost(fb6)

    # text_width scales with k
    assert f.text_width("AA", 1.0) > f.text_width("A", 1.0)
    assert f.text_width("A", 1.0) * 2 <= f.text_width("A", 2.0) + 1

    print("test_font: ok")


main()
