# Strategic and learning agents: how the literature designs ride-hailing controls

Deep dive on open problem #2 ("Designing algorithms for strategic, adaptive people", `docs/open_problems.md`), methods side. Related cluster problems: operations P2, P3, P4, P7; economics P4, P6, P7; labor P3.

Conventions. Claims about a paper rest on its abstract in the corpus or in OpenAlex. "(title only)" marks a paper with no retrievable abstract, cited only for what its title states. "[inferred]" marks a statement that goes beyond the retrieved text. Papers outside the corpora were confirmed in OpenAlex before citing and are marked [outside corpus] in the reference list.

## 1. Scope and counts screened

- **Question.** How are matching and dispatch, pricing (including spatial and surge), repositioning recommendations, pooling, and incentives or bonuses designed when drivers or riders act strategically or learn? What do these designs guarantee, and what is missing?
- **Deep-dive corpus** (`data/deep_dives/strategic_agents/corpus/`, 10 themes): 476 records, 422 unique works. All 422 titles were screened. A visible share is noise (for example air-traffic, sociology and tourism papers in `cherry_picking_rejection`, and qualitative labor-process studies). Abstracts were read for titles judged relevant to methods. 104 works from the deep-dive and main corpora are cited below.
- **Main corpus** (`data/corpus/`, 18 themes): 868 unique works, of which 729 are not in the deep-dive corpus. These 729 were screened by a keyword filter over title and abstract (strategic, incentive, equilibrium, game, mechanism design, truthful, self-interested, compliance, mean field, Stackelberg, bilevel, persuasion, labor supply, acceptance). The filter returned 73 works. Known anchors (Bimpikis et al., 2017; Castillo et al., 2024; Feng et al., 2023; Lai & Li, 2023; Dai et al., 2025) were added by targeted lookup.
- **Cross-field (outside corpus).** 22 works on performative prediction, strategic classification, repeated Stackelberg learning, learning against no-regret agents, incentive-compatible exploration, information design and learning in mean-field games. All were confirmed in OpenAlex by title search.
- **Abstract coverage.** 27 of the 104 cited corpus works have no abstract in the corpus (many TR-B, TR-C and EJOR papers). They are cited title-only and carry no claims beyond the title.

## 2. Matrix: platform lever × strategic behaviour handled

Each cell lists works whose model includes that lever and that behaviour together. "gap" means no screened work does this. A work counts only if the behaviour comes from the agents' own decisions in the model, not from an exogenous rate. ✝ marks title-only works.

| Lever \ behaviour | Participation, entry and exit | Work hours, timing | Trip acceptance, cherry-picking | Repositioning choice | Collusion, manipulation | Rider waiting, cancellation, multi-homing | Learning and adaptation over time |
|---|---|---|---|---|---|---|---|
| **Matching / dispatch** | Afèche et al., 2023 (W4382985772); Benjaafar et al., 2025 (W4413102519); Lian & van Ryzin, 2024 (W4403217479) | Besbes et al., 2024 (W4401217338, slot allocation) | Ma et al., 2021 (W4206697157); Meskar et al., 2023✝ (W4381059775); Ashkrof et al., 2025 (W4406063977, sim) | Afèche et al., 2023; Li et al., 2025 (W4409847133, MFG); Gao et al., 2025 (W4414092878); Varma et al., 2020 (W3176707477) | gap (only platform-vs-platform: Caragiannis et al., 2026; W7220666749) | Aveklouris et al., 2024 (W3127605661); Li et al., 2025 (W4409847133); Chakraborty & Gupta, 2026 (W7214917850); Daniels & Oh, 2026✝ (W7135030984) | Xie et al., 2023 (W4316814277, no guarantees); otherwise gap |
| **Pricing** (spatial, surge, payouts) | Cachon et al., 2017 (W3124950351); Bai et al., 2018 (W2811315250); Bimpikis et al., 2017 (W2766210608); Banerjee et al., 2016 (W2548049801); Castillo, 2025 (W4414151078) | Garg & Nazerzadeh, 2020 (W3041136447); Hu et al., 2021 (W3127588010); Zha et al., 2017✝ (W4230397650) | Ma et al., 2021; Garg & Nazerzadeh, 2020; Gao et al., 2022 (W4289913123); Li et al., 2025 (W4406164282, truthful reports) | Besbes et al., 2020 (W3123031201); Bimpikis et al., 2017; Guda & Subramanian, 2019 (W2912582449); Ma et al., 2021 | Tripathy et al., 2022 (W4220935623) | Hu et al., 2021; Mulay et al., 2024 (W4403443415); Castillo et al., 2024 (W4402456054); Freund & van Ryzin, 2025✝ (W4415445431) | gap (bandit pricing exists, Cai & Jian, 2026✝ (W7168633992), but agents are not modelled as learners) |
| **Repositioning** (recommendations, subsidies, control) | Afèche et al., 2023; Benjaafar et al., 2025; Brar et al., 2026 (W7148477186) | gap | gap | Wang et al., 2025 (W4413800306); Sadeghi & Smith, 2021 (W3157579470); Dong et al., 2022✝ (W4389964813); Zhu et al., 2021✝ (W3185918416); Li et al., 2025; Xu et al., 2026 (W7239753246) | gap | Li et al., 2025 (abandonment) | Brar et al., 2026 (adherence beliefs); Xie et al., 2023; Wang & Fielbaum, 2026 (W7225074971, LLM agents) |
| **Pooling** | Taylor, 2024 (W4395676629); Wang et al., 2018 (W2803121249); Ke et al., 2020✝ (W2951336360) | gap | Karamanis et al., 2020 (W2973682705); Cuevas et al., 2026 (W7225894670); Tan et al., 2025 (W4416429278, coalition stability) | gap | gap (operator deviation only: Tan et al., 2025) | Dogan & Jacquillat, 2025 (W4416124519); Wang et al., 2018; Zar et al., 2023 (W4361802029); Zhang et al., 2025✝ (W4416046574) | gap |
| **Incentives** (bonuses, commission, subsidies) | Selcuk & Gokpinar, 2025 (W4416411553); Bai et al., 2018; Chen et al., 2020✝ (W3029189025) | Liu et al., 2023✝ (W4386718352); Su et al., 2026 (W7151002520) | Gao et al., 2022 (personalised payments) | Wang et al., 2025; Sadeghi & Smith, 2021; Guda & Subramanian, 2019; Xu et al., 2026 | Tripathy et al., 2022 (bonus, freeze period) | Nie et al., 2026✝ (W7214008800) | Su et al., 2026 (evolutionary dynamics); otherwise gap |
| **Information** (disclosure, forecasts, recommendations) | Liu et al., 2026 (W7118820677) | gap | Zhao & Chen, 2019✝ (W2963821361); Liu et al., 2026 | Guda & Subramanian, 2019; Sadeghi & Smith, 2021; Beojone & Geroliminis, 2023 (W4388015550); Liberona et al., 2023✝ (W4388420009); Wang & Fielbaum, 2026 | gap | Hu et al., 2021; Zar et al., 2023 | Brar et al., 2026; Cen et al., 2023 (W4390528006, generic platform); otherwise gap |

How to read it. The populated cells come mostly from stylised equilibrium models (two locations, steady state). The "learning" column is nearly empty except for simulation studies. "Collusion" is covered by a single paper. Work hours are studied for pricing and incentives but not jointly with repositioning or pooling. The empirical basis for these columns is in the corpus (He et al., 2022, W3108844372, negative short-run wage elasticity; Allon et al., 2023, W4322775743; Ashkrof et al., 2022, W3184330397, acceptance; Ashkrof et al., 2023, W4360850961, relocation). It has rarely been carried into control design.

## 3. Approaches

### (a) Mechanism design: incentive-compatible pricing and dispatch

- **Representative work.**
  - Spatio-Temporal Pricing (Ma et al., 2021; W4206697157). It computes a welfare-optimal matching and sets prices "smooth in both space and time" so that "the best thing for drivers to do is accept any proposed trip dispatch". The equilibrium notion in the paper is subgame-perfect [inferred; the abstract does not name it].
  - Driver surge (Garg & Nazerzadeh, 2020; W3041136447). Multiplicative surge is not incentive compatible in a dynamic stochastic model. A closed-form IC mechanism is well approximated by additive surge, which is checked on real marketplace data.
  - Auctions for shared rides: combinatorial double auctions (Karamanis et al., 2020; W2973682705) and trade reduction (Zhang et al., 2015; W2343724996); also truthful online double auctions (Ding et al., 2023✝; W4389330933) and second-price mechanisms (Shi et al., 2024✝; W4391554585).
  - VCG with unit reserve prices (Li et al., 2025; W4406164282). It is truthful for riders. Drivers may gain by under-reporting willingness to accept.
  - A DSIC hypergraph-VCG pooling auction with opt-in pickup radii (Cuevas et al., 2026; W7225894670).
  - Dynamic IC and IR pooling with "collective virtual value" index rules (Dogan & Jacquillat, 2025; W4416124519).
  - Constant-competitive random-order online matching with arrival-time incentive compatibility (Chakraborty & Gupta, 2026; W7214917850).
  - Karma mechanisms, which give a stationary Nash equilibrium without money (Elokda et al., 2023; W4366998567).
