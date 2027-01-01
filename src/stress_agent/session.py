"""Memory for the repeated-stress rule. Keeps the last N - 1 windows of one session.

A window counts toward the rule only if it was a confident-stress window (reason CONFIDENT_STRESS or
PERSISTENT_STRESS). Held-back, rejected, no-action and help-request windows take up a place in the
last N but do not count, and they do not reset the count.
"""
from collections import deque  # a list that forgets its oldest entry

from .policy import CONFIDENT_STRESS, PERSISTENT_STRESS, PERSISTENCE_N


class Session:
    def __init__(self, n=PERSISTENCE_N):
        if n < 1:
            raise ValueError("n must be at least 1.")
        self._previous = deque(maxlen=n - 1)  # the windows before the current one

    @property
    def prior_confident_stress(self):
        """Confident-stress windows among the previous N - 1 windows."""
        return sum(self._previous)

    def record(self, decision):
        """Add the finished window's decision to the history."""
        self._previous.append(decision.reason in (CONFIDENT_STRESS, PERSISTENT_STRESS))
