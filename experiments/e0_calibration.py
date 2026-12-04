"""E0: calibrated latent demand on NYC data, equilibrium outcomes, and an ABS check.

Setting (log-logistic WTP, alpha = 2.5; the elasticity is at p = 1):
  - Observed trips per day (lam.sum()) are SERVED trips. The served target is therefore matched by
    a latent demand multiplier theta_D >= 1 (demand = theta_D * lam / q0), not by the outside option.
  - The reservation net hourly earning omega is an assumption, swept over {15, 20, 25} $/h.
  - cost_per_hour = 8, M = 60,000 driver-mass units, K = 24, default shifts.

For each omega in {15, 20, 25} and elasticity in {-0.1, -0.2, -0.5, -1.0}:
  1. calibrate theta_D so that the flat policy (p = 1, kappa = commission_hat) serves the target;
  2. report the flat equilibrium;
  3. report the Stackelberg policy (p in [0.5, 3], kappa in [0, 0.6]) with interior flags;
  4. report the fixed-commission Stackelberg (kappa = commission_hat, p optimised in [0.5, 3]).

Then a one-day ABS check at omega = 20, elasticity -0.2, scale 0.05, with equilibrium-sampled actions.

Outputs: results/e0/calibration.csv, results/e0/config.json, results/e0/abs_check.json.
Run from the repository root:  python3 experiments/e0_calibration.py
"""

from __future__ import annotations

import dataclasses
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rhsim.abs_sim import AgentSim  # noqa: E402
from rhsim.calibrate import calibrate_latent, model_with_theta  # noqa: E402
from rhsim.city import load_city  # noqa: E402
from rhsim.fsm import FluidModel  # noqa: E402
from rhsim.platform import flat, static_stackelberg  # noqa: E402

OMEGAS = [15.0, 20.0, 25.0]
ELASTICITIES = [-0.1, -0.2, -0.5, -1.0]
ALPHA = 2.5
M = 60_000.0
K = 24
COST = 8.0
KAPPA_BOUNDS = (0.0, 0.6)
P_BOUNDS = (0.5, 3.0)
DATA_DIR = ROOT / "data" / "nyc"
OUT_DIR = ROOT / "results" / "e0"
MATCH_N = 4.0
SENSITIVITY_N = [2.0, 8.0]
ABS_OMEGA = 20.0
ABS_ELASTICITY = -0.2
SCALE = 0.05


def _interior(value, bounds, rel_tol=1e-3):
    lo, hi = bounds
    w = hi - lo
    return bool(lo + rel_tol * w < value < hi - rel_tol * w)


def _outcome_row(omega, eps, label, model, policy, M_, theta, frac):
    x = model.equilibrium(policy, M_)
    s = model.day_summary(policy, x)
    s["eq_gap_rel"] = model.eq_gap(policy, x, relative=True)
    return {"omega": omega, "elasticity": eps, "policy": label, "theta_D": theta,
            "fraction_latent_served": frac, "p": float(np.mean(policy.price)),
            "kappa": float(policy.commission), **s}


