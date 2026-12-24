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
#    File:    app.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark App - owns the Surface, focus, and event loop.
"""bulwark `App` - lifecycle and dispatch.

Owns the single shared `Surface`, the widget root, keyboard focus,
and the poll -> dispatch -> repaint -> present loop.
"""

#  Micropython Libraries
import time

#  Project Modules
from .events import Key
from .surface import Surface


class App:
    """Application root.

    Args:
        display: object satisfying the `Display` contract
            (``width``/``height``/``fmt``/``present(fb)``).
        input:   object satisfying the `Input` contract
            (``poll() -> KeyEvent | None``); None for draw-only apps.
        fb:      optional `Surface` to draw into; one is created at
            ``display.width`` x ``display.height`` if omitted.
    """

    def __init__(self, display, input=None, fb: Surface = None) -> None:
        """Create an app."""
        self.display = display
        self.input = input
        self.fb = fb or Surface(display.width, display.height)
        self.root = None
        self.focused = None
        self.running = False
        self.dirty = True

    def set_root(self, root) -> None:
        """Attach the widget tree and layout it over the Surface.

        Args:
            root: top-level `Widget`; laid out to the full Surface and
                the first focusable descendant is auto-focused.
        """
        self.root = root
        self.root.layout(0, 0, self.fb.width, self.fb.height)
        avail = root.focusables()
        if avail:
            self.focus(avail[0])
        self.dirty = True

    def focus(self, widget) -> None:
        """Move keyboard focus.

        Args:
            widget: widget to focus (must set ``focusable`` truthy
                upstream).
        """
        if self.focused:
            self.focused.focused = False
        self.focused = widget
        if widget:
            widget.focused = True

    def focus_next(self, step: int = 1) -> None:
        """Cycle focus through ``root.focusables()``.

        Args:
            step: +1 forward, -1 backward.
        """
        if not self.root:
            return
        avail = self.root.focusables()
        if not avail:
            return
        i = avail.index(self.focused) if self.focused in avail else -1
        self.focus(avail[(i + step) % len(avail)])

    def dispatch(self, evt) -> bool:
        """Deliver an event: tab cycles focus, `quit` stops, else the
        focused widget gets first shot and the event bubbles to
        parents until consumed.

        Args:
            evt: `KeyEvent` to dispatch.

        Returns:
            True if some widget consumed it.
        """
        if evt.kind == "down" and evt.key == Key.QUIT:
            self.stop()
            return True
        if evt.kind == "down" and evt.key == Key.TAB:
            self.focus_next(-1 if "shift" in evt.mods else 1)
            return True
        w = self.focused or self.root
        while w is not None:
            if w.on_key(evt):
                return True
            w = w.parent
        return False

    def tick(self) -> bool:
        """One loop step: drain pending input, repaint if dirty.

        Returns:
            True while the app is still running.
        """
        if not self.running:
            return False
        if self.input is not None:
            evt = self.input.poll()
            while evt is not None:
                self.dispatch(evt)
                self.dirty = True
                evt = self.input.poll()
        if self.dirty and self.root is not None:
            self.root.draw(self.fb)
            self.display.present(self.fb)
            self.dirty = False
        return self.running

    def run(self, fps: int = 30) -> None:
        """Loop until `stop()` (quit event or direct call).

        Args:
            fps: target loop rate; just a sleep cap between ticks.
        """
        self.running = True
        period = 1000 // max(1, fps)
        while self.tick():
            time.sleep_ms(period)

    def stop(self) -> None:
        """Request the run loop to exit after this tick."""
        self.running = False
