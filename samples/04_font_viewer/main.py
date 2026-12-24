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
#    Purpose:  04_font_viewer - charset inspector behind a Tab_View.
#
"""04_font_viewer — inspect what the builtin font actually draws.

A `Tab_View` of character sets (letters, digits, symbols, greek,
math). Each tab is a `Charset_Grid` — a custom sample widget that
renders every glyph as a scaled cell. Controls:

    +/-   shrink/grow glyph scale
    c     cycle glyph color
    tab   cycle focus (strip <-> nothing else is focusable here)
    esc   quit

The GREEK and MATH tabs exist to make the builtin font's limits
visible: out-of-range bytes render as filled tofu cells, and each
UTF-8 byte of a multi-byte char draws its own cell.

Run:

    MICROPYPATH=src micropython samples/04_font_viewer/main.py
"""

#  Project Modules
from bulwark import App, Key, KeyEvent, Surface, colors
from bulwark.font import Vector_Font
from bulwark.widgets import (V_Stack, Panel, Label, Text_Input,
                             Tab_View, Widget)

LETTERS = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ"
           "abcdefghijklmnopqrstuvwxyz")
DIGITS  = "0123456789.,:+-*/%()=<>?!"
SYMBOLS = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
GREEK   = "αβγδεζηθικλμνξοπρςστυφχψωΓΔΘΛΞΠΣΦΨΩ"
MATH    = "±×÷≈≠≤≥∑∏√∞∫π∂∇∈∉∩∪⊂⊃⊕⊗"

PALETTE = [colors.FG, colors.ACCENT, colors.WARN,
           colors.GREEN, colors.RED, colors.WHITE]
PALETTE_NAMES = ["FG", "ACCENT", "WARN", "GREEN", "RED", "WHITE"]


