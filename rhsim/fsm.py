"""Fluid stage model (FSM): a nonatomic congestion game over region-hour cells (spec section 4.2).

Notation (all rates per hour; dt = 24/K hours per period):
  Lam[r,k]    potential riders per hour, Lam = (requests per hour at p = 1) / q(1);
  Fbar[r,k]   demand-weighted mean base fare of trips originating in region r, hour k;
  mu[r,k]     trips per driver-hour at full utilisation, 60 / (mean trip min + pickup min);
  D[r,k]      requests per hour at multiplier p: D = Lam * q(p), q the log-logistic survival (riders.py);
  Q[r,k]      trips served per hour: Q = D * g(mu m / D), g(y) = y/(1+y^n)^(1/n);
  m[r,k]      driver mass active in cell (r,k).

Earnings per driver-hour in a cell:
  u[r,k](m) = (1 - kappa) * p * Fbar * Q / m + b - c
            = (1 - kappa) * p * Fbar * mu * h(y) + b - c,  with y = mu*m/D, h(y) = g(y)/y,
            g(y) = y / (1 + y^n)^(1/n).
  g(y)/y = h(y) = (1+y^n)^(-1/n) -> 1 as y -> 0, so the limit m -> 0 is finite; h is decreasing.

Actions: a = h*R + r for shift h and home region r, plus the last index for ``off``.
  U_a = dt * sum_{k in shift h} u[r,k]      (net earnings per driver-day)
  U_off = omega * ref_shift_hours           (outside option).

Potential (a congestion game with additive cell costs):
  Phi(x) = dt * sum_{r,k} [ (1 - kappa) p Fbar D G(mu m / D) + (b - c) m ] + U_off * x_off,
  where G(Y) = int_0^Y g(y)/y dy (match_G) and dPhi/dx_a = U_a. Phi is concave in x, so the
  equilibrium is the maximiser of Phi over {x >= 0, sum x = M}.

Platform payoff per day: Pi = dt * sum_{r,k} [ kappa p Fbar Q - b m ].
Welfare: rider surplus + driver surplus + platform, where driver surplus is net earnings minus
the outside option for active drivers; it satisfies total = rider + dt * sum [p Fbar Q - (c + omega) m].

Deviation from spec: the off option is a single action (as in the implementation notes) with payoff
omega * 8 hours, not omega * |h| for each shift. The shifts are disjoint, so this does not change the
cell structure of the game.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize
from scipy.special import exp1

from .city import City
from .riders import RiderParams, calibrate

DEFAULT_SHIFTS = ((6, 14), (14, 22), (22, 6))


def shift_membership(shifts, K: int):
    """Return (I, shift_hours): I[h, k] = 1 if period k lies in shift h; shift_hours[h] in hours.

    Shifts are (start, end) in clock hours, end-exclusive; a shift with end < start wraps midnight.
    """
    H = len(shifts)
    I = np.zeros((H, K), dtype=bool)
    for h, (s, e) in enumerate(shifts):
        s_k = (s * K) // 24
        e_k = (e * K) // 24
        if s_k == e_k:
            raise ValueError(f"shift {(s, e)} has zero length")
        k = s_k
        while k != e_k:
            I[h, k] = True
            k = (k + 1) % K
    shift_hours = I.sum(axis=1) * (24.0 / K)
    return I, shift_hours


def match_h(y, n: float):
    """h(y) = g(y) / y with g(y) = y / (1 + y^n)^(1/n); h(0) = 1 and h is decreasing.

    g is the generalised smooth minimum (n = 1 gives y/(1+y)); Q = D g(mu m / D) = mu m h(mu m / D).
    """
    y = np.asarray(y, dtype=float)
    return (1.0 + np.power(y, n)) ** (-1.0 / n)


_G_CACHE: dict = {}


def _gen_binom(a: float, k: int) -> float:
    """Generalised binomial coefficient a(a-1)...(a-k+1)/k!, valid for any real a."""
    out = 1.0
    for j in range(k):
        out *= (a - j) / (j + 1)
    return out


def _G_setup(n: float):
    """Precompute G(Y) = int_0^Y h(y) dy for sharpness n.

    On [0, 10]: exact values G(Y_i) by adaptive quadrature on a grid of 2001 points, interpolated
    with a cubic spline (its derivative matches h to about 1e-9). For Y > 10 the series
      h(y) = 1/y + sum_{k>=1} c_k y^{-nk-1},  c_k = binom(-1/n, k),
    gives G(Y) = G(10) + ln(Y/10) + sum_k c_k (10^{-nk} - Y^{-nk}) / (nk), exact in derivative.
    """
    from scipy.integrate import quad
    from scipy.interpolate import CubicSpline

    key = round(float(n), 12)
    if key not in _G_CACHE:
        grid = np.linspace(0.0, 10.0, 2001)
        G = np.zeros_like(grid)
        for i in range(1, grid.size):
            val, _ = quad(lambda t: (1.0 + t ** n) ** (-1.0 / n), grid[i - 1], grid[i], limit=100)
            G[i] = G[i - 1] + val
        spline = CubicSpline(grid, G)
        n_terms = int(np.ceil(14.0 / n)) + 2     # truncation error about 10^-14 at Y0 = 10
        ck = np.array([_gen_binom(-1.0 / n, k) for k in range(1, n_terms + 1)])
        _G_CACHE[key] = (spline, float(G[-1]), ck)
    return _G_CACHE[key]


def match_G(Y, n: float):
    """G(Y) = int_0^Y g(y)/y dy = int_0^Y (1 + y^n)^(-1/n) dy (see _G_setup)."""
    Y = np.asarray(Y, dtype=float)
    spline, G10, ck = _G_setup(n)
    out = np.empty_like(Y)
    lin = Y <= 10.0
    out[lin] = spline(np.clip(Y[lin], 0.0, 10.0))
    big = ~lin
    if np.any(big):
        Yb = Y[big]
        acc = np.zeros_like(Yb)
        for k in range(1, ck.size + 1):
            nk = n * k
            acc += ck[k - 1] * (10.0 ** (-nk) - Yb ** (-nk)) / nk
        out[big] = G10 + np.log(Yb / 10.0) + acc
    return out


def ein(y):
    """Ein(y) = int_0^y (1 - e^{-t})/t dt = E1(y) + ln y + gamma for y > 0; series for small y."""
    y = np.asarray(y, dtype=float)
    out = np.zeros_like(y)
    small = y <= 2.0
    if np.any(small):
        ys = y[small]
        total = np.zeros_like(ys)
        term = np.ones_like(ys)  # y^n / n!
        for n in range(1, 40):
            term = term * ys / n
            total += ((-1.0) ** (n + 1)) * term / n
        out[small] = total
    big = ~small
    if np.any(big):
        yb = y[big]
        out[big] = np.euler_gamma + np.log(yb) + exp1(yb)
    return out


class FluidModel:
    """Region-hour aggregation of a City and the FSM payoff functions.

    Parameters
    ----------
    city : City
    K : int
        Periods per day in the FSM (must divide city.n_periods). Default 24 (hourly).
    shifts : sequence of (start, end) clock hours.
    cost_per_hour : c, driving cost per driver-hour.
    omega : outside option per hour.
    elasticity : demand elasticity at p = 1 for the rider model (riders.calibrate).
    alpha : log-logistic tail shape of WTP (riders.calibrate, default 2.5).
    pickup_minutes : mean pickup minutes added to trip time in mu.
    ref_shift_hours : length of the reference shift used for the off payoff.
    rider : optional RiderParams overriding (elasticity, alpha).
    match_sharpness : n in the matching function g(y) = y / (1 + y^n)^(1/n), default 4.
    """

    def __init__(self, city: City, K: int = 24, shifts=DEFAULT_SHIFTS, cost_per_hour: float = 8.0,
                 omega: float = 10.0, elasticity: float = -0.2, alpha: float = 2.5,
                 pickup_minutes: float = 5.0, ref_shift_hours: float = 8.0,
                 rider: RiderParams | None = None, match_sharpness: float = 4.0):
        if city.n_periods % K != 0:
            raise ValueError("K must divide the number of city periods")
        self.city = city
        self.K = int(K)
        self.dt = 24.0 / self.K
        self.R = city.n_regions
        self.shifts = tuple(tuple(s) for s in shifts)
        self.I, self.shift_hours = shift_membership(self.shifts, self.K)
        self.H = len(self.shifts)
        self.A = self.H * self.R + 1
        self.off = self.A - 1
        self.c = float(cost_per_hour)
        self.omega = float(omega)
        self.ref_hours = float(ref_shift_hours)
        self.pickup_minutes = float(pickup_minutes)
        self.rider = rider if rider is not None else calibrate(elasticity, alpha)
        if match_sharpness < 1.0:
            raise ValueError("match_sharpness must be at least 1")
        self.match_sharpness = float(match_sharpness)
        self._aggregate()

    # ------------------------------------------------------------------ aggregation
    def _aggregate(self) -> None:
        city = self.city
        Z, R, K = city.n_zones, self.R, self.K
        ppk = city.n_periods // K
        lam_k = city.lam.reshape(K, ppk, Z, Z).sum(axis=1)  # requests per block of dt hours
        O = np.eye(R)[city.region_of_zone]                   # (Z, R) one-hot
        F = city.base_fare
        T = city.trip_min

        req_block = np.einsum("kod,or->kr", lam_k, O)        # (K, R)
        fare_sum = np.einsum("kod,od,or->kr", lam_k, F, O)
        trip_sum = np.einsum("kod,od,or->kr", lam_k, T, O)

        total_req = lam_k.sum()
        glob_fare = (lam_k * F).sum() / total_req if total_req > 0 else F.mean()
        glob_trip = (lam_k * T).sum() / total_req if total_req > 0 else T.mean()

        with np.errstate(invalid="ignore", divide="ignore"):
            Fbar = np.where(req_block > 0, fare_sum / req_block, glob_fare)
            tmean = np.where(req_block > 0, trip_sum / req_block, glob_trip)
        self.Fbar = Fbar.T                                    # (R, K)
        self.trip_time_min = (tmean + self.pickup_minutes).T  # (R, K) minutes per trip incl. pickup
        self.mu = (60.0 / self.trip_time_min)                 # (R, K) trips per driver-hour
        lam_rate = (req_block / self.dt).T                    # requests per hour at p = 1
        self.lam_obs = lam_rate
        self.Lam = lam_rate / self.rider.q0                   # potential riders per hour (Lam * q(1) = lam)

    # ------------------------------------------------------------------ helpers
    def cell_masses(self, x) -> np.ndarray:
        """Cell masses m[r,k] from action masses x (A,)."""
        x = np.asarray(x, dtype=float)
        X = x[:-1].reshape(self.H, self.R)
        return X.T @ self.I.astype(float)

    def payoff_scale(self) -> float:
        """Normalisation for payoffs: the outside option per driver-day (at least 1)."""
        return max(self.omega * self.ref_hours, 1.0)

    def _cells(self, policy, m):
        """Demand, served trips and per-hour earnings in each cell at masses m (R,K)."""
        p = np.asarray(policy.price, dtype=float)
        kappa = float(policy.commission)
        b = np.asarray(policy.bonus, dtype=float)
        D = self.Lam * self.rider.request_prob(p)
        Ds = np.maximum(D, 1e-12)
        y = np.minimum(self.mu * m / Ds, 1e12)
        h = match_h(y, self.match_sharpness)
        Q = self.mu * m * h                       # = D * g(y), since g(y) = y h(y)
        u = (1.0 - kappa) * p * self.Fbar * self.mu * h + b - self.c
        return {"D": D, "y": y, "Q": Q, "u": u, "p": p, "kappa": kappa, "b": b}

    # ------------------------------------------------------------------ payoffs
    def cell_earnings(self, policy, x) -> np.ndarray:
        """u[r,k] earnings per driver-hour in each cell."""
        m = self.cell_masses(x)
        return self._cells(policy, m)["u"]

    def action_payoffs(self, policy, x) -> np.ndarray:
        """Per-driver day payoff U_a for every action (A,)."""
        m = self.cell_masses(x)
        c = self._cells(policy, m)
        shift = self.dt * (self.I.astype(float) @ c["u"].T).reshape(-1)
        return np.append(shift, self.omega * self.ref_hours)

    def platform_payoff(self, policy, x) -> float:
        """Pi = dt * sum[kappa p Fbar Q - b m]."""
        m = self.cell_masses(x)
        c = self._cells(policy, m)
        rev = c["kappa"] * np.sum(c["p"] * self.Fbar * c["Q"])
        bonus = np.sum(c["b"] * m)
        return float(self.dt * (rev - bonus))

    def potential(self, policy, x) -> float:
        """Phi(x) = dt * sum[(1-kappa) p Fbar D G(mu m / D) + (b-c) m] + U_off * x_off."""
        m = self.cell_masses(x)
        c = self._cells(policy, m)
        D = c["D"]
        Ds = np.maximum(D, 1e-12)
        y = np.minimum(self.mu * m / Ds, 1e12)
        coef = (1.0 - c["kappa"]) * c["p"] * self.Fbar
        term = coef * D * match_G(y, self.match_sharpness) + (c["b"] - self.c) * m
        return float(self.dt * np.sum(term) + self.omega * self.ref_hours * np.asarray(x)[self.off])

    def welfare(self, policy, x) -> dict:
        """Rider, driver and platform surplus, and their sum (per day, in population units)."""
        m = self.cell_masses(x)
        c = self._cells(policy, m)
        p, Q = c["p"], c["Q"]
        req_frac = self.rider.surplus_per_request_fraction(p)
        rider = float(self.dt * np.sum(Q * self.Fbar * req_frac))
        platform = self.platform_payoff(policy, x)
        net_earn = self.dt * np.sum((1.0 - c["kappa"]) * p * self.Fbar * Q + (c["b"] - self.c) * m)
        driver = float(net_earn - self.omega * self.dt * np.sum(m))
        total = rider + driver + platform
        return {"rider": rider, "driver": driver, "platform": platform, "total": total}

    def served_trips_per_day(self, policy, x) -> float:
        """Trips served per day: dt * sum_{r,k} Q[r,k]."""
        m = self.cell_masses(x)
        return float(self.dt * np.sum(self._cells(policy, m)["Q"]))

    def day_summary(self, policy, x) -> dict:
        """Equilibrium outcomes at masses x for reporting.

        utilisation = trip-hours / active driver-hours, where a trip occupies trip_time_min
        (mean trip plus pickup minutes in its cell). mean_hourly_net_earnings = (driver surplus
        + omega * active hours) / active hours.
        """
        x = np.asarray(x, dtype=float)
        m = self.cell_masses(x)
        c = self._cells(policy, m)
        active_hours = float(self.dt * m.sum())
        trip_hours = float(self.dt * np.sum(c["Q"] * self.trip_time_min) / 60.0)
        wel = self.welfare(policy, x)
        served = float(self.dt * c["Q"].sum())
        return {
            "off_share": float(x[self.off] / x.sum()),
            "active_driver_hours": active_hours,
            "utilisation": trip_hours / active_hours if active_hours > 0 else 0.0,
            "served_per_day": served,
            "mean_hourly_net_earnings": (wel["driver"] + self.omega * active_hours) / active_hours
            if active_hours > 0 else 0.0,
            "rider_surplus": wel["rider"],
            "platform_payoff": wel["platform"],
            "driver_surplus": wel["driver"],
            "welfare_total": wel["total"],
        }

    def driver_mean_payoff(self, policy, x) -> float:
        """Average per-driver day payoff over all drivers including off (sum x_a U_a / M)."""
        x = np.asarray(x, dtype=float)
        M = x.sum()
        return float(np.dot(x, self.action_payoffs(policy, x)) / M) if M > 0 else 0.0

    # ------------------------------------------------------------------ equilibrium
    def eq_gap(self, policy, x, relative: bool = False) -> float:
        """Equilibrium violation for masses x.

        gap = max(max_used U - min_used U, max_unused U - min_used U), where used actions have
        x_a > 1e-6 * M. Zero means a Wardrop equilibrium. ``relative`` divides by payoff_scale().
        """
        x = np.asarray(x, dtype=float)
        M = x.sum()
        if M <= 0:
            return 0.0
        U = self.action_payoffs(policy, x)
        used = x > 1e-6 * M
        if not np.any(used):
            return 0.0
        umin = U[used].min()
        gap = U[used].max() - umin
        unused = ~used
        if np.any(unused):
            gap = max(gap, U[unused].max() - umin)
        return float(gap / self.payoff_scale() if relative else gap)

    def equilibrium(self, policy, M: float, max_restarts: int = 3, tol: float = 1e-7):
        """Wardrop equilibrium x* = argmax Phi over {x >= 0, sum x = M}.

        Solved with SLSQP on y = x / M in the simplex, with analytic gradient
        grad_y(-Phi/M) = -U. Restarts from the last iterate while the relative gap exceeds ``tol``.
        """
        A = self.A
        M = float(M)

        def f(y):
            return -self.potential(policy, M * y) / M

        def g(y):
            return -self.action_payoffs(policy, M * y)

        cons = [{"type": "eq", "fun": lambda y: np.sum(y) - 1.0, "jac": lambda y: np.ones(A)}]
        y = np.full(A, 1.0 / A)
        best_y, best_gap = y, np.inf
        for _ in range(max_restarts):
            res = minimize(f, y, jac=g, method="SLSQP", bounds=[(0.0, 1.0)] * A,
                           constraints=cons, options={"maxiter": 500, "ftol": 1e-15})
            y = np.clip(res.x, 0.0, None)
            y = y / y.sum()
            gap = self.eq_gap(policy, M * y, relative=True)
            if gap < best_gap:
                best_y, best_gap = y, gap
            if gap <= tol:
                break
        return M * best_y
