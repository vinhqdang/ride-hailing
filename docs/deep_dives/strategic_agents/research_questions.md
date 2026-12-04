# Research questions: algorithms that still work when drivers and riders act strategically

This brief turns the deep dive into candidate research questions. It builds on two companion files:

- `methods.md`: how the literature models strategic and learning agents, a lever-by-behaviour gap matrix,
  and six technical directions (D1–D6).
- `evidence.md`: what is measured about real driver and rider behaviour, its size, and the strength of
  identification.

Citations use OpenAlex ids; full references are in the two companion files.

---

## 1. What the two reviews establish

**From the evidence (evidence.md §3):**

1. **Drivers respond strongly to information, not only to money.** When Uber's surge heatmap was down in
   10 cities, the loss of visibility showed that it explains 10–60% of drivers' self-positioning (Lu et
   al., 2018; W3124552145; natural experiment).
2. **The direction of the labour-supply response is not settled.** The elasticity is about +1.2 in a
   Boston field experiment (Angrist et al., 2021; W3175370650). It is −0.93 for daily hours on a Chinese
   platform, consistent with income targeting (He et al., 2022; W3108844372; IV). Ignoring income
   targeting and inertia leads to 10–17% understaffing (Allon et al., 2023; W4322775743).
3. **Pay gains are competed away.** After fare increases, hourly earnings returned to their earlier level
   within about two months (Hall et al., 2023; W4322488088).
4. **Acceptance depends on outside options.** Penalties barely change it: a 10-minute rejection penalty
   raised acceptance by 0.07 percentage points, against 1.81 points from hiding trip information (Fatemi
   Pour et al., 2023; W4315796583; structural, Iran).
5. **Compliance with repositioning advice has no revealed-preference measure.** The only evidence is
   stated choice (Ashkrof et al., 2023; W4360850961). Collusion and rider strategic waiting have no
   prevalence data.

**From the methods (methods.md §2–4):**

1. **Joint control under strategic drivers exists only in stylised models.** Joint pricing, dispatch and
   repositioning with strategic drivers appears in two-location or steady-state models (Afèche et al.,
   2023; W4382985772; Benjaafar et al., 2025; W4413102519). City-scale joint control assumes drivers
   comply (Lai & Li, 2023; W4389987707; Dai et al., 2025; W4407764174).
2. **Incentive-compatible pricing comes with no online guarantee.** Exact incentive compatibility exists
   in a deterministic model (Ma, Fang & Parkes, 2021; W4206697157), but not with an online, stochastic
   performance guarantee.
3. **Drivers as learners is almost empty.** It is covered only by simulation (Xie et al., 2023;
   W4316814277), with no equilibrium or non-exploitation guarantees. Tools for that exist outside
   ride-hailing (Deng et al., 2019; W2970365960; Braverman et al., 2018; W2769863042), but they assume no
   externality between learners.
4. **Recommendation design ignores congestion.** Incentive-compatible recommendation and exploration
   (Kremer et al., 2014; W2149247676; Mansour et al., 2020; W2949391769) assumes agents do not affect each
   other's rewards. Ride-hailing recommendations create congestion among the drivers who follow them
   (Guda & Subramanian, 2019; W2912582449).
5. **Every bilevel design assumes one behavioural model.** Bilevel and equilibrium designs (Besbes et
   al., 2020; W3123031201; Gao et al., 2025; W4414092878) each assume one model of driver behaviour, and
   none bounds the loss when that model is wrong.

**The synthesis in one sentence:** algorithm designers must commit to a model of driver behaviour, the
evidence does not pin that model down (even the sign of the labour-supply response varies), and no
method guarantees performance across the plausible models or against drivers who learn.

---

## 2. Candidate research questions

Four candidates are drawn from D1–D6. D4 (performative stability) is folded into RQ-C. D6 (collusion) is
deferred because driver status streams are not public and prevalence is unmeasured.

