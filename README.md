# ride-hailing

A consolidated map of research on ride-hailing (ride-sourcing, mobility-on-demand, TNCs): what is
known, where the literature disagrees, and which open problems matter most.

## Start here

- **[docs/open_problems.md](docs/open_problems.md)** has nine cross-cutting open problems, three
  root causes behind them, and entry points that can be tackled with public data.
- **[docs/landscape/](docs/landscape/)** has five detailed literature reviews. Each one covers the state
  of knowledge, methods, contradictions and 7–8 ranked open problems:

  | File | Covers |
  |---|---|
  | [operations_algorithms.md](docs/landscape/operations_algorithms.md) | matching, dispatch, repositioning, pooling, reinforcement learning, demand forecasting, simulators |
  | [economics_markets.md](docs/landscape/economics_markets.md) | surge and spatial pricing, market equilibrium, commissions, competition, regulation |
  | [labor_equity_safety.md](docs/landscape/labor_equity_safety.md) | driver earnings, algorithmic management, worker classification, fairness, safety, Global South |
  | [urban_impacts.md](docs/landscape/urban_impacts.md) | VMT, congestion, emissions, transit substitution, adoption, car ownership, MaaS |
  | [autonomous_electric_fleets.md](docs/landscape/autonomous_electric_fleets.md) | shared autonomous vehicles, robotaxi safety, mixed fleets, EV charging, grid, batteries |

- **[docs/deep_dives/strategic_agents/](docs/deep_dives/strategic_agents/)** is a deep dive on problem 2,
  algorithms for strategic and learning drivers. It contains:
  - [methods.md](docs/deep_dives/strategic_agents/methods.md): modelling approaches and a gap matrix.
  - [evidence.md](docs/deep_dives/strategic_agents/evidence.md): measured behaviour and its magnitudes.
  - [research_questions.md](docs/deep_dives/strategic_agents/research_questions.md): candidate research
    questions and a recommended programme.
- **[docs/bibliography.md](docs/bibliography.md)** lists the full harvested corpus (868 works) by theme.
- **[data/corpus_index.csv](data/corpus_index.csv)** is the same corpus as a flat table (OpenAlex id,
  year, citations, title, venue, DOI, themes).

## Layout

```
data/corpus/<theme>.json   raw OpenAlex records (title, authors, venue, DOI, citations, abstract)
data/corpus_index.csv      flat index of the corpus
docs/                      syntheses and bibliography
scripts/                   harvesting, bibliography and citation-check tools
```

## Reproduce or update

```bash
python3 scripts/harvest_openalex.py      # re-harvest the corpus (edit THEMES to add topics)
python3 scripts/build_bibliography.py    # rebuild docs/bibliography.md and data/corpus_index.csv
python3 scripts/verify_citations.py      # check every OpenAlex id cited in docs/ exists and titles match
```

The scripts use only the Python standard library and the public OpenAlex API.

## Citation conventions

Inline citations take the form `(Author et al., Year; W123456789)`. The `W…` code is the OpenAlex work
id, so any work can be found at `https://openalex.org/W123456789`. Markers in the text:

- `[inferred]`: a claim that goes beyond what the cited source states.
- `title only`: a work cited from its title because no abstract was available.

## Scope and limitations

This is a narrative/integrative review, not a systematic review.

- The corpus is built from citation-ranked keyword searches, so it under-represents very recent and
  non-English work.
- Some figures come from secondary summaries; these are flagged where they appear.
