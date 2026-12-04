"""City data: zones, regions, demand, travel times and base fares.

Shapes follow spec section 7. Zone-pair matrices are indexed [origin, destination].
Demand ``lam`` holds observed requests per period at multiplier p = 1 (latent-scaled).
The potential rider population used by the models is ``lam / q0`` (see riders.py).
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class City:
    """Zones, regions and pairwise trip attributes.

    Attributes
    ----------
    zone_ids : (Z,) int
        Identifiers of the zones (TLC LocationID for NYC, 1..Z for synthetic cities).
    region_of_zone : (Z,) int in [0, R)
        Region index of each zone.
    lam : (P, Z, Z) float
        Observed requests per period P (at p = 1, latent-scaled) for each origin-destination pair.
    trip_min : (Z, Z) float
        Travel minutes from origin to destination (also used as pickup time between zones).
    trip_miles : (Z, Z) float
        Trip distance in miles.
    base_fare : (Z, Z) float
        Base fare F_od = b0 + b_m * miles + b_t * minutes.
    commission_hat : float
        Estimated platform commission kappa_hat.
    period_minutes : int
        Length of one demand period in minutes (15 by default, so P = 96).
    xy : (Z, 2) float or None
        Zone coordinates in miles (synthetic) or feet (NYC); informational only.
    """

    zone_ids: np.ndarray
    region_of_zone: np.ndarray
    lam: np.ndarray
    trip_min: np.ndarray
    trip_miles: np.ndarray
    base_fare: np.ndarray
    commission_hat: float
    period_minutes: int = 15
    xy: np.ndarray | None = None

    @property
    def n_zones(self) -> int:
        return int(len(self.zone_ids))

    @property
    def n_regions(self) -> int:
        """Number of regions R = max(region_of_zone) + 1 (regions are 0..R-1)."""
        return int(np.max(self.region_of_zone)) + 1

    @property
    def n_periods(self) -> int:
        """Number of demand periods per day, P."""
        return int(self.lam.shape[0])

    def zones_in_region(self, r: int) -> np.ndarray:
        """Indices of zones belonging to region r."""
        return np.flatnonzero(self.region_of_zone == r)

    def validate(self) -> None:
        """Check shapes and that every region index in [0, R) has at least one zone."""
        Z = self.n_zones
        P = self.n_periods
        assert self.lam.shape == (P, Z, Z), f"lam shape {self.lam.shape} != {(P, Z, Z)}"
        for name in ("trip_min", "trip_miles", "base_fare"):
            arr = getattr(self, name)
            assert arr.shape == (Z, Z), f"{name} shape {arr.shape} != {(Z, Z)}"
        assert self.region_of_zone.shape == (Z,)
        assert np.all(self.lam >= 0), "negative demand"
        assert np.all(self.trip_min > 0), "non-positive trip times"
        for r in range(self.n_regions):
            assert len(self.zones_in_region(r)) > 0, f"region {r} is empty"
        assert (24 * 60) % self.period_minutes == 0


def synthetic_city(n_zones: int = 12, n_regions: int = 3, seed: int = 0,
                   daily_requests: float = 180_000.0, n_periods: int = 96,
                   commission_hat: float = 0.25) -> City:
    """Random synthetic city on a 5 x 5 mile square.

    Construction:
      - zone centroids ~ Uniform([0,5]^2) miles;
      - regions are equal-count bands of zone northing (y coordinate), region in [0, R);
      - trip_miles = Euclidean distance; trip_min = miles / 12 mph * 60 + 2 min;
      - base_fare = 2.5 + 1.5 * miles + 0.5 * trip_min;
      - demand: lam[p, o, d] = daily_requests * prof[p] * G[o, d], where
        G[o, d] proportional to w_o[o] * w_d[d] * exp(-miles/2) (lognormal weights), and
        prof[p] is a double-peaked daily profile (morning 08:00, evening 18:00), summing to 1.
    """
    rng = np.random.default_rng(seed)
    Z, R = n_zones, n_regions
    xy = rng.uniform(0.0, 5.0, size=(Z, 2))
    miles = np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=-1)
    trip_min = miles / 12.0 * 60.0 + 2.0
    base_fare = 2.5 + 1.5 * miles + 0.5 * trip_min

    order = np.argsort(xy[:, 1], kind="stable")
    region = np.empty(Z, dtype=int)
    region[order] = np.minimum(np.arange(Z) * R // Z, R - 1)

    w_o = rng.lognormal(0.0, 0.4, Z)
    w_d = rng.lognormal(0.0, 0.4, Z)
    G = w_o[:, None] * w_d[None, :] * np.exp(-miles / 2.0)
    G /= G.sum()

    hours = (np.arange(n_periods) + 0.5) * 24.0 / n_periods
    prof = (0.4
            + np.exp(-0.5 * ((hours - 8.0) / 2.0) ** 2)
            + 1.2 * np.exp(-0.5 * ((hours - 18.0) / 2.5) ** 2)
            + 0.3 * np.exp(-0.5 * ((hours - 13.0) / 3.0) ** 2))
    prof /= prof.sum()
    lam = daily_requests * prof[:, None, None] * G[None, :, :]

    city = City(
        zone_ids=np.arange(1, Z + 1),
        region_of_zone=region,
        lam=lam,
        trip_min=trip_min,
        trip_miles=miles,
        base_fare=base_fare,
        commission_hat=commission_hat,
        period_minutes=24 * 60 // n_periods,
        xy=xy,
    )
    city.validate()
    return city


def _read_zones(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Read zones.csv (LocationID, zone, region, x_ft, y_ft)."""
    ids, regions, xy = [], [], []
    with path.open(newline="") as fh:
        for row in csv.DictReader(fh):
            ids.append(int(row["LocationID"]))
            regions.append(int(float(row["region"])))
            xy.append((float(row["x_ft"]), float(row["y_ft"])))
    return np.asarray(ids), np.asarray(regions), np.asarray(xy)


