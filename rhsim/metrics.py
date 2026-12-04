"""Metrics for the learning study: exploitation, regret and welfare decomposition (spec sections 6.2-6.3).

Definitions:
  driver benchmark  W* = sum_a x*_a U_a(pi*, x*) / M at the Stackelberg policy;
  exploitation      E_T = W* - (1/T) sum_d (average driver payoff on day d)     (spec 6.3, C2);
  average regret    R_T = (1/T) [ max_a sum_d U_d(a) - sum_d <p_d, U_d> ]  for a learner class with
                    played distributions p_d, against the best fixed action in hindsight (FSM).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def driver_benchmark(model, policy, M: float) -> float:
    """Pooled W* = average driver payoff at the Wardrop equilibrium of ``policy`` with total mass M.

    Policy dependent: W* is evaluated at the equilibrium induced by the policy, not at a fixed state.
    """
    x = model.equilibrium(policy, M)
    return float(model.driver_mean_payoff(policy, x))


def class_benchmarks(model, policy, M: float) -> np.ndarray:
    """Per-class W*_l = average payoff of class l's drivers at the equilibrium, shape (C,)."""
    x = np.atleast_2d(model.equilibrium(policy, M))
    return model.class_mean_payoffs(policy, x)


def exploitation(W_star: float, history: pd.DataFrame, column: str = "driver_mean_payoff") -> float:
    """E_T = W* - mean of the daily driver average payoff over the run.

    Per class, pass W*_l and column "payoff_<class name>".
    """
    return float(W_star - history[column].mean())


def average_regret(U: np.ndarray, played: np.ndarray) -> float:
    """Average external regret (1/T)[max_a sum_t U_t(a) - sum_t <p_t, U_t>].

    U : (T, A) payoff vectors, played : (T, A) play distributions of the learner.
    """
    U = np.asarray(U, float)
    played = np.asarray(played, float)
    T = U.shape[0]
    best_fixed = float(np.max(U.sum(axis=0)))
    realised = float(np.sum(played * U))
    return (best_fixed - realised) / T


def class_regret(history: pd.DataFrame, class_index: int) -> float:
    """Average regret of one class, using the arrays stored by ``dynamics.run_repeated``.

    Uses the payoff vectors of the class's own outside option when stored (U_class).
    """
    U_all = history.attrs.get("U_class")
    U = U_all[:, class_index, :] if U_all is not None else history.attrs["U"]
    probs = history.attrs["probs"]
    return average_regret(U, probs[:, class_index, :])


def welfare_decomposition(history: pd.DataFrame) -> pd.DataFrame:
    """Per-day shares of total welfare: rider, driver and platform, with their sum."""
    cols = ["rider_surplus", "driver_surplus", "platform_payoff", "welfare_total"]
    out = history[["day"] + cols].copy()
    tot = history["welfare_total"].replace(0.0, np.nan)
    for c in ["rider_surplus", "driver_surplus", "platform_payoff"]:
        out[f"share_{c}"] = history[c] / tot
    return out


def summarise(history: pd.DataFrame, last: int = 100) -> dict:
    """Averages over the last ``last`` days: platform payoff, driver payoff, welfare, equilibrium gap."""
    tail = history.tail(last)
    return {
        "platform_payoff": float(tail["platform_payoff"].mean()),
        "driver_mean_payoff": float(tail["driver_mean_payoff"].mean()),
        "welfare_total": float(tail["welfare_total"].mean()),
        "eq_gap_rel": float(tail["eq_gap_rel"].mean()),
    }
