# Strategic drivers and riders: what the evidence shows

Deep dive on open problem 2 ("Designing algorithms for strategic, adaptive people"), evidence side.
The question here is what has been measured about how drivers and riders in ride-hailing actually behave
strategically, and how large the effects are, so that algorithm designers know which behaviours they have
to model and which parameters to calibrate. The companion files cover models and algorithms.

## 1. Scope and counts screened

- **Corpora.** The deep-dive corpus (`data/deep_dives/strategic_agents/corpus/`, 10 themes) holds 422
  unique works. From the main corpus I added nine themes most likely to hold behavioural evidence:
  `driver_labor`, `pricing_surge`, `market_equilibrium_economics`, `competition_platforms`,
  `travel_behavior_adoption`, `pooling_ridesharing`, `repositioning_rebalancing`, `matching_dispatch` and
  `regulation_policy`. They add 401 unique works. **Total screened: 823 unique works** (title, year,
  venue, citations, and abstract where present).
- **Screening.** About 110 abstracts were read in full. Most of the corpus is models, algorithms or
  simulations that *assume* a behaviour and do not measure it. Those were excluded from the evidence base
  unless they report an estimate from data. There was also noise: air-traffic management, drone acceptance,
  French military history, food-outlet health, 5G edge computing and blockchain papers. **About 45 corpus
  works report behavioural evidence on ride-hailing or taxi drivers and riders.** About 15 of them
  have a credible identification strategy (field experiment, natural experiment, instrument, regression
  discontinuity, or a structural model fitted to platform data).
- **Outside the corpus.** I cited 15 further works because they are the standard empirical references
  (for example, the Uber surge-heatmap outage study and the NYC cab-driver labour-supply papers). Each was
  confirmed in OpenAlex. Claims rest on the OpenAlex abstract, with two exceptions. For Lu, Frazier &
  Kislev (2018) and Ge et al. (2020) OpenAlex has no abstract, so I retrieved the abstract from the
  Semantic Scholar record for the same DOI. Möhlmann & Zalmanson (2017) is cited from its title only.
- **Data-field claims.** Field lists for the NYC TLC High-Volume FHV trip records come from the TLC data
  dictionary (version dated 18 March 2025). Field lists for the three Chicago Transportation Network
  Providers datasets (Trips 2018–2022, Drivers, Vehicles) come from the City of Chicago open-data
  catalogue metadata. Both were retrieved for this review.
- **Conventions.** Magnitudes are quoted only when the abstract (or retrieved text) states them. Anything
  I derived is marked [inferred]. Works with no available abstract are marked (title only), and the review
  claims nothing beyond their title.

## 2. What is known, by behaviour

### 2.1 Labour supply: surge, incentives, pay changes

- **Sign and size of the wage elasticity are contested, and the answer depends on the setting.**
  - In a randomised experiment, Boston Uber drivers were offered fee-free "virtual medallion" leases. Their
    response implies an intertemporal substitution elasticity of about 1.2, and higher for drivers who
    took up the leases (Angrist et al., 2021; W3175370650).
  - Platform data from a major Chinese ridesharing platform, with uneven driving restrictions as the
    instrument, give a *negative* daily-hours elasticity: −0.931% hours per 1% hourly wage. This is
    consistent with daily income targeting. In the same study, taxi drivers have positive elasticity
    (He et al., 2022; W3108844372).
  - Sun et al. (2026; W7140329703) fit an extensive- and intensive-margin model to operational data. Most
    drivers have positive working-hour elasticity, but "a smaller but non-negligible group" has negative
    elasticity. Higher income rates always raise participation.
  - Allon et al. (2023; W4322775743) use a large data set from a partner platform. Financial incentives
    raise both the decision to work and its duration. Drivers also show income targeting (working less
    once they reach a goal) and inertia (working more after working longer). Ignoring these behavioural
    factors leads to understaffing of 10–17% below optimal capacity. Incentive design that uses them raises
    capacity by 22% at no extra cost, or keeps capacity at 30% lower cost. Both figures come from numerical
    experiments on the estimated model.
  - In the taxi literature the debate is older. Camerer et al. (1997; W2170411204) find elasticities near −1
    for inexperienced NYC drivers. Farber (2015; W2138313261), using all NYC taxi trips from 2009–2013,
    finds generally positive elasticities with large heterogeneity. Thakral & Tô (2021; W3186404411)
    reconcile the two: drivers stop in response to *recent* accumulated income, toward a reference point
    that adjusts with a lag.
- **Short-run supply responds to demand shocks faster on platforms than in taxis.**
  - When it rains in NYC, Uber rides per hour rise about 22% (Lyft 19%), against 5% for taxis. The authors
    attribute this to surge-induced supply (Brodeur & Nield, 2018; W2808920086). The design is
    observational with weather as a demand shock. That the gap comes from supply is their interpretation.
  - After urban anomalies, the ridesharing platform outperforms NYC taxis in fulfilled trips. The authors
    attribute this to "technology-enabled supply elasticity" (difference-in-differences; Zhang, Li & Qian,
    2023; W4362560982).
  - A regression discontinuity in NYC yellow-cab data shows a rush-hour surcharge paid to drivers
    immediately raises trip volume at the threshold. A passenger-only congestion surcharge does not (Kim &
    Kim, 2026; W7197014710).
- **Re-equilibration.** After Uber-initiated fare increases, hourly earnings first rise. Drivers then add
  hours and utilisation falls. Hourly earnings return to about their previous level in roughly two months
  (Hall, Horton & Knoepfle, 2023; W4322488088). For algorithm evaluation this may be the single most
  important result: earnings gains that a pricing or pay change shows in a short test are competed away.
- **Pay rules and transparency.** Lyft's February 2024 policy guaranteed drivers a minimum share of rider
  payments and showed more per-ride earnings detail. In staggered difference-in-differences with a border
  strategy (47 million rides), it raised driver hours, utilisation and completed trips, with larger effects
  for lower-earning drivers. The authors "find evidence that greater transparency may induce strategic
  driver behavior" (Li, Liu & Sundararajan, 2026; W7128490202). This is a preprint, and the abstract gives
  no effect sizes.
- **Non-monetary incentives.** At a Chinese ride-sharing platform, a field experiment with team contests
  raised hours and revenue by 12% during the contest. Half of the effect remained two weeks later (Ai et
  al., 2023; W4318993837).
- **Why drivers join.** Drivers value flexibility. Uber drivers earn more than twice the surplus they would
  get in less flexible arrangements (Chen et al., 2018; W2986226477; also Hall & Krueger, 2017; W1912171728).
  Taking flexibility away is therefore costly, which limits how much an algorithm can rely on scheduling
  commitments [inferred].
- **Welfare split of surge.** Castillo's (2025; W4414151078) structural model, fitted to Uber data, finds
  that surge raises total welfare by 2.15% of gross revenue relative to uniform pricing. Riders gain 3.57%.
  Drivers lose 0.98% and the platform 0.50%, and long-hours drivers lose most. Ming et al. (2025;
  W4412708674) estimate customer and driver price elasticities on Didi data and find that surge outside
  peak hours hurts customers and the platform. The elasticity values are not in the abstract.
