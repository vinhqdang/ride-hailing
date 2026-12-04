"""Within-day stopping: when a driver logs off before the end of the shift (spec section 4.3).

Interface:
  prepare(n, rng)                 : called before a day; sets per-driver state when the size changes.
  choose_off(rng, pay, idle)      : (N,) bool mask of idle drivers who log off now.
  end_of_day(pay)                 : update state from the day's pay (N,).
"""

from __future__ import annotations

import numpy as np

from .learning import AdaptiveTarget


class ShiftEnd:
    """Neoclassical benchmark: drivers work their whole shift and never stop early."""

    def prepare(self, n, rng):
        return None

    def choose_off(self, rng, pay, idle):
        return np.zeros(np.shape(idle), dtype=bool)

    def end_of_day(self, pay):
        return None


class IncomeTarget:
    """Log off with probability q per step once daily pay reaches the driver's target R_i.

    Targets are R_i = target * exp(spread * eps_i) drawn in ``prepare``. If ``alpha`` > 0 the
    targets adapt, R_i <- (1 - alpha) R_i + alpha * (yesterday's pay_i) (AdaptiveTarget). Targets
    are reset when the number of drivers changes.
    """

    def __init__(self, target: float, q: float, alpha: float = 0.0, spread: float = 0.0):
        self.target = float(target)
        self.q = float(q)
        self.alpha = float(alpha)
        self.spread = float(spread)
        self._adapt: AdaptiveTarget | None = None
        self._n = None

    def prepare(self, n, rng):
        if self._n == n and self._adapt is not None:
            return
        base = self.target * np.exp(self.spread * rng.standard_normal(n))
        self._adapt = AdaptiveTarget(self.alpha, base)
        self._n = n

    @property
    def targets(self) -> np.ndarray:
        if self._adapt is None:
            raise RuntimeError("call prepare() first")
        return self._adapt.value

    def choose_off(self, rng, pay, idle):
        pay = np.asarray(pay, float)
        idle = np.asarray(idle, bool)
        draw = rng.random(pay.shape) < self.q
        return idle & (pay >= self.targets) & draw

    def end_of_day(self, pay):
        if self._adapt is not None and self.alpha > 0.0:
            self._adapt.update(pay)
