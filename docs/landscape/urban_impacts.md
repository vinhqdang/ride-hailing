# Urban impacts of ride-hailing: congestion, emissions, transit and travel behaviour

## 1. Scope

**Themes covered:** `congestion_emissions` (81 works), `transit_interaction` (66 works), `travel_behavior_adoption` (79 works). After removing overlaps the three theme files contain 186 distinct works.

**Screening.** About 95 of the 186 works deal directly with the net urban effects of ride-hailing (VMT, congestion, emissions, transit, adoption, mode choice, MaaS and microtransit integration). The rest were set aside as off-topic for this cluster. They include operations and machine-learning papers on matching, pricing and repositioning (covered by other clusters), driver-labour and gig-economy studies, safety studies, and noise such as bike-share, e-scooters, air taxis, crowdshipping, food-delivery platforms, "Uber for tractors" and virtual residency interviews. Several high-citation papers in the corpus (e.g. Henao & Marshall; Diao et al.; Jenn; Hall et al.) have no abstract in the corpus. For these, claims are limited to what the paper's indexed abstract or bibliographic summary says, as retrieved from Semantic Scholar, IDEAS/RePEc or publisher listings. Claims that go beyond the text read are marked [inferred].

Three papers outside the corpus are cited. Each was confirmed in OpenAlex: W3135286377, W3120425722 and W4402535825.

---

## 2. State of knowledge

### 2.1 VMT and deadheading

- **Ride-hailing adds vehicle travel at the trip level.** Every study that accounts for mode replacement and empty miles finds that ride-hailing adds vehicle travel compared with what riders would otherwise have done.
  - **Denver:** a quasi-natural experiment in which the first author drove for the platforms measured deadheading, occupancy and mode replacement. It reports a distance-weighted occupancy of 1.3 without deadheading and 0.8 with it (Henao et al., 2018; W2890500601). The project report on this work gives about 83.5% more VMT than without ride-hailing; that figure comes from the report, not the journal abstract.
  - **Austin (RideAustin, about 1.5 million rides):** commuting to and from service areas accounts for 19% of ride-hailing VMT, and miles between rides add another 26%. The net energy effect is estimated at +41–90% over pre-ride-hailing personal travel (Wenzel et al., 2019; W2939265661).
  - **Five US markets, 2014–2020 data, including pooling:** ride-hail at least doubles VMT relative to riders' previous mode, from +97% in Chicago to +157% in Boston. The increase is driven by deadhead miles and by riders drawn from transit, walking and cycling. First- and last-mile use offsets it only modestly (Schaller, 2021; W3120008363).
  - **Santiago (survey-parameterised Monte Carlo):** VKT rises unless average occupancy increases substantially through pooling (Tirachini et al., 2019; W2917342162).
- **Deadheading is the single most consistent driver.**
  - In a Chengdu GPS comparison, Didi vehicles had shorter idle distances than street-hail taxis, with lower fuel use and emissions per occupied km, because dispatch replaces circling (Sui et al., 2019; W2939685422). App dispatch is therefore more efficient per trip than taxis. The net effect still depends on how much new and transit-substituting travel the service attracts.
  - Simulations agree that a larger idle fleet shortens waits but worsens network speed. A trip-based MFD simulation of a Chinese megacity found the congestion penalty nearly insensitive to willingness to share, and found parking management for idle vehicles effective (Beojone et al., 2020; W3039005520).

### 2.2 Congestion

- **San Francisco:** scraped TNC API data combined with travel times attribute most of the 2010–2016 growth in vehicle hours of delay to TNCs (+62% observed against +22% in a no-TNC counterfactual) (Erhardt et al., 2019; W2944707720).
- **US metro panels:**
  - Fixed-effect metro-level panels conclude that TNC entry intensified urban transport problems, with congestion growing mainly through longer congested periods (Diao et al., 2021; W3127314060).
  - A difference-in-differences design on Uber entry finds that congestion rises significantly in compact urban areas, with marginal evidence of a decrease in sprawling ones (Li et al., 2022; W2557047754).
- **Outside the US:** in three Indian cities, Google Maps trajectory data during driver strikes show travel times falling by 10.1–14.8% in the most congested regions at peak. The suggested mechanisms are less deadheading, substitution back to transit and freed shorter routes (Agarwal et al., 2023; W4317243206). This is the clearest non-US quasi-experimental estimate in the corpus.
- **Curb use is a distinct channel.** A causal-ML estimate for Manhattan finds that 100 additional pick-ups and drop-offs in a region reduce speed by about 3.7–4.5 mph (Liu et al., 2023; W4390274272).
- **Reviews:**
  - Systematic reviews conclude that empirical papers mostly find increased congestion, VMT and emissions, while theoretical papers point to reductions under pooling and electrification (Sheldon et al., 2024; W4392637608).
  - Effects depend on regulation, behaviour and access (Olayode et al., 2023; W4387834923).
  - Tirachini's international review concludes that more recent data tilt toward substitution of transit and added motorised traffic (Tirachini, 2019; W2987370842).

### 2.3 Emissions and electrification

- **Electrification lowers GHG per trip, but its gains depend on the grid and on usage.**
  - In California, the emissions benefit of an EV used for ride-hailing is about three times that of a privately used EV, because of high utilisation (Jenn, 2020; W3037454451).
  - A Chicago agent-based model estimates that full electrification cuts life-cycle GHG by 40–45%. It raises criteria-pollutant externalities by 6–11%, and adds deadheading to reach chargers, which raises congestion, crash and noise costs by 2–3% (Mohan et al., 2023; W4378953721).
  - Chinese studies show the benefit depends strongly on city grid emission factors (Zhang et al., 2024; W4403192793).
  - In Chinese cities, intensively used taxi BEVs show smaller gains than private BEVs (Lyu et al., 2024; W4390501744).
- **Pooling and high-capacity sharing reduce emissions in simulation:**
  - In an open-source agent-based model, capacities of 2, 4 and 6 cut ride-sourcing emissions by about 30%, 45% and 50% but congestion by only 3–5% (Chen et al., 2024; W4404120436).
  - In Beijing, optimised order matching cut fleet size by 25% (Chang et al., 2024; W4405120358).
  - In New York City, managed autonomous electric fleets cut fleet size and empty cruising (Zeng et al., 2024; W4391968884).
- **These are optimisation or simulation results under assumed demand. None is an observed market outcome.**

### 2.4 Pooling: technical potential against realised behaviour