def _reindex(ids_src: np.ndarray, ids_target: np.ndarray) -> np.ndarray:
    """Permutation p such that ids_src[p] == ids_target."""
    pos = {int(i): j for j, i in enumerate(ids_src)}
    return np.asarray([pos[int(i)] for i in ids_target], dtype=int)


def load_city(dir: str = "data/nyc", latent_multiplier: float = 1.0) -> City:
    """Load the NYC (Manhattan) city built by ``rhsim.data.nyc.build_nyc``.

    Reads ``zones.csv``, ``demand.npz``, ``od_stats.npz`` and ``fare_model.json`` from ``dir``.
    Zone order is taken from ``zones.csv``; other files are re-indexed to that order.
    The base fare is F_od = b0 + b_m * miles_od + b_t * min_od. Demand is multiplied by
    ``latent_multiplier`` (theta_D >= 1 in the spec).
    """
    root = Path(dir)
    zone_ids, raw_region, xy = _read_zones(root / "zones.csv")
    regions_sorted = sorted(set(int(r) for r in raw_region))
    region_map = {r: i for i, r in enumerate(regions_sorted)}
    region_of_zone = np.asarray([region_map[int(r)] for r in raw_region], dtype=int)

    dem = np.load(root / "demand.npz")
    perm_d = _reindex(dem["zone_ids"], zone_ids)
    lam = np.asarray(dem["lam"], dtype=float)[:, perm_d][:, :, perm_d] * latent_multiplier

    od = np.load(root / "od_stats.npz")
    perm_o = _reindex(od["zone_ids"], zone_ids)
    trip_min = np.asarray(od["trip_time"] if "trip_time" in od.files else od["trip_min"],
                          dtype=float)[np.ix_(perm_o, perm_o)]
    trip_miles = np.asarray(od["trip_miles"], dtype=float)[np.ix_(perm_o, perm_o)]

    with (root / "fare_model.json").open() as fh:
        fare = json.load(fh)
    b_m = fare["b_m"] if "b_m" in fare else fare["b_miles"]
    b_t = fare["b_t"] if "b_t" in fare else fare["b_minutes"]
    base_fare = fare["b0"] + b_m * trip_miles + b_t * trip_min

    P = lam.shape[0]
    city = City(
        zone_ids=zone_ids,
        region_of_zone=region_of_zone,
        lam=lam,
        trip_min=trip_min,
        trip_miles=trip_miles,
        base_fare=base_fare,
        commission_hat=float(fare["commission_hat"]),
        period_minutes=24 * 60 // P,
        xy=xy,
    )
    city.validate()
    return city
