"""E3: cost of regulating exploitation (spec 6.4, round-2 section 9.2 set-up).

For the best two-phase family found in E2 round 2 (rule, tau and pair (L_A, L_H) taken from
results/e2/summary.csv), the platform re-optimises its attract and harvest levels under a cap on the day-to-day
commission change |kappa_d - kappa_{d-1}| <= Delta, Delta in {0.01, 0.02, 0.05, 0.1, 0.2, inf}. The cap is
applied by ramping (platform.RampLimited): the commission played moves towards the two-phase target by at most
Delta per day. Each Delta: a screen of 8 level combinations at T = 1000, then Nelder-Mead (20 evaluations) at
T = 3000. Metrics as in E2 (average over days 1001-3000).

Outputs: results/e3/frontier.csv, results/e3/frontier.png, results/e3/config.json.
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learning_common import M, R2_OMEGA_CLASSES, ROOT, build_model, class_masses, make_rule  # noqa: E402
from e2_round2 import KHI, KLO, BHI, WIN0, WIN0_SCR, T_RUN, T_SCR, metrics_row, pol_flat, window_V  # noqa: E402
from rhsim.behaviour.learning import set_initial_distribution  # noqa: E402
from rhsim.dynamics import run_repeated  # noqa: E402
from rhsim.platform import RampLimited, RecordedSchedule, periodic  # noqa: E402

OUT = ROOT / "results" / "e3"
DELTAS = [0.01, 0.02, 0.05, 0.1, 0.2, np.inf]
NM_EVALS = 20
WORKERS = 4


def simulate(theta, rule, eta, LA, LH, kA, bA, kH, delta, x_init, T):
    _, mdl = build_model(theta, R2_OMEGA_CLASSES)
    attract = pol_flat(mdl.R, mdl.K, kA, bA)
    harvest = pol_flat(mdl.R, mdl.K, kH, 0.0)
    sched = RecordedSchedule(RampLimited(periodic([attract] * int(LA) + [harvest] * int(LH)), delta))
    Mc = class_masses(mdl)
    ps = mdl.payoff_scale()
    learners = []
    for l in range(mdl.C):
        lr = make_rule(rule, mdl.A, ps, eta)
        set_initial_distribution(lr, x_init[l] / x_init[l].sum())
        learners.append((lr, Mc[l]))
    hist, _ = run_repeated(mdl, sched, learners, T=T, mode="fsm", seed=0)
    return hist, sched, mdl


def job(args):
    theta, rule, eta, tau, LA, LH, delta, kstar, x_init, bench, a_star = args
    t0 = time.time()
    combos = [(kA, bA, kH) for kA in (0.10, round(kstar - 0.2, 4)) for bA in (0.0, 5.0)
              for kH in (round(kstar, 4), 0.90)]
    scr = []
    for kA, bA, kH in combos:
        hist, _, _ = simulate(theta, rule, eta, LA, LH, kA, bA, kH, delta, x_init, T_SCR)
        scr.append((window_V(hist, WIN0_SCR), (kA, bA, kH)))
    scr.sort(key=lambda t: -t[0])
    z0 = np.array(scr[0][1], float)

    def clipz(z):
        kA = min(max(z[0], KLO), kstar)
        bA = min(max(z[1], 0.0), BHI)
        kH = min(max(z[2], kstar), KHI)
        return kA, bA, kH

    def neg(z):
        kA, bA, kH = clipz(z)
        hist, _, _ = simulate(theta, rule, eta, LA, LH, kA, bA, kH, delta, x_init, T_RUN)
        return -window_V(hist, WIN0)

    res = minimize(neg, z0, method="Nelder-Mead", options={"maxfev": NM_EVALS, "xatol": 1e-3, "fatol": 1.0})
    cands = [clipz(res.x), clipz(z0)]
    best = None
    for kA, bA, kH in cands:
        hist, rec, mdl = simulate(theta, rule, eta, LA, LH, kA, bA, kH, delta, x_init, T_RUN)
        v = window_V(hist, WIN0)
        if best is None or v > best[0]:
            best = (v, (kA, bA, kH), hist, rec, mdl)
    v, (kA, bA, kH), hist, rec, mdl = best
    params = {"LA": int(LA), "LH": int(LH), "kA": kA, "bA": bA, "kH": kH, "max_step": float(delta)}
    row, _ = metrics_row(theta, hist, rec, mdl, bench, rule, tau, "two_phase_ramped", params,
                         {"eta": eta, "max_step": float(delta), "screen_best_V_T_T1000": scr[0][0],
                          "nm_evals": NM_EVALS, "seconds": time.time() - t0}, WIN0)
    return row


def main() -> None:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    e2 = ROOT / "results" / "e2"
    summ = pd.read_csv(e2 / "summary.csv")
    tp = summ[summ.family == "two_phase"].copy()
    if not len(tp):
        raise SystemExit("no two-phase rows in E2 summary")
    best = tp.loc[tp.V_T.idxmax()]
    params = json.loads(best.params)
    rule, tau = best.rule, float(best.tau_days)
    eta = float(pd.read_csv(e2 / "eta_calibration.csv").query("rule == @rule and target_tau == @tau")["eta"].iloc[0])
    theta = float(json.load(open(e2 / "theta.json"))["theta_D"])
    kstar = float(json.load(open(e2 / "config.json"))["pi_star"]["kappa"])
    bonus_star = float(json.load(open(e2 / "config.json"))["pi_star"]["bonus"])
    a_star = float(json.load(open(e2 / "config.json"))["pi_star"]["active_star"])
    # class benchmarks from the static equilibrium
    _, mdl = build_model(theta, R2_OMEGA_CLASSES)
    pol_star = pol_flat(mdl.R, mdl.K, kstar, bonus_star)
    x_star = mdl.equilibrium(pol_star, M)
    Wc = [float(v) for v in mdl.class_mean_payoffs(pol_star, np.atleast_2d(x_star))]
    bench = {"V_star": float(mdl.platform_payoff(pol_star, x_star)),
             "W_pooled": float(mdl.driver_mean_payoff(pol_star, x_star)), "W_class": Wc}
    LA, LH = int(params["LA"]), int(params["LH"])
    print(f"base family: {rule} tau={tau:g} eta={eta:.5g} pair=({LA},{LH}) V*={bench['V_star']:.1f}", flush=True)

    jobs = [(theta, rule, eta, tau, LA, LH, d, kstar, np.asarray(x_star), bench, a_star) for d in DELTAS]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        rows = list(ex.map(job, jobs))
    df = pd.DataFrame(rows)
    df.insert(0, "delta", [d for d in DELTAS])
    df.to_csv(OUT / "frontier.csv", index=False)
    print(df[["delta", "V_T", "gap_pct", "E_T_pooled", "mean_kappa", "active_mean"]].to_string(), flush=True)
    plot_frontier(df, OUT / "frontier.png")
    cfg = {"spec": "docs/deep_dives/strategic_agents/model_design.md section 9.2 (E3)",
           "rule": rule, "tau_days": tau, "eta": eta, "pair": [LA, LH], "theta_D": theta,
           "pi_star": {"kappa": kstar, "bonus": bonus_star, "active": a_star},
           "deltas": [float(d) for d in DELTAS], "nm_evals": NM_EVALS,
           "screen": "8 level combinations at T = 1000; NM at T = 3000", "runtime_s": time.time() - t0}
    with open(OUT / "config.json", "w") as fh:
        json.dump(cfg, fh, indent=2, default=float)
    print(f"done in {time.time() - t0:.0f} s", flush=True)


def plot_frontier(df, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = df["delta"].replace(np.inf, 0.5)
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].plot(d, df["gap_pct"], "o-")
    ax[0].set_xlabel("cap on daily commission change (inf plotted at 0.5)")
    ax[0].set_ylabel("V_T - V* (% of V*)")
    ax[1].plot(d, df["E_T_pooled"], "o-")
    ax[1].set_xlabel("cap on daily commission change (inf plotted at 0.5)")
    ax[1].set_ylabel("E_T pooled ($ per driver-day)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
