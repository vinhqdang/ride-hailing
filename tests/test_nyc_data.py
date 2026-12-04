"""Checks on the built NYC data products in data/nyc/.

Skipped when demand.npz has not been built. Build with:
    python3 -m rhsim.data.nyc --parquet ... --zones-zip ... --lookup ... --out data/nyc
"""

import csv
import json
from pathlib import Path

import numpy as np
import pytest

DATA = Path(__file__).resolve().parents[1] / "data" / "nyc"

pytestmark = pytest.mark.skipif(
    not (DATA / "demand.npz").exists(),
    reason="NYC data not built (data/nyc/demand.npz missing)",
)


@pytest.fixture(scope="module")
def arrays():
    demand = np.load(DATA / "demand.npz")
    od = np.load(DATA / "od_stats.npz")
    wait = np.load(DATA / "wait_stats.npz")
    zones = np.load(DATA / "demand.npz")["zone_ids"]
    return demand, od, wait, zones


def test_shapes_consistent(arrays):
    demand, od, wait, zones = arrays
    z = zones.size
    assert demand["lam"].shape == (96, z, z)
    assert int(demand["n_weekdays"]) > 0
    assert od["trip_min"].shape == (z, z)
    assert od["trip_miles"].shape == (z, z)
    assert od["count"].shape == (z, z)
    assert od["filled"].shape == (z, z)
    assert np.array_equal(od["zone_ids"], zones)
    assert wait["median_wait_min"].shape == (z, 24)
    assert np.array_equal(wait["zone_ids"], zones)

    with open(DATA / "zones.csv", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == z
    assert [int(r["LocationID"]) for r in rows] == zones.tolist()


def test_lam_nonnegative_and_finite(arrays):
    demand, _, _, _ = arrays
    lam = demand["lam"]
    assert np.all(np.isfinite(lam))
    assert np.all(lam >= 0)


def test_trip_minutes_positive_off_diagonal(arrays):
    _, od, _, _ = arrays
    trip_min = od["trip_min"]
    off = ~np.eye(trip_min.shape[0], dtype=bool)
    assert np.all(np.isfinite(trip_min[off]))
    assert np.all(trip_min[off] > 0)
    assert np.all(od["trip_miles"][off] > 0)


def test_regions_cover_zero_to_five(arrays):
    _, _, _, zones = arrays
    with open(DATA / "zones.csv", newline="") as fh:
        regions = np.array([int(r["region"]) for r in csv.DictReader(fh)])
    assert regions.min() >= 0 and regions.max() <= 5
    for r in range(6):
        assert np.any(regions == r), f"region {r} is empty"


def test_commission_hat_in_range():
    fare = json.loads((DATA / "fare_model.json").read_text())
    assert 0.0 < fare["commission_hat"] < 0.6
    assert set(["b0", "b_miles", "b_minutes", "r2"]) <= set(fare)
