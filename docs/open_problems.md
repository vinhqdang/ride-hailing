# Big open problems in ride-hailing research

This document merges the 37 cluster-level open problems in `docs/landscape/` into nine cross-cutting
problems. Each one states the problem, why it is big, what the evidence says, and where the detailed
treatment lives (cluster file and problem number, e.g. `operations P1`). Inline citations use OpenAlex ids;
full references are in the cluster files and in `docs/bibliography.md`.

Cluster files:

| Short name | File | Themes |
|---|---|---|
| operations | `landscape/operations_algorithms.md` | matching, dispatch, repositioning, pooling, RL, forecasting, simulators |
| economics | `landscape/economics_markets.md` | pricing, equilibrium, commission, competition, regulation |
| labor | `landscape/labor_equity_safety.md` | driver earnings, algorithmic management, fairness, safety, Global South |
| urban | `landscape/urban_impacts.md` | VMT, congestion, emissions, transit, adoption, car ownership |
| fleets | `landscape/autonomous_electric_fleets.md` | shared autonomous vehicles, robotaxis, electrification, charging |

---

## Three root causes

Reading the five clusters side by side, most open problems trace back to three shared weaknesses.

1. **Results come from models that nobody has checked against reality.** Headline numbers in operations
   (pooling savings, RL gains), in fleets (cars replaced per shared AV) and in urban impacts (VMT
   reductions from pooling) come from simulators whose behavioural assumptions are uncalibrated. Where
   observed data exist, they often disagree with the simulations.
2. **Models assume fixed people.** Most algorithms and many policy analyses treat driver supply, rider
   demand and driver behaviour as given. Drivers choose when to work, where to wait and which trips to
   accept; riders switch modes; markets re-equilibrate within weeks (Hall et al., 2023; W4322488088).
   Gains computed without this adjustment are often overstated or reversed.
3. **The data belong to the platforms.** Field evidence on algorithms comes almost entirely from studies
   run by or with one platform (DiDi-related work such as Qin et al., 2020; W3087809036). The best welfare
   estimates use variation that the platform controls (Castillo, 2025; W4414151078). Earnings, safety and
   fairness claims cannot be checked independently.

The nine problems below are where these root causes do the most damage.

---

## Ranked problems

Ranking reflects (a) how many clusters the problem appears in, (b) the stakes for policy and practice now,
and (c) whether progress would unlock other problems. The ranking is a judgement, not a measurement.

### 1. Validating simulation against reality: an evaluation science for mobility systems

- **Problem.** There is no accepted method for showing that a policy, fleet design or impact estimate that
  looks good in simulation holds in the real system. Each paper uses its own simulator, demand data and
  baselines, so results are not comparable and cannot be falsified.
- **Evidence.**
  - Simulator authors themselves say there is no fair public platform (Feng et al., 2024; W4403600382).
  - Published shared-AV studies report 2.8 to 11 private cars replaced per shared vehicle and VMT changes
    of +8% to +29% (e.g. Fagnant & Kockelman, 2014; W1555872275). These figures still inform licensing
    debates.
  - Simulated pooling promises large VMT savings, but observed Uber/Lyft operation with pooling still left
    ride-hail VMT 97–157% above riders' previous modes (Schaller, 2021; W3120008363).
  - Within the learning-for-dispatch literature, results conflict across papers because baselines and
    simulators differ (operations §4).
  - Interference-robust experiment designs exist (Bojinov et al., 2022; W4307794299) but are not
    connected to simulator validation.
- **Why it is big.** It underlies operations P1, P4 and P6, fleets P1, and urban P6. Fixing it would let
  every other algorithmic and impact claim be tested.
- **Concrete targets.**
  - Calibration protocols that report behavioural fit (acceptance, cancellation, repositioning), not just
    aggregate KPIs.
  - A score for simulators based on whether they rank policies the same way later field tests did.
  - An open benchmark with fixed data, behavioural models, simple baselines and bounds.
- **Size.** Grand challenge, but single components (calibration method, benchmark, retrospective
  validation of one SAV study against observed robotaxi data) are thesis-sized.

### 2. Designing algorithms for strategic, adaptive people

- **Problem.** Design matching, pricing and repositioning controls, together, that keep their performance
  when drivers and riders respond strategically and learn over time, with guarantees rather than only
  simulation results.
