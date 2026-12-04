# Autonomous and Electric Ride-Hailing Fleets: Research Landscape

## 1. Scope

**Themes covered:** `autonomous_fleets` (shared autonomous vehicles, autonomous mobility-on-demand (AMoD), robotaxis) and `electrification_charging` (electric ride-hailing and taxi fleets, charging scheduling and infrastructure, grid interaction, battery swapping, emissions, driver-side EV economics).

**Works screened:** 152 unique works (92 in `autonomous_fleets`, 74 in `electrification_charging`, 14 in both). About 12 were off-topic or only marginally relevant: urban air mobility, generic EV diffusion in Norway and Indonesia, regional air-quality modelling, inductive charging hardware, aircraft towing vehicles, generic platform queueing and matching theory, and a travel demand management review. That leaves about 140 relevant works. Abstracts were missing for about 30 corpus works. For those, I make no claim beyond the title, or I mark the claim [inferred].

**Outside the corpus:** 7 works, each confirmed to exist in OpenAlex. They cover robotaxi safety evidence from 2024–2025, mixed human/AV fleets, battery-degradation-aware operations and national fast-charging needs.

**Focus questions:** (i) how robust simulation results on SAV fleet sizing and impacts are; (ii) mixed human/AV fleets; (iii) robotaxi safety evidence and deployment, 2023–2026; (iv) charging scheduling for EV ride-hailing; (v) grid interaction; (vi) battery degradation; (vii) charging infrastructure planning; (viii) the economics of driver-owned EVs.

## 2. State of knowledge

### 2.1 SAV fleet sizing and replacement ratios

The founding result comes from Fagnant and Kockelman's grid-based agent-based model. Each SAV could replace "around eleven conventional vehicles" but adds "up to 10% more travel distance" (Fagnant & Kockelman, 2014; W1555872275; abstract read from the authors' preprint). Later work on a real network found different numbers:

- **Austin, Texas:** At 1.3% of regional trips on a 32,272-link network, each SAV replaced about nine vehicles, with about 8% extra VMT and an average wait of 1 min (Fagnant et al., 2016; W2160865385).
- **Austin with pooling:** Dynamic ride-sharing extensions reduced total service times (Fagnant & Kockelman, 2015; W850604540).
- **Munich:** 4 SAVs replace 10 conventional vehicles, with total distance up by as much as 8% (Moreno et al., 2018; W2804442660).
- **Munich carsharing comparison:** One autonomous taxi replaces 2.8–3.7 free-floating carsharing vehicles (Dandl & Bogenberger, 2018; W2886813916).
- **Melbourne:** Required vehicles fall by 43% with zero allowed wait and by 88% with a 5-min wait. VKT rises by 29% and 10% respectively (Dia & Javanshour, 2017; W2616803378).
- **Manhattan:** About 8,000 robotic vehicles, roughly 70% of the taxi fleet, could serve taxi demand (Zhang & Pavone, 2015; W855132903).
- **New York City:** Shared autonomous taxis could cut the fleet by 59% compared with shift-based taxis (Lokhandwala & Cai, 2018; W2897737779).
- **Berlin:** About 100,000 autonomous taxis are needed to replace internal private-car trips, with service in the outskirts worse (Bischoff & Maciejewski, 2016; W2561543594).
- **Orlando:** About 60% of solo trips could be pooled with under 5 min of added time, using cellphone trip tables (Gurumurthy & Kockelman, 2018; W2811391846).
- **Large-vehicle extreme:** With 10-seat SAVs and a fast insertion heuristic, en-route vehicles drop by more than 98% (Liu et al., 2024; W4392672600).

**Robustness.** These headline ratios span roughly 2.8:1 to 11:1, and the VMT changes span roughly +8% to +29%. The spread reflects assumptions more than cities:

- **Demand definition:** whether demand is all trips, car trips, taxi trips or carsharing trips.
- **Wait-time tolerance:** compare the zero-wait and 5-min-wait scenarios in Dia & Javanshour (2017; W2616803378).
- **Pooling and dispatch rules.**
- **Exogenous demand:** whether demand is held fixed or responds to the service.
- **Congestion feedback.**

Two recent reviews make the same point:

- Karolemeas et al. (2024; W4397022341) catalogue the agent-based model (ABM) methods and impacts but report no common validation protocol.
- La Delfa & Han (2025; W4409069717) review 107 articles. They find that SAVs could raise VMT through empty relocation and induced demand. They also note "contradictory findings" on value of time, ranging from 34% lower to 29% higher than in conventional cars.

Behavioural rebound can dominate. In Santander, travel behaviour changes raised CO2 by almost 40% compared with a scenario without them (Garus et al., 2024; W4391401723). Demand-potential simulations find that SAVs attract many public transport and active-mode users unless regulated (Iacobucci et al., 2023; W4367595720).

### 2.2 Congestion, curb space, parking and land use

**Parking:**

- In Atlanta, SAVs cut parking land by 4.5% at 5% market share. With charged parking, demand moves into adjacent low-income neighbourhoods (Zhang & Guhathakurta, 2017; W2767127672).
- An earlier ABM reported up to 90% less parking demand among adopters (Zhang et al., 2015; W1009846835; per a summary, not the full abstract [inferred]).
- In Austin, restricting where SAVs may park raises parking costs for human drivers by up to 22% (Fakhrmoosavi et al., 2024; W4391384072).
- An analytical model for Seoul finds the optimal parking densities are much lower than current supply (Choi & Lee, 2023; W4383163092).

**Curbs and congestion:**

- Pick-up and drop-off siting is a design lever (Hunter et al., 2023; W4323657152).
- A Vissim study of The Hague found that curbside stops and circulation on low-capacity links produce a net negative congestion effect (Overtoom et al., 2020; W3016377781).

**Land use and ownership:**

- In Atlanta, simulated SAVs pull households toward better school districts (Zhang & Guhathakurta, 2018; W2806301036).
- Survey-based ownership effects are exploratory (Menon et al., 2018; W2791688454).

### 2.3 Fleet control: rebalancing, dispatch, pricing

The control literature is mature. It includes:

- **Queueing and network-flow models:** Jackson networks (Zhang & Pavone, 2015; W855132903), BCMP networks with state of charge (Iglesias et al., 2018; W2963689411) and a review (Zardini et al., 2021; W3215163487).
- **Throughput-optimal dispatch:** Robbennolt & Levin (2023; W4367146873); Xu et al. (2023; W4377985901).
- **Model predictive control:** Aalipour & Khani (2024; W4398249568).
- **Coverage control and hierarchical control:** Zhu et al. (2024; W4392939528); Zhu et al. (2024; W4402300378).
- **Anticipatory rebalancing:** Tavor & Raviv (2023; W4380304829).
- **Learning-based policies:** Guo & Xu (2020; W3014141732); Jungel et al. (2025; W4411146462), who learn from full-information optima and gain up to 17.1% (6.3% on average) in profit over greedy and MPC baselines; Tresca et al. (2026; W4417241830), who release open benchmarks and simulators.

On pricing, joint pricing and rebalancing adds little over pricing alone when demand is predictable. It helps substantially under unanticipated surges (Lai & Li, 2023; W4389987707).

### 2.4 Integration with public transit

**Complement:**

- First-mile SAVs that replace low-demand bus routes in Singapore can be financially sustainable (Shen et al., 2018; W2800674507).
- Intermodal AMoD with tolls can recover a social optimum (Salazar et al., 2019; W2987620918).
- Further complement studies: Levin et al. (2019; W2987616316); Fidanoglu et al. (2023; W4366254397); Shan et al. (2023; W4389232323).
- Optimizing intermodal AMoD for accessibility fairness is feasible as a linear program (Salazar et al., 2024; W4401330471).

**Compete:**

- Cost analysis says transit stays competitive only where demand can be bundled (Bösch et al., 2017; W2756327937).
- Profit-seeking AV–transit competition in Singapore raises PCE-weighted VKT on the AV side. The authors argue AV licences, hours and service areas should be regulated (Mo et al., 2021; W3153417592).

**Pricing externalities:** In Berlin, congestion pricing applied only to SAVs pushes users into private cars unless private cars are charged too (Kaddoura et al., 2020; W2983480070).

### 2.5 Mixed human/AV fleets

The corpus contains no paper centred on mixed fleets. Work from outside the corpus fills part of the gap:

- **Mixed fleets at equilibrium:** In a stylized multi-location network, a profit-maximizing platform mixes human-driven and autonomous vehicles only within a certain cost regime. Outside it, the platform uses one type alone (Wei et al., 2020; W3049545625).
- **Spatial displacement of drivers:** In a network equilibrium model, the platform deploys AVs first in high-demand areas, which pushes human drivers to the suburbs. This lowers driver earnings and raises spatial inequity for passengers. A minimum wage protects drivers at little cost to passengers, but above a threshold it triggers replacement of most human drivers (Ao et al., 2024a; W4391018712).
- **Dynamic control:** Ao et al. (2024b; W4401104013) study dynamic control of a mixed fleet in which a fixed AV fleet is centrally controlled while human drivers enter and exit in response to earnings. The claim is based on the title and a secondary summary.
- **Hybrid ownership:** A related line studies privately owned AVs offered for sharing alongside operator-owned AVs (Li et al., 2024; W4404576376).
- **Industry evolution:** Evolutionary-game work models how AVs affect the taxi industry (Mo et al., 2023; W4390022434; title only).

### 2.6 Robotaxi safety evidence and deployment (2023–2026)

The best peer-reviewed safety evidence comes from operator-affiliated retrospective studies of Waymo's rider-only service. They use NHTSA Standing General Order crash reports and human benchmarks.

- **At 7.14 million rider-only miles (to October 2023):** The any-injury-reported crashed-vehicle rate was 0.6 incidents per million miles (IPMM), against 2.80 for the human benchmark. The police-reported rate was 2.1 against 4.68. The property-damage comparisons were mixed: 3 of 6 benchmarks were non-significant (Kusano et al., 2024; W4403978380).
- **At 56.7 million miles (to January 2025):** Rates were significantly lower for any-injury, airbag-deployment and suspected-serious-injury outcomes. Vehicle-to-vehicle intersection crashes showed a 96% reduction in any-injury events. No crash-type group showed a statistically significant disbenefit (Kusano et al., 2025; W4410430116).

Both studies rely on operator-reported mileage. Their benchmarks are built from police-reported crashes and state VMT, which makes underreporting a key uncertainty for low-severity outcomes.

**Tail risk and governance.** The Cruise incident of 2 October 2023 shows the risk in tail events. A robotaxi dragged a pedestrian, already struck by a human-driven car, 20 feet. Cruise then halted road operations amid allegations that it withheld information from regulators (Koopman, 2024; W4399882581).

**China.** More than 4,000 traffic police officers in Chinese cities with operational fleets (for example Apollo Go/Luobo Kuaipao) were surveyed. They held generally favourable views, but raised concerns about rule compliance and cybersecurity (Zhao et al., 2025; W4410191410).

**Rider perceptions:**

- Riders of a small demonstration in Arlington, Texas, rated the service features positively. The sample was skewed toward university affiliates (Patel et al., 2024; W4402725430).
- A choice experiment found that respondents require "large discounts" to ride in driverless vehicles, with safety concerns a primary driver (Sheldon & Dua, 2023; W4390065117).
- Adoption-intention studies rely on stated preference (Yuen et al., 2020; W3038905673; Dai et al., 2023; W4376140142).

### 2.7 Electric fleet operations and charging scheduling

**Central control (AMoD/SAEV):**

- Charging and V2G scheduling running on two MPC time scales in Tokyo substantially cut charging costs without hurting waits. V2G was "unsuitable for current electricity and battery prices" (Iacobucci et al., 2019; W2908678568).
- Joint pricing, routing and charging can be tackled with deep RL (Turan et al., 2020; W3090802182).
- Approximate dynamic programming covers dispatch, recharging, repositioning, surge pricing and fleet size (Al-Kanj et al., 2020; W3002585184).
- Deep RL policies beat reoptimization on Manhattan instances, with dual bounds reported (Kullman et al., 2021; W3010220509).
- With 1,750 AEVs serving 100,000 daily requests in NYC, optimization-based charging and dispatch meets 14% more requests and drives 43% fewer zero-occupancy miles (Yi & Smart, 2021; W3158179051).
- Further methods include DRL with binary linear programming (Liang et al., 2020; W3088811657), distributionally robust balancing (He et al., 2023; W4319997956; average balancing cost 14.49% lower), MAPPO (Tian et al., 2025; W4406062702) and pooling-plus-charging MPC (Zhou et al., 2025; W7117587559).

**Human-driver fleets:**

- A time-expanded equilibrium model captures EV and gasoline drivers' work and recharging schedules (Ke et al., 2019; W2922376636).
- Distributional RL models risk-aware EV drivers in order-grabbing mode (Sun et al., 2023; W4317033388).
- A hierarchical Stackelberg pricing game balances charging across fleets (Maljkovic et al., 2023; W4383113346).
- Further titles: Chen et al. (2024; W4391831255) on how charging cost influences electric ride-hailing vehicles; Cai et al. (2024; W4392671664) on consolidated shared charging and ride-sourcing (title only).

**Empirical behaviour:**

- In a fully electrified taxi fleet, the built environment is the largest factor in charging-station use, ahead of time and ridership (Liu & He, 2025; W4407425291).
- A neural network trained on 2.14 million ride-hailing charging events is used to evaluate cost and emissions (Chen et al., 2025; W4411867253).
- Charging-station utilization drivers are studied empirically for taxis (Cai et al., 2023; W4324132502; title only).

### 2.8 Grid interaction

- **Texas:** A joint linear model of AMoD and a DC power-flow network shows that coordination yields $182M per year in savings compared with uncoordinated operation (Rossi et al., 2018; W2754552554).
- **Other frameworks:** Bi-level and stochastic coupled power–transport formulations (Wang et al., 2023; W4387717566), multi-agent RL coordination (Bagherinezhad et al., 2023; W4321487984), emission-aware coordinated dispatch (Sheng et al., 2023; W4383893469; title only), aggregative-game V2G and rebalancing (Zhou et al., 2024; W4394862909) and charging-station pricing games (Lü et al., 2021; W3217060326).
- **Test scale:** Most of these are tested on small networks, such as a 13-node transport network with the IEEE 33-bus feeder, a 21-bus/20-node coupled system, or the Nguyen–Dupuis network.
- **Fragile grids:** Work on minibus taxis in sub-Saharan Africa ties grid fragility directly to mobility. With depot-only charging, only 55% of vehicle-days were completed, against 79% when home charging was added (Pretorius et al., 2024a; W4391707458). Related tools cover grid simulation (Giliomee & Booysen, 2023; W4387265172) and mixed-fleet scheduling (Pretorius et al., 2024b; W4402014502).
- **V2G potential:** Trajectory-based V2G potential for e-taxis is estimated by Yu et al. (2023; W4388838847; title only).

### 2.9 Battery sizing, degradation, swapping

**Battery size:**

- For Manhattan SAEVs, costs are lowest with 50–90 mi range and modest chargers (11–22 kW). Service would cost $0.29–0.61 per revenue mile (Bauer et al., 2018; W2795059094).
- Joint vehicle and fleet design finds 20 kWh batteries in small, light vehicles to be profit-optimal "in terms of battery degradation, fixed costs and operational efficiency" (Paparella et al., 2024a; W4400975277).
- Neither large batteries nor high-power chargers are needed for efficient NYC service (Zeng et al., 2024; W4391968884).

**Degradation-aware operation.** A multi-agent RL approach maximizes lifetime profit net of degradation cost by balancing wear across vehicles (Yu et al., 2025; W4407732918; described from a publisher-indexed summary). Apart from that paper and the design-level treatment in Paparella et al. (2024a; W4400975277), degradation rarely enters the corpus models explicitly [inferred from abstracts].

**Battery swapping vs plug-in:**

- Monte Carlo analysis favours swapping for taxis (Zhang et al., 2018; W2784667239).
- Swap queues bunch in the morning, and scheduled early swaps cut in-station queuing by 30–52% on a 3,976-taxi dataset (Wang et al., 2017; W2770275145).
- The ranking depends on technology. Faster charging raises TNC profit under plug-in but may lower it under swapping (Gao & Li, 2023; W4389916218).
- Jointly planning charging and swapping stations beats single-technology networks by 11.7–17.5% in profit for Manhattan (Lai & Li, 2024; W4393862100; abstract read from the arXiv version).
- Non-myopic routing with swapping is addressed by Sayarshad et al. (2020; W3006773343).

### 2.10 Charging infrastructure planning

Planning work for human-driven e-taxis is data-driven:

- GPS-informed siting of charging stations in Beijing (Cai et al., 2014; W2028808891; title only).
- Queueing-aware charger allocation in Changsha. Dwell patterns determine where stations go, and waiting spots raise charger utilization (Yang et al., 2017; W2591041453).
- Itinerary-interception location with queue delay (Jung et al., 2014; W1524863253).
- A genetic algorithm for siting chargers for ride-hailing EVs (Li et al., 2021; W3185563625).
- Robust network planning for a 1,000-vehicle Munich fleet. Larger batteries help vehicle feasibility more than faster charging, by up to 10 percentage points, and depot charging dominates both. Accepting 1% operational infeasibility risk cuts infrastructure cost by 20% (Godbersen et al., 2024; W4391692400).