- **Threshold incentives ("quests").** Liu et al. (2023; W4386718352) is in the corpus (title only). I
  found no peer-reviewed causal estimate of how drivers respond to quest or streak thresholds, such as
  bunching just above the threshold. This is a gap (Section 5).

### 2.2 Spatial behaviour: surge chasing, repositioning, recommendations, airports

- **Drivers move toward visible surge.** An outage in the surge-heatmap system hit some of Uber's drivers
  in 10 cities. Difference-in-differences estimates show that seeing the heatmap "explains 10%–60% of
  Uber drivers' self-positioning decisions", draws drivers toward higher-surge areas, and raises revenue
  on surged trips by up to 70% (Lu, Frazier & Kislev, 2018; W3124552145; abstract via Semantic Scholar).
- **A weaker scraped signal.** Chen, Mislove & Wilson (2015; W2043167816) emulated 43 app clients in San
  Francisco and Manhattan for four weeks. In a later summary the authors say that surge's "incentive model
  may not be effective at changing driver behavior" (Chen & Wilson, 2017; W2593057918). Scraped data see
  only nearby cars, so the two findings need not conflict [inferred].
- **Following recommendations.** In a stated-choice experiment with 576 US drivers, surge "significantly
  stimulates" movement toward surge areas. Distance to the surge or high-demand area makes drivers less
  likely to follow platform repositioning recommendations, and strategies differ across driver groups
  (Ashkrof et al., 2023; W4360850961). No revealed-preference compliance rate for recommendations is
  published in the corpus. Jiao et al. (2021; W3184771397, title only) report a real-world repositioning
  deployment at Didi.
- **Gaming the route during surge.** Matched Uber and NYC taxi trips show that taxi drivers drive 8%
  longer on metered airport routes, and longer still with non-local passengers. Uber drivers also take
  longer routes on airport trips during surge, so "tech-enabled market designs may not be binding" there
  (Liu, Brynjolfsson & Dowlatabadi, 2021; W2890010334).
- **Airports.** Wells, Attoh & Cullen (2020; W3048720049) studied drivers in a Washington, D.C. airport
  waiting lot for three years. The lot ended drivers' isolation, and drivers there exercised collective
  agency "by re-working Uber's dynamic pricing system". The study is qualitative and gives no frequency or
  size (see 2.4).
- **Search skill and local knowledge.** NYC taxi drivers improve with experience, especially in difficult
  situations, and benefit from neighbourhood-specific experience in how they search (Haggag, McManus &
  Paci, 2016; W3123062058). Buchholz (2021; W3204932649) estimates a dynamic spatial search model on NYC
  taxis: about 53,000 more customers a day fail to find a cab because of search frictions.

### 2.3 Trip acceptance and cherry-picking

- **Determinants (stated preference).** In a choice experiment with US and Dutch drivers, pickup time
  lowers acceptance. Surge income and a hypothetical guaranteed tip are valued "noticeably higher than
  trip fare". Part-time drivers, new drivers and midweek drivers accept more (Ashkrof et al., 2022;
  W3184330397). Dutch focus groups name acceptance, relocation, shift and work area as drivers' main
  decisions (Ashkrof et al., 2020; W3039177560).
- **Determinants (platform data, structural).** Fatemi Pour et al. (2023; W4315796583) fit a dynamic
  accept/reject model to Tapsi (Iran) data. Outside options mostly explain low acceptance. Hiding trip
  information raises acceptance by only 1.81 percentage points (4.5 points without outside options). A
  10-minute rejection penalty raises it by 0.07 points.
- **Non-response is common.** Data from a Chinese hailing platform show about 40% of requests to taxi
  drivers got no response. Drivers respond more to requests with subsidies, to longer trips, and to
  requests where local demand is lower or supply is higher (Xu et al., 2018; W2806812693).
- **Discrimination as cherry-picking.** In a randomised audit (about 1,000 rides in Boston), Uber drivers,
  who saw the name only after accepting, cancelled twice as often for African American-sounding names. On
  Lyft, where drivers saw the name before accepting, there was no effect on cancellations. Wait times for
  Uber riders were not measurably longer (Ge et al., 2020; W3042107202; abstract via Semantic Scholar).
  - A follow-up randomised trial in the Uber app found that enlarging the rider-rating font removed the
    racial gap in cancellations. Showing the name up front changed little (Knittel et al., 2024;
    W4404472219).
  - In a Chicago simulation calibrated to these audit gaps, more than 3% of drivers would need to
    discriminate. Fast rematching cuts the resulting wait disparity to under one minute (Cobb et al., 2024;
    W4402976326).
- **Destination disclosure.** Wang, Wu & Zhu (2019; W2975866074) study how hailing technology *with
  destination information* changed taxi driving behaviour and productivity. The available abstract gives
  only the question. Zhao & Chen (2019; W2963821361; title only) model ex-ante versus ex-post destination
  disclosure. I found no causal estimate of how disclosing the destination changes ride-hailing acceptance
  rates or wait times. Disclosure has also been changed on platforms (Section 5).
- **Price structure and incentive compatibility.** Garg & Nazerzadeh (2020; W3041136447) show that
  multiplicative surge is not incentive compatible when trips differ in length. Data from a marketplace show
  additive surge is "more incentive compatible in practice". In other words, drivers' accept/decline
  incentives depend on trip length under multiplicative surge.
- **System consequences.** Ashkrof et al. (2025; W4406063977) feed the estimated acceptance model into an
  Amsterdam agent-based simulation. Acceptance decisions have "far-reaching consequences" for wait times,
  revenue and profit, and move the system toward higher income inequality as it becomes oversupplied. This
  is simulation built on stated-preference estimates.
- **Rating pressure.** Interviews describe drivers adjusting service behaviour to protect ratings (Chan,
  2019; W2934672656; Cameron, 2021; W4200308618). On a large platform, surge makes a low rating or
  complaint 1.13 times more likely, and these surge-induced complaints offset about 23% of the driver's gain
  from the surged fare (Xu, Wei & Zhu, 2024; W4404481597). This may weaken drivers' incentive to serve
  surge areas [inferred].

### 2.4 Collusion and manipulation: theory versus observation

- **Theory.** Tripathy, Bai & Heese (2022; W4220935623) model drivers who deactivate together to trigger
  surge. Collusion is most likely when riders are moderately sensitive to waiting. A freeze period after
  deactivation can remove the incentive at no direct cost. The abstract says the behaviour "has been
  observed" but gives no data. Hu et al. (2021; W3127588010) model riders and drivers responding
  strategically over time.
- **Observed, qualitative.** Collective action at a D.C. airport lot was reported as re-working the surge
  system (Wells et al., 2020; W3048720049). Möhlmann & Zalmanson (2017; W2769868835) is cited from its title
  only. Drivers share resistance strategies and justifications for not following rules on online forums
  (McDaid & Free, 2025; W4408658010). Uber's 2018 gamified app was met by drivers' own "work games",
  including oppositional play (Vasudevan & Chan, 2022; W4223531856). Chen (2017; W2752144688) documents
  Chinese taxi drivers who "adapt to, manipulate and fight against" Didi, from strikes to "algorithmic
  activism", using a national survey. Indonesian drivers are reported to cheat to reach bonus targets
  (Hidajat et al., 2020; W3136084275, qualitative).