- **Evidence.**
  - Joint pricing and matching models exist (Feng, Niazadeh & Saberi, 2023; W4315780632; Lai & Li, 2023;
    W4389987707), and wild-goose-chase equilibria are now well understood in theory (Castillo, Knoepfle &
    Weyl, 2024; W4402456054). But dispatch algorithms mostly assume compliant drivers.
  - Drivers have been documented coordinating log-offs to trigger surge pricing (economics P7). Fairness
    algorithms are tested with fixed supply and demand (labor P3).
  - Empirical matching functions and the dynamics in and out of wild-goose-chase states are almost
    unmeasured (economics P4).
- **Why it is big.** It links operations P2, P3, P7; economics P4, P6, P7; labor P3. It is the main
  reason gains measured offline do not transfer.
- **Concrete targets.**
  - Mechanism-design or game-theoretic dispatch whose incentive compatibility can be checked.
  - Mean-field and learning-in-games models of driver repositioning.
  - Robustness under non-stationarity: events, disruptions and new cities (operations P3).
- **Size.** Multi-group programme; individual components are PhD-sized.

### 3. Who gains? Welfare and incidence measured independently of platforms

- **Problem.** Measure how algorithmic pricing, pay rules and commissions split surplus among riders,
  drivers, the platform and third parties (congestion, transit). The measurement must allow driver entry
  and exit, multi-homing and re-equilibration, and must not depend on variation the platform controls.
- **Evidence.**
  - Uber-based estimates find surge pricing raises rider welfare and lowers driver surplus (Castillo,
    2025; W4414151078). DiDi-based estimates find both sides gain at peaks (economics §4).
  - No independent, longitudinal, multi-platform panel of driver net hourly earnings exists (labor P1).
  - The incidence of congestion charges, caps and service cuts across income, race and disability is
    largely unmeasured (urban P7; economics P5).
- **Why it is big.** It underlies every pay-floor, commission and pricing debate, and every regulator's
  attempt to audit platform claims.
- **Concrete targets.**
  - Driver-side data donation or worker-collected panels.
  - Public trip-level disclosures used with structural models.
  - Methods that identify welfare effects from regulatory shocks rather than platform experiments.
- **Size.** Multi-group programme.

### 4. Net system effects: VMT, congestion, transit and safety, explained rather than just estimated

- **Problem.** Produce causal, general-equilibrium estimates of ride-hailing's net effect on vehicle
  kilometres, congestion, transit ridership and road deaths, and explain why existing studies disagree on
  the sign.
- **Evidence.**
  - Congestion: in San Francisco, most of the 2010–2016 growth in vehicle hours of delay is attributed to
    TNCs: +62% observed against +22% in a no-TNC counterfactual (Erhardt et al., 2019; W2944707720). Other work finds increases in compact areas and possible decreases in
    sprawling ones (urban §4).
  - Transit:
    - average complementarity (Hall, Palsson & Price, 2018; W2747193592)
    - substitution (Erhardt et al., 2021; W3135286377)
    - falling bus use while commuter rail rises (Babar & Burtch, 2020; W3122906089)
    - no average effect (Ward et al., 2021; W3120425722)
  - Car ownership: a decrease at state level (Ward et al., 2019; W2979845081) and an increase at
    urban-area level (Ward et al., 2021; W3120425722), from the same group.
  - Road safety: fatal-crash estimates after Uber entry range from negative to zero to positive (labor P4).
- **Why it is big.** Cities are setting caps, charges and transit budgets on the basis of these numbers.
  It links urban P1–P3 and labor P4.
- **Concrete targets.**
  - Pre-specified multi-city designs that test explanations for the opposite signs: density, transit
    service level, market maturity.
  - Models that include deadheading, induced trips and background-traffic response.
  - Long-run (5–15 year) land-use and car-ownership effects.
- **Size.** Multi-group programme.

### 5. Regulation in equilibrium: pay floors, classification, caps, charges and competition

- **Problem.** Evaluate, after the fact and with causal designs, the policies cities and states have
  already adopted, and design better ones, accounting for market re-adjustment.
