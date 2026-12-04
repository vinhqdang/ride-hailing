# Model design: shared simulator and the learning-drivers study (RQ-C)

This document specifies the shared simulator (`rhsim/`) and the formal setting of RQ-C, "platform control
against drivers who learn". It also serves RQ-A ("is behavioural robustness worth more than dynamic
pricing?") and RQ-B ("recommendations drivers want to follow"). See `research_questions.md` for
motivation.

Status labels used below:

- **[standard]**: an established result, with a citation.
- **[claim]**: follows directly from the model and is to be proved in the paper.
- **[conjecture]**: open, and the target of the study.
- **[assumption]**: a modelling choice not backed by measured behaviour.

---

## 1. Two simulators

| | Fluid stage model (FSM) | Agent-based simulator (ABS) |
|---|---|---|
| Purpose | Theory, equilibrium computation, long learning runs (thousands of days) | Validation of FSM conclusions, richer within-day behaviour |
| Time | Day split into K periods (default hourly, K = 24) | Steps of Δ minutes (default 5) |
| Space | Regions r ∈ R (default 6 Manhattan regions) | TLC taxi zones z ∈ Z (Manhattan), aggregated to regions for strategies |
| Drivers | Masses over strategies (continuum) | Atomic drivers (N up to ~5,000; demand scaled by σ) |
| Randomness | Deterministic given policy and masses | Poisson demand, random willingness to pay, stochastic choices |
| Speed target | < 1 ms per day | < 1 s per simulated day at N = 2,000 |

FSM conclusions are only reported once the ABS reproduces them qualitatively; Experiment E4 does this.

---

## 2. Data inputs (NYC TLC, Manhattan)

Built from TLC high-volume FHV trip records for one month (default March 2024), keeping trips whose
pickup and dropoff are both in Manhattan zones. Products go in `data/nyc/`:

- `zones.csv`: LocationID, zone name, region id (6 bands of zone-centroid northing), centroid x and y in
  feet (NY State Plane, from `taxi_zones.zip`).
- `demand.npz`:
  - `lam[k, o, d]`: mean weekday requests per period k (15-minute periods, 96 per day) for each
    origin-destination zone pair
  - `zone_ids`
  - `n_weekdays`
- `od_stats.npz`: median `trip_time` in minutes, median `trip_miles`, and trip counts for each zone pair.
  Sparse pairs fall back to centroid distance with a fitted speed.
- `fare_model.json`:
  - OLS of `base_passenger_fare` on miles and minutes, giving base fare b₀ + b_m·miles + b_t·minutes
  - median of driver_pay / base_passenger_fare, from which the implied commission κ̂ = 1 − that median
  - the residual dispersion of the fare ratio
- `wait_stats.npz`: median request-to-pickup minutes for each zone and hour, used as a validation target.
  This interval includes the driver's travel to the pickup.

**Known limitations.**

- **Demand is censored by supply.** Unfulfilled requests are absent from the records, so `lam` is a lower
  bound on latent demand. A latent-demand multiplier θ_D ≥ 1 is swept.
- **No supply-side data.** The records hold no driver id, surge multiplier, declined offers or idle
  states.
- **Manhattan only.** Trips leaving Manhattan are dropped, so supply that flows out of Manhattan is not
  modelled.

---

## 3. Riders

A rider with origin o, destination d at time t sees the quoted fare f = p_{o,t} · F_{od}, where
F_{od} = b₀ + b_m·miles_{od} + b_t·min_{od} is the base fare and p is the price multiplier.

- **Willingness to pay.** v/F_{od} is log-logistic, with tail index α > 1 and location m. The rider
  requests if v ≥ f, so the request probability is q(p) = 1/(1 + (p/e^m)^α).
- **Elasticity.** At multiplier p the elasticity is −α·(1 − q(p)). It grows in magnitude with price.
  This means the revenue-maximising multiplier e^m·(α − 1)^{−1/α} is finite, and so is expected surplus,
  F·∫_p^∞ q(u) du.
- **Parameters.** The elasticity at p = 1, ε_D, is swept over {−0.1, −0.2, −0.5, −1.0} [assumption]. The
  only published estimate in the corpus is −0.1 to −0.2, from Uber Japan (evidence.md). With α fixed
  (default 2.5), the share of potential riders who request at p = 1 is q₀ = 1 + ε_D/α. Observed requests
  are θ_D·lam = q₀·(potential riders).