- **GPS spoofing and fake trips.** I found only a legal analysis of driver GPS spoofing on Gojek and Grab
  in Indonesia, with no prevalence data (Salvia et al., 2024; W4402440863). There are also detection-method
  papers for taxi fraud, illegal driver substitution and anomalous drivers (Sun et al., 2026; W7234416234,
  title only; Pang et al., 2024; W4403534224; Liu et al., 2024; W4390598034, title only). These report
  classifier accuracy, not how common the behaviour is.
- **Quantified moral hazard.** The only manipulation-type behaviour measured with good identification is
  long routing on airport trips (Liu et al., 2021; W2890010334).
- **Bottom line.** Coordinated log-offs are documented as occurring. Their frequency, duration and price
  effect have not been measured in any work found.

### 2.5 Multi-homing

- **Drivers.** Lyft restricted drivers' access in NYC. Trips fell on Lyft and also on Uber, in both
  restricted and unrestricted hours, because multi-homing drivers lost economies of scope and left both
  platforms. A later Uber restriction raised Lyft trips (Chung, Zhou & Ethiraj, 2023; W4321615388).
  Data from several platforms in Hangzhou link switching to income, bonus income such as long-distance
  price rises, dispatch gaps and waiting time (Yu et al., 2021; W3158866381; abstract via Semantic Scholar;
  a hidden-Markov follow-up is Yu et al., 2023; W4317830991, title only). Market entry by competing
  platforms in China raised new-car sales of brands that drivers buy, which the authors attribute to driver
  subsidies (Guo, Li & Zeng, 2019; W2980126171).
- **Market-level cost.** In a spatial model estimated on NYC data from two platforms, fragmentation and
  market power cost $176 million a year in welfare and waste 21% of driver-generated traffic (Rosaia, 2025;
  W7105856384).
- **Riders.** Jiang et al. (2018; W2788238688) compare supply, price and wait across Uber, Lyft and taxis in
  San Francisco and NYC using scraped data. I found no estimate of how often riders compare prices across
  apps or how much that disciplines prices.

### 2.6 Rider strategic behaviour

- **Price sensitivity.**
  - Cohen et al. (2016; W2518792172) use Uber's surge thresholds as a regression discontinuity (about 50
    million observations in four US cities) to estimate demand elasticities at several points. They find
    about $1.60 of consumer surplus per dollar spent. The elasticity values are not in the abstract.
  - In Uber Japan price experiments in Nagoya and Kyoto, average elasticity is about −0.1 to −0.2
    (Sriwongphanawes & Fukuda, 2024; W4390474489).
  - In Prague, where drivers bid on trips and riders choose among offers, Buchholz et al. (2025; W4392891131)
    estimate heterogeneous values of time. Personalised pricing would cut consumer surplus by 2.5% and raise
    total surplus by 5.2%.
- **Waiting out surge.** Hu et al. (2021; W3127588010) show in theory that a short, sharp surge makes
  high-value riders wait it out. A theory-and-experiment study argues that riders who walk out of surge
  zones spread demand to neighbouring zones (Mulay et al., 2024; W4403443415). I found no empirical estimate of how often riders
  wait out surge or relocate.
- **Cancellations.** Two months of hourly Didi Express data from Shanghai show that cancelled orders have
  longer ride and pickup distances. Cancellation rates are *negatively* correlated with waiting time, which
  the authors explain by riders cancelling when cruising taxis are easier to find off-peak (Wang et al.,
  2019; W2949714897; abstract via Semantic Scholar). This makes the taxi or street-hail outside option part
  of rider behaviour.
- **Pooled versus solo.**
  - Most riders chose exclusive rides. Pre-pandemic pooling levels did not stop ride-hail from at least
    doubling VMT compared with riders' previous modes (Schaller, 2021; W3120008363).
  - In stated-preference work, fewer than a third of Dutch respondents strongly oppose sharing
    (Alonso-González et al., 2020; W3024025916). In-vehicle value of time for pooled services is
    €7.88–10.80/h, and the reliability ratio is about 0.5 (Alonso-González et al., 2020; W3013696656).
  - US surveys find that possible negative social interactions deter pooling, and some riders hold
    prejudice toward co-riders (Morales Sarriera et al., 2017; W2752400975; N=997). Service experience,
    time and cost, and environment predict willingness to pool (Su et al., 2024; W4390586873; N=5,385).
  - Using Uber data, jointly optimising dynamic pricing with "dynamic waiting" (rider waiting and walking
    before dispatch) increases utilisation and throughput (Yan et al., 2019; W2909452395).
- **Complaints as a rider response to price.** Riders direct surge-induced complaints at drivers. Capping
  surge reduced this and raised usage (Xu, Wei & Zhu, 2024; W4404481597).

### 2.7 Learning and adaptation

- **Experience.**
  - Inexperienced taxi drivers show the most negative elasticities (Camerer et al., 1997; W2170411204).
  - Platform drivers have negative elasticity while taxi drivers have positive elasticity, which the authors
    read as learning from repeated opportunities (He et al., 2022; W3108844372).
  - The 7% gender earnings gap among more than a million US Uber drivers is fully explained by experience
    (learning by doing), where drivers choose to work, and driving speed (Cook et al., 2020; W3122871745).
  - NYC taxi drivers improve with neighbourhood-specific experience (Haggag et al., 2016; W3123062058).
  - Inverse reinforcement learning on taxi drivers separates self-improving drivers, whose habit preferences
    keep changing, from experienced drivers with stable preferences (Pan et al., 2020; W3013077068).
  - Beginning drivers accept more rides (Ashkrof et al., 2022; W3184330397).
- **Response to platform changes.**
  - Market-level re-equilibration takes about two months after a fare change (Hall et al., 2023;
    W4322488088).
  - Team-contest effects halve within two weeks (Ai et al., 2023; W4318993837).
  - Reference points adapt with a lag (Thakral & Tô, 2021; W3186404411).
  - Transparency changes may induce strategic behaviour (Li et al., 2026; W7128490202).
  - Drivers respond to app redesigns with new work games (Vasudevan & Chan, 2022; W4223531856) and make
    sense of opaque algorithms through multistep "algorithm sensemaking" (Möhlmann et al., 2023;
    W4313589447).
- **Strategisation corrupts data.** Cen, Ilyas & Mądry (2023; W4390528006) cite Uber drivers changing how
  they accept and cancel rides after algorithm changes. They model this as a repeated game and show that
  user strategisation can help the platform in the short run but corrupts its data and its ability to
  estimate counterfactuals. Their Uber example is cited from other sources, not measured by them.

## 3. Evidence table

Strength of identification: **strong** = randomised experiment, natural experiment, instrument or
regression discontinuity on revealed behaviour; **moderate** = structural or panel model fitted to platform
or trip data without clean exogenous variation, or a strong design with limited external validity;
**weak** = stated preference, qualitative, descriptive, or simulation calibrated to stated preferences.

