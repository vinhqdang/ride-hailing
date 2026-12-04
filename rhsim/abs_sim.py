"""Agent-based simulator (ABS) of one day with atomic drivers (spec sections 3, 4.1, 4.3).

Time runs in steps of ``step_min`` minutes (default 5). Demand is Poisson per (origin, destination,
step) with mean lam_pot[period] * scale / steps_per_period, where lam_pot = lam / q(1) is the potential
rider population. A potential rider draws WTP v = F_od * u with u log-logistic and requests iff
v >= quote, quote = p_eff[region(o), hour] * F_od. Requests queue at their origin zone and abandon
after ``patience_min`` minutes.

Matching, each step: waiting riders are served in FIFO order. For each rider the nearest idle driver
within ``pickup_max_min`` travel minutes is offered the trip, with same-zone drivers first. Matching is
not restricted to home regions. An idle driver outside its home region deadheads to the nearest
home-region zone (travel time from the trip matrix) and is unavailable until it arrives. Drivers
accept according to the acceptance model. A matched driver is busy for pickup + trip minutes and
then becomes idle at the destination zone. Driver pay per trip is (1 - kappa) * quote, and the
platform receives kappa * quote. Bonus accrues per on-shift driver-hour at b[home region, hour].

Assumption: same-zone pickup time defaults to 3 minutes (``intrazone_pickup_min``), not estimated from
data; see ``__init__``.

Shifts: a driver with action (h, r) is on shift during the periods of shift h (wrapping midnight
within the same day, as in the FSM). Idle drivers inside their home region reposition every ``reposition_min``
minutes within that region. The stopping model can log drivers off early.

Driver payoff = pay - cost_per_hour * hours_on_shift. Off drivers get omega * ref_shift_hours,
matching the FSM convention.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .behaviour.acceptance import AcceptAll
from .behaviour.reposition import Stay
from .behaviour.stopping import ShiftEnd
from .city import City
from .fsm import DEFAULT_SHIFTS, shift_membership
from .riders import calibrate

OFF_STATUS, IDLE, BUSY = 0, 1, 2


@dataclass
class DayResult:
    """Outputs of one simulated day. Totals are in ABS units (scaled by ``scale``)."""

    requests: int
    served: int
    abandoned: int
    waiting_end: int
    mean_wait_min: float
    rider_surplus: float
    platform_revenue: float
    bonus_paid: float
    platform_payoff: float
    hours: float
    trips: int
    driver_pay: np.ndarray
    driver_hours: np.ndarray
    driver_trips: np.ndarray
    driver_payoff: np.ndarray
    action_counts: np.ndarray
    action_payoff: np.ndarray  # mean driver payoff per action; NaN where no driver chose the action
    scale: float = 1.0
    extra: dict = field(default_factory=dict)


class AgentSim:
    """Agent-based simulator for a City.

    Parameters mirror spec section 7. ``scale`` multiplies demand (sigma in the spec). Learners and
    FSM masses are expressed in FSM units, so N ABS drivers correspond to a mass of N / scale.
    """

    def __init__(self, city: City, scale: float = 0.05, step_min: int = 5, patience_min: float = 10.0,
                 acceptance=None, stopping=None, reposition=None, elasticity: float = -0.2,
                 alpha: float = 2.5, cost_per_hour: float = 8.0, omega: float = 10.0,
                 shifts=DEFAULT_SHIFTS, K: int = 24, pickup_max_min: float = 10.0,
                 reposition_min: float = 10.0, seed: int = 0, rider=None,
                 intrazone_pickup_min: float | None = 3.0):
        if city.period_minutes % step_min != 0:
            raise ValueError("step_min must divide the period length")
        self.city = city
        self.scale = float(scale)
        self.step_min = int(step_min)
        self.steps_per_period = city.period_minutes // self.step_min
        self.n_steps = 1440 // self.step_min
        self.patience_steps = max(1, int(round(patience_min / self.step_min)))
        self.pickup_max = float(pickup_max_min)
        self.rep_every = max(1, int(round(reposition_min / self.step_min)))
        self.rider = rider if rider is not None else calibrate(elasticity, alpha)
        self.lam_pot = city.lam / self.rider.q0
        self.F = city.base_fare
        self.trip = city.trip_min
        # Pickup times are the trip-time matrix, with same-zone pickups set to intrazone_pickup_min.
        # ASSUMPTION: the default 3.0 minutes for same-zone pickups is not estimated from data. The
        # intra-zone trip-matrix diagonal (median about 6 min) describes trips within a zone, not
        # driver access times. Pass None to use the trip-matrix convention of the spec.
        self.pickup_T = city.trip_min.copy()
        if intrazone_pickup_min is not None:
            np.fill_diagonal(self.pickup_T, float(intrazone_pickup_min))
        self.region = city.region_of_zone
        self.R = city.n_regions
        self.Z = city.n_zones
        self.K = int(K)
        self.I, self.shift_hours = shift_membership(tuple(shifts), self.K)
        self.H = len(shifts)
        self.A = self.H * self.R + 1
        self.off = self.A - 1
        self.cost = float(cost_per_hour)
        self.omega = float(omega)
        self.ref_hours = 8.0
        self.acceptance = acceptance if acceptance is not None else AcceptAll()
        self.stopping = stopping if stopping is not None else ShiftEnd()
        self.reposition = reposition if reposition is not None else Stay()
        self.zones_by_region = [np.flatnonzero(self.region == r) for r in range(self.R)]
        self.F_out = self.F.mean(axis=1)
        lam_dest = city.lam.sum(axis=(0, 1))
        self.dest_low = lam_dest < np.median(lam_dest)
        self.seed = seed
        self.travel_cost = getattr(self.reposition, "travel_cost_per_min", 0.25)

    # ------------------------------------------------------------------ helpers
    def _effective_price(self, policy, k, waiting_by_region, idle_by_region):
        """Region prices at hour index k, with ProportionalSurge if surge_gamma > 0."""
        p = policy.price[:, k]
        if policy.surge_gamma > 0.0:
            excess = np.maximum(0.0, (waiting_by_region + 1.0) / (idle_by_region + 1.0) - 1.0)
            p = np.minimum(policy.surge_cap, p * (1.0 + policy.surge_gamma * excess))
        return p

    def _start_locations(self, home, rng):
        loc = np.empty(home.shape[0], dtype=int)
        for r in range(self.R):
            idx = np.flatnonzero(home == r)
            if idx.size:
                zs = self.zones_by_region[r]
                loc[idx] = zs[rng.integers(0, zs.size, size=idx.size)]
        return loc

    def action_payoff_from_counts(self, counts, payoff_sum):
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(counts > 0, payoff_sum / np.maximum(counts, 1), np.nan)

    # ------------------------------------------------------------------ day simulation
    def run_day(self, policy, driver_actions, rng: np.random.Generator | None = None) -> DayResult:
        """Simulate one day with the given driver actions (ints in [0, A))."""
        if rng is None:
            rng = np.random.default_rng(self.seed)
        a = np.asarray(driver_actions, dtype=int)
        N = a.shape[0]
        R = self.R
        is_off = a == self.off
        home = np.where(is_off, 0, a % R)
        shift = np.where(is_off, 0, a // R)
        self.stopping.prepare(N, rng)

        status = np.full(N, OFF_STATUS, dtype=np.int8)
        loc = self._start_locations(home, rng)
        busy_until = np.zeros(N, dtype=int)
        dest = np.zeros(N, dtype=int)
        stopped = np.zeros(N, dtype=bool)
        pay = np.zeros(N)
        hours = np.zeros(N)
        trips = np.zeros(N, dtype=int)

        queue = []  # FIFO list of (t_arr, origin, dest, wtp, quote)
        waits = []  # request-to-pickup minutes of served riders
        requests = served = abandoned = 0
        wait_sum = surplus = revenue = bonus_paid = 0.0
        step_h = self.step_min / 60.0
        kappa = float(policy.commission)
        bonus = policy.bonus
        F, T, Z = self.F, self.trip, self.Z
        region = self.region
        home_ok = ~is_off

        for t in range(self.n_steps):
            minute = t * self.step_min
            k = minute * self.K // 1440
            in_shift = home_ok & self.I[shift, k]
            on = in_shift & ~stopped

            # 1. completions of trips, then shift changes
            done = (status == BUSY) & (busy_until <= t)
            status[done] = IDLE
            loc[done] = dest[done]
            status[done & ~on] = OFF_STATUS
            status[(status == IDLE) & ~on] = OFF_STATUS
            start = on & (status == OFF_STATUS)
            if np.any(start):
                status[start] = IDLE
                loc[start] = self._start_locations(home[start], rng)

            # 2. on-shift accrual of hours and bonus
            active = status != OFF_STATUS
            hours[active] += step_h
            bon_rate = bonus[home, k]
            pay[active] += bon_rate[active] * step_h
            bonus_paid += float(np.sum(bon_rate[active])) * step_h

            # 3. early log-off decisions for idle drivers
            idle_mask = status == IDLE
            if np.any(idle_mask):
                stop_now = self.stopping.choose_off(rng, pay, idle_mask) & idle_mask
                if np.any(stop_now):
                    status[stop_now] = OFF_STATUS
                    stopped[stop_now] = True

            # 4. waiting riders: abandon after patience; then match
            waiting_by_region = np.zeros(R)
            if queue:
                waiting_by_region = np.bincount(
                    region[np.array([q[1] for q in queue])], minlength=R).astype(float)
            idle_by_region = np.bincount(region[loc[status == IDLE]], minlength=R).astype(float)
            p_eff = self._effective_price(policy, k, waiting_by_region, idle_by_region)

            keep = []
            for q in queue:
                if t - q[0] >= self.patience_steps:
                    abandoned += 1
                else:
                    keep.append(q)
            queue = keep

            # new arrivals
            counts = rng.poisson(self.lam_pot[t // self.steps_per_period] * self.scale
                                 / self.steps_per_period)
            oi, di = np.nonzero(counts)
            if oi.size:
                reps = counts[oi, di]
                o = np.repeat(oi, reps)
                d = np.repeat(di, reps)
                quote = p_eff[region[o]] * F[o, d]
                v = F[o, d] * self.rider.sample_wtp(rng, o.size)
                req = v >= quote
                requests += int(req.sum())
                for j in np.flatnonzero(req):
                    queue.append((t, int(o[j]), int(d[j]), float(v[j]), float(quote[j])))

            # matching in FIFO order
            if queue:
                still = []
                for (t_arr, o, d, wtp, quote) in queue:
                    cand = np.flatnonzero(status == IDLE)
                    if cand.size == 0:
                        still.append((t_arr, o, d, wtp, quote))
                        continue
                    pick = self.pickup_T[loc[cand], o]
                    ok = pick <= self.pickup_max
                    if not np.any(ok):
                        still.append((t_arr, o, d, wtp, quote))
                        continue
                    cand = cand[ok]
                    pick = pick[ok]
                    key = pick + 1000.0 * (loc[cand] != o)
                    order = np.argsort(key, kind="stable")[:3]
                    matched = False
                    for j in order:
                        drv = cand[j]
                        acc = self.acceptance.decide(rng, np.array([(1.0 - kappa) * quote]),
                                                     np.array([pick[j]]),
                                                     np.array([self.dest_low[d]]))
                        if bool(np.asarray(acc).ravel()[0]):
                            dur = max(1, int(np.ceil((pick[j] + T[o, d]) / self.step_min)))
                            status[drv] = BUSY
                            busy_until[drv] = t + dur
                            dest[drv] = d
                            pay[drv] += (1.0 - kappa) * quote
                            trips[drv] += 1
                            revenue += kappa * quote
                            served += 1
                            waits.append((t - t_arr) * self.step_min + pick[j])
                            wait_sum += (t - t_arr) * self.step_min + pick[j]
                            surplus += wtp - quote
                            matched = True
                            break
                    if not matched:
                        still.append((t_arr, o, d, wtp, quote))
                queue = still

            # 5a. idle drivers outside their home region deadhead to the nearest home-region zone
            # (travel time = trip matrix). They are busy, hence unavailable, until they arrive.
            idle_all = np.flatnonzero(status == IDLE)
            away = idle_all[region[loc[idle_all]] != home[idle_all]]
            if away.size:
                for r in np.unique(home[away]):
                    idx = away[home[away] == r]
                    zs = self.zones_by_region[r]
                    tm = T[np.ix_(loc[idx], zs)]
                    j = np.argmin(tm, axis=1)
                    tt = tm[np.arange(idx.size), j]
                    status[idx] = BUSY
                    busy_until[idx] = t + np.maximum(1, np.ceil(tt / self.step_min).astype(int))
                    dest[idx] = zs[j]

            # 5b. repositioning of idle drivers inside their home region
            if t % self.rep_every == 0:
                idle_idx = np.flatnonzero(status == IDLE)
                if idle_idx.size:
                    waiting_zone = np.zeros(Z)
                    if queue:
                        waiting_zone = np.bincount([q[1] for q in queue], minlength=Z).astype(float)
                    idle_zone = np.bincount(loc[idle_idx], minlength=Z).astype(float)
                    value = (1.0 - kappa) * p_eff[region] * self.F_out * (waiting_zone + 1.0) / (idle_zone + 1.0)
                    loc[idle_idx] = self.reposition.choose(rng, loc[idle_idx], value, T, home[idle_idx], region)

        # end of day
        self.stopping.end_of_day(pay)
        driver_payoff = pay - self.cost * hours
        driver_payoff = np.where(is_off, self.omega * self.ref_hours, driver_payoff)
        counts_a = np.bincount(a, minlength=self.A).astype(float)
        sums_a = np.bincount(a, weights=driver_payoff, minlength=self.A)
        action_payoff = self.action_payoff_from_counts(counts_a, sums_a)
        waiting_end = len(queue)
        platform_payoff = revenue - bonus_paid
        return DayResult(
            requests=requests, served=served, abandoned=abandoned, waiting_end=waiting_end,
            mean_wait_min=(wait_sum / served) if served else 0.0,
            rider_surplus=surplus, platform_revenue=revenue, bonus_paid=bonus_paid,
            platform_payoff=platform_payoff, hours=float(hours.sum()), trips=int(trips.sum()),
            driver_pay=pay, driver_hours=hours, driver_trips=trips,
            driver_payoff=driver_payoff, action_counts=counts_a, action_payoff=action_payoff,
            scale=self.scale,
            extra={"waits": np.asarray(waits, dtype=float), "abandon_rate": abandoned / requests if requests else 0.0},
        )