- **Why not lognormal (v1 of this design).** A lognormal with an elasticity as small as −0.2 has a very
  heavy upper tail. Implementing it gave a mean willingness to pay of about 20 times the base fare, and a
  platform optimum at the price ceiling, both implausible. The log-logistic form avoids both.
- **Patience.** A rider abandons after waiting θ_w minutes (default 10) [assumption].
- **Rider surplus.** v − f for each served rider.

In the FSM, demand in region r and period k at multiplier p is D_{r,k}(p) = Λ_{r,k}·q(p), where
Λ = θ_D·lam/q₀ is the number of potential riders. Expected surplus per potential rider is F·S(p), with
S(p) = ∫_p^∞ q(u) du. S has a closed form via the hypergeometric function.

---

## 4. Drivers

### 4.1 Daily strategy (both simulators)

A driver's daily strategy is s = (h, r) ∈ S = H × R, plus the option `off`.

- h is a shift block, by default H = {06–14, 14–22, 22–06}.
- r is the home region where the driver waits.

With 6 regions, |S| = 18 + 1. This is the action set for the day-to-day learning rules in §4.4.

### 4.2 FSM payoffs: a nonatomic congestion game

Let m_{r,k} be the mass of drivers active in region r during period k. Trips served follow a smooth
matching function:

  Q_{r,k} = D_{r,k}(p_{r,k}) · g(μ_{r,k}·m_{r,k} / D_{r,k}(p_{r,k})),  g(y) = y / (1 + yⁿ)^{1/n},

a generalised smooth minimum with sharpness n (default 4; n → ∞ gives min(D, μm)). An earlier choice,
g(y) = 1 − e^{−y}, lost too many trips: it served only about half of latent demand at the observed
policy. That is inconsistent with Manhattan's median wait of about 3.7 minutes. n is swept over
{2, 4, 8}.

where μ_{r,k} is trips per driver-hour at full utilisation, 1/(mean trip minutes + mean pickup
minutes)·60, from data. Earnings per driver-hour in a cell are

  u_{r,k}(m) = (1 − κ)·p_{r,k}·F̄_{r,k}·Q_{r,k}/m + b_{r,k} − c,

where:
- F̄ is the mean base fare;
- b is a per-hour bonus;
- c is driving cost per hour.

The payoff of s = (h, r) is U_s(m) = Σ_{k ∈ h} u_{r,k}(m_{r,k}). The payoff of `off` is the outside
option ω_c·8 (ω_c per hour over a reference 8-hour shift) [assumption].

**Driver classes.** Drivers belong to classes c with masses M_c and reservation wages ω_c. The default is
5 equal-mass classes with ω_c ∈ {$12, $16, $20, $24, $28} per hour [assumption]. Working payoffs are
shared across classes; only the `off` payoff differs. The game is still a nonatomic congestion game, with
potential Σ_cells ∫u + Σ_c ω_c·8·x_{c,off}.

This change was made after review. With a single ω, every used action earns ω·8 at equilibrium, so the
driver benchmark W* does not depend on the policy and the exploitation metric degenerates. With
heterogeneous ω_c, the supply curve slopes upward, inframarginal classes earn rents, and W* depends on
the policy.

**Calibration.** The trip records contain served trips. The matching function serves strictly less than
demand, so observed trips can only be matched by scaling latent demand up.

- ω (reservation net hourly earnings) is an [assumption], swept over {$15, $20, $25} per hour.
- Driving cost c defaults to $8 per hour [assumption].
- Given ω, the latent-demand multiplier θ_D ≥ 1 is set by bisection so that FSM equilibrium served trips
  at the observed policy (p = 1, κ = κ̂ = 0.327) match observed weekday Manhattan trips, about 178,000
  a day.
- The total population M is large enough that some drivers choose `off`, so active supply is
  endogenous.

An earlier attempt to calibrate ω against the trip count failed. The trip count cannot be reached with
θ_D = 1 at any ω ≥ 0.