- **What it guarantees.** Exact incentive compatibility, dominant-strategy or equilibrium, for a stated private-information or action set. Examples are drivers' accept-or-decline and timing decisions in Ma et al. and reported valuations in VCG-type designs. Welfare optimality holds in the model, and some works add competitive ratios (Chakraborty & Gupta, 2026).
- **Assumptions.** Agents are fully rational, quasi-linear, best-responding utility maximisers. A known or computable state, and often a known model of future supply and demand [inferred for STP]. In auctions, agents report valuations, a step platforms do not use today. Budget balance is often dropped (Cuevas et al., 2026 report the platform deficit as an outcome).
- **Scale achieved.**
  - Auctions: Cuevas et al. use semi-synthetic Manhattan demand from 15.15 million NYC TLC records. They note that Clarke-payment counterfactuals, not allocation, limit scale. Karamanis et al. show the auction reduces to maximum weighted independent set (APX-hard) and use a local search within 10% of exact.
  - STP: scale is not stated in the abstract.
- **Evaluation.** Mostly theory plus numerical study. Garg & Nazerzadeh use real marketplace data. None reports a field test.
- **Weaknesses.**
  - Incentive compatibility is exact only inside the model. No work quantifies approximate IC (an ε-IC bound) under forecast error or stochastic demand.
  - Mechanisms target one behaviour each (acceptance, or valuation reports). Participation, hours and repositioning are not handled jointly with acceptance.
  - Learning agents fall outside the IC concept.
  - VCG payments are hard to compute at scale (Cuevas et al., 2026), and two-sided truthfulness can fail (Li et al., 2025).

### (b) Stackelberg, bilevel and MPEC platform design

- **Representative work.**
  - Besbes et al. (2020; W3123031201) set prices across a two-dimensional region as "an infinite-dimensional optimization problem with equilibrium constraints". Drivers relocate in equilibrium. The paper shows spatial decomposition and a knapsack structure, and the optimum prices some locations out.
  - Bimpikis et al. (2017; W2766210608) study networks with endogenous whether-and-where supply. "Balancedness" of demand drives profit.
  - Wang et al. (2025; W4413800306) give a leader-follower relocation-subsidy game on arbitrary networks. They show existence and uniqueness of the driver equilibrium and give conditions under which subsidies are not needed.
  - Gao et al. (2025; W4414092878) treat a mixed AV-CV fleet as a bilevel problem: CVs form an equilibrium given by a convex program, and the upper level is "non-convex non-smooth". They propose three algorithms for large networks and use NYC taxi data.
  - Other bilevel spatial pricing models: Tang et al. (2022; W4214532979) and Chen et al. (2019✝; W3127285091).
  - Bilevel pricing for electric MoD, reduced to a single level (Ni et al., 2021; W3215680536).
  - Hierarchical and reverse-Stackelberg charging pricing (Maljkovic et al., 2023; W4383113346).
  - Stackelberg-evolutionary incentive design calibrated on Ningbo data (Su et al., 2026; W7151002520).
  - Market-equilibrium models with spatial pricing: Zha et al. (2017✝; W3125064629), Li et al. (2021✝; W3092764383), Afifah & Guo (2022✝; W3029005509).
- **What it guarantees.** Existence, sometimes uniqueness, of the follower equilibrium. Structural properties of the leader's optimum. Algorithms reach stationary points or heuristic solutions. Global optimality holds only in special cases (closed forms in Besbes et al. for a family of models).
- **Assumptions.** Followers are at equilibrium: Wardrop-like, Nash, or logit-perturbed. The leader knows the follower model exactly. The setting is static or steady-state. The platform commits to its policy.
- **Scale achieved.** From two-location closed forms up to city networks (Gao et al., NYC). Upper-level non-convexity limits certification.
- **Evaluation.** Theory and numerical study. Calibration to trip data is common; field validation is absent.
- **Weaknesses.**
  - Results depend on the follower equilibrium model, and none of the screened works tests robustness to a misspecified follower model.
  - Equilibrium selection is assumed away when followers have multiple equilibria.
  - Static designs do not say how the system reaches the equilibrium after a policy change.
  - An exception is learning the leader's strategy from black-box follower outcomes. Maddux et al. (2024; W4404316905) give a no-regret algorithm converging to an ε-Stackelberg equilibrium in O(√T) rounds, with an electric ride-hailing pricing case. (The OpenAlex record has a mismatched title, "64th IEEE Conference on Decision and Control: CDC 2025 [Conference Reports]"; this summary is based on its abstract.)

### (c) Mean-field games and large-population equilibrium of repositioning

- **Representative work.**
  - Li et al. (2025; W4409847133) build a mean-field game with multi-region repositioning, customer abandonment and dispatch. Equilibria are the KKT points of an associated optimisation. Multiple equilibria exist, including a wild-goose-chase one. A two-radius nearest-neighbour dispatch rule removes the bad equilibria and gives a unique mean-field equilibrium.
  - Zhu et al. (2021✝; W3185918416): a mean-field MDP for spatial-temporal subsidies.
  - Brar et al. (2026; W7148477186): a mean-field recursion for population adherence to recommendations, with Beta-Bernoulli belief updates. They prove well-posedness, existence of an equilibrium, uniqueness conditions and global convergence in a parameter regime. Adherence and throughput cannot both be maximised under uniform actuation.
  - Jusup et al. (2026; W4410380343): mean-field control and mean-field RL with an accessibility constraint. It scales "to tens of thousands of vehicles" on a Shenzhen simulation, with compliant vehicles.
  - Wang et al. (2020; W3084423993): mean-field hierarchical MARL for joint charging and relocation recommendations.
  - Gao et al. (2025; W4414092878): a large-scale game of CVs interacting through fluid queues. It is close to a mean-field formulation [inferred].
  - Liu (2026✝; W7161560478): spatial Markov equilibrium models for taxis.
- **What it guarantees.** Existence and characterisation of equilibria. In some cases uniqueness through design (Li et al.) and convergence of belief dynamics (Brar et al.). Scalability that does not depend on fleet size.
- **Assumptions.** Homogeneous or finitely-typed infinitesimal drivers. Stationary demand, or i.i.d. Poisson in Brar et al. Drivers best respond to the mean field, or follow a stated belief update. Most mean-field control work assumes compliance (Jusup et al.).
- **Scale achieved.** City-scale for mean-field control (Jusup et al.). Multi-region for MFG equilibrium analysis (Li et al.). The abstracts give no city-scale counts for equilibrium computation.
- **Evaluation.** Theory and simulation.
- **Weaknesses.**
  - The finite-N approximation error is not quantified for ride-hailing.
  - The platform is usually a fixed dispatch rule, not an optimising leader. No work joins mean-field equilibrium with optimal pricing and repositioning incentives under guarantees.
  - Learning algorithms for MFGs from outside the field (Guo et al., 2022, W3011617603, who show naive RL plus fixed-point iteration is unstable and propose smoothed variants; Cardaliaguet & Hadikhanloo, 2017, W2950997193, fictitious play converging for potential MFGs; Laurière et al., 2022, W4281696093, survey) have not been applied to ride-hailing driver populations in the screened corpus.

### (d) Multi-agent RL and learning dynamics

