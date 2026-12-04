"""Omega calibration to a served-trips target, and the day summary."""
import numpy as np

from rhsim.calibrate import calibrate_omega, served_at_omega
from rhsim.city import synthetic_city
from rhsim.fsm import FluidModel
from rhsim.platform import flat

M = 30000.0


def _setup():
    city = synthetic_city(seed=0)
    model = FluidModel(city, omega=10.0)
    pol = flat(model.R, model.K, city.commission_hat)
    return city, model, pol


def test_served_decreasing_in_omega_and_omega_restored():
    _, model, pol = _setup()
    s_low = served_at_omega(model, pol, M, 2.0)
    s_high = served_at_omega(model, pol, M, 30.0)
    assert s_low > s_high
    assert model.omega == 10.0


def test_calibrate_omega_recovers_known_value():
    _, model, pol = _setup()
    target = served_at_omega(model, pol, M, 12.0)
    out = calibrate_omega(model, M, pol, target, lo=0.0, hi=200.0, tol=1e-6)
    assert out["bracket_ok"]
    assert abs(out["omega"] - 12.0) < 1e-2
    assert abs(out["served_per_day"] - target) <= 1e-5 * target
    assert model.omega == 10.0


def test_calibrate_omega_flags_unreachable_target():
    city, model, pol = _setup()
    target = 1.5 * city.lam.sum()          # more than all demand can be served
    out = calibrate_omega(model, M, pol, target, lo=0.0, hi=200.0)
    assert not out["bracket_ok"]


def test_day_summary_consistent():
    _, model, pol = _setup()
    x = model.equilibrium(pol, M)
    s = model.day_summary(pol, x)
    assert 0.0 <= s["utilisation"] <= 1.0
    assert np.isclose(s["served_per_day"], model.served_trips_per_day(pol, x))
    assert np.isclose(s["welfare_total"], s["rider_surplus"] + s["driver_surplus"] + s["platform_payoff"])
    # when the off option is used, indifference makes active drivers earn exactly omega per hour
    assert s["off_share"] > 0
    assert abs(s["mean_hourly_net_earnings"] - model.omega) < 1e-3


def test_calibrate_latent_recovers_known_theta():
    from rhsim.calibrate import calibrate_latent, served_at_theta

    _, model, pol = _setup()
    omega, theta0 = 20.0, 1.7
    target = served_at_theta(model, pol, M, theta0, omega)
    out = calibrate_latent(model, M, pol, omega, target, lo=1.0, hi=5.0, tol=1e-7)
    assert out["bracket_ok"]
    assert abs(out["theta"] - theta0) / theta0 < 1e-3
    assert abs(out["served_per_day"] - target) <= 1e-5 * target
    assert 0.0 < out["fraction_served"] < 1.0
    assert model.omega == 10.0


def test_calibrate_latent_flags_unreachable_target():
    from rhsim.calibrate import calibrate_latent

    city, model, pol = _setup()
    out = calibrate_latent(model, M, pol, 20.0, 10.0 * city.lam.sum(), lo=1.0, hi=5.0)
    assert not out["bracket_ok"]