| Behaviour | Key studies | Data type | Setting | Magnitude | Strength |
|---|---|---|---|---|---|
| Intertemporal labour-supply response to pay | Angrist et al., 2021; W3175370650 | Field experiment + platform data | Boston, Uber | Elasticity ≈ 1.2 | Strong |
| Daily hours vs hourly wage (income targeting) | He et al., 2022; W3108844372 | Platform data, IV (driving restrictions) | China | −0.931 (platform drivers); positive for taxis | Strong |
| Income targeting + inertia + incentive response | Allon et al., 2023; W4322775743 | Platform data, econometric with selection | Undisclosed ride-hailing platform | Ignoring behaviour → 10–17% understaffing; optimised incentives +22% capacity | Moderate |
| Heterogeneous extensive/intensive margins | Sun et al., 2026; W7140329703 | Operational data, structural | Not stated in abstract | Most positive, a minority negative elasticity | Moderate |
| Taxi reference dependence | Camerer et al., 1997; W2170411204; Farber, 2015; W2138313261; Thakral & Tô, 2021; W3186404411 | Taxi trip sheets / full trip records | NYC | ≈ −1 for inexperienced (1997); generally positive (2015); lagged adaptive reference point (2021) | Moderate |
| Market re-equilibration after fare increase | Hall et al., 2023; W4322488088 | Platform data, fare changes | US, Uber | Hourly earnings back to prior level in ≈ 2 months | Strong |
| Supply response to demand shock | Brodeur & Nield, 2018; W2808920086; Zhang et al., 2023; W4362560982 | Public trip records | NYC | Rain: Uber +22%, Lyft +19%, taxi +5% rides/hour | Moderate |
| Driver-paid surcharge vs passenger surcharge | Kim & Kim, 2026; W7197014710 | Public trip records, RD in time | NYC yellow cabs | Immediate rise in trips at rush-hour surcharge (size not in abstract) | Strong |
| Earnings guarantee + transparency | Li et al., 2026; W7128490202 | Platform trips (47M), staggered DiD + border | US, Lyft | Higher hours, utilisation, trips (sizes not in abstract) | Strong (preprint) |
| Team contests | Ai et al., 2023; W4318993837 | Field experiment | China, ride-sharing platform | +12% revenue; half persists 2 weeks | Strong |
| Surge chasing (heatmap visibility) | Lu et al., 2018; W3124552145 | Natural experiment (outage), platform data | 10 cities, Uber | Explains 10–60% of self-positioning; up to +70% surged-trip revenue | Strong |
| Weak supply response to surge | Chen et al., 2015; W2043167816; Chen & Wilson, 2017; W2593057918 | Scraped app data | San Francisco, Manhattan | Qualitative: surge "may not be effective" | Weak |
| Following repositioning recommendations | Ashkrof et al., 2023; W4360850961 | Stated choice (N=576) | US | Surge attracts; distance reduces compliance | Weak |
| Route padding (moral hazard) | Liu et al., 2021; W2890010334 | Matched trip data | NYC | Taxis +8% distance on metered airport routes; Uber long routing at airports under surge | Strong |
| Airport collective action | Wells et al., 2020; W3048720049 | Ethnography (3 years) | Washington D.C. | Not quantified | Weak |
| Acceptance determinants | Ashkrof et al., 2022; W3184330397 | Stated choice | US, Netherlands | Pickup time negative; surge and tip valued above fare | Weak |
| Acceptance and outside options | Fatemi Pour et al., 2023; W4315796583 | Platform data, dynamic structural | Iran, Tapsi | Hiding info +1.81 pp; 10-min penalty +0.07 pp | Moderate |
| Non-response to requests | Xu et al., 2018; W2806812693 | Platform data, regression | China, taxi hailing | ≈ 40% of requests unanswered; longer trips and subsidies raise response | Moderate |
| Discriminatory cancellation | Ge et al., 2020; W3042107202; Knittel et al., 2024; W4404472219 | Audit RCT; in-app RCT | Boston; US Uber | Cancellation 2× for African American-sounding names; larger rating font removes gap | Strong |
| Surge structure and IC of acceptance | Garg & Nazerzadeh, 2020; W3041136447 | Model + platform data | Uber | Additive surge more IC than multiplicative (no number in abstract) | Moderate |
| Coordinated log-off to trigger surge | Tripathy et al., 2022; W4220935623; Wells et al., 2020 | Theory; qualitative | — ; D.C. | Prevalence unknown | Weak |
| GPS spoofing / fake trips | Salvia et al., 2024; W4402440863; Hidajat et al., 2020; W3136084275 | Legal analysis; qualitative | Indonesia | Prevalence unknown | Weak |
| Driver multi-homing and access restriction | Chung et al., 2023; W4321615388 | Public trip records, DiD | NYC | Lyft restriction cut trips on both Lyft and Uber (sizes not in abstract) | Moderate |
| Driver platform switching | Yu et al., 2021; W3158866381 | Multi-platform operational data, MNL | Hangzhou | Income, bonus, dispatch gap, wait time significant | Moderate |
| Cost of fragmentation | Rosaia, 2025; W7105856384 | Structural, two-platform data | NYC | $176M/yr welfare loss; 21% of driver traffic wasted | Moderate |
| Rider price elasticity | Sriwongphanawes & Fukuda, 2024; W4390474489; Cohen et al., 2016; W2518792172 | Platform experiments; RD on surge | Nagoya, Kyoto; 4 US cities | −0.1 to −0.2 (Japan); $1.60 surplus per $1 (US) | Strong |
| Rider value of time heterogeneity | Buchholz et al., 2025; W4392891131 | Auction platform panel | Prague | Personalised pricing −2.5% consumer surplus, +5.2% total | Strong |
| Rider cancellation | Wang et al., 2019; W2949714897 | Platform data (hourly aggregates) | Shanghai, Didi | Cancelled orders have longer pickup distance; cancellation falls as wait rises at peak (taxi option) | Moderate |
| Rider waiting out surge / walking out of zone | Hu et al., 2021; W3127588010; Mulay et al., 2024; W4403443415 | Theory; theory + experiments | — | No empirical magnitude | Weak |
| Pooled vs solo choice | Schaller, 2021; W3120008363; Alonso-González et al., 2020; W3024025916, W3013696656 | Platform-reported aggregates; stated preference | US cities; Netherlands | Most choose solo; < 1/3 strongly against sharing; pooled in-vehicle VOT €7.88–10.80/h | Moderate / weak |
| Misdirected rider complaints under surge | Xu et al., 2024; W4404481597 | Platform data + policy change | Large ride-sharing platform | Complaint 1.13× more likely; offsets 23% of surge gain | Moderate |
| Learning by doing | Haggag et al., 2016; W3123062058; Cook et al., 2020; W3122871745 | Taxi trip records; Uber admin data | NYC; US | Experience explains part of the 7% gender gap; neighbourhood-specific learning | Moderate |
| Strategisation corrupting data | Cen et al., 2023; W4390528006 | Theory | — | No measurement | Weak |

## 4. Implications for algorithm design

### 4.1 Behaviours large enough to break claimed gains

1. **Labour-supply re-equilibration.** Fare and pay changes are competed away in hourly earnings within
   about two months (Hall et al., 2023). Any algorithm that claims higher driver hourly income while
   holding supply fixed, or that is validated by a short A/B test, overstates its long-run effect on
   earnings. The gain shows up instead as more hours, lower utilisation and shorter rider waits.
   Simulators need an entry and hours module with a time scale of weeks to months.
