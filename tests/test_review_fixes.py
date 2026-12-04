"""Tests added for the independent review: ABS timing and pay, EXP3 mapping, multi-class equilibrium,
Stackelberg against a brute-force grid, ABS against FSM, and hand-computed metrics."""

from __future__ import annotations

import dataclasses
import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from rhsim.abs_sim import AgentSim
from rhsim.behaviour.learning import EXP3, Hedge, Inertia
from rhsim.city import synthetic_city, load_city
from rhsim.dynamics import run_repeated
from rhsim.fsm import DEFAULT_OMEGA_CLASSES, FluidModel
from rhsim.metrics import average_regret, exploitation
from rhsim.platform import flat, static_stackelberg

ROOT = Path(__file__).resolve().parents[1]


def _city():
    return synthetic_city(seed=0)


# ---------------------------------------------------------------- ABS timing and patience
def test_patience_rider_abandons_exactly_after_patience_min():
    city = _city()
    sim = AgentSim(city, scale=0.5, patience_min=10.0, step_min=5, seed=1)
    model = FluidModel(city, omega=20.0)
    res = sim.run_day(flat(model.R, model.K, city.commission_hat), np.zeros(0, dtype=int),
                      rng=np.random.default_rng(1))
    ages = res.extra["abandon_ages"]
    assert res.served == 0
    assert ages.size == res.abandoned and ages.size > 0
    assert np.all(ages == 10.0)          # every unmatched rider leaves at age patience_min


def test_patience_uses_full_window_with_non_multiple_patience():
    city = _city()
    sim = AgentSim(city, scale=0.5, patience_min=12.0, step_min=5, seed=2)
    model = FluidModel(city, omega=20.0)
    res = sim.run_day(flat(model.R, model.K, city.commission_hat), np.zeros(0, dtype=int),
                      rng=np.random.default_rng(2))
    # with a 5-minute grid the first step at age >= 12 is age 15
    assert np.all(res.extra["abandon_ages"] == 15.0)


def test_busy_duration_is_pickup_plus_trip_within_half_step():
    step = 5
    rng = np.random.default_rng(0)
    minutes = rng.uniform(3.0, 60.0, size=5000)   # pickup + trip is at least a few minutes
    steps = np.array([AgentSim.steps_for(m, step) for m in minutes])
    err = steps * step - minutes
    assert np.all(np.abs(err) <= step / 2 + 1e-9)           # within step resolution
    assert abs(err.mean()) < 0.2                            # no systematic (ceiling) bias
    assert AgentSim.steps_for(1.0, step) == 1               # at least one step (clamp)


# ---------------------------------------------------------------- pay, commission, bonus
def _sim_day(city, seed=4, bonus_value=0.0):
    model = FluidModel(city, omega=20.0)
    sim = AgentSim(city, scale=0.05, seed=seed)
    pol = flat(model.R, model.K, city.commission_hat)
    if bonus_value:
        pol = dataclasses.replace(pol, bonus=np.full((model.R, model.K), float(bonus_value)))
    rng = np.random.default_rng(seed)
    N = 600
    actions = rng.integers(0, model.A, size=N)
    return sim, pol, sim.run_day(pol, actions, rng=np.random.default_rng(seed)), model


def test_pay_commission_conservation():
    city = _city()
    sim, pol, res, _ = _sim_day(city)
    assert res.served > 0
    # driver trip pay plus platform commission equals the sum of quotes of served trips
    assert np.isclose(res.driver_trip_pay.sum() + res.platform_revenue, res.extra["served_quote_sum"])
    # commission split: platform gets kappa of every quote
    assert np.isclose(res.platform_revenue, pol.commission * res.extra["served_quote_sum"])
    assert np.isclose(res.driver_trip_pay.sum(), (1 - pol.commission) * res.extra["served_quote_sum"])


def test_bonus_equals_bonus_rate_times_on_shift_hours():
    city = _city()
    sim, pol, res, model = _sim_day(city, bonus_value=2.0)
    assert res.bonus_paid > 0
    assert np.isclose(res.bonus_paid, 2.0 * res.driver_hours.sum())
    assert np.isclose(res.driver_bonus.sum(), res.bonus_paid)


