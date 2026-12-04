"""Repeated play: platform policies against learning driver classes (spec section 6.1).

Each day d = 1..T:
  1. the platform commits policy pi_d = platform_schedule(d);
  2. drivers sample actions from their learners, giving the population state x_d;
  3. driver payoffs U_a(pi_d, x_d) and the platform payoff Pi(pi_d, x_d) are realised;
  4. learners update;
  5. optional entry and exit: M_{l,d+1} = M_{l,d} * (1 + phi * (e_bar - omega_l) / omega_l), where
     e_bar is the mean net hourly earning of active drivers and omega_l the class's outside option.

Heterogeneous outside options: learner class l is a driver class with outside option omega_l. If the
model has C > 1 classes (FluidModel omega_classes), there must be exactly C learner classes and class l
gets omega_l. If the model has one class, all learner classes share model.omega.

mode="fsm": classes hold masses M_l and play probs(); full-information rules receive the exact payoff
  vector U_l(x); bandit rules (EXP3) sample one action per class per day and see U_l[a]. Inertia
  receives the class's played distribution (played_dist).
mode="abs": every driver is an atomic learner (a deep copy of the class prototype) and samples its own
  action. Full-information rules receive a payoff vector built as follows: the realised mean payoff of
  every chosen working action; each unchosen working action is filled with the FSM payoff at the
  realised population, scaled by the day's ratio r = mean(realised, chosen working) /
  mean(FSM, same actions) so that the fill-ins are on the ABS scale; the off action is the class's
  exact outside option. The share of working actions filled in each day is logged as fillin_share.
  Bandit rules see only their own realised payoff.

Masses are in FSM units. The ABS has round(M_l * scale) drivers in class l, and its totals are divided
by scale so that both modes report per-population quantities.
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


def _class_omegas(model, L):
    if L == model.C:
        return np.asarray(model.omega_classes, float).copy()
    if model.C == 1:
        return np.full(L, model.omega)
    raise ValueError(f"{L} learner classes but the model has {model.C} outside-option classes")


def run_repeated(model, platform_schedule, learner_classes, T: int, mode: str = "fsm",
                 entry_exit=None, seed: int = 0, sim: AgentSim | None = None):
    """Run T days of platform policies against learning driver classes.

    Parameters
    ----------
    model : FluidModel
    platform_schedule : callable day -> Policy (e.g. platform.periodic(...) or lambda d: policy)
    learner_classes : list of (learner, mass); class l has outside option omega_l (see module doc)
    T : number of days
    mode : "fsm" or "abs"
    entry_exit : None or dict(phi=float) for the entry/exit rule
    seed : RNG seed
    sim : optional AgentSim for mode "abs"; default is built from model with scale 0.05

    Returns
    -------
    history : pandas.DataFrame, one row per day, with columns
        day, platform_payoff, rider_surplus, driver_surplus, welfare_total, driver_mean_payoff,
        total_mass, off_share, eq_gap_rel, fillin_share, fillin_ratio, policy, mass_<class>,
        payoff_<class> (realised mean payoff of the class's drivers).
        history.attrs holds numpy arrays: "U" (T, A) payoff vectors of the first class (pooled
        working payoffs), "U_class" (T, L, A) payoff vectors used by each class's learner,
        "x" (T, L, A) population states per class, "probs" (T, L, A) class play distributions
        (mass-weighted in mode "fsm"; mean over drivers in mode "abs"), "class_names",
        "omegas" (L,) outside options of the classes, and "fillin_share" (T,).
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
    omegas = _class_omegas(model, L)
    off_omega_ref = omegas * model.ref_hours
    shift_hours_per_action = np.append(np.repeat(model.shift_hours, model.R), 0.0)
    working = np.arange(A) != model.off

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

    rows, U_hist, UC_hist, x_hist, p_hist, fill_hist = [], [], [], [], [], []
    for d in range(int(T)):
        policy = platform_schedule(d)
        if mode == "fsm":
            class_probs = np.stack([lr.probs() for lr in learners])          # (L, A)
            X = masses[:, None] * class_probs                                # (L, A)
            P = model.class_payoffs(policy, X)                               # (L, A)
            for l, lr in enumerate(learners):
                if _is_full_info(lr):
                    lr.update(payoff_vector=P[l], played_dist=class_probs[l])
                else:
                    a = int(lr.sample(rng, 1)[0])
                    lr.update(own_action=a, own_payoff=float(P[l, a]), played_dist=class_probs[l])
            fill_share = 0.0
            ratio = 1.0
            platform = model.platform_payoff(policy, X)
            wel = model.welfare(policy, X)
            rider_s, driver_s = wel["rider"], wel["driver"]
            total_mass = float(X.sum())
            driver_mean = model.driver_mean_payoff(policy, X)
            class_pay = model.class_mean_payoffs(policy, X)
            U_class = P
            x_state = X
        else:
            actions = np.empty(len(drivers), dtype=int)
            cls = np.array([l for l, _ in drivers], dtype=int)
            for i, (_, lr) in enumerate(drivers):
                actions[i] = int(lr.sample(rng, 1)[0])
            class_probs = np.zeros((L, A))
            for l in range(L):
                members = [lr for (lc, lr) in drivers if lc == l]
                class_probs[l] = np.mean([lr.probs() for lr in members], axis=0) if members else protos[l].probs()
            om_drv = omegas[cls] if len(cls) else np.zeros(0)
            res = sim.run_day(policy, actions, rng, driver_omega=om_drv)
            counts_LA = np.bincount(cls * A + actions, minlength=L * A).reshape(L, A).astype(float)
            X = counts_LA / scale                                            # (L, A)
            realised = res.action_payoff
            fsm_work = model.class_payoffs(policy, X)[0] if X.sum() > 0 else np.zeros(A)
            chosen = ~np.isnan(realised)
            cw = chosen & working
            if np.any(cw):
                denom = float(np.mean(fsm_work[cw]))
                ratio = float(np.mean(realised[cw]) / denom) if abs(denom) > 1e-12 else 1.0
            else:
                ratio = 1.0
            U_base = np.zeros(A)
            U_base[working] = np.where(chosen[working], realised[working],
                                       ratio * fsm_work[working])
            fill_share = float(np.sum(working & ~chosen) / max(1, np.sum(working)))
            U_class = np.tile(U_base, (L, 1))
            U_class[np.arange(L), model.off] = off_omega_ref
            for i, (l, lr) in enumerate(drivers):
                if _is_full_info(lr):
                    lr.update(payoff_vector=U_class[l], own_action=int(actions[i]),
                              own_payoff=float(res.driver_payoff[i]), played_dist=None)
                else:
                    lr.update(own_action=int(actions[i]), own_payoff=float(res.driver_payoff[i]))
            platform = res.platform_payoff / scale
            rider_s = res.rider_surplus / scale
            working_drv = actions != model.off
            driver_s = float(np.sum(res.driver_payoff[working_drv]
                                    - omegas[cls][working_drv] * res.driver_hours[working_drv]) / scale)
            total_mass = float(X.sum())
            driver_mean = float(np.mean(res.driver_payoff)) if len(res.driver_payoff) else 0.0
            class_pay = np.array([float(np.mean(res.driver_payoff[cls == l])) if np.any(cls == l) else 0.0
                                  for l in range(L)])
            x_state = X

        # optional feedback hook: a schedule may observe the state it is about to be followed by
        observe = getattr(platform_schedule, "observe", None)
        if observe is not None:
            observe(d, x_state)

        wel_total = platform + rider_s + driver_s
        pooled = x_state.sum(axis=0)
        off_share = float(pooled[model.off] / pooled.sum()) if pooled.sum() > 0 else 0.0
        gap = model.eq_gap(policy, x_state, relative=True) if total_mass > 0 else 0.0
        row = {
            "day": d,
            "platform_payoff": float(platform),
            "rider_surplus": float(rider_s),
            "driver_surplus": float(driver_s),
            "welfare_total": float(wel_total),
            "driver_mean_payoff": float(driver_mean),
            "total_mass": total_mass,
            "off_share": off_share,
            "eq_gap_rel": float(gap),
            "fillin_share": fill_share,
            "fillin_ratio": ratio,
            "policy": policy.summary(),
        }
        for l in range(L):
            row[f"mass_{names[l]}"] = float(masses[l])
            row[f"payoff_{names[l]}"] = float(class_pay[l])
        rows.append(row)
        U_hist.append(np.asarray(U_class[0], float))
        UC_hist.append(np.asarray(U_class, float))
        x_hist.append(np.asarray(x_state, float))
        p_hist.append(class_probs.copy())
        fill_hist.append(fill_share)

        # entry and exit, class by class
        if entry_exit is not None and total_mass > 0:
            phi = float(entry_exit.get("phi", 0.0))
            pooled_U = U_class[0]
            active = working
            e_bar = float(np.dot(pooled[active], pooled_U[active]) / np.dot(pooled[active], shift_hours_per_action[active]))
            factor = np.maximum(0.0, 1.0 + phi * (e_bar - omegas) / omegas)
            masses = masses * factor
            if mode == "abs":
                drivers = _resize_drivers(drivers, masses, protos, scale, rng)

    history = pd.DataFrame(rows)
    history.attrs["U"] = np.asarray(U_hist)
    history.attrs["U_class"] = np.asarray(UC_hist)
    history.attrs["x"] = np.asarray(x_hist)
    history.attrs["probs"] = np.asarray(p_hist)
    history.attrs["class_names"] = names
    history.attrs["omegas"] = omegas
    history.attrs["fillin_share"] = np.asarray(fill_hist)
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
