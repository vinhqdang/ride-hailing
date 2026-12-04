"""Agent-based simulator, platform policies and repeated-play dynamics on the synthetic city."""
import numpy as np

from rhsim.abs_sim import AgentSim
from rhsim.behaviour.acceptance import LogitAcceptance
from rhsim.behaviour.learning import EXP3, Hedge, Inertia
from rhsim.behaviour.reposition import FollowRecommendation, LogitReposition
from rhsim.behaviour.stopping import IncomeTarget
from rhsim.city import synthetic_city
from rhsim.dynamics import run_repeated
from rhsim.fsm import FluidModel
from rhsim.metrics import average_regret, driver_benchmark, exploitation
from rhsim.platform import flat, periodic, proportional_surge, static_stackelberg


def _city():
    return synthetic_city(seed=0)


def _actions(sim, N, seed=0):
    rng = np.random.default_rng(seed)
    a = rng.integers(0, sim.A, N)
    a[: N // 5] = sim.off
    return a


def test_run_day_conserves_riders_and_pay_nonnegative():
    city = _city()
    sim = AgentSim(city, scale=0.05, seed=1)
    pol = flat(city.n_regions, 24, city.commission_hat)
    a = _actions(sim, 600)
    res = sim.run_day(pol, a, np.random.default_rng(5))
    assert res.served + res.abandoned + res.waiting_end == res.requests
    assert res.served <= res.requests
    assert np.all(res.driver_pay >= 0)
    assert np.all(res.driver_hours >= 0)
    off = a == sim.off
    assert np.all(res.driver_hours[off] == 0)
    assert np.allclose(res.driver_payoff[off], sim.omega * sim.ref_hours)
    assert res.platform_payoff <= res.platform_revenue + 1e-9


def test_run_day_deterministic_with_fixed_seed():
    city = _city()
    sim = AgentSim(city, scale=0.05, seed=1)
    pol = flat(city.n_regions, 24, city.commission_hat)
    a = _actions(sim, 400)
    r1 = sim.run_day(pol, a, np.random.default_rng(11))
    r2 = sim.run_day(pol, a, np.random.default_rng(11))
    assert r1.requests == r2.requests and r1.served == r2.served
    assert np.array_equal(r1.driver_pay, r2.driver_pay)
    assert r1.platform_payoff == r2.platform_payoff


def test_surge_and_stopping_and_reposition_run():
    city = _city()
    sim = AgentSim(city, scale=0.05, seed=2,
                   acceptance=LogitAcceptance(), stopping=IncomeTarget(120.0, 0.2, alpha=0.1, spread=0.2),
                   reposition=LogitReposition(0.5))
    pol = proportional_surge(flat(city.n_regions, 24, city.commission_hat), gamma=0.5, cap=2.0)
    a = _actions(sim, 300)
    res = sim.run_day(pol, a, np.random.default_rng(3))
    assert res.served + res.abandoned + res.waiting_end == res.requests
    assert np.all(res.driver_pay >= 0)
    sim2 = AgentSim(city, scale=0.05, seed=2, reposition=FollowRecommendation(0.5))
    res2 = sim2.run_day(pol, a, np.random.default_rng(3))
    assert res2.served + res2.abandoned + res2.waiting_end == res2.requests


def test_static_stackelberg_beats_flat():
    city = _city()
    model = FluidModel(city)
    M = 30000.0
    best = static_stackelberg(model, M, n_starts=2)
    flat_pol = flat(model.R, model.K, city.commission_hat)
    pi_best = model.platform_payoff(best, model.equilibrium(best, M))
    pi_flat = model.platform_payoff(flat_pol, model.equilibrium(flat_pol, M))
    assert pi_best >= pi_flat - 1e-6
    assert model.eq_gap(best, model.equilibrium(best, M), relative=True) < 1e-3


def test_periodic_schedule_cycles_and_driver_benchmark():
    city = _city()
    model = FluidModel(city)
    p1 = flat(model.R, model.K, 0.2)
    p2 = flat(model.R, model.K, 0.4)
    sched = periodic([p1, p2])
    assert sched(0) is p1 and sched(1) is p2 and sched(2) is p1
    W = driver_benchmark(model, p1, 30000.0)
    assert np.isfinite(W)


def test_dynamics_runs_both_modes():
    city = _city()
    model = FluidModel(city)
    s = model.payoff_scale()
    sched = periodic([flat(model.R, model.K, 0.2), flat(model.R, model.K, 0.45)])
    hist, probs = run_repeated(
        model, sched,
        [(Hedge(model.A, 0.5, s), 12000.0), (EXP3(model.A, 0.002, 0.05, s), 6000.0)],
        T=5, mode="fsm", entry_exit=dict(phi=0.1), seed=0)
    assert len(hist) == 5
    assert all(np.isclose(p.sum(), 1.0) for p in probs)
    assert np.all(np.isfinite(hist["welfare_total"]))
    assert np.isfinite(exploitation(1.0, hist))
    assert np.isfinite(average_regret(hist.attrs["U"], hist.attrs["probs"][:, 0, :]))

    sim = AgentSim(city, scale=0.05, shifts=model.shifts, K=model.K, seed=4)
    hist2, probs2 = run_repeated(
        model, sched,
        [(Inertia(Hedge(model.A, 0.5, s), 0.2), 3000.0), (EXP3(model.A, 0.002, 0.05, s), 3000.0)],
        T=3, mode="abs", seed=4, sim=sim)
    assert len(hist2) == 3
    assert all(np.isclose(p.sum(), 1.0) for p in probs2)
    assert np.all(np.isfinite(hist2["platform_payoff"]))


def test_price_only_stackelberg_not_worse_than_fixed_commission_flat():
    city = _city()
    model = FluidModel(city, omega=20.0)
    M_ = 60000.0
    best = static_stackelberg(model, M_, parametrisation="price_only", n_starts=2)
    assert abs(best.commission - city.commission_hat) < 1e-12
    flat_pol = flat(model.R, model.K, city.commission_hat)
    pi_best = model.platform_payoff(best, model.equilibrium(best, M_))
    pi_flat = model.platform_payoff(flat_pol, model.equilibrium(flat_pol, M_))
    assert pi_best >= pi_flat - 1e-6
