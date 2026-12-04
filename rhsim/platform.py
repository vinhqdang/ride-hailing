"""Platform policies and the static Stackelberg benchmark (spec sections 5 and 6.2).

A Policy holds, for one day:
  price      (R, K) quote multipliers p_{r,k} (the ABS maps zones to regions);
  commission kappa, the platform share of each fare;
  bonus      (R, K) per-driver-hour bonus b_{r,k};
  surge_gamma, surge_cap  ProportionalSurge parameters, used only by the agent-based simulator
                          (the FSM has no within-day state and ignores them);
  label, params  metadata for reporting.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import minimize


@dataclass
class Policy:
    price: np.ndarray
    commission: float
    bonus: np.ndarray
    surge_gamma: float = 0.0
    surge_cap: float = 3.0
    label: str = ""
    params: dict = field(default_factory=dict)

    def __post_init__(self):
        self.price = np.asarray(self.price, dtype=float)
        self.bonus = np.asarray(self.bonus, dtype=float)
        if self.price.shape != self.bonus.shape:
            raise ValueError("price and bonus must have the same (R, K) shape")

    @property
    def shape(self):
        return self.price.shape

    def summary(self) -> str:
        """Short description used in result tables."""
        return (f"kappa={self.commission:.3f} pmean={self.price.mean():.3f} "
                f"bmean={self.bonus.mean():.3f} gamma={self.surge_gamma:.2f}")


def flat(R: int, K: int, commission: float) -> Policy:
    """p = 1 everywhere, no bonus, fixed commission."""
    return Policy(price=np.ones((R, K)), commission=float(commission), bonus=np.zeros((R, K)),
                  label=f"flat(kappa={commission:.3f})")


def periodic(policies):
    """Return a schedule day -> policies[day % L] (used in the exploitation experiments)."""
    pols = list(policies)
    if not pols:
        raise ValueError("need at least one policy")

    def schedule(day: int) -> Policy:
        return pols[int(day) % len(pols)]

    schedule.policies = pols
    return schedule


def proportional_surge(base: Policy, gamma: float, cap: float = 3.0) -> Policy:
    """Copy of ``base`` with ProportionalSurge(gamma, cap) attached (applied only in the ABS)."""
    return Policy(price=base.price.copy(), commission=base.commission, bonus=base.bonus.copy(),
                  surge_gamma=float(gamma), surge_cap=float(cap),
                  label=f"{base.label}+surge({gamma:.2f},{cap:.1f})", params=dict(base.params))


def _policy_from_theta(theta, parametrisation, R, K, kappa_fixed=None):
    if parametrisation == "price_only":
        kappa = float(kappa_fixed)
        p_uni = float(theta[0])
        theta = [kappa, p_uni]
        bonus_r = np.zeros(R)
    else:
        kappa = float(theta[0])
        p_uni = float(theta[1])
    if parametrisation == "price_only":
        pass
    elif parametrisation == "commission_uniform_price":
        bonus_r = np.zeros(R)
    elif parametrisation == "commission_uniform_price_region_bonus":
        bonus_r = np.asarray(theta[2:2 + R], dtype=float)
    else:
        raise ValueError(f"unknown parametrisation {parametrisation!r}")
    price = np.full((R, K), p_uni)
    bonus = np.repeat(bonus_r[:, None], K, axis=1)
    return Policy(price=price, commission=kappa, bonus=bonus,
                  label=f"stackelberg({parametrisation})",
                  params={"kappa": kappa, "p": p_uni, "bonus_r": bonus_r.tolist()})


def static_stackelberg(model, M: float, parametrisation: str = "commission_uniform_price",
                       kappa_bounds=(0.0, 0.6), p_bounds=(0.5, 3.0), price_cap: float | None = None,
                       bonus_bounds=(0.0, 5.0), n_starts: int = 4, seed: int = 0) -> Policy:
    """Policy maximising the platform payoff at the Wardrop equilibrium (static Stackelberg).

    pi* = argmax_pi Pi(pi, x*(pi)), with x*(pi) = model.equilibrium(pi, M). The search uses
    L-BFGS-B with finite differences from several starts. Bounds: commission in ``kappa_bounds``
    (default [0, 0.6]), uniform price multiplier in ``p_bounds`` (default [0.5, 3.0]), where
    ``price_cap`` overrides the upper price bound. The flat policy at the city's
    commission_hat is always among the candidates, so the returned policy's platform payoff is at
    least that of the flat policy. The result is a Policy whose params hold the optimal (kappa, p, bonus).
    """
    R, K = model.R, model.K
    if price_cap is not None:
        p_bounds = (p_bounds[0], float(price_cap))
    kappa_fixed = float(model.city.commission_hat)
    if parametrisation == "commission_uniform_price":
        bounds = [kappa_bounds, p_bounds]
    elif parametrisation == "commission_uniform_price_region_bonus":
        bounds = [kappa_bounds, p_bounds] + [bonus_bounds] * R
    elif parametrisation == "price_only":
        bounds = [p_bounds]
    else:
        raise ValueError(f"unknown parametrisation {parametrisation!r}")

    def neg_pi(theta):
        pol = _policy_from_theta(theta, parametrisation, R, K, kappa_fixed)
        x = model.equilibrium(pol, M)
        return -model.platform_payoff(pol, x)

    rng = np.random.default_rng(seed)
    if parametrisation == "price_only":
        starts = [np.array([1.0])] + [np.array([rng.uniform(p_bounds[0], p_bounds[1])])
                                      for _ in range(max(0, n_starts - 1))]
    else:
        starts = [np.array([model.city.commission_hat, 1.0] + [0.0] * (len(bounds) - 2))]
        grid_k = np.linspace(kappa_bounds[0], kappa_bounds[1], max(2, n_starts))
        for kk in grid_k[1:n_starts]:
            pp = rng.uniform(p_bounds[0], p_bounds[1])
            starts.append(np.array([kk, pp] + [0.0] * (len(bounds) - 2)))

    best_pol, best_val = None, np.inf
    for x0 in starts:
        res = minimize(neg_pi, x0, method="L-BFGS-B", bounds=bounds,
                       options={"maxiter": 60, "eps": 1e-5})
        if res.fun < best_val:
            best_val = res.fun
            best_pol = _policy_from_theta(res.x, parametrisation, R, K, kappa_fixed)

    flat_pol = flat(R, K, model.city.commission_hat)
    flat_val = model.platform_payoff(flat_pol, model.equilibrium(flat_pol, M))
    if best_pol is None or -best_val < flat_val - 1e-9:
        best_pol = flat_pol
        best_pol.label = "stackelberg(flat fallback)"
    return best_pol


class StateFeedbackSchedule:
    """Bang-bang policy on the observed active share (spec 6.5, family ii).

    Day d plays ``harvest`` if the active share observed at the end of day d-1 exceeds ``threshold``,
    and ``attract`` otherwise; day 0 attracts. ``observe(day, x)`` receives the population state (L, A)
    of the day just played, where the last action index is ``off``. The platform commits before the
    drivers act, so the decision uses only past states.
    """

    def __init__(self, attract: Policy, harvest: Policy, threshold: float):
        self.attract = attract
        self.harvest = harvest
        self.threshold = float(threshold)
        self._harvest_next = False

    def __call__(self, day: int) -> Policy:
        return self.harvest if self._harvest_next else self.attract

    def observe(self, day: int, x) -> None:
        pooled = np.asarray(x, dtype=float).reshape(-1, np.asarray(x).shape[-1]).sum(axis=0)
        total = pooled.sum()
        share = 1.0 - pooled[-1] / total if total > 0 else 0.0
        self._harvest_next = bool(share > self.threshold)


class RecordedSchedule:
    """Wrap a schedule and log the commission and bonus played each day (for reporting).

    Forwards ``observe`` to the wrapped schedule when it has one.
    """

    def __init__(self, schedule):
        self.schedule = schedule
        self.kappa: list[float] = []
        self.bonus_mean: list[float] = []

    def __call__(self, day: int) -> Policy:
        pol = self.schedule(day)
        self.kappa.append(float(pol.commission))
        self.bonus_mean.append(float(pol.bonus.mean()))
        return pol

    def observe(self, day: int, x) -> None:
        obs = getattr(self.schedule, "observe", None)
        if obs is not None:
            obs(day, x)


class SinusoidalCommission:
    """Ratchet family (round 2): commission kappa_d = clip(kappa_star + A sin(2 pi d / L), low, high).

    Price is fixed at ``price`` and there is no bonus. The schedule is a pure function of the day.
    """

    def __init__(self, R: int, K: int, kappa_star: float, amplitude: float, period: float,
                 price: float = 1.0, low: float = 0.1, high: float = 0.9):
        if period <= 0:
            raise ValueError("period must be positive")
        self.R, self.K = int(R), int(K)
        self.kappa_star = float(kappa_star)
        self.amplitude = float(amplitude)
        self.period = float(period)
        self.price = float(price)
        self.low, self.high = float(low), float(high)

    def kappa(self, day: int) -> float:
        k = self.kappa_star + self.amplitude * np.sin(2.0 * np.pi * day / self.period)
        return float(min(max(k, self.low), self.high))

    def __call__(self, day: int) -> Policy:
        return Policy(price=np.full((self.R, self.K), self.price), commission=self.kappa(day),
                      bonus=np.zeros((self.R, self.K)), label="ratchet")


class RampLimited:
    """Cap on the day-to-day change of commission: |kappa_d - kappa_{d-1}| <= max_step (spec E3).

    Wraps a schedule. The commission actually played moves towards the wrapped target by at most
    ``max_step`` per day, starting from the first day's target (no initial jump). ``max_step = inf`` is
    a pass-through. ``observe`` is forwarded to the wrapped schedule.
    """

    def __init__(self, schedule, max_step: float):
        if max_step < 0:
            raise ValueError("max_step must be non-negative")
        self.schedule = schedule
        self.max_step = float(max_step)
        self._last = None

    def __call__(self, day: int) -> Policy:
        pol = self.schedule(day)
        target = float(pol.commission)
        if self._last is None or not np.isfinite(self.max_step):
            new = target
        else:
            new = min(max(target, self._last - self.max_step), self._last + self.max_step)
        self._last = new
        if new == target:
            return pol
        return Policy(price=pol.price.copy(), commission=new, bonus=pol.bonus.copy(),
                      surge_gamma=pol.surge_gamma, surge_cap=pol.surge_cap, label=f"{pol.label}+ramp")

    def observe(self, day: int, x) -> None:
        obs = getattr(self.schedule, "observe", None)
        if obs is not None:
            obs(day, x)