For AMoD, fleet and charging design can account for endogenous congestion (Yang et al., 2023; W4379106576; title only), infrastructure decisions in Austin (Loeb et al., 2018; W2789764619; title only) and charging-infrastructure effects on service (Vosooghi et al., 2020; W3007003662; title only). Jointly optimizing charger placement saves only about 1% compared with heuristic placement, whereas pooling cuts costs by up to 45% (Paparella et al., 2024b; W4404552665).

Nationally, electrifying 1.45 million US ride-hailing vehicles needs about 25,400 DC fast-charging (DCFC) ports, or 17.5 per 1,000 vehicles, three times the rate for personal EVs. Across sensitivity scenarios the figure ranges from 18,600 to 41,300 (Moniot et al., 2022; W4213196920). Dublin's existing infrastructure cannot support an all-EV taxi target by 2030 (Kinsella et al., 2023; W4313655173).

### 2.11 Driver-owned EV economics and emissions

**Feasibility for drivers.** Beijing GPS traces from 144,867 ride-hailing drivers show average daily driving of 129.4 km, against 40.0 km for household drivers. With home level-1 or level-2 charging only, a 200 km BEV suits up to 47% or 78% of drivers. With level-2 charging at home, work and public parking, the ceiling rises to 91% of drivers and 80% of distance (Tu et al., 2019; W2944759666). Similar feasibility questions are studied for NYC taxis (Hu et al., 2017; W2778436536; title only) and for Chinese ride-hailing using trajectories coupled with charger data (Zhao et al., 2023; W4366979832; title only).

**Two- and three-wheelers.** Electric motorcycles for Indonesian ride-hailing riders appear only as a short-abstract paper (Suwignjo et al., 2023; W4317107315).

**Emissions:**

- Emissions depend on the grid. Electrifying ride-hailing in Chengdu and Xi'an cuts emissions only below grid emission factors of 156 and 131 g/kWh respectively (Zhang et al., 2024; W4403192793).
- Full electrification of Dublin's taxi fleet cuts CO2 by 77% (Kinsella et al., 2023; W4313655173).
- SAEVs on the NYC grid cut GHG by 73% compared with automated internal-combustion fleets (Bauer et al., 2018; W2795059094).
- In Austin, a hybrid-electric SAV fleet beat EV fleets on profit and response time unless gasoline exceeds $10 per gallon or long-range EVs fall below $16,000 (Loeb & Kockelman, 2019; W2914866200).
- Jenn (2020; W3037454451) assesses EV emissions benefits in Uber/Lyft (title only).

**Observed versus predicted.** A systematic review finds that empirical studies show ride-hailing has increased congestion, VMT and emissions. Theoretical studies, by contrast, "overwhelmingly" predict reductions under electrification and pooling (Sheldon & Dua, 2024; W4392637608).

## 3. Dominant methods and data

| Method | Typical use | Known weaknesses |
|---|---|---|
| **Agent-based simulation** (MATSim, SimMobility, POLARIS-type, bespoke grid models): Fagnant & Kockelman (2014; W1555872275), Azevedo et al. (2016; W2325323536), Vosooghi et al. (2019; W2949407720), Kamel et al. (2019; W2894610774) | Fleet sizing, VMT, parking, mode share | Demand often exogenous or calibrated to the present day. SAV preferences come from stated-preference surveys. Results depend on wait-time thresholds, dispatch heuristics and service area. Little validation against operating fleets. Stochastic seeds and sensitivity are rarely reported in full (Karolemeas et al., 2024; W4397022341). |
| **Network-flow / LP / MILP planning models**: Rossi et al. (2018; W2754552554), Salazar et al. (2019; W2987620918), Paparella et al. (2024a; W4400975277) | System-optimal operation, joint vehicle and infrastructure design | Steady-state or time-invariant assumptions, fluid approximations, and usually no human or driver agency |
| **Queueing-network models**: Zhang & Pavone (2015; W855132903), Iglesias et al. (2018; W2963689411), Gao & Li (2023; W4389916218) | Analytical insight, stability, charging-station queues | Results are asymptotic in fleet size. Congestion and state of charge are simplified. |
| **Deep / multi-agent RL**: Kullman et al. (2021; W3010220509), Liang et al. (2020; W3088811657), Tresca et al. (2026; W4417241830) | Real-time dispatch and charging | Simulators differ, so results are hard to compare. Few studies report optimality gaps. Behaviour out of distribution is unknown. Tresca et al. respond by releasing benchmarks. |
| **Coupled power–transport optimization**: Wang et al. (2023; W4387717566), Bagherinezhad et al. (2023; W4321487984) | Grid impacts, V2G, price signals | Tested on toy networks (IEEE 33-bus). Use DC or linearized power flow. Assume central control of all EVs. |
| **Empirical trajectory and charging-log analysis**: Tu et al. (2019; W2944759666), Liu & He (2025; W4407425291), Chen et al. (2025; W4411867253) | Feasibility, infrastructure siting | Mostly Chinese taxi or ride-hailing data. Descriptive rather than causal. Drivers' home-charging access is unobserved. |
| **Retrospective safety comparison**: Kusano et al. (2024; W4403978380), Kusano et al. (2025; W4410430116) | Crash rates against human benchmarks | Operator-authored. Benchmark construction (underreporting, road-type mix) drives the low-severity results. Limited to one operator's operational design domain. |
| **Stated-preference surveys and SEM**: Yuen et al. (2020; W3038905673), Sheldon & Dua (2023; W4390065117) | Adoption intent | Hypothetical bias. Few panels follow up after people gain real exposure. |

## 4. Contradictions and unresolved debates

1. **Do SAV fleets reduce or increase congestion?**
   - *Reduce, or at least neutral:* Rebalancing-induced congestion "can be effectively avoided" (Zhang & Pavone, 2015; W855132903). Large autonomous-taxi fleets could practically eliminate congestion *if* AVs raise road capacity (Maciejewski & Bischoff, 2017; W2750745830).
   - *Increase:* The same Berlin study finds congestion worsens without capacity gains (W2750745830). The Hague microsimulation finds a net negative effect from curb stops (Overtoom et al., 2020; W3016377781). Berlin SAVs without congestion charges raise inner-city congestion (Kaddoura et al., 2020; W2983480070).
   - *Where it hinges:* the road-capacity assumption for AVs and whether empty and curbside movements are represented.

2. **Size of the VMT penalty and rebound.**
   - *Small:* about +8–10% (W1555872275; W2160865385; W2804442660).
   - *Large:* about +29% in a zero-wait scenario (W2616803378) and +40% CO2 from behavioural rebound (W4391401723).
   - *Where it hinges:* whether demand is induced and whether value of time falls. On the latter, La Delfa & Han (2025; W4409069717) report findings in both directions.

3. **Complement or competitor to transit.**
   - *Complement:* integration benefits are shown in W2800674507 and W2987620918.
   - *Competitor:* profit-driven SAVs raise system VKT and should be regulated (W3153417592), and SAVs draw public transport and active-mode users (W4367595720).
   - *Cost view:* only bundled demand keeps transit cheaper (W2756327937).

4. **EV vs hybrid for fleets.**
   - *Hybrid:* a hybrid SAV fleet is more profitable than EVs except under extreme fuel prices or subsidies (Loeb & Kockelman, 2019; W2914866200).
   - *EV:* SAEVs are cheaper per mile than any automated hybrid or ICE fleet in Manhattan (Bauer et al., 2018; W2795059094).
   - *Where it hinges:* Bauer's short-range, low-power design against Loeb's region-wide, long-trip setting, and cost assumptions that have since changed.

5. **Large batteries and fast charging, or small batteries.**
   - *Small:* small batteries (20 kWh) and slow chargers suffice (W4400975277; W4391968884; W2795059094).
   - *Large:* larger batteries add more feasibility than faster charging for human-driven taxis, and depot charging dominates (W4391692400). Long-range fast charging is the most profitable EV option in Austin (W2914866200).
   - *Where it hinges:* central control and short urban trips against decentralized drivers and regional coverage.

6. **Battery swapping vs plug-in.** Swapping is favoured for taxis in one study (W2784667239). Another finds the ranking depends on charging speed and battery capacity (W4389916218). A third finds the two complementary (W4393862100).

7. **Value of V2G.** V2G was unprofitable at prevailing prices and battery costs (W2908678568). Game-theoretic coordination studies report efficiency gains (W4394862909). They differ in how they treat battery wear and what price variability they assume.

