"""Matching function g(y) = y/(1+y^n)^(1/n): G table, earnings monotonicity, gradient, limits."""
import numpy as np
import pytest
from scipy.integrate import quad

from rhsim.city import synthetic_city
from rhsim.fsm import FluidModel, match_G, match_h
from rhsim.platform import flat


@pytest.mark.parametrize("n", [1.0, 2.0, 4.0, 8.0])
def test_G_matches_quadrature(n):
    Ys = np.array([0.0, 0.01, 0.7, 3.0, 9.9, 10.0, 12.0, 250.0, 1e5])
    ref = np.array([quad(lambda t: (1 + t ** n) ** (-1 / n), 0, Y, limit=500)[0] if Y > 0 else 0.0
                    for Y in Ys])
    assert np.allclose(match_G(Ys, n), ref, rtol=1e-9, atol=1e-12)
    h = 1e-6
    d = (match_G(np.array([5.0 + h]), n) - match_G(np.array([5.0 - h]), n)) / (2 * h)
    assert abs(d[0] - float(match_h(5.0, n))) < 1e-7


def _model(n):
    return FluidModel(synthetic_city(seed=0), match_sharpness=n)


@pytest.mark.parametrize("n", [2.0, 4.0, 8.0])
def test_earnings_decrease_and_limit_finite(n):
    m = _model(n)
    pol = flat(m.R, m.K, 0.25)
    base = m.cell_masses(np.full(m.A, 30000.0 / m.A))
    scales = [0.0, 1e-9, 0.5, 1.0, 3.0, 10.0]
    U = np.stack([m._cells(pol, s * base)["u"] for s in scales])
    assert np.all(np.isfinite(U))
    assert np.all(np.diff(U, axis=0) < 1e-12)
    # m -> 0 limit: Q/m -> mu
    Q0 = m._cells(pol, 1e-12 * base)["Q"] / (1e-12 * base)
    assert np.allclose(Q0, m.mu, rtol=1e-6)


@pytest.mark.parametrize("n", [2.0, 4.0, 8.0])
def test_potential_gradient_is_payoff(n):
    m = _model(n)
    pol = flat(m.R, m.K, 0.25)
    rng = np.random.default_rng(3)
    x = rng.uniform(0.5, 1.5, m.A) * 1000.0
    U = m.action_payoffs(pol, x)
    for a in range(m.A):
        d = np.zeros(m.A)
        d[a] = 1e-3 * x[a]
        fd = (m.potential(pol, x + d) - m.potential(pol, x - d)) / (2 * d[a])
        assert abs(fd - U[a]) <= 1e-4 * max(1.0, abs(U[a]))


@pytest.mark.parametrize("n", [2.0, 4.0, 8.0])
def test_equilibrium_gap_small_for_each_sharpness(n):
    m = _model(n)
    pol = flat(m.R, m.K, 0.25)
    x = m.equilibrium(pol, 30000.0)
    assert m.eq_gap(pol, x, relative=True) < 1e-3
    assert m.match_sharpness == n
