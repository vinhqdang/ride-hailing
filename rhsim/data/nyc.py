"""Build the NYC (Manhattan) data products used by the ride-hailing simulator.

Spec: docs/deep_dives/strategic_agents/model_design.md, sections 2 and 7.

Usage:
    python3 -m rhsim.data.nyc --parquet FHVHV.parquet --zones-zip taxi_zones.zip \
        --lookup taxi_zone_lookup.csv --out data/nyc
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

PERIOD_MINUTES = 15
N_PERIODS = 96
N_REGIONS = 6
MIN_OBS = 20
FT_PER_MILE = 5280.0
FILL_MIN_MILES = 0.3
FILL_DETOUR = 1.3
FILL_DIAG_MILES = 0.5
FIT_SAMPLE = 2_000_000
FIT_SEED = 0
BATCH_ROWS = 1_000_000
SOURCE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/fhvhv_tripdata_2024-03.parquet"

COLUMNS = [
    "request_datetime",
    "pickup_datetime",
    "PULocationID",
    "DOLocationID",
    "trip_miles",
    "trip_time",
    "base_passenger_fare",
    "driver_pay",
]


# ---------------------------------------------------------------------------
# Zones and geometry
# ---------------------------------------------------------------------------


def polygon_centroid(points, parts):
    """Area-weighted centroid of a (multi-part, possibly holed) shapefile polygon.

    Works for any ring orientation because each ring's signed area weights its
    own centroid and the ratio is taken over the summed signed area.
    """
    pts = np.asarray(points, dtype=float)
    bounds = list(parts) + [len(pts)]
    total_a = cx_acc = cy_acc = 0.0
    for start, stop in zip(bounds[:-1], bounds[1:]):
        ring = pts[start:stop]
        if len(ring) < 3:
            continue
        x, y = ring[:, 0], ring[:, 1]
        x1, y1 = np.roll(x, -1), np.roll(y, -1)
        cross = x * y1 - x1 * y
        a = 0.5 * cross.sum()
        if a == 0.0:
            continue
        total_a += a
        cx_acc += a * ((x + x1) * cross).sum() / (6.0 * a)
        cy_acc += a * ((y + y1) * cross).sum() / (6.0 * a)
    if abs(total_a) < 1e-9:
        return float(pts[:, 0].mean()), float(pts[:, 1].mean())
    return float(cx_acc / total_a), float(cy_acc / total_a)


def load_manhattan_zones(lookup_csv, zones_zip):
    """Return (zone_ids, names, x_ft, y_ft, regions, dropped_ids) for Manhattan zones.

    Zones are sorted by LocationID. Zones listed in the lookup but missing from
    the shapefile are dropped and reported. Regions are equal-count quantile
    bands of centroid northing (y): region 0 is the southernmost.
    """
    import shapefile  # pyshp; reads the zip archive directly

    lookup = pd.read_csv(lookup_csv)
    man = lookup[lookup["Borough"] == "Manhattan"]
    names = dict(zip(man["LocationID"].astype(int), man["Zone"].astype(str)))

    centroids = {}
    reader = shapefile.Reader(str(zones_zip))
    for sr in reader.iterShapeRecords():
        loc = int(sr.record["LocationID"])
        if loc in names:
            centroids[loc] = polygon_centroid(sr.shape.points, sr.shape.parts)

    zone_ids = np.array(sorted(centroids), dtype=np.int64)
    dropped = sorted(set(names) - set(centroids))
    if zone_ids.size < N_REGIONS:
        raise ValueError(f"need at least {N_REGIONS} Manhattan zones, found {zone_ids.size}")

    x_ft = np.array([centroids[z][0] for z in zone_ids])
    y_ft = np.array([centroids[z][1] for z in zone_ids])
    n = zone_ids.size
    order = np.argsort(y_ft, kind="stable")
    regions = np.empty(n, dtype=np.int64)
    regions[order] = (np.arange(n) * N_REGIONS) // n
    zone_names = [names[int(z)] for z in zone_ids]
    return zone_ids, zone_names, x_ft, y_ft, regions, dropped


# ---------------------------------------------------------------------------
# Parquet scan
# ---------------------------------------------------------------------------


def _zone_index(column, lut):
    """Map LocationID values to 0..Z-1 indices; -1 for nulls or non-Manhattan zones."""
    raw = np.asarray(column.to_numpy(zero_copy_only=False), dtype=float)
    finite = np.isfinite(raw)
    ids = np.where(finite, raw, -1).astype(np.int64)
    out = np.full(ids.shape, -1, dtype=np.int64)
    in_range = (ids >= 0) & (ids < lut.size)
    out[in_range] = lut[ids[in_range]]
    return out


def _scan_parquet(parquet_path, zone_ids, month_start, month_end):
    """One streaming pass over the parquet file.

    Returns the weekday demand histogram (flat over period, origin, destination),
    the kept-trip arrays, and bookkeeping counts.
    """
    n_z = zone_ids.size
    lut = np.full(int(zone_ids.max()) + 1, -1, dtype=np.int64)
    lut[zone_ids] = np.arange(n_z)

    demand = np.zeros(N_PERIODS * n_z * n_z, dtype=np.int64)
    kept = {k: [] for k in ("o", "d", "tmin", "miles", "fare", "pay", "wait", "hour")}
    counts = {"rows": 0, "manhattan_pairs": 0, "requests_in_month": 0, "weekday_requests": 0,
              "kept": 0, "negative_wait": 0}

    pf = pq.ParquetFile(parquet_path)
    for batch in pf.iter_batches(batch_size=BATCH_ROWS, columns=COLUMNS):
        counts["rows"] += batch.num_rows
        req = batch.column("request_datetime").to_numpy(zero_copy_only=False)
        pick = batch.column("pickup_datetime").to_numpy(zero_copy_only=False)
        pu = _zone_index(batch.column("PULocationID"), lut)
        do = _zone_index(batch.column("DOLocationID"), lut)
        miles = np.asarray(batch.column("trip_miles").to_numpy(zero_copy_only=False), dtype=float)
        tt = np.asarray(batch.column("trip_time").to_numpy(zero_copy_only=False), dtype=float)
        fare = np.asarray(batch.column("base_passenger_fare").to_numpy(zero_copy_only=False), dtype=float)
        pay = np.asarray(batch.column("driver_pay").to_numpy(zero_copy_only=False), dtype=float)

        has_req = ~np.isnat(req)
        mm = (pu >= 0) & (do >= 0) & has_req
        counts["manhattan_pairs"] += int(mm.sum())

        # Demand: every Manhattan-to-Manhattan request in the month, weekdays only.
        in_month = mm & (req >= month_start) & (req < month_end)
        counts["requests_in_month"] += int(in_month.sum())
        idx = np.flatnonzero(in_month)
        r = req[idx]
        day = r.astype("datetime64[D]")
        weekday = (day.astype(np.int64) + 3) % 7  # 1970-01-01 was a Thursday; Monday = 0
        wk = weekday < 5
        idx, r, day = idx[wk], r[wk], day[wk]
        counts["weekday_requests"] += int(idx.size)
        minute = ((r - day.astype("datetime64[us]")) / np.timedelta64(1, "m")).astype(np.int64)
        period = np.clip(minute // PERIOD_MINUTES, 0, N_PERIODS - 1)
        flat = (period * n_z + pu[idx]) * n_z + do[idx]
        demand += np.bincount(flat, minlength=demand.size)

        # Kept trips: Manhattan pair, trip_time > 60 s, miles > 0, fare > 0.
        good = mm & (tt > 60) & (miles > 0) & (fare > 0) & ~np.isnat(pick)
        gi = np.flatnonzero(good)
        if gi.size == 0:
            continue
        wait = (pick[gi] - req[gi]) / np.timedelta64(1, "m")
        neg = wait < 0
        counts["negative_wait"] += int(neg.sum())
        wait = np.where(neg, np.nan, wait)
        hour = ((req[gi] - req[gi].astype("datetime64[D]")) / np.timedelta64(1, "h")).astype(np.int64)

        kept["o"].append(pu[gi].astype(np.int16))
        kept["d"].append(do[gi].astype(np.int16))
        kept["tmin"].append(tt[gi] / 60.0)
        kept["miles"].append(miles[gi])
        kept["fare"].append(fare[gi])
        kept["pay"].append(np.where(pay[gi] > 0, pay[gi], np.nan))
        kept["wait"].append(wait)
        kept["hour"].append(hour.astype(np.int8))
        counts["kept"] += int(gi.size)

    arrays = {k: np.concatenate(v) if v else np.zeros(0) for k, v in kept.items()}
    return demand.reshape(N_PERIODS, n_z, n_z), arrays, counts


# ---------------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------------


def _od_stats(arrays, zone_ids, x_ft, y_ft):
    n_z = zone_ids.size
    o, d = arrays["o"].astype(np.int64), arrays["d"].astype(np.int64)
    key = o * n_z + d
    df = pd.DataFrame({"key": key, "tmin": arrays["tmin"], "miles": arrays["miles"]})
    grouped = df.groupby("key")
    cnt_s = grouped.size()
    med_t = grouped["tmin"].median()
    med_m = grouped["miles"].median()

    count = np.zeros(n_z * n_z, dtype=np.int64)
    trip_min = np.full(n_z * n_z, np.nan)
    trip_miles = np.full(n_z * n_z, np.nan)
    count[cnt_s.index.to_numpy()] = cnt_s.to_numpy()
    trip_min[med_t.index.to_numpy()] = med_t.to_numpy()
    trip_miles[med_m.index.to_numpy()] = med_m.to_numpy()
    count = count.reshape(n_z, n_z)
    trip_min = trip_min.reshape(n_z, n_z)
    trip_miles = trip_miles.reshape(n_z, n_z)

    # Speed fit: median of miles per hour over all kept trips.
    v_fit = float(np.median(arrays["miles"] / (arrays["tmin"] / 60.0)))

    dx = x_ft[:, None] - x_ft[None, :]
    dy = y_ft[:, None] - y_ft[None, :]
    centroid_miles = np.hypot(dx, dy) / FT_PER_MILE

    diag = np.eye(n_z, dtype=bool)
    sparse = count < MIN_OBS
    # Off-diagonal sparse pairs: detour-adjusted centroid distance.
    fill_off = sparse & ~diag
    fill_miles = np.maximum(FILL_MIN_MILES, FILL_DETOUR * centroid_miles)
    # Diagonal sparse pairs: keep the within-zone median where any trip exists, else 0.5 mile.
    diag_none = diag & (count == 0)
    fill_diag = diag_none
    fill = fill_off | fill_diag

    trip_miles = np.where(fill_off, fill_miles, trip_miles)
    trip_miles = np.where(fill_diag, FILL_DIAG_MILES, trip_miles)
    trip_min = np.where(fill, trip_miles / v_fit * 60.0, trip_min)

    return {
        "trip_min": trip_min,
        "trip_miles": trip_miles,
        "count": count,
        "filled": fill,
        "v_fit_mph": v_fit,
    }


def _fare_model(arrays):
    n = arrays["fare"].size
    rng = np.random.default_rng(FIT_SEED)
    idx = rng.choice(n, size=FIT_SAMPLE, replace=False) if n > FIT_SAMPLE else np.arange(n)
    y = arrays["fare"][idx]
    X = np.column_stack([np.ones(idx.size), arrays["miles"][idx], arrays["tmin"][idx]])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float((resid ** 2).sum()) / ss_tot

    pay = arrays["pay"]
    ratio = pay[np.isfinite(pay)] / arrays["fare"][np.isfinite(pay)]
    med_ratio = float(np.median(ratio))
    return {
        "model": "OLS base_passenger_fare ~ 1 + trip_miles + trip_time_minutes",
        "b0": float(beta[0]),
        "b_miles": float(beta[1]),
        "b_minutes": float(beta[2]),
        "r2": r2,
        "n_fit": int(idx.size),
        "n_kept": int(n),
        "fit_seed": FIT_SEED,
        "median_driver_pay_ratio": med_ratio,
        "commission_hat": 1.0 - med_ratio,
        "log_ratio_std": float(np.std(np.log(ratio))),
        "n_ratio": int(ratio.size),
    }


def _wait_stats(arrays, zone_ids):
    n_z = zone_ids.size
    key = arrays["o"].astype(np.int64) * 24 + arrays["hour"].astype(np.int64)
    wait = arrays["wait"]
    ok = np.isfinite(wait)
    df = pd.DataFrame({"key": key[ok], "wait": wait[ok]})
    grouped = df.groupby("key")["wait"]
    cnt_s = grouped.size()
    med_s = grouped.median()
    count = np.zeros(n_z * 24, dtype=np.int64)
    med = np.full(n_z * 24, np.nan)
    count[cnt_s.index.to_numpy()] = cnt_s.to_numpy()
    med[med_s.index.to_numpy()] = med_s.to_numpy()
    count = count.reshape(n_z, 24)
    med = med.reshape(n_z, 24)
    med = np.where(count >= MIN_OBS, med, np.nan)
    return med, count


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------


def _file_bytes(path):
    return Path(path).stat().st_size


def build_nyc(parquet_path, zones_zip, lookup_csv, out_dir="data/nyc", month_label="2024-03"):
    """Build all NYC products into out_dir and return a summary dict."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    month_start = np.datetime64(f"{month_label}-01")
    month_end = (pd.Timestamp(f"{month_label}-01") + pd.DateOffset(months=1)).strftime("%Y-%m-%d")
    month_end = np.datetime64(month_end)
    n_weekdays = int(np.busday_count(month_start, month_end))

    zone_ids, zone_names, x_ft, y_ft, regions, dropped = load_manhattan_zones(lookup_csv, zones_zip)
    demand, arrays, counts = _scan_parquet(parquet_path, zone_ids, month_start, month_end)
    if arrays["o"].size == 0:
        raise ValueError("no trips survived the filters")

    lam = (demand / float(n_weekdays)).astype(np.float32)
    od = _od_stats(arrays, zone_ids, x_ft, y_ft)
    fare = _fare_model(arrays)
    wait_med, wait_count = _wait_stats(arrays, zone_ids)

    zones_df = pd.DataFrame({
        "LocationID": zone_ids,
        "zone": zone_names,
        "region": regions,
        "x_ft": np.round(x_ft, 3),
        "y_ft": np.round(y_ft, 3),
    })
    zones_df.to_csv(out / "zones.csv", index=False, quoting=csv.QUOTE_NONNUMERIC)

    np.savez_compressed(out / "demand.npz", lam=lam, zone_ids=zone_ids, n_weekdays=np.int64(n_weekdays))
    np.savez_compressed(
        out / "od_stats.npz",
        trip_min=od["trip_min"],
        trip_miles=od["trip_miles"],
        count=od["count"],
        filled=od["filled"],
        zone_ids=zone_ids,
    )
    np.savez_compressed(
        out / "wait_stats.npz",
        median_wait_min=wait_med,
        count=wait_count,
        zone_ids=zone_ids,
    )
    fare_out = dict(fare)
    fare_out.update({
        "v_fit_mph": od["v_fit_mph"],
        "month": month_label,
        "source_url": SOURCE_URL,
    })
    (out / "fare_model.json").write_text(json.dumps(fare_out, indent=2) + "\n")

    files = {}
    for name in ("zones.csv", "demand.npz", "od_stats.npz", "wait_stats.npz", "fare_model.json"):
        files[name] = _file_bytes(out / name)

    summary = {
        "month": month_label,
        "n_rows_read": counts["rows"],
        "n_manhattan_pair_requests": counts["manhattan_pairs"],
        "n_requests_in_month": counts["requests_in_month"],
        "n_weekdays": n_weekdays,
        "n_weekday_requests": counts["weekday_requests"],
        "n_trips_kept": counts["kept"],
        "n_negative_wait_dropped": counts["negative_wait"],
        "n_zones": int(zone_ids.size),
        "zones_dropped_missing_from_shapefile": dropped,
        "n_regions": N_REGIONS,
        "region_sizes": np.bincount(regions, minlength=N_REGIONS).tolist(),
        "total_weekday_daily_requests": float(lam.sum(dtype=np.float64)),
        "od_pairs_filled": int(od["filled"].sum()),
        "od_pairs_total": int(zone_ids.size ** 2),
        "v_fit_mph": od["v_fit_mph"],
        "fare": {k: fare[k] for k in ("b0", "b_miles", "b_minutes", "r2", "n_fit")},
        "commission_hat": fare["commission_hat"],
        "median_driver_pay_ratio": fare["median_driver_pay_ratio"],
        "log_ratio_std": fare["log_ratio_std"],
        "output_bytes": files,
        "output_bytes_total": int(sum(files.values())),
    }
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--parquet", required=True)
    parser.add_argument("--zones-zip", required=True)
    parser.add_argument("--lookup", required=True)
    parser.add_argument("--out", default="data/nyc")
    parser.add_argument("--month", default="2024-03")
    args = parser.parse_args(argv)
    summary = build_nyc(args.parquet, args.zones_zip, args.lookup, out_dir=args.out, month_label=args.month)
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    main()
