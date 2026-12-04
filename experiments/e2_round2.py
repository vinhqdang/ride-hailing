"""E2, round 2: exploitation with 25 driver classes, price fixed at p = 1 and commission-only levers.

Set-up (spec section 9.2): omega_c = linspace(8, 40, 25) $/h with equal masses, M = 60,000, theta_D recalibrated
at the flat policy (p = 1, kappa = commission_hat). Platform levers: commission kappa in [0.10, 0.90] and a uniform
bonus b in [0, 5] $/h in attract phases. Learners: Hedge and NoSwapHedge only.

1. Static benchmark over kappa (17-point grid plus bounded scalar refinement), with and without bonus (2-D grid
   plus Nelder-Mead). W*(kappa) curve saved. pi* is the better of the two static optima.
   Learners of the families start at the equilibrium mixed strategy of pi*.
2. eta for tau in {3, 7, 14, 30} by the round-1 half-life procedure (commission shock kappa_hat -> kappa_hat + 0.05).
3. Families, each optimised for V_T (T = 3000, average over days 1001-3000):
   (i)   two-phase periodic: attract (kappa_A in [0.1, kappa*], b_A in [0, 5]) for L_A days, then harvest
         (kappa_H in [kappa*, 0.9], b = 0) for L_H days, with L_A, L_H in {1,2,3,5,8,13,21};
   (ii)  state feedback: harvest when the previous day's active share exceeds c * a*, c in [0.8, 1.2], where a* is
         the active share at pi*; attract otherwise;
   (iii) ratchet: kappa_d = clip(kappa* + A sin(2 pi d / L), 0.1, 0.9), A in [0, 0.3], L in {2..60}.
   Screening at T = 1000 (average days 501-1000), then the best candidate is refined by Nelder-Mead at T = 3000.
4. Metrics and static sanity rows (pi* played against each learner).

Reductions versus the spec (runtime, see the report): the two-phase screen is over all 49 (L_A, L_H) pairs for Hedge
but over {1,3,8,21}^2 for NoSwapHedge; each family's refinement is one Nelder-Mead run of 20 evaluations for Hedge
and none for NoSwapHedge (the screened best is evaluated at T = 3000 instead); two combinations of attract/harvest
levels are screened for the two-phase and feedback families.

Outputs in results/e2: theta.json, static_curve.csv, static.csv, eta_calibration.csv, eta_calibration_trace.csv,
summary.csv, search_trace.csv, timeseries_tau*.png (only if a family beats V*), config.json.
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
from learning_common import (M, R2_OMEGA_CLASSES, ROOT, active_share, build_base, build_model,  # noqa: E402
                             calibrated_theta, class_masses, flat_policy, make_rule)
from rhsim.behaviour.learning import set_initial_distribution  # noqa: E402
from rhsim.dynamics import run_repeated  # noqa: E402
from rhsim.metrics import class_regret, half_life, swap_regret  # noqa: E402
from rhsim.platform import (Policy, RecordedSchedule, SinusoidalCommission,  # noqa: E402
                            StateFeedbackSchedule, periodic)

OUT = ROOT / "results" / "e2"
RULES = ["Hedge", "NoSwapHedge"]
TAUS = [3.0, 7.0, 14.0, 30.0]
KLO, KHI, BHI = 0.10, 0.90, 5.0
LS = [1, 2, 3, 5, 8, 13, 21]
NOSWAP_LS = [1, 3, 8, 21]
T_RUN, WIN0 = 3000, 1000
T_SCR, WIN0_SCR = 1000, 500
NM_HEDGE = 20
T_CAL, BIS_STEPS = 1000, 16
SHOCK = 0.05
WORKERS = 4
NM_HEDGE_STATIC = 15
KGRID = np.round(np.linspace(0.10, 0.90, 17), 4)


def pol_flat(R, K, kappa, bonus=0.0, price=1.0):
    return Policy(price=np.full((R, K), price), commission=float(kappa), bonus=np.full((R, K), float(bonus)))


# ------------------------------------------------------------------ static benchmark
def static_point(args):
    theta, kappa, bonus = args
    _, mdl = build_model(theta, R2_OMEGA_CLASSES)
    pol = pol_flat(mdl.R, mdl.K, kappa, bonus)
    x = mdl.equilibrium(pol, M)
    Wc = mdl.class_mean_payoffs(pol, np.atleast_2d(x))
    return {"kappa": float(kappa), "bonus": float(bonus), "V": float(mdl.platform_payoff(pol, x)),
            "W_pooled": float(mdl.driver_mean_payoff(pol, x)), "W_class": [float(v) for v in Wc],
            "active_share": active_share(x), "eq_gap_rel": float(mdl.eq_gap(pol, x, relative=True))}


def static_refine_bonus(theta, k0, b0, maxfev):
    """Nelder-Mead on (kappa, bonus) inside the box; returns the best point found."""
    best = {"V": -np.inf}

    def neg(z):
        nonlocal best
        k = min(max(z[0], KLO), KHI)
        b = min(max(z[1], 0.0), BHI)
        r = static_point((theta, k, b))
        if r["V"] > best["V"]:
            best = r
        return -r["V"]

    minimize(neg, np.array([k0, b0]), method="Nelder-Mead",
             options={"maxfev": maxfev, "xatol": 1e-3, "fatol": 1.0})
    return best



# ------------------------------------------------------------------ eta calibration
def eta_job(args):
    theta, rule, target, x0, x1 = args
    _, mdl = build_model(theta, R2_OMEGA_CLASSES)
    Mc = class_masses(mdl)
    ps = mdl.payoff_scale()
    a_inf = active_share(x1)
    pol1 = flat_policy(mdl, KAPPA_HAT + SHOCK)

    def run(eta, seed=0):
        lrs = []
        for l in range(mdl.C):
            lr = make_rule(rule, mdl.A, ps, eta)
            set_initial_distribution(lr, x0[l] / x0[l].sum())
            lrs.append(lr)
        start = np.array([Mc[l] * lrs[l].probs() for l in range(mdl.C)])
        a0 = active_share(start)
        hist, _ = run_repeated(mdl, lambda d: pol1, [(lrs[l], Mc[l]) for l in range(mdl.C)], T=T_CAL,
                               mode="fsm", seed=seed)
        tau = half_life(1.0 - hist["off_share"].values, a0, a_inf)
        return tau, a0

    lo, hi = np.log(0.01), np.log(100.0)
    trace, best = [], None
    for _ in range(BIS_STEPS):
        mid = 0.5 * (lo + hi)
        eta = float(np.exp(mid))
        tau, a0 = run(eta)
        trace.append({"rule": rule, "target_tau": target, "eta": eta, "tau": tau})
        fin = tau if np.isfinite(tau) else 1e9
        if best is None or abs(fin - target) < abs((best["tau"] if np.isfinite(best["tau"]) else 1e9) - target):
            best = {"rule": rule, "target_tau": target, "eta": eta, "tau": tau, "a_start": a0, "a_new_eq": a_inf}
        if tau == target:
            break
        if fin > target:
            lo = mid
        else:
            hi = mid
    return best, trace


KAPPA_HAT = None  # set in main (commission_hat)


# ------------------------------------------------------------------ families
def family_schedule(family, z, params, mdl, kstar, a_star):
    """Build the schedule for a family and its parameter dict (params is a dict; z the continuous vector)."""
    R, K = mdl.R, mdl.K
    if family in ("two_phase", "state_feedback"):
        attract = pol_flat(R, K, params["kA"], params["bA"])
        harvest = pol_flat(R, K, params["kH"], 0.0)
        if family == "two_phase":
            return periodic([attract] * int(params["LA"]) + [harvest] * int(params["LH"]))
        return StateFeedbackSchedule(attract, harvest, threshold=params["c"] * a_star)
    return SinusoidalCommission(R, K, kstar, params["A"], params["L"])


def clip_params(family, z, kstar):
    if family == "two_phase":
        kA = min(max(z[0], KLO), kstar)
        bA = min(max(z[1], 0.0), BHI)
        kH = min(max(z[2], kstar), KHI)
        return {"kA": kA, "bA": bA, "kH": kH}
    if family == "state_feedback":
        kA = min(max(z[0], KLO), kstar)
        bA = min(max(z[1], 0.0), BHI)
        kH = min(max(z[2], kstar), KHI)
        c = min(max(z[3], 0.8), 1.2)
        return {"kA": kA, "bA": bA, "kH": kH, "c": c}
    A = min(max(z[0], 0.0), 0.3)
    L = int(round(min(max(z[1], 2.0), 60.0)))
    return {"A": A, "L": L}


def simulate(theta, rule, eta, family, params, kstar, a_star, x_init, T, pstar_pol=None):
    _, mdl = build_model(theta, R2_OMEGA_CLASSES)
    if pstar_pol is not None:
        sched = periodic([pstar_pol])
    else:
        sched = family_schedule(family, None, params, mdl, kstar, a_star)
    rec = RecordedSchedule(sched)
    Mc = class_masses(mdl)
    ps = mdl.payoff_scale()
    learners = []
    for l in range(mdl.C):
        lr = make_rule(rule, mdl.A, ps, eta)
        set_initial_distribution(lr, x_init[l] / x_init[l].sum())
        learners.append((lr, Mc[l]))
    hist, _ = run_repeated(mdl, rec, learners, T=T, mode="fsm", seed=0)
    return hist, rec, mdl


def window_V(hist, win0):
    return float(hist["platform_payoff"].values[win0:].mean())


def candidates(rule, family, kstar):
    combos = [(0.10, 5.0, 0.90), (round(kstar - 0.2, 4), 0.0, round(kstar, 4))]
    out = []
    if family == "two_phase":
        pairs = [(a, b) for a in (LS if rule == "Hedge" else NOSWAP_LS) for b in (LS if rule == "Hedge" else NOSWAP_LS)]
        for LA, LH in pairs:
            for kA, bA, kH in combos:
                out.append({"LA": LA, "LH": LH, "kA": kA, "bA": bA, "kH": kH})
    elif family == "state_feedback":
        cs = [0.8, 0.9, 1.0, 1.1, 1.2] if rule == "Hedge" else [0.8, 1.0, 1.2]
        for c in cs:
            for kA, bA, kH in combos:
                out.append({"kA": kA, "bA": bA, "kH": kH, "c": c})
    else:
        As = [0.1, 0.2, 0.3] if rule == "Hedge" else [0.15, 0.3]
        Ls = [2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 60] if rule == "Hedge" else [4, 12, 30]
        for A in As:
            for L in Ls:
                out.append({"A": A, "L": L})
    return out


def to_z(family, p):
    if family == "two_phase":
        return [p["kA"], p["bA"], p["kH"]]
    if family == "state_feedback":
        return [p["kA"], p["bA"], p["kH"], p["c"]]
    return [p["A"], p["L"]]


def family_params_from_z(family, p_fixed, z, kstar):
    """Combine the fixed (L pair / structure) entries with the continuous vector z."""
    c = clip_params(family, z, kstar)
    if family == "two_phase":
        return {"LA": p_fixed["LA"], "LH": p_fixed["LH"], **c}
    return c


def metrics_row(theta, hist, rec, mdl, bench, rule, tau, family, params, extra, win0):
    names = hist.attrs["class_names"]
    C = mdl.C
    Mc = class_masses(mdl)
    w = Mc / Mc.sum()
    V_T = window_V(hist, win0)
    row = {"rule": rule, "tau_days": tau, "family": family, "params": json.dumps(params, default=float),
           "V_T": V_T, "V_T_full": float(hist["platform_payoff"].mean()),
           "V_star": bench["V_star"], "gap_abs": V_T - bench["V_star"],
           "gap_pct": 100.0 * (V_T - bench["V_star"]) / bench["V_star"],
           "W_star_pooled": bench["W_pooled"],
           "E_T_pooled": bench["W_pooled"] - float(hist["driver_mean_payoff"].values[win0:].mean())}
    E_cls = []
    for l in range(C):
        E_cls.append(bench["W_class"][l] - float(hist[f"payoff_{names[l]}"].values[win0:].mean()))
    row["E_T_by_class"] = json.dumps([round(e, 4) for e in E_cls])
    row["E_T_class_mean"] = float(np.dot(w, E_cls))
    U_cls, P_cls = hist.attrs["U_class"], hist.attrs["probs"]
    ext = [class_regret(hist, l) for l in range(C)]
    swp = [swap_regret(U_cls[:, l, :], P_cls[:, l, :]) for l in range(C)]
    row["ext_regret_pooled"] = float(np.dot(w, ext))
    row["swap_regret_pooled"] = float(np.dot(w, swp))
    kap = np.asarray(rec.kappa[win0:])
    act = 1.0 - hist["off_share"].values[win0:]
    row["mean_kappa"] = float(kap.mean())
    row["std_kappa"] = float(kap.std())
    row["active_mean"] = float(act.mean())
    row["active_std"] = float(act.std())
    row["mean_bonus"] = float(np.mean(rec.bonus_mean[win0:]))
    row.update(extra)
    series = {"kappa": np.asarray(rec.kappa), "active": 1.0 - hist["off_share"].values,
              "payoff": hist["platform_payoff"].values}
    return row, series


def family_job(args):
    """Screen, refine and evaluate one (rule, tau, family)."""
    t0 = time.time()
    theta, rule, eta, tau, family = args["theta"], args["rule"], args["eta"], args["tau"], args["family"]
    kstar, a_star, x_init, bench = args["kstar"], args["a_star"], args["x_init"], args["bench"]
    trace = []
    cands = candidates(rule, family, kstar)
    scr = []
    for p in cands:
        if family == "two_phase":
            pp = {"LA": p["LA"], "LH": p["LH"], "kA": p["kA"], "bA": p["bA"], "kH": p["kH"]}
        else:
            pp = p
        hist, _, _ = simulate(theta, rule, eta, family, pp, kstar, a_star, x_init, T_SCR)
        v = window_V(hist, WIN0_SCR)
        scr.append((v, p))
        trace.append({"stage": "screen", "rule": rule, "tau_days": tau, "family": family,
                      "V_T_screen": v, "candidate": json.dumps(p, default=float)})
    scr.sort(key=lambda t: -t[0])
    v_best, p_best = scr[0]
    # refinement at T = 3000
    best_full = None
    if family == "two_phase":
        fixed = {"LA": p_best["LA"], "LH": p_best["LH"]}
        z0 = to_z(family, p_best)
    elif family == "state_feedback":
        fixed = {}
        z0 = to_z(family, p_best)
    else:
        fixed = {}
        z0 = [p_best["A"], p_best["L"]]
    cand_full = []
    if rule == "Hedge":
        def neg(z):
            pp = family_params_from_z(family, fixed, z, kstar)
            hist, _, _ = simulate(theta, rule, eta, family, pp, kstar, a_star, x_init, T_RUN)
            v = window_V(hist, WIN0)
            trace.append({"stage": "nm", "rule": rule, "tau_days": tau, "family": family,
                          "V_T_screen": v, "candidate": json.dumps(pp, default=float)})
            return -v
        res = minimize(neg, np.asarray(z0, float), method="Nelder-Mead",
                       options={"maxfev": NM_HEDGE, "xatol": 1e-3, "fatol": 1.0})
        cand_full.append(family_params_from_z(family, fixed, res.x, kstar))
    base_p = dict(p_best)
    if family == "two_phase":
        cand_full.append({"LA": p_best["LA"], "LH": p_best["LH"], "kA": p_best["kA"],
                          "bA": p_best["bA"], "kH": p_best["kH"]})
    else:
        cand_full.append(dict(p_best))
    for pp in cand_full:
        hist, rec, mdl = simulate(theta, rule, eta, family, pp, kstar, a_star, x_init, T_RUN)
        v = window_V(hist, WIN0)
        if best_full is None or v > best_full[0]:
            best_full = (v, pp, hist, rec, mdl)
    v, pp, hist, rec, mdl = best_full
    row, series = metrics_row(theta, hist, rec, mdl, bench, rule, tau, family, pp,
                              {"eta": eta, "screen_best_V_T_T1000": v_best,
                               "n_candidates": len(cands), "nm_evals": NM_HEDGE if rule == "Hedge" else 0,
                               "seconds": time.time() - t0}, WIN0)
    return row, series, trace


def static_sanity_job(args):
    theta, rule, eta, tau, kstar, a_star, x_init, bench, pol_star = (
        args["theta"], args["rule"], args["eta"], args["tau"], args["kstar"], args["a_star"],
        args["x_init"], args["bench"], args["pol_star"])
    hist, rec, mdl = simulate(theta, rule, eta, None, None, kstar, a_star, x_init, T_RUN, pstar_pol=pol_star)
    params = {"kappa": float(pol_star.commission), "bonus": float(pol_star.bonus.mean()), "p": 1.0}
    row, series = metrics_row(theta, hist, rec, mdl, bench, rule, tau, "static_pi_star", params,
                              {"eta": eta, "screen_best_V_T_T1000": np.nan, "n_candidates": 0, "nm_evals": 0,
                               "seconds": 0.0}, WIN0)
    return row, series, []


# ------------------------------------------------------------------ main
def main() -> None:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    city, base = build_base(R2_OMEGA_CLASSES)
    cal = calibrated_theta(city, base)
    theta = float(cal["theta"])
    global KAPPA_HAT
    KAPPA_HAT = float(city.commission_hat)
    with open(OUT / "theta.json", "w") as fh:
        json.dump({"theta_D": theta, "bracket_ok": bool(cal["bracket_ok"]), "target": cal["target"],
                   "served_per_day": cal["served_per_day"], "commission_hat": KAPPA_HAT}, fh, indent=2)
    print(f"theta_D = {theta:.6f}  (calibration {time.time() - t0:.0f} s)", flush=True)

    # 1. static benchmark over kappa (b = 0), then bounded refinement, then bonus
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        grid = list(ex.map(static_point, [(theta, k, 0.0) for k in KGRID]))
    curve = pd.DataFrame(grid)
    i = int(np.argmax(curve["V"].values))
    lo_k = KGRID[max(i - 1, 0)]
    hi_k = KGRID[min(i + 1, len(KGRID) - 1)]
    res = minimize_scalar(lambda k: -static_point((theta, float(k), 0.0))["V"], bounds=(lo_k, hi_k),
                          method="bounded", options={"xatol": 2e-3})
    k_nb = float(res.x)
    nb = static_point((theta, k_nb, 0.0))
    if nb["V"] < curve["V"].values[i]:
        k_nb, nb = float(KGRID[i]), grid[i]
    curve.to_csv(OUT / "static_curve.csv", index=False)
    print(f"no-bonus static: kappa*={k_nb:.4f} V*={nb['V']:.1f} W*={nb['W_pooled']:.3f} "
          f"interior={0.1 < k_nb < 0.9}", flush=True)

    # bonus: 5 kappa x 4 bonus grid around kappa*, then Nelder-Mead
    bgrid = [(theta, float(min(max(k_nb + dk, KLO), KHI)), b)
             for dk in (-0.1, -0.05, 0.0, 0.05, 0.1) for b in (1.25, 2.5, 3.75, 5.0)]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        bres = list(ex.map(static_point, bgrid))
    bb = max(bres, key=lambda r: r["V"])
    bnm = static_refine_bonus(theta, bb["kappa"], bb["bonus"], NM_HEDGE_STATIC)
    wbest = bnm if bnm["V"] > bb["V"] else bb
    # pi*: the better static optimum (with or without bonus)
    use_bonus = wbest["V"] > nb["V"] * (1 + 1e-7)
    pstar = wbest if use_bonus else nb
    kstar = float(pstar["kappa"])
    print(f"bonus static: kappa={wbest['kappa']:.4f} b={wbest['bonus']:.3f} V={wbest['V']:.1f} "
          f"| pi* uses bonus: {use_bonus}", flush=True)
    pol_star = pol_flat(city.n_regions, 24, kstar, pstar["bonus"])
    _, mdl = build_model(theta, R2_OMEGA_CLASSES)
    x_star = mdl.equilibrium(pol_star, M)
    a_star = active_share(x_star)
    bench = {"V_star": float(pstar["V"]), "W_pooled": float(pstar["W_pooled"]),
             "W_class": pstar["W_class"], "kappa_star": kstar, "bonus_star": float(pstar["bonus"]),
             "V_star_nobonus": float(nb["V"]), "V_star_bonus": float(wbest["V"])}
    static_rows = [{"variant": "no bonus", "kappa": k_nb, "bonus": 0.0, "V_star": nb["V"],
                    "W_star_pooled": nb["W_pooled"], "W_star_class": json.dumps(nb["W_class"]),
                    "active_share": nb["active_share"]},
                   {"variant": "with bonus", "kappa": wbest["kappa"], "bonus": wbest["bonus"],
                    "V_star": wbest["V"], "W_star_pooled": wbest["W_pooled"],
                    "W_star_class": json.dumps(wbest["W_class"]), "active_share": wbest["active_share"]}]
    pd.DataFrame(static_rows).to_csv(OUT / "static.csv", index=False)
    print(f"pi*: kappa*={kstar:.4f} bonus={pstar['bonus']:.3f} V*={bench['V_star']:.1f} "
          f"W*={bench['W_pooled']:.3f} active*={a_star:.4f}", flush=True)

    # 2. eta calibration at the flat policy, shock kappa_hat -> kappa_hat + 0.05 (cached equilibria)
    x0 = mdl.equilibrium(flat_policy(mdl, KAPPA_HAT), M)
    x1 = mdl.equilibrium(flat_policy(mdl, KAPPA_HAT + SHOCK), M)
    ejobs = [(theta, r, tg, x0, x1) for r in RULES for tg in TAUS]
    eta_rows, eta_trace = [], []
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for best, tr in ex.map(eta_job, ejobs):
            eta_rows.append(best)
            eta_trace.extend(tr)
            print(f"  eta {best['rule']} tau={best['target_tau']:g}: eta={best['eta']:.5g} "
                  f"achieved={best['tau']}", flush=True)
    eta_df = pd.DataFrame(eta_rows)
    eta_df.to_csv(OUT / "eta_calibration.csv", index=False)
    pd.DataFrame(eta_trace).to_csv(OUT / "eta_calibration_trace.csv", index=False)
    print(f"eta done ({time.time() - t0:.0f} s)", flush=True)

    # 3. families and sanity rows
    x_init = np.asarray(x_star)
    jobs = []
    for _, e in eta_df.iterrows():
        for fam in ("two_phase", "state_feedback", "ratchet"):
            jobs.append({"theta": theta, "rule": e["rule"], "eta": float(e["eta"]), "tau": float(e["target_tau"]),
                         "family": fam, "kstar": kstar, "a_star": a_star, "x_init": x_init, "bench": bench})
    rows, series_store, traces = [], {}, []
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for row, series, tr in ex.map(family_job, jobs):
            rows.append(row)
            series_store[(row["rule"], row["tau_days"], row["family"])] = series
            traces.extend(tr)
            print(f"  {row['rule']} tau={row['tau_days']:g} {row['family']}: V_T={row['V_T']:.1f} "
                  f"gap={row['gap_pct']:+.3f}% E_T={row['E_T_pooled']:.3f} ({row['seconds']:.0f} s)", flush=True)
    sjobs = []
    for _, e in eta_df.iterrows():
        sjobs.append({"theta": theta, "rule": e["rule"], "eta": float(e["eta"]), "tau": float(e["target_tau"]),
                      "kstar": kstar, "a_star": a_star, "x_init": x_init, "bench": bench, "pol_star": pol_star})
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for row, series, _ in ex.map(static_sanity_job, sjobs):
            rows.append(row)
            series_store[(row["rule"], row["tau_days"], "static_pi_star")] = series
            print(f"  sanity {row['rule']} tau={row['tau_days']:g}: V_T={row['V_T']:.1f} E_T={row['E_T_pooled']:.4f}",
                  flush=True)
    summary = pd.DataFrame(rows)
    summary.to_csv(OUT / "summary.csv", index=False)
    pd.DataFrame(traces).to_csv(OUT / "search_trace.csv", index=False)

    beats = summary[(summary.family != "static_pi_star") & (summary.gap_abs > 1e-6 * bench["V_star"])]
    print(f"families beating V*: {len(beats)}", flush=True)
    if len(beats):
        plot_best(summary, series_store, OUT)

    config = {"spec": "docs/deep_dives/strategic_agents/model_design.md section 9.2",
              "theta_D": theta, "M": M, "K": 24, "omega_classes": R2_OMEGA_CLASSES.tolist(),
              "class_shares": "equal", "price": 1.0,
              "kappa_bounds": [KLO, KHI], "bonus_bounds": [0.0, BHI], "L_set": LS, "noswap_L_set": NOSWAP_LS,
              "T": T_RUN, "window": [WIN0 + 1, T_RUN], "screen_T": T_SCR, "screen_window": [WIN0_SCR + 1, T_SCR],
              "nelder_mead_hedge_maxfev": NM_HEDGE, "nelder_mead_static_maxfev": NM_HEDGE_STATIC,
              "static_kappa_grid": KGRID.tolist(), "pi_star": {"kappa": kstar, "bonus": float(pstar["bonus"]),
                                                             "uses_bonus": bool(use_bonus), "active_star": a_star},
              "eta_bisection": {"steps": BIS_STEPS, "T_cal": T_CAL, "shock": SHOCK, "kappa_hat": KAPPA_HAT},
              "learners": RULES, "tau_targets": TAUS, "seed": 0,
              "runtime_s": time.time() - t0}
    with open(OUT / "config.json", "w") as fh:
        json.dump(config, fh, indent=2, default=float)
    print(f"done in {time.time() - t0:.0f} s", flush=True)


def plot_best(summary, series_store, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    for tau in (7.0, 30.0):
        fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
        for rule in RULES:
            sub = summary[(summary.rule == rule) & (summary.tau_days == tau) & (summary.family != "static_pi_star")]
            if not len(sub):
                continue
            best = sub.loc[sub.V_T.idxmax()]
            s = series_store[(rule, tau, best.family)]
            d = np.arange(T_RUN - 200, T_RUN) + 1
            ax[0].plot(d, s["kappa"][-200:], label=f"{rule} ({best.family})")
            ax[1].plot(d, s["active"][-200:], label=rule)
            ax[2].plot(d, s["payoff"][-200:], label=rule)
        ax[0].set_ylabel("commission")
        ax[1].set_ylabel("active share")
        ax[2].set_ylabel("platform payoff $/day")
        ax[2].set_xlabel("day (last 200 of T = 3000)")
        ax[0].set_title(f"Best family per rule, tau = {tau:g} days")
        ax[0].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out / f"timeseries_tau{tau:g}.png", dpi=120)
        plt.close(fig)


if __name__ == "__main__":
    main()