def main():
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    city = load_city(str(DATA_DIR))
    target = float(city.lam.sum())
    rows, cal_info = [], {}
    for omega in OMEGAS:
        for eps in ELASTICITIES:
            base = FluidModel(city, K=K, elasticity=eps, alpha=ALPHA, cost_per_hour=COST, omega=omega,
                              match_sharpness=MATCH_N)
            flat_pol = flat(base.R, base.K, city.commission_hat)
            cal = calibrate_latent(base, M, flat_pol, omega, target)
            theta = cal["theta"]
            mdl = model_with_theta(base, theta, omega)
            key = f"{omega:g}|{eps:g}"
            cal_info[key] = cal

            rows.append({**_outcome_row(omega, eps, "flat", mdl, flat_pol, M, theta,
                                        cal["fraction_served"]),
                         "kappa_interior": "", "p_interior": "", "bracket_ok": cal["bracket_ok"]})

            sta = static_stackelberg(mdl, M, kappa_bounds=KAPPA_BOUNDS, p_bounds=P_BOUNDS,
                                     price_cap=P_BOUNDS[1], n_starts=3)
            p_s, k_s = float(sta.params.get("p", sta.price.mean())), float(sta.commission)
            rows.append({**_outcome_row(omega, eps, "stackelberg", mdl, sta, M, theta,
                                        cal["fraction_served"]),
                         "kappa_interior": _interior(k_s, KAPPA_BOUNDS),
                         "p_interior": _interior(p_s, P_BOUNDS), "bracket_ok": cal["bracket_ok"]})

            fixed = static_stackelberg(mdl, M, parametrisation="price_only", p_bounds=P_BOUNDS,
                                       price_cap=P_BOUNDS[1], n_starts=3)
            p_f = float(fixed.params.get("p", fixed.price.mean()))
            rows.append({**_outcome_row(omega, eps, "fixed_commission_stackelberg", mdl, fixed, M, theta,
                                        cal["fraction_served"]),
                         "kappa_interior": "", "p_interior": _interior(p_f, P_BOUNDS),
                         "bracket_ok": cal["bracket_ok"]})
            print(f"omega={omega:g} eps={eps:g}: theta={theta:.4f} frac={cal['fraction_served']:.3f} "
                  f"stackelberg p={p_s:.3f} kappa={k_s:.3f} | fixed-commission p={p_f:.3f}", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "calibration.csv", index=False)

    # sensitivity: calibrated theta_D for other matching sharpness values (flat policy only)
    sens_rows = []
    for n_alt in SENSITIVITY_N:
        for omega in OMEGAS:
            mdl_n = FluidModel(city, K=K, elasticity=-0.2, alpha=ALPHA, cost_per_hour=COST,
                               omega=omega, match_sharpness=n_alt)
            pol_n = flat(mdl_n.R, mdl_n.K, city.commission_hat)
            cal_n = calibrate_latent(mdl_n, M, pol_n, omega, target)
            sens_rows.append({"match_sharpness": n_alt, "omega": omega, "theta_D": cal_n["theta"],
                              "fraction_latent_served": cal_n["fraction_served"],
                              "bracket_ok": cal_n["bracket_ok"]})
            print(f"sensitivity n={n_alt:g} omega={omega:g}: theta={cal_n['theta']:.4f} "
                  f"frac={cal_n['fraction_served']:.3f}", flush=True)
    pd.DataFrame(sens_rows).to_csv(OUT_DIR / "theta_sensitivity_n.csv", index=False)

    # ABS check: omega = 20, elasticity -0.2, calibrated theta, equilibrium-sampled actions
    base = FluidModel(city, K=K, elasticity=ABS_ELASTICITY, alpha=ALPHA, cost_per_hour=COST,
                      omega=ABS_OMEGA, match_sharpness=MATCH_N)
    flat_pol = flat(base.R, base.K, city.commission_hat)
    cal = cal_info[f"{ABS_OMEGA:g}|{ABS_ELASTICITY:g}"]
    theta = cal["theta"]
    mdl = model_with_theta(base, theta, ABS_OMEGA)
    x = mdl.equilibrium(flat_pol, M)
    N = int(round(M * SCALE))
    actions = np.random.default_rng(0).choice(mdl.A, size=N, p=x / x.sum())
    city_theta = dataclasses.replace(city, lam=city.lam * theta)
    abs_check = {
        "omega": ABS_OMEGA, "elasticity": ABS_ELASTICITY, "theta_D": theta, "N_drivers": N,
        "scale": SCALE, "served_fsm_scaled": float(mdl.served_trips_per_day(flat_pol, x) * SCALE),
        "observed_served_per_day_target": target,
    }
    wait = np.load(DATA_DIR / "wait_stats.npz")
    med = np.asarray(wait["median_wait_min"], float).ravel()
    cnt = np.asarray(wait["count"], float).ravel()
    ok = np.isfinite(med) & (cnt > 0)
    order = np.argsort(med[ok])
    cum = np.cumsum(cnt[ok][order]) / cnt[ok].sum()
    abs_check["observed_median_wait_min"] = float(med[ok][order][np.searchsorted(cum, 0.5)])

    for label, iz in [("default_intrazone3", 3.0), ("spec_trip_matrix_pickup", None)]:
        sim = AgentSim(city_theta, scale=SCALE, omega=ABS_OMEGA, cost_per_hour=COST, alpha=ALPHA,
                       elasticity=ABS_ELASTICITY, shifts=mdl.shifts, K=K, seed=0,
                       intrazone_pickup_min=iz)
        t1 = time.time()
        res = sim.run_day(flat_pol, actions, np.random.default_rng(1))
        dt_run = time.time() - t1
        w = res.extra["waits"]
        abs_check.update({
            f"{label}_requests": int(res.requests), f"{label}_served": int(res.served),
            f"{label}_abandoned": int(res.abandoned),
            f"{label}_abandon_rate": float(res.extra["abandon_rate"]),
            f"{label}_mean_wait_min": float(res.mean_wait_min),
            f"{label}_median_wait_min": float(np.median(w)) if w.size else float("nan"),
            f"{label}_run_day_seconds": float(dt_run),
        })
    with open(OUT_DIR / "abs_check.json", "w") as fh:
        json.dump(abs_check, fh, indent=2)

    config = {
        "data_dir": str(DATA_DIR.relative_to(ROOT)), "omegas": OMEGAS, "elasticities": ELASTICITIES,
        "alpha": ALPHA, "M": M, "K": K, "cost_per_hour": COST, "theta_bounds": [1.0, 5.0],
        "kappa_bounds": list(KAPPA_BOUNDS), "p_bounds": list(P_BOUNDS),
        "target_served_per_day": target, "shifts": [list(s) for s in mdl.shifts],
        "pickup_minutes": mdl.pickup_minutes, "ref_shift_hours": mdl.ref_hours,
        "commission_hat": city.commission_hat, "intrazone_pickup_default_min": 3.0,
        "match_sharpness": MATCH_N, "sensitivity_match_sharpness": SENSITIVITY_N,
        "abs_repositioning": "deadhead to home region when outside; Stay inside region (default)",
        "calibration": cal_info, "runtime_s": time.time() - t0,
    }
    with open(OUT_DIR / "config.json", "w") as fh:
        json.dump(config, fh, indent=2, default=float)

    cols = ["omega", "elasticity", "policy", "theta_D", "fraction_latent_served", "p", "kappa",
            "kappa_interior", "p_interior", "off_share", "utilisation", "served_per_day",
            "mean_hourly_net_earnings", "rider_surplus", "platform_payoff", "driver_surplus",
            "welfare_total"]
    with pd.option_context("display.width", 260, "display.max_columns", 30,
                           "display.float_format", lambda v: f"{v:,.3f}"):
        print(df[cols].to_string(index=False))
    print("\nABS check:")
    for k, v in abs_check.items():
        print(f"  {k}: {v}")
    print(f"\nRuntime {time.time() - t0:.1f} s; outputs in {OUT_DIR}")


if __name__ == "__main__":
    main()