- **[claim] Cell earnings fall as supply rises.** g(y)/y = (1 + yⁿ)^{−1/n} is strictly decreasing, so
  u_{r,k} is strictly decreasing in m_{r,k}.
- **[claim] It is a potential game.** Each strategy uses a set of cells and its payoff is additive over
  cells, so the game is a nonatomic congestion game (resources = cells) with potential
  Φ(x) = Σ_{r,k} ∫₀^{m_{r,k}(x)} u_{r,k}(z) dz + ω·Σ_h |h|·x_{off,h}.
- **[claim] Equilibrium cell masses are unique.** Wardrop equilibria maximise Φ over the simplex, and
  cell masses are unique by strict concavity. The `off` option is modelled per driver: total mass M
  splits across S ∪ {off}.

Under these claims, no-regret dynamics converge to the equilibrium:

- in time average, for nonatomic congestion games [standard: Blum, Even-Dar & Ligett, 2006; W2015061583];
- under conditions given in Krichene, Drighès & Bayen (2015; W2094238774) [standard], also with Hedge
  and decreasing step sizes.

E1 checks this numerically.

**Destination flows are ignored in the FSM** [assumption]: drivers stay in their home region. The ABS
includes full origin-destination flows and so measures the error this introduces.

### 4.3 ABS within-day behaviour (pluggable)

| Component | Models | Parameters | Evidence status |
|---|---|---|---|
| Acceptance | `AcceptAll`; `LogitAcceptance`: P(accept) = σ(β_a·(pay − c_p·pickup_min − δ·1[dest region low-demand] − u₀)) | β_a, c_p, δ, u₀ | Form supported by Fatemi Pour et al. (2023) and Ashkrof et al. (2022). No published values for NYC; swept |
| Within-day stopping | `ShiftEnd` (neoclassical: work the chosen shift); `IncomeTarget`: log off once daily pay ≥ R_i, with probability q per step | R_i, q | Income targeting supported by He et al. (2022); target level unestimated; swept |
| Repositioning when idle (every ρ minutes) | `Stay`; `LogitReposition(β_r)` toward zones with higher visible expected earnings, net of travel cost; `FollowRecommendation(c)`: complies with probability c | β_r, c | Surge chasing supported by Lu et al. (2018); compliance unmeasured, so c is swept |

### 4.4 Day-to-day learning (both simulators)

Each driver i, or each strategy-mass class in the FSM, holds weights over A = S ∪ {off} and updates them
from that day's payoff vector.

