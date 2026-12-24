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
#    File:    test_surface.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  Surface + Color contract tests - plain asserts, no
#              unittest dependency. Run via scripts/run_tests.sh under
#              a unix-port micropython.
"""Surface + Color contract tests (plain asserts, no unittest dep).

Any assert failure or exception fails the file; run_tests.sh reports
per-file pass/fail and exits nonzero on any failure.
"""

#  Project Modules
from bulwark import Surface, colors
from bulwark.display.ppm import PPM_Display


def main():
    # --- Surface construction ---------------------------------------
    s = Surface(8, 4)
    assert s.width == 8 and s.height == 4 and s.fmt == "rgb565"
    assert s.pitch == 16 and len(s.buf) == 64
    try:
        Surface(4, 4, fmt="rgb24")
        assert False, "rgb24 fmt should raise"
    except ValueError:
        pass

    # --- pack --------------------------------------------------------
    assert Surface.pack(255, 0, 0) == 0xF800
    assert Surface.pack(0, 0, 0) == 0x0000
    assert Surface.pack(255, 255, 255) == 0xFFFF
    assert Surface.pack(24, 24, 40) == ((24 & 0xF8) << 8) \
        | ((24 & 0xFC) << 3) | (40 >> 3)

    # --- pixel / get_pixel -------------------------------------------
    s.pixel(1, 1, colors.RED)
    assert s.get_pixel(1, 1) == 0xF800
    s.pixel(2, 2, (0, 0, 255))                    # tuple accepted
    assert s.get_pixel(2, 2) == 0x001F
    s.pixel(3, 3, 0x07E0)                         # packed int accepted
    assert s.get_pixel(3, 3) == 0x07E0
    s.pixel(-1, 99, colors.WHITE)                 # out of bounds: no-op
    assert s.get_pixel(0, 0) == 0x0000

    # --- fill_rect / rect ---------------------------------------------
    s2 = Surface(8, 8)
    s2.fill_rect(0, 0, 8, 8, colors.BG)
    assert s2.get_pixel(0, 0) == colors.BG.pack()
    assert s2.get_pixel(7, 7) == colors.BG.pack()
    s2.rect(1, 1, 4, 4, colors.WHITE)
    assert s2.get_pixel(1, 1) == 0xFFFF
    assert s2.get_pixel(4, 4) == 0xFFFF
    assert s2.get_pixel(2, 2) == colors.BG.pack()  # interior untouched

    # --- line ----------------------------------------------------------
    s3 = Surface(8, 8)
    s3.line(0, 0, 7, 7, colors.WHITE)
    assert s3.get_pixel(0, 0) == 0xFFFF
    assert s3.get_pixel(7, 7) == 0xFFFF

    # --- text ------------------------------------------------------------
    st = Surface(8, 8)
    st.text(0, 0, "A", colors.WHITE)
    lit = any(st.get_pixel(x, y) == 0xFFFF
              for y in range(8) for x in range(8))
    assert lit, "framebuf text should light some pixels"

    # --- view / blit / scroll ------------------------------------------
    v = s3.view()
    assert v.pixel(0, 0) == 0xFFFF                 # shares the buffer
    s4 = Surface(16, 16)
    s4.blit(s3, 4, 4)
    assert s4.get_pixel(4, 4) == 0xFFFF            # blitted corner
    s3.scroll(0, 1)
    assert s3.get_pixel(0, 1) == 0xFFFF            # line moved down

    # --- clipping ------------------------------------------------------
    sc = Surface(40, 40)
    sc.set_clip(10, 10, 20, 20)
    sc.fill_rect(0, 0, 40, 40, colors.WHITE)
    for y in range(40):
        for x in range(40):
            inside = 10 <= x < 30 and 10 <= y < 30
            assert bool(sc.get_pixel(x, y)) == inside
    sc.line(0, 0, 39, 39, colors.RED)      # clipped line
    assert sc.get_pixel(5, 5) == 0 and sc.get_pixel(15, 15) != 0
    sc.text(0, 18, "Z", colors.WHITE)      # glyph clipped mid-cell
    sc.clear_clip()
    sc.pixel(0, 0, colors.WHITE)
    assert sc.get_pixel(0, 0) != 0         # unclipped again

    # --- Color ---------------------------------------------------------
    c = colors.RED
    assert c.pack() == 0xF800
    assert c[0] == 255 and c[1] == 0 and c[2] == 0
    assert list(c) == [255, 0, 0] and len(c) == 3
    assert c == (255, 0, 0) and colors.CYAN == colors.ACCENT
    try:
        c.pack("rgb24")
        assert False, "rgb24 pack should raise"
    except ValueError:
        pass

    # Color.lerp: endpoints, midpoint, tuple inputs
    assert colors.Color.lerp(colors.RED, colors.CYAN, 0) == colors.RED
    assert colors.Color.lerp(colors.RED, colors.CYAN, 1) == colors.CYAN
    mid = colors.Color.lerp(colors.BLACK, colors.WHITE, 0.5)
    assert mid == (127, 127, 127)
    assert colors.Color.lerp((0, 0, 0), (100, 100, 100), 0.5) \
        == (50, 50, 50)

    # --- PPM_Display contract ------------------------------------------
    d = PPM_Display(8, 4, path="/tmp/bulwark_test.ppm")
    assert d.fmt == "rgb565" and d.width == 8 and d.height == 4
    d.present(s)                                    # writes file
    d.deinit()                                      # optional hook

    print("test_surface: all assertions passed")


main()
