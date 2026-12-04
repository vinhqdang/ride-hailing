"""Shared set-up for the learning-drivers study (E1, E2): FSM model, rule factories and start states.

Common set-up (spec 6.5): NYC FSM, K = 24, default shifts, elasticity -0.2, alpha 2.5, match sharpness 4,
cost $8/h, five outside-option classes (12, 16, 20, 24, 28) $/h with equal masses, M = 60,000. The latent
multiplier theta_D is calibrated at the flat policy (p = 1, kappa = commission_hat) with calibrate_latent.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from rhsim.behaviour.learning import EXP3, FictitiousPlay, Hedge, NoSwapHedge  # noqa: E402
from rhsim.calibrate import calibrate_latent, model_with_theta  # noqa: E402
from rhsim.city import load_city  # noqa: E402
from rhsim.fsm import DEFAULT_OMEGA_CLASSES, FluidModel  # noqa: E402
from rhsim.platform import flat  # noqa: E402

DATA_DIR = ROOT / "data" / "nyc"
M = 60_000.0
K = 24
ELASTICITY = -0.2
ALPHA = 2.5
COST = 8.0
MATCH_N = 4.0
EXP3_GAMMA = 0.05
RULES = ["Hedge", "NoSwapHedge", "FictitiousPlay", "EXP3"]


def build_base(omega_classes=None):
    """City and the un-scaled FSM (no latent multiplier yet).

    ``omega_classes`` defaults to the round-1 set (12..28 $/h, five classes).
    """
    city = load_city(str(DATA_DIR))
    om = DEFAULT_OMEGA_CLASSES if omega_classes is None else omega_classes
    base = FluidModel(city, K=K, elasticity=ELASTICITY, alpha=ALPHA, cost_per_hour=COST,
                      omega_classes=om, match_sharpness=MATCH_N)
    return city, base


R2_OMEGA_CLASSES = np.linspace(8.0, 40.0, 25)


def calibrated_theta(city, base) -> dict:
    """theta_D from calibrate_latent at the flat policy (p = 1, kappa = commission_hat)."""
    flat0 = flat(base.R, base.K, city.commission_hat)
    return calibrate_latent(base, M, flat0, None, float(city.lam.sum()))


def build_model(theta: float, omega_classes=None):
    """FSM with demand scaled by theta; returns (city, model)."""
    city, base = build_base(omega_classes)
    return city, model_with_theta(base, float(theta), None)


def flat_policy(model, kappa: float):
    return flat(model.R, model.K, float(kappa))


def active_share(x) -> float:
    """Share of drivers in working actions (everything except the last index, which is off)."""
    x = np.asarray(x, dtype=float)
    pooled = x.reshape(-1, x.shape[-1]).sum(axis=0)
    return float(1.0 - pooled[-1] / pooled.sum())


def make_rule(name: str, A: int, payoff_scale: float, eta: float | None = None):
    """Fresh learner of the given rule. ``eta`` is required for Hedge, NoSwapHedge and EXP3.

    EXP3 uses gamma = 0.05 and the eta it is given, which must not exceed gamma / A (the cap of
    learning.EXP3 is applied with a warning otherwise).
    """
    if name == "Hedge":
        return Hedge(A, eta, payoff_scale)
    if name == "NoSwapHedge":
        return NoSwapHedge(A, eta, payoff_scale)
    if name == "FictitiousPlay":
        return FictitiousPlay(A, payoff_scale)
    if name == "EXP3":
        return EXP3(A, eta, EXP3_GAMMA, payoff_scale)
    raise ValueError(f"unknown rule {name!r}")


def exp3_cap(A: int) -> float:
    return EXP3_GAMMA / A


def class_masses(model) -> np.ndarray:
    """Mass of each outside-option class (equal shares by default)."""
    return M * model.class_shares
