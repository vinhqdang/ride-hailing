"""Rider willingness to pay (WTP) with a log-logistic distribution of v / F.

A potential rider with base fare F sees quote f = p F and has WTP v. Write u = v / F. The survival
function is

    q(u) = P(u_WTP > u) = 1 / (1 + (u / e^m)^alpha),   alpha > 1,

so the rider requests at multiplier p with probability q(p). Sampling: u = e^m (U / (1 - U))^(1/alpha)
with U ~ Uniform(0, 1), which has P(u <= x) = 1 - q(x).

Elasticity at multiplier p: d ln q / d ln p = -alpha (1 - q(p)). Calibration to elasticity eps at p = 1:

    q0 = q(1) = 1 + eps / alpha,        m = log(q0 / (1 - q0)) / alpha.

Requires eps > -alpha (so q0 > 0); alpha > 1 is required for finite surplus and a finite revenue-max
price.

Expected surplus per potential rider, as a fraction of F:

    S(p) = E[(u - p)^+] = integral_p^inf q(x) dx.

With c = e^m, s = 1/alpha and x0 = (p/c)^alpha, the substitution x = (u/c)^alpha gives

    S(p) = (c / alpha) * [ Gamma(s) Gamma(1 - s) - (x0^s / s) * 2F1(1, s; 1 + s; -x0) ].

Revenue p q(p) is maximised at p_rev = c (alpha - 1)^(-1/alpha).

Demand interpretation in the models: observed requests at p = 1 are lam; the potential population is
Lam = lam / q0 (so that Lam * q(1) = lam).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.special import gamma as gamma_fn
from scipy.special import hyp2f1

# log-grid for the precomputed surplus interpolation
_GRID_LO, _GRID_HI, _GRID_N = 0.2, 10.0, 4001


@dataclass(frozen=True)
class RiderParams:
    """Log-logistic WTP parameters.

    alpha : tail shape (> 1); m : log of the median-scale parameter, c = e^m.
    """

    alpha: float
    m: float

    def __post_init__(self):
        if not self.alpha > 1.0:
            raise ValueError("alpha must exceed 1 for finite surplus and revenue-max price")

    @property
    def c(self) -> float:
        return float(np.exp(self.m))

    @property
    def q0(self) -> float:
        """Request probability at p = 1."""
        return float(self.request_prob(1.0))

    def request_prob(self, p):
        """q(p) = 1 / (1 + (p / e^m)^alpha); accepts scalars or arrays."""
        p = np.asarray(p, dtype=float)
        return 1.0 / (1.0 + (p / self.c) ** self.alpha)

    def elasticity_at(self, p):
        """Demand elasticity at multiplier p: -alpha (1 - q(p))."""
        return -self.alpha * (1.0 - self.request_prob(p))

    def elasticity(self) -> float:
        """Elasticity at p = 1."""
        return float(self.elasticity_at(1.0))

    def revenue_max_price(self) -> float:
        """p_rev = e^m (alpha - 1)^(-1/alpha), the maximiser of p q(p)."""
        return float(self.c * (self.alpha - 1.0) ** (-1.0 / self.alpha))

    def sample_wtp(self, rng: np.random.Generator, n: int) -> np.ndarray:
        """Draw WTP as a multiple of base fare: u = e^m (U/(1-U))^(1/alpha)."""
        U = rng.random(n)
        return self.c * (U / (1.0 - U)) ** (1.0 / self.alpha)

    def _surplus_exact(self, p):
        p = np.asarray(p, dtype=float)
        s = 1.0 / self.alpha
        x0 = (p / self.c) ** self.alpha
        full = gamma_fn(s) * gamma_fn(1.0 - s)
        partial = (x0 ** s / s) * hyp2f1(1.0, s, 1.0 + s, -x0)
        return (self.c / self.alpha) * (full - partial)

    def surplus_fraction(self, p):
        """S(p) = E[(u - p)^+] per potential rider, as a fraction of base fare.

        Interpolated (in log p) from a precomputed grid on [0.2, 10]; evaluated directly outside.
        """
        p_arr = np.asarray(p, dtype=float)
        scalar = p_arr.ndim == 0
        pp = np.atleast_1d(p_arr)
        out = np.empty_like(pp)
        inside = (pp >= _GRID_LO) & (pp <= _GRID_HI)
        if np.any(inside):
            grid_lp, grid_s = _surplus_grid(self.alpha, self.m)
            out[inside] = np.interp(np.log(pp[inside]), grid_lp, grid_s)
        if np.any(~inside):
            out[~inside] = self._surplus_exact(pp[~inside])
        return float(out[0]) if scalar else out.reshape(p_arr.shape)

    def surplus_per_request_fraction(self, p):
        """Mean surplus per requesting rider as a fraction of F: S(p) / q(p)."""
        return self.surplus_fraction(p) / self.request_prob(p)


_GRID_CACHE: dict = {}


def _surplus_grid(alpha: float, m: float):
    key = (round(alpha, 12), round(m, 12))
    if key not in _GRID_CACHE:
        lp = np.linspace(np.log(_GRID_LO), np.log(_GRID_HI), _GRID_N)
        rp = RiderParams(alpha=alpha, m=m)
        _GRID_CACHE[key] = (lp, rp._surplus_exact(np.exp(lp)))
    return _GRID_CACHE[key]


def calibrate(elasticity: float, alpha: float = 2.5) -> RiderParams:
    """Log-logistic parameters with elasticity ``elasticity`` at p = 1.

    q0 = 1 + elasticity / alpha and m = log(q0 / (1 - q0)) / alpha. Requires elasticity < 0,
    alpha > 1, and elasticity > -alpha (so that 0 < q0 < 1).
    """
    if not elasticity < 0:
        raise ValueError("elasticity must be negative")
    if not alpha > 1.0:
        raise ValueError("alpha must exceed 1")
    q0 = 1.0 + elasticity / alpha
    if not 0.0 < q0 < 1.0:
        raise ValueError("elasticity must lie in (-alpha, 0)")
    m = float(np.log(q0 / (1.0 - q0)) / alpha)
    return RiderParams(alpha=float(alpha), m=m)
