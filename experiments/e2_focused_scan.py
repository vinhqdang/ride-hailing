"""E2 supplement: focused scan of switching policies around the static corner (kappa_H = 0.5, p* = 1.6).

The Nelder-Mead search in e2_exploitation.py converged to the static policy for every Hedge and NoSwapHedge
configuration, and the state-feedback grid thresholds (0.15, 0.25) sit away from the equilibrium active share
(about 0.205), so the feedback rule never switches. This scan checks directly whether any switching policy in
the families beats V* (T = 3000, average over days 1001-3000). It uses the same simulation and metrics code.

Output: results/e2/focused_scan.csv
"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e2_exploitation as e2  # noqa: E402
from learning_common import ROOT, build_base, build_model, calibrated_theta, exp3_cap  # noqa: E402

OUT = ROOT / "results" / "e2"


def _job(args):
    theta, rule, eta, family, params, p_star, x_init, V_star = args
    _, mdl = build_model(theta)
    hist, _ = e2.simulate(mdl, e2.build_schedule(family, params, mdl, p_star), rule, eta, x_init)
    V = e2.window_mean(hist, "platform_payoff")
    off = hist["off_share"].values[e2.WIN0:]
    return {"rule": rule, "eta": eta, "family": family, "params": repr(params), "V_T": V,
            "gap_pct_vs_bonus": 100.0 * (V - V_star) / V_star,
            "active_share_mean": float(np.mean(1.0 - off))}


def main() -> None:
    city, base = build_base()
    theta = float(calibrated_theta(city, base)["theta"])
    cal = pd.read_csv(OUT / "static.csv")
    pol_row = cal.iloc[0]
    V_star = float(pol_row["V_star"])
    p_star = float(pol_row["p"])
    _, mdl = build_model(theta)
    from learning_common import M
    from rhsim.platform import Policy
    R, K = mdl.R, mdl.K
    pi_star = Policy(price=np.full((R, K), p_star), commission=float(pol_row["kappa"]),
                     bonus=np.zeros((R, K)))
    x_init = np.atleast_2d(mdl.equilibrium(pi_star, M))
    e1 = pd.read_csv(ROOT / "results" / "e1" / "eta_calibration.csv")
    eta_for = {tau: float(e1[(e1.rule == "Hedge") & np.isclose(e1.target_tau, tau)]["eta"].iloc[0]) for tau in (7.0, 30.0)}

    jobs = []
    for tau, eta in eta_for.items():
        for kA in (0.20, 0.35, 0.50):
            for bA in (0.0, 5.0):
                for LA in (1, 2, 5):
                    for LH in (1, 2, 5, 10):
                        prm = {"kappa_A": kA, "bonus_A": bA, "L_A": LA, "kappa_H": 0.5, "L_H": LH}
                        jobs.append((theta, "Hedge", eta, "two_phase", prm, p_star, x_init, V_star, tau))
        for kA in (0.20, 0.35):
            for bA in (0.0, 5.0):
                for th in (0.19, 0.20, 0.21, 0.22):
                    prm = {"kappa_A": kA, "bonus_A": bA, "kappa_H": 0.5, "threshold": th}
                    jobs.append((theta, "Hedge", eta, "state_feedback", prm, p_star, x_init, V_star, tau))
    jobs = [j[:-1] for j in jobs]
    taus = [7.0] * 0
    rows = []
    with ProcessPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(_job, jobs))
    tau_of = {}
    for (theta_, rule, eta, family, prm, *_), r in zip(jobs, results):
        r["tau_days"] = next(t for t, e in eta_for.items() if abs(e - eta) < 1e-12)
        rows.append(r)
    df = pd.DataFrame(rows).sort_values(["tau_days", "V_T"], ascending=[True, False])
    df.to_csv(OUT / "focused_scan.csv", index=False)
    for tau in (7.0, 30.0):
        sub = df[df.tau_days == tau]
        best = sub.iloc[0]
        print(f"Hedge tau={tau:g}: best V_T={best.V_T:.1f} ({best.gap_pct_vs_bonus:+.3f}% vs V*) "
              f"{best.family} {best.params}", flush=True)
        print(f"  runs with V_T > V*: {(sub.V_T > V_star).sum()} of {len(sub)}", flush=True)


if __name__ == "__main__":
    main()
