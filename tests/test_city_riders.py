"""City construction, file loading, and log-logistic rider WTP."""
import csv
import json

import numpy as np
import pytest
from scipy.integrate import quad

from rhsim.city import load_city, synthetic_city
from rhsim.fsm import ein
from rhsim.riders import RiderParams, calibrate


def test_synthetic_city_structure():
    c = synthetic_city(n_zones=12, n_regions=3, seed=0)
    assert c.n_zones == 12 and c.n_regions == 3 and c.n_periods == 96
    assert np.allclose(c.trip_min, c.trip_miles / 12 * 60 + 2)
    assert np.allclose(c.base_fare, 2.5 + 1.5 * c.trip_miles + 0.5 * c.trip_min)
    assert np.isclose(c.lam.sum(), 180_000.0)
    assert set(np.unique(c.region_of_zone)) == {0, 1, 2}


def test_load_city_from_files(tmp_path):
    ids = np.array([1, 2, 3])
    with (tmp_path / "zones.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["LocationID", "zone", "region", "x_ft", "y_ft"])
        w.writerow([1, "A", 10, 0.0, 0.0])
        w.writerow([2, "B", 20, 100.0, 50.0])
        w.writerow([3, "C", 10, 200.0, 0.0])
    rng = np.random.default_rng(0)
    perm = np.array([2, 0, 1])          # demand and OD files store zones in another order
    ids_file = ids[perm]
    lam = rng.uniform(0, 3, size=(96, 3, 3))
    np.savez(tmp_path / "demand.npz", lam=lam[:, perm][:, :, perm], zone_ids=ids_file, n_weekdays=20)
    trip_min = np.array([[2.0, 10, 12], [10, 3, 8], [12, 8, 4]])
    miles = np.array([[0.5, 2.0, 2.5], [2.0, 0.5, 1.5], [2.5, 1.5, 0.5]])
    np.savez(tmp_path / "od_stats.npz", trip_min=trip_min[perm][:, perm],
             trip_miles=miles[perm][:, perm], zone_ids=ids_file)
    # key names as written by the NYC builder
    (tmp_path / "fare_model.json").write_text(json.dumps(
        {"b0": 2.5, "b_miles": 1.5, "b_minutes": 0.5, "commission_hat": 0.22}))
    city = load_city(str(tmp_path), latent_multiplier=1.5)
    assert city.n_zones == 3 and city.n_regions == 2
    assert np.array_equal(city.zone_ids, ids)
    assert np.allclose(city.lam, 1.5 * lam)
    assert np.allclose(city.base_fare, 2.5 + 1.5 * miles + 0.5 * trip_min)
    assert np.isclose(city.commission_hat, 0.22)


@pytest.mark.parametrize("target", [-0.1, -0.2, -0.5, -1.0])
def test_elasticity_calibration(target):
    rp = calibrate(target, alpha=2.5)
    h = 1e-6
    fd = (np.log(rp.request_prob(np.exp(h))) - np.log(rp.request_prob(np.exp(-h)))) / (2 * h)
    assert abs(float(fd) - target) < 1e-3
    assert abs(rp.elasticity() - target) < 1e-9
    assert np.isclose(rp.q0, 1 + target / 2.5)
    assert np.isclose(rp.elasticity_at(1.7), -2.5 * (1 - rp.request_prob(1.7)))


def test_survival_and_sampling_consistent():
    rp = calibrate(-0.5, alpha=2.5)
    rng = np.random.default_rng(2)
    u = rp.sample_wtp(rng, 1_000_000)
    for p in [0.8, 1.0, 1.5, 2.5]:
        assert abs(np.mean(u >= p) - float(rp.request_prob(p))) < 2e-3


def test_surplus_matches_quadrature_and_monte_carlo():
    rp = calibrate(-0.2, alpha=2.5)
    rng = np.random.default_rng(1)
    u = rp.sample_wtp(rng, 2_000_000)
    for p in [0.5, 1.0, 1.3, 2.0]:
        quad_val = quad(lambda x: float(rp.request_prob(x)), p, np.inf)[0]
        mc = np.mean(np.maximum(u - p, 0.0))
        cf = float(rp.surplus_fraction(p))
        assert abs(cf - quad_val) / quad_val < 1e-6
        assert abs(mc - cf) / cf < 0.03


def test_revenue_max_price_is_maximiser():
    rp = calibrate(-0.2, alpha=2.5)
    grid = np.linspace(0.3, 8, 200001)
    rev = grid * rp.request_prob(grid)
    p_num = grid[np.argmax(rev)]
    assert abs(p_num - rp.revenue_max_price()) < 1e-3
    # p_rev = e^m (alpha-1)^(-1/alpha); the (alpha-1)^(+1/alpha) form is not the maximiser
    assert abs(rp.revenue_max_price() - rp.c * (rp.alpha - 1) ** (-1 / rp.alpha)) < 1e-12


def test_alpha_and_elasticity_domain_errors():
    with pytest.raises(ValueError):
        RiderParams(alpha=1.0, m=0.0)
    with pytest.raises(ValueError):
        calibrate(-0.2, alpha=0.9)
    with pytest.raises(ValueError):
        calibrate(-3.0, alpha=2.5)


def test_ein_matches_quadrature():
    ys = np.array([1e-4, 0.5, 2.0, 3.0, 50.0])
    ref = np.array([quad(lambda t: (1 - np.exp(-t)) / t, 0, y)[0] for y in ys])
    assert np.allclose(ein(ys), ref, rtol=1e-9, atol=1e-12)
