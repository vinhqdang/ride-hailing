"""Trip acceptance by drivers (spec section 4.3).

decide(rng, pay, pickup_min, dest_low) returns a boolean array, one entry per offer.
  pay        : driver pay for the trip, (1 - kappa) * quote
  pickup_min : minutes from the driver's zone to the rider
  dest_low   : True if the destination zone is low-demand
"""

from __future__ import annotations

import numpy as np


def _expit(x):
    return 1.0 / (1.0 + np.exp(-x))


class AcceptAll:
    """Every offer is accepted."""

    def decide(self, rng, pay, pickup_min, dest_low):
        pay = np.asarray(pay, float)
        return np.ones(pay.shape, dtype=bool)


class LogitAcceptance:
    """P(accept) = sigma(beta_a * (pay - c_p * pickup_min - delta * dest_low - u0)).

    Parameters are swept in experiments; the defaults here are placeholders, not estimates.
    """

    def __init__(self, beta_a: float = 0.5, c_p: float = 0.3, delta: float = 1.0, u0: float = 10.0):
        self.beta_a = float(beta_a)
        self.c_p = float(c_p)
        self.delta = float(delta)
        self.u0 = float(u0)

    def prob(self, pay, pickup_min, dest_low):
        pay = np.asarray(pay, float)
        util = self.beta_a * (pay - self.c_p * np.asarray(pickup_min, float)
                              - self.delta * np.asarray(dest_low, float) - self.u0)
        return _expit(util)

    def decide(self, rng, pay, pickup_min, dest_low):
        p = self.prob(pay, pickup_min, dest_low)
        return rng.random(np.shape(p)) < p
