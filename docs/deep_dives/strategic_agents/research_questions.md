# Research questions: algorithms that still work when drivers and riders act strategically

This brief turns the deep dive into candidate research questions. It builds on two companion files:

- `methods.md`: how the literature models strategic and learning agents, a lever-by-behaviour gap matrix,
  and six technical directions (D1–D6).
- `evidence.md`: what is measured about real driver and rider behaviour, its size, and the strength of
  identification.

Citations use OpenAlex ids. Full references are in the companion files, except for works added in
revision, which are listed in §6.

**Revision note (v2).** A critical review of v1 found the following problems, and this version corrects
them:

- Novelty claims were overstated for RQ-A and RQ-B. Close prior work exists, and it is now cited and
  positioned against (§2).
- Several claims had dropped the "in the screened corpus" and "[inferred]" qualifiers from the sources.
- RQ-A's set of behaviour models was not grounded in evidence.

---

## 1. What the two reviews establish

**From the evidence (evidence.md §3). Each claim is limited to what the cited study measured.**

1. **Price information moves drivers.** An outage of Uber's surge heatmap that hit some drivers in 10
   cities shows the heatmap explains 10–60% of those drivers' self-positioning decisions (Lu et al., 2018;
   W3124552145; difference-in-differences on the outage). Studies using scraped app data
   reach the opposite conclusion: surge "may not be effective" at changing behaviour (Chen et al., 2015;
   W2043167816; Chen & Wilson, 2017; W2593057918; weak identification).
2. **Labour-supply responses differ in sign across settings and estimands.**
   - Elasticity of about +1.2 for intertemporal substitution in a Boston lease-fee experiment (Angrist et
     al., 2021; W3175370650).
   - −0.93 for daily hours against hourly wage on a Chinese platform, consistent with income targeting
     (He et al., 2022; W3108844372; IV).
   - Both signs within one driver population (Sun et al., 2026; W7140329703).
   - Ignoring income targeting and inertia leads to 10–17% understaffing (Allon et al., 2023;
     W4322775743).

   These are different estimands and markets. They show heterogeneity across types, not competing models
   of one market.
3. **Pay gains are competed away.** After fare increases, driver hourly earnings returned to their earlier
   level within about two months (Hall et al., 2023; W4322488088).
4. **Penalties barely move acceptance.** In a structural model on Tapsi (Iran) data, a 10-minute rejection
   penalty raises acceptance by 0.07 percentage points, against 1.81 points from hiding trip information
   (Fatemi Pour et al., 2023; W4315796583).
5. **Revealed compliance with repositioning advice is unpublished.** In the corpus, the only measure of
   compliance is stated choice (Ashkrof et al., 2023; W4360850961). A real-world repositioning deployment
   at DiDi exists (Jiao et al., 2021; W3184771397; title only), but no compliance rate is extracted from it.
   Collusion and rider strategic waiting have no prevalence data.

**From the methods (methods.md §2–4). These claims cover the screened literature.**

1. **City-scale joint control assumes compliance.** Joint pricing, dispatch and repositioning with
   strategic drivers appears mainly in stylised two-location or steady-state models (Afèche et al., 2023;
   W4382985772; Benjaafar et al., 2025; W4413102519). Gao et al. (2025; W4414092878) is a city-scale
   bilevel exception for pricing with strategic human drivers. City-scale joint control otherwise assumes
   driver compliance (Lai & Li, 2023; W4389987707; Dai et al., 2025; W4407764174).
2. **Incentive compatibility and robustness lack online guarantees.**
   - Spatio-temporal pricing with driver incentive guarantees exists (Ma, Fang & Parkes, 2021;
     W4206697157). A stochastic-online performance guarantee appears to be absent [inferred from the
     abstract].
   - Dynamic re-optimised pricing is shown to make every induced equilibrium approximately
     welfare-optimal, which is robust to perturbations including model misspecification (Cashore,
     Frazier & Tardos, 2023; W4387048362).
3. **Drivers who learn appear only in simulation.** Platforms facing drivers who learn are covered only by
   simulation (Xie et al., 2023; W4316814277), without equilibrium or non-exploitation guarantees. A leader
   learning against followers who reach approximate Nash equilibrium is studied (Maddux et al., 2025;
   W7123348797), but there the followers do not learn over time. Results on strategising against
   no-regret learners (Deng et al., 2019; W2970365960; Braverman et al., 2018; W2769863042) are for
   settings without congestion among learners [inferred].