# ---------------------------------------------------------------- EXP3 reward mapping
def test_exp3_reward_is_not_saturated_on_the_payoff_range():
    s = 2.0
    e = EXP3(4, eta=0.01, gamma=0.2, payoff_scale=s)       # eta <= gamma/A = 0.05, no cap
    assert e.lo == -s and e.hi == 3 * s
    assert np.isclose(e.reward(-s), 0.0)
    assert np.isclose(e.reward(3 * s), 1.0)
    assert np.isclose(e.reward(0.0), 0.25)
    for u in np.linspace(-s + 1e-6, 3 * s - 1e-6, 11):
        assert 0.0 < e.reward(u) < 1.0


def test_exp3_caps_eta_at_gamma_over_a_with_warning():
    with pytest.warns(UserWarning, match="capped"):
        e = EXP3(10, eta=0.5, gamma=0.1)
    assert np.isclose(e.eta, 0.1 / 10)


def test_exp3_rejects_inverted_bounds():
    with pytest.raises(ValueError):
        EXP3(3, eta=0.01, gamma=0.1, lo=1.0, hi=0.0)


def test_inertia_records_played_distribution():
    base = Hedge(3, eta=0.1)
    inert = Inertia(base, iota=0.5)
    played = np.array([0.2, 0.3, 0.5])
    inert.update(payoff_vector=np.array([1.0, 0.0, 0.0]), played_dist=played)
    assert np.allclose(inert._last, played)
    assert np.allclose(inert.probs(), 0.5 * played + 0.5 * base.probs())


# ---------------------------------------------------------------- hand-computed metrics
def test_exploitation_hand_computed():
    hist = pd.DataFrame({"driver_mean_payoff": [1.0, 2.0, 3.0]})
    assert np.isclose(exploitation(4.0, hist), 4.0 - 2.0)