class Charset_Grid(Widget):
    """Grid of glyphs, one cell per character - the sample's custom
    widget.

    ``font=None`` draws through the builtin 8x8 path (mask-stamped,
    one cell per UTF-8 byte so multi-byte chars honestly show their
    tofu). A `Vector_Font` draws per codepoint with bold/italic.

    Focusable: arrows move a selection cell; ``on_select(ch)``
    fires on every move.
    """

    focusable = True

    def __init__(self, chars: str, scale: int = 2,
                 color=colors.FG, gap: int = 2, font=None,
                 bold: bool = False, italic: float = 0.0) -> None:
        super().__init__()
        self.chars = chars
        self.scale = scale
        self.color = color
        self.gap = gap
        self.font = font
        self.bold = bold
        self.italic = italic
        self.selected = 0
        self.on_select = None
        # Cell width covers the widest char's UTF-8 byte count - a
        # 2-byte char shows both cells text() would draw.
        self._bw = max((len(ch.encode()) for ch in chars), default=1)

    def _cell(self) -> tuple:
        """(cell_w, row_h) in pixels."""
        if self.font is not None:
            k = self.scale * 0.4
            return (int(self.font.cap_h * k * 0.7) + self.gap,
                    int(self.font.cap_h * k) + self.gap)
        return (8 * self._bw * self.scale + self.gap,
                8 * self.scale + self.gap)

    def min_size(self) -> tuple:
        cell_w, row_h = self._cell()
        return (cell_w * 8, row_h * 4)

    def content_size(self, w: int) -> tuple:
        """Full grid size at a given width - Panel's scroll hint."""
        cell_w, row_h = self._cell()
        cols = max(1, w // cell_w)
        rows = (len(self.chars) + cols - 1) // cols
        return (cols * cell_w, rows * row_h)

    def on_key(self, evt) -> bool:
        """Arrows move the selection cell."""
        if evt.kind != "down" or not self.chars:
            return False
        cell_w, _ = self._cell()
        cols = max(1, self.w // cell_w)
        i = self.selected
        if evt.key == Key.LEFT:
            i -= 1
        elif evt.key == Key.RIGHT:
            i += 1
        elif evt.key == Key.UP:
            i -= cols
        elif evt.key == Key.DOWN:
            i += cols
        else:
            return False
        self.selected = max(0, min(len(self.chars) - 1, i))
        if self.on_select:
            self.on_select(self.chars[self.selected])
        return True

    def draw(self, fb) -> None:
        cell_w, row_h = self._cell()
        cols = max(1, self.w // cell_w)
        for i, ch in enumerate(self.chars):
            cx = self.x + (i % cols) * cell_w
            cy = self.y + (i // cols) * row_h
            if self.font is not None:
                self.font.draw(fb, cx, cy, ch, self.color,
                               self.scale * 0.4,
                               bold=self.bold, italic=self.italic)
                continue
            # One mask cell per UTF-8 byte, like text() draws it.
            w8 = len(ch.encode()) * 8
            mask = Surface(w8, 8)
            mask.text(0, 0, ch, colors.WHITE)
            for row in range(8):
                for col in range(w8):
                    if mask.get_pixel(col, row):
                        fb.fill_rect(cx + col * self.scale,
                                     cy + row * self.scale,
                                     self.scale, self.scale,
                                     self.color)
        if self.focused and self.chars:
            i = self.selected
            sx = self.x + (i % cols) * cell_w
            sy = self.y + (i // cols) * row_h
            fb.rect(sx, sy, cell_w - self.gap, row_h - self.gap,
                    self.accent if hasattr(self, "accent")
                    else colors.ACCENT)


NAMES = {
    "!": "Exclamation Point", '"': "Double Quote", "#": "Hash",
    "$": "Dollar", "%": "Percent", "&": "Ampersand",
    "'": "Apostrophe", "(": "Open Paren", ")": "Close Paren",
    "*": "Asterisk", "+": "Plus", ",": "Comma", "-": "Minus",
    ".": "Period", "/": "Slash", ":": "Colon", ";": "Semicolon",
    "<": "Less Than", "=": "Equals", ">": "Greater Than",
    "?": "Question Mark", "@": "At Sign", "[": "Open Bracket",
    "\\": "Backslash", "]": "Close Bracket", "^": "Caret",
    "_": "Underscore", "`": "Backtick", "{": "Open Brace",
    "|": "Pipe", "}": "Close Brace", "~": "Tilde",
    "α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta",
    "ε": "epsilon", "ζ": "zeta", "η": "eta", "θ": "theta",
    "ι": "iota", "κ": "kappa", "λ": "lambda", "μ": "mu",
    "ν": "nu", "ξ": "xi", "ο": "omicron", "π": "pi",
    "ρ": "rho", "ς": "final sigma", "σ": "sigma", "τ": "tau",
    "υ": "upsilon", "φ": "phi", "χ": "chi", "ψ": "psi",
    "ω": "omega",
    "Γ": "Gamma", "Δ": "Delta", "Θ": "Theta", "Λ": "Lambda",
    "Ξ": "Xi", "Π": "Pi", "Σ": "Sigma", "Φ": "Phi",
    "Ψ": "Psi", "Ω": "Omega",
    "±": "plus-minus", "×": "times", "÷": "divide",
    "≈": "approximately", "≠": "not equal", "≤": "less-or-equal",
    "≥": "greater-or-equal", "∑": "summation", "∏": "product",
    "√": "square root", "∞": "infinity", "∫": "integral",
    "∂": "partial", "∇": "nabla", "∈": "element of",
    "∉": "not an element", "∩": "intersection", "∪": "union",
    "⊂": "subset", "⊃": "superset", "⊕": "xor", "⊗": "tensor",
}

grids = []
FONT = Vector_Font()
status = Label("", colors.MUTED, padding=2)
charname = Label("", colors.ACCENT, padding=2, font=FONT)


def _show(ch):
    """Selection callback: `"<char> - <name>"` for named glyphs,
    the char alone for plain letters/digits."""
    charname.text = ("{} - {}".format(ch, NAMES[ch])
                     if ch in NAMES else ch)


def _grid(chars):
    """Grids default to the Vector_Font (real greek); 'f' toggles
    the builtin 8x8 path for comparison."""
    g = Charset_Grid(chars, scale=1, font=FONT)
    g.on_select = _show
    grids.append(g)
    return g


root = V_Stack([
    Label("FONT VIEWER", colors.ACCENT, padding=4, scale=2),
    Tab_View([
        ("ABC", Panel(_grid(LETTERS), title="letters", pad=4)),
        ("123", Panel(_grid(DIGITS),  title="digits",  pad=4)),
        ("SYM", Panel(_grid(SYMBOLS), title="symbols", pad=4)),
        ("GRK", Panel(_grid(GREEK),   title="greek",   pad=4)),
        ("MTH", Panel(_grid(MATH),    title="math",    pad=4)),
    ]),
    charname,
    status,
    Label("tab: focus | arrows: tabs/grid | +/- scale | c color | "
          "f font | b/i style | esc quit",
          colors.MUTED, padding=2),
], gap=2)
root.children[1].flex = 1

_color_i = 0


def _refresh_status():
    g = grids[0]
    status.text = "scale {} | color {} | {}{}{}".format(
        g.scale if g.font is None else "{}x".format(g.scale * 0.4),
        PALETTE_NAMES[_color_i],
        "vector" if g.font else "builtin",
        " bold" if g.bold else "",
        " italic" if g.italic else "")


class _Root(V_Stack):
    """V_Stack handling the viewer's global keys."""

    def on_key(self, evt):
        global _color_i
        if evt.kind != "down":
            return False
        if evt.key in ("=", "+"):
            for g in grids:
                g.scale = min(6, g.scale + 1)
        elif evt.key in ("-", "_"):
            for g in grids:
                g.scale = max(1, g.scale - 1)
        elif evt.key == "c":
            _color_i = (_color_i + 1) % len(PALETTE)
            for g in grids:
                g.color = PALETTE[_color_i]
        elif evt.key == "f":
            for g in grids:
                g.font = None if g.font else FONT
        elif evt.key == "b":
            for g in grids:
                g.bold = not g.bold
        elif evt.key == "i":
            for g in grids:
                g.italic = 0.0 if g.italic else 0.22
        else:
            return False
        _refresh_status()
        return True


_root = _Root(root.children, gap=2)
for c in _root.children:
    c.parent = _root
_refresh_status()
_show(grids[0].chars[0])

if __name__ == "__main__":
    try:
        from bulwark.display.sdl import SDL_Display
        from bulwark.input.sdl import SDL_Input

        display = SDL_Display(title="bulwark - 04_font_viewer")
        app = App(display, input=SDL_Input())
        app.set_root(_root)
        app.run()
        display.deinit()
        print("04_font_viewer: exited")

    except ImportError:
        # Headless path: scripted keys + PPM frame dump.
        from bulwark.display.ppm import PPM_Display
        from bulwark.input.script import Script_Input

        display = PPM_Display(320, 320, path="font.ppm")
        app = App(display, input=Script_Input([KeyEvent(Key.QUIT)]))
        app.set_root(_root)
        app.running = True
        while app.tick():
            pass
        print("04_font_viewer: headless run -> font.ppm")
