#!/usr/bin/env python3
"""Check that every OpenAlex W-id cited in docs/ exists.

Ids found in the local corpus are accepted directly; any other id is looked up
in the OpenAlex API. Reference-list lines of the form `- [Wid] ... Title ...`
are also checked: the listed title must match the OpenAlex title.

Usage: python3 scripts/verify_citations.py [docs_dir]
Exit code 1 if any id is missing or any title mismatches.
"""
import json, glob, re, sys, time, urllib.request, difflib

docs = sys.argv[1] if len(sys.argv) > 1 else "docs"
corpus = {}
for f in glob.glob("data/corpus/*.json"):
    for w in json.load(open(f))["works"]:
        corpus[w["openalex"].rsplit("/", 1)[-1]] = w["title"] or ""

def lookup(wid):
    url = f"https://api.openalex.org/works/{wid}?select=id,title"
    for a in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r).get("title") or ""
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 ** a)
        except Exception:
            time.sleep(2 ** a)
    return None

def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", (s or "").lower())

bad = 0; checked = {}
for path in sorted(glob.glob(f"{docs}/**/*.md", recursive=True)):
    text = open(path).read()
    ids = set(re.findall(r"\bW\d{6,11}\b", text))
    for wid in sorted(ids):
        if wid not in checked:
            checked[wid] = corpus.get(wid) if wid in corpus else lookup(wid)
        if checked[wid] is None:
            print(f"MISSING  {path}: {wid}"); bad += 1
    for m in re.finditer(r"^- \[(W\d+)\]\s*(.+)$", text, re.M):
        wid, line = m.groups(); real = checked.get(wid)
        if not real:
            continue
        r = norm(real)
        score = max((difflib.SequenceMatcher(None, r, norm(line)[i:i+len(r)]).ratio()
                     for i in range(0, max(1, len(norm(line)) - len(r) + 1), 3)), default=0)
        if score < 0.8:
            print(f"TITLE?   {path}: {wid} expected '{real[:80]}'"); bad += 1
    print(f"{path}: {len(ids)} ids")
print(f"unique ids checked: {len(checked)}, in corpus: {sum(1 for k in checked if k in corpus)}, problems: {bad}")
sys.exit(1 if bad else 0)
