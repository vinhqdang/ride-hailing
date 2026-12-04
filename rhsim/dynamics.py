"""Repeated play: platform policies against learning driver classes (spec section 6.1).

Each day d = 1..T:
  1. the platform commits policy pi_d = platform_schedule(d);
  2. drivers sample actions from their learners, giving the population state x_d;
  3. driver payoffs U_a(pi_d, x_d) and the platform payoff Pi(pi_d, x_d) are realised;
  4. learners update;
  5. optional entry and exit: M_{d+1} = M_d * (1 + phi * (e_bar - omega) / omega), where e_bar is the
     mean net hourly earnings of active drivers.

mode="fsm": classes hold masses M_l and play probs(); full-information rules receive the exact
  payoff vector U(x); bandit rules (EXP3) sample one action per class per day and see U[a].
mode="abs": every driver is an atomic learner (a deep copy of the class prototype) and samples its
  own action. Full-information rules receive the realised per-action mean payoff, with unobserved
  actions filled by the FSM estimate at the realised population x = counts / scale. Bandit rules
  see only their own realised payoff.

Masses are in FSM units. The ABS has round(M_l * scale) drivers in class l, and its totals are
divided by scale so that both modes report per-population quantities.
"""

from __future__ import annotations

import copy

import numpy as np
import pandas as pd

from .abs_sim import AgentSim


def _is_full_info(learner) -> bool:
    return bool(getattr(learner, "full_info", True))


def _class_name(i, learner):
    return f"c{i}_{type(learner).__name__}"


