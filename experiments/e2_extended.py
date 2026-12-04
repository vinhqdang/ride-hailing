"""E2 extended: longer phases, hysteresis state feedback, doubled-horizon stationarity, gain vs learning speed.

Reuses the round-2 set-up (25 classes, theta_D, pi* and the static benchmark cached in results/e2). Only the
equilibrium at pi* (for the learners' start) and at the two flat policies used for new eta calibrations are solved.

1. Two-phase periodic: L_A, L_H in {0.25, 0.5, 1, 2, 4, 8} x tau (rounded, min 1) for Hedge and NoSwapHedge,
   tau in {7, 14, 30}. Screen at T = 1000 (window 501-1000) on the 36 pairs with level combinations; Nelder-Mead
   on (kappa_A, b_A, kappa_H) from the 3 best screened starts (Hedge: 60 evals at T = 3000; NoSwapHedge: 20 evals
   at T = 1000 from the best start only).
2. State feedback with hysteresis: harvest when the previous day's active share exceeds chi * a*, attract when it
   falls below clo * a*, (clo, chi) in {(0.90,1.10), (0.95,1.05), (1.00,1.15)}; minimum dwell in
   {1, round(tau/2), tau} days. Screen as above; Nelder-Mead (Hedge: 25 evals at T = 3000 from the 2 best starts;
   NoSwapHedge: screen only).
3. Best policy per (rule, tau): V_T - V* (%), pooled and marginal-class E_T, regrets; and re-evaluated at T = 6000
   (window 2001-6000) to check stationarity of the gain.
4. Gain vs learning speed (Hedge): the best two-phase shape (L_A/tau, L_H/tau ratios) re-optimised for
   tau in {2, 3, 5, 7, 10, 14, 21, 30, 45}; eta recalibrated for the new taus. Two screened level combinations,
   then Nelder-Mead with 30 evals at T = 3000.

Outputs in results/e2_extended: screen.csv, summary.csv, stationarity.csv, gain_vs_tau.csv, gain_vs_tau.png,
eta_extra.csv, config.json.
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
from learning_common import M, R2_OMEGA_CLASSES, ROOT, active_share, build_model, class_masses, flat_policy, make_rule  # noqa: E402
import e2_round2 as r2  # noqa: E402
from e2_round2 import SHOCK, eta_job, metrics_row, pol_flat, window_V  # noqa: E402
from rhsim.behaviour.learning import set_initial_distribution  # noqa: E402
from rhsim.dynamics import run_repeated  # noqa: E402
from rhsim.platform import RecordedSchedule, periodic  # noqa: E402

E2 = ROOT / "results" / "e2"
OUT = ROOT / "results" / "e2_extended"
RULES = ["Hedge", "NoSwapHedge"]
TAUS = [7.0, 14.0, 30.0]
MULTS = [0.25, 0.5, 1, 2, 4, 8]
BANDS = [(0.90, 1.10), (0.95, 1.05), (1.00, 1.15)]
KLO, KHI, BHI = 0.10, 0.90, 5.0
T_SCR, WIN_SCR = 1000, 500
T_RUN, WIN_RUN = 3000, 1000
T_LONG, WIN_LONG = 6000, 2000
NM_TP_HEDGE, NM_HY_HEDGE, NM_TP_NOSWAP = 60, 25, 20
N_STARTS_TP, N_STARTS_HY_NM = 3, 2
NM_SHAPE = 30
SHAPE_TAUS = [2.0, 3.0, 5.0, 7.0, 10.0, 14.0, 21.0, 30.0, 45.0]
WORKERS = 4


def L_grid(tau):
    return sorted({max(1, int(round(m * tau))) for m in MULTS})


def dwell_grid(tau):
    return sorted({1, max(1, int(round(0.5 * tau))), max(1, int(round(tau)))})


def level_combos(rule, kstar):
    combos = [(round(kstar - 0.2, 4), 0.0, round(kstar, 4))]
    if rule == "Hedge":
        combos = [(0.10, 5.0, 0.90)] + combos
    return combos


def tp_specs(rule, tau, kstar):
    out = []
    for LA in L_grid(tau):
        for LH in L_grid(tau):
            for kA, bA, kH in level_combos(rule, kstar):
                out.append({"fam": "tp", "LA": LA, "LH": LH, "kA": kA, "bA": bA, "kH": kH})
    return out


def hy_specs(rule, tau, kstar):
    out = []
    for clo, chi in BANDS:
        for d in dwell_grid(tau):
            for kA, bA, kH in level_combos(rule, kstar) if rule == "NoSwapHedge" else [(0.10, 5.0, 0.90), (round(kstar - 0.2, 4), 0.0, round(kstar, 4))]:
                out.append({"fam": "hy", "kA": kA, "bA": bA, "kH": kH, "clo": clo, "chi": chi, "dwell": d})
    return out


def clip_spec(spec, z, kstar):
    s = dict(spec)
    s["kA"] = min(max(z[0], KLO), kstar)
    s["bA"] = min(max(z[1], 0.0), BHI)
    s["kH"] = min(max(z[2], kstar), KHI)
    if s["fam"] == "hy":
        s["clo"] = min(max(z[3], 0.8), 1.2)
        s["chi"] = min(max(z[4], s["clo"]), 1.2)
    return s


def spec_to_z(spec):
    z = [spec["kA"], spec["bA"], spec["kH"]]
    if spec["fam"] == "hy":
        z += [spec["clo"], spec["chi"]]
    return z


class HysteresisSchedule:
    """Two-threshold state feedback with a minimum dwell (days between regime switches)."""

    def __init__(self, attract, harvest, a_star, clo, chi, dwell):
        self.attract, self.harvest = attract, harvest
        self.up, self.down = chi * a_star, clo * a_star
        self.dwell = int(dwell)
        self.harvest_on = False
        self.last_switch = -10 ** 9

    def __call__(self, day):
        return self.harvest if self.harvest_on else self.attract

    def observe(self, day, x):
        pooled = np.asarray(x, dtype=float).reshape(-1, np.asarray(x).shape[-1]).sum(axis=0)
        total = pooled.sum()
        share = 1.0 - pooled[-1] / total if total > 0 else 0.0
        nd = day + 1
        if nd - self.last_switch < self.dwell:
            return
        if not self.harvest_on and share > self.up:
            self.harvest_on, self.last_switch = True, nd
        elif self.harvest_on and share < self.down:
            self.harvest_on, self.last_switch = False, nd


def run_spec(ctx, rule, eta, spec, T):
    _, mdl = build_model(ctx["theta"], R2_OMEGA_CLASSES)
    attract = pol_flat(mdl.R, mdl.K, spec["kA"], spec["bA"])
    harvest = pol_flat(mdl.R, mdl.K, spec["kH"], 0.0)
    if spec["fam"] == "tp":
        sched = periodic([attract] * int(spec["LA"]) + [harvest] * int(spec["LH"]))
    else:
        sched = HysteresisSchedule(attract, harvest, ctx["a_star"], spec["clo"], spec["chi"], spec["dwell"])
    rec = RecordedSchedule(sched)
    Mc = class_masses(mdl)
    ps = mdl.payoff_scale()
    learners = []
    for l in range(mdl.C):
        lr = make_rule(rule, mdl.A, ps, eta)
        set_initial_distribution(lr, ctx["x_init"][l] / ctx["x_init"][l].sum())
        learners.append((lr, Mc[l]))
    hist, _ = run_repeated(mdl, rec, learners, T=T, mode="fsm", seed=0)
    return hist, rec, mdl


def screen_job(args):
    ctx, rule, eta, tau, spec = args
    hist, _, _ = run_spec(ctx, rule, eta, spec, T_SCR)
    return {"rule": rule, "tau_days": tau, "stage": "screen", "V_T": window_V(hist, WIN_SCR),
            "params": json.dumps(spec, default=float)}


def nm_job(args):
    """Nelder-Mead on the continuous levels (and thresholds) from one start; keeps the fixed structure."""
    ctx, rule, eta, tau, spec0, maxfev, T, win0 = args
    kstar = ctx["kstar"]
    trace = []

    def neg(z):
        s = clip_spec(spec0, z, kstar)
        hist, _, _ = run_spec(ctx, rule, eta, s, T)
        v = window_V(hist, win0)
        trace.append((v, s))
        return -v

    minimize(neg, np.asarray(spec_to_z(spec0), float), method="Nelder-Mead",
             options={"maxfev": maxfev, "xatol": 1e-3, "fatol": 1.0})
    best_v, best_s = max(trace, key=lambda t: t[0])
    rows = [{"rule": rule, "tau_days": tau, "stage": "nm", "T": T, "V_T": v,
             "params": json.dumps(s, default=float)} for v, s in trace]
    return {"best": best_s, "best_V": best_v, "start": spec0, "rows": rows}


def final_job(args):
    ctx, rule, eta, tau, spec, T, win0, extra = args
    hist, rec, mdl = run_spec(ctx, rule, eta, spec, T)
    row, _ = metrics_row(ctx["theta"], hist, rec, mdl, ctx["bench"], rule, tau, spec["fam"], spec,
                         {"eta": eta, "T": T, **extra}, win0)
    row["family"] = "two_phase" if spec["fam"] == "tp" else "hysteresis"
    return row


def shape_job(args):
    """Part 4: best two-phase shape (ratios) at a new tau: screen two combos, NM 30 at T=3000, final row."""
    ctx, tau, eta, ra, rh = args
    kstar = ctx["kstar"]
    LA, LH = max(1, int(round(ra * tau))), max(1, int(round(rh * tau)))
    combos = [(0.10, 5.0, 0.90), (round(kstar - 0.2, 4), 0.0, round(kstar, 4))]
    scr = []
    for kA, bA, kH in combos:
        s = {"fam": "tp", "LA": LA, "LH": LH, "kA": kA, "bA": bA, "kH": kH}
        hist, _, _ = run_spec(ctx, "Hedge", eta, s, T_SCR)
        scr.append((window_V(hist, WIN_SCR), s))
    scr.sort(key=lambda t: -t[0])
    nm = nm_job((ctx, "Hedge", eta, tau, scr[0][1], NM_SHAPE, T_RUN, WIN_RUN))
    cands = [nm["best"], scr[0][1]] if nm["best_V"] >= -np.inf else [scr[0][1]]
    best_row = None
    for s in cands:
        hist, rec, mdl = run_spec(ctx, "Hedge", eta, s, T_RUN)
        row, _ = metrics_row(ctx["theta"], hist, rec, mdl, ctx["bench"], "Hedge", tau, "two_phase", s,
                             {"eta": eta, "T": T_RUN, "shape_ratio_LA": ra, "shape_ratio_LH": rh}, WIN_RUN)
        row["family"] = "two_phase_shape"
        if best_row is None or row["V_T"] > best_row["V_T"]:
            best_row = row
    return best_row, nm["rows"]


def main() -> None:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    cfg2 = json.load(open(E2 / "config.json"))
    pi = cfg2["pi_star"]
    kstar, bonus, a_star = float(pi["kappa"]), float(pi["bonus"]), float(pi["active_star"])
    th = json.load(open(E2 / "theta.json"))
    theta, khat = float(th["theta_D"]), float(th["commission_hat"])
    r2.KAPPA_HAT = khat
    st = pd.read_csv(E2 / "static.csv")
    srow = st[st.variant == ("with bonus" if pi["uses_bonus"] else "no bonus")].iloc[0]
    bench = {"V_star": float(srow.V_star), "W_pooled": float(srow.W_star_pooled),
             "W_class": json.loads(srow.W_star_class)}
    _, mdl = build_model(theta, R2_OMEGA_CLASSES)
    x_star = mdl.equilibrium(pol_flat(mdl.R, mdl.K, kstar, bonus), M)
    ctx = {"theta": theta, "kstar": kstar, "a_star": a_star, "x_init": np.asarray(x_star), "bench": bench}
    print(f"pi*: kappa={kstar:.4f} b={bonus:.3f} V*={bench['V_star']:.1f} a*={a_star:.4f} "
          f"(a* recomputed {active_share(x_star):.4f})", flush=True)

    eta_tab = pd.read_csv(E2 / "eta_calibration.csv")

    def eta_of(rule, tau):
        q = eta_tab[(eta_tab.rule == rule) & (eta_tab.target_tau == tau)]
        return float(q.eta.iloc[0])

    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        # ---- stage 1: screens (parts 1, 2)
        jobs, meta = [], []
        for rule in RULES:
            for tau in TAUS:
                for spec in tp_specs(rule, tau, kstar) + hy_specs(rule, tau, kstar):
                    jobs.append((ctx, rule, eta_of(rule, tau), tau, spec))
        scr_rows = list(ex.map(screen_job, jobs))
        scr = pd.DataFrame(scr_rows)
        scr.to_csv(OUT / "screen.csv", index=False)
        print(f"screens done ({time.time() - t0:.0f} s, {len(jobs)} runs)", flush=True)

        # ---- stage 2: Nelder-Mead from the best screened starts
        nm_jobs, nm_keys = [], []
        for rule in RULES:
            for tau in TAUS:
                for fam in ("tp", "hy"):
                    sub = [j for j in jobs if j[1] == rule and j[3] == tau and j[4]["fam"] == fam]
                    vals = scr_rows[:0]
                    scored = sorted([(r["V_T"], j) for r, j in zip(scr_rows, jobs)
                                     if j[1] == rule and j[3] == tau and j[4]["fam"] == fam],
                                    key=lambda t: -t[0])
                    if rule == "NoSwapHedge" and fam == "hy":
                        continue
                    if rule == "Hedge":
                        n = N_STARTS_TP if fam == "tp" else N_STARTS_HY_NM
                        maxfev, T, win0 = (NM_TP_HEDGE if fam == "tp" else NM_HY_HEDGE), T_RUN, WIN_RUN
                    else:
                        n, maxfev, T, win0 = 1, NM_TP_NOSWAP, T_SCR, WIN_SCR
                    for _, j in scored[:n]:
                        nm_jobs.append((ctx, rule, eta_of(rule, tau), tau, j[4], maxfev, T, win0))
                        nm_keys.append((rule, tau, fam))
        nm_out = list(ex.map(nm_job, nm_jobs))
        nm_rows = [r for o in nm_out for r in o["rows"]]
        pd.DataFrame(nm_rows).to_csv(OUT / "nm_trace.csv", index=False)
        print(f"Nelder-Mead done ({time.time() - t0:.0f} s, {len(nm_jobs)} starts)", flush=True)

        # ---- final candidates at T = 3000
        fjobs, fkeys = [], []
        for (rule, tau, fam), o in zip(nm_keys, nm_out):
            fjobs.append((ctx, rule, eta_of(rule, tau), tau, o["best"], T_RUN, WIN_RUN,
                          {"nm_start": json.dumps(o["start"], default=float)}))
            fkeys.append((rule, tau, fam))
        for rule in RULES:
            for tau in TAUS:
                if rule == "NoSwapHedge":
                    # the screened hysteresis starts are evaluated directly at T = 3000
                    sub = sorted([(r["V_T"], j) for r, j in zip(scr_rows, jobs)
                                  if j[1] == rule and j[3] == tau and j[4]["fam"] == "hy"],
                                 key=lambda t: -t[0])[:2]
                    for _, j in sub:
                        fjobs.append((ctx, rule, eta_of(rule, tau), tau, j[4], T_RUN, WIN_RUN, {}))
                        fkeys.append((rule, tau, "hy_screen"))
        frows = list(ex.map(final_job, fjobs))
        summ = pd.DataFrame(frows)
        summ["gap_pct"] = summ["gap_pct"].astype(float)
        summ.to_csv(OUT / "summary.csv", index=False)
        print(f"finals done ({time.time() - t0:.0f} s)", flush=True)

        best = summ.loc[summ.groupby(["rule", "tau_days"])["V_T"].idxmax()].copy()
        print(best[["rule", "tau_days", "family", "V_T", "gap_pct", "E_T_pooled"]].to_string(), flush=True)

        # ---- stationarity: best per (rule, tau) at T = 6000 (window 2001-6000)
        sj = [(ctx, r.rule, eta_of(r.rule, r.tau_days), r.tau_days,
               json.loads(r.params), T_LONG, WIN_LONG, {}) for r in best.itertuples()]
        long_rows = list(ex.map(final_job, sj))
        stat = pd.DataFrame(long_rows)[["rule", "tau_days", "family", "V_T", "gap_pct", "E_T_pooled",
                                       "E_T_by_class", "ext_regret_pooled", "swap_regret_pooled"]]
        stat["gap_pct_T3000"] = best["gap_pct"].values
        stat.to_csv(OUT / "stationarity.csv", index=False)
        print(stat.to_string(), flush=True)

        # ---- part 4: gain vs learning speed (Hedge), shape from the best Hedge two-phase policy
        hb = summ[(summ.rule == "Hedge") & (summ.family == "two_phase")].sort_values("V_T").iloc[-1]
        sp = json.loads(hb.params)
        ra, rh = sp["LA"] / float(hb.tau_days), sp["LH"] / float(hb.tau_days)
        print(f"shape from Hedge tau={hb.tau_days:g} best two-phase: LA/tau={ra:.3f}, LH/tau={rh:.3f}", flush=True)
        extra_taus = [t for t in SHAPE_TAUS if t not in (3.0, 7.0, 14.0, 30.0)]
        x0 = mdl.equilibrium(flat_policy(mdl, khat), M)
        x1 = mdl.equilibrium(flat_policy(mdl, khat + SHOCK), M)
        ej = list(ex.map(eta_job, [(theta, "Hedge", t, x0, x1) for t in extra_taus]))
        eta_extra = pd.DataFrame([b for b, _ in ej])
        eta_extra.to_csv(OUT / "eta_extra.csv", index=False)
        eta_all = {t: eta_of("Hedge", t) for t in (3.0, 7.0, 14.0, 30.0)}
        eta_all.update({float(b["target_tau"]): float(b["eta"]) for b, _ in ej})
        gj = [(ctx, t, eta_all[t], ra, rh) for t in SHAPE_TAUS]
        gout = list(ex.map(shape_job, gj))
    gain = pd.DataFrame([g[0] for g in gout])
    gain_out = gain[["tau_days", "eta", "params", "V_T", "gap_pct", "E_T_pooled", "E_T_class_mean", "mean_kappa",
                     "active_mean", "active_std", "ext_regret_pooled", "swap_regret_pooled"]].copy()
    gain_out = gain_out.rename(columns={"gap_pct": "V_T_minus_Vstar_pct"})
    gain_out.to_csv(OUT / "gain_vs_tau.csv", index=False)
    pd.DataFrame([r for g in gout for r in g[1]]).to_csv(OUT / "shape_nm_trace.csv", index=False)
    print(gain_out[["tau_days", "V_T_minus_Vstar_pct", "E_T_pooled", "mean_kappa"]].to_string(), flush=True)
    plot_gain(gain_out, OUT / "gain_vs_tau.png")

    cfg = {"spec": "docs/deep_dives/strategic_agents/model_design.md section 9.2 (E2 extended)",
           "theta_D": theta, "pi_star": {"kappa": kstar, "bonus": bonus, "active": a_star},
           "bench_V_star": bench["V_star"], "rules": RULES, "taus": TAUS, "mults": MULTS,
           "bands": BANDS, "T_screen": [T_SCR, WIN_SCR], "T_run": [T_RUN, WIN_RUN], "T_long": [T_LONG, WIN_LONG],
           "nm_evals": {"hedge_tp": NM_TP_HEDGE, "hedge_hy": NM_HY_HEDGE, "noswap_tp_T1000": NM_TP_NOSWAP,
                        "shape": NM_SHAPE},
           "starts": {"tp": N_STARTS_TP, "hy_hedge": N_STARTS_HY_NM}, "shape_ratio": [ra, rh],
           "shape_taus": SHAPE_TAUS, "runtime_s": time.time() - t0}
    with open(OUT / "config.json", "w") as fh:
        json.dump(cfg, fh, indent=2, default=float)
    print(f"done in {time.time() - t0:.0f} s", flush=True)


def plot_gain(df, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].plot(df.tau_days, df.V_T_minus_Vstar_pct, "o-")
    ax[0].axhline(0.0, color="grey", lw=0.8)
    ax[0].set_xlabel("target half-life tau (days)")
    ax[0].set_ylabel("V_T - V* (% of V*)")
    ax[0].set_title("Hedge: best two-phase shape re-optimised")
    ax[1].plot(df.tau_days, df.E_T_pooled, "o-")
    ax[1].set_xlabel("target half-life tau (days)")
    ax[1].set_ylabel("E_T pooled ($ per driver-day)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
