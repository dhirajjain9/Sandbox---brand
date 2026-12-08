"""Brand-tagged seller feedback (9d) from Keepa: the seller that sells the brand itself, not the Buy Box reseller.

User, 8 Dec: 'instead of fetching generic seller feedback, put the brand in Keepa filter and get output only for that
specific brand tagged to seller'. Buy Box sellers of the big brands are mostly resellers (RetailEZ holds 10 of 15), so
the seller input measured the reseller, not the brand.

Steps (Keepa MCP, amazon.in):
1. seller_finder {"primaryBrand": [<brands>], "activeOnly": true} -> sellers whose main brand is one of ours
   (default sort = lifetime rating count, biggest first).
2. get_seller (includeStatistics) on those sellers -> name, business name, rating history, top brands with their share.
3. Per brand, the brand-tagged seller = active seller whose top brand is the brand, highest share of its catalogue in
   that brand, ties broken by lifetime ratings; the seller name / business name matching the brand is recorded.
Raw responses are saved by `harvest` from the agents' and this session's transcripts (never retyped):
data/raw/keepa/sellers/<sellerId>.json (gitignored).

Run: python -m pipeline.keepa_brand_seller harvest | build
Output: runs/_brand_screen/brand_tagged_sellers.csv
"""
import glob
import json
import os
import re
import sys

import pandas as pd

DIR = "data/raw/keepa/sellers"
OUT = "runs/_brand_screen/brand_tagged_sellers.csv"
TRANSCRIPTS = [os.path.expanduser("~/.claude/projects/*/*/subagents/*.jsonl"),
               os.path.expanduser("~/.claude/projects/*/*.jsonl")]


def _results(f):
    """(tool input, parsed result) pairs for get_seller calls in one transcript."""
    calls, out = {}, []
    for line in open(f, encoding="utf-8", errors="ignore"):
        if "get_seller" not in line and "tool_result" not in line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        for c in (d.get("message") or {}).get("content") or []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use" and c.get("name", "").endswith("Keepa__get_seller"):
                calls[c["id"]] = c.get("input", {})
            elif c.get("type") == "tool_result" and c.get("tool_use_id") in calls:
                body = c.get("content")
                if isinstance(body, list):
                    body = "".join(x.get("text", "") for x in body if isinstance(x, dict))
                try:
                    out.append((calls[c["tool_use_id"]], json.loads(body)))
                except Exception:
                    pass
    return out


def _sellers(res):
    s = res.get("sellers", res)
    if isinstance(s, dict):
        return [dict(v, sellerId=v.get("sellerId", k)) for k, v in s.items() if isinstance(v, dict)]
    return [x for x in s if isinstance(x, dict)] if isinstance(s, list) else []


def harvest():
    os.makedirs(DIR, exist_ok=True)
    n = 0
    for pat in TRANSCRIPTS:
        for f in sorted(glob.glob(pat), key=os.path.getmtime):
            for inp, res in _results(f):
                if inp.get("domain") != "in":
                    continue
                for s in _sellers(res):
                    sid = s.get("sellerId")
                    if sid:
                        json.dump(s, open(f"{DIR}/{sid}.json", "w"))
                        n += 1
    print(f"{n} seller records written; {len(glob.glob(DIR + '/*.json'))} sellers on disk")


def _norm(x):
    return re.sub(r"[^a-z0-9]", "", str(x).lower())


def build(brands=None):
    if brands is None:
        brands = pd.read_csv("runs/_brand_screen/audit_shortlist.csv")[["no", "key", "brand"]]
    recs = [json.load(open(f)) for f in glob.glob(DIR + "/*.json")]
    if recs:
        print("fields:", sorted(recs[0].keys()))
    rows = []
    for b in brands.itertuples():
        nb = _norm(b.brand)
        cands = []
        for s in recs:
            top = s.get("topBrands") or s.get("brands") or []
            shares = {}
            for t in top:
                if isinstance(t, dict):
                    shares[_norm(t.get("brand") or t.get("name"))] = t.get("share") or t.get("percent") or t.get("count")
            if nb not in shares and _norm(s.get("primaryBrand", "")) != nb:
                continue
            name = f"{s.get('sellerName', '')} {s.get('businessName', '')}"
            cands.append({"seller_id": s.get("sellerId"), "seller": s.get("sellerName"),
                          "business": s.get("businessName"), "brand_share": shares.get(nb),
                          "name_match": nb[:5] in _norm(name), "ratings_lifetime": s.get("ratingCountLifetime")
                          or s.get("currentRatingCount"), **{k: s.get(k) for k in s if "ating" in k and not isinstance(s.get(k), (list, dict))}})
        if not cands:
            rows.append({"no": b.no, "key": b.key, "brand": b.brand, "status": "no brand-tagged seller found"})
            continue
        c = pd.DataFrame(cands).sort_values(["name_match", "brand_share", "ratings_lifetime"], ascending=False,
                                            na_position="last")
        rows.append({"no": b.no, "key": b.key, "brand": b.brand, "status": "ok", "candidates": len(c),
                     **c.iloc[0].to_dict()})
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(out.to_string(index=False, max_colwidth=30))


if __name__ == "__main__":
    {"harvest": harvest, "build": build}[sys.argv[1]]()