- **Theory:** MFD-equilibrium models show that pooling can lower time costs for both riders and background traffic, with the matching window as a key lever (Ke et al., 2020; W3102889773).
- **Data:** Chicago trip records show economies of scale in ridesplitting, where more shared requests mean shorter detours and higher match rates (Liu et al., 2023; W4367841100).
- **Uptake is limited by preferences:**
  - Respondents need large discounts to pool or to ride in driverless vehicles, citing safety and strangers (Sheldon et al., 2023; W4390065117).
  - Negative social interactions deter more than positive ones attract (Sarriera et al., 2017; W2752400975).
  - Privacy concerns and low density deter pooled adoption in Dallas–Fort Worth (Lavieri et al., 2019; W2951739454).
  - In Chicago, cost dominates willingness to share (Li, 2023; W4313681109).
- **Policy and pricing can shift the mix:**
  - Chicago's 2020 TNC congestion charge cut single-occupant pickups by 11% and raised shared pickups by 16.4%, with a downtown price elasticity of about −0.48. The pooling response was weaker on the South Side (Zheng et al., 2023; W4323349853).
  - Widening the price gap between solo and pooled rides is shown to be both revenue-optimal and VMT-reducing in a US choice experiment (Naumov et al., 2023; W4307101873).
  - In a structural model, shortening walking distance to shuttle stops delivers 40% of the effect of a congestion surcharge (Arora et al., 2023; W4389386758).

### 2.5 Transit: substitution and complementarity

- **Average effects differ in sign across studies:**
  - Staggered Uber entry across US metros raised ridership for the average agency by about 5% after two years, more in larger cities and for smaller agencies (Hall et al., 2018; W2747193592).
  - The same design separated by mode finds bus use falls while commuter rail rises (Babar et al., 2020; W3122906089).
  - A 215-MSA decomposition attributes a 10% fall in bus ridership in 2012–2018 to ride-hailing, the largest single factor, with a 10% fall in rail ridership in mid-sized metros but little effect in the largest (Erhardt et al., 2022; W4280545392).
  - Route-level San Francisco data find a net bus decline of about 10% and no significant effect on light rail (Erhardt et al., 2021; W3135286377).
  - A 25-city North American panel finds Uber presence positively but not significantly associated with ridership. Bus service kilometres and car ownership dominate (Boisjoly et al., 2018; W2853282159).
  - US urban-area DiD finds no significant average transit effect, with heterogeneity: larger losses in higher-income and childless areas (Ward et al., 2021; W3120425722).
- **Trip-level evidence leans toward substitution:**
  - In San Francisco in 2014, at least half of ridesourcing trips replaced modes other than taxi, including transit (Rayle et al., 2015; W2133731173).
  - In Santiago, 11 riders substitute transit for every one who combines with it (Tirachini et al., 2019; W2963858235).
  - An intercept survey in Boston addressed the same substitution question (Gehrke et al., 2019; W2910433735).
  - In Ghana, ride-hailing replaced taxis (51%) and public transport (36%), with weak multimodal integration (Acheampong et al., 2020; W3017338266).
  - In Toronto, ride-hailing acts as both substitute and supplement depending on trip time, purpose and location, judged against the travel time of the fastest transit alternative (Young et al., 2019; W2998673126).
  - Toronto household-survey data found ride-hailing too small to move aggregate ridership, while it corresponded to lower taxi use in specific segments (Young et al., 2018; W2903890472).
- **Complementarity appears in specific niches:**
  - Commuter rail (Babar et al., 2020; W3122906089).
  - Motorcycle ride-hailing feeding urban rail in Bangkok (Thaithatkul et al., 2023; W4313594474).
  - First and last mile at intercity hubs in Yogyakarta (Widiastuti et al., 2024; W4393392815).
  - First-mile feeders for trips longer than 30 minutes in Rio de Janeiro, though the access gains go mostly to high-income groups because of fares (Pereira et al., 2023; W4388888799).
  - In California households, frequent users are more likely to use transit, while occasional use correlates with higher household VMT (Tian et al., 2023; W4382935573).

### 2.6 Adoption, users and mode choice

- **Who uses ride-hailing:** early adopters are young, educated, higher-income, urban and technology-oriented.
  - Seven US cities (Clewlow et al., 2017; W2966429551).
  - 2017 NHTS, which also shows lower adoption among African American individuals (Sikder, 2019; W2955886345).
  - Older adults, where adoption and frequency have different determinants and carless seniors are frequent users once they adopt (Mitra et al., 2019; W2921878472).
  - Madrid, where environmental consciousness lowers frequency in a transit-rich setting (Gómez et al., 2021; W3197308770).
  - In Spain, psychological constructs drive the choice between taxi, e-hailing and ride-hailing (Vega-Gonzalo et al., 2023; W4316344973).
- **Where it is used:** ride-hailing provides car access in suburban and low-income neighbourhoods of Los Angeles where household cars are scarce. Users without smartphones or bank accounts are excluded (Brown, 2019; W2947910723).
  - Demand depends on the built environment, with strong spatial non-stationarity (Yu et al., 2019; W2914285535).
- **Global South patterns differ:** motorcycle ride-hailing, essential trips by lower-income groups and car-based use for longer trips in Yogyakarta (Muchlisin et al., 2024; W4398763463), and heavy reliance on ride-hailing in central Jakarta (Benita, 2023; W4386008214).
- **Methods are moving toward demand models that fuse data sources:** a disaggregate Chicago model combining a household survey with TNC trip records, with corrections for sampling and for endogeneity from surge pricing and supply (Krueger et al., 2023; W4379793025).

### 2.7 Car ownership and longer-run effects

- **State and urban-area estimates point in opposite directions:**
  - A US state-level DiD finds TNC entry lowered per-capita registrations by 3% (Ward et al., 2019; W2979845081).
  - The same group's urban-area study finds a 0.7% increase, larger in car-dependent areas (Ward et al., 2021; W3120425722).
- **Other evidence:**
  - After the 2016 Austin suspension, a large share of former users shifted to personal vehicles and some bought cars. This rests on a non-random sample of former users (Hampshire et al., 2017; W2624617992).
  - A large Didi-platform survey covers both short-run mode choice and car-purchase intentions in China (Tang et al., 2019; W2921432939).
- **Land use:** evidence is thin. One staggered-entry study reports that amenities such as restaurants spread into previously hard-to-reach locations and that rents rise there (Gorback, 2026; W4402535825). These findings are as described in the working-paper versions.

### 2.8 Integration with public transport: MaaS and microtransit