| Rule | Update | Information | Notes |
|---|---|---|---|
| `Hedge(η)` | w_a ← w_a·exp(η·û_a / scale) | Full counterfactual payoffs (platform publishes cell earnings) | Mean-based no-external-regret [standard] |
| `EXP3(η, γ)` | Importance-weighted bandit update | Own realised payoff only | No-external-regret, bandit |
| `NoSwapHedge(η)` | Blum–Mansour reduction: \|A\| Hedge copies, play the stationary distribution | Full | No-swap-regret [standard: Blum & Mansour, 2007; W2998446700] |
| `FictitiousPlay` | Best response to the empirical average of past payoffs | Full | Mean-based; deterministic |
| `Inertia(ι, base)` | With probability ι repeat yesterday's action, else use the base rule | as base | Allon et al. (2023) find inertia matters; ι is swept |
| `AdaptiveTarget(α)` | R_i ← (1−α)·R_i + α·(yesterday's pay); applies to `IncomeTarget` | own | Adaptive reference point, as in Thakral & Tô (2021) |

Every learning rule is an **[assumption]**: evidence.md finds no measurement of drivers' learning rules.
The study reports results separately for each rule class.

**Long-run entry and exit.** Total mass follows M_{t+1} = M_t·(1 + φ·(ē_t − ω̄)/ω̄), where ē_t is mean
hourly pay. φ is set so the half-life of the adjustment after a fare shock is about 2–4 weeks, matching
the roughly two-month re-equilibration in Hall et al. (2023). Short-run analyses fix M.

---

## 5. Platform

**Levers, chosen each day d.** The policy π_d contains:

- price multipliers p_{r,k}, or a surge rule p = 1 + γ·(excess-demand index) capped at p̄;
- commission κ;
- bonuses b_{r,k};
- for the ABS only, recommendations.

**Platform payoff per day.**

  Π = κ·Σ p·F·Q − Σ b·(bonus-eligible driver-hours).

Welfare is rider surplus + driver surplus + Π. Driver surplus is pay − c·hours − ω·hours.

**Policies implemented.**

| Policy | Description |
|---|---|
| `Flat` | p = 1, κ fixed |
| `ProportionalSurge(γ, p̄)` | Within-day state-dependent multiplier |
| `StaticStackelberg` | π* = argmax_π Π(π, x*(π)) with x*(π) the Wardrop equilibrium (FSM, computed by scipy optimisation over a low-dimensional policy parameterisation) |
| `Periodic(π¹..π^L)` | Cycles through L policies, used in exploitation experiments |
| `Adaptive` | Policy as a function of observed driver distribution (learned or searched) |

---

## 6. RQ-C: formal setting

### 6.1 Repeated game

- **Players.** A platform (leader) and a population of drivers of total mass M, partitioned into learning
  classes ℓ with masses M_ℓ. Each class runs one rule from §4.4, initialised uniformly.
- **Each day d = 1..T:**
  1. The platform commits π_d from a policy class Π_set.
  2. Drivers sample actions from their current weights, giving the population state x_d.
  3. Payoffs U_a(π_d, x_d) for every a ∈ A, and the platform payoff Π(π_d, x_d), are realised.
  4. Learners update.
- **Platform objective.** Long-run average V_T = (1/T)·Σ_d Π(π_d, x_d).

### 6.2 Benchmarks

- **Stackelberg value.** V* = max_{π ∈ Π_set} Π(π, x*(π)), where x*(π) is the Wardrop equilibrium
  under π.
- **Driver benchmark.** The equilibrium driver payoff at the Stackelberg policy,
  W* = Σ_a x*_a(π*)·U_a(π*, x*(π*)) / M.

### 6.3 Questions and conjectures

- **C1. Can the platform beat V* against mean-based learners?**
  - **[conjecture C1a]** Against populations running mean-based rules (Hedge, fictitious play), a
    time-varying policy can achieve lim inf V_T > V*.
  - The mechanism is exploiting learning lag. The platform alternates between attracting drivers (low
    commission or bonuses) and harvesting them (high commission) while their weights adjust slowly.
  - This is the population analogue of single-learner results [standard: Deng, Schneider & Sivan, 2019;
    W2970365960; Braverman et al., 2018; W2769863042]. A new feature is that congestion among learners
    and the `off` option both limit the harvest phase.
- **C1b. Against no-swap-regret learners.**
  - **[conjecture C1b]** Against no-swap-regret populations, lim sup V_T ≤ V* + o(1).
  - This is the analogue of the single-learner result that no-swap-regret learners cannot be exploited
    beyond the Stackelberg value (Deng et al., 2019).
  - **Caution.** The stage game changes with π_d, so the single-follower argument does not transfer
    directly. The proof needs a population or correlated-equilibrium version. This is the main
    theoretical task.
- **C2. Exploitation and its regulation.** Define driver exploitation as
  E_T = W* − (1/T)·Σ_d (average driver payoff on day d).
  - **[conjecture C2]** In the C1a regime, the platform's gain over V* comes with E_T > 0.
  - Is E_T at least proportional to the gain? Characterise the frontier between platform gain and driver
    loss as a function of learning rate η and the share of no-swap learners.
  - **Policy question.** Can a simple regulatory constraint remove exploitation at small cost to
    platform value? Candidates: a cap on day-to-day variation in commission, ‖π_d − π_{d−1}‖ ≤ Δ_max, or
    a transparency rule that turns Hedge into no-swap learners via published counterfactual earnings.
- **C3. Performative retraining.** The platform does not know x*(·). Each day it refits a supply-response
  model on its data history (π_{1..d}, x_{1..d}) and plays the optimal policy under the fitted model.
  - Does this converge to a performatively stable point [standard concept: Perdomo et al., 2020;
    W3034367601]?
  - How far is that point from V*, and does the answer depend on the drivers' learning rule?

### 6.4 Experiments (first round, FSM unless stated)

| ID | Question | Design | Output |
|---|---|---|---|
| E1 | Do the learning rules converge to the Wardrop equilibrium under fixed π? | Each rule, 3 learning rates, 2,000 days, Manhattan FSM; equilibrium computed by maximising Φ | Distance to equilibrium over time; check of the [claim]s |
| E2 | Can the platform beat V*? | Search over periodic policies (period L ∈ {2..14} days, two-phase commission and bonus levels) against Hedge, FP, EXP3 and NoSwapHedge populations | V_T − V*, E_T, by rule and η |
| E3 | Cost of regulating exploitation | E2 with constraint ‖π_d − π_{d−1}‖ ≤ Δ_max, for a grid of Δ_max | Frontier of platform gain against driver loss |
| E4 | Does the effect survive realism? | Best policies from E2/E3 run in the ABS at σ = 0.05 scale, with OD flows, stochastic demand and logit acceptance | Same metrics with confidence intervals over seeds |
| E5 | Performative retraining | Platform refits a log-linear supply model daily and plays the induced optimum | Convergence or cycling; gap to V* |

### 6.5 Experiment details for E1–E3 (fixed after calibration E0)

- **Policy class Π_set.**
  - Uniform price multiplier p ∈ [0.8, 1.6].
  - Commission κ ∈ [0.20, 0.50].
  - Optional per-region hourly bonus b_r ∈ [0, 5].

  E0 showed that the unconstrained monopoly optimum sits at κ = 0.6 and p ≈ 2–3. That is far from
  observed practice (p ≈ 1, κ̂ = 0.33), probably because the model omits competition between platforms.
  RQ-C asks about time variation, not price levels, so it restricts the policy class to a plausible
  band around observed practice [assumption].
- **Learning speed tied to evidence.** η is not reported as a raw number. It is reported as the response
  half-life τ½ in days: the time for the active driver mass to move halfway to its new equilibrium after
  a permanent change in commission from κ̂ to κ̂ + 0.05.
  - The grid is τ½ ∈ {3, 7, 14, 30} days. Hall et al. (2023) report re-equilibration within about two
    months, which suggests τ½ of roughly 7–30 days.
  - η is found for each rule by bisection on τ½.
- **Static benchmark.** V* and W* are computed over Π_set by multi-start optimisation at the Wardrop
  equilibrium. The calibration is ω = $20 per hour, ε_D = −0.2, n = 4, with θ_D calibrated (1.17).
- **E2 policy families.**
  - (i) Two-phase periodic: attract (κ_A, b_A) for L_A days, then harvest (κ_H, b_H = 0) for L_H days.
  - (ii) State-feedback (bang-bang): harvest while the active driver mass exceeds a threshold, attract
    otherwise.

  Parameters are optimised by grid search followed by Nelder–Mead on V_T. The horizon is T = 3,000
  days, and the average is taken over days 1,001–3,000 to exclude transients.
- **Population note.** In the FSM all members of a full-information class share the same weights. A
  class therefore behaves like a single mean-based learner whose mixed strategy is the mass split. Its
  payoff depends on its own mixed strategy through congestion, which is the main difference from the
  single-follower setting of Deng et al. (2019).
- **E2 outputs.**
  - V_T − V*.
  - E_T.
  - Drivers' realised external and swap regret.
  - Active mass and commission over time for the best policy of each family.

Robustness for every experiment covers:

- latent demand multiplier θ_D ∈ {1, 1.2, 1.5};
- elasticity ε_D grid;
- outside option ω;
- cost c;
- with and without entry and exit.

---

## 7. Code layout and interfaces (`rhsim/`)

```
rhsim/
  __init__.py
  data/nyc.py        build_nyc(parquet_path, zones_zip, lookup_csv, out_dir) -> writes data/nyc/*
  city.py            City dataclass + load_city(dir) + synthetic_city(n_zones, n_regions, seed)
  riders.py          WTP calibration (elasticity -> mu_v, s_v), request probability, surplus
  fsm.py             FluidModel(city, K, shifts, regions): payoffs(policy, masses), platform_payoff, welfare,
                     equilibrium(policy, M, omega) via potential maximisation
  abs_sim.py         AgentSim(city, config): run_day(policy, driver_actions, rng) -> DayResult
  behaviour/
    acceptance.py    AcceptAll, LogitAcceptance
    stopping.py      ShiftEnd, IncomeTarget
    reposition.py    Stay, LogitReposition, FollowRecommendation
    learning.py      Hedge, EXP3, NoSwapHedge, FictitiousPlay, Inertia wrapper, AdaptiveTarget
  platform.py        Policy dataclass; Flat, ProportionalSurge, StaticStackelberg, Periodic
  dynamics.py        run_repeated(model, platform, learners, T, entry_exit=None) -> history (FSM or ABS)
  metrics.py         driver regret, exploitation E_T, welfare decomposition
tests/               pytest; synthetic city for unit tests; NYC data only in integration tests
experiments/         one script per experiment ID, writing results/<ID>/*.csv and figures
```

### Key types

```python
@dataclass
class City:
    zone_ids: np.ndarray          # (Z,)
    region_of_zone: np.ndarray    # (Z,) int in [0, R)
    lam: np.ndarray               # (P, Z, Z) requests per period P (15-min) at p=1, latent-scaled
    trip_min: np.ndarray          # (Z, Z) minutes
    trip_miles: np.ndarray        # (Z, Z)
    base_fare: np.ndarray         # (Z, Z) F_od
    commission_hat: float
    period_minutes: int = 15

@dataclass
class Policy:
    price: np.ndarray             # (R, K) multipliers (FSM) ; ABS maps zone->region
    commission: float
    bonus: np.ndarray             # (R, K) per driver-hour
    surge_gamma: float = 0.0      # if >0, ABS uses state-dependent surge on top of price
    surge_cap: float = 3.0
```

### Learners

All learners implement `probs() -> (A,)`, `sample(rng, n) -> actions`, and
`update(payoff_vector: (A,) | None, own_action, own_payoff)`. In the FSM a class's mass is spread by
`probs()`; in the ABS each driver samples.

### Reproducibility

Every run takes an explicit seed and writes its config as JSON next to its results.

---

## 8. Calibration and validation status (E0)

Results are in `results/e0/`.

| Item | Value | Note |
|---|---|---|
| Observed weekday Manhattan trips | 178,266 per day | TLC high-volume records, March 2024 |
| Implied commission κ̂ | 0.327 | 1 − median(driver_pay / base_passenger_fare) |
| Fare model | 5.58 + 1.52·miles + 0.71·minutes (R² 0.56) | OLS on 2 million trips |
| Latent demand multiplier θ_D | 1.10 with heterogeneous ω_c (12–28 $/h); 1.09 / 1.17 / 1.32 with single ω = 15 / 20 / 25 | Matching sharpness n = 4; n = 2 gives 1.31–1.94 and n = 8 gives 1.05–1.17 |
| Unconstrained monopoly optimum | κ at the 0.6 bound in almost every case; p ≈ 1.6–3 | Far from observed practice; motivates the restricted policy class in §6.5 |
| ABS vs FSM served trips (same driver population) | ABS +3.6% (heterogeneous ω), +6.2% (single ω) | Below 4% for the heterogeneous calibration used in the main analysis |
| ABS vs FSM mean working payoff | ABS about 7% lower | ABS charges deadhead and repositioning costs that the FSM omits |
| ABS wait times | Median about 7.5 minutes, against an observed 3.7 | See limitations |

**Known limitations.**

- **Detailed-simulator waits are about twice the observed median.** The likely cause is the 5% scale: at
  that scale drivers are 20 times sparser in each zone, so pickup distances are longer. The 3-minute
  same-zone pickup is an [assumption]. Wait times are not used as a calibration target.
- **The FSM ignores destination flows.** The ABS includes them, and the size of the resulting gap is
  reported above.
- **FSM conclusions need confirmation.** They are reported as findings only if the ABS reproduces them
  qualitatively (E4).

---

## 9. Round-1 results (E1, E2) and redesign

### 9.1 What round 1 found

Results are in `results/e1/` and `results/e2_round1/`.

- **E1, convergence.**
  - Hedge and NoSwapHedge converge to the Wardrop equilibrium at response half-lives of 7–30 days.
  - Hedge with a 3-day half-life does not converge. It oscillates, with drivers' external regret of
    about $125 per driver-day.
  - Population-level fictitious play is best-response dynamics, and it cycles.
  - EXP3 applied to a whole class is not meaningful in the FSM: one bandit draw per class per day leaves
    it frozen at the step-size cap.
  - Bandit learners are therefore studied only in the ABS, where each driver learns individually.
- **E2, exploitation.** No switching policy beat V*. The comparison was not informative, for two reasons.
  1. The static optimum sat at the corner of Π_set (κ = 0.50, p = 1.60). A harvest phase above the
     static optimum was therefore impossible by construction.
  2. With 5 widely spaced ω_c, the marginal class pinned working pay. W* barely moved, and the
     exploitation metric was weakly identified.

### 9.2 Redesign for round 2

- **Price fixed at observed practice (p = 1).** Rider prices are disciplined by competition between
  platforms. The levers that platforms change over time are driver pay terms: commission and bonuses
  [assumption].
- **Commission κ ∈ [0.10, 0.90], plus region bonuses.** At p = 1 the static platform optimum is interior,
  at κ ≈ 0.6. The scan gives platform payoff of $1.62M/day at κ = 0.5, $1.71M at 0.6 and $1.36M at 0.7.
  This leaves room above the static optimum for a harvest phase.
- **25 driver classes, ω_c evenly spaced on [$8, $40] per hour.** This smooths the supply curve, so the
  marginal class, and hence W*, changes with policy. θ_D re-calibrates to 1.087.
- **Learning rules in the FSM:** Hedge and NoSwapHedge, at half-lives τ½ ∈ {3, 7, 14, 30}. Fast learners
  are kept, because their oscillation is itself a finding.

### 9.3 Round-2 results (E2, E3, extended search)

Results are in `results/e2/`, `results/e3/` and `results/e2_extended/`. Benchmark: π* has κ = 0.674 and
bonus b = 2.52, with V* = $1.780M/day and W* = 193.3. Every run uses T = 3000 days and averages over
days 1001–3000, unless stated otherwise.

- **Converging learners are barely exploitable.**
  - Against Hedge and NoSwapHedge with half-lives of 7–45 days, the best two-phase, state-feedback
    and hysteresis policies gain at most +0.33% over V*.
  - Driver exploitation E_T stays at or below 0.1 per driver-day.
  - NoSwapHedge (low swap regret) was never exploited above V* in the extended search.
- **Apparent large gains were transients.**
  - Hysteresis policies against Hedge at τ½ = 14 and 30 gave +2.6% and +2.0% at T = 3000.
  - Re-run at T = 6000 (window 2001–6000), they gave −0.7% and −3.5%.
  - Stationarity checks over a longer horizon are therefore required before any gain is reported.
  - The ≤ +0.33% gains in the gain-vs-τ½ sweep have not yet had this check.
- **Fast learners: gains depend on the shape, and are not equilibrium results.**
  - Against Hedge at τ½ = 3, a short two-phase cycle (2 + 1 days) gave +1.9%, with E_T = 1.44.
  - This learner does not settle even when π* is held fixed (V_T is −2.7% below V*).
  - The slow shape (L_A = τ½, L_H = 4τ½) loses heavily against fast learners: −3.9% at τ½ = 3 and
    −17.5% at τ½ = 2.
- **A cap on commission changes removes the fast-learner gain.**
  - With a per-day cap Δ ∈ {0.01, 0.02, 0.05, 0.10, 0.20} on |κ_t − κ_{t−1}|, every point falls
    below V*.
  - This was tested on one base policy only.
- **Ratchet policies** (step-wise commission increases) end 4.8–8.4% below V*.
- **Interim reading for conjecture C1.**
  - In this model, exploiting no-regret drivers is economically negligible once their learning
    settles.
  - The only material gains come from fast, non-settling learners. A mild cap on commission changes
    removes them.
- **Not yet done.**
  - E4: ABS validation with individual and bandit learners.
  - E5: performative retraining.
  - Robustness grids over θ_D, ε, ω, c, and entry/exit.
  - Stationarity checks on the gain-vs-τ½ sweep.
  - The cap frontier for other base policies.
- **Search limits.**
  - Nelder–Mead ran 20–60 evaluations per search.
  - NoSwapHedge was searched less thoroughly (screening at T = 1000).
  - Details are in `results/e2_extended/config.json`.