def run_repeated(model, platform_schedule, learner_classes, T: int, mode: str = "fsm",
                 entry_exit=None, seed: int = 0, sim: AgentSim | None = None):
    """Run T days of platform policies against learning driver classes.

    Parameters
    ----------
    model : FluidModel
    platform_schedule : callable day -> Policy (e.g. platform.periodic(...) or lambda d: policy)
    learner_classes : list of (learner, mass)
    T : number of days
    mode : "fsm" or "abs"
    entry_exit : None or dict(phi=float) for the entry/exit rule
    seed : RNG seed
    sim : optional AgentSim for mode "abs"; default is built from model with scale 0.05

    Returns
    -------
    history : pandas.DataFrame, one row per day, with columns
        day, platform_payoff, rider_surplus, driver_surplus, welfare_total, driver_mean_payoff,
        total_mass, off_share, eq_gap_rel, policy, mass_<class>...
        history.attrs holds numpy arrays: "U" (T, A) payoff vectors used by learners,
        "x" (T, A) population states, "probs" (T, L, A) class play distributions (mass-weighted
        in mode "fsm"; mean over drivers in mode "abs").
    final_probs : list of (A,) arrays, the final play distribution of each class.
    """
    if mode not in ("fsm", "abs"):
        raise ValueError("mode must be 'fsm' or 'abs'")
    rng = np.random.default_rng(seed)
    A = model.A
    L = len(learner_classes)
    names = [_class_name(i, lr) for i, (lr, _) in enumerate(learner_classes)]
    protos = [copy.deepcopy(lr) for lr, _ in learner_classes]
    masses = np.array([float(m) for _, m in learner_classes])
    shift_hours_per_action = np.append(np.repeat(model.shift_hours, model.R), 0.0)

    if mode == "abs":
        if sim is None:
            sim = AgentSim(model.city, scale=0.05, shifts=model.shifts, K=model.K,
                           cost_per_hour=model.c, omega=model.omega, seed=seed,
                           rider=model.rider)
        scale = sim.scale
        drivers = []  # list of (class index, learner)
        for l in range(L):
            n = int(round(masses[l] * scale))
            for _ in range(n):
                drivers.append((l, copy.deepcopy(protos[l])))
        learners = None
    else:
        scale = 1.0
        learners = [copy.deepcopy(lr) for lr, _ in learner_classes]
        drivers = None

    rows, U_hist, x_hist, p_hist = [], [], [], []
    for d in range(int(T)):
        policy = platform_schedule(d)
        if mode == "fsm":
            class_probs = np.stack([lr.probs() for lr in learners])          # (L, A)
            x = masses @ class_probs                                         # (A,)
            U = model.action_payoffs(policy, x)
            for l, lr in enumerate(learners):
                if _is_full_info(lr):
                    lr.update(payoff_vector=U)
                else:
                    a = int(lr.sample(rng, 1)[0])
                    lr.update(own_action=a, own_payoff=float(U[a]))
            platform = model.platform_payoff(policy, x)
            wel = model.welfare(policy, x)
            rider_s, driver_s = wel["rider"], wel["driver"]
            total_mass = float(x.sum())
            driver_mean = float(np.dot(x, U) / total_mass) if total_mass > 0 else 0.0
        else:
            actions = np.empty(len(drivers), dtype=int)
            for i, (_, lr) in enumerate(drivers):
                actions[i] = int(lr.sample(rng, 1)[0])
            class_probs = np.zeros((L, A))
            for l in range(L):
                members = [lr for (lc, lr) in drivers if lc == l]
                class_probs[l] = np.mean([lr.probs() for lr in members], axis=0) if members else protos[l].probs()
            res = sim.run_day(policy, actions, rng)
            x = res.action_counts / scale
            fsm_est = model.action_payoffs(policy, x) if x.sum() > 0 else np.zeros(A)
            U = np.where(np.isnan(res.action_payoff), fsm_est, res.action_payoff)
            for i, (l, lr) in enumerate(drivers):
                if _is_full_info(lr):
                    lr.update(payoff_vector=U, own_action=int(actions[i]),
                              own_payoff=float(res.driver_payoff[i]))
                else:
                    lr.update(own_action=int(actions[i]), own_payoff=float(res.driver_payoff[i]))
            platform = res.platform_payoff / scale
            rider_s = res.rider_surplus / scale
            on_shift = res.driver_hours > 0
            driver_s = float(np.sum(res.driver_pay[on_shift] - (model.c + model.omega) * res.driver_hours[on_shift]) / scale)
            total_mass = float(x.sum())
            driver_mean = float(np.mean(res.driver_payoff)) if len(res.driver_payoff) else 0.0

        wel_total = platform + rider_s + driver_s
        off_share = float(x[model.off] / total_mass) if total_mass > 0 else 0.0
        gap = model.eq_gap(policy, x, relative=True) if total_mass > 0 else 0.0
        row = {
            "day": d,
            "platform_payoff": float(platform),
            "rider_surplus": float(rider_s),
            "driver_surplus": float(driver_s),
            "welfare_total": float(wel_total),
            "driver_mean_payoff": driver_mean,
            "total_mass": total_mass,
            "off_share": off_share,
            "eq_gap_rel": float(gap),
            "policy": policy.summary(),
        }
        for l in range(L):
            row[f"mass_{names[l]}"] = float(masses[l])
        rows.append(row)
        U_hist.append(np.asarray(U, float))
        x_hist.append(np.asarray(x, float))
        p_hist.append(class_probs.copy())

        # entry and exit
        if entry_exit is not None and total_mass > 0:
            phi = float(entry_exit.get("phi", 0.0))
            active = np.arange(A) != model.off
            e_bar = float(np.dot(x[active], U[active]) / np.dot(x[active], shift_hours_per_action[active]))
            factor = max(0.0, 1.0 + phi * (e_bar - model.omega) / model.omega)
            masses = masses * factor
            if mode == "abs":
                drivers = _resize_drivers(drivers, masses, protos, scale, rng)

    history = pd.DataFrame(rows)
    history.attrs["U"] = np.asarray(U_hist)
    history.attrs["x"] = np.asarray(x_hist)
    history.attrs["probs"] = np.asarray(p_hist)
    history.attrs["class_names"] = names
    if mode == "fsm":
        final_probs = [lr.probs() for lr in learners]
    else:
        final_probs = []
        for l in range(L):
            members = [lr for (lc, lr) in drivers if lc == l]
            final_probs.append(np.mean([lr.probs() for lr in members], axis=0) if members else protos[l].probs())
    return history, final_probs


def _resize_drivers(drivers, masses, protos, scale, rng):
    """Add fresh drivers or remove random drivers so that class l has round(mass_l * scale) drivers."""
    L = len(protos)
    out = []
    for l in range(L):
        members = [item for item in drivers if item[0] == l]
        target = int(round(masses[l] * scale))
        if target < len(members):
            keep = rng.permutation(len(members))[:target]
            members = [members[i] for i in sorted(keep)]
        while len(members) < target:
            members.append((l, copy.deepcopy(protos[l])))
        out.extend(members)
    return out
