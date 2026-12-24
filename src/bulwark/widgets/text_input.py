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
#    File:    text_input.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Text_Input - single-line editable text field.
"""bulwark `Text_Input` - a focusable single-line text editor.

Consumes printable keys (inserts at the cursor) plus
backspace/delete/left/right/home/end. ``enter`` and ``escape`` are
*not* consumed - they bubble so the app can commit or quit.
"""

#  Project Modules
from .. import colors
from ..events import Key
from .widget import Widget


class Text_Input(Widget):
    """Editable text field.

    Args:
        text:         initial contents.
        max_len:      optional cap on buffer length.
        fg:           text color.
        bg:           fill color.
        border:       border color when unfocused.
        border_focus: border color while focused.
        pad:          inner padding in pixels.
    """

    focusable = True

    def __init__(self, text: str = "", max_len: int = None,
                 fg=colors.FG, bg=colors.BG, border=colors.MUTED,
                 border_focus=colors.ACCENT, pad: int = 2) -> None:
        """Create a text input."""
        super().__init__()
        self.text = text
        self.max_len = max_len
        self.cursor = len(text)
        self.fg = fg
        self.bg = bg
        self.border = border
        self.border_focus = border_focus
        self.pad = pad

    def min_size(self) -> tuple:
        """Return a field 8 chars wide, one glyph row + frame."""
        return (8 * 8 + (self.pad + 1) * 2, 8 + (self.pad + 1) * 2)

    def draw(self, fb) -> None:
        """Fill, border (focus-aware), text tail, and cursor.

        Args:
            fb: the shared `Surface` to paint into.
        """
        fb.fill_rect(self.x, self.y, self.w, self.h, self.bg)
        fb.rect(self.x, self.y, self.w, self.h,
                self.border_focus if self.focused else self.border)

        inner_x = self.x + 1 + self.pad
        inner_y = self.y + 1 + self.pad
        cols = max(0, (self.w - 2 - self.pad * 2) // 8)
        # Show the tail of the buffer around the cursor.
        start = max(0, self.cursor - cols + 1) if self.cursor >= cols else 0
        fb.text(inner_x, inner_y, self.text[start:start + cols], self.fg)

        if self.focused:
            cx = inner_x + min(self.cursor - start, cols - 1) * 8
            cy = inner_y + 7
            fb.fill_rect(cx, cy, 8, 1, self.fg)

    def on_key(self, evt) -> bool:
        """Edit the buffer; consume all "down" keys except
        enter/escape.

        Args:
            evt: key event.

        Returns:
            True if the key edited/navigated the buffer.
        """
        if evt.kind != "down":
            return False
        k = evt.key
        if len(k) == 1 and " " <= k <= "~":
            if self.max_len is None or len(self.text) < self.max_len:
                self.text = (self.text[:self.cursor] + k +
                             self.text[self.cursor:])
                self.cursor += 1
            return True
        if k == Key.BACKSPACE and self.cursor > 0:
            self.text = (self.text[:self.cursor - 1] +
                         self.text[self.cursor:])
            self.cursor -= 1
            return True
        if k == Key.DELETE and self.cursor < len(self.text):
            self.text = (self.text[:self.cursor] +
                         self.text[self.cursor + 1:])
            return True
        if k == Key.LEFT and self.cursor > 0:
            self.cursor -= 1
            return True
        if k == Key.RIGHT and self.cursor < len(self.text):
            self.cursor += 1
            return True
        if k == Key.HOME:
            self.cursor = 0
            return True
        if k == Key.END:
            self.cursor = len(self.text)
            return True
        return False