2. **Behavioural labour supply.** Allon et al. (2023) show that a model without income targeting and
   inertia understaffs by 10–17%. Elasticity estimates range from about −0.9 (He et al., 2022) to
   about +1.2 (Angrist et al., 2021), and within-population heterogeneity is documented (Sun et al., 2026;
   Farber, 2015). An incentive or pricing algorithm calibrated to one elasticity can go the wrong way for a
   sizable group of drivers.
3. **Discretionary repositioning.** Surge visibility explains 10–60% of positioning (Lu et al., 2018).
   Repositioning algorithms that assume a compliant fleet, as most do in the corpus, therefore overstate
   control. Drivers already respond to prices, so part of what a repositioning algorithm "adds" would have
   happened anyway, and part will be undone by drivers chasing surge elsewhere [inferred].
4. **Acceptance with outside options.** Penalties and hiding information barely change acceptance when
   drivers have outside options (Fatemi Pour et al., 2023). Matching algorithms that treat acceptance as
   certain, or as fixable by penalties, misstate match rates. Acceptance also interacts with the surge
   design (Garg & Nazerzadeh, 2020) and with rider identity (Ge et al., 2020).
5. **Multi-homing.** Supply on one platform depends on the other platform's rules (Chung et al., 2023).
   Single-platform equilibrium models miss spillovers of 21%-of-traffic size (Rosaia, 2025).
6. **Endogenous training data.** Drivers adapt to algorithm changes (Cen et al., 2023; Li et al., 2026;
   Vasudevan & Chan, 2022), so policies learned from logged data under one algorithm are evaluated off
   their own distribution. This matters most for reinforcement-learning dispatch and pricing [inferred].

Behaviours that are plausible but **not shown to be large**:
- Coordinated log-offs: no prevalence data.
- Riders waiting out surge: no empirical estimate.
- GPS spoofing: no prevalence data.
- Short-run rider price response: elasticities of −0.1 to −0.2 in Japan suggest it is small at
  trip-request time, though this need not carry over to other markets.

Algorithms should be *robust* to these behaviours rather than calibrated to them until measurements exist.

### 4.2 Model forms the evidence supports, and parameters to calibrate

| Model component | Supported form | Parameters to calibrate | Published values / ranges |
|---|---|---|---|
| Driver participation (extensive margin) | Threshold or logit in expected hourly income vs reservation wage, heterogeneous reservation wages varying over time (Chen et al., 2018; Sun et al., 2026) | Reservation-wage distribution; participation cost | Uber drivers' surplus > 2× less-flexible arrangements (Chen et al., 2018) |
| Hours (intensive margin) | Neoclassical elasticity *plus* reference-dependent stopping with an adaptive, lagged daily target and inertia (Allon et al., 2023; Thakral & Tô, 2021; He et al., 2022) | Elasticity by driver type; target level; reference-point adjustment lag; inertia | Elasticity −0.93 (China daily) to +1.2 (Boston intertemporal); share of negative-elasticity drivers "non-negligible" (Sun et al., 2026) |
| Market adjustment | Free entry / hours adjustment that drives utilisation until hourly earnings return to the outside option (Hall et al., 2023) | Adjustment speed | ≈ 2 months to return to prior hourly earnings |
| Spatial repositioning | Logit or mean-field equilibrium over zones, with price, travel cost and congestion (Besbes et al., 2020; W3123031201 as the model form), plus a share of drivers who use the price signal | Share of drivers who respond to visible prices; distance decay; recommendation compliance | Heatmap explains 10–60% of positioning (Lu et al., 2018); compliance falls with distance (Ashkrof et al., 2023, stated) |
| Trip acceptance | Binary logit in pickup time, fare, surge, tip (and destination where shown), embedded in a dynamic option-value model with outside options (Ashkrof et al., 2022; Fatemi Pour et al., 2023; Gao et al., 2022; W4289913123) | Coefficients on pickup time and fare; value of waiting for the next offer; outside-option value | ≈ 40% non-response (China taxis, 2018); hiding info +1.81 pp; penalty +0.07 pp (Iran) |
| Discriminatory decline | Small share of discriminating drivers plus rematching (Cobb et al., 2024) | Share of drivers who discriminate | > 3% needed to reproduce 2× cancellation gap (Chicago simulation) |
| Rider demand | Mixed logit in price and wait with heterogeneous value of time (Sriwongphanawes & Fukuda, 2024; Buchholz et al., 2025) | Price elasticity; value-of-time distribution | −0.1 to −0.2 (Japan); pooled in-vehicle VOT €7.88–10.80/h (NL, stated) |
| Rider cancellation | Hazard rising with pickup distance and with the availability of an outside option (taxi) (Wang et al., 2019) | Cancellation rate vs pickup distance and outside-option arrival rate | Not reported in abstract |
| Pool choice | Logit with fare discount, detour, and a separate disutility of sharing (Alonso-González et al., 2020) | Sharing disutility by segment | < 1/3 strongly against sharing (NL, stated) |
| Adaptation | Learning by doing (experience-dependent parameters); belief updating on recommendation outcomes (proposed by Brar et al., 2026; W7148477186, not estimated) | Learning rates; belief-update speed | Effects halve in about 2 weeks (Ai et al., 2023), market about 2 months (Hall et al., 2023) |

## 5. Gaps

### 5.1 Behaviours that matter for algorithms but are unmeasured

1. **Recommendation compliance in revealed behaviour.** How often drivers follow repositioning prompts, and
   how compliance decays with distance and with a history of bad outcomes. Only stated-preference evidence
   exists.
2. **Response to destination disclosure and upfront pay.** Platforms have changed what drivers see before
   accepting. I found no published causal estimate of how acceptance, cherry-picking by destination and
   rider waits changed.
3. **Response to quests and acceptance-rate thresholds.** Bunching around incentive thresholds, and
   strategic declining once a threshold is safe, are unmeasured.
4. **Coordinated log-offs.** Frequency, size, locations (airports, events) and price effect.
5. **GPS spoofing and fake trips.** Prevalence and the payoff to fraud.
6. **Rider intertemporal and spatial substitution.** Waiting out surge, walking out of surge zones, and
   checking several apps.
7. **Re-equilibration outside the US.** Only one study measures market-level re-equilibration. Outside the
   US and China, almost nothing is measured.
8. **Long-run learning about algorithms.** How fast drivers learn a new dispatch or pricing rule, and
   whether learned strategies spread through forums. Forums are documented qualitatively (McDaid & Free,
   2025) but not measured.

### 5.2 What public data can and cannot do

**NYC TLC High-Volume FHV trip records** (trip level, Uber/Lyft/Via/Juno).
- Fields: base and license, `request_datetime`, `on_scene_datetime` (wheelchair-accessible trips only),
  pickup and dropoff times, pickup and dropoff taxi zone, `trip_miles`, `trip_time`, `base_passenger_fare`,
  fees, `tips`, `driver_pay`, `shared_request_flag`, `shared_match_flag`, `wav_request_flag` /
  `wav_match_flag`.
