#!/usr/bin/env python3
"""Harvest ride-hailing literature from OpenAlex, one JSON file per theme.

For each theme two pulls are made: the most-cited works (all years) and the
most-cited recent works (2023 onward), so that both foundations and the
current frontier are represented. Abstracts are rebuilt from OpenAlex's
inverted index.

Usage: python3 scripts/harvest_openalex.py [--per-pull 50] [--themes-file f.json --out dir]
"""
import argparse, json, re, time, urllib.parse, urllib.request, pathlib

BASE = "https://api.openalex.org/works"
SELECT = ("id,doi,title,publication_year,cited_by_count,authorships,"
          "primary_location,abstract_inverted_index,type")

THEMES = {
    "matching_dispatch": '("ride-hailing" OR "ride-sourcing" OR "mobility on demand" OR taxi) AND (matching OR dispatch OR "order dispatching" OR assignment)',
    "pricing_surge": '("ride-hailing" OR "ride-sourcing" OR "ride-sharing" OR Uber) AND ("surge pricing" OR "dynamic pricing" OR "spatial pricing" OR commission)',
    "repositioning_rebalancing": '("ride-hailing" OR "mobility on demand" OR taxi OR "autonomous mobility") AND (rebalancing OR repositioning OR "fleet management" OR "vehicle relocation")',
    "pooling_ridesharing": '("ride-pooling" OR "ridesharing" OR "shared rides" OR "ride-splitting" OR "dial-a-ride") AND (matching OR pooling OR "high-capacity")',
    "demand_forecasting": '("ride-hailing" OR taxi OR "ride-sourcing" OR "online car-hailing") AND ("demand forecasting" OR "demand prediction" OR "supply-demand" OR "spatiotemporal prediction")',
    "reinforcement_learning": '("ride-hailing" OR "ride-sharing" OR taxi OR "mobility on demand") AND ("reinforcement learning" OR "multi-agent" OR "deep learning") AND (dispatch OR repositioning OR fleet)',
    "driver_labor": '("ride-hailing" OR Uber OR Lyft OR "gig economy") AND (drivers OR earnings OR labor OR "labour" OR "algorithmic management" OR wages)',
    "autonomous_fleets": '("shared autonomous vehicles" OR "autonomous mobility-on-demand" OR robotaxi OR "autonomous taxi") AND (fleet OR simulation OR operations)',
    "electrification_charging": '("electric vehicle" OR electrification OR charging) AND ("ride-hailing" OR "ride-sourcing" OR "mobility on demand" OR taxi fleet)',
    "congestion_emissions": '("ride-hailing" OR "ride-sourcing" OR "transportation network companies" OR Uber) AND (congestion OR emissions OR "vehicle miles traveled" OR deadheading)',
    "transit_interaction": '("ride-hailing" OR "ride-sourcing" OR "transportation network companies" OR Uber) AND ("public transit" OR "public transport" OR "first mile" OR substitution OR complement)',
    "fairness_equity": '("ride-hailing" OR "ride-sourcing" OR Uber OR "mobility on demand") AND (fairness OR equity OR discrimination OR accessibility)',
    "regulation_policy": '("ride-hailing" OR "ride-sourcing" OR "transportation network companies" OR Uber) AND (regulation OR policy OR "congestion charge" OR "minimum wage" OR cap)',
    "competition_platforms": '("ride-hailing" OR "ride-sourcing" OR "two-sided market") AND (competition OR "multi-homing" OR platform OR "market power")',
    "safety_trust": '("ride-hailing" OR "ride-sourcing" OR Uber OR Didi) AND (safety OR crime OR trust OR accidents OR crashes)',
    "travel_behavior_adoption": '("ride-hailing" OR "ride-sourcing" OR "transportation network companies") AND (adoption OR "travel behavior" OR "mode choice" OR survey)',
    "simulation_benchmarks": '("ride-hailing" OR "ride-sourcing" OR "mobility on demand" OR taxi) AND (simulator OR simulation OR benchmark OR dataset OR "digital twin")',
    "market_equilibrium_economics": '("ride-hailing" OR "ride-sourcing" OR "on-demand ride") AND (equilibrium OR "two-sided" OR "wild goose chase" OR "matching function" OR welfare)',
}

def rebuild_abstract(inv):
    if not inv:
        return ""
    pos = []
    for word, idxs in inv.items():
        for i in idxs:
            pos.append((i, word))
    return " ".join(w for _, w in sorted(pos))

def fetch(search, per_page, extra_filter=""):
    filt = "type:article|preprint|review"
    if extra_filter:
        filt += "," + extra_filter
    filt += ",title_and_abstract.search:" + search
    params = {"filter": filt, "sort": "cited_by_count:desc",
              "per-page": str(per_page), "select": SELECT}
    url = BASE + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)["results"]
        except Exception as e:
            time.sleep(2 ** attempt)
            last = e
    raise last

CORE = re.compile(r"ride.?hail|ride.?sourc|ride.?shar|ride.?pool|ride.?split|taxi|mobility.on.demand|"
                  r"\buber\b|\blyft\b|\bdidi\b|transportation network compan|car.?hailing|e.?hailing|"
                  r"robotaxi|shared autonomous|autonomous mobility|dial.a.ride|on.demand (?:ride|mobility|transport)", re.I)

def relevant(r):
    return bool(CORE.search((r["title"] or "") + " " + r["abstract"]))

def slim(w):
    loc = w.get("primary_location") or {}
    src = (loc.get("source") or {}).get("display_name")
    return {
        "openalex": w["id"],
        "doi": w.get("doi"),
        "title": w.get("title"),
        "year": w.get("publication_year"),
        "venue": src,
        "cited_by": w.get("cited_by_count"),
        "authors": [a["author"]["display_name"] for a in w.get("authorships", [])][:8],
        "abstract": rebuild_abstract(w.get("abstract_inverted_index"))[:2500],
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-pull", type=int, default=50)
    ap.add_argument("--out", default="data/corpus")
    ap.add_argument("--themes-file", help="JSON file mapping theme name to boolean query; replaces built-in THEMES")
    ap.add_argument("--no-core-filter", action="store_true", help="keep works without ride-hailing terms (for cross-domain themes)")
    a = ap.parse_args()
    themes = json.load(open(a.themes_file)) if a.themes_file else THEMES
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for theme, q in themes.items():
        seen, rows = set(), []
        for label, f in (("foundational", ""), ("recent", "from_publication_date:2023-01-01")):
            for w in fetch(q, a.per_pull, f):
                if w["id"] in seen or not w.get("title"):
                    continue
                seen.add(w["id"]); r = slim(w); r["pull"] = label
                if a.no_core_filter or relevant(r):
                    rows.append(r)
            time.sleep(0.3)
        (out / f"{theme}.json").write_text(json.dumps({"theme": theme, "query": q, "works": rows}, indent=1, ensure_ascii=False))
        print(f"{theme}: {len(rows)} works")

if __name__ == "__main__":
    main()
