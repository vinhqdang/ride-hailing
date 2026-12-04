"""Calibration of the FSM demand scale and outside option.

calibrate_latent (used for NYC): given an assumed reservation net hourly earning omega, find the
latent demand multiplier theta_D >= 1 so that the flat policy's equilibrium serves the observed
trips per day. Demand is theta_D * lam / q0, and lam is observed served trips, so the served
target is reachable only when theta_D > 1.

calibrate_omega (not used for NYC): bisects the outside option so that served trips match a target.
It assumes that the target is a demand ceiling. Served trips are always below demand, so this
calibration is kept only for synthetic experiments.

Original description of calibrate_omega:

Served trips per day are decreasing in omega: a higher outside option draws fewer drivers into the
market, so the equilibrium active supply falls and so do served trips. calibrate_omega bisects on omega
so that the equilibrium of a fixed policy (normally flat at commission_hat) serves the target number of
trips per day. The model's omega is restored afterwards.
"""

from __future__ import annotations

import dataclasses

import numpy as np


def served_at_omega(model, policy, M: float, omega: float) -> float:
    """Served trips per day at the equilibrium when the outside option is ``omega``."""
    saved = model.omega
    try:
        model.omega = float(omega)
        x = model.equilibrium(policy, M)
        return model.served_trips_per_day(policy, x)
    finally:
        model.omega = saved


def model_with_theta(model, theta: float, omega=None):
    """Copy of ``model`` with demand theta * lam.

    omega=None keeps the model's outside-option classes and weights; a scalar omega replaces them
    with a single class.
    """
    from .fsm import FluidModel

    city = dataclasses.replace(model.city, lam=model.city.lam * float(theta))
    if omega is None:
        classes = dict(omega_classes=model.omega_classes, class_weights=model.class_shares)
    else:
        classes = dict(omega=float(omega))
    return FluidModel(city, K=model.K, shifts=model.shifts, cost_per_hour=model.c,
                      pickup_minutes=model.pickup_minutes, ref_shift_hours=model.ref_hours,
                      rider=model.rider, match_sharpness=model.match_sharpness, **classes)


def served_at_theta(model, policy, M: float, theta: float, omega=None) -> float:
    """Served trips per day at the equilibrium with demand scale theta and outside option omega."""
    mdl = model_with_theta(model, theta, omega)
    return mdl.served_trips_per_day(policy, mdl.equilibrium(policy, M))


def calibrate_latent(model, M: float, policy, omega, target_served: float,
                     lo: float = 1.0, hi: float = 5.0, tol: float = 1e-5, max_iter: int = 60) -> dict:
    """Latent demand multiplier theta_D in [lo, hi] with served trips per day equal to the target.

    Served trips increase with theta_D. The policy is normally flat at commission_hat. Returns
    dict(theta, served_per_day, target, bracket_ok, latent_requests, fraction_served).
    fraction_served = served / (theta * lam.sum()) is the share of latent requests served.
    """
    s_lo = served_at_theta(model, policy, M, lo, omega)
    s_hi = served_at_theta(model, policy, M, hi, omega)
    lam_total = float(model.city.lam.sum())
    if not (s_lo <= target_served <= s_hi):
        th = lo if abs(s_lo - target_served) < abs(s_hi - target_served) else hi
        s_th = s_lo if th == lo else s_hi
        return {"theta": float(th), "served_per_day": float(s_th), "target": float(target_served),
                "bracket_ok": False, "latent_requests": float(th * lam_total),
                "fraction_served": float(s_th / (th * lam_total))}
    a, b = lo, hi
    theta = 0.5 * (a + b)
    served = None
    for _ in range(max_iter):
        theta = 0.5 * (a + b)
        served = served_at_theta(model, policy, M, theta, omega)
        if abs(served - target_served) <= tol * target_served:
            break
        if served < target_served:
            a = theta
        else:
            b = theta
    return {"theta": float(theta), "served_per_day": float(served), "target": float(target_served),
            "bracket_ok": True, "latent_requests": float(theta * lam_total),
            "fraction_served": float(served / (theta * lam_total))}


def calibrate_omega(model, M: float, policy, target_served_per_day: float,
                    lo: float = 0.0, hi: float = 200.0, tol: float = 1e-4, max_iter: int = 60) -> dict:
    """Bisect omega so that served trips per day equal ``target_served_per_day``.

    Returns dict(omega, served_per_day, target, bracket_ok, iterations). If the target is not
    bracketed by served(lo) and served(hi), the returned omega is the nearest endpoint and
    bracket_ok is False, so the caller can report the gap instead of failing silently.
    """
    s_lo = served_at_omega(model, policy, M, lo)
    s_hi = served_at_omega(model, policy, M, hi)
    if not (s_hi <= target_served_per_day <= s_lo):
        w = lo if abs(s_lo - target_served_per_day) < abs(s_hi - target_served_per_day) else hi
        s_w = s_lo if w == lo else s_hi
        return {"omega": float(w), "served_per_day": float(s_w), "target": float(target_served_per_day),
                "bracket_ok": False, "iterations": 0, "served_lo": s_lo, "served_hi": s_hi}
    a, b = lo, hi
    served = None
    it = 0
    for it in range(1, max_iter + 1):
        mid = 0.5 * (a + b)
        served = served_at_omega(model, policy, M, mid)
        if abs(served - target_served_per_day) <= tol * target_served_per_day:
            break
        if served > target_served_per_day:
            a = mid          # too much service: raise the outside option
        else:
            b = mid
    omega = 0.5 * (a + b) if served is None else mid
    served = served_at_omega(model, policy, M, omega)
    return {"omega": float(omega), "served_per_day": float(served), "target": float(target_served_per_day),
            "bracket_ok": True, "iterations": it, "served_lo": s_lo, "served_hi": s_hi}