4. **Information design for repositioning exists, but with limits.**
   - Static persuasion for fleet redeployment in ride-sharing (Whinston & Zhai, 2021; W3209265821).
   - Signalling in ride-sharing games (W2461755309).
   - Incentive-compatible recommendation with experimentation and congestion in a two-road routing game
     (Meigs et al., 2020; W3000640417).

   What remains open is combining spatial repositioning, sequentially arriving drivers, a bonus lever and
   demand learning with a regret bound.
5. **Behavioural assumptions are rarely made robust.** Bilevel designs commit to one behavioural model
   (Besbes et al., 2020; W3123031201; Gao et al., 2025). An early bilevel surge-pricing study compares
   neoclassical and income-targeting labour supply, but separately, not robustly (Zha, Yin & Du, 2017;
   W2625525922). The closest robust design (Zhou, Yin & Xu, 2026; W7147095956), read in full, sets one price
   and one wage for a single, non-spatial market. Demand or supply is a deterministic curve times a
   random factor whose distribution is known only by its bounds and mean. The platform maximises the
   worst case (or best case) over that moment set. Its robust policy reaches at least about 83% of the
   full-information profit in their model. Driver behaviour enters only through the fixed supply curve
   s(w) = w: there is no uncertainty about behavioural type, no space or time, and no learning.

**Synthesis.** Designers must commit to a model of driver behaviour. The evidence shows large
heterogeneity across driver types and contexts, and drivers adapt over weeks. Existing robustness results
concern equilibrium selection under one behavioural model, not uncertainty about the behaviour itself, and
no method addresses drivers who learn while competing for trips.

---

## 2. Candidate research questions

Four candidates are drawn from D1–D6. D4 (performative stability) is folded into RQ-C. D6 (collusion) is
deferred because driver status streams are not public and prevalence is unmeasured.

### RQ-A. Is behavioural robustness worth more than dynamic pricing itself? (from D5, reframed)

> In a ride-hailing market whose drivers are a mixture of types (neoclassical, reference-dependent with
> adaptive targets, inertial), with parameters known only up to published uncertainty, how much regret
> does a pricing and incentive policy tuned to point estimates incur? Is the value of designing for that
> uncertainty larger or smaller than the value of dynamic pricing over simple pricing?

- **Why this framing.** The welfare gain from surge pricing is small. Castillo (2025; W4414151078)
  estimates it at 2.15% of gross revenue (evidence.md §2.1), and surge is near profit-optimal in Cachon
  et al. (2017) (methods.md §3e). Behavioural regret may be of the same order. Either answer is
  informative:
  - Robustness matters. Designers should invest in behavioural measurement.
  - Simple pricing is already robust. That is a publishable null result, and it would tell platforms and
    regulators that sophisticated tuning buys little.
- **Model.**
  - A single nested labour-supply model: reference dependence with an adaptive target (Thakral & Tô, 2021;
    W3186404411, per evidence.md), with neoclassical behaviour as a limit, plus inertia.
  - Heterogeneity is a type mixture (Sun et al., 2026).
  - Uncertainty is a confidence set over parameters and mixture weights. It is built only from published
    magnitudes; parameters with no published estimate (logit temperature, target level, inertia
    strength) are explicitly flagged and swept.
- **Objective.** Minimax regret against each model's own optimum, rather than max-min welfare, to avoid
  collapsing onto the most pessimistic model. The cross-model regret matrix is the main reported object.
- **Horizon.** Short-run (fixed driver pool) and long-run (free entry; Hall et al. 2023) are evaluated
  separately. Under free entry, long-run hourly earnings are pinned to the outside option, so
  driver-earnings robustness is reported for the short run.
- **Equilibrium multiplicity.** Handled explicitly, by reporting worst and best equilibria. This builds on
  Cashore, Frazier & Tardos (2023), who show that dynamic re-optimisation removes bad equilibria.
- **Sub-questions.**
  - A1. Cross-model regret matrix, and value of robustness compared with value of dynamic pricing.
  - A2. Computation. With finitely many types the robust program is one MPEC with K follower blocks.
    Report bounds where fluid relaxations apply, and do not claim general certification.
  - A3. Value of information: which parameter, if measured, would most reduce regret? This is a ranked
    measurement agenda for empirical researchers.
- **Data.** NYC TLC high-volume trip records for demand. These are censored by supply, since unfulfilled
  requests are absent (evidence.md §5.2). Latent demand is estimated with a censored-demand model and
  sensitivity bounds. Request-to-pickup time includes pickup travel.