- **Design studies show integration can help when it replaces weak fixed routes or extends catchments:**
  - Replacing low-ridership bus lines with ridesourcing slightly raised predicted ridership and cut costs in Ann Arbor. Transfers were the main deterrent (Yan et al., 2018; W2886864340).
  - Line-based on-demand feeders beside fixed bus lines cut total costs by more than 10% in Santiago and Berlin simulations (Fielbaum et al., 2024; W4403975404).
  - Suburban respondents valued transit-integrated ridesourcing similarly to fixed-route transit (Terry et al., 2023; W4382813559).
  - Suburban microtransit in Minneapolis–St Paul reached vulnerable riders without drawing riders from fixed routes (Liezenga et al., 2024; W4393204727).
  - In Curitiba, 60% of taxi trips could serve as BRT first or last mile (Medeiros et al., 2023; W4388463921).
  - Equilibrium and scheduling models: (Liu et al., 2023; W4384926676), (Raghunathan et al., 2023; W4389195844), (Liu et al., 2018; W2805024659).
- **Risks:**
  - In a Berlin market model, autonomous ride-hailing could take 7–80% of trips from transit depending on policy (Lanzetti et al., 2023; W3198110449).
  - Unregulated automated mobility-on-demand raises network congestion and VKT in Singapore (Oh et al., 2020; W3038029784; Basu et al., 2018; W2802038282).
  - MaaS bundles that include car-based services can increase car use. Evidence is mostly cross-sectional (An et al., 2025; W4414713242).
  - UK MaaS perceptions predict intentions to substitute transit trips with car-centric services (Alyavina et al., 2024; W4392374696).
  - Jakarta MaaS acceptance is high at the stated-intention stage (Sunitiyoso et al., 2025; W4412045442).
- **Early framing of first- and last-mile potential:** (Shaheen et al., 2016; W2561641272), (Shaheen et al., 2018; W2872332010).

---

## 3. Dominant methods and data

| Method | Typical data | Examples | Known weaknesses |
|---|---|---|---|
| Staggered-entry difference-in-differences or event study across metros or states | Press-dated entry, FTA/NTD ridership, INRIX/TTI congestion, registrations | W2747193592, W3122906089, W2557047754, W2979845081, W3120425722, W3127314060 | Entry timing is endogenous to city growth; entry dates are a crude dose with no measure of intensity; parallel trends are fragile in the 2010s (gas prices, telework, bus service cuts); recent work shows two-way fixed-effects bias under staggered timing [inferred: not tested in these papers]; aggregate units hide within-city mechanisms |
| Counterfactual network or decomposition models | Scraped API supply, travel-time data, travel demand models | W2944707720, W4280545392, W3135286377 | Rely on modelled counterfactuals; scraping is no longer possible for most platforms; attribution depends on model structure |
| Natural experiments from service interruptions | Strikes, suspensions | W4317243206, W2624617992 | Short-run, partial-equilibrium effects; behaviour during a temporary shock differs from long-run adjustment |
| Trip-level accounting of VMT | Driver logs, regulator trip data (Chicago, NYC, RideAustin), intercept surveys | W2890500601, W2939265661, W3120008363 | Self-reported counterfactual mode; small or selected driver samples (one driver in Denver); deadheading between platforms not observed |
| Intercept, household and stated-preference surveys with discrete choice, ordered logit, GSEM or PLS-SEM | NHTS, regional surveys, online panels | W2966429551, W2951739454, W3017338266, W3197308770, W4390065117 | Cross-sectional; self-selection; stated intentions; marketing-style PLS-SEM studies of "loyalty" add little causal content |
| Agent-based and MFD simulation | Taxi or TNC trip records, synthetic populations | W3039005520, W3038029784, W4378953721, W4404120436 | Fixed or loosely calibrated demand; rarely validated against observed market outcomes; operator behaviour assumed benevolent |
| Life-cycle and emissions accounting | Trajectory data, grid factors | W3037454451, W4403192793, W2939685422 | Usually ignores induced demand and mode shift; per-km results sometimes reported as system-level benefits |

The cross-cutting weakness is data access. City trip-record mandates (Chicago, NYC, Austin, California) produce most of the micro evidence, so the research map follows whichever regulators have mandated data release.

---

## 4. Contradictions and unresolved debates

1. **Transit: complement or substitute?**
   - Complement on average: Hall et al. (2018; W2747193592), and the positive though non-significant association in Boisjoly et al. (2018; W2853282159).
   - Substitute: Erhardt et al. (2022; W4280545392), Erhardt et al. (2021; W3135286377) and the trip-level surveys (W2963858235, W2133731173, W3017338266).
   - Mixed results that depend on mode: Babar et al. (2020; W3122906089), Ward et al. (2021; W3120425722).
   - Possible explanations, untested: different study periods (early entry 2012–2015 against maturity 2015–2018), different outcome units (agency against MSA against route), and different dose measures (entry dummy against TNC trip volume) [inferred]. No study reconciles these on a common dataset.
2. **Congestion: efficiency gains or induced demand?**
   - An early working-paper version on Uber entry is indexed with the conclusion that congestion decreased (Li et al., 2016; W3202055602; per indexed summary). The published version finds increases in compact areas and possible decreases in sprawl (Li et al., 2022; W2557047754).
   - San Francisco and India show large increases (W2944707720, W4317243206).
   - Systematic reviews disagree in emphasis: mixed per Olayode et al. (2023; W4387834923), mostly negative empirically per Sheldon et al. (2024; W4392637608).
3. **Car ownership.** A 3% decrease at state level (W2979845081) against a 0.7% increase at urban-area level (W3120425722), from overlapping authors using similar methods. Survey evidence from Austin points to latent car dependence (W2624617992). The sign may depend on baseline car dependence and on drivers buying vehicles to work [inferred].
4. **Electrification and pooling.**
   - Optimistic simulation results (W4404120436, W4391968884, W3102889773) set against observed low pooling and behavioural barriers (W3120008363, W4390065117).
   - Electrification is not unambiguously beneficial: criteria pollutants and charging deadheading rise (W4378953721), and the result depends on the grid (W4403192793).
