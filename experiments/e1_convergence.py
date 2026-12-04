"""E1: do day-to-day learning rules converge to the Wardrop equilibrium under a fixed policy? (spec 6.4, 6.5)

a. Equilibrium x*(pi) at the flat policy (p = 1, kappa = commission_hat) and the per-class KKT gaps.
b. Learning-speed calibration: for each rule, eta giving response half-life tau in {3, 7, 14, 30} days after a
   permanent commission change kappa_hat -> kappa_hat + 0.05, starting at the equilibrium of kappa_hat.
   Half-life = first day on which the played active share is within half the distance (to the new
   equilibrium active share) of its start value. Hedge and NoSwapHedge: bisection on log(eta).
   FictitiousPlay has no eta: its natural half-life is reported. EXP3 is run at the admissible cap
   eta = gamma / A with 5 seeds.
c. Convergence from a uniform start over T = 2000 days at the flat policy, at every calibrated eta. Records the
   per-day distance of region-hour cell masses to the equilibrium cell masses (normalised L1), the per-day
   KKT gap, and each class's average external and swap regret.

Outputs: results/e1/{equilibrium.csv, eta_calibration.csv, eta_calibration_trace.csv, convergence.csv,
convergence_summary.csv, convergence.png, config.json}.
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learning_common import (M, RULES, active_share, build_model, calibrated_theta,  # noqa: E402
                             build_base, class_masses, exp3_cap, flat_policy, make_rule, ROOT)
from rhsim.behaviour.learning import set_initial_distribution  # noqa: E402
from rhsim.dynamics import run_repeated  # noqa: E402
from rhsim.metrics import cell_distance, class_regret, half_life, swap_regret  # noqa: E402

OUT = ROOT / "results" / "e1"
TARGETS = [3.0, 7.0, 14.0, 30.0]
SHOCK = 0.05
T_CAL = 1000            # horizon for half-life search (days); a run that does not cross is "not reached"
T_CONV = 2000
BISECT_LO, BISECT_HI = 0.01, 100.0
BISECT_STEPS = 22
EXP3_SEEDS = [0, 1, 2, 3, 4]
WORKERS = 4


def _kappas(city_commission_hat):
    return city_commission_hat, city_commission_hat + SHOCK


def half_life_run(theta: float, rule: str, eta, seed: int = 0) -> dict:
    """Response half-life of one rule after the commission shock (worker function)."""
    city, mdl = build_model(theta)
    k0, k1 = _kappas(city.commission_hat)
    pol0, pol1 = flat_policy(mdl, k0), flat_policy(mdl, k1)
    x0 = mdl.equilibrium(pol0, M)
    x1 = mdl.equilibrium(pol1, M)
    a_inf = active_share(x1)
    Mc = class_masses(mdl)
    ps = mdl.payoff_scale()
    learners = []
    for l in range(mdl.C):
        lr = make_rule(rule, mdl.A, ps, eta)
        set_initial_distribution(lr, x0[l] / x0[l].sum())
        learners.append(lr)
    start = np.array([Mc[l] * learners[l].probs() for l in range(mdl.C)])
    a0 = active_share(start)
    hist, _ = run_repeated(mdl, lambda d: pol1, [(learners[l], Mc[l]) for l in range(mdl.C)],
                           T=T_CAL, mode="fsm", seed=seed)
    active = 1.0 - hist["off_share"].values
    tau = half_life(active, a0, a_inf)
    return {"rule": rule, "eta": eta, "seed": seed, "tau": tau, "a_start": a0, "a_new_eq": a_inf,
            "a_old_eq": active_share(x0), "active_at_T": float(active[-1])}


def fp_natural_run(theta: float) -> dict:
    return half_life_run(theta, "FictitiousPlay", None, seed=0)


def bisect_eta(theta: float, rule: str, target: float) -> tuple[dict, list]:
    """Find eta with half-life close to target (Hedge and NoSwapHedge). Returns best eval and the trace."""
    lo, hi = np.log(BISECT_LO), np.log(BISECT_HI)
    trace = []
    best = None
    for _ in range(BISECT_STEPS):
        mid = 0.5 * (lo + hi)
        eta = float(np.exp(mid))
        r = half_life_run(theta, rule, eta, seed=0)
        trace.append({"rule": rule, "target_tau": target, "eta": eta, "tau": r["tau"]})
        if best is None or abs(_fin(r["tau"], target) - target) < abs(_fin(best["tau"], target) - target):
            best = r
        if r["tau"] == target:
            break
        # larger eta responds faster: too slow (tau above target) means raise eta
        if _fin(r["tau"], target) > target:
            lo = mid
        else:
            hi = mid
    return best, trace


def _fin(tau, target):
    return float(tau) if np.isfinite(tau) else 1e9


def calibrate_job(args):
    """Worker dispatch for the calibration of one (rule, target) pair, or the single-run rules."""
    theta, rule, target = args
    if rule == "FictitiousPlay":
        r = fp_natural_run(theta)
        return {"rule": rule, "target_tau": np.nan, "eta": np.nan, "eta_at_cap": False,
                "achieved_tau": r["tau"], "tau_per_seed": [r["tau"]], "reached_seeds": int(np.isfinite(r["tau"])),
                "n_seeds": 1, "n_evals": 1, "a_start": r["a_start"], "a_new_eq": r["a_new_eq"],
                "a_old_eq": r["a_old_eq"], "note": "no eta; natural half-life"}, []
    if rule == "EXP3":
        _, base = build_base()
        cap = exp3_cap(base.A)
        taus = [half_life_run(theta, "EXP3", cap, seed=s) for s in EXP3_SEEDS]
        tps = [t["tau"] for t in taus]
        fin = [t for t in tps if np.isfinite(t)]
        return {"rule": rule, "target_tau": target, "eta": cap, "eta_at_cap": True,
                "achieved_tau": float(np.mean(fin)) if fin else np.inf, "tau_per_seed": tps,
                "reached_seeds": len(fin), "n_seeds": len(EXP3_SEEDS), "n_evals": len(EXP3_SEEDS),
                "a_start": taus[0]["a_start"], "a_new_eq": taus[0]["a_new_eq"],
                "a_old_eq": taus[0]["a_old_eq"],
                "note": "eta capped at gamma/A; target not attainable" if not all(np.isfinite(tps)) or
                        fin and min(fin) > target else "eta capped at gamma/A"}, []
    best, trace = bisect_eta(theta, rule, target)
    return {"rule": rule, "target_tau": target, "eta": best["eta"], "eta_at_cap": False,
            "achieved_tau": best["tau"], "tau_per_seed": [best["tau"]], "reached_seeds": int(np.isfinite(best["tau"])),
            "n_seeds": 1, "n_evals": len(trace), "a_start": best["a_start"], "a_new_eq": best["a_new_eq"],
            "a_old_eq": best["a_old_eq"], "note": "bisection on log eta"}, trace


def convergence_run(theta: float, rule: str, eta, label: str) -> tuple[pd.DataFrame, dict]:
    """Uniform start, flat policy at commission_hat, T_CONV days."""
    city, mdl = build_model(theta)
    pol = flat_policy(mdl, city.commission_hat)
    x_star = mdl.equilibrium(pol, M)
    m_star = mdl.cell_masses(x_star)
    Mc = class_masses(mdl)
    ps = mdl.payoff_scale()
    learners = [(make_rule(rule, mdl.A, ps, eta), Mc[l]) for l in range(mdl.C)]
    hist, _ = run_repeated(mdl, lambda d: pol, learners, T=T_CONV, mode="fsm", seed=0)
    X = hist.attrs["x"]
    dist = np.array([cell_distance(mdl.cell_masses(X[t]), m_star) for t in range(X.shape[0])])
    df = pd.DataFrame({"config": label, "rule": rule, "eta": eta, "day": hist["day"].values,
                       "cell_distance_rel": dist, "eq_gap_rel": hist["eq_gap_rel"].values,
                       "active_share": 1.0 - hist["off_share"].values})
    U_cls, P_cls = hist.attrs["U_class"], hist.attrs["probs"]
    ext = [class_regret(hist, l) for l in range(mdl.C)]
    swp = [swap_regret(U_cls[:, l, :], P_cls[:, l, :]) for l in range(mdl.C)]
    summary = {"config": label, "rule": rule, "eta": eta,
               "final_cell_distance_rel": float(dist[-100:].mean()),
               "final_eq_gap_rel": float(hist["eq_gap_rel"].values[-100:].mean()),
               "final_active_share": float(df["active_share"].values[-100:].mean()),
               "active_share_eq": active_share(x_star)}
    for l in range(mdl.C):
        summary[f"ext_regret_c{l}"] = float(ext[l])
        summary[f"swap_regret_c{l}"] = float(swp[l])
    return df, summary


def convergence_job(args):
    return convergence_run(*args)


def main() -> None:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    city, base = build_base()
    cal = calibrated_theta(city, base)
    theta = float(cal["theta"])
    print(f"theta_D = {theta:.6f} (bracket_ok={cal['bracket_ok']})", flush=True)
    _, mdl = build_model(theta)

    # a. equilibrium at the flat policy and KKT gaps
    rows = []
    for kappa in (city.commission_hat, city.commission_hat + SHOCK):
        pol = flat_policy(mdl, kappa)
        x = mdl.equilibrium(pol, M)
        gaps = mdl.class_eq_gaps(pol, x, relative=True)
        Mc = class_masses(mdl)
        for l in range(mdl.C):
            rows.append({"kappa": kappa, "class": l, "omega": float(mdl.omega_classes[l]),
                         "mass": float(Mc[l]), "active_mass": float(x[l, :-1].sum()),
                         "off_share": float(x[l, -1] / x[l].sum()), "kkt_gap_rel": float(gaps[l]),
                         "served_per_day": float(mdl.served_trips_per_day(pol, x)) if l == 0 else np.nan,
                         "platform_payoff": float(mdl.platform_payoff(pol, x)) if l == 0 else np.nan})
    pd.DataFrame(rows).to_csv(OUT / "equilibrium.csv", index=False)
    print("equilibrium KKT (relative) by class:", [round(r["kkt_gap_rel"], 9) for r in rows[:mdl.C]], flush=True)

    # b. learning-speed calibration
    jobs = [(theta, r, tg) for r in ["Hedge", "NoSwapHedge"] for tg in TARGETS]
    jobs += [(theta, "EXP3", None)] + [(theta, "FictitiousPlay", None)]
    cal_rows, trace_rows = [], []
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for res, trace in ex.map(calibrate_job, jobs):
            cal_rows.append(res)
            trace_rows.extend(trace)
            print(f"  calibrated {res['rule']} target={res['target_tau']} eta={res['eta']:.5g} "
                  f"tau={res['achieved_tau']}", flush=True)
    cal_df = pd.DataFrame(cal_rows)
    cal_df.to_csv(OUT / "eta_calibration.csv", index=False)
    pd.DataFrame(trace_rows).to_csv(OUT / "eta_calibration_trace.csv", index=False)

    # c. convergence from uniform starts at each calibrated eta (EXP3 at cap; FP natural)
    conv_jobs = []
    for _, r in cal_df.iterrows():
        if r["rule"] == "FictitiousPlay":
            conv_jobs.append((theta, "FictitiousPlay", None, "FictitiousPlay"))
        elif r["rule"] == "EXP3":
            conv_jobs.append((theta, "EXP3", float(r["eta"]), f"EXP3 eta=cap"))
        else:
            conv_jobs.append((theta, r["rule"], float(r["eta"]), f"{r['rule']} tau={r['target_tau']:g}"))
    conv_frames, conv_summ = [], []
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for df, summ in ex.map(convergence_job, conv_jobs):
            conv_frames.append(df)
            conv_summ.append(summ)
            print(f"  convergence {summ['config']}: final distance {summ['final_cell_distance_rel']:.4g}", flush=True)
    conv = pd.concat(conv_frames, ignore_index=True)
    conv.to_csv(OUT / "convergence.csv", index=False)
    pd.DataFrame(conv_summ).to_csv(OUT / "convergence_summary.csv", index=False)
    plot_convergence(conv, OUT / "convergence.png")

    config = {
        "spec": "docs/deep_dives/strategic_agents/model_design.md sections 4.2, 4.4, 6.4, 6.5",
        "theta_D": theta, "theta_calibration": {k: (float(v) if np.isscalar(v) else v) for k, v in cal.items()},
        "M": M, "K": 24, "elasticity": -0.2, "alpha": 2.5, "match_sharpness": 4.0, "cost_per_hour": 8.0,
        "omega_classes": [12, 16, 20, 24, 28], "class_shares": "equal", "payoff_scale": float(mdl.payoff_scale()),
        "flat_commission": float(city.commission_hat), "shock": SHOCK, "targets_days": TARGETS,
        "half_life_definition": "first day t>=1 with |active_t - active_new_eq| <= 0.5 |active_start - active_new_eq|",
        "horizon_calibration_days": T_CAL, "horizon_convergence_days": T_CONV,
        "bisection": {"eta_lo": BISECT_LO, "eta_hi": BISECT_HI, "steps": BISECT_STEPS, "scale": "log"},
        "exp3": {"gamma": 0.05, "eta_cap": 0.05 / mdl.A, "seeds": EXP3_SEEDS, "reward_lo": -mdl.payoff_scale(),
                 "reward_hi": 3 * mdl.payoff_scale()},
        "start_states": "Hedge, NoSwapHedge: exact equilibrium; EXP3: floor-corrected equilibrium; "
                        "FictitiousPlay: uniform over equilibrium support (not representable exactly)",
        "fixed_mass": True, "runtime_s": time.time() - t0,
    }
    with open(OUT / "config.json", "w") as fh:
        json.dump(config, fh, indent=2, default=float)
    print(f"done in {time.time() - t0:.1f} s", flush=True)


def plot_convergence(conv: pd.DataFrame, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    colours = {"Hedge": "C0", "NoSwapHedge": "C1", "FictitiousPlay": "C2", "EXP3": "C3"}
    styles = {3.0: ":", 7.0: "-.", 14.0: "--", 30.0: "-"}
    for cfg, g in conv.groupby("config", sort=False):
        rule = g["rule"].iloc[0]
        tau = None
        if cfg.startswith(rule + " tau="):
            tau = float(cfg.split("tau=")[1])
        ls = styles.get(tau, "-")
        ax[0].plot(g["day"], np.maximum(g["cell_distance_rel"], 1e-12), color=colours[rule], ls=ls, label=cfg)
        ax[1].plot(g["day"], np.maximum(g["eq_gap_rel"], 1e-12), color=colours[rule], ls=ls, label=cfg)
    ax[0].set_yscale("log")
    ax[0].set_xlabel("day")
    ax[0].set_ylabel("normalised L1 distance of cell masses to equilibrium")
    ax[0].set_title("Distance to the Wardrop equilibrium (flat policy)")
    ax[1].set_yscale("log")
    ax[1].set_xlabel("day")
    ax[1].set_ylabel("relative KKT gap of the played state")
    ax[1].set_title("Per-day equilibrium gap")
    ax[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    main()
