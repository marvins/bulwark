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
#    File:    widget.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Widget base class - rect, draw, key dispatch.
"""bulwark `Widget` - the reusable UI component contract.

A widget occupies a rect assigned by `layout()`, paints itself via
`draw(fb)` (Surface primitives only), and optionally answers
`on_key()`. Widgets never own a framebuffer or touch a `Display`.
"""


class Widget:
    """Base class for all bulwark widgets.

    Attributes:
        parent:    containing widget (set by the parent at add time).
        x, y, w, h: assigned rect in framebuffer pixels.
        focused:   True while this widget receives keys (set by App).
        flex:      main-axis weight inside a `Stack` (0 = use
            ``min_size()``).
    """

    focusable = False

    def __init__(self) -> None:
        """Create a widget at the origin with no size."""
        self.parent = None
        self.x = 0
        self.y = 0
        self.w = 0
        self.h = 0
        self.focused = False
        self.flex = 0

    def min_size(self) -> tuple:
        """Return the smallest rect this widget wants.

        Returns:
            ``(width, height)`` in pixels; ``(0, 0)`` by default.
        """
        return (0, 0)

    def layout(self, x: int, y: int, w: int, h: int) -> None:
        """Assign this widget's rect.

        Args:
            x: left edge in framebuffer pixels.
            y: top edge.
            w: width in pixels.
            h: height in pixels.
        """
        self.x, self.y, self.w, self.h = x, y, w, h

    def draw(self, fb) -> None:
        """Paint the widget inside its rect.

        Args:
            fb: the shared `Surface`; must stay inside
                ``(x, y, w, h)`` - clipping is by convention.
        """

    def on_key(self, evt) -> bool:
        """Handle a `KeyEvent`.

        Args:
            evt: the event to consume.

        Returns:
            True if consumed (stops parent bubbling); False to let the
            parent handle it.
        """
        return False

    def focusables(self) -> list:
        """Collect focusable widgets in this subtree (DFS order).

        Returns:
            List of widgets with ``focusable`` truthy, self included.
        """
        return [self] if self.focusable else []