8. **Rider acceptance.** Riders exposed to a real service rate it positively (W4402725430). Online choice experiments find large discounts are required (W4390065117). Selection into early use and the gap between stated and revealed preference are both unresolved.

## 5. Open problems (ranked)

### P1. Validated, falsifiable impact estimates for robotaxi fleets: closing the simulation-to-reality gap

**Problem statement.** No accepted method exists to validate SAV fleet-sizing and impact simulations (vehicles replaced, VMT, congestion, mode shift) against observed robotaxi operations. Nor is it known which modelling assumptions drive the order-of-magnitude spread in published results.

**Why it matters.**
- *Practical:* Cities are licensing robotaxi fleets now, using numbers like "1 SAV replaces 9–11 cars" that come from 2014–2018 models.
- *Scientific:* The field has produced a decade of results that cannot be compared with one another or falsified.

**Evidence of the gap.**
- Replacement ratios range from 2.8 to 11 and VMT changes from +8% to +29% (W2886813916; W1555872275; W2616803378).
- Rebound effects can raise CO2 by about 40% (W4391401723).
- Reviews document heterogeneous ABM methods with no validation standard (W4397022341; W4409069717).
- Empirical ride-hailing impacts run opposite to model predictions (W4392637608).
- The only operational robotaxi data in peer-reviewed form concerns safety (W4403978380), not system impacts.

**Why it is hard.**
- Operators do not share trip-level data.
- Deployments are small relative to city demand and confined to limited operational design domains.
- Counterfactuals need causal identification: staggered geographic rollouts and pricing changes are confounded with human ride-hailing trends.
- Simulators differ in demand, network and dispatch layers at the same time.

**Promising directions.**
- A multi-model intercomparison project, on the pattern of climate model intercomparison: shared scenarios run through MATSim, SimMobility, POLARIS and bespoke models, with variance decomposition by assumption.
- Difference-in-differences or synthetic control on traffic counts, transit ridership and curb data around robotaxi service-area expansions [speculative as to data availability].
- Bayesian calibration of ABMs to observed robotaxi wait times and deadheading reported under permit conditions.
- Pre-registered predictions for announced deployments.

**Data and testbeds needed.** Regulator-mandated, privacy-protected trip records from robotaxi permits (Californian and Chinese permit regimes); standard city scenarios; open simulators such as the benchmarks of Tresca et al. (W4417241830).

**Size:** Multi-group program.

### P2. Credible, independent safety assessment of robotaxis at fleet scale, including rare severe events

**Problem statement.** Develop exposure-matched, independently reproducible methods that estimate the safety effect of robotaxis on all road users, including severe and fatal crashes and secondary effects such as blocking emergency vehicles or post-crash behaviour. The estimates should hold across operators and operational design domains.

**Why it matters.** Safety is the binding constraint on deployment and public acceptance (W4390065117). A single tail event can halt an operator (W4399882581).

**Evidence of the gap.**
- Current peer-reviewed evidence covers essentially one operator and is authored by that operator (W4403978380; W4410430116).
- Property-damage results are mixed and benchmark-dependent (W4403978380).
- Chinese deployments are studied through perception surveys (W4410191410), not crash outcomes.
- The Cruise case shows that failures in post-crash behaviour and in disclosure are outside crash-rate metrics (W4399882581).

**Why it is hard.**
- Fatal and serious events are rare, so tens to hundreds of millions of miles are needed per operator and per domain.
- Human benchmarks suffer from underreporting and differ in road-type and time-of-day mix.
- Mileage is self-reported.
- Software versions change continually, so the "treatment" is not stable.

**Promising directions.**
- Independent matched-exposure designs using insurer claims or police data with geofenced human comparison groups.
- Bayesian sequential monitoring with prespecified stopping rules.
- Surrogate safety measures from shared video or near-miss data, validated against crashes.
- Standardized incident taxonomies covering interactions with first responders and vulnerable road users.
- A causal framework for the effect of the overall traffic mix, not just the AV's own crash rate [speculative].

**Data and testbeds needed.** Mandatory standardized exposure reporting (miles by road type and hour); third-party data trusts; international comparison including Chinese operators.

**Size:** Grand challenge.

### P3. Transition economics of mixed human/AV ride-hailing fleets

**Problem statement.** Characterize the dynamic equilibrium of platforms that operate centrally controlled AVs alongside self-scheduling human drivers. This means fleet sizing, dispatch priority, pricing and spatial allocation. It also means the effects on driver earnings, spatial equity and system efficiency along the adoption path.

**Why it matters.**
- *Practical:* Every realistic deployment path passes through decades of mixed supply. Platforms already partner with AV operators to add AVs to human-driver networks [inferred; not from corpus].
- *Scientific:* Labour displacement and spatial sorting of drivers are first-order distributional questions.

**Evidence of the gap.**
- Theory covers stylized equidistant networks (Wei et al., 2020; W3049545625) and static network equilibria (Ao et al., 2024a; W4391018712), which show human drivers being pushed to suburbs.
- Dynamic control is just appearing (W4401104013).
- Hybrid ownership is modelled with stylized behaviour (W4404576376).
- The core AMoD literature (W3215163487) assumes fully autonomous fleets.
- No empirical study of mixed fleets appears in the corpus.

**Why it is hard.**
- Two-sided entry and exit by drivers must be coupled with central AV control and competing platforms.
- AV costs are uncertain and change over time.
- Data from mixed platforms are proprietary.
- Policy instruments (minimum wages, pickup restrictions) interact non-monotonically: there is a threshold beyond which drivers are replaced (W4391018712).

**Promising directions.**
- Mean-field or aggregate dynamic games with learning drivers.
- Mechanism design for dispatch priority and driver compensation.
- Empirical study of driver earnings near AV service areas using driver-panel or tax data.
- Joint models of an AV operator and a platform as separate firms with contracts [speculative].

**Data and testbeds needed.** Driver-level earnings panels; trip records from cities with both supplies; open simulators with endogenous labour supply.

**Size:** Multi-group program.

### P4. City-scale co-optimization of electrified ride-hailing and distribution grids under decentralized control

**Problem statement.** Design charging coordination that is incentive-compatible and scalable, linking ride-hailing fleets to real distribution feeders. It must respect AC network constraints and uncertainty, and work when charging decisions are made by independent drivers rather than a central operator.

**Why it matters.** Ride-hailing EVs concentrate high-power charging demand at three times the per-vehicle DCFC rate of private EVs (W4213196920). Where grids are fragile, mobility itself becomes limited by charging (W4391707458).

**Evidence of the gap.**
- Joint models exist (W2754552554; W4387717566; W4321487984), but they are validated on toy networks such as IEEE 33-bus or 20-node systems, or on linearized transmission models.
- Most assume full central control of EVs.
- Driver-level pricing games (W4383113346; W4394862909) use stylized networks.
- Empirical charging behaviour is shaped by the built environment and ridership in nonlinear ways (W4407425291) that the optimization models do not capture.

**Why it is hard.**
- The problem couples two networks at different time scales.
- It is non-convex once AC power flow and discrete charging are included.
- Grid and mobility data sit with separate institutions.
- Behavioural response of drivers to prices is poorly estimated.

**Promising directions.**
- Distributed or decomposition algorithms with privacy guarantees.
- Price-signal design estimated from observed charging logs (W4411867253).
- Co-simulation linking open feeder models with ride-hailing simulators.
- Robust or chance-constrained formulations.
- Field pilots with utilities [speculative].

**Data and testbeds needed.** Real feeder models paired with matched ride-hailing charging logs; public coupled benchmarks larger than IEEE 33-bus; Global South cases.

**Size:** Multi-group program.

### P5. Battery-degradation-aware fleet operation and lifecycle economics

**Problem statement.** Integrate validated, chemistry-specific degradation models into real-time dispatch and charging, and into fleet and battery design. Then quantify the lifecycle cost trade-offs between battery size, charging power, swapping and V2G for high-utilization ride-hailing vehicles.

**Why it matters.** Batteries are the largest depreciating asset in an electric fleet, and drivers bear this cost on driver-owned vehicles [inferred]. Several conclusions on V2G and battery size hinge on degradation assumptions (W2908678568; W4400975277).

**Evidence of the gap.**
- Degradation is explicit only in a few works: design-level (W4400975277) and RL with a degradation cost estimate (W4407732918).
- Many operational models in the corpus (W3010220509; W3088811657; W3158179051) mention charging cost but not wear in their abstracts [inferred].
- Swapping studies (W4389916218; W4393862100) treat batteries as interchangeable stock.