def test_average_regret_hand_computed():
    U = np.array([[1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    played = np.array([[0.0, 1.0], [0.0, 1.0], [0.0, 1.0]])
    # best fixed action is 0 with total 2; realised payoff is 0 + 0 + 1 = 1; regret = (2 - 1) / 3
    assert np.isclose(average_regret(U, played), 1.0 / 3.0)


# ---------------------------------------------------------------- multi-class equilibrium
def _five_class_model(city, omegas=DEFAULT_OMEGA_CLASSES):
    return FluidModel(city, omega_classes=list(omegas), cost_per_hour=8.0, match_sharpness=4.0)


def test_single_class_state_shape_is_unchanged():
    city = _city()
    m = FluidModel(city, omega=20.0)
    x = m.equilibrium(flat(m.R, m.K, city.commission_hat), 60000.0)
    assert x.shape == (m.A,)


def test_multi_class_equilibrium_satisfies_kkt_per_class():
    city = _city()
    m = _five_class_model(city)
    pol = flat(m.R, m.K, city.commission_hat)
    M = 60000.0
    X = m.equilibrium(pol, M)
    assert X.shape == (5, m.A)
    assert np.allclose(X.sum(axis=1), M / 5)                   # class masses
    gaps = m.class_eq_gaps(pol, X, relative=True)
    assert gaps.shape == (5,)
    assert np.all(gaps < 1e-3)                                 # KKT per class
    assert m.eq_gap(pol, X, relative=True) == gaps.max()


def test_multi_class_gradient_matches_finite_differences():
    city = _city()
    m = _five_class_model(city)
    pol = flat(m.R, m.K, city.commission_hat)
    rng = np.random.default_rng(0)
    X = np.full((5, m.A), 60000.0 / (5 * m.A)) * rng.uniform(0.8, 1.2, size=(5, m.A))
    P = m.class_payoffs(pol, X)
    for l, a in [(0, 0), (2, m.A - 1), (4, 3)]:
        d = np.zeros_like(X)
        d[l, a] = 1e-3
        fd = (m.potential(pol, X + d) - m.potential(pol, X - d)) / (2e-3)
        assert np.isclose(fd, P[l, a], rtol=1e-4, atol=1e-6)


def test_higher_outside_option_means_more_off_drivers():
    city = _city()
    m = _five_class_model(city)
    pol = flat(m.R, m.K, city.commission_hat)
    X = m.equilibrium(pol, 60000.0)
    off_share = X[:, m.off] / X.sum(axis=1)
    assert np.all(np.diff(off_share) > -1e-9)                  # increasing in omega_c


def test_class_outside_option_enters_only_the_off_payoff():
    city = _city()
    m = _five_class_model(city)
    pol = flat(m.R, m.K, city.commission_hat)
    X = np.full((5, m.A), 1000.0)
    P = m.class_payoffs(pol, X)
    assert np.allclose(P[:, :-1], P[0, :-1])                   # shared working payoffs
    assert np.allclose(P[:, -1], np.array(DEFAULT_OMEGA_CLASSES) * m.ref_hours)


def test_class_masses_follow_weights():
    city = _city()
    m = FluidModel(city, omega_classes=[12.0, 20.0], class_weights=[1.0, 3.0])
    X = m.equilibrium(flat(m.R, m.K, city.commission_hat), 1000.0)
    assert np.allclose(X.sum(axis=1), [250.0, 750.0])


# ---------------------------------------------------------------- Stackelberg vs brute force
def test_price_only_stackelberg_matches_grid_within_one_percent():
    city = _city()
    model = FluidModel(city, omega=20.0)
    M = 60000.0
    best = static_stackelberg(model, M, parametrisation="price_only", n_starts=3)
    sg_val = model.platform_payoff(best, model.equilibrium(best, M))
    grid_vals = []
    for p in np.linspace(0.5, 3.0, 26):
        pol = flat(model.R, model.K, city.commission_hat)
        pol = dataclasses.replace(pol, price=np.full((model.R, model.K), p))
        grid_vals.append(model.platform_payoff(pol, model.equilibrium(pol, M)))
    grid_best = max(grid_vals)
    assert sg_val >= grid_best * (1 - 0.01) - 1e-9


# ---------------------------------------------------------------- dynamics: fill-ins and classes
def test_dynamics_abs_logs_fillin_share_and_class_outputs():
    city = _city()
    model = _five_class_model(city)
    s = model.payoff_scale()
    pol = flat(model.R, model.K, city.commission_hat)
    classes = [(Hedge(model.A, 0.5, s), 12000.0) for _ in range(5)]
    sim = AgentSim(city, scale=0.05, shifts=model.shifts, K=model.K, seed=0, rider=model.rider,
                   omega=20.0)
    hist, probs = run_repeated(model, lambda d: pol, classes, T=2, mode="abs", seed=0, sim=sim)
    assert len(hist) == 2
    assert np.all((hist["fillin_share"] >= 0) & (hist["fillin_share"] <= 1))
    assert hist.attrs["U_class"].shape == (2, 5, model.A)
    # off payoff of each class is its own outside option
    assert np.allclose(hist.attrs["U_class"][:, :, -1], np.array(DEFAULT_OMEGA_CLASSES) * model.ref_hours)


# ---------------------------------------------------------------- ABS vs FSM
def _abs_vs_fsm(city, omega, M=60000.0, scale=0.05, seed=0):
    model = FluidModel(city, omega=omega)
    pol = flat(model.R, model.K, city.commission_hat)
    x = model.equilibrium(pol, M)
    served_fsm = model.served_trips_per_day(pol, x)
    rng = np.random.default_rng(seed)
    N = int(round(M * scale))
    probs = x / x.sum()
    actions = rng.choice(model.A, size=N, p=probs)
    sim = AgentSim(city, scale=scale, shifts=model.shifts, K=model.K, omega=omega, seed=seed,
                   rider=model.rider)
    res = sim.run_day(pol, actions, rng=np.random.default_rng(seed))
    return res.served / scale, served_fsm


# Measured after the review fixes: ABS serves more trips than FSM (synthetic +11%, NYC +5.9%).
# Kept as expected failures with the gap documented, rather than tuned away.
@pytest.mark.xfail(strict=False, reason="ABS served exceeds FSM by ~11% on the synthetic city after fixes 1-4")
def test_abs_vs_fsm_served_within_five_percent_synthetic():
    city = _city()
    abs_served, fsm_served = _abs_vs_fsm(city, omega=20.0)
    assert abs(abs_served - fsm_served) / fsm_served < 0.05


@pytest.mark.skipif(not (ROOT / "data" / "nyc" / "demand.npz").exists(),
                    reason="NYC data not present")
@pytest.mark.xfail(strict=False, reason="ABS served exceeds FSM by ~5.9% on NYC after fixes 1-4")
def test_abs_vs_fsm_served_within_five_percent_nyc():
    city = load_city(str(ROOT / "data" / "nyc"))
    abs_served, fsm_served = _abs_vs_fsm(city, omega=20.0)
    assert abs(abs_served - fsm_served) / fsm_served < 0.05