- **Two very different uses.**
  1. **MARL as a platform solver.** Agents are vehicles, zones or tasks, and they cooperate on a platform objective. Examples: order dispatch (Zhou et al., 2019; W3100997743), city-wide repositioning (Liu et al., 2021; W3190405541), unified matching and repositioning (Xu et al., 2022; W4294936110), delayed matching (Ke et al., 2020; W3039969618), joint pricing, dispatch and repositioning (Zhang et al., 2024; W4402626863; Ge et al., 2024; W4405178997), and fairness under a budget (Sun et al., 2024; W4390480742). Here drivers are not strategic; they are actuators.
  2. **Drivers as learners.**
     - Xie et al. (2023; W4316814277) model "heterogeneous boundedly rational drivers" who learn relocation strategies non-cooperatively, against a supervisor agent that sets AV tasks and commission. The method is a two-sided multi-agent actor-critic on NYC taxi data, and both sides end up better off.
     - Su et al. (2026; W7151002520) model working-hour strategies with evolutionary dynamics.
     - Wang & Fielbaum (2026; W7225074971) use self-interested LLM driver agents. They find that two rebalancing policies with equal performance under full compliance diverge once the rules are disclosed: one loses 3.7% profit in Manhattan, and the other gains 10 to 12% on driver income, profit and service rate relative to full compliance. Hu et al. (2026✝; W7152119018) also use LLM driver agents.
     - Kügler et al. (2026; W7225409442) let a regulator learn penalties against a learning operator in a partially observable stochastic game.
     - Yang et al. (2026✝; W7134970793) use alternating training for joint dispatch and station pricing.
     - Imitation and inverse RL recover driver policies from trajectories (Shou et al., 2019✝, W2998590388; Zhang et al., 2020, W3109631476; Pan et al., 2020, W3013077068, on drivers' learning curves).
- **What it guarantees.** Almost nothing formal for the strategic setting. Rivière & Chung (2021; W3190396186) derive a regret bound for a hybrid TD dispatch with compliant automated taxis. No screened ride-hailing work proves convergence to a Stackelberg or Nash equilibrium of a platform-driver game, or bounds the platform's loss against learning drivers.
- **Assumptions.** A simulator stands in for the environment. Driver learning rules are chosen by the modeller (actor-critic, evolutionary replicator, LLM prompting) and are not estimated.
- **Scale achieved.** City simulators (NYC, Manhattan, Shenzhen) with thousands of agents. Production systems exist for compliant hold and dispatch decisions (Zhang et al., 2026; W7212127705, DiDi hold control; Chen et al., 2026; W7161779947, city-level subsidy control with subsidy-rate caps), but these do not model drivers as strategic.
- **Evaluation.** Simulation; a few production A/B claims in industry papers.
- **Weaknesses.**
  - Results are tied to the assumed driver learning rule.
  - There are no equilibrium or convergence guarantees, and non-stationarity from co-learning is left unaddressed.
  - Evaluation sits inside the same simulator used for training.
  - The cross-field results below suggest the platform can exploit "mean-based" learners. No ride-hailing work examines this possibility or rules it out.

### (e) Queueing, fluid and network-flow models with strategic entry and acceptance

- **Representative work.**
  - Queueing-theoretic pricing with strategic drivers, riders and platform (Banerjee et al., 2016, W2548049801, which summarises Banerjee et al., 2015✝, W3125143580). The dynamic-pricing benefit is argued to come from robustness.
  - Queueing-based price and payout with endogenous supply (Bai et al., 2018; W2811315250).
  - Self-scheduling capacity (Cachon et al., 2017; W3124950351): surge is not optimal but "generally achieves nearly the optimal profit".
  - Game-theoretic fluid loss network (Afèche et al., 2023; W4382985772). It finds that it can be optimal to "strategically reject demand at the low-demand location even if drivers are in excess supply, to induce repositioning", and gives upper bounds on the benefit of more control.
  - Fluid models of mixed AV and strategic CV fleets (Benjaafar et al., 2025; W4413102519).
  - Strategic servers that join queues by type (Varma et al., 2020; W3176707477). A probabilistic fluid upper bound and a two-price, max-weight policy give O(η^{1/3}) profit loss, with a matching Ω(η^{1/3}) lower bound.
  - Wild goose chases (Castillo et al., 2024; W4402456054), en-route time effects (Feng et al., 2020; W3124581460), impatient heterogeneous matching (Aveklouris et al., 2024; W3127605661), and spatial capacity planning (Besbes et al., 2021; W3161838463, non-strategic).
- **What it guarantees.** Steady-state equilibrium characterisations. Asymptotic optimality with rates (Varma et al.). Bounds on the value of control (Afèche et al.).
- **Assumptions.** Steady state, large-market scaling, few locations or types. Strategic behaviour is reduced to entry, queue choice or reposition-or-wait.
- **Scale achieved.** Analytic; two-location networks in Afèche et al. Fluid LPs scale to city networks but have rarely been combined with strategic followers at that scale (Gao et al., 2025 is an exception).
- **Evaluation.** Theory and numerical study. Castillo et al. add empirical evidence for wild goose chases.
- **Weaknesses.**
  - Transient and out-of-equilibrium dynamics are missing (economics P4). Nourinejad & Ramezani (2019✝; W4247188141) and Ramezani et al. (2023; W4381946427) treat non-equilibrium markets but with behavioural rules, not strategic agents [inferred from titles and the economics review].
  - Acceptance, collusion and learning are mostly absent.
  - Fluid bounds have not been used to certify learned policies against strategic drivers. This is the promising direction already noted in operations P2.

### (f) Information design, recommendations and compliance

- **Representative work.**
  - Guda & Subramanian (2019; W2912582449): sharing forecasts alone "may not ensure that enough workers move", because movers compete. Surge in an excess-supply zone can push workers out, and it can beat bonuses.
  - Hu et al. (2021; W3127588010): penetration surge pricing equilibria are generally better than skimming ones but "require platforms to share demand–supply information with drivers".
  - Sadeghi & Smith (2021; W3157579470): two indirect controls, information shared with a subset of drivers and relocation payments. Both are NP-hard; they give LP rounding and 3-approximation algorithms.
  - Beojone & Geroliminis (2023; W4388015550): earnings-based guidance to a fraction of drivers.
  - Wang et al. (2025; W4413800306): "drivers with appropriately random behavior can enhance platform performance, suggesting careful information disclosure".
  - Destination disclosure and cherry-picking: Zhao & Chen (2019✝; W2963821361); Liu et al. (2026; W7118820677) on taxi drivers who choose between platform orders with trip information and street orders without it.
  - Signalling-game disclosure to pooled riders (Zar et al., 2023; W4361802029).
  - Adherence dynamics (Brar et al., 2026; W7148477186).
  - Rule disclosure under the EU Platform Work Directive (Wang & Fielbaum, 2026; W7225074971).
  - Generic platform-level user strategisation, which corrupts platform data and links to trust (Cen et al., 2023; W4390528006).
- **What it guarantees.** Equilibrium characterisations in stylised models. Approximation ratios for NP-hard indirect control (Sadeghi & Smith). Convergence of adherence beliefs (Brar et al.).
- **Assumptions.** Common priors, rational updating, fixed small networks. None imposes Bayesian-persuasion obedience constraints on a dynamic repositioning recommender.
- **Weaknesses.**
  - No screened ride-hailing work uses information-design tools (Kamenica & Gentzkow, 2011, W4255572092; Bergemann & Morris, 2016, W3124523075; Kamenica, 2019, W2946755081) on repositioning recommendations with congestion among followers.
  - None uses incentive-compatible exploration (Kremer et al., 2014, W2149247676; Mansour et al., 2020, W2949391769), even though recommendations to sequential drivers are the textbook setting for it [inferred].
  - Compliance is either assumed (most RL repositioning) or a fixed probability; it is rarely an equilibrium outcome.

### (g) Cross-field tools not yet applied to ride-hailing

None of the following appears in the screened ride-hailing corpora. A keyword search for "performative", "no-regret", "strategic classification", "persuasion" and "decision-dependent" over both corpora found no ride-hailing application, apart from Maddux et al. (2024; W4404316905) on black-box Stackelberg learning.

| Tool | Key result (from abstract) | Ride-hailing analogue [inferred] |
|---|---|---|
| Performative prediction (Perdomo et al., 2020; W3034367601; Mendler-Dünner et al., 2020; W3035048992; Miller et al., 2021; W3130512562; Hardt & Mendler-Dünner, 2025; W4414298153) | Defines *performative stability*. Gives necessary and sufficient conditions for retraining to converge to a stable point of nearly minimal loss. Stable points can be far from performative optima (Miller et al.). | Demand, supply and acceptance models retrained on data generated under the platform's own prices and dispatch. Surge forecasts shift driver supply. |
| Multiplayer performative prediction (Narang et al., 2022; W4223571424) | Performatively stable equilibria are found efficiently by repeated retraining and gradient methods. Nash needs monotonicity. | Competing platforms, or platform plus regulator, each retraining on a shared driver pool (multi-homing). |
| Strategic classification (Hardt et al., 2016; W2913525780; Dong et al., 2018; W2963032716; Milli et al., 2019; W2888078780) | Classifiers robust to costly feature manipulation. Online learning from revealed preferences. Robustness carries a social cost for the agents being classified. | Surge triggers, bonus eligibility (quest thresholds) and fraud or acceptance-rate rules are decision rules that drivers game, for example coordinated log-offs (Tripathy et al., 2022). |
| Repeated Stackelberg learning (Balcan et al., 2015; W2029010138; Zrnic et al., 2021; W3177232297) | No-regret commitment against adversarial follower types. Relative update speeds decide who leads; either Stackelberg order can be induced. | The platform updates prices every minute while drivers adapt over days. The order of play is then a design choice. |
| Learning against no-regret agents (Deng et al., 2019; W2970365960; Braverman et al., 2018; W2769863042) | Against no-regret learners the leader gets at least the Stackelberg value. Against mean-based learners it can get strictly more, and in auctions extract nearly full welfare. No-swap-regret learners cap the leader at Stackelberg. | Platforms facing learning drivers could extract surplus beyond the equilibrium benchmark. This is a fairness and regulatory question as much as an algorithmic one. |
| Incentive-compatible exploration and information design (Kremer et al., 2014; Mansour et al., 2020; Kamenica & Gentzkow, 2011) | Recommendation policies that agents obey and that reach near-optimal regret. A black-box reduction from any bandit algorithm adds only a constant factor. | Repositioning recommendations that drivers are free to ignore. Exploration of under-served zones. |
| Learning in mean-field games (Guo et al., 2022; Cardaliaguet & Hadikhanloo, 2017) | Stable RL for large-population games. Fictitious play converges in potential MFGs. | Day-to-day driver learning of where to wait, as a population-level learning dynamic. |

What the cross-field tools assume that ride-hailing violates [inferred]. Agents there usually do not interact with each other: there is no congestion between followers. Feedback is i.i.d. per round, and the state is not spatial. In ride-hailing, followers compete for the same trips, so the follower game is itself a congestion game. Decisions also carry spatial state across rounds (the location after a trip). The research directions in section 5 are built around these two differences.

## 4. What is missing: specific technical gaps

1. **Joint control with guarantees under strategic followers.** IC results cover one lever and one behaviour: STP for acceptance and timing, Garg & Nazerzadeh for trip-length incentives, VCG for reports. Joint pricing, dispatch and repositioning results either assume compliance (Lai & Li, 2023, W4389987707; Feng et al., 2023, W4315780632; Dai et al., 2025, W4407764174; Jusup et al., 2026) or are stylised (Afèche et al., 2023; Benjaafar et al., 2025). No result bounds the welfare or profit gap of a joint online policy when drivers choose participation, location and acceptance.
2. **Approximate incentive compatibility under uncertainty.** No screened work quantifies how far a mechanism is from IC (an ε-IC bound) when demand is stochastic and forecasts are wrong, or how much welfare it costs to make dispatch IC at city scale.
3. **Equilibrium-aware RL.** MARL for platform control treats drivers as actuators. Two-sided DRL (Xie et al., 2023) models learning drivers without convergence or exploitation guarantees. No work trains a platform policy subject to an equilibrium or no-regret-follower constraint.
4. **Platform learning against learning drivers.** The question of what a platform can attain, and may attain, against drivers who run bandit-like heuristics is open in ride-hailing. Cross-field results (Deng et al., 2019; Braverman et al., 2018) say the answer depends on the learners' regret notion. The congestion among followers has no counterpart in those results.
5. **Robustness to misspecified driver behaviour.** Bilevel and MFG designs assume one follower model: best response, logit or a belief rule. None certifies performance over a set of behaviour models, or under the negative wage elasticity (He et al., 2022) and income targeting that the empirical literature reports.
6. **Out-of-equilibrium and transient guarantees.** Steady-state equilibrium analysis dominates. Convergence after a policy change, multiplicity, and the wild-goose-chase basin (Li et al., 2025; Castillo et al., 2024) are characterised only in small models.
7. **Collusion and manipulation robustness.** One stylised model (Tripathy et al., 2022) proposes bonuses and freeze periods. There is no coalition-proof surge or bonus rule and no detection method tied to a design.
8. **Compliance as an equilibrium outcome.** Recommendation obedience is assumed, fixed, or follows an ad hoc belief rule (Brar et al., 2026). No obedience-constrained (Bayesian-persuasion-style) dynamic recommender exists for repositioning.
9. **Computation at city scale.** MPECs are non-convex and non-smooth (Gao et al., 2025). VCG payments are expensive (Cuevas et al., 2026). Pooled IC allocation is APX-hard (Karamanis et al., 2020). Approximation algorithms that keep approximate IC are missing.
10. **Evaluation.** Nearly all evidence is theory or simulation with modeller-chosen behaviour. Field validation of strategic-aware controls is absent. Simulators with estimated driver behaviour exist (SimMobility, Nahmias-Biran et al., 2019, W2955052367; FleetPy, Engelhardt et al., 2026, W7168392202; Feng et al., 2024, W4403600382) but are not used as common benchmarks for strategic robustness. LLM driver agents are a new and unvalidated behavioural proxy (Wang & Fielbaum, 2026).

## 5. Candidate technical research directions

### D1. Approximately incentive-compatible online spatio-temporal pricing and dispatch with fluid certificates

- **Formulation.**
  - Agents: a platform; a continuum or large finite set of drivers with private outside options; Poisson riders with random willingness to pay over a zone graph and discrete time.
  - Information: the platform knows the distribution of demand, not its realisation. Drivers observe posted prices and dispatch offers.
  - Platform controls: prices, dispatch, and a repositioning offer per idle driver.
  - Driver actions: accept or decline, reposition or wait, log off.
  - Objective: welfare, or profit subject to a driver-earnings floor.
  - Equilibrium concept: ε-subgame-perfect or ε-Bayes-Nash IC, meaning no driver gains more than ε by deviating from the dispatched action.
  - Approach: solve a fluid LP with incentive constraints (smoothness of continuation values across space and time, in the spirit of STP). Round it online. Bound both the regret against the fluid optimum and the IC slack ε as functions of market size and forecast error.
- **Why novel.** STP (Ma et al., 2021) gives exact IC in its own model, with no stochastic-online guarantee [inferred from abstract]. Varma et al. (2020) give O(η^{1/3}) rates but only for queue choice. Lai & Li (2023) and Dai et al. (2025) handle joint control but assume compliance. D1 would be the first joint pricing, dispatch and repositioning policy with both a performance rate and an IC-slack rate.
- **Feasibility.** Public trip records (NYC TLC; Cuevas et al. use 15.15 million records) for demand calibration. FleetPy or a fluid simulator for evaluation. A driver best-response oracle can be computed by dynamic programming on the zone graph.
- **Contribution type.** Theorem (regret and ε-IC rates) plus algorithm.
- **Risk.** Medium. The IC constraints on continuation values may make the LP large or force conservative prices. Proving a vanishing ε may need large-market scaling that hides constants.

### D2. Platform control against populations of no-regret drivers: attainable value and non-exploitation

- **Formulation.**
  - Repeated game over days t = 1..T. Each day the platform commits to a policy π_t: a surge rule, dispatch radius and bonus map.
  - Each driver runs a no-regret algorithm over a finite set of daily strategies (zone to wait in, hours, acceptance threshold). Payoffs are coupled through congestion: a driver's earnings depend on how many others choose the same zone. This makes the stage game an atomic or nonatomic congestion game.
  - Information: the platform observes aggregate choices but not individual algorithms.
  - Questions: (i) what long-run platform value is attainable against mean-based versus no-swap-regret drivers, relative to the Stackelberg-equilibrium value of the congestion game? (ii) Design a platform algorithm that reaches the Stackelberg value while satisfying a non-exploitation constraint: each driver's realised payoff stays above their best fixed strategy under the equilibrium benchmark.
  - Equilibrium concept: Stackelberg equilibrium against a coarse-correlated or correlated equilibrium follower population.
- **Why novel.** Deng et al. (2019) and Braverman et al. (2018) treat a single learner with no externality between followers. Xie et al. (2023) and Su et al. (2026) simulate learning drivers without guarantees. Maddux et al. (2024) learn the leader's strategy against an equilibrating black box, but they do not ask whether learning followers can be exploited.
- **Feasibility.** Theory-first. Evaluation in a zone-level simulator calibrated to public trip data, with drivers running EXP3 or Hedge variants. No proprietary data needed.
- **Contribution type.** Theorem (upper and lower bounds on attainable value; non-exploitation guarantee) plus algorithm. It also has policy relevance for labor regulation (labor P3).
- **Risk.** Medium-high. Congestion coupling may make the leader's control problem against mean-based learners hard to compute (Su & Vlatakis-Gkaragkounis, 2026, W7224093696, report hardness of strategising against a known learner in general-sum games; title and abstract seen in OpenAlex search). Results may hold only for small strategy sets.

### D3. Obedience-constrained repositioning recommendations with incentive-compatible exploration

- **Formulation.**
  - Agents: a platform with private, partially learned knowledge of zone-level demand rates, and idle drivers arriving sequentially, each with a prior and free to ignore advice.
  - Platform action: a recommendation (zone) plus an optional bonus.
  - Constraint: Bayesian obedience. Following the recommendation must be optimal for the driver given the posterior it induces, accounting for other recommended drivers (a congestion externality).
  - Objective: cumulative matched trips minus bonus spend over T, with regret measured against the full-information optimum.
  - Equilibrium concept: Bayes correlated equilibrium (Bergemann & Morris, 2016) implemented sequentially.
- **Why novel.** IC exploration (Kremer et al., 2014; Mansour et al., 2020) assumes agents do not affect each other's rewards. Ride-hailing recommendations create congestion. Repositioning studies treat compliance as given or as a fixed probability (Beojone & Geroliminis, 2023; Brar et al., 2026). Guda & Subramanian (2019) show that forecast sharing alone can fail because movers compete. D3 would combine information design, congestion and learning in one algorithm with a regret bound.
- **Feasibility.** Driver relocation choice models from stated-preference data (Ashkrof et al., 2023, W4360850961) supply priors and response functions. Simulation on public trip data. Wang & Fielbaum (2026) suggest LLM agents as a further stress test.
- **Contribution type.** Theorem (regret under obedience with congestion) plus algorithm. An empirical sensitivity study to compliance models.
- **Risk.** Medium. Obedience with congestion may be impossible to satisfy without bonuses in some states. The analysis may then reduce to D1-style pricing.

### D4. Performative stability of supply and acceptance models in ride-hailing control loops

- **Formulation.**
  - The platform fits a model θ of driver supply and acceptance response (for example idle supply per zone given surge) and uses it to set prices. Drivers respond, changing the data distribution D(θ).
  - Study repeated retraining: does it converge to a performatively stable θ (Perdomo et al., 2020)? How far is it from the performative optimum (Miller et al., 2021)?
  - Agents: platform (learner) and a driver population (best response, or slow adaptation per Zrnic et al., 2021).
  - Objective: performative risk of the pricing loss.
  - Concepts: performative stability versus performative optimality, and Stackelberg order chosen through update frequency.
- **Why novel.** Ride-hailing forecasting and control papers retrain on platform-generated data without modelling the feedback (operations P3, P5). Cen et al. (2023) argue at a generic level that strategisation corrupts platform data, citing Uber drivers. No screened work derives sensitivity (ε-Lipschitz) conditions for D(θ) in a spatial matching market or tests them.
- **Feasibility.** Theory plus simulation. A partial empirical diagnostic: public trip records do not contain surge multipliers or idle-driver states [inferred], so the empirical part would rely on simulated or partner data. Castillo (2025) shows such equilibrium models can be estimated with Uber data.
- **Contribution type.** Theorem (sensitivity bounds for matching-market distribution maps; convergence of retraining) plus empirical simulation.
- **Risk.** Medium. Sensitivity of D(θ) may be large near wild-goose-chase thresholds. Retraining would then not converge, which is itself a useful negative result.

### D5. Behaviour-robust bilevel pricing and incentive design with certified guarantees

- **Formulation.**
  - Leader: the platform chooses spatial prices, commission and relocation subsidies.
  - Followers: drivers whose response belongs to an ambiguity set 𝓑 of behaviour models: best response with Wardrop-type equilibrium, logit or quantal response with unknown temperature, income targeting (He et al., 2022), and stationary points of no-regret dynamics.
  - Objective: max over prices of min over b ∈ 𝓑 of platform profit or welfare, subject to earnings floors.
  - Approach: a robust MPEC solved by cutting planes over 𝓑, with lower bounds from fluid relaxations.
- **Why novel.** Besbes et al. (2020), Wang et al. (2025) and Gao et al. (2025) design against a single equilibrium model. No screened ride-hailing work offers a price-of-misspecification bound. Maddux et al. (2024) learn against a black box but need repeated interaction; D5 is a one-shot robust counterpart that can serve as a safe prior for learning.
- **Feasibility.** Uses public trip records and published elasticities (He et al., 2022; Allon et al., 2023) to parametrise 𝓑. Computational: zone-level MPECs at NYC scale are reported as solvable heuristically (Gao et al., 2025).
- **Contribution type.** Algorithm with certified lower bounds, plus empirical (price of robustness on calibrated instances).
- **Risk.** Low-medium technically. The main risk is that the robust solution is too conservative to be interesting.

### D6. Coalition-resistant surge and bonus rules

- **Formulation.**
  - Drivers in a zone can coordinate log-offs to trigger surge (Tripathy et al., 2022). Treat the surge rule as a decision rule that coalitions game, as in strategic classification (Hardt et al., 2016).
  - Design a state-dependent price function p(s) that is k-coalition-proof: no coalition of up to k drivers gains by a joint deactivation. Minimise the welfare loss against the unconstrained optimal surge.
  - Pair the rule with a test that detects coordinated exits from online/offline event streams.
  - Concepts: coalition-proof (strong) equilibrium of the driver game, and robustness to a bounded fraction of manipulators.
- **Why novel.** Tripathy et al. (2022) analyse collusion in a high-level model and propose bonuses or freeze periods. No work characterises the welfare cost of coalition-proofness or links design to detection. Strategic classification has not been applied to platform pricing triggers.
- **Feasibility.** Theory and simulation are feasible. Empirical detection needs driver status streams, which are not public (economics P7). This is the main feasibility limit.
- **Contribution type.** Theorem (cost of coalition-proofness) plus algorithm. Empirical work only with partner data.
- **Risk.** High on the empirical side, medium on theory.

## 6. References

Inline citations give the OpenAlex work ID. [outside corpus] marks works confirmed in OpenAlex but not present in the project corpora. Title-only means no abstract was available; such works are cited for their titles only.

- [W3029005509] Fatima Afifah, Zhaomiao Guo (2022). Spatial pricing of ride-sourcing services in a congested transportation network. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2022.103777 (title only)
- [W4382985772] Philipp Afèche, Zhe Liu, Costis Maglaras (2023). Ride-Hailing Networks with Strategic Drivers: The Impact of Platform Control Capabilities on Performance. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2023.1221
- [W4322775743] Gad Allon, Maxime C. Cohen, Wichinpong Park Sinchaisri (2023). The Impact of Behavioral and Economic Drivers on Gig Economy Workers. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2023.1191
- [W3184330397] Peyman Ashkrof, Gonçalo Homem de Almeida Correia, Oded Cats et al. (2022). Ride acceptance behaviour of ride-sourcing drivers. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2022.103783
- [W4360850961] Peyman Ashkrof, Gonçalo Homem de Almeida Correia, Oded Cats et al. (2023). On the Relocation Behavior of Ride-sourcing Drivers. Transportation Letters. https://doi.org/10.1080/19427867.2023.2192581
- [W4406063977] Peyman Ashkrof, Farnoud Ghasemi, Rafał Kucharski et al. (2025). The implications of drivers’ ride acceptance decisions on the operations of ride-sourcing platforms. Transportation Research Part A Policy and Practice. https://doi.org/10.1016/j.tra.2024.104362
- [W3127605661] Angelos Aveklouris, Levi DeValve, Maximiliano Stock et al. (2024). Matching Impatient and Heterogeneous Demand and Supply. Operations Research. https://doi.org/10.1287/opre.2022.0005
- [W2811315250] Jiaru Bai, Kut C. So, Christopher S. Tang et al. (2018). Coordinating Supply and Demand on an On-Demand Service Platform with Impatient Customers. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2018.0707
- [W2029010138] Maria-Florina F. Balcan, Avrim L. Blum, Nika Haghtalab et al. (2015). Commitment Without Regrets: Online Learning in Stackelberg Security Games. ACM Conference on Economics and Computation (EC). https://doi.org/10.1145/2764468.2764478 [outside corpus]
- [W2548049801] Siddhartha Banerjee, Ramesh Johari, Carlos Riquelme (2016). Dynamic pricing in ridesharing platforms. ACM SIGecom Exchanges. https://doi.org/10.1145/2994501.2994505
- [W3125143580] Siddhartha Banerjee, Carlos Riquelme, Ramesh Johari (2015). Pricing in Ride-Share Platforms: A Queueing-Theoretic Approach. SSRN Electronic Journal. https://doi.org/10.2139/ssrn.2568258 (title only)
- [W4413102519] Saif Benjaafar, Zicheng Wang, Xiaotang Yang (2025). The Impact of Automation on Workers When Workers Are Strategic: The Case of Ride-Hailing. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2023.0416
- [W4388015550] Caio Vitor Beojone, Nikolas Geroliminis (2023). Relocation incentives for ride-sourcing drivers with path-oriented revenue forecasting based on a Markov Chain model. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2023.104375
- [W3124523075] Dirk Bergemann, Stephen Edward Morris (2016). Information Design, Bayesian Persuasion, and Bayes Correlated Equilibrium. American Economic Review. https://doi.org/10.1257/aer.p20161046 [outside corpus]
- [W3123031201] Omar Besbes, Francisco Castro, Ilan Lobel (2020). Surge Pricing and Its Spatial Supply Response. Management Science. https://doi.org/10.1287/mnsc.2020.3622
- [W3161838463] Omar Besbes, Francisco Castro, Ilan Lobel (2021). Spatial Capacity Planning. Operations Research. https://doi.org/10.1287/opre.2021.2112
- [W4401217338] Omar Besbes, Vineet Goyal, Garud Iyengar et al. (2024). Workforce Scheduling with Heterogeneous Time Preferences: Effective Wages and Workers’ Supply. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2022.0414
- [W2766210608] Kostas Bimpikis, Ozan Candogan, Daniela Sabán (2017). Spatial Pricing in Ride-Sharing Networks. Operations Research. https://doi.org/10.1287/opre.2018.1800
- [W7148477186] Avalpreet Singh Brar, Rong Su, Jaskaranveer Kaur et al. (2026). Mean-Field Control of Adherence in Participation-Coupled Vehicle Rebalancing Systems. arXiv. https://doi.org/10.48550/arxiv.2604.00950
- [W2769863042] Mark Braverman, Jieming Mao, Jon Schneider et al. (2018). Selling to a No-Regret Buyer. ACM Conference on Economics and Computation (EC). https://doi.org/10.1145/3219166.3219233 [outside corpus]
- [W3124950351] Gérard P. Cachon, Kaitlin M. Daniels, Ruben Lobel (2017). The Role of Surge Pricing on a Service Platform with Self-Scheduling Capacity. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2017.0618
- [W7168633992] Jinshu Cai, Sisi Jian (2026). The paradox of fairness: Bandit-based dynamic pricing with endogenous fairness concerns in ride-hailing platforms. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2026.105866 (title only)
- [W7220666749] Ioannis Caragiannis, Kostas Kollias, Mohammad Roghani et al. (2026). Deterministic Stackelberg Strategies in Robotaxi Assignment Games. arXiv. https://doi.org/10.48550/arxiv.2610.04030
- [W2950997193] Pierre Cardaliaguet, Saeed Hadikhanloo (2017). Learning in mean field games: The fictitious play. ESAIM Control Optimisation and Calculus of Variations. https://doi.org/10.1051/cocv/2016004 [outside corpus]
- [W4402456054] Juan Camilo Castillo, Dan Knoepfle, Eric Glen Weyl (2024). Matching and Pricing in Ride Hailing: Wild Goose Chases and How to Solve Them. Management Science. https://doi.org/10.1287/mnsc.2022.00096
- [W4414151078] Juan Camilo Castillo (2025). Who Benefits From Surge Pricing?. Econometrica. https://doi.org/10.3982/ecta19106
- [W4390528006] Sarah Huiyi Cen, Andrew Ilyas, Aleksander Mądry (2023). User Strategization and Trustworthy Algorithms. arXiv. https://doi.org/10.48550/arxiv.2312.17666
- [W7214917850] Arghya Chakraborty, Varun Gupta (2026). Arrival-Time Incentive Compatibility in Random Order Online Bipartite Matching. arXiv. https://doi.org/10.48550/arxiv.2609.36311
- [W3029189025] Xiqun Michael Chen, Hongyu Zheng, Jintao Ke et al. (2020). Dynamic optimization strategies for on-demand ride services platform: Surge pricing, commission rate, and incentives. Transportation Research Part B Methodological. https://doi.org/10.1016/j.trb.2020.05.005 (title only)
- [W3127285091] Xiqun Michael Chen, Chuqiao Chen, Weijun Xie (2019). Optimal Spatial Pricing for an On-demand Ride-sourcing Service Platform. SSRN Electronic Journal. https://doi.org/10.2139/ssrn.3464228 (title only)
- [W7161779947] Taijie Chen, Rui Su, Siyuan Feng et al. (2026). D$^3$-Subsidy: Online and Sequential Driver Subsidy Decision-Making for Large-Scale Ride-Hailing Market. arXiv. https://doi.org/10.48550/arxiv.2605.20036
- [W7225894670] Mario Verdyguer Cuevas, Shailendra Kumar Tiwari, Sandhya Parasnath Dubey (2026). The Opt-In Radius Auction: An Exact Two-Sided Hypergraph- VCG Mechanism for Multi-Passenger Ride-Sharing. Research Square. https://doi.org/10.21203/rs.3.rs-11409488/v1
- [W4407764174] Jim G. Dai, Manxi Wu, Zhanhao Zhang (2025). Atomic Proximal Policy Optimization for Electric Robo-Taxi Dispatch and Charger Allocation. arXiv. https://doi.org/10.48550/arxiv.2502.13392
- [W7135030984] Kaitlin M. Daniels, Jaelynn Oh (2026). Phantom Capacity: Informational Cost of Multi-homing on Ride-hailing Platforms. SSRN Electronic Journal. https://doi.org/10.2139/ssrn.6271598 (title only)
- [W2970365960] Yuan Qing Deng, Jon Schneider, Sivan, Balusubramanian (2019). Strategizing against No-regret Learners. neural information processing systems. https://doi.org/10.48550/arxiv.1909.13861 [outside corpus]
- [W4389330933] Xiaoshu Ding, Qi Qi, Sisi Jian (2023). Truthful online double auctions for on-demand integrated ride-sourcing platforms. European Journal of Operational Research. https://doi.org/10.1016/j.ejor.2023.12.004 (title only)
- [W4416124519] Mustafa Dogan, Alexandre Jacquillat (2025). On-Demand Service Sharing via Collective Dynamic Pricing. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2024.1301
- [W2963032716] Jinshuo Dong, Aaron Roth, Zachary Schutzman et al. (2018). Strategic Classification from Revealed Preferences. ACM Conference on Economics and Computation (EC). https://doi.org/10.1145/3219166.3219193 [outside corpus]
- [W4389964813] Tingting Dong, Qi Luo, Zhengtian Xu et al. (2022). Strategic Driver Repositioning in Ride-Hailing Networks with Dual Sourcing. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2023.104450 (title only)
- [W4366998567] Ezzat Elokda, Saverio Bolognani, Andrea Censi et al. (2023). A Self-Contained Karma Economy for the Dynamic Allocation of Common Resources. Dynamic Games and Applications. https://doi.org/10.1007/s13235-023-00503-0
- [W7168392202] Roman Engelhardt, Florian Dandl, Arslan Ali Syed et al. (2026). FleetPy: an open source simulator for reproducible research on mobility-on-demand services. European Transport Research Review. https://doi.org/10.1186/s12544-026-00823-3
- [W3124581460] Guiyun Feng, Guangwen Kong, Zizhuo Wang (2020). We Are on the Way: Analysis of On-Demand Ride-Hailing Systems. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2020.0880
- [W4315780632] Yiding Feng, Rad Niazadeh, Amin Saberi (2023). Two-Stage Stochastic Matching and Pricing with Applications to Ride Hailing. Operations Research. https://doi.org/10.1287/opre.2022.2398
- [W4403600382] Siyuan Feng, Taijie Chen, Yuhao Zhang et al. (2024). A multi-functional simulation platform for on-demand ride service operations. Communications in Transportation Research. https://doi.org/10.1016/j.commtr.2024.100141
- [W4415445431] Daniel Freund, Garrett J. Van Ryzin (2025). Pricing fast and slow: Limitations of dynamic pricing mechanisms in ride-hailing. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2025.105314 (title only)
- [W4289913123] Jie Gao, Xiaoming Li, Wang Chun et al. (2022). A Pricing Mechanism for Ride-Hailing Systems in the Presence of Driver Acceptance Uncertainty. IEEE Access. https://doi.org/10.1109/access.2022.3196684
- [W4414092878] Shuqin Gao, Xinyuan Wu, Antonis Dimakis et al. (2025). The impact of autonomous vehicles on ride-hailing platforms with strategic human drivers. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2025.105326
- [W3041136447] Nikhil Garg, Hamid Nazerzadeh (2020). Driver Surge Pricing. Management Science. https://doi.org/10.1287/mnsc.2021.4058
- [W4405178997] Shuxin Ge, Xiaobo Zhou, Tie Qiu (2024). R2Pricing: A MARL-Based Pricing Strategy to Maximize Revenue in MoD Systems With Ridesharing and Repositioning. IEEE Transactions on Mobile Computing. https://doi.org/10.1109/tmc.2024.3514124
- [W2912582449] Harish Guda, Upender Subramanian (2019). Your Uber Is Arriving: Managing On-Demand Workers Through Surge Pricing, Forecast Communication, and Worker Incentives. Management Science. https://doi.org/10.1287/mnsc.2018.3050
- [W3011617603] Xin Guo, Anran Hu, Renyuan Xu et al. (2022). A General Framework for Learning Mean-Field Games. Mathematics of Operations Research. https://doi.org/10.1287/moor.2022.1274 [outside corpus]
- [W2913525780] Moritz Hardt, Nimrod Megiddo, Christos H. Papadimitriou et al. (2016). Strategic Classification. Conference on Innovations in Theoretical Computer Science. https://doi.org/10.1145/2840728.2840730 [outside corpus]
- [W4414298153] Moritz Hardt, Celestine Mendler-Dünner (2025). Performative Prediction: Past and Future. Statistical Science. https://doi.org/10.1214/25-sts986 [outside corpus]
- [W3108844372] Shu He, Liangfei Qiu, Xusen Cheng (2022). Surge Pricing and Short-Term Wage Elasticity of Labor Supply in Real-Time Ridesharing Markets. MIS Quarterly. https://doi.org/10.25300/misq/2021/16367
- [W3127588010] Bin Hu, Ming Hu, Zhu Han (2021). Surge Pricing and Two-Sided Temporal Responses in Ride Hailing. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2020.0960
- [W7152119018] Beiming Hu, Paul Chung, Jason Fang (2026). Economic Incentives and Routing Behavior of LLM-Based Driver Agents in Ride-Hailing Markets. SSRN Electronic Journal. https://doi.org/10.2139/ssrn.6540150 (title only)
- [W4410380343] Matej Jusup, Kenan Zhang, Zhiyuan Hu et al. (2026). Scalable ride-sourcing vehicle rebalancing with service accessibility guarantee: A constrained mean-field reinforcement learning approach. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2026.105705
- [W2946755081] Emir Kamenica (2019). Bayesian Persuasion and Information Design. Annual Review of Economics. https://doi.org/10.1146/annurev-economics-080218-025739 [outside corpus]
- [W4255572092] Emir Kamenica, Matthew Aaron Gentzkow (2011). Bayesian Persuasion. American Economic Review. https://doi.org/10.1257/aer.101.6.2590 [outside corpus]
- [W2973682705] Renos Karamanis, Eleftherios Anastasiadis, Panagiotis Angeloudis et al. (2020). Assignment and Pricing of Shared Rides in Ride-Sourcing Using Combinatorial Double Auctions. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2020.2988356
- [W2951336360] Jintao Ke, Hai Yang, Xinwei Li et al. (2020). Pricing and equilibrium in on-demand ride-pooling markets. Transportation Research Part B Methodological. https://doi.org/10.1016/j.trb.2020.07.001 (title only)
- [W3039969618] Jintao Ke, Feng Xiao, Hai Yang et al. (2020). Learning to Delay in Ride-Sourcing Systems: A Multi-Agent Deep Reinforcement Learning Framework. IEEE Transactions on Knowledge and Data Engineering. https://doi.org/10.1109/tkde.2020.3006084
- [W2149247676] Ilan Kremer, Yishay Mansour, Motty Perry (2014). Implementing the “Wisdom of the Crowd”. Journal of Political Economy. https://doi.org/10.1086/676597 [outside corpus]
- [W7225409442] Korbinian Kügler, Carolin Schmidt, Florian Dandl et al. (2026). Regulating Autonomous Mobility-on-Demand Operators with Fixed and Adaptive Penalties: A Multi-Agent Reinforcement Learning Approach. arXiv. https://doi.org/10.48550/arxiv.2611.07122
- [W4389987707] Zhijie Lai, Sen Li (2023). Spatiotemporal Pricing and Fleet Management of Autonomous Mobility-on-Demand Networks: A Decomposition and Dynamic Programming Approach With Bounded Optimality Gap. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2023.3340253
- [W4281696093] Mathieu Laurière, Sarah Perrin, Julien Pérolat et al. (2022). Learning in Mean Field Games: A Survey. arXiv. https://doi.org/10.48550/arxiv.2205.12944 [outside corpus]
- [W3092764383] Sen Li, Hai Yang, Kameshwar R. Poolla et al. (2021). Spatial pricing in ride-sourcing markets under a congestion charge. Transportation Research Part B Methodological. https://doi.org/10.1016/j.trb.2021.07.004 (title only)
- [W4406164282] Ruijie Li, Haiyuan Chen, Xiaobo Liu et al. (2025). The VCG pricing policy with unit reserve prices for ride-sourcing is 34 -individual compatibility. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2024.104991
- [W4409847133] Yunpeng Li, Antonis Dimakis, Costas Courcoubetis (2025). Repositioning, Ride-matching, and Abandonment in On-demand Ride-hailing Platforms: A Mean Field Game Approach. arXiv. https://doi.org/10.48550/arxiv.2504.02346
- [W4403217479] Zhen Lian, Garrett J. Van Ryzin (2024). Capturing the Benefits of Autonomous Vehicles in Ride Hailing: The Role of Market Configuration. Management Science. https://doi.org/10.1287/mnsc.2020.03112
- [W4388420009] Gianfranco Liberona, David Salas, Léonard von Niederhäusern (2023). The Value of Shared Information for allocation of drivers in ride-hailing: a proof-of-concept study. Computational Management Science. https://doi.org/10.1007/s10287-023-00487-7 (title only)
- [W3190405541] Chenxi Liu, Chaoxiong Chen, Chao Chen (2021). META: A City-Wide Taxi Repositioning Framework Based on Multi-Agent Reinforcement Learning. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2021.3096226
- [W4386718352] Tianming Liu, Zhengtian Xu, Daniel Vignon et al. (2023). Threshold-based incentives for ride-sourcing drivers: Implications on supply management and welfare effects. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2023.104323 (title only)
- [W7118820677] Baolong Liu, Rowan Wang, Xuege Wang et al. (2026). Street Orders as an Outside Option: Incentives and Information Disclosure of Taxi-Hailing Platforms. Production and Operations Management. https://doi.org/10.1177/10591478261415704
- [W7161560478] Yanchao Liu (2026). Spatial Markov equilibrium models for taxi services: driver decision, search friction, and locational pricing. Transportation Research Part B Methodological. https://doi.org/10.1016/j.trb.2026.103491 (title only)
- [W4206697157] Hongyao Ma, Fei Fang, David C. Parkes (2021). Spatio-Temporal Pricing for Ridesharing Platforms. Operations Research. https://doi.org/10.1287/opre.2021.2178
- [W4404316905] Anna M. Maddux, Marko Maljkovic, Nikolas Geroliminis et al. (2024). 64th IEEE Conference on Decision and Control: CDC 2025 [Conference Reports]. IEEE Control Systems. https://doi.org/10.1109/mcs.2024.3467648 (OpenAlex title does not match the abstract, which describes no-regret learning of single-leader multi-follower Stackelberg games with an electric ride-hailing pricing case; cited for the abstract)
- [W4383113346] Marko Maljkovic, Gustav Nilsson, Nikolas Geroliminis (2023). Hierarchical Pricing Game for Balancing the Charging of Ride-Hailing Electric Fleets. IEEE Transactions on Control Systems Technology. https://doi.org/10.1109/tcst.2023.3286330
- [W2949391769] Yishay Mansour, Aleksandrs Slivkins, Vasilis Syrgkanis (2020). Bayesian Incentive-Compatible Bandit Exploration. Operations Research. https://doi.org/10.1287/opre.2019.1949 [outside corpus]
- [W3035048992] Celestine Mendler-Dünner, Juan C. Perdomo, Tijana Zrnic et al. (2020). Stochastic Optimization for Performative Prediction. neural information processing systems. https://doi.org/10.48550/arxiv.2006.06887 [outside corpus]
- [W4381059775] Mana Meskar, Shirin Aslani, Mohammad Modarres (2023). Spatio-temporal pricing algorithm for ride-hailing platforms where drivers can decline ride requests. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2023.104200 (title only)
- [W3130512562] John Arthur Miller, Juan C. Perdomo, Tijana Zrnic (2021). Outside the Echo Chamber: Optimizing the Performative Risk. International Conference on Machine Learning. https://doi.org/10.48550/arxiv.2102.08570 [outside corpus]
- [W2888078780] Smitha Milli, John P. Miller, Anca D. Dragan et al. (2019). The Social Cost of Strategic Classification. ACM Conference on Fairness, Accountability, and Transparency (FAccT). https://doi.org/10.1145/3287560.3287576 [outside corpus]
- [W4403443415] Jay Mulay, Diptangshu Sen, Juba Ziani (2024). On Rider Strategic Behavior in Ride-Sharing Platforms. arXiv. https://doi.org/10.48550/arxiv.2408.04272
- [W2955052367] Bat-hen Nahmias–Biran, Jimi B. Oke, Nishant Kumar et al. (2019). From Traditional to Automated Mobility on Demand: A Comprehensive Framework for Modeling On-Demand Services in SimMobility. Transportation Research Record Journal of the Transportation Research Board. https://doi.org/10.1177/0361198119853553
- [W4223571424] Adhyyan Narang, Evan Faulkner, Dmitriy Drusvyatskiy et al. (2022). Multiplayer Performative Prediction: Learning in Decision-Dependent Games. International Conference on Artificial Intelligence and Statistics. https://doi.org/10.48550/arxiv.2201.03398 [outside corpus]
- [W3215680536] Liang Ni, Bo Sun, Su Wang et al. (2021). Dynamic Pricing Mechanism Design for Electric Mobility-on-Demand Systems. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2021.3103199
- [W7214008800] Fapeng Nie, Xiang Li, Chang Zhou et al. (2026). The incentive schemes of ride-hailing platforms for passengers with heterogeneous behaviors: Coupons or priority matching?. Transportation Research Part E Logistics and Transportation Review. https://doi.org/10.1016/j.tre.2026.105254 (title only)
- [W4247188141] Mehdi Nourinejad, Mohsen Ramezani (2019). Ride-Sourcing modeling and pricing in non-equilibrium two-sided markets. Transportation Research Part B Methodological. https://doi.org/10.1016/j.trb.2019.05.019 (title only)
- [W3013077068] Menghai Pan, Weixiao Huang, Yanhua Li et al. (2020). DHPA: Dynamic Human Preference Analytics Framework: A Case Study on Taxi Drivers’ Learning Curve Analysis. ACM Transactions on Intelligent Systems and Technology. https://doi.org/10.1145/3360312
- [W3034367601] Juan C. Perdomo, Tijana Zrnic, Celestine Mendler-Dünner et al. (2020). Performative Prediction. International Conference on Machine Learning. https://doi.org/10.48550/arxiv.2002.06673 [outside corpus]
- [W4381946427] Mohsen Ramezani, Amir Hosein Valadkhani (2023). Dynamic ride-sourcing systems for city-scale networks - Part I: Matching design and model formulation and validation. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2023.104158
- [W3190396186] Benjamin Rivière, Soon‐Jo Chung (2021). H-TD2: Hybrid Temporal Difference Learning for Adaptive Urban Taxi Dispatch. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2021.3097297
- [W3157579470] Armin Sadeghi, Stephen L. Smith (2021). Rebalancing Self-Interested Drivers in Ride-Sharing Networks to Improve Customer Wait-Time. IEEE Transactions on Control of Network Systems. https://doi.org/10.1109/tcns.2021.3077830
- [W4416411553] Cemil Selcuk, Bilal Gokpinar (2025). Incentivizing Flexible Workers in the Gig Economy: The Case of Ride-Hailing. Production and Operations Management. https://doi.org/10.1177/10591478251403250
- [W4391554585] Bing Shi, Longyu Fu, Zhi Cao et al. (2024). A second-pricing based incentive-compatible mechanism for matching and pricing in ride-sharing. Expert Systems with Applications. https://doi.org/10.1016/j.eswa.2024.123377 (title only)
- [W2998590388] Zhenyu Shou, Xuan Sharon Di, Jieping Ye et al. (2019). Optimal passenger-seeking policies on E-hailing platforms using Markov decision process and imitation learning. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2019.12.005 (title only)
- [W7151002520] Wenbo Su, Jingu Mou, Zhengfeng Huang et al. (2026). Evolution of Driver Strategies Under Platform-Led Incentives: A Stackelberg–Evolutionary Game Model with Large-Scale Ride-Hailing Data. Systems. https://doi.org/10.3390/systems14040399
- [W7224093696] Yiheng Su, Emmanouil-Vasileios Vlatakis-Gkaragkounis (2026). The Complexity of Strategizing Against No-Regret Learners: Pure When It Is Easy, Hard Even When Mixed. arXiv. https://doi.org/10.48550/arxiv.2610.36261 [outside corpus]
- [W4390480742] Jiahui Sun, Haiming Jin, Zhaoxing Yang et al. (2024). Optimizing Long-Term Efficiency and Fairness in Ride-Hailing Under Budget Constraint via Joint Order Dispatching and Driver Repositioning. IEEE Transactions on Knowledge and Data Engineering. https://doi.org/10.1109/tkde.2023.3348491
- [W4416429278] Yaotian Tan, Shuyue Qian, Aoyong Li et al. (2025). Efficient and stable ride-pooling through a multi-level coalition formation game. Communications in Transportation Research. https://doi.org/10.1016/j.commtr.2025.100220
- [W4214532979] Wei Tang, Heng Wang, Yang Wang et al. (2022). A Bi-Level Optimization Model for Ride-Sourcing Platform’s Spatial Pricing Strategy. Journal of Advanced Transportation. https://doi.org/10.1155/2022/9120129
- [W4395676629] Terry A. Taylor (2024). Shared-Ride Efficiency of Ride-Hailing Platforms. Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2021.0545
- [W4220935623] Manish Tripathy, Jiaru Bai, Hans Sebastian Heese (2022). Driver collusion in ride‐hailing platforms. Decision Sciences. https://doi.org/10.1111/deci.12561
- [W3176707477] Sushil Mahavir Varma, Francisco Castro, Siva Theja Maguluri (2020). Near Optimal Control in Ride Hailing Platforms with Strategic Servers. arXiv. https://doi.org/10.48550/arxiv.2008.03762
- [W2803121249] Xiaolei Wang, Hai Yang, Daoli Zhu (2018). Driver-Rider Cost-Sharing Strategies and Equilibria in a Ridesharing Program. Transportation Science. https://doi.org/10.1287/trsc.2017.0801
- [W3084423993] Enshu Wang, Rong Gui Ding, Zhaoxing Yang et al. (2020). Joint Charging and Relocation Recommendation for E-Taxi Drivers via Multi-Agent Mean Field Hierarchical Reinforcement Learning. IEEE Transactions on Mobile Computing. https://doi.org/10.1109/tmc.2020.3022173
- [W4413800306] Yineng Wang, Xi Lin, Fang He et al. (2025). Efficiency and Interventions of Strategic Driver Relocation for Ride-Hailing Platforms. Production and Operations Management. https://doi.org/10.1177/10591478251376798
- [W7225074971] Xinyu Wang, Andrés Fielbaum (2026). When Disclosure Is Compulsory: Evaluating Ride-Hailing Rebalancing Policies with Self-Interested LLM Driver Agents. arXiv. https://doi.org/10.48550/arxiv.2610.41132
- [W4316814277] Jiaohong Xie, Yang Liu, Nan Chen (2023). Two-Sided Deep Reinforcement Learning for Dynamic Mobility-on-Demand Management with Mixed Autonomy. Transportation Science. https://doi.org/10.1287/trsc.2022.1188
- [W4294936110] Mingyue Xu, Peng Yue, Fan Yu et al. (2022). Multi-agent reinforcement learning to unify order-matching and vehicle-repositioning in ride-hailing services. International Journal of Geographical Information Science. https://doi.org/10.1080/13658816.2022.2119477
- [W7239753246] Yida Xu, Baichuan Mo, Zhengzhong Ricky You et al. (2026). Driver Surge Maps for Supply Rebalancing with Downstream Matching. arXiv. https://doi.org/10.48550/arxiv.2611.32001
- [W7134970793] Guixiang Yang, H. Zhang, Lin Qiu (2026). Joint taxi dispatch and station pricing optimization: A game-theoretic multi-agent reinforcement learning approach via alternating training. Energy. https://doi.org/10.1016/j.energy.2026.140715 (title only)
- [W4361802029] David Zar, Noam Hazon, Amos Azaria (2023). Information Disclosure for Increasing User Satisfaction From a Shared Ride. IEEE Access. https://doi.org/10.1109/access.2023.3262984
- [W3125064629] Liteng Zha, Yafeng Yin, Zhengtian Xu (2017). Geometric Matching and Spatial Pricing in Ride-Sourcing Markets. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2018.04.015 (title only)
- [W4230397650] Liteng Zha, Yafeng Yin, Yuchuan Du (2017). Surge pricing and labor supply in the ride-sourcing market. Transportation Research Part B Methodological. https://doi.org/10.1016/j.trb.2017.09.010 (title only)
- [W2343724996] Jie Zhang, Ding Wen, Shuai Zeng (2015). A Discounted Trade Reduction Mechanism for Dynamic Ridesharing Pricing. IEEE Transactions on Intelligent Transportation Systems. https://doi.org/10.1109/tits.2015.2506660
- [W3109631476] Xin Zhang, Yanhua Li, Xun S. Zhou et al. (2020). cGAIL: Conditional Generative Adversarial Imitation Learning—An Application in Taxi Drivers’ Strategy Learning. IEEE Transactions on Big Data. https://doi.org/10.1109/tbdata.2020.3039810
- [W4402626863] Zhongyun Zhang, Lei Yang, Jiajun Yao et al. (2024). Joint Optimization of Pricing, Dispatching and Repositioning in Ride-Hailing With Multiple Models Interplayed Reinforcement Learning. IEEE Transactions on Knowledge and Data Engineering. https://doi.org/10.1109/tkde.2024.3464563
- [W4416046574] Zhuoye Zhang, Jie Lin, Zhenwei Gong et al. (2025). The emergence of rideshare buddy-pooling behavior: Dynamic user choices and mobility platform operation decisions. Transportation Research Part C Emerging Technologies. https://doi.org/10.1016/j.trc.2025.105427 (title only)
- [W7212127705] Zuhao Zhang, Xu Liu, Kai Wan et al. (2026). ALIGN-HOLD: Experience Alignment for Real-Time Hold Control in Large-Scale Ride-Hailing Matching at DiDi. arXiv. https://doi.org/10.48550/arxiv.2609.09685
- [W2963821361] Daozhi Zhao, Mingyang Chen (2019). Ex-ante versus ex-post destination information model for on-demand service ride-sharing platform. Annals of Operations Research. https://doi.org/10.1007/s10479-019-03316-w (title only)
- [W3100997743] Ming Quan Zhou, Jin Jiarui, Weinan Zhang et al. (2019). Multi-Agent Reinforcement Learning for Order-dispatching via Order-Vehicle Distribution Matching. ACM Proceedings. no DOI
- [W3185918416] Zheng Zhu, Jintao Ke, Hai Wang (2021). A mean-field Markov decision process model for spatial-temporal subsidies in ride-sourcing markets. Transportation Research Part B Methodological. https://doi.org/10.1016/j.trb.2021.06.014 (title only)
- [W3177232297] Tijana Zrnic, Eric Mazumdar, Shankar Sastry et al. (2021). Who Leads and Who Follows in Strategic Classification?. neural information processing systems. https://doi.org/10.48550/arxiv.2106.12529 [outside corpus]