- Lacks: driver or vehicle ID; rider ID; idle or cruising trajectories; offers sent, declined or
  cancelled; unfulfilled requests; an explicit surge multiplier; app-open sessions. Location is coarse
  (taxi zone).
- Feasible:
  - Request-to-pickup wait by zone and hour, and its response to demand shocks, as a supply-response proxy
    in the style of Brodeur & Nield.
  - Fare and driver pay per mile as an implicit surge proxy, to study spatial supply response in the next
    interval [inferred].
  - Pooling request and match rates against the fare discount, using the shared flags.
  - Policy discontinuities such as surcharges or pay rules (as Chung et al. and Kim & Kim did).
  - The take rate, `driver_pay` against `base_passenger_fare`, around algorithm changes.
- Not feasible: hours, acceptance, repositioning, multi-homing at driver level, rider waiting-out.

**Chicago Transportation Network Providers data** (City of Chicago open data).
- **Trips 2018–2022.** Fields: trip start and end timestamps, seconds, miles, pickup and dropoff census
  tract and community area, fare, tip, additional charges, total, `Shared Trip Authorized`,
  `Trips Pooled`. Per the city's documentation, timestamps are rounded to 15 minutes, fares to $2.50 and
  tips to $1, and tracts are suppressed in some cases; I did not re-verify this. The trips file has no
  request time, so wait times cannot be computed. It has no platform identifier, no driver ID and no
  driver pay.
- **Drivers.** Monthly fields `DRIVER_START_MONTH`, `NUMBER_OF_TRIPS`, `MULTIPLE_TNPS`, home ZIP, age
  and `EMPLOYMENT_CLASSIFICATION`.
- **Vehicles.** Monthly fields: make, model, year, `NUMBER_OF_TRIPS`, `MULTIPLE_TNPS`.
- Feasible:
  - Driver entry, exit and tenure cohorts. Monthly trip intensity by tenure gives the extensive margin and
    learning curves.
  - The share of multi-homing drivers and vehicles, and how it changes after policy changes. This is the
    only public driver-level multi-homing indicator I found.
  - Pooled request and pooling rates.
- Not feasible: within-day labour supply, acceptance, surge response.

**Cheap surveys and driver data donation.**
- **Offer screenshots or offer logs** donated by drivers (pay, pickup distance, trip distance,
  destination where shown, accept or decline) would let a revealed-preference acceptance logit be
  estimated, including the effect of destination disclosure, and be compared with Ashkrof et al.'s
  stated-preference estimates. Rao et al. (2025; W4410049758) show that drivers' online communities
  already discuss these "indicators" at scale.
- **Donated trip and GPS histories** (phone location exports plus earnings statements) would give hours,
  idle movement and recommendation compliance at driver level. This is the most direct route to measuring
  surge chasing outside platforms.
- **Short panel surveys around known platform changes** (pay-rule changes, app redesigns), combined with
  NYC or Chicago aggregates, can measure adaptation speed.
- **Rider-side diary or app-instrumented studies** (screenshots of quoted prices across apps, decisions to
  wait) are the only feasible route to measuring waiting out surge and price-shopping without a platform
  partner.
- **Coordinated log-offs** could be screened for in HVFHV data at airport zones. The test would be sharp
  rises in request-to-pickup time and fare per mile with no matching rise in completed requests [inferred].
  Without supply counts this cannot separate collusion from genuine shortage, so it needs driver-reported
  or donated data to validate.

## 6. References

Corpus works (OpenAlex IDs as in the corpus files):

