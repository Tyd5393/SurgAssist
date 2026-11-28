"""Causal label stabilization, with consecutive-miss expiry."""

from collections import Counter, deque


class StableLabel:
    def __init__(self, k: int = 3, n: int = 5, m: int = 3) -> None:
        if not all(isinstance(v, int) and v > 0 for v in (k, n, m)) or k > n:
            raise ValueError("require 1 <= k <= n and m >= 1")
        self.k, self.n, self.m = k, n, m
        self.history: deque[str | None] = deque(maxlen=n)
        self.stable: str | None = None
        self._misses = 0

    def update(self, label: str | None) -> str | None:
        self.history.append(label)
        if self.stable is not None:
            self._misses = 0 if label == self.stable else self._misses + 1
            if self._misses >= self.m:
                self.stable, self._misses = None, 0
        # Only the current top label can acquire stability. A stale label in
        # history cannot immediately resurrect after reaching its miss limit.
        if self.stable is None and label is not None:
            if Counter(self.history)[label] >= self.k:
                self.stable, self._misses = label, 0
        return self.stable