### RQ-A. The price of behavioural misspecification, and behaviour-robust platform design (from D5)

> How much welfare, profit and driver earnings does a ride-hailing pricing and incentive policy lose when
> it is designed under one empirically supported model of driver behaviour but drivers follow another?
> Can a behaviour-robust design guarantee performance across the whole set of supported models at an
> acceptable cost?

- **Sub-questions.**
  - A1. Across the behaviour models supported by evidence (equilibrium best response, logit acceptance,
    income targeting, inertia, no-regret adaptation), how large is the cross-model regret matrix for
    spatial prices, commission and relocation bonuses on calibrated city instances?
  - A2. Can a robust bilevel program, max over policy of min over behaviour models, be solved at the
    level of city zones with certified bounds? How much does robustness cost relative to the correct
    model?
  - A3. Which behavioural parameters drive most of the loss? This tells empirical researchers what to
    measure first.
- **Contribution.** Algorithm with certified bounds, plus an empirical study on calibrated instances.
  Also a reusable "behaviour library" of driver models in an open simulator.
- **Data.** Demand from NYC TLC high-volume trip records (which include request and pickup times, so
  waits can be computed). Behavioural parameters from published estimates (evidence.md §4). No platform
  data needed.

### RQ-B. Recommendations drivers want to follow when they compete for trips (from D3)

> How should a platform design repositioning recommendations (and bonuses) so that following them is in
> each driver's interest, given that recommended drivers compete for the same demand, while the platform
> is still learning demand?

- **Sub-questions.**
  - B1. Characterise obedience-constrained (Bayes correlated equilibrium) recommendation policies with
    congestion externalities (Bergemann & Morris, 2016; W3124523075).
  - B2. Design a learning algorithm with a regret bound under obedience, extending incentive-compatible
    exploration to agents who affect each other's payoffs.
  - B3. Quantify the value of information design versus bonuses on calibrated instances. The heatmap
    evidence suggests information alone moves a large share of positioning.
- **Contribution.** Theorem (regret under obedience and congestion) plus algorithm.
- **Data.** Public trip records for demand. Stated-preference compliance models for priors.

### RQ-C. Platform control against drivers who learn (from D2, with D4)

> When drivers adapt with no-regret learning in a congestion game over zones and hours, what long-run
> value can a platform attain, can it exploit drivers, and what platform algorithm attains the Stackelberg
> value while guaranteeing drivers do not end up worse off than their best fixed strategy?

- **Sub-questions.**
  - C1. Upper and lower bounds on attainable platform value against mean-based versus no-swap-regret
    driver populations with congestion coupling.
  - C2. A platform algorithm with a non-exploitation constraint.
  - C3. Performative stability (Perdomo et al., 2020; W3034367601): does retraining supply models on
    data generated by the platform's own policy converge?
- **Contribution.** Theorems, with simulation. Links directly to labor-policy questions about whether
  algorithms exploit workers.
- **Risk.** Hardness results may limit positive results to small strategy sets.

### RQ-D. Online spatio-temporal pricing and dispatch with incentive-compatibility guarantees (from D1)

> Can a platform jointly price, dispatch and reposition under stochastic demand so that the dispatched
> action is approximately optimal for every driver (ε-incentive-compatible), with regret and ε both
> vanishing as the market grows?

- **Contribution.** Theorem (regret and IC-slack rates) plus algorithm, extending Ma, Fang & Parkes
  (2021) to the stochastic online setting.
- **Risk.** Medium. It sits in an active research line, so the competition is direct.

---

## 3. FINER assessment

Scored 1 (weak) to 5 (strong) by judgement.

