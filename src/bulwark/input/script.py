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
#    File:    script.py
#    Author:  Marvin Smith
#    Date:    12/23/2026
#
#    Purpose:  bulwark Script_Input - replays canned KeyEvents.
"""bulwark `Script_Input` - a canned-event `Input` for tests and
headless demos.
"""


class Script_Input:
    """Replay a fixed sequence of `KeyEvent`s.

    Args:
        events: iterable of `KeyEvent`; exhausted in order, then poll()
            returns None forever.
    """

    def __init__(self, events) -> None:
        """Create a scripted input."""
        self._events = list(events)
        self._i = 0

    def poll(self):
        """Return the next scripted event, or None when exhausted."""
        if self._i >= len(self._events):
            return None
        evt = self._events[self._i]
        self._i += 1
        return evt
