#!/usr/bin/env python3
"""Build docs/bibliography.md (by theme) and data/corpus_index.csv from the corpus."""
import json, glob, csv, pathlib

rows = {}
themes = {}
for f in sorted(glob.glob("data/corpus/*.json")):
    d = json.load(open(f)); t = d["theme"]; themes[t] = []
    for w in d["works"]:
        wid = w["openalex"].rsplit("/", 1)[-1]
        themes[t].append(wid)
        r = rows.setdefault(wid, {**w, "id": wid, "themes": []})
        r["themes"].append(t)

with open("data/corpus_index.csv", "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["openalex_id", "year", "cited_by", "title", "first_author", "venue", "doi", "themes"])
    for r in sorted(rows.values(), key=lambda r: -(r["cited_by"] or 0)):
        wr.writerow([r["id"], r["year"], r["cited_by"], r["title"], (r["authors"] or [""])[0],
                     r["venue"] or "", r["doi"] or "", ";".join(r["themes"])])

def fmt(r):
    au = r["authors"] or []
    a = ", ".join(au[:3]) + (" et al." if len(au) > 3 else "")
    doi = f" {r['doi']}" if r["doi"] else ""
    return f"- [{r['id']}] {a} ({r['year']}). {r['title']}. *{r['venue'] or 'n/a'}*. Cited by {r['cited_by']}.{doi}"

out = ["# Ride-hailing corpus bibliography", "",
       f"{len(rows)} unique works harvested from OpenAlex (see `scripts/harvest_openalex.py`). "
       "Grouped by theme; within a theme, sorted by citation count. Some entries are off-topic search noise "
       "and were screened out during synthesis; this list is the raw corpus, not a curated reading list.", ""]
for t, ids in themes.items():
    out += [f"## {t.replace('_', ' ').title()} ({len(ids)})", ""]
    for wid in sorted(ids, key=lambda i: -(rows[i]["cited_by"] or 0)):
        out.append(fmt(rows[wid]))
    out.append("")
pathlib.Path("docs/bibliography.md").write_text("\n".join(out))
print(len(rows), "works")