**Why it is hard.**
- Degradation is path-dependent: it varies with temperature, depth of discharge and C-rate.
- It plays out over years while dispatch acts over seconds.
- Field degradation data for ride-hailing are scarce.
- Multi-scale optimization is non-Markovian unless the battery state is enlarged.

**Promising directions.**
- Surrogate degradation models (physics-informed ML) embedded as costs in RL or MPC.
- Wear-balancing across vehicles (W4407732918).
- Lifecycle optimization of battery size against charging power under real duty cycles.
- Warranty and second-life valuation [speculative].

**Data and testbeds needed.** Long-run battery health telemetry from taxi and ride-hailing fleets; open degradation-coupled fleet simulators.

**Size:** PhD thesis.

### P6. Robust charging infrastructure planning for decentralized, heterogeneous driver fleets

**Problem statement.** Plan public fast-charging networks, including joint charging and swapping, for ride-hailing fleets whose drivers vary in home-charging access, shift patterns and platform choice. Account for equilibrium charging behaviour, competition between charging operators, and deep uncertainty about technology and adoption.

**Why it matters.** National estimates range from 18,600 to 41,300 DCFC ports for the US depending on assumptions (W4213196920). Poorly placed chargers turn into unpaid charging time for drivers and lost supply.

**Evidence of the gap.**
- Siting methods are mostly single-period, built from trajectories of current taxis (W2591041453; W1524863253; W3185563625).
- Robust planning assumes fleet coordination on charging (W4391692400).
- AMoD-oriented planning assumes central control (W4404552665; W4389916218).
- Home-charging access, the key driver in Beijing (W2944759666), is rarely an explicit planning variable.
- Charging-operator pricing games (W3217060326) are separate from siting.

**Why it is hard.**
- The problem is bilevel: drivers respond to prices and queues.
- Demand is non-stationary as the EV share grows.
- Home-charging access is unobserved.
- Planning horizons outlast vehicle technology cycles.

**Promising directions.**
- Multi-stage stochastic or adaptive planning, as in the staged expansion of Lai & Li (W4393862100).
- Planning bilevel with an equilibrium model of driver charging (W2922376636).
- Learning home-charging access from trajectories.
- Real-options valuation of chargers [speculative].

**Data and testbeds needed.** Linked trajectory and charging-session data with driver residence attributes; multi-city benchmarks.

**Size:** Multi-group program.

### P7. Economics and equity of driver-owned EVs in ride-hailing, including Global South fleets

**Problem statement.** Estimate how electrification changes net hourly earnings, risk and working time for independent drivers, accounting for financing, charging time, depreciation and platform policy. Identify who is excluded from electrification, including two-wheeler and paratransit fleets.

**Why it matters.** Mandated or incentivized electrification shifts capital and time costs onto drivers. Most ride-hailing growth is in markets with fragile grids and two- or three-wheelers.

**Evidence of the gap.**
- Feasibility studies stop at technical acceptability (W2944759666).
- Equilibrium models treat schedules but not credit constraints (W2922376636).
- Electric motorcycle ride-hailing work is minimal (W4317107315).
- Minibus-taxi work exists but focuses on engineering (W4391707458; W4402014502).
- A green-pricing and regulation model exists for platforms (Xu et al., 2024; W4400842153; title only).
- The emissions benefit itself is grid-conditional (W4403192793).

**Why it is hard.**
- Driver costs (home charging, financing) are unobserved.
- Selection into EV adoption confounds earnings comparisons.
- Platform data on dispatch priority for EVs are opaque.

**Promising directions.**
- Panel studies of driver earnings combined with charging telemetry.
- Quasi-experiments from city EV mandates or subsidies.
- Structural models of the driver's choice of vehicle and shift.
- Battery leasing and swapping business models for two-wheelers [speculative].

**Data and testbeds needed.** Driver panels (surveys plus app data); charging-network session data; Global South cases.

**Size:** PhD thesis.

## 6. Key references

