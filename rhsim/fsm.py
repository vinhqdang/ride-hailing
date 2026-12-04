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


DEFAULT_OMEGA_CLASSES = (12.0, 16.0, 20.0, 24.0, 28.0)


class FluidModel:
    """Region-hour aggregation of a City and the FSM payoff functions.

    Parameters
    ----------
    city : City
    K : int
        Periods per day in the FSM (must divide city.n_periods). Default 24 (hourly).
    shifts : sequence of (start, end) clock hours.
    cost_per_hour : c, driving cost per driver-hour.
    omega : outside option per hour (single-class model). Ignored when ``omega_classes`` is given.
    elasticity : demand elasticity at p = 1 for the rider model (riders.calibrate).
    alpha : log-logistic tail shape of WTP (riders.calibrate, default 2.5).
    pickup_minutes : mean pickup minutes added to trip time in mu.
    ref_shift_hours : length of the reference shift used for the off payoff.
    rider : optional RiderParams overriding (elasticity, alpha).
    match_sharpness : n in the matching function g(y) = y / (1 + y^n)^(1/n), default 4.
    omega_classes : optional sequence of C reservation net hourly earnings, one per driver class.
    class_weights : optional sequence of C positive class weights (normalised to shares); equal by
        default. The class masses are M_c = M * share_c in ``equilibrium``.

    Classes. Working payoffs are shared by all classes (they depend only on the total cell masses).
    The off payoff of class c is omega_c * ref_shift_hours. With one class (the default) the state
    is a vector of shape (A,); with C > 1 classes it is an array of shape (C, A).
    """

    def __init__(self, city: City, K: int = 24, shifts=DEFAULT_SHIFTS, cost_per_hour: float = 8.0,
                 omega: float = 10.0, elasticity: float = -0.2, alpha: float = 2.5,
                 pickup_minutes: float = 5.0, ref_shift_hours: float = 8.0,
                 rider: RiderParams | None = None, match_sharpness: float = 4.0,
                 omega_classes=None, class_weights=None):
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
        self.ref_hours = float(ref_shift_hours)
        self.pickup_minutes = float(pickup_minutes)
        self.rider = rider if rider is not None else calibrate(elasticity, alpha)
        if match_sharpness < 1.0:
            raise ValueError("match_sharpness must be at least 1")
        self.match_sharpness = float(match_sharpness)
        om = np.array([float(omega)]) if omega_classes is None else np.asarray(omega_classes, float).ravel()
        if om.size == 0 or np.any(om < 0):
            raise ValueError("omega_classes must be a non-empty sequence of non-negative values")
        w = np.ones(om.size) if class_weights is None else np.asarray(class_weights, float).ravel()
        if w.shape != om.shape or np.any(w <= 0):
            raise ValueError("class_weights must be positive and have the length of omega_classes")
        self.omega_classes = om
        self.class_shares = w / w.sum()
        self.C = int(om.size)
        self._aggregate()

    # ------------------------------------------------------------------ outside option
    @property
    def omega(self) -> float:
        """Single-class outside option; for several classes, the share-weighted mean."""
        if self.C == 1:
            return float(self.omega_classes[0])
        return float(self.omega_classes @ self.class_shares)

    @omega.setter
    def omega(self, value: float) -> None:
        if self.C != 1:
            raise AttributeError("omega is class-specific for a multi-class model; set omega_classes")
        self.omega_classes = np.array([float(value)])

    def _off_omegas(self, L: int) -> np.ndarray:
        """Outside options of L state rows: class vector, or broadcast for a single-class model."""
        if L == self.C:
            return self.omega_classes
        if self.C == 1:
            return np.full(L, self.omega_classes[0])
        raise ValueError(f"state has {L} rows but the model has {self.C} classes")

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
    def _states(self, x) -> np.ndarray:
        """Population states as an (L, A) array; a 1-D input is one row."""
        x = np.asarray(x, dtype=float)
        if x.ndim == 1:
            x = x[None, :]
        if x.ndim != 2 or x.shape[1] != self.A:
            raise ValueError(f"population state must have shape (L, {self.A}) or ({self.A},)")
        return x

    def class_masses(self, x) -> np.ndarray:
        """Cell masses per state row, m[l, r, k], from action masses x (L, A)."""
        X = self._states(x)
        L = X.shape[0]
        Xr = X[:, :-1].reshape(L, self.H, self.R)
        return np.einsum("lhr,hk->lrk", Xr, self.I.astype(float))

    def cell_masses(self, x) -> np.ndarray:
        """Total cell masses m[r,k] summed over state rows."""
        return self.class_masses(x).sum(axis=0)

    def payoff_scale(self) -> float:
        """Normalisation for payoffs: the largest outside option per driver-day (at least 1)."""
        return max(float(self.omega_classes.max()) * self.ref_hours, 1.0)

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

    def class_payoffs(self, policy, x) -> np.ndarray:
        """Per-driver day payoff U[l, a] for every state row l and action a: shape (L, A).

        Working actions are shared across rows; the off action of row l is omega_l * ref_hours.
        """
        X = self._states(x)
        m = self.cell_masses(X)
        c = self._cells(policy, m)
        shift = self.dt * (self.I.astype(float) @ c["u"].T).reshape(-1)  # index h*R + r
        out = np.empty((X.shape[0], self.A))
        out[:, :-1] = shift
        out[:, -1] = self._off_omegas(X.shape[0]) * self.ref_hours
        return out

    def action_payoffs(self, policy, x) -> np.ndarray:
        """Payoffs U_a: shape (A,) for a single class, (L, A) for several rows."""
        U = self.class_payoffs(policy, x)
        return U[0] if U.shape[0] == 1 else U

    def platform_payoff(self, policy, x) -> float:
        """Pi = dt * sum[kappa p Fbar Q - b m]."""
        m = self.cell_masses(x)
        c = self._cells(policy, m)
        rev = c["kappa"] * np.sum(c["p"] * self.Fbar * c["Q"])
        bonus = np.sum(c["b"] * m)
        return float(self.dt * (rev - bonus))

    def potential(self, policy, x) -> float:
        """Phi(x) = dt * sum[(1-kappa) p Fbar D G(mu m / D) + (b-c) m] + sum_l omega_l*ref * x_{l,off}."""
        X = self._states(x)
        m = self.cell_masses(X)
        c = self._cells(policy, m)
        D = c["D"]
        Ds = np.maximum(D, 1e-12)
        y = np.minimum(self.mu * m / Ds, 1e12)
        coef = (1.0 - c["kappa"]) * c["p"] * self.Fbar
        term = coef * D * match_G(y, self.match_sharpness) + (c["b"] - self.c) * m
        off = float(np.sum(self._off_omegas(X.shape[0]) * self.ref_hours * X[:, self.off]))
        return float(self.dt * np.sum(term) + off)

    def welfare(self, policy, x) -> dict:
        """Rider, driver and platform surplus, and their sum (per day, in population units).

        Driver surplus = net earnings - sum_l omega_l * (active hours of class l).
        """
        X = self._states(x)
        mc = self.class_masses(X)
        m = mc.sum(axis=0)
        c = self._cells(policy, m)
        p, Q = c["p"], c["Q"]
        req_frac = self.rider.surplus_per_request_fraction(p)
        rider = float(self.dt * np.sum(Q * self.Fbar * req_frac))
        platform = self.platform_payoff(policy, X)
        net_earn = float(self.dt * np.sum((1.0 - c["kappa"]) * p * self.Fbar * Q + (c["b"] - self.c) * m))
        off_cost = float(self.dt * np.sum(self._off_omegas(X.shape[0]) * mc.sum(axis=(1, 2))))
        driver = net_earn - off_cost
        total = rider + driver + platform
        return {"rider": rider, "driver": driver, "platform": platform, "total": total,
                "net_earnings": net_earn}

    def served_trips_per_day(self, policy, x) -> float:
        """Trips served per day: dt * sum_{r,k} Q[r,k]."""
        m = self.cell_masses(x)
        return float(self.dt * np.sum(self._cells(policy, m)["Q"]))

    def day_summary(self, policy, x) -> dict:
        """Equilibrium outcomes at masses x for reporting.

        utilisation = trip-hours / active driver-hours, where a trip occupies trip_time_min
        (mean trip plus pickup minutes in its cell). mean_hourly_net_earnings = net earnings
        per active driver-hour (before the outside option).
        """
        X = self._states(x)
        m = self.cell_masses(X)
        c = self._cells(policy, m)
        active_hours = float(self.dt * m.sum())
        trip_hours = float(self.dt * np.sum(c["Q"] * self.trip_time_min) / 60.0)
        wel = self.welfare(policy, X)
        served = float(self.dt * c["Q"].sum())
        total = float(X.sum())
        return {
            "off_share": float(X[:, self.off].sum() / total) if total > 0 else 0.0,
            "active_driver_hours": active_hours,
            "utilisation": trip_hours / active_hours if active_hours > 0 else 0.0,
            "served_per_day": served,
            "mean_hourly_net_earnings": wel["net_earnings"] / active_hours if active_hours > 0 else 0.0,
            "rider_surplus": wel["rider"],
            "platform_payoff": wel["platform"],
            "driver_surplus": wel["driver"],
            "welfare_total": wel["total"],
        }

    def driver_mean_payoff(self, policy, x) -> float:
        """Average per-driver day payoff over all drivers including off (sum x U / M)."""
        X = self._states(x)
        M = float(X.sum())
        if M <= 0:
            return 0.0
        return float(np.sum(X * self.class_payoffs(policy, X)) / M)

    def class_mean_payoffs(self, policy, x) -> np.ndarray:
        """Average payoff of the drivers of each class row, shape (L,)."""
        X = self._states(x)
        M = X.sum(axis=1)
        P = self.class_payoffs(policy, X)
        with np.errstate(invalid="ignore", divide="ignore"):
            out = np.where(M > 0, np.sum(X * P, axis=1) / np.maximum(M, 1e-300), 0.0)
        return out

    # ------------------------------------------------------------------ equilibrium
    def class_eq_gaps(self, policy, x, relative: bool = False) -> np.ndarray:
        """Per-class equilibrium violation, shape (L,).

        For row l with mass M_l: gap_l = max(max_used U_l - min_used U_l, max_unused U_l - min_used U_l),
        where used actions have x_la > 1e-6 * M_l. Zero means the class is in equilibrium.
        """
        X = self._states(x)
        P = self.class_payoffs(policy, X)
        out = np.zeros(X.shape[0])
        for l in range(X.shape[0]):
            Ml = X[l].sum()
            if Ml <= 0:
                continue
            used = X[l] > 1e-6 * Ml
            if not np.any(used):
                continue
            umin = P[l, used].min()
            gap = P[l, used].max() - umin
            unused = ~used
            if np.any(unused):
                gap = max(gap, P[l, unused].max() - umin)
            out[l] = gap
        return out / self.payoff_scale() if relative else out

    def eq_gap(self, policy, x, relative: bool = False) -> float:
        """Largest per-class equilibrium violation (zero means a Wardrop equilibrium).

        ``relative`` divides by payoff_scale().
        """
        return float(np.max(self.class_eq_gaps(policy, x, relative=relative)))

    def equilibrium(self, policy, M: float, max_restarts: int = 3, tol: float = 1e-7):
        """Wardrop equilibrium: x* = argmax Phi over {x >= 0, sum_a x_{l,a} = M_l for each class l}.

        Class masses are M_l = M * share_l (equal shares by default). Solved with SLSQP on
        y_l = x_l / M_l in the product of simplices, with analytic gradient
        d(-Phi/M)/dy_{l,a} = -M_l U_{l,a} / M. Restarts while the relative gap exceeds ``tol``.
        Returns an array of shape (A,) for a single class, otherwise (C, A).
        """
        C, A = self.C, self.A
        M = float(M)
        Mc = M * self.class_shares

        def states(z):
            return z.reshape(C, A) * Mc[:, None]

        def f(z):
            return -self.potential(policy, states(z)) / M

        def g(z):
            P = self.class_payoffs(policy, states(z))
            return -(P * (Mc[:, None] / M)).ravel()

        J = np.zeros((C, C * A))
        for l in range(C):
            J[l, l * A:(l + 1) * A] = 1.0
        cons = [{"type": "eq", "fun": lambda z: z.reshape(C, A).sum(axis=1) - 1.0,
                 "jac": lambda z: J}]
        z = np.full(C * A, 1.0 / A)
        best_z, best_gap = z, np.inf
        for _ in range(max_restarts):
            res = minimize(f, z, jac=g, method="SLSQP", bounds=[(0.0, 1.0)] * (C * A),
                           constraints=cons, options={"maxiter": 500, "ftol": 1e-15})
            Y = np.clip(res.x.reshape(C, A), 0.0, None)
            Y = Y / Y.sum(axis=1, keepdims=True)
            z = Y.ravel()
            gap = self.eq_gap(policy, Y * Mc[:, None], relative=True)
            if gap < best_gap:
                best_z, best_gap = z, gap
            if gap <= tol:
                break
        X = best_z.reshape(C, A) * Mc[:, None]
        return X[0] if C == 1 else X

    def served_at_equilibrium(self, policy, M: float) -> float:
        """Served trips per day at the equilibrium with total mass M."""
        return self.served_trips_per_day(policy, self.equilibrium(policy, M))
