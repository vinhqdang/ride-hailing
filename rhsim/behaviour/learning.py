"""Day-to-day learning rules for drivers (spec section 4.4).

Every learner exposes:
  probs() -> (A,) distribution over actions (weights are kept in log space);
  sample(rng, n) -> (n,) int actions drawn from probs();
  update(payoff_vector=None, own_action=None, own_payoff=None).

``full_info`` is True for rules that need the counterfactual payoff vector for all actions
(Hedge, NoSwapHedge, FictitiousPlay, and Inertia wrapping one of them). Bandit rules (EXP3) use
only ``own_action`` and ``own_payoff``.

Payoffs are divided by ``payoff_scale`` before entering the weight updates so that eta is
dimensionless.
"""

from __future__ import annotations

import warnings

import numpy as np


def _softmax(logw: np.ndarray) -> np.ndarray:
    z = logw - np.max(logw)
    w = np.exp(z)
    return w / w.sum()


def _onehot(a: int, n: int) -> np.ndarray:
    v = np.zeros(n)
    v[int(a)] = 1.0
    return v


class _Base:
    full_info = True

    def probs(self) -> np.ndarray:  # pragma: no cover - overridden
        raise NotImplementedError

    def sample(self, rng: np.random.Generator, n: int = 1) -> np.ndarray:
        return rng.choice(self.n_actions, size=n, p=self.probs())

    def update(self, payoff_vector=None, own_action=None, own_payoff=None, played_dist=None) -> None:  # pragma: no cover
        raise NotImplementedError


class Hedge(_Base):
    """Multiplicative weights: w_a <- w_a * exp(eta * u_a / payoff_scale).

    Mean-based, no external regret (Hedge / exponential weights). Full information.
    """

    full_info = True

    def __init__(self, n_actions: int, eta: float, payoff_scale: float = 1.0):
        self.n_actions = int(n_actions)
        self.eta = float(eta)
        self.payoff_scale = float(payoff_scale)
        self.logw = np.zeros(self.n_actions)

    def probs(self) -> np.ndarray:
        return _softmax(self.logw)

    def update(self, payoff_vector=None, own_action=None, own_payoff=None, played_dist=None) -> None:
        if payoff_vector is None:
            raise ValueError("Hedge needs the full payoff vector")
        self.logw = self.logw + self.eta * np.asarray(payoff_vector, float) / self.payoff_scale
        self.logw -= self.logw.max()


class EXP3(_Base):
    """EXP3 bandit learner with uniform exploration rate gamma.

    p_a = (1 - gamma) * softmax(logw)_a + gamma / A.
    The realised payoff U is mapped to a reward r = clip((U - lo) / (hi - lo), 0, 1) with explicit
    bounds lo (default -payoff_scale) and hi (default 3 * payoff_scale), so that the reward is not
    saturated for payoffs in [lo, hi]. The importance-weighted update is
    logw_a <- logw_a + eta * r / p_a for the played action a.

    Stability: the update is well behaved when eta <= gamma / A. A larger eta is capped at gamma / A
    with a warning.
    """

    full_info = False

    def __init__(self, n_actions: int, eta: float, gamma: float, payoff_scale: float = 1.0,
                 lo: float | None = None, hi: float | None = None):
        self.n_actions = int(n_actions)
        self.gamma = float(gamma)
        if not 0.0 < self.gamma <= 1.0:
            raise ValueError("gamma must lie in (0, 1]")
        self.payoff_scale = float(payoff_scale)
        self.lo = -self.payoff_scale if lo is None else float(lo)
        self.hi = 3.0 * self.payoff_scale if hi is None else float(hi)
        if not self.hi > self.lo:
            raise ValueError("hi must exceed lo")
        cap = self.gamma / self.n_actions
        if eta > cap:
            warnings.warn(f"EXP3 eta={eta:g} exceeds gamma/A={cap:g}; capped at gamma/A", stacklevel=2)
            eta = cap
        self.eta = float(eta)
        self.logw = np.zeros(self.n_actions)

    def reward(self, payoff: float) -> float:
        return float(np.clip((float(payoff) - self.lo) / (self.hi - self.lo), 0.0, 1.0))

    def probs(self) -> np.ndarray:
        n = self.n_actions
        return (1.0 - self.gamma) * _softmax(self.logw) + self.gamma / n

    def update(self, payoff_vector=None, own_action=None, own_payoff=None, played_dist=None) -> None:
        if own_action is None or own_payoff is None:
            raise ValueError("EXP3 needs own_action and own_payoff")
        p = self.probs()
        r = self.reward(own_payoff)
        a = int(own_action)
        self.logw[a] += self.eta * r / p[a]
        self.logw -= self.logw.max()


class NoSwapHedge(_Base):
    """Blum-Mansour no-swap-regret reduction with |A| Hedge copies.

    Copy i outputs a distribution q_i over actions; the row-stochastic matrix Q (row i = q_i)
    has a stationary distribution p with p Q = p, which is played. Copy i receives the
    payoff vector scaled by p_i (the Blum-Mansour feedback). Full information.
    """

    full_info = True

    def __init__(self, n_actions: int, eta: float, payoff_scale: float = 1.0):
        self.n_actions = int(n_actions)
        self.copies = [Hedge(self.n_actions, eta, payoff_scale) for _ in range(self.n_actions)]

    def transition(self) -> np.ndarray:
        return np.stack([c.probs() for c in self.copies])

    def probs(self) -> np.ndarray:
        return stationary_distribution(self.transition())

    def update(self, payoff_vector=None, own_action=None, own_payoff=None, played_dist=None) -> None:
        if payoff_vector is None:
            raise ValueError("NoSwapHedge needs the full payoff vector")
        p = self.probs()
        pv = np.asarray(payoff_vector, float)
        for i, c in enumerate(self.copies):
            c.update(payoff_vector=p[i] * pv)