- [W1009846835] Zhang, W., Guhathakurta, S., Fang, J., et al. (2015). Exploring the impact of shared autonomous vehicles on urban parking demand: An agent-based simulation approach. Sustainable Cities and Society. https://doi.org/10.1016/j.scs.2015.07.006
- [W1524863253] Jung, J., Chow, J. Y. J., Jayakrishnan, R., et al. (2014). Stochastic dynamic itinerary interception refueling location problem with queue delay for electric taxi charging stations. Transportation Research Part C. https://doi.org/10.1016/j.trc.2014.01.008
- [W1555872275] Fagnant, D. J., Kockelman, K. M. (2014). The travel and environmental implications of shared autonomous vehicles, using agent-based model scenarios. Transportation Research Part C. https://doi.org/10.1016/j.trc.2013.12.001
- [W2028808891] Cai, H., Jia, X., Chiu, A. S. F., et al. (2014). Siting public electric vehicle charging stations in Beijing using big-data informed travel patterns of the taxi fleet. Transportation Research Part D. https://doi.org/10.1016/j.trd.2014.09.003
- [W2160865385] Fagnant, D. J., Kockelman, K. M., Bansal, P. (2016). Operations of Shared Autonomous Vehicle Fleet for Austin, Texas, Market. Transportation Research Record. https://doi.org/10.3141/2536-12
- [W2325323536] Azevedo, C. L., Marczuk, K. A., Raveau, S., et al. (2016). Microsimulation of Demand and Supply of Autonomous Mobility On Demand. Transportation Research Record. https://doi.org/10.3141/2564-03
- [W2561543594] Bischoff, J., Maciejewski, M. (2016). Autonomous Taxicabs in Berlin – A Spatiotemporal Analysis of Service Performance. Transportation Research Procedia. https://doi.org/10.1016/j.trpro.2016.12.078
- [W2591041453] Yang, J., Dong, J., Hu, L. (2017). A data-driven optimization-based approach for siting and sizing of electric taxi charging stations. Transportation Research Part C. https://doi.org/10.1016/j.trc.2017.02.014
- [W2616803378] Dia, H., Javanshour, F. (2017). Autonomous Shared Mobility-On-Demand: Melbourne Pilot Simulation Study. Transportation Research Procedia. https://doi.org/10.1016/j.trpro.2017.03.035
- [W2750745830] Maciejewski, M., Bischoff, J. (2017). Congestion effects of autonomous taxi fleets. Transport. https://doi.org/10.3846/16484142.2017.1347827
- [W2754552554] Rossi, F., Iglesias, R., Alizadeh, M., et al. (2018). On the Interaction Between Autonomous Mobility-on-Demand Systems and the Power Network: Models and Coordination Algorithms. IEEE Transactions on Control of Network Systems. https://doi.org/10.1109/tcns.2019.2923384
- [W2756327937] Bösch, P. M., Bécker, F., Becker, H., et al. (2017). Cost-based analysis of autonomous mobility services. Transport Policy. https://doi.org/10.1016/j.tranpol.2017.09.005
- [W2767127672] Zhang, W., Guhathakurta, S. (2017). Parking Spaces in the Age of Shared Autonomous Vehicles: How Much Parking Will We Need and Where? Transportation Research Record. https://doi.org/10.3141/2651-09
- [W2770275145] Wang, Y., Ding, W., Huang, L., et al. (2017). Toward Urban Electric Taxi Systems in Smart Cities: The Battery Swapping Challenge. IEEE Transactions on Vehicular Technology. https://doi.org/10.1109/tvt.2017.2774447
- [W2778436536] Hu, L., Dong, J., Lin, Z. (2017). Analyzing battery electric vehicle feasibility from taxi travel patterns: The case study of New York City, USA. Transportation Research Part C. https://doi.org/10.1016/j.trc.2017.12.017
- [W2784667239] Zhang, T., Chen, X., Yu, Z., et al. (2018). A Monte Carlo Simulation Approach to Evaluate Service Capacities of EV Charging and Battery Swapping Stations. IEEE Transactions on Industrial Informatics. https://doi.org/10.1109/tii.2018.2796498
- [W2789764619] Loeb, B., Kockelman, K. M., Liu, J. (2018). Shared autonomous electric vehicle (SAEV) operations across the Austin, Texas network with charging infrastructure decisions. Transportation Research Part C. https://doi.org/10.1016/j.trc.2018.01.019
- [W2791688454] Menon, N., Barbour, N., Zhang, Y., et al. (2018). Shared autonomous vehicles and their potential impacts on household vehicle ownership: An exploratory empirical assessment. International Journal of Sustainable Transportation. https://doi.org/10.1080/15568318.2018.1443178
- [W2795059094] Bauer, G. S., Greenblatt, J. B., Gerke, B. F. (2018). Cost, Energy, and Environmental Impact of Automated Electric Taxi Fleets in Manhattan. Environmental Science & Technology. https://doi.org/10.1021/acs.est.7b04732
- [W2800674507] Shen, Y., Zhang, H., Zhao, J. (2018). Integrating shared autonomous vehicle in public transportation system: A supply-side simulation of the first-mile service in Singapore. Transportation Research Part A. https://doi.org/10.1016/j.tra.2018.04.004
- [W2804442660] Moreno, A. T., Michalski, A., Llorca, C., et al. (2018). Shared Autonomous Vehicles Effect on Vehicle-Km Traveled and Average Trip Duration. Journal of Advanced Transportation. https://doi.org/10.1155/2018/8969353
- [W2806301036] Zhang, W., Guhathakurta, S. (2018). Residential Location Choice in the Era of Shared Autonomous Vehicles. Journal of Planning Education and Research. https://doi.org/10.1177/0739456x18776062
- [W2811391846] Gurumurthy, K. M., Kockelman, K. M. (2018). Analyzing the dynamic ride-sharing potential for shared autonomous vehicle fleets using cellphone data from Orlando, Florida. Computers, Environment and Urban Systems. https://doi.org/10.1016/j.compenvurbsys.2018.05.008
- [W2886813916] Dandl, F., Bogenberger, K. (2018). Comparing Future Autonomous Electric Taxis With an Existing Free-Floating Carsharing System. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2018.2857208
- [W2894610774] Kamel, J., Vosooghi, R., Puchinger, J. (2019). Exploring the Impact of User Preferences on Shared Autonomous Vehicle Modal Split: A Multi-Agent Simulation Approach. Transportation Research Procedia. https://doi.org/10.1016/j.trpro.2018.12.173
- [W2897737779] Lokhandwala, M., Cai, H. (2018). Dynamic ride sharing using traditional taxis and shared autonomous taxis: A case study of NYC. Transportation Research Part C. https://doi.org/10.1016/j.trc.2018.10.007
- [W2908678568] Iacobucci, R., McLellan, B., Tezuka, T. (2019). Optimization of shared autonomous electric vehicles operations with charge scheduling and vehicle-to-grid. Transportation Research Part C. https://doi.org/10.1016/j.trc.2019.01.011
- [W2914866200] Loeb, B., Kockelman, K. M. (2019). Fleet performance and cost evaluation of a shared autonomous electric vehicle (SAEV) fleet: A case study for Austin, Texas. Transportation Research Part A. https://doi.org/10.1016/j.tra.2019.01.025
- [W2922376636] Ke, J., Cen, X., Yang, H., et al. (2019). Modelling drivers' working and recharging schedules in a ride-sourcing market with electric vehicles and gasoline vehicles. Transportation Research Part E. https://doi.org/10.1016/j.tre.2019.03.010
- [W2944759666] Tu, W., Santi, P., Zhao, T., et al. (2019). Acceptability, energy consumption, and costs of electric vehicle for ride-hailing drivers in Beijing. Applied Energy. https://doi.org/10.1016/j.apenergy.2019.04.157
- [W2949407720] Vosooghi, R., Puchinger, J., Janković, M., et al. (2019). Shared autonomous vehicle simulation and service design. Transportation Research Part C. https://doi.org/10.1016/j.trc.2019.08.006
- [W2963689411] Iglesias, R., Rossi, F., Zhang, R., et al. (2018). A BCMP network approach to modeling and controlling autonomous mobility-on-demand systems. The International Journal of Robotics Research. https://doi.org/10.1177/0278364918780335
- [W2983480070] Kaddoura, I., Bischoff, J., Nagel, K. (2020). Towards welfare optimal operation of innovative mobility concepts: External cost pricing in a world of shared autonomous vehicles. Transportation Research Part A. https://doi.org/10.1016/j.tra.2020.03.032
- [W2987616316] Levin, M. W., Odell, M., Samarasena, S., et al. (2019). A linear program for optimal integration of shared autonomous vehicles with public transit. Transportation Research Part C. https://doi.org/10.1016/j.trc.2019.10.007
- [W2987620918] Salazar, M., Lanzetti, N., Rossi, F., et al. (2019). Intermodal Autonomous Mobility-on-Demand. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2019.2950720
- [W3002585184] Al-Kanj, L., Nascimento, J., Powell, W. B. (2020). Approximate dynamic programming for planning a ride-hailing system using autonomous fleets of electric vehicles. European Journal of Operational Research. https://doi.org/10.1016/j.ejor.2020.01.033
- [W3006773343] Sayarshad, H. R., Mahmoodian, V., Gao, H. O. (2020). Non-myopic dynamic routing of electric taxis with battery swapping stations. Sustainable Cities and Society. https://doi.org/10.1016/j.scs.2020.102113
- [W3007003662] Vosooghi, R., Puchinger, J., Bischoff, J., et al. (2020). Shared autonomous electric vehicle service performance: Assessing the impact of charging infrastructure. Transportation Research Part D. https://doi.org/10.1016/j.trd.2020.102283
- [W3010220509] Kullman, N., Cousineau, M., Goodson, J. C., et al. (2021). Dynamic Ride-Hailing with Electric Vehicles. Transportation Science. https://doi.org/10.1287/trsc.2021.1042
- [W3014141732] Guo, G., Xu, Y. (2020). A Deep Reinforcement Learning Approach to Ride-Sharing Vehicle Dispatching in Autonomous Mobility-on-Demand Systems. IEEE Intelligent Transportation Systems Magazine. https://doi.org/10.1109/mits.2019.2962159
- [W3016377781] Overtoom, I., Correia, G. H. de A., Huang, Y., et al. (2020). Assessing the impacts of shared autonomous vehicles on congestion and curb use: A traffic simulation study in The Hague, Netherlands. International Journal of Transportation Science and Technology. https://doi.org/10.1016/j.ijtst.2020.03.009
- [W3037454451] Jenn, A. T. (2020). Emissions benefits of electric vehicles in Uber and Lyft ride-hailing services. Nature Energy. https://doi.org/10.1038/s41560-020-0632-7
- [W3038905673] Yuen, K. F., Huyen, D. T. K., Wang, X., et al. (2020). Factors Influencing the Adoption of Shared Autonomous Vehicles. International Journal of Environmental Research and Public Health. https://doi.org/10.3390/ijerph17134868
- [W3049545625] Wei, Q., Pedarsani, R., Coogan, S. (2020). Mixed Autonomy in Ride-Sharing Networks. IEEE Transactions on Control of Network Systems. https://doi.org/10.1109/tcns.2020.3016628
- [W3088811657] Liang, Y., Ding, Z., Ding, T., et al. (2020). Mobility-Aware Charging Scheduling for Shared On-Demand Electric Vehicle Fleet Using Deep Reinforcement Learning. IEEE Transactions on Smart Grid. https://doi.org/10.1109/tsg.2020.3025082
- [W3090802182] Turan, B., Pedarsani, R., Alizadeh, M. (2020). Dynamic pricing and fleet management for electric autonomous mobility on demand systems. Transportation Research Part C. https://doi.org/10.1016/j.trc.2020.102829
- [W3153417592] Mo, B., Cao, Z., Zhang, H., et al. (2021). Competition between shared autonomous vehicles and public transit: A case study in Singapore. Transportation Research Part C. https://doi.org/10.1016/j.trc.2021.103058
- [W3158179051] Yi, Z., Smart, J. (2021). A framework for integrated dispatching and charging management of an autonomous electric vehicle ride-hailing fleet. Transportation Research Part D. https://doi.org/10.1016/j.trd.2021.102822
- [W3185563625] Li, J., Liu, Z., Wang, X. (2021). Public charging station location determination for electric ride-hailing vehicles based on an improved genetic algorithm. Sustainable Cities and Society. https://doi.org/10.1016/j.scs.2021.103181
- [W3215163487] Zardini, G., Lanzetti, N., Pavone, M., et al. (2021). Analysis and Control of Autonomous Mobility-on-Demand Systems. Annual Review of Control, Robotics, and Autonomous Systems. https://doi.org/10.1146/annurev-control-042920-012811
- [W3217060326] Lü, Y., Liang, Y., Ding, Z., et al. (2021). Deep Reinforcement Learning-Based Charging Pricing for Autonomous Mobility-on-Demand System. IEEE Transactions on Smart Grid. https://doi.org/10.1109/tsg.2021.3131804
- [W4213196920] Moniot, M., Ge, Y., Wood, E. W. (2022). Estimating Fast Charging Infrastructure Requirements to Fully Electrify Ride-Hailing Fleets Across the United States. IEEE Transactions on Transportation Electrification. https://doi.org/10.1109/tte.2022.3151735
- [W4313655173] Kinsella, L., Stefaniec, A., Foley, A. M., et al. (2023). Pathways to decarbonising the transport sector: The impacts of electrifying taxi fleets. Renewable and Sustainable Energy Reviews. https://doi.org/10.1016/j.rser.2023.113160
- [W4317033388] Sun, Y., Ding, Z., Hu, Z., et al. (2023). Risk-Aware Operation Modeling for Ride-Hailing Fleet in Order Grabbing Mode: A Distributional Reinforcement Learning Approach. IEEE Transactions on Smart Grid. https://doi.org/10.1109/tsg.2023.3237574
- [W4317107315] Suwignjo, P., Yuniarto, M. N., Nugraha, Y. U., et al. (2023). Benefits of Electric Motorcycle in Improving Personal Sustainable Economy: A View from Indonesia Online Ride-Hailing Rider. International Journal of Technology. https://doi.org/10.14716/ijtech.v14i1.5454
- [W4319997956] He, S., Zhang, Z., Han, S., et al. (2023). Data-Driven Distributionally Robust Electric Vehicle Balancing for Autonomous Mobility-on-Demand Systems Under Demand and Supply Uncertainties. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2023.3237804
- [W4321487984] Bagherinezhad, A., Hosseini, M. M., Parvania, M. (2023). Real-Time Coordinated Operation of Power and Autonomous Electric Ride-Hailing Systems. IEEE Transactions on Smart Grid. https://doi.org/10.1109/tsg.2023.3247780
- [W4323657152] Hunter, C. B., Kockelman, K. M., Djavadian, S., et al. (2023). Curb Allocation and Pick-Up Drop-Off Aggregation for a Shared Autonomous Vehicle Fleet. International Regional Science Review. https://doi.org/10.1177/01600176231160498
- [W4324132502] Cai, H., Wu, F., Cheng, Z., et al. (2023). A large-scale empirical study on impacting factors of taxi charging station utilization. Transportation Research Part D. https://doi.org/10.1016/j.trd.2023.103687
- [W4366254397] Fidanoglu, A., Gökaşar, I., Deveci, M., et al. (2023). Integrating shared autonomous vehicles in Last-Mile public transportation. Sustainable Energy Technologies and Assessments. https://doi.org/10.1016/j.seta.2023.103214
- [W4366979832] Zhao, Y., Wen, Y., Wang, F., et al. (2023). Feasibility, economic and carbon reduction benefits of ride-hailing vehicle electrification by coupling travel trajectory and charging infrastructure data. Applied Energy. https://doi.org/10.1016/j.apenergy.2023.121102
- [W4367146873] Robbennolt, J., Levin, M. W. (2023). Maximum Throughput Dispatch for Shared Autonomous Vehicles Including Vehicle Rebalancing. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2023.3268158
- [W4367595720] Iacobucci, R., Donhauser, J., Schmöcker, J.-D., et al. (2023). The demand potential of shared autonomous vehicles: a large-scale simulation using mobility survey data. Journal of Intelligent Transportation Systems. https://doi.org/10.1080/15472450.2023.2205021
- [W4376140142] Dai, J., Wang, X. C., Ma, W., et al. (2023). Future transport vision propensity segments: A latent class analysis of autonomous taxi market. Transportation Research Part A. https://doi.org/10.1016/j.tra.2023.103699
- [W4377985901] Xu, T., Cieniawski, M., Levin, M. W., et al. (2023). FMS-dispatch: a fast maximum stability dispatch policy for shared autonomous vehicles including exiting passengers under stochastic travel demand. Transportmetrica A. https://doi.org/10.1080/23249935.2023.2214968
- [W4379106576] Yang, J., Levin, M. W., Hu, L., et al. (2023). Fleet sizing and charging infrastructure design for electric autonomous mobility-on-demand systems with endogenous congestion and limited link space. Transportation Research Part C. https://doi.org/10.1016/j.trc.2023.104172
- [W4380304829] Tavor, S., Raviv, T. (2023). Anticipatory rebalancing of RoboTaxi systems. Transportation Research Part C. https://doi.org/10.1016/j.trc.2023.104196
- [W4383113346] Maljkovic, M., Nilsson, G., Geroliminis, N. (2023). Hierarchical Pricing Game for Balancing the Charging of Ride-Hailing Electric Fleets. IEEE Transactions on Control Systems Technology. https://doi.org/10.1109/tcst.2023.3286330
- [W4383163092] Choi, S., Lee, J. (2023). Optimal planning of parking infrastructure and fleet size for Shared Autonomous Vehicles. Transportation Research Part E. https://doi.org/10.1016/j.tre.2023.103213
- [W4383893469] Sheng, Y., Lin, Y., Zeng, H., et al. (2023). Emission-concerned coordinated dispatching of electrified autonomous mobility-on-demand system and power system incorporating heterogeneous spatiotemporal scales. Sustainable Cities and Society. https://doi.org/10.1016/j.scs.2023.104755
- [W4387265172] Giliomee, J. H., Booysen, M. J. (2023). Grid-Sim: Simulating Electric Fleet Charging with Renewable Generation and Battery Storage. World Electric Vehicle Journal. https://doi.org/10.3390/wevj14100274
- [W4387717566] Wang, H., Xu, X., Chen, Y., et al. (2023). Stochastic Optimization of Coupled Power Distribution-Urban Transportation Network Operations With Autonomous Mobility on Demand Systems. IEEE Transactions on Smart Grid. https://doi.org/10.1109/tsg.2023.3325102
- [W4388838847] Yu, Q., Wang, Z., Song, Y., et al. (2023). Potential and flexibility analysis of electric taxi fleets V2G system based on trajectory data and agent-based modeling. Applied Energy. https://doi.org/10.1016/j.apenergy.2023.122323
- [W4389232323] Shan, A., An, K., Hoang, N. H., et al. (2023). Designing railway transit network with first-mile access via ride-sharing autonomous vehicle service. Travel Behaviour and Society. https://doi.org/10.1016/j.tbs.2023.100709
- [W4389916218] Gao, J., Li, S. (2023). Charging autonomous electric vehicle fleet for mobility-on-demand services: Plug in or swap out? Transportation Research Part C. https://doi.org/10.1016/j.trc.2023.104457
- [W4389987707] Lai, Z., Li, S. (2023). Spatiotemporal Pricing and Fleet Management of Autonomous Mobility-on-Demand Networks: A Decomposition and Dynamic Programming Approach With Bounded Optimality Gap. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2023.3340253
- [W4390022434] Mo, L., Cui, Z., Jia, R. T., et al. (2023). How does autonomous vehicles affect taxi industry? A two-stage Van Damme based tripartite evolutionary game perspective. Research in Transportation Economics. https://doi.org/10.1016/j.retrec.2023.101387
- [W4390065117] Sheldon, T. L., Dua, R. (2023). Consumer preferences for ride-hailing: Barriers to an autonomous, shared, and electric future. Journal of Cleaner Production. https://doi.org/10.1016/j.jclepro.2023.140251
- [W4391018712] Ao, D., Gao, J., Lai, Z., Li, S. (2024a). Regulating transportation network companies with a mixture of autonomous vehicles and for-hire human drivers. Transportation Research Part A. https://doi.org/10.1016/j.tra.2024.103975
- [W4391384072] Fakhrmoosavi, F., Gurumurthy, K. M., Kockelman, K. M., et al. (2024). Parking Strategies and Outcomes for Shared Autonomous Vehicle Fleet Operations. Journal of Transportation Engineering Part A. https://doi.org/10.1061/jtepbs.teeng-7955
- [W4391401723] Garus, A., Alonso, B., Alonso Raposo, M., et al. (2024). Estimation of Environmental Rebound Effect Induced by Shared Automated Passenger Transport Service in a Mid-Size European City via Microsimulation. Transportation Research Record. https://doi.org/10.1177/03611981231223752
- [W4391692400] Godbersen, G., Kolisch, R., Schiffer, M. (2024). Robust Charging Network Planning for Metropolitan Taxi Fleets. Transportation Science. https://doi.org/10.1287/trsc.2022.0207
- [W4391707458] Pretorius, B., Strauss, J. M., Booysen, M. J. (2024a). Grid and mobility interdependence in the eventual electrification of operational minibus taxis in cities in sub-Saharan Africa. Energy for Sustainable Development. https://doi.org/10.1016/j.esd.2024.101411
- [W4391831255] Chen, X., Lei, Z., Ukkusuri, S. V. (2024). Modeling the influence of charging cost on electric ride-hailing vehicles. Transportation Research Part C. https://doi.org/10.1016/j.trc.2024.104514
- [W4391968884] Zeng, T., Zhang, H., Moura, S. J. (2024). Economic and environmental benefits of automated electric vehicle ride-hailing services in New York City. Scientific Reports. https://doi.org/10.1038/s41598-024-54495-x
- [W4392637608] Sheldon, T. L., Dua, R. (2024). Impacts of ride-hailing on energy and the environment: a systematic review. Environmental Research Letters. https://doi.org/10.1088/1748-9326/ad3285
- [W4392671664] Cai, Z., Li, C., Mo, D., et al. (2024). Optimizing consolidated shared charging and electric ride-sourcing services. Transportation Research Part E. https://doi.org/10.1016/j.tre.2024.103484
- [W4392672600] Liu, C., Quilliot, A., Toussaint, H., et al. (2024). A filtering system to solve the large-scale shared autonomous vehicles Dial-a-Ride Problem. Transportation Research Part C. https://doi.org/10.1016/j.trc.2024.104551
- [W4392939528] Zhu, P., Sırmatel, I. I., Ferrari-Trecate, G., et al. (2024). A Coverage Control-Based Idle Vehicle Rebalancing Approach for Autonomous Mobility-on-Demand Systems. IEEE Transactions on Control Systems Technology. https://doi.org/10.1109/tcst.2024.3375765
- [W4393862100] Lai, Z., Li, S. (2024). Towards a multimodal charging network: Joint planning of charging stations and battery swapping stations for electrified ride-hailing fleets. Transportation Research Part B. https://doi.org/10.1016/j.trb.2024.102928
- [W4394862909] Zhou, Z., Li, X., Ge, H., et al. (2024). Congestion-Aware Rebalancing and Vehicle-to-Grid Coordination of Shared Electric Vehicles: An Aggregative Game Approach. IEEE Transactions on Transportation Electrification. https://doi.org/10.1109/tte.2024.3389712
- [W4397022341] Karolemeas, C., Tsigdinos, S., Moschou, E., et al. (2024). Shared autonomous vehicles and agent based models: a review of methods and impacts. European Transport Research Review. https://doi.org/10.1186/s12544-024-00644-2
- [W4398249568] Aalipour, A., Khani, A. (2024). Modeling, Analysis, and Control of Autonomous Mobility-on-Demand Systems: A Discrete-Time Linear Dynamical System and a Model Predictive Control Approach. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2024.3398562
- [W4399882581] Koopman, P. J. (2024). Lessons From the Cruise Robotaxi Pedestrian Dragging Mishap. IEEE Reliability Magazine. https://doi.org/10.1109/mrl.2024.3412874
- [W4400842153] Xu, Y. K., Ling, L., Wu, J., et al. (2024). On-demand ride-hailing platforms under green mobility: Pricing strategies and government regulation. Transportation Research Part E. https://doi.org/10.1016/j.tre.2024.103650
- [W4400975277] Paparella, F., Hofman, T., Salazar, M. (2024a). Electric Autonomous Mobility-on-Demand: Jointly Optimal Vehicle Design and Fleet Operation. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2024.3428569
- [W4401104013] Ao, D., Lai, Z., Li, S. (2024b). Control of dynamic ride-hailing networks with a mixed fleet of autonomous vehicles and for-hire human drivers. Transportation Research Part E. https://doi.org/10.1016/j.tre.2024.103680
- [W4401330471] Salazar, M., Betancur Giraldo, S., Paparella, F., et al. (2024). On Accessibility Fairness in Intermodal Autonomous Mobility-on-Demand Systems. IFAC-PapersOnLine. https://doi.org/10.1016/j.ifacol.2024.07.361
- [W4402014502] Pretorius, B., Wüst, J., Strauss, J. M., et al. (2024b). Scheduling with mixed fleets to improve the feasibility of electric minibus taxis: A case scenario of South Africa. Journal of Cleaner Production. https://doi.org/10.1016/j.jclepro.2024.143512
- [W4402300378] Zhu, P., Ferrari-Trecate, G., Geroliminis, N. (2024). Hierarchical Control for Vehicle Repositioning in Autonomous Mobility-on-Demand Systems. IEEE Transactions on Control Systems Technology. https://doi.org/10.1109/tcst.2024.3448300
- [W4402725430] Patel, R. K., Etminani-Ghasrodashti, R., Pamidimukkala, A., et al. (2024). Exploring attitudes and perceptions regarding a self-driving demonstration. Smart and Resilient Transport. https://doi.org/10.1108/srt-02-2024-0002
- [W4403192793] Zhang, Z., Yu, Q. H., Gao, K., et al. (2024). Carbon emission reduction benefits of ride-hailing vehicle electrification considering energy structure. Applied Energy. https://doi.org/10.1016/j.apenergy.2024.124548
- [W4403978380] Kusano, K. D., Scanlon, J. M., Chen, Y.-H., McMurry, T. L., et al. (2024). Comparison of Waymo rider-only crash data to human benchmarks at 7.1 million miles. Traffic Injury Prevention. https://doi.org/10.1080/15389588.2024.2380786
- [W4404552665] Paparella, F., Chauhan, K., Koenders, L., et al. (2024b). Ride-pooling Electric Autonomous Mobility-on-Demand: Joint optimization of operations and fleet and infrastructure design. Control Engineering Practice. https://doi.org/10.1016/j.conengprac.2024.106169
- [W4404576376] Li, Q., Liao, F., Xu, W., et al. (2024). Fleet sizing and pricing for hybrid ownership of shared autonomous vehicles in a multimodal transportation system. Transportation Research Part E. https://doi.org/10.1016/j.tre.2024.103871
- [W4406062702] Tian, J., Jia, H., Wang, G., et al. (2025). Optimal scheduling of shared autonomous electric vehicles with multi-agent reinforcement learning: A MAPPO-based approach. Neurocomputing. https://doi.org/10.1016/j.neucom.2025.129343
- [W4407425291] Liu, M., He, S. Y. (2025). E-taxi drivers' charging behavior: Effects of the built environment, temporal factors, and ridership. Journal of Transport Geography. https://doi.org/10.1016/j.jtrangeo.2025.104118
- [W4407732918] Yu, K., Yan, P., Liu, Y., Chen, Z., et al. (2025). Battery degradation mitigation-oriented strategy for optimizing e-hailing electric vehicle operations. Transportation Research Part E. https://doi.org/10.1016/j.tre.2025.104006
- [W4409069717] La Delfa, A., Han, Z. (2025). Sustainable Mobility and Shared Autonomous Vehicles: A Systematic Literature Review of Travel Behavior Impacts. Sustainability. https://doi.org/10.3390/su17073092
- [W4410191410] Zhao, D., Xu, N., Liu, J., et al. (2025). Robotaxis in China: Firsthand perspectives of traffic law enforcement officers from Chinese cities with operational fleets. Journal of Intelligent Transportation Systems. https://doi.org/10.1080/15472450.2025.2497503
- [W4410430116] Kusano, K. D., Scanlon, J. M., Chen, Y.-H., McMurry, T. L., et al. (2025). Comparison of Waymo Rider-Only crash rates by crash type to human benchmarks at 56.7 million miles. Traffic Injury Prevention. https://doi.org/10.1080/15389588.2025.2499887
- [W4411146462] Jungel, K., Parmentier, A., Schiffer, M., et al. (2025). Learning-Based Online Optimization for Autonomous Mobility-on-Demand Fleet Control. INFORMS Journal on Computing. https://doi.org/10.1287/ijoc.2024.0637
- [W4411867253] Chen, K., Liu, J., Lyu, W., et al. (2025). A deep neural network approach for optimizing charging behavior for electric vehicle ride-hailing fleet. Scientific Reports. https://doi.org/10.1038/s41598-025-05953-7
- [W4417241830] Tresca, L., Schmidt, C., Harrison, J., et al. (2026). Robo-Taxi Fleet Coordination at Scale via Reinforcement Learning. IEEE Transactions on Control of Network Systems. https://doi.org/10.1109/tcns.2026.3691597
- [W7117587559] Zhou, W., Chen, H., Huang, P. Y., et al. (2025). Integrated Operation and Charging Controls for Ride-Sharing Electric Autonomous Mobility-on-Demand Systems. Journal of Intelligent and Connected Vehicles. https://doi.org/10.26599/jicv.2025.9210071
- [W850604540] Fagnant, D. J., Kockelman, K. M. (2015). Dynamic Ride-Sharing and Optimal Fleet Sizing for a System of Shared Autonomous Vehicles. Transportation Research Board 94th Annual Meeting.
- [W855132903] Zhang, R., Pavone, M. (2015). Control of robotic mobility-on-demand systems: A queueing-theoretical perspective. The International Journal of Robotics Research. https://doi.org/10.1177/0278364915581863