- [W2806812693] Xu, K., Sun, L., Liu, J., Wang, H. (2018). An empirical investigation of taxi driver response behavior to ride-hailing requests: A spatio-temporal perspective. PLoS ONE. https://doi.org/10.1371/journal.pone.0198605
- [W2808920086] Brodeur, A., Nield, K. (2018). An empirical analysis of taxi, Lyft and Uber rides: Evidence from weather shocks in NYC. Journal of Economic Behavior & Organization. https://doi.org/10.1016/j.jebo.2018.06.004
- [W1912171728] Hall, J. V., Krueger, A. B. (2017). An analysis of the labor market for Uber's driver-partners in the United States. ILR Review. https://doi.org/10.1177/0019793917717222
- [W2986226477] Chen, M. K., Chevalier, J. A., Rossi, P. E., Oehlsen, E. (2018). The value of flexible work: Evidence from Uber drivers. Journal of Political Economy. https://doi.org/10.1086/702171
- [W3175370650] Angrist, J. D., Caldwell, S., Hall, J. V. (2021). Uber versus taxi: A driver's eye view. American Economic Journal: Applied Economics. https://doi.org/10.1257/app.20190655
- [W3108844372] He, S., Qiu, L., Cheng, X. (2022). Surge pricing and short-term wage elasticity of labor supply in real-time ridesharing markets. MIS Quarterly. https://doi.org/10.25300/misq/2021/16367
- [W4322775743] Allon, G., Cohen, M. C., Sinchaisri, W. P. (2023). The impact of behavioral and economic drivers on gig economy workers. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2023.1191
- [W7140329703] Sun, H., Wang, H., Wan, Z. (2026). Extensive and intensive margin labor supply on ride-sourcing platforms. Transportation Research Part C. https://doi.org/10.1016/j.trc.2026.105635
- [W4362560982] Zhang, Y., Li, B., Qian, S. (2023). Ridesharing and digital resilience for urban anomalies: Evidence from the New York City taxi market. Information Systems Research. https://doi.org/10.1287/isre.2023.1212
- [W7197014710] Kim, G., Kim, J.-H. (2026). Distinct surcharge effects in taxi markets: Evidence from New York City yellow cabs. Oxford Bulletin of Economics and Statistics. https://doi.org/10.1111/obes.70116
- [W7128490202] Li, R., Liu, X., Sundararajan, A. (2026). Platform design, earnings transparency and minimum wage policies: Evidence from a natural experiment on Lyft. arXiv. https://doi.org/10.48550/arxiv.2602.08955
- [W4318993837] Ai, W., Chen, Y., Mei, Q., Ye, J., et al. (2023). Putting teams into the gig economy: A field experiment at a ride-sharing platform. Management Science. https://doi.org/10.1287/mnsc.2022.4624
- [W4414151078] Castillo, J. C. (2025). Who benefits from surge pricing? Econometrica. https://doi.org/10.3982/ecta19106
- [W4412708674] Ming, L., Tunca, T. I., Xu, Y., Zhu, W. (2025). Market formation, pricing, and value generation in ride-hailing services. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2022.0502
- [W4386718352] Liu, T., Xu, Z., Vignon, D., Yin, Y. (2023). Threshold-based incentives for ride-sourcing drivers: Implications on supply management and welfare effects. Transportation Research Part C. https://doi.org/10.1016/j.trc.2023.104323 (title only)
- [W2593057918] Chen, L., Wilson, C. (2017). Observing algorithmic marketplaces in-the-wild. ACM SIGecom Exchanges. https://doi.org/10.1145/3055589.3055594
- [W4360850961] Ashkrof, P., Homem de Almeida Correia, G., Cats, O., van Arem, B. (2023). On the relocation behavior of ride-sourcing drivers. Transportation Letters. https://doi.org/10.1080/19427867.2023.2192581
- [W3184771397] Jiao, Y., Tang, X., Qin, Z. T., Li, S., et al. (2021). Real-world ride-hailing vehicle repositioning using deep reinforcement learning. Transportation Research Part C. https://doi.org/10.1016/j.trc.2021.103289 (title only)
- [W2890010334] Liu, M., Brynjolfsson, E., Dowlatabadi, J. (2021). Do digital platforms reduce moral hazard? The case of Uber and taxis. Management Science. https://doi.org/10.1287/mnsc.2020.3721
- [W3048720049] Wells, K. J., Attoh, K. A., Cullen, D. (2020). "Just-in-Place" labor: Driver organizing in the Uber workplace. Environment and Planning A. https://doi.org/10.1177/0308518x20949266
- [W3123031201] Besbes, O., Castro, F., Lobel, I. (2020). Surge pricing and its spatial supply response. Management Science. https://doi.org/10.1287/mnsc.2020.3622
- [W3184330397] Ashkrof, P., Homem de Almeida Correia, G., Cats, O., van Arem, B. (2022). Ride acceptance behaviour of ride-sourcing drivers. Transportation Research Part C. https://doi.org/10.1016/j.trc.2022.103783
- [W3039177560] Ashkrof, P., Homem de Almeida Correia, G., Cats, O., van Arem, B. (2020). Understanding ride-sourcing drivers' behaviour and preferences: Insights from focus groups analysis. Research in Transportation Business & Management. https://doi.org/10.1016/j.rtbm.2020.100516
- [W4315796583] Fatemi Pour, E., Madanizadeh, S. A., Joshaghani, H. (2023). Accept or reject a ride? This is the problem. Journal of Economic Studies. https://doi.org/10.1108/jes-12-2021-0617
- [W4406063977] Ashkrof, P., Ghasemi, F., Kucharski, R., Homem de Almeida Correia, G. (2025). The implications of drivers' ride acceptance decisions on the operations of ride-sourcing platforms. Transportation Research Part A. https://doi.org/10.1016/j.tra.2024.104362
- [W4289913123] Gao, J., Li, X., Chun, W., Huang, X. (2022). A pricing mechanism for ride-hailing systems in the presence of driver acceptance uncertainty. IEEE Access. https://doi.org/10.1109/access.2022.3196684
- [W3042107202] Ge, Y., Knittel, C. R., MacKenzie, D., Zoepf, S. M. (2020). Racial discrimination in transportation network companies. Journal of Public Economics. https://doi.org/10.1016/j.jpubeco.2020.104205
- [W4402976326] Cobb, A., Mohan, A., Harper, C. D., Nock, D. S. (2024). Ride-hailing technology mitigates effects of driver racial discrimination, but effects of residential segregation persist. PNAS. https://doi.org/10.1073/pnas.2408936121
- [W2975866074] Wang, Y., Wu, C., Zhu, T. (2019). Mobile hailing technology and taxi driving behaviors. Marketing Science. https://doi.org/10.1287/mksc.2019.1187
- [W2963821361] Zhao, D., Chen, M. (2019). Ex-ante versus ex-post destination information model for on-demand service ride-sharing platform. Annals of Operations Research. https://doi.org/10.1007/s10479-019-03316-w (title only)
- [W3041136447] Garg, N., Nazerzadeh, H. (2020). Driver surge pricing. Management Science. https://doi.org/10.1287/mnsc.2021.4058
- [W2934672656] Chan, N. K. (2019). The rating game: The discipline of Uber's user-generated ratings. Surveillance & Society. https://doi.org/10.24908/ss.v17i1/2.12911
- [W4200308618] Cameron, L. D. (2021). "Making out" while driving: Relational and efficiency games in the gig economy. Organization Science. https://doi.org/10.1287/orsc.2021.1547
- [W4404481597] Xu, L., Wei, Y. M., Zhu, Y. (2024). Customer voice on two-sided platforms: The effect of surge pricing on customer complaints. Management Science. https://doi.org/10.1287/mnsc.2024.4992
- [W4220935623] Tripathy, M., Bai, J., Heese, H. S. (2022). Driver collusion in ride-hailing platforms. Decision Sciences. https://doi.org/10.1111/deci.12561
- [W3127588010] Hu, B., Hu, M., Zhu, H. (2021). Surge pricing and two-sided temporal responses in ride hailing. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2020.0960
- [W4408658010] McDaid, E., Free, C. W. (2025). Stories of resistance: The role of online forums in response to Uber's algorithmic management. Critical Perspectives on Accounting. https://doi.org/10.1016/j.cpa.2025.102790
- [W4223531856] Vasudevan, K., Chan, N. K. (2022). Gamification and work games: Examining consent and resistance among Uber drivers. New Media & Society. https://doi.org/10.1177/14614448221079028
- [W2752144688] Chen, Y.-J. (2017). Thrown under the bus and outrunning it! The logic of Didi and taxi drivers' labour and activism in the on-demand economy. New Media & Society. https://doi.org/10.1177/1461444817729149
- [W7234416234] Sun, H., Dong, Y., Zhang, R., Tong, W. (2026). A three-stage framework for suspected taxi fraud detection and multi-dimensional interpretation on taxi order data. Transportation Research Part C. https://doi.org/10.1016/j.trc.2026.106158 (title only)
- [W4403534224] Pang, J., Sabir, M. A., Wang, Z., Hu, A., et al. (2024). Finding a taxi with illegal driver substitution activity via behavior modelings. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2024.3409744
- [W4390598034] Liu, S., Wang, Z., Zhang, Y., Yang, H. (2024). Anomalous ride-hailing driver detection with deep transfer inverse reinforcement learning. Transportation Research Part C. https://doi.org/10.1016/j.trc.2023.104466 (title only)
- [W4321615388] Chung, H. D., Zhou, Y. M., Ethiraj, S. K. (2023). Platform governance in the presence of within-complementor interdependencies: Evidence from the rideshare industry. Management Science. https://doi.org/10.1287/mnsc.2023.4706
- [W3158866381] Yu, J., Mo, D., Xie, N., Hu, S. (2021). Exploring multi-homing behavior of ride-sourcing drivers via real-world multiple platforms data. Transportation Research Part F. https://doi.org/10.1016/j.trf.2021.03.017
- [W4317830991] Yu, J., Mo, D., Zhu, Z., Chen, X. M. (2023). A high-order hidden Markov model for dynamic decision analysis of multi-homing ride-sourcing drivers. Transportation Research Part C. https://doi.org/10.1016/j.trc.2023.104031 (title only)
- [W2980126171] Guo, Y., Li, X., Zeng, X. (2019). Platform competition in the sharing economy: Understanding how ride-hailing services influence new car purchases. Journal of Management Information Systems. https://doi.org/10.1080/07421222.2019.1661087
- [W4390474489] Sriwongphanawes, K., Fukuda, D. (2024). How do fares affect the utilization of ride-hailing services: Evidence from Uber Japan's experiments. Asian Transport Studies. https://doi.org/10.1016/j.eastsj.2023.100121
- [W4392891131] Buchholz, N., Doval, L., Kastl, J., Matějka, F. (2025). Personalized pricing and the value of time: Evidence from auctioned cab rides. Econometrica. https://doi.org/10.3982/ecta18838
- [W4403443415] Mulay, J., Sen, D., Ziani, J. (2024). On rider strategic behavior in ride-sharing platforms. arXiv. https://doi.org/10.48550/arxiv.2408.04272
- [W2949714897] Wang, X., Liu, W., Yang, H., Wang, D., et al. (2019). Customer behavioural modelling of order cancellation in coupled ride-sourcing and taxi markets. Transportation Research Part B. https://doi.org/10.1016/j.trb.2019.05.016
- [W3120008363] Schaller, B. (2021). Can sharing a ride make for less traffic? Evidence from Uber and Lyft and implications for cities. Transport Policy. https://doi.org/10.1016/j.tranpol.2020.12.015
- [W3024025916] Alonso-González, M. J., Cats, O., van Oort, N., Hoogendoorn-Lanser, S., et al. (2020). What are the determinants of the willingness to share rides in pooled on-demand services? Transportation. https://doi.org/10.1007/s11116-020-10110-2
- [W3013696656] Alonso-González, M. J., van Oort, N., Cats, O., Hoogendoorn-Lanser, S., et al. (2020). Value of time and reliability for urban pooled on-demand services. Transportation Research Part C. https://doi.org/10.1016/j.trc.2020.102621
- [W2752400975] Morales Sarriera, J., Escovar Álvarez, G., Blynn, K., Alesbury, A., et al. (2017). To share or not to share: Investigating the social aspects of dynamic ridesharing. Transportation Research Record. https://doi.org/10.3141/2605-11
- [W4390586873] Su, H., Gangadharaiah, R., Rosopa, E. B., Brooks, J. O., et al. (2024). Exploration of factors that influence willingness to consider pooled rideshare. Transportation Research Record. https://doi.org/10.1177/03611981231213650
- [W2909452395] Yan, C., Zhu, H., Korolko, N., Woodard, D. B. (2019). Dynamic pricing and matching in ride-hailing platforms. Naval Research Logistics. https://doi.org/10.1002/nav.21872
- [W3122871745] Cook, C., Diamond, R., Hall, J. V., List, J. A. (2020). The gender earnings gap in the gig economy: Evidence from over a million rideshare drivers. Review of Economic Studies. https://doi.org/10.1093/restud/rdaa081
- [W3013077068] Pan, M., Huang, W., Li, Y., Zhou, X. S., et al. (2020). DHPA: Dynamic human preference analytics framework: A case study on taxi drivers' learning curve analysis. ACM Transactions on Intelligent Systems and Technology. https://doi.org/10.1145/3360312
- [W4313589447] Möhlmann, M., Alves de Lima Salge, C., Marabelli, M. (2023). Algorithm sensemaking: How platform workers make sense of algorithmic management. Journal of the Association for Information Systems. https://doi.org/10.17705/1jais.00774
- [W4390528006] Cen, S. H., Ilyas, A., Mądry, A. (2023). User strategization and trustworthy algorithms. arXiv. https://doi.org/10.48550/arxiv.2312.17666
- [W4410049758] Rao, V. N., Dalal, S., Agarwal, E., Calacci, D., et al. (2025). Rideshare transparency: Translating gig worker insights on AI platform design to policy. Proceedings of the ACM on Human-Computer Interaction. https://doi.org/10.1145/3711059
- [W7148477186] Brar, A. S., Su, R., Kaur, J., Zardini, G. (2026). Mean-field control of adherence in participation-coupled vehicle rebalancing systems. arXiv. https://doi.org/10.48550/arxiv.2604.00950