def stationary_distribution(Q: np.ndarray) -> np.ndarray:
    """Solve p Q = p, sum(p) = 1 for a row-stochastic matrix Q with a unique stationary law.

    Solved as the linear system (Q^T - I) p = 0 with the last equation replaced by sum(p) = 1.
    """
    Q = np.asarray(Q, float)
    n = Q.shape[0]
    M = Q.T - np.eye(n)
    M[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    p = np.linalg.solve(M, rhs)
    p = np.clip(p, 0.0, None)
    return p / p.sum()


class FictitiousPlay(_Base):
    """Best response to the empirical average of past payoff vectors (deterministic).

    Ties are split uniformly. Before any observation the distribution is uniform.
    """

    full_info = True

    def __init__(self, n_actions: int, payoff_scale: float = 1.0):
        self.n_actions = int(n_actions)
        self.payoff_scale = float(payoff_scale)
        self.cum = np.zeros(self.n_actions)
        self.n = 0

    def probs(self) -> np.ndarray:
        if self.n == 0:
            return np.full(self.n_actions, 1.0 / self.n_actions)
        best = self.cum.max()
        mask = self.cum >= best - 1e-12 * max(1.0, abs(best))
        return mask / mask.sum()

    def update(self, payoff_vector=None, own_action=None, own_payoff=None, played_dist=None) -> None:
        if payoff_vector is None:
            raise ValueError("FictitiousPlay needs the full payoff vector")
        self.cum = self.cum + np.asarray(payoff_vector, float)
        self.n += 1


class Inertia(_Base):
    """With probability iota repeat yesterday's action, otherwise follow ``base``.

    probs_t = iota * played_{t-1} + (1 - iota) * base.probs(), where played_{t-1} is the
    distribution (one-hot in the agent-based model) played on the previous day. This is the
    distribution of "repeat with probability iota, else the base rule".
    """

    def __init__(self, base, iota: float):
        self.base = base
        self.iota = float(iota)
        self.n_actions = base.n_actions
        self._last = None

    @property
    def full_info(self) -> bool:
        return getattr(self.base, "full_info", False)

    def probs(self) -> np.ndarray:
        bp = self.base.probs()
        if self._last is None:
            return bp
        return self.iota * self._last + (1.0 - self.iota) * bp

    def sample(self, rng: np.random.Generator, n: int = 1) -> np.ndarray:
        return rng.choice(self.n_actions, size=n, p=self.probs())

    def update(self, payoff_vector=None, own_action=None, own_payoff=None, played_dist=None) -> None:
        """Record the distribution played today, then update the base rule.

        ``played_dist`` (if given) is the class's played distribution, used for class-level updates;
        otherwise the one-hot of ``own_action`` (agent-based drivers) is used. Deviation from passing
        own_action=None for class-level updates: EXP3 needs own_action to update, so the played
        distribution is passed separately.
        """
        if played_dist is not None:
            played = np.asarray(played_dist, dtype=float)
        elif own_action is not None:
            played = _onehot(own_action, self.n_actions)
        else:
            played = self.probs()
        self.base.update(payoff_vector=payoff_vector, own_action=own_action, own_payoff=own_payoff)
        self._last = played


class AdaptiveTarget:
    """Adaptive reference point R <- (1 - alpha) * R + alpha * observed (element-wise).

    Used by IncomeTarget with the previous day's pay as the observation (Thakral and To, 2021).
    """

    def __init__(self, alpha: float, init):
        self.alpha = float(alpha)
        self.value = np.array(init, dtype=float, copy=True)

    def update(self, observed) -> np.ndarray:
        obs = np.asarray(observed, dtype=float)
        self.value = (1.0 - self.alpha) * self.value + self.alpha * obs
        return self.value


def set_initial_distribution(learner, dist, floor: float = 1e-300):
    """Set a learner's weights so that its play distribution is ``dist`` (start states of E1 and E2).

    Exact for Hedge and NoSwapHedge: every copy of NoSwapHedge starts at ``dist``, so its stationary
    law is ``dist``. EXP3: the exploration floor gamma/A is removed before taking logs, so the start
    is exact wherever dist >= gamma/A; zero-mass actions can only receive the floor.
    FictitiousPlay: the cumulative payoff becomes the indicator of the support of ``dist``, so the best
    response is uniform over that support (a mixed law is not a best response in general).
    Inertia: the base rule is set and the memory is cleared.
    """
    d = np.clip(np.asarray(dist, dtype=float), 0.0, None)
    d = d / d.sum()
    if isinstance(learner, Inertia):
        set_initial_distribution(learner.base, d, floor)
        learner._last = None
    elif isinstance(learner, Hedge):
        learner.logw = np.log(np.maximum(d, floor))
    elif isinstance(learner, NoSwapHedge):
        for copy in learner.copies:
            copy.logw = np.log(np.maximum(d, floor))
    elif isinstance(learner, EXP3):
        g = learner.gamma
        t = np.maximum(d - g / learner.n_actions, 0.0) / (1.0 - g)
        learner.logw = np.log(np.maximum(t, floor))
    elif isinstance(learner, FictitiousPlay):
        learner.cum = (d > 1e-12).astype(float)
        learner.n = 1
    else:
        raise TypeError(f"no initialisation rule for {type(learner).__name__}")
    return learner