5. **Per-trip efficiency against system effect.** Dispatch reduces empty cruising compared with taxis (W2939685422), yet the system-level VMT effect is positive (W3120008363). Both hold. They answer different counterfactuals (taxi trip against the rider's prior mode), and the literature often conflates them.
6. **Who benefits from integration.** Microtransit reaches vulnerable riders (W4393204727) and ride-hailing reaches car-scarce neighbourhoods (W2947910723). However, the accessibility gains from ride-hailing used with transit go mostly to the affluent without fare subsidies (W4388888799), and Chicago's congestion charge induced less pooling on the South Side (W4323349853).

---

## 5. Open problems (ranked)

### P1. A causal, general-equilibrium estimate of net VMT and congestion that reconciles the conflicting literatures

- **Problem statement:** Estimate the net effect of ride-hailing on regional VMT, delay and emissions with a credible counterfactual. The estimate must include deadheading, mode substitution, induced trips, background-traffic responses and car-ownership feedback, and must explain why existing studies get opposite signs.
- **Why it matters:** Cities are setting caps, congestion charges and curb policy on contested evidence. Scientifically, it decides whether app-based dispatch efficiency can ever outweigh induced demand.
- **Evidence of the gap:**
  - Trip-level accounting shows VMT doubling (W3120008363, W2890500601, W2939265661), but holds background traffic fixed.
  - Metro DiD studies give mixed signs (W2557047754, W3127314060, W2979845081).
  - The best counterfactual network study is from a single city with scraped data that can no longer be collected (W2944707720).
  - Reviews explicitly call for closing the gap between observed and predicted impacts (W4392637608).
- **Why it is hard:**
  - Endogenous entry and intensity, and confounding trends (telework, bus service cuts, gas prices).
  - Platform trip data are proprietary, and cross-platform deadheading cannot be seen in single-platform data.
  - Congestion responds non-linearly (MFD) and through induced background traffic.
- **Promising directions:**
  - Harmonise regulator trip records (Chicago, NYC, California CPUC, São Paulo, where available) with probe-speed data, and use continuous intensity measures with heterogeneity-robust staggered DiD.
  - Exploit discontinuities from policy shocks: Chicago's 2020 congestion charge (W4323349853), NYC congestion pricing, driver caps, and strikes as in W4317243206.
  - Structural models that embed an MFD in a spatial equilibrium of mode choice and fleet supply, estimated on these shocks (speculative).
- **Data / testbeds needed:** A multi-city panel of trip records that includes deadhead segments, probe speeds, transit APC data and vehicle registrations, with a shared protocol for pre-registered designs.
- **Size:** multi-group program.

### P2. Explaining heterogeneity in transit substitution and complementarity across cities, modes and time

- **Problem statement:** Identify the mechanisms (transit service level, fare, network form, density, trip purpose, time of day, maturity of the market) that determine whether ride-hailing adds or removes transit riders. Then predict the sign for a city not yet studied.
- **Why it matters:** Transit agencies must decide whether to partner with, regulate or compete with platforms. Bus ridership losses near 10% (W4280545392, W3135286377) affect fare-box revenue and the case for keeping service.
- **Evidence of the gap:**
  - Studies of similar US data reach opposite averages (W2747193592, W3122906089, W4280545392, W2853282159).
  - Trip-level work shows both effects coexist (W2998673126, W4382935573), but no study links trip-level mechanisms to aggregate outcomes.
  - Non-US evidence is mostly cross-sectional surveys (W2963858235, W3017338266, W4313594474).
- **Why it is hard:**
  - Ridership is jointly determined with service changes, often made in response to ridership loss.
  - Substitution is defined against a counterfactual trip that cannot be observed.
  - The main effect is likely heterogeneous and dynamic, while the average may be near zero.
- **Promising directions:**
  - Causal ML for heterogeneous treatment effects (causal forests, double ML) on route-by-hour ride-hailing intensity matched to APC data.
  - Matching each ride-hailing trip with a transit alternative at scale, extending W2998673126 and W4388888799, to build a "substitutability index" that predicts aggregate responses.
  - Comparative designs that pair a US city with cities in Europe, Latin America and Asia with high transit mode shares (speculative).
- **Data / testbeds needed:** Stop- or route-level APC and smart-card data linked to TNC trip records with origin–destination resolution, from at least 10 cities on three continents.
- **Size:** multi-group program.

### P3. Long-run effects on car ownership, residential location and land use

- **Problem statement:** Determine how sustained ride-hailing availability changes household vehicle holdings, the location choices of households and firms, parking supply and urban form over 5–15 years.
- **Why it matters:** Long-run effects may dominate short-run VMT effects. Fewer cars and less parking could shift cities toward lower car dependence, or induced car purchases by drivers could reinforce it. Tirachini's review lists car ownership as the key missing long-run assessment (W2987370842).
- **Evidence of the gap:**
  - Opposite-signed ownership estimates (W2979845081 against W3120425722).
  - Survey-only evidence from Austin and China (W2624617992, W2921432939).
  - A single study on amenity redistribution (W4402535825).
  - Ride-hailing's association with constrained off-street parking (W2947910723) is cross-sectional.
- **Why it is hard:**
  - Slow outcomes in which many concurrent trends move together (telework after COVID, e-commerce).
  - Household panels with ride-hailing exposure are rare (W2853282159 and W4321354518 are aggregate or repeated cross-sections).
  - Driver vehicle purchases mix supply-side and demand-side effects.
- **Promising directions:**
  - Linking vehicle registration microdata with platform driver registries to separate purchases by drivers from purchases by riders.
  - Longitudinal household panels (national travel-survey panels, smartphone panels).
  - Land-use and transport interaction models (e.g. UrbanSim-type) calibrated to observed amenity and rent responses (speculative).
  - Using exits and bans (Austin 2016, market exits in Europe and Asia) as reverse experiments.
- **Data / testbeds needed:** Registration microdata, property and parking-permit records, and household panels spanning entry and maturity in several countries.
- **Size:** multi-group program.

### P4. Generalisable evidence beyond the US and China: the Global South, Europe and two-wheeler markets

- **Problem statement:** Establish whether the US-derived findings (VMT increase, bus substitution, a young and affluent user base) hold where ride-hailing is dominated by motorcycles, full-time drivers, informal transit (minibuses, mototaxis) and low car ownership, or by strong transit and regulation as in Europe.
- **Why it matters:** Most growth and most of the people affected are in South and Southeast Asia, Africa and Latin America. Policy transferred from San Francisco evidence may be wrong there.
- **Evidence of the gap:**
  - The only quasi-experimental non-US congestion estimate is from India (W4317243206), which explicitly notes that prior work was exclusively US-based.
  - Global South studies are largely cross-sectional surveys: Ghana (W3017338266), Yogyakarta (W4398763463, W4393392815), Jakarta (W4386008214), Bangkok (W4313594474).
  - Several are marketing-style loyalty studies with little transport content.
  - European evidence is thin; Madrid is described as nearly the only case (W3197308770).
  - Substitution of informal transit is almost unmeasured [inferred from absence in corpus].
- **Why it is hard:**
  - No mandated trip-data release.
  - Informal modes are absent from official statistics.
  - Motorcycle traffic is poorly represented in standard congestion and emission models.
  - Multi-homing drivers.
- **Promising directions:**
  - Probe-speed natural experiments (strikes, bans, platform exits) as in W4317243206.
  - Partnerships with super-app platforms (Grab, Gojek, Bolt) under data-sharing agreements.
  - Smartphone-based travel diaries.
  - Traffic and emission models calibrated for two-wheelers.
- **Data / testbeds needed:** A multi-city Global South panel covering Jakarta, Lagos, Nairobi, Bogotá, Dhaka and Ho Chi Minh City (probe speeds, platform trip aggregates, informal transit counts), and comparable EU city data.
- **Size:** multi-group program, approaching a grand challenge.

### P5. Designing and evaluating public-transport integration (microtransit, feeders, MaaS) with causal field evidence

- **Problem statement:** Determine under which network, density and fare conditions on-demand services integrated with transit (feeders, route replacement, MaaS bundles) increase total transit use and reduce car VMT at acceptable subsidy per rider, and how to design them to that end.
- **Why it matters:** Agencies are spending public money on microtransit and MaaS pilots. Integration is the main policy lever for turning ride-hailing from a competitor into a complement.
- **Evidence of the gap:**
  - Strong design and simulation work (W4403975404, W4384926676, W4389195844, W2805024659).
  - Stated-preference studies (W2886864340, W4382813559, W4412045442).
  - Single-site evaluations (W4393204727, W4388463921).
  - The MaaS review notes most studies are cross-sectional and that car-based bundles can increase car use (W4414713242, W4392374696).
  - Randomised or quasi-experimental evaluations of integration are absent from the corpus.
- **Why it is hard:**
  - Pilots are small, short and placed where they will succeed.
  - Outcomes such as car trips avoided need individual tracking.
  - Fare integration involves several operators and data silos.
  - Benefits may go mostly to high-income users without subsidies (W4388888799).
- **Promising directions:**
  - Randomised staggered roll-out of feeder zones or fare-integration offers.
  - Synthetic-control evaluation of pilots against untreated zones.
  - Joint optimisation of fixed routes and on-demand services with an endogenous mode-choice model calibrated from pilot data.
  - Pricing that favours low-emission bundle components (W4414713242).
- **Data / testbeds needed:** Agency microtransit logs, smart-card transfer data, and panel surveys of participants and controls.
- **Size:** PhD-thesis per design question; multi-group program for a cross-agency evaluation network.

### P6. Closing the gap between simulated pooling, electrification and automation benefits and realised behaviour

- **Problem statement:** Build models of pooling and electrified or autonomous fleets in which demand, sharing willingness, operator incentives and charging deadheading are estimated from behaviour, not assumed. Validate them against observed market outcomes.
- **Why it matters:** Policy is being shaped by large simulated benefits (30–50% emission cuts, 25–40% fleet reductions), while observed pooling stayed low and was driven by subsidies.
- **Evidence of the gap:**
  - Simulation results: W4404120436, W4405120358, W4391968884, W3102889773.
  - Behavioural barriers: W4390065117, W2752400975, W2951739454.
  - Observed pooling did not offset VMT (W3120008363).
  - Electrification adds deadheading and criteria pollutants (W4378953721).
  - Unregulated automated mobility-on-demand worsens congestion in simulation (W3038029784, W3198110449).
- **Why it is hard:**
  - Simulations need behaviour under prices and technologies that do not yet exist at scale.
  - Profit-maximising operators do not adopt socially optimal matching windows.
  - Validation data from robotaxi deployments are controlled by firms.
- **Promising directions:**
  - Use scale-effect evidence (W4367841100) and price experiments (W4323349853, W4307101873) to calibrate pooling demand.
  - Model operator incentives explicitly.
  - Benchmark simulators against held-out city data.
  - Monitor robotaxi deployments for VMT and deadheading as data are released (speculative).
- **Data / testbeds needed:** Open benchmark cities with trip records (e.g. Chicago) plus held-out validation periods. Robotaxi fleet telemetry under regulator access.
- **Size:** multi-group program.

### P7. Distributional incidence of ride-hailing impacts and of the policies used to curb them

- **Problem statement:** Quantify who gains access and who bears the costs (congestion, transit service cuts, pollution, charges) across income, race, age and disability, and how congestion charges, caps and integration subsidies shift that incidence.
- **Why it matters:** Policies that curb VMT may cut access for car-scarce, older or disabled users who depend on ride-hailing (W2947910723, W2921878472). Losses in transit ridership can trigger service cuts that hit transit-dependent riders hardest.
- **Evidence of the gap:**
  - Adoption gaps by race and income (W2955886345).
  - Access gains concentrated among the affluent (W4388888799).
  - Weaker pooling response on Chicago's South Side (W4323349853).
  - Welfare analysis of ride-hailing remains undone (W2987370842).
  - A disaggregate model offers a welfare tool (W4379793025) but has not been applied to distributional questions.
- **Why it is hard:**
  - Trip records are anonymised to tract level.
  - Exposure to externalities needs fine-grained traffic and pollution modelling.
  - Welfare requires credible demand elasticities by group.
- **Promising directions:**
  - Combine disaggregate choice models (W4379793025) with spatial exposure models.
  - Accessibility measures that account for both time and money (W4388888799).
  - Evaluate incidence of the NYC and Chicago congestion charges by origin neighbourhood.
- **Data / testbeds needed:** Trip records with demographic linkage at the tract level, transit service-change histories, and pollution monitoring.
- **Size:** PhD-thesis.

---

## 6. Key references

- [W3017338266] Ransford A. Acheampong, Alhassan Siiba, Dennis Kwadwo Okyere et al. (2020). Mobility-on-demand: An empirical study of internet-based ride-hailing adoption factors, travel characteristics and mode substitution effects. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2020.102638
- [W4317243206] Saharsh Agarwal, Deepa Mani, Rahul Telang (2023). The Impact of Ride-Hailing Services on Congestion: Evidence from Indian Cities. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2022.1158
- [W4392374696] Elena Alyavina, Alexandros Nikitas, Eric Tchouamou Njoya (2024). Mobility-as-a-Service and unsustainable travel behaviour: Exploring the car ownership and public transport trip replacement side-effects of the MaaS paradigm. Transport Policy. https://doi.org/10.1016/j.tranpol.2024.03.001
- [W4414713242] Chengyuan An, Jiawei Shen (2025). Assessing the impact of Mobility-as-a-Service (MaaS) on sustainable urban travel behaviors: a systematic literature review. Frontiers in Sustainable Cities. https://doi.org/10.3389/frsc.2025.1645488
- [W4389386758] Kashish Arora, Fanyin Zheng, Karan Girotra (2023). Private vs. Pooled Transportation: Customer Preference and Design of Green Transport Policy. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2022.0569
- [W3122906089] Yash Babar, Gordon Burtch (2020). Examining the Heterogeneous Impact of Ride-Hailing Services on Public Transit Use. Information Systems Research. https://doi.org/10.1287/isre.2019.0917
- [W2802038282] Rounaq Basu, Andrea Araldo, Aditya Prakash et al. (2018). Automated Mobility-on-Demand vs. Mass Transit: A Multi-Modal Activity-Driven Agent-Based Simulation Approach. Transportation Research Record. https://doi.org/10.1177/0361198118758630
- [W4386008214] Francisco Benita (2023). Exploring non-mandatory travel behavior in Jakarta City: Travel time, trip frequency, and socio-demographic influences. Transportation Research Interdisciplinary Perspectives. https://doi.org/10.1016/j.trip.2023.100896
- [W3039005520] Caio Vitor Beojone, Nikolas Geroliminis (2020). On the inefficiency of ride-sourcing services towards urban congestion. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2020.102890
- [W2853282159] Geneviève Boisjoly, Emily Grisé, Meadhbh Maguire et al. (2018). Invest in the ride: A 14 year longitudinal analysis of the determinants of public transport ridership in 25 North American cities. Transportation Research Part A Policy and Practice. https://doi.org/10.1016/j.tra.2018.07.005
- [W2947910723] Anne Brown (2019). Redefining Car Access: Ride-Hail Travel and Use in Los Angeles. Journal of the American Planning Association. https://doi.org/10.1080/01944363.2019.1603761
- [W4405120358] Ximing Chang, Jianjun Wu, Zifan Kang et al. (2024). Estimating emissions reductions with carpooling and vehicle dispatching in ridesourcing mobility. npj Sustainable Mobility and Transport. https://doi.org/10.1038/s44333-024-00015-3
- [W4404120436] Wang Chen, Jintao Ke, Xiqun Michael Chen (2024). Quantifying traffic emission reductions and traffic congestion alleviation from high-capacity ride-sharing. Transportmetrica B Transport Dynamics. https://doi.org/10.1080/21680566.2024.2423235
- [W2966429551] Regina Clewlow, Gouri Shankar Mishra (2017). Disruptive Transportation: The Adoption, Utilization, and Impacts of Ride-Hailing in the United States. RePEc: Research Papers in Economics.
- [W3127314060] Mi Diao, Hui Kong, Jinhua Zhao (2021). Impacts of transportation network companies on urban mobility. Nature Sustainability. https://doi.org/10.1038/s41893-020-00678-z
- [W2944707720] Gregory D. Erhardt, Sneha Roy, Drew Cooper et al. (2019). Do transportation network companies decrease or increase congestion? Science Advances. https://doi.org/10.1126/sciadv.aau2670
- [W4280545392] Gregory D. Erhardt, Jawad Mahmud Hoque, Vedant S. Goyal et al. (2022). Why has public transit ridership declined in the United States? Transportation Research Part A Policy and Practice. https://doi.org/10.1016/j.tra.2022.04.006
- [W3135286377] Gregory D. Erhardt, Richard Alexander Mucci, Drew Cooper et al. (2021). Do transportation network companies increase or decrease transit ridership? Empirical evidence from San Francisco. Transportation. https://doi.org/10.1007/s11116-021-10178-4
- [W4403975404] Andrés Fielbaum, Alejandro Tirachini, Javier Alonso–Mora (2024). Improving public transportation via line-based integration of on-demand ridepooling. Transportation Research Part A Policy and Practice. https://doi.org/10.1016/j.tra.2024.104289
- [W2910433735] Steven R. Gehrke, Alison Felix, Timothy G. Reardon (2019). Substitution of Ride-Hailing Services for More Sustainable Travel Options in the Greater Boston Region. Transportation Research Record. https://doi.org/10.1177/0361198118821903
- [W3197308770] Juan Gómez, Álvaro Aguilera-García, Felipe F. Dias et al. (2021). Adoption and frequency of use of ride-hailing services in a European city: The case of Madrid. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2021.103359
- [W4402535825] Caitlin Gorback (2026). Ridesharing and the redistribution of economic activity. Journal of Urban Economics. https://doi.org/10.1016/j.jue.2026.103905
- [W2747193592] Jonathan D. Hall, Craig Palsson, Joseph Price (2018). Is Uber a substitute or complement for public transit? Journal of Urban Economics. https://doi.org/10.1016/j.jue.2018.09.003
- [W2624617992] Robert Cornelius Hampshire, Chris Simek, Tayo Fabusuyi et al. (2017). Measuring the Impact of an Unanticipated Suspension of Ride-Sourcing in Austin, Texas. SSRN Electronic Journal. https://doi.org/10.2139/ssrn.2977969
- [W2890500601] Alejandro Henao, Wesley E. Marshall (2018). The impact of ride-hailing on vehicle miles traveled. Transportation. https://doi.org/10.1007/s11116-018-9923-2
- [W3037454451] Alan T. Jenn (2020). Emissions benefits of electric vehicles in Uber and Lyft ride-hailing services. Nature Energy. https://doi.org/10.1038/s41560-020-0632-7
- [W3102889773] Jintao Ke, Hai Yang, Zhengfei Zheng (2020). On ride-pooling and traffic congestion. Transportation Research Part B Methodological. https://doi.org/10.1016/j.trb.2020.10.003
- [W4379793025] Rico Krueger, Michel Bierlaire, Prateek Bansal (2023). A data fusion approach for ride-sourcing demand estimation: A discrete choice model with sampling and endogeneity corrections. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2023.104180
- [W3198110449] Nicolas Lanzetti, Maximilian Schiffer, Michael Ostrovsky et al. (2023). On the Interplay Between Self-Driving Cars and Public Transportation. IEEE Transactions on Control of Network Systems. https://doi.org/10.1109/tcns.2023.3338248
- [W2951739454] Patrícia Sauri Lavieri, Chandra R. Bhat (2019). Investigating objective and subjective factors influencing the adoption, frequency, and characteristics of ride-hailing trips. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2019.05.037
- [W2557047754] Ziru Li, Chen Liang, Yili Hong et al. (2022). How Do On-demand Ridesharing Services Affect Traffic Congestion? The Moderating Role of Urban Compactness. Production and Operations Management. https://doi.org/10.1111/poms.13530
- [W3202055602] Ziru Li, Yili Hong, Zhongju Zhang (2016). Do Ride-Sharing Services Affect Traffic Congestion? An Empirical Study of Uber Entry. SSRN Electronic Journal. https://doi.org/10.2139/ssrn.2838043
- [W4313681109] Ziqi Li (2023). Leveraging explainable artificial intelligence and big trip data to understand factors influencing willingness to ridesharing. Travel Behaviour and Society. https://doi.org/10.1016/j.tbs.2022.12.006
- [W4393204727] Alma M. Liezenga, Trivik Verma, Jerome R. Mayaud et al. (2024). The first mile towards access equity: Is on-demand microtransit a valuable addition to the transportation mix in suburban communities? Transportation Research Interdisciplinary Perspectives. https://doi.org/10.1016/j.trip.2024.101071
- [W4390274272] Xiaohui Liu, Sean Qian, Hock-Hai Teo et al. (2023). Estimating and Mitigating the Congestion Effect of Curbside Pick-ups and Drop-Offs: A Causal Inference Approach. Transportation Science. https://doi.org/10.1287/trsc.2022.0195
- [W4367841100] Hao Liu, Saipraneeth Devunuri, Lewis Lehe et al. (2023). Scale effects in ridesplitting: A case study of the City of Chicago. Transportation Research Part A Policy and Practice. https://doi.org/10.1016/j.tra.2023.103690
- [W4384926676] Bing Liu, Yuxiong Ji, Oded Cats (2023). Integrating ride-hailing services with public transport: a stochastic user equilibrium model for multimodal transport systems. Transportmetrica A Transport Science. https://doi.org/10.1080/23249935.2023.2236240
- [W2805024659] Yang Liu, Prateek Bansal, Ricardo A. Daziano et al. (2018). A framework to integrate mode choice in the design of mobility-on-demand systems. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2018.09.022
- [W4390501744] Wenjing Lyu, Ying Hu, Liu Jin et al. (2024). Impact of battery electric vehicle usage on air quality in three Chinese first-tier cities. Scientific Reports. https://doi.org/10.1038/s41598-023-50745-6
- [W4388463921] Rafael Milani Medeiros, Fábio Duarte, Iva Bojić et al. (2023). Merging transport network companies and taxis in Curitiba's BRT system. Public Transport. https://doi.org/10.1007/s12469-023-00342-7
- [W2921878472] Suman Kumar Mitra, Youngeun Bae, Stephen G. Ritchie (2019). Use of Ride-Hailing Services among Older Adults in the United States. Transportation Research Record. https://doi.org/10.1177/0361198119835511
- [W4378953721] Aniruddh Mohan, Matthew Bruchon, Jeremy J. Michalek et al. (2023). Life Cycle Air Pollution, Greenhouse Gas, and Traffic Externality Benefits and Costs of Electrifying Uber and Lyft. Environmental Science & Technology. https://doi.org/10.1021/acs.est.2c07030
- [W4398763463] Muchlisin Muchlisin, Jaime Soza-Parra, Yusak Octavius Susilo et al. (2024). Unraveling the travel patterns of ride-hailing users: A latent class cluster analysis across income groups in Yogyakarta, Indonesia. Travel Behaviour and Society. https://doi.org/10.1016/j.tbs.2024.100836
- [W4307101873] Sergey Naumov, David R. Keith (2023). Optimizing the economic and environmental benefits of ride-hailing and pooling. Production and Operations Management. https://doi.org/10.1111/poms.13905
- [W3038029784] Simon Oh, Ravi Seshadri, Carlos Lima Azevedo et al. (2020). Assessing the impacts of automated mobility-on-demand through agent-based simulation: A study of Singapore. Transportation Research Part A Policy and Practice. https://doi.org/10.1016/j.tra.2020.06.004
- [W4387834923] Isaac Oyeyemi Olayode, Alessandro Gaetano Severino, Frimpong Justice Alex et al. (2023). Systematic review on the evaluation of the effects of ride-hailing services on public road transportation. Transportation Research Interdisciplinary Perspectives. https://doi.org/10.1016/j.trip.2023.100943
- [W4388888799] Rafael H. M. Pereira, Daniel Herszenhut, Marcus Saraiva et al. (2023). Ride-hailing and transit accessibility considering the trade-off between time and money. Cities. https://doi.org/10.1016/j.cities.2023.104663
- [W4389195844] Arvind U. Raghunathan, David J. Bergman, John Hooker et al. (2023). Seamless Multimodal Transportation Scheduling. INFORMS Journal on Computing. https://doi.org/10.1287/ijoc.2019.0163
- [W2133731173] Lisa Rayle, Danielle Dai, Nelson D. Chan et al. (2015). Just a better taxi? A survey-based comparison of taxis, transit, and ridesourcing services in San Francisco. Transport Policy. https://doi.org/10.1016/j.tranpol.2015.10.004
- [W2752400975] Javier Morales Sarriera, Germán Escovar Álvarez, Kelly Blynn et al. (2017). To Share or Not to Share: Investigating the Social Aspects of Dynamic Ridesharing. Transportation Research Record. https://doi.org/10.3141/2605-11
- [W3120008363] Bruce Schaller (2021). Can sharing a ride make for less traffic? Evidence from Uber and Lyft and implications for cities. Transport Policy. https://doi.org/10.1016/j.tranpol.2020.12.015
- [W2561641272] Susan Shaheen, Nelson D. Chan (2016). Mobility and the Sharing Economy: Potential to Facilitate the First- and Last-Mile Public Transit Connections. Built Environment. https://doi.org/10.2148/benv.42.4.573
- [W2872332010] Susan Shaheen, Adam P. Cohen (2018). Shared ride services in North America: definitions, impacts, and the future of pooling. Transport Reviews. https://doi.org/10.1080/01441647.2018.1497728
- [W4392637608] Tamara Lynn Sheldon, Rubal Dua (2024). Impacts of ride-hailing on energy and the environment: a systematic review. Environmental Research Letters. https://doi.org/10.1088/1748-9326/ad3285
- [W4390065117] Tamara Lynn Sheldon, Rubal Dua (2023). Consumer preferences for ride-hailing: Barriers to an autonomous, shared, and electric future. Journal of Cleaner Production. https://doi.org/10.1016/j.jclepro.2023.140251
- [W2955886345] Sujan Sikder (2019). Who Uses Ride-Hailing Services in the United States? Transportation Research Record. https://doi.org/10.1177/0361198119859302
- [W2939685422] Yi Sui, Haoran Zhang, Xuan Song et al. (2019). GPS data in urban online ride-hailing: A comparative analysis on fuel consumption and emissions. Journal of Cleaner Production. https://doi.org/10.1016/j.jclepro.2019.04.159
- [W4412045442] Yos Sunitiyoso, Prawira Fajarindra Belgiawan, Muhamad Rizki et al. (2025). Understanding user acceptance of mobility-as-a-service in Jakarta Metropolitan Area (JMA): Influencing factors and behavioural insights. Transportation Research Interdisciplinary Perspectives. https://doi.org/10.1016/j.trip.2025.101523
- [W2921432939] Bao-Jun Tang, Xiaoyi Li, Biying Yu et al. (2019). How app-based ride-hailing services influence travel behavior: An empirical study from China. International Journal of Sustainable Transportation. https://doi.org/10.1080/15568318.2019.1584932
- [W4382813559] Jacob Terry, Chris Bachmann (2023). Estimating suburban preferences for integrated public transit and ridesourcing services through a revealed-preference/stated-preference survey. Journal of Public Transportation. https://doi.org/10.1016/j.jpubtr.2023.100047
- [W4313594474] Phathinan Thaithatkul, Saksith Chalermpong, Wattana Laosinwattana et al. (2023). Car versus motorcycle ride-hailing applications: User behaviors and adoption factors in Bangkok, Thailand. Case Studies on Transport Policy. https://doi.org/10.1016/j.cstp.2023.100950
- [W4382935573] Guang Tian, Reid Ewing, Han Li (2023). Exploring the influences of ride-hailing services on VMT and transit usage – Evidence from California. Journal of Transport Geography. https://doi.org/10.1016/j.jtrangeo.2023.103644
- [W2987370842] Alejandro Tirachini (2019). Ride-hailing, travel behaviour and sustainable mobility: an international review. Transportation. https://doi.org/10.1007/s11116-019-10070-2
- [W2917342162] Alejandro Tirachini, Andrés Gómez-Lobo (2019). Does ride-hailing increase or decrease vehicle kilometers traveled (VKT)? A simulation approach for Santiago de Chile. International Journal of Sustainable Transportation. https://doi.org/10.1080/15568318.2018.1539146
- [W2963858235] Alejandro Tirachini, Mariana del Río (2019). Ride-hailing in Santiago de Chile: Users' characterisation and effects on travel behaviour. Transport Policy. https://doi.org/10.1016/j.tranpol.2019.07.008
- [W4316344973] María Vega-Gonzalo, Álvaro Aguilera-García, Juan Gómez et al. (2023). Traditional taxi, e-hailing or ride-hailing? A GSEM approach to exploring service adoption patterns. Transportation. https://doi.org/10.1007/s11116-022-10356-y
- [W4321354518] Xize Wang, John Luciano Renne (2023). Socioeconomics of urban travel in the U.S.: Evidence from the 2017 NHTS. Transportation Research Part D Transport and Environment. https://doi.org/10.1016/j.trd.2023.103622
- [W2979845081] Jacob W. Ward, Jeremy J. Michalek, Inês L. Azevedo et al. (2019). Effects of on-demand ridesourcing on vehicle ownership, fuel consumption, vehicle miles traveled, and emissions per capita in U.S. States. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2019.07.026
- [W3120425722] Jacob W. Ward, Jeremy J. Michalek, Constantine Samaras et al. (2021). The impact of Uber and Lyft on vehicle ownership, fuel economy, and transit across U.S. cities. iScience. https://doi.org/10.1016/j.isci.2020.101933
- [W2939265661] Tom Wenzel, Clement L. Rames, Eleftheria Kontou et al. (2019). Travel and energy implications of ridesourcing service in Austin, Texas. Transportation Research Part D Transport and Environment. https://doi.org/10.1016/j.trd.2019.03.005
- [W4393392815] Nur Oktaviani Widiastuti, Muhammad Zudhy Irawan (2024). Ride-Hailing Preferences for First- and Last-Mile Connectivity at Intercity Transit Hubs. Sustainability. https://doi.org/10.3390/su16072927
- [W2886864340] Xiang "Jacob" Yan, Jonathan Levine, Xilei Zhao (2018). Integrating ridesourcing services with public transit: An evaluation of traveler responses combining revealed and stated preference data. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2018.07.029
- [W2903890472] Mischa Young, Steven Farber (2018). The who, why, and when of Uber and other ride-hailing trips: An examination of a large sample household travel survey. Transportation Research Part A Policy and Practice. https://doi.org/10.1016/j.tra.2018.11.018
- [W2998673126] Mischa Young, Jeff Allen, Steven Farber (2019). Measuring when Uber behaves as a substitute or supplement to transit: An examination of travel-time differences in Toronto. Journal of Transport Geography. https://doi.org/10.1016/j.jtrangeo.2019.102629
- [W2914285535] Haitao Yu, Zhong-Ren Peng (2019). Exploring the spatial variation of ridesourcing demand and its relationship to built environment and socioeconomic factors with the geographically weighted Poisson regression. Journal of Transport Geography. https://doi.org/10.1016/j.jtrangeo.2019.01.004
- [W4391968884] Teng Zeng, Hongcai Zhang, Scott Jason Moura et al. (2024). Economic and environmental benefits of automated electric vehicle ride-hailing services in New York City. Scientific Reports. https://doi.org/10.1038/s41598-024-54495-x
- [W4403192793] Zhe Zhang, Qing Hua Yu, Kun Gao et al. (2024). Carbon emission reduction benefits of ride-hailing vehicle electrification considering energy structure. Applied Energy. https://doi.org/10.1016/j.apenergy.2024.124548
- [W4323349853] Yunhan Zheng, Patrick Meredith-Karam, Anson Stewart et al. (2023). Impacts of congestion pricing on ride-hailing ridership: Evidence from Chicago. Transportation Research Part A Policy and Practice. https://doi.org/10.1016/j.tra.2023.103639