Outside the corpus (existence and abstract confirmed in OpenAlex unless stated):

- [W3124552145] Lu, A., Frazier, P. I., Kislev, O. (2018). Surge pricing moves Uber's driver-partners. ACM EC 2018 / SSRN. https://doi.org/10.1145/3219166.3219192 (OpenAlex record has no abstract; abstract retrieved from Semantic Scholar for this DOI)
- [W2043167816] Chen, L., Mislove, A. E., Wilson, C. (2015). Peeking beneath the hood of Uber. ACM Internet Measurement Conference. https://doi.org/10.1145/2815675.2815681
- [W4322488088] Hall, J., Horton, J. J., Knoepfle, D. (2023). Ride-sharing markets re-equilibrate. NBER Working Paper. https://doi.org/10.3386/w30883
- [W2170411204] Camerer, C. F., Babcock, L. C., Loewenstein, G. F., Thaler, R. H. (1997). Labor supply of New York City cabdrivers: One day at a time. Quarterly Journal of Economics. https://doi.org/10.1162/003355397555244
- [W2138313261] Farber, H. S. (2015). Why you can't find a taxi in the rain and other labor supply lessons from cab drivers. Quarterly Journal of Economics. https://doi.org/10.1093/qje/qjv026
- [W3186404411] Thakral, N., Tô, L. T. (2021). Daily labor supply and adaptive reference points. American Economic Review. https://doi.org/10.1257/aer.20170768
- [W3123062058] Haggag, K., McManus, B., Paci, G. (2016). Learning by driving: Productivity improvements by New York City taxi drivers. American Economic Journal: Applied Economics. https://doi.org/10.1257/app.20150059
- [W3204932649] Buchholz, N. (2021). Spatial equilibrium, search frictions, and dynamic efficiency in the taxi industry. Review of Economic Studies. https://doi.org/10.1093/restud/rdab050
- [W7105856384] Rosaia, N. (2025). Competing platforms and transport equilibrium. Econometrica. https://doi.org/10.3982/ecta21773
- [W2788238688] Jiang, S., Chen, L., Mislove, A. E., Wilson, C. (2018). On ridesharing competition and accessibility: Evidence from Uber, Lyft, and taxi. The Web Conference (WWW). https://doi.org/10.1145/3178876.3186134
- [W2518792172] Cohen, P., Hahn, R. W., Hall, J., Levitt, S. D., Metcalfe, R. (2016). Using big data to estimate consumer surplus: The case of Uber. NBER Working Paper. https://doi.org/10.3386/w22627
- [W4404472219] Knittel, C. R., MacKenzie, D., Namazu, M., Ozaltun, B., Svirsky, D. (2024). Using information to curb racial discrimination. NBER Working Paper. https://doi.org/10.3386/w33118
- [W2769868835] Möhlmann, M., Zalmanson, L. (2017). Hands on the wheel: Navigating algorithmic management and Uber drivers' autonomy. International Conference on Information Systems. (title only; no abstract or DOI in OpenAlex)
- [W3136084275] Hidajat, T., Kusuma, A. H., Sulchan, A. (2020). Gamification in ride-hailing: What drives a driver to drive. Advances in Economics, Business and Management Research. https://doi.org/10.2991/aebmr.k.210311.047
- [W4402440863] Salvia, H., Priowirjanto, E. S., Suwandono, A. (2024). Operator responsibilities in safeguarding consumer rights against GPS spoofing in ride-hailing services. Padjadjaran Journal of Law. https://doi.org/10.22304/pjih.v11n2.a3