- **Novelty, honestly stated.** It is new to quantify robustness to behavioural-type uncertainty in
  ride-hailing pricing and to compare it with the value of dynamic pricing, together with a
  value-of-information ranking and an open behaviour library. The robust optimisation method itself is
  standard. Zhou, Yin & Xu (2026; W7147095956) is the nearest prior work. Its ambiguity is about demand or
  supply *volume* in one static market. RQ-A's ambiguity is about the *behavioural model*: what kind of
  labour-supply response drivers have, judged by minimax regret, in a spatial-temporal market, with a
  comparison against the value of dynamic pricing. RQ-A should cite it as the static, volume-uncertainty
  baseline. Its ~83% worst-case ratio is a useful reference point for RQ-A's price of robustness.

### RQ-B. Learning recommendations that drivers want to follow when they compete for trips (from D3)

> Extend incentive-compatible recommendation with congestion (Meigs et al., 2020; static ride-sharing
> persuasion: Whinston & Zhai, 2021) to spatial repositioning with sequentially arriving drivers, a bonus
> lever, and unknown demand. Can a platform learn demand while keeping obedience, and with what regret?

- **Sub-questions.**
  - B1. Characterise obedience-constrained policies on a zone graph with congestion (Bayes correlated
    equilibrium; Bergemann & Morris, 2016; W3124523075).
  - B2. A learning algorithm with a regret bound under obedience.
  - B3. When are bonuses necessary, given that obedience may be infeasible with information alone? What
    does information save relative to paying drivers?
- **Caveat.** Revealed compliance rates are unmeasured, so evaluation relies on stated-preference
  compliance models plus sensitivity analysis.

### RQ-C. Platform control against drivers who learn (from D2, with D4)

> When drivers adapt by no-regret learning in a congestion game over zones and hours, what long-run value
> can a platform attain? Can it exploit drivers? Which platform algorithm attains the Stackelberg value
> while guaranteeing that no driver does worse than their best fixed strategy?

- **Sub-questions.**
  - C1. Bounds on attainable platform value against mean-based and no-swap-regret driver populations with
    congestion coupling.
  - C2. A platform algorithm with a non-exploitation constraint.
  - C3. Performative stability (Perdomo et al., 2020; W3034367601). Does retraining supply models on data
    the platform's own policy generates converge?
- **Positioning.** Maddux et al. (2025) learn the leader strategy, but their followers reach approximate
  Nash equilibrium rather than learning. Min et al. (2022; W7133228374) study a planner with myopic
  stable-matching agents. Neither addresses exploitation of learning followers with congestion.
- **Caveat.** No-regret learning is a modelling assumption. evidence.md finds no measurement of drivers'
  learning rules. Hardness of strategising against learners (methods.md D2) may limit positive results to
  small strategy sets.

### RQ-D. Online spatio-temporal pricing and dispatch with incentive-compatibility guarantees (from D1)

> Extend Ma, Fang & Parkes (2021) to stochastic online demand. Find a joint pricing, dispatch and
> repositioning policy whose regret and incentive-compatibility slack both vanish as the market grows.

- **Positioning.** This is an active line that includes Cashore et al. (2023), so the competition is
  direct.

---

## 3. FINER assessment (revised)

Scored 1 (weak) to 5 (strong) by judgement. This is not a measurement.

| | Feasible | Interesting | Novel | Ethical | Relevant | Total | Main risk |
|---|---|---|---|---|---|---|---|
| **RQ-A** value of behavioural robustness | 4 (public data, but demand censoring and unestimated parameters) | 4 | 3 (method standard; framing and quantification new; nearest prior work W7147095956 is static, volume-uncertainty only) | 5 | 5 | **21** | Result may be "simple pricing is robust" (publishable, but less algorithmic) |
| **RQ-B** learning obedient recommendations | 4 | 4 | 3 (extends Meigs et al. 2020 and Whinston & Zhai 2021) | 5 | 4 | **20** | Obedience infeasible without bonuses, reducing to pricing |
| **RQ-C** drivers who learn | 3 (theory-heavy; hardness) | 5 | 5 (no prior work found on learning followers with congestion and non-exploitation) | 5 | 5 | **23** | Positive results only for small strategy sets |
| **RQ-D** online ε-IC pricing and dispatch | 3 | 4 | 3 | 5 | 4 | **19** | Direct competition |

