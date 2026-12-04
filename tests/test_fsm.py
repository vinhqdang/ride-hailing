"""Fluid stage model: payoffs, potential, equilibrium and Hedge convergence."""
import numpy as np

from rhsim.behaviour.learning import Hedge
from rhsim.city import synthetic_city
from rhsim.dynamics import run_repeated
from rhsim.fsm import FluidModel
from rhsim.platform import Policy, flat

M = 30000.0


def _model():
    return FluidModel(synthetic_city(seed=0))


def _policy(m):
    price = np.full((m.R, m.K), 1.3)
    bonus = np.zeros((m.R, m.K))
    bonus[0] = 0.4
    return Policy(price=price, commission=0.3, bonus=bonus, label="test")


def test_cell_earnings_decrease_in_mass():
    m = _model()
    pol = _policy(m)
    base = m.cell_masses(np.full(m.A, M / m.A))
    scales = [0.0, 1e-9, 0.5, 1.0, 3.0, 10.0]
    U = np.stack([m._cells(pol, s * base)["u"] for s in scales])   # (S, R, K)
    assert np.all(np.isfinite(U))
    assert np.all(np.diff(U, axis=0) < 1e-12)


def test_zero_mass_limit_is_finite():
    m = _model()
    pol = _policy(m)
    x = np.zeros(m.A)
    x[m.off] = M
    U = m.action_payoffs(pol, x)
    assert np.all(np.isfinite(U))
    assert all(np.isfinite(v) for v in m.welfare(pol, x).values())
    assert np.isfinite(m.potential(pol, x))


def test_gradient_of_potential_is_action_payoff():
    m = _model()
    pol = _policy(m)
    rng = np.random.default_rng(3)
    x = rng.uniform(0.5, 1.5, m.A) * 1000.0
    U = m.action_payoffs(pol, x)
    for a in range(m.A):
        d = np.zeros(m.A)
        d[a] = 1e-3 * x[a]
        fd = (m.potential(pol, x + d) - m.potential(pol, x - d)) / (2 * d[a])
        assert abs(fd - U[a]) <= 1e-4 * max(1.0, abs(U[a]))


def test_welfare_identity():
    m = _model()
    pol = _policy(m)
    x = m.equilibrium(pol, M)
    w = m.welfare(pol, x)
    mm = m.cell_masses(x)
    c = m._cells(pol, mm)
    alt = w["rider"] + m.dt * np.sum(c["p"] * m.Fbar * c["Q"] - (m.c + m.omega) * mm)
    assert np.isclose(w["total"], alt, rtol=1e-9)


def test_equilibrium_gap_small():
    m = _model()
    for pol in [flat(m.R, m.K, 0.25), _policy(m)]:
        for M_ in [M, 3000.0]:
            x = m.equilibrium(pol, M_)
            assert np.isclose(x.sum(), M_)
            assert np.all(x >= -1e-12)
            assert m.eq_gap(pol, x, relative=True) < 1e-3


def test_hedge_converges_towards_equilibrium():
    m = _model()
    pol = flat(m.R, m.K, 0.25)
    hist, _ = run_repeated(m, lambda d: pol, [(Hedge(m.A, 0.5, m.payoff_scale()), M)], T=1500)
    first, last = hist.eq_gap_rel.iloc[0], hist.eq_gap_rel.iloc[-1]
    assert first > 0.1
    assert last < 1e-3 * first
    assert last < 1e-3
