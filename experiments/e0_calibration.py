"""E0: calibration of the latent demand multiplier and FSM/ABS checks on NYC data.

Reservation net hourly earnings are assumptions. Two designs are run:
  - single outside option omega in {15, 20, 25} $/h (one class);
  - heterogeneous outside options: 5 classes with omega_c in {12, 16, 20, 24, 28} $/h and equal masses,
    total mass M = 60000 split equally.
For each design and elasticity in {-0.2, -0.5} the latent multiplier theta_D is calibrated so that the
flat-commission equilibrium serves the observed trips per day. Then three policies are compared:
flat (commission_hat), Stackelberg (commission and price optimised) and fixed-commission Stackelberg
(price only, commission fixed at commission_hat). Matching sharpness n = 4; theta_D sensitivity for
n in {2, 8} is reported for the single-omega designs.

ABS check (omega = 20, elasticity -0.2, calibrated theta, equilibrium-sampled actions, scale 0.05):
served vs FSM scaled, abandonment, mean/median wait vs observed median 3.67 min, and the mean working
payoff gap between ABS drivers and the FSM equilibrium. The same check is run for the heterogeneous design.

Outputs: results/e0/calibration.csv, theta_sensitivity_n.csv, abs_check.json, config.json.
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
from rhsim.fsm import DEFAULT_OMEGA_CLASSES, FluidModel  # noqa: E402
from rhsim.platform import flat, static_stackelberg  # noqa: E402

OMEGAS = [15.0, 20.0, 25.0]
HETERO_OMEGAS = list(DEFAULT_OMEGA_CLASSES)
ELASTICITIES = [-0.2, -0.5]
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


def _outcome_row(design, eps, label, model, policy, M_, theta, frac):
    x = model.equilibrium(policy, M_)
    s = model.day_summary(policy, x)
    s["eq_gap_rel"] = model.eq_gap(policy, x, relative=True)
    return {"design": design, "elasticity": eps, "policy": label, "theta_D": theta,
            "fraction_latent_served": frac, "p": float(np.mean(policy.price)),
            "kappa": float(policy.commission), **s}


def _mean_working_gap(model, policy, x, abs_res, scale):
    """Gap between the ABS mean payoff of working drivers and the FSM working payoff at the FSM equilibrium."""
    working = np.arange(model.A) != model.off
    x_tot = np.atleast_2d(x).sum(axis=0)
    fsm_work = float(np.sum(x_tot[working] * model.class_payoffs(policy, np.atleast_2d(x))[0][working])
                     / x_tot[working].sum())
    on_work = np.asarray(abs_res.action_counts)[working].sum() > 0
    counts = abs_res.action_counts
    abs_work = float(np.nansum(counts[working] * abs_res.action_payoff[working]) / counts[working].sum()) \
        if on_work else float("nan")
    return {"fsm_mean_working_payoff": fsm_work, "abs_mean_working_payoff": abs_work,
            "working_payoff_gap": abs_work - fsm_work}


def _calibrate_and_compare(city, design, omega, omega_classes, eps, target, rows):
    if omega_classes is None:
        base = FluidModel(city, K=K, elasticity=eps, alpha=ALPHA, cost_per_hour=COST, omega=omega,
                          match_sharpness=MATCH_N)
        omega_arg = omega
    else:
        base = FluidModel(city, K=K, elasticity=eps, alpha=ALPHA, cost_per_hour=COST,
                          omega_classes=omega_classes, match_sharpness=MATCH_N)
        omega_arg = None
    flat_pol = flat(base.R, base.K, city.commission_hat)
    cal = calibrate_latent(base, M, flat_pol, omega_arg, target)
    theta = cal["theta"]
    mdl = model_with_theta(base, theta, omega_arg)
    rows.append({**_outcome_row(design, eps, "flat", mdl, flat_pol, M, theta, cal["fraction_served"]),
                 "kappa_interior": "", "p_interior": "", "bracket_ok": cal["bracket_ok"]})
    sta = static_stackelberg(mdl, M, kappa_bounds=KAPPA_BOUNDS, p_bounds=P_BOUNDS,
                             price_cap=P_BOUNDS[1], n_starts=3)
    p_s, k_s = float(sta.params.get("p", sta.price.mean())), float(sta.commission)
    rows.append({**_outcome_row(design, eps, "stackelberg", mdl, sta, M, theta, cal["fraction_served"]),
                 "kappa_interior": _interior(k_s, KAPPA_BOUNDS),
                 "p_interior": _interior(p_s, P_BOUNDS), "bracket_ok": cal["bracket_ok"]})
    fixed = static_stackelberg(mdl, M, parametrisation="price_only", p_bounds=P_BOUNDS,
                               price_cap=P_BOUNDS[1], n_starts=3)
    p_f = float(fixed.params.get("p", fixed.price.mean()))
    rows.append({**_outcome_row(design, eps, "fixed_commission_stackelberg", mdl, fixed, M, theta,
                                cal["fraction_served"]),
                 "kappa_interior": "", "p_interior": _interior(p_f, P_BOUNDS),
                 "bracket_ok": cal["bracket_ok"]})
    print(f"{design} eps={eps:g}: theta={theta:.4f} frac={cal['fraction_served']:.3f} "
          f"stackelberg p={p_s:.3f} kappa={k_s:.3f} | fixed-commission p={p_f:.3f}", flush=True)
    return cal, mdl, flat_pol


def _abs_check(city, design, mdl, flat_pol, theta, target, omega_classes, label_prefix, info):
    """ABS run at the FSM equilibrium (flat policy). omega_classes None means a single class."""
    x = mdl.equilibrium(flat_pol, M)
    city_theta = dataclasses.replace(city, lam=city.lam * theta)
    rng = np.random.default_rng(0)
    if x.ndim == 1:
        N = int(round(M * SCALE))
        actions = rng.choice(mdl.A, size=N, p=x / x.sum())
        omega_drv = None
    else:
        counts = [int(round(x[l].sum() * SCALE)) for l in range(x.shape[0])]
        actions, omega_drv = [], []
        for l, nl in enumerate(counts):
            actions.append(rng.choice(mdl.A, size=nl, p=x[l] / x[l].sum()))
            omega_drv.append(np.full(nl, mdl.omega_classes[l]))
        actions = np.concatenate(actions)
        omega_drv = np.concatenate(omega_drv)
        N = actions.size
    served_fsm = float(mdl.served_trips_per_day(flat_pol, x))
    info.update({f"{label_prefix}_N_drivers": int(N), f"{label_prefix}_theta_D": theta,
                 f"{label_prefix}_served_fsm_scaled": served_fsm * SCALE,
                 f"{label_prefix}_observed_served_target": target})
    sim = AgentSim(city_theta, scale=SCALE, omega=ABS_OMEGA, cost_per_hour=COST, alpha=ALPHA,
                   elasticity=ABS_ELASTICITY, shifts=mdl.shifts, K=K, seed=0,
                   intrazone_pickup_min=3.0)
    t1 = time.time()
    res = sim.run_day(flat_pol, actions, np.random.default_rng(1), driver_omega=omega_drv)
    w = res.extra["waits"]
    info.update({
        f"{label_prefix}_served_abs": float(res.served),
        f"{label_prefix}_served_gap_rel": float(res.served / (served_fsm * SCALE) - 1.0) if served_fsm > 0 else float("nan"),
        f"{label_prefix}_requests": int(res.requests), f"{label_prefix}_served": int(res.served),
        f"{label_prefix}_abandoned": int(res.abandoned),
        f"{label_prefix}_abandon_rate": float(res.extra["abandon_rate"]),
        f"{label_prefix}_mean_wait_min": float(res.mean_wait_min),
        f"{label_prefix}_median_wait_min": float(np.median(w)) if w.size else float("nan"),
        f"{label_prefix}_run_day_seconds": float(time.time() - t1),
    })
    info.update(_mean_working_gap(mdl, flat_pol, x, res, SCALE))
    return info


def main() -> None:
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    city = load_city(str(DATA_DIR))
    target = float(city.lam.sum())
    rows, cal_info = [], {}
    for eps in ELASTICITIES:
        for omega in OMEGAS:
            design = f"omega={omega:g}"
            cal, _, _ = _calibrate_and_compare(city, design, omega, None, eps, target, rows)
            cal_info[f"{design}|{eps:g}"] = cal
        design = "hetero5"
        cal, _, _ = _calibrate_and_compare(city, design, None, HETERO_OMEGAS, eps, target, rows)
        cal_info[f"{design}|{eps:g}"] = cal
    pd.DataFrame(rows).to_csv(OUT_DIR / "calibration.csv", index=False)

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
            print(f"sensitivity n={n_alt:g} omega={omega:g}: theta={cal_n['theta']:.4f}", flush=True)
    pd.DataFrame(sens_rows).to_csv(OUT_DIR / "theta_sensitivity_n.csv", index=False)

    # ABS checks at elasticity -0.2: single omega 20 and the heterogeneous design
    abs_check = {"observed_served_per_day_target": target}
    base = FluidModel(city, K=K, elasticity=ABS_ELASTICITY, alpha=ALPHA, cost_per_hour=COST,
                      omega=ABS_OMEGA, match_sharpness=MATCH_N)
    flat_pol = flat(base.R, base.K, city.commission_hat)
    theta = cal_info[f"omega={ABS_OMEGA:g}|{ABS_ELASTICITY:g}"]["theta"]
    mdl = model_with_theta(base, theta, ABS_OMEGA)
    abs_check = _abs_check(city, "omega=20", mdl, flat_pol, theta, target, None, "single_omega20", abs_check)

    base_h = FluidModel(city, K=K, elasticity=ABS_ELASTICITY, alpha=ALPHA, cost_per_hour=COST,
                        omega_classes=HETERO_OMEGAS, match_sharpness=MATCH_N)
    theta_h = cal_info[f"hetero5|{ABS_ELASTICITY:g}"]["theta"]
    mdl_h = model_with_theta(base_h, theta_h, None)
    abs_check = _abs_check(city, "hetero5", mdl_h, flat_pol, theta_h, target, HETERO_OMEGAS,
                           "hetero5", abs_check)
    with open(OUT_DIR / "abs_check.json", "w") as fh:
        json.dump(abs_check, fh, indent=2)

    config = {
        "data_dir": str(DATA_DIR.relative_to(ROOT)), "omegas_single": OMEGAS,
        "omegas_hetero": HETERO_OMEGAS, "hetero_masses": "equal", "elasticities": ELASTICITIES,
        "alpha": ALPHA, "M": M, "K": K, "cost_per_hour": COST, "theta_bounds": [1.0, 5.0],
        "kappa_bounds": list(KAPPA_BOUNDS), "p_bounds": list(P_BOUNDS),
        "target_served_per_day": target, "shifts": [list(s) for s in base.shifts],
        "pickup_minutes": base.pickup_minutes, "ref_shift_hours": base.ref_hours,
        "commission_hat": city.commission_hat, "intrazone_pickup_default_min": 3.0,
        "match_sharpness": MATCH_N, "sensitivity_match_sharpness": SENSITIVITY_N,
        "abs_repositioning": "deadhead to home region when outside; LogitReposition/Stay inside (default Stay)",
        "abs_busy_rounding": "nearest step, at least one", "abs_patience": "abandon at age >= patience after matching",
        "calibration": cal_info, "runtime_s": time.time() - t0,
    }
    with open(OUT_DIR / "config.json", "w") as fh:
        json.dump(config, fh, indent=2, default=float)

    cols = ["design", "elasticity", "policy", "theta_D", "fraction_latent_served", "p", "kappa",
            "kappa_interior", "p_interior", "off_share", "utilisation", "served_per_day",
            "mean_hourly_net_earnings", "rider_surplus", "platform_payoff", "driver_surplus",
            "welfare_total", "eq_gap_rel"]
    df = pd.DataFrame(rows)[cols]
    print(df.to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print(json.dumps(abs_check, indent=2))
    print(f"total runtime {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