Ethics: all candidates use public data and simulation. A later driver-data-donation component would need
ethics approval.

---

## 4. Recommended programme and the choice to make

The scores now separate two kinds of first project:

- **RQ-C** is the most novel and closest to an open theoretical question: can platforms exploit drivers
  who learn? It also has the most policy relevance. It is theory-first, with a real chance that only
  restricted settings admit clean results.
- **RQ-A** is the most feasible. It produces an open simulator and driver-behaviour library that RQ-B and
  RQ-C need for their evaluation sections. Its main result is empirical and computational, not a new
  algorithm.

**Suggested path:**

1. Build the shared simulator and behaviour library, which is also the core of RQ-A.
2. Pursue RQ-C as the main theoretical contribution, evaluated on that simulator.
3. Use RQ-A as a companion paper.

RQ-B is the alternative second project if early simulations show that information and recommendations,
rather than adaptation dynamics, drive outcomes.

**Checked:** Zhou, Yin & Xu (2026; W7147095956) has been read in full. It does not pre-empt RQ-A or
RQ-C (see RQ-A, novelty).

---

## 5. Methodology blueprint for the shared simulator (draft)

- **Market.** NYC taxi-zone graph, discrete time steps. Origin-destination demand comes from TLC
  high-volume records with censoring correction. Rider price response is a swept parameter: the only
  published request-time elasticity in the corpus is −0.1 to −0.2 from Uber Japan, which need not carry
  over to NYC.
- **Platform levers.** Zone-time prices, commission, relocation bonuses, recommendations.
- **Driver models.**
  - The nested reference-dependent and inertial model with a type mixture (RQ-A).
  - No-regret learners (Hedge or EXP3) over zone and hour strategies, labelled as a modelling assumption
    (RQ-C).
  - Obedience-constrained responders to recommendations (RQ-B).
  - Free entry and exit as a long-run closure, not as a separate behaviour model.
- **Sanity targets.** Reproduce the documented magnitudes:
  - about two-month earnings re-equilibration
  - 10–17% understaffing when behaviour is ignored
  - fragmentation and multi-homing effects only once a multi-platform extension is added
- **Validity.**
  - Behaviour models held out of the design set.
  - Parameter sweeps for every unestimated parameter.
  - Short-run and long-run horizons reported separately.
- **Deliverables.** Open simulator, behaviour library, data-processing scripts, papers.

### Scope boundaries (first papers)

- **In scope:** solo rides; spatial prices, commission, bonuses and recommendations; human drivers; one
  platform.
- **Out of scope:** pooling, autonomous vehicles, EV charging, multi-homing and competition, and
  collusion. These are natural extensions, with multi-homing first given Rosaia (2025; W7105856384).

---

## 6. References added in revision

These works were confirmed in OpenAlex.

- [W4387048362] Cashore, J. M., Frazier, P. I., Tardos, É. (2023). Dynamic Pricing Provides Robust Equilibria in Stochastic Ridesharing Networks. Mathematics of Operations Research.
- [W7147095956] Zhou, J., Yin, X., Xu, X. (2026). Robust Pricing and Wage Optimization for On-Demand Service Platforms with Partial Information. Journal of Systems Science and Systems Engineering, 35(4), 467–494. https://doi.org/10.1007/s11518-026-5728-6 (read in full)
- [W2625525922] Zha, L., Yin, Y., Du, Y. (2017). Surge Pricing and Labor Supply in the Ride-Sourcing Market. Transportation Research Procedia.
- [W3000640417] Meigs, E., Parise, F., Ozdaglar, A., Acemoglu, D. (2020). Optimal dynamic information provision in traffic routing. arXiv.
- [W3209265821] Whinston, A. B., Zhai, Y. (2021). Fleet Redeployment in Ride-Sharing Economy: An Information Design Approach. ICIS proceedings (AIS Electronic Library).
- [W2461755309] (2016). Coordination of Players in Ride-Sharing Games by Signaling. arXiv. (Title only.)
- [W7123348797] Maddux, A. M., Maljkovic, M., Geroliminis, N., Kamgarpour, M. (2025). No-Regret Learning in Stackelberg Games with an Application to Electric Ride-Hailing. IEEE Conference on Decision and Control. (Correct OpenAlex record for the work cited in methods.md under the mistitled record W4404316905.)
- [W7133228374] Min, Y., Wang, T., Xu, R., Wang, Z. (2022). Learn to Match with No Regret: Reinforcement Learning in Markov Matching Markets. NeurIPS.
