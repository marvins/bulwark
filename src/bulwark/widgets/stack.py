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
#    File:    stack.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Stack - linear container (V_Stack / H_Stack).
"""bulwark `Stack` - lay children out along one axis.

Each child's main-axis size comes from ``min_size()``; children with
``flex > 0`` share the leftover space in proportion to their flex.
The cross axis always fills the Stack.
"""

#  Project Modules
from .widget import Widget


class Stack(Widget):
    """Linear container.

    Args:
        children: list of widgets (added in order along the axis).
        vertical: True -> top-to-bottom; False -> left-to-right.
        gap:      pixels between children.
    """

    def __init__(self, children: list = None, vertical: bool = True,
                 gap: int = 0) -> None:
        """Create a stack."""
        super().__init__()
        self.vertical = vertical
        self.gap = gap
        self.children = []
        for c in children or []:
            self.add(c)

    def add(self, child: "Widget", flex: int = None) -> "Widget":
        """Append a child.

        Args:
            child: widget to add (its ``parent`` is set).
            flex:  optional main-axis weight; sets ``child.flex``.

        Returns:
            The child, for chaining.
        """
        if flex is not None:
            child.flex = flex
        child.parent = self
        self.children.append(child)
        return child

    def min_size(self) -> tuple:
        """Return the smallest rect this stack wants.

        Returns:
            ``(width, height)``: children summed along the stack axis
            plus gaps; the largest child's size on the cross axis.
        """
        main = cross = 0
        for c in self.children:
            cw, ch = c.min_size()
            if self.vertical:
                main += ch
                cross = max(cross, cw)
            else:
                main += cw
                cross = max(cross, ch)
        if self.children:
            main += self.gap * (len(self.children) - 1)
        return (cross, main) if self.vertical else (main, cross)

    def layout(self, x: int, y: int, w: int, h: int) -> None:
        """Assign child rects along the axis."""
        super().layout(x, y, w, h)
        main = h if self.vertical else w
        fixed = self.gap * (len(self.children) - 1)
        flex_total = 0
        for c in self.children:
            if c.flex > 0:
                flex_total += c.flex
            else:
                fixed += c.min_size()[1 if self.vertical else 0]
        remaining = max(0, main - fixed)
        # The last flex child absorbs rounding leftovers so flex
        # children together claim exactly `remaining`.
        last_flex = -1
        for i, c in enumerate(self.children):
            if c.flex > 0:
                last_flex = i
        used = 0
        sizes = []
        for i, c in enumerate(self.children):
            if c.flex > 0:
                if i == last_flex:
                    size = remaining - used
                else:
                    size = remaining * c.flex // flex_total
                used += size
            else:
                size = c.min_size()[1 if self.vertical else 0]
            sizes.append(size)
        pos = y if self.vertical else x
        for c, size in zip(self.children, sizes):
            if self.vertical:
                c.layout(x, pos, w, max(0, size))
            else:
                c.layout(pos, y, max(0, size), h)
            pos += size + self.gap

    def draw(self, fb) -> None:
        """Paint each child inside its rect.

        Args:
            fb: the shared `Surface` to paint into.
        """
        for c in self.children:
            c.draw(fb)

    def focusables(self) -> list:
        """Collect focusable descendants in order."""
        out = []
        for c in self.children:
            out.extend(c.focusables())
        return out


class V_Stack(Stack):
    """Vertical `Stack` (top-to-bottom)."""

    def __init__(self, children: list = None, gap: int = 0) -> None:
        """Create a vertical stack."""
        super().__init__(children, vertical=True, gap=gap)


class H_Stack(Stack):
    """Horizontal `Stack` (left-to-right)."""

    def __init__(self, children: list = None, gap: int = 0) -> None:
        """Create a horizontal stack."""
        super().__init__(children, vertical=False, gap=gap)