- **Evidence.**
  - Theory gives opposite predictions for minimum earnings rules (economics §4). One model finds they
    destabilise the market and leave drivers idle (Asadpour, Lobel & van Ryzin, 2022; W4297237176).
  - Hourly earnings returned to their earlier level about two months after a fare increase (Hall et al.,
    2023; W4322488088).
  - Reclassification as employees in Berlin, Lisbon and Paris produced "bogus employment" (Niebler et
    al., 2023; W4367693939).
  - NYC's 2019 Manhattan surcharge cut trips by about 11% with little change in speed (Li & Vignon, 2024;
    W4403082945; figures from an institutional summary).
  - Each extra operator in a city may add up to 67% more circulating vehicles (Kondor et al., 2022;
    W4220668137), while mergers raise prices (Rosaia, 2025; W7105856384).
  - The economics review found no peer-reviewed causal study of an actual minimum-pay standard (NYC or
    Seattle).
- **Why it is big.** Live policy questions in many jurisdictions. It links economics P2, P3, P5; labor P2;
  operations P8.
- **Concrete targets.**
  - Difference-in-differences or synthetic-control evaluations of pay standards using public trip data.
  - Per-kilometre or per-empty-kilometre charges instead of per-trip charges.
  - Interoperability and shared-dispatch mechanisms that recover the efficiency lost to fragmentation
    without creating monopoly.
- **Size.** PhD thesis per policy and city; multi-group programme for cross-city synthesis.

### 6. The mixed-autonomy transition

- **Problem.** Characterise and design platforms that run centrally controlled robotaxis alongside
  self-scheduling human drivers during a transition that may last decades. This covers dispatch priority,
  pricing, fleet sizing, driver displacement, which neighbourhoods get served, and safety assessed
  independently of operators.
- **Evidence.**
  - Mixed-fleet control and regulation models are only now appearing (Ao et al., 2024; W4391018712;
    W4401104013).
  - The only peer-reviewed robotaxi safety studies are written by the operator (Kusano et al., 2024;
    W4403978380; 2025; W4410430116).
  - Methods for rare, severe events and second-order effects (blocking emergency vehicles) are missing
    (fleets P2).
- **Why it is big.** Robotaxis are scaling in several cities now. It links fleets P2, P3; labor P7;
  operations P7.
- **Concrete targets.**
  - Equilibrium models of mixed supply with endogenous driver exit.
  - Exposure-matched, reproducible safety benchmarks that hold across operators.
  - Distributional analysis of the transition: driver income, service coverage, accessibility.
- **Size.** Grand challenge.

### 7. Electrified ride-hailing as a coupled mobility–energy system

- **Problem.** Coordinate charging for ride-hailing fleets where independent drivers, not an operator,
  decide when and where to charge, while respecting distribution-grid constraints, battery degradation
  and drivers' finances.
- **Evidence.**
  - Ride-hailing EVs draw on fast chargers at about three times the per-vehicle rate of private EVs. US
    national estimates range from 18,600 to 41,300 fast-charging ports depending on assumptions (Moniot,
    Ge & Wood, 2022; W4213196920).
  - Infrastructure-planning results, such as the 11.7–17.5% profit gain from planning charging and
    battery-swapping stations together in Manhattan (Lai & Li, 2024; W4393862100), assume an operator
    that controls charging. Drivers who decide for themselves are rarely modelled (fleets P4, P6).
  - Greenhouse-gas savings depend on the energy mix (Zhang et al., 2024; W4403192793).
  - Electrification can add local pollutants and extra trips to chargers (urban §4).
- **Why it is big.** Electrification mandates for ride-hailing fleets push capital and time costs onto
  drivers. It links fleets P4–P7.
- **Concrete targets.**
  - Charging coordination that is incentive-compatible for independent drivers and respects network
    constraints.
  - Dispatch that accounts for battery degradation.
  - Driver-level economics of electrification, including financing and charging time.
- **Size.** Multi-group programme; degradation-aware operation and driver economics are PhD-sized.

### 8. Beyond the US and China: the Global South, two-wheelers and informal transit

- **Problem.** Test whether findings derived from US and Chinese car-based markets hold where ride-hailing
  is motorcycle-based, drivers work full-time with weak outside options, informal transit is the
  alternative mode, or transit and regulation are strong (Europe). Build theory for those settings.