| | Feasible | Interesting | Novel | Ethical | Relevant | Total | Main risk |
|---|---|---|---|---|---|---|---|
| **RQ-A** behaviour-robust design | 5 (public data, published parameters, solvable MPECs) | 4 | 4 (no misspecification bound in ride-hailing) | 5 | 5 (bridges evidence and algorithms; tells empiricists what to measure) | **23** | Robust policy may be too conservative to be interesting |
| **RQ-B** obedience-constrained recommendations | 4 | 5 | 5 (IC exploration with congestion is open) | 5 | 4 | **23** | Obedience may be infeasible without bonuses, reducing to pricing |
| **RQ-C** learning drivers | 3 (theory-heavy; hardness) | 5 | 5 | 5 | 5 (worker-exploitation question) | **23** | Positive results only for small strategy sets |
| **RQ-D** ε-IC online pricing and dispatch | 3 | 4 | 3 (active line) | 5 | 4 | **19** | Direct competition; constants hidden by scaling |

Ethics: every candidate uses public data and simulation. No human subjects are involved unless the
driver-data-donation option is added later, which would need ethics approval.

---

## 4. Recommended programme

**Start with RQ-A, then do RQ-B or RQ-C.**

- **RQ-A is the most feasible.** It needs no proprietary data and produces a usable artefact early.
- **RQ-A's artefact is shared infrastructure.** A zone-level simulator calibrated to NYC trip records,
  with a library of evidence-based driver behaviour models, is what RQ-B and RQ-C need to evaluate their
  algorithms. It also feeds problem 1 in `docs/open_problems.md` (benchmarks and validation).
- **RQ-A connects the two literatures.** Its sub-question A3 converts behavioural uncertainty into a
  ranked list of parameters to measure, which feeds the evidence gaps in evidence.md §5.
- **RQ-B and RQ-C are the theory papers.** They have higher novelty and higher risk. RQ-B is the better
  second step if the strongest finding from RQ-A is that information and recommendations dominate. RQ-C
  is better if adaptation dynamics dominate.

### Methodology blueprint for RQ-A (draft)

- **Paradigm.** Positivist and computational: model-based design with simulation-based evaluation.
- **Market model.**
  - Zone graph from NYC taxi zones.
  - Discrete time steps.
  - Poisson rider demand by origin, destination and time, estimated from TLC trip records.
  - Riders respond to price with elasticity in published ranges (about −0.1 to −0.2 at request time;
    evidence.md).
- **Platform levers.** Zone-time prices, commission rate, relocation bonuses, and an optional
  recommendation signal.
- **Driver behaviour library (the ambiguity set).**
  1. Myopic best response / Wardrop-type spatial equilibrium.
  2. Logit acceptance and repositioning with temperature fitted to published acceptance estimates.
  3. Income targeting with daily reference earnings.
  4. Inertia and habit (Allon et al. 2023 structure).
  5. No-regret learners (Hedge/EXP3) over zone-hour strategies.
  6. Entry and exit with re-equilibration over weeks (Hall et al. 2023).

  Each model's parameters are drawn from published ranges, with sources listed.
- **Designs compared.**
  - A policy optimised for each single model.
  - A robust policy (max–min over the library) solved by cutting planes with fluid-relaxation bounds.
  - Simple baselines (flat pricing, proportional surge).
- **Outcomes.**
  - Rider welfare, platform profit, driver hourly earnings (mean and spread), and wait times.
  - The cross-model regret matrix.
  - The price of robustness.
- **Validity checks.**
  - Out-of-sample behaviour models not in the ambiguity set.
  - Sensitivity to parameter ranges.
  - Reproduction of the re-equilibration and surge-chasing magnitudes as sanity targets.
- **Deliverables.** Open simulator plus behaviour library, paper, data-processing scripts.

### Scope boundaries for RQ-A

- **In scope:** solo rides; spatial pricing, commission and bonuses; human drivers; one platform.
- **Out of scope for the first paper:** pooling, autonomous vehicles, EV charging, platform competition
  and multi-homing, and collusion. These are natural extensions. Multi-homing is the first candidate,
  given Rosaia 2025 (W7105856384).