- **Evidence.**
  - The main models of driver labour assume part-time drivers who value flexibility and have good
    outside options (Hall & Krueger, 2017; W1912171728) (labor P5).
  - Santiago studies give a non-US counterpoint (Tirachini & Gómez-Lobo, 2019; W2917342162; Fielbaum &
    Tirachini, 2020; W3039508205), but motorcycle ride-hailing safety and two-wheeler electrification
    have very little evidence (labor P4; fleets P7).
- **Why it is big.** Most growth is in these markets, and policy is being copied from contexts that may
  not transfer. It links urban P4, labor P5, fleets P7.
- **Concrete targets.**
  - Comparative studies of motorcycle ride-hailing (Southeast Asia, Africa, Latin America) covering
    earnings, safety and transit.
  - Labour-supply models for full-time, vehicle-renting drivers.
  - Electrification of two-wheeler fleets.
- **Size.** Multi-group programme.

### 9. Fair and accessible service, and the human cost of algorithmic management

- **Problem.** Design and test, in the field, dispatch, pricing and subsidy schemes that close access
  gaps for disabled, low-income and under-served riders. Find out which algorithmic-management features
  (acceptance thresholds, quests, deactivation, ratings) causally affect drivers' health and safety.
- **Evidence.**
  - Demand forecasts under-predict in disadvantaged areas. A debiasing method cut the error gap by 67%
    in Chicago data (Zheng et al., 2023; W4385154203), but no study checks whether this changes service.
  - Evidence that algorithmic management relates to fatigue, burnout and risk is cross-sectional and
    self-reported (labor P6).
  - Wheelchair-accessible supply remains far below standard service (labor P8).
- **Why it is big.** Equity and worker-health obligations are being written into regulation, but without
  causal evidence. It links labor P3, P6, P8; operations P5; urban P7.
- **Size.** PhD thesis per mechanism.

---

## Where to start: tractable entry points

These are entry points that one researcher or a small group can tackle with public data and without
platform cooperation. Each one feeds a big problem above.

| Entry point | Feeds | Public data | Size |
|---|---|---|---|
| Re-test the cars-replaced and VMT predictions of shared-AV simulations against observed ride-hail trip data, and identify which assumptions drive the spread | 1, 6 | NYC TLC high-volume FHV trip records; Chicago TNP trip data | Thesis chapter |
| Open benchmark: fixed demand from public trip data, required simple baselines (greedy, batch matching), bounds and multi-stakeholder metrics | 1, 2 | Same | Thesis / community project |
| Synthetic-control evaluation of NYC's driver minimum-pay standard on trips, waits and driver utilisation | 3, 5 | NYC TLC aggregate reports and trip records | Paper / thesis chapter |
| Estimate city-scale matching functions and wild-goose-chase episodes from pickup-time and trip-volume data during demand spikes | 2 | NYC / Chicago trip records | Paper |
| Decision-focused demand forecasting: train forecasts on downstream dispatch cost, and report error parity across neighbourhoods | 2, 9 | Chicago TNP (has census-tract fields) | Paper |
| Multi-city test of why transit substitution versus complementarity differs, with a pre-specified set of explanations | 4 | NTD ridership plus city TNC data | Thesis |
| Equilibrium model of mixed AV and human supply with endogenous driver exit, calibrated to public data | 6 | Trip records plus published AV operating parameters | Thesis |

Data availability should be confirmed before committing to a project. Dataset fields and coverage change
over time.

---

## How this was produced

- **Corpus.** 868 unique works harvested from OpenAlex in December 2026 across 18 themes. Each theme
  includes the most-cited works of all years and the most-cited works since 2023
  (`scripts/harvest_openalex.py`, `data/corpus/`).
- **Synthesis.** Each of five clusters was screened and synthesised separately (`docs/landscape/`). Works
  outside the corpus were added only after their existence was confirmed in OpenAlex.
- **Citation check.** Every OpenAlex id cited in `docs/` is checked by `scripts/verify_citations.py`:
  corpus ids directly, other ids against the OpenAlex API, and reference-list titles against OpenAlex
  titles.
- **Limitations.**
  - The corpus is driven by citation counts and keywords. It under-represents very recent work, non-English
    work and work without an abstract in OpenAlex. Many Transportation Research papers had no abstract and
    are cited by title only where flagged.
  - Some figures rest on secondary summaries; those are flagged in the cluster files.
  - This is a narrative/integrative review, not a systematic review. It does not claim complete coverage.
