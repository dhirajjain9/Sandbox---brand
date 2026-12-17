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


SAVED = os.path.expanduser("~/.claude/projects/*/*/tool-results/mcp-Keepa-get_seller-*.txt")  # large results


def harvest():
    os.makedirs(DIR, exist_ok=True)
    n = 0
    for f in sorted(glob.glob(SAVED), key=os.path.getmtime):  # domain not recorded in the file: India-only job
        try:
            res = json.load(open(f))
        except Exception:
            continue
        for s in _sellers(res):
            if s.get("sellerId"):
                json.dump(s, open(f"{DIR}/{s['sellerId']}.json", "w"))
                n += 1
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


# Keepa brand names to match per shortlist key, where the list name is not the Amazon brand (company groups and renamed
# rows, 17 Dec). The first name is also used for the seller-name check.
MATCH = {"milton": ["MILTON", "Milton Pro Cook", "Spotzero by Milton"], "borosil": ["Borosil", "Larah by Borosil", "Larah"],
         "trident": ["Trident", "myTrident"], "hauskinder": ["haus & kinder"], "scotchbrite": ["Scotch-Brite"],
         "ecovacs": ["Frootle", "ecovacs", "coway", "instant pot", "instant", "nutricook", "kuvings", "tineco", "levoit",
                     "cosori", "hoover", "thermos"]}


def build(brands=None):
    if brands is None:
        brands = pd.read_csv("runs/_brand_screen/audit_shortlist.csv")[["no", "key", "brand"]]
    recs = [json.load(open(f)) for f in glob.glob(DIR + "/*.json")]
    rows = []
    for b in brands.itertuples():
        names = [_norm(x) for x in MATCH.get(b.key, [b.brand])]
        nb = names[0]
        cands = []
        for s in recs:
            top = [t for t in s.get("topBrands") or [] if isinstance(t, dict)]
            tot = sum(t.get("productCount") or 0 for t in top) or None
            hit = [t for t in top if _norm(t.get("brand")) in names]
            if not hit or not tot:
                continue
            rc, pp = s.get("ratingCounts") or {}, s.get("positiveRatingPercent") or {}
            cands.append({"seller_id": s["sellerId"], "seller": s.get("name"),
                          "brand_products": sum(t.get("productCount") or 0 for t in hit),
                          "brand_share": round(sum(t.get("productCount") or 0 for t in hit) / tot, 2),
                          "top_brand": _norm(top[0].get("brand")) in names,
                          "name_match": nb[:5] in _norm(s.get("name")),
                          "buybox_new_pct": s.get("buyBoxNewOwnershipRatePercent"),
                          **{f"ratings_{k}": rc.get(k) for k in ("last30Days", "last90Days", "last365Days", "lifetime")},
                          **{f"positive_{k}": pp.get(k) for k in ("last30Days", "last90Days", "last365Days", "lifetime")}})
        if not cands:
            rows.append({"no": b.no, "key": b.key, "brand": b.brand, "status": "no brand-tagged seller in the lookup"})
            continue
        c = pd.DataFrame(cands).sort_values(["name_match", "brand_products", "ratings_lifetime"], ascending=False)
        top = c.iloc[0].to_dict()
        # usable 9d reading: the seller must be tied to the brand (name match or the brand is its top brand)
        tied = bool(top["name_match"] or top["top_brand"])
        rows.append({"no": b.no, "key": b.key, "brand": b.brand,
                     "status": "brand-tagged" if tied else "only resellers", "candidates": len(c),
                     "other_sellers": "; ".join(f"{r.seller} ({r.brand_products})" for r in c.iloc[1:4].itertuples()),
                     **top})
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    cols = ["no", "brand", "status", "seller", "brand_products", "brand_share", "ratings_last90Days",
            "positive_last90Days", "positive_last365Days", "candidates"]
    print(out[[c for c in cols if c in out]].to_string(index=False, max_colwidth=28))


def keepa_record(sid):
    f = f"{DIR}/{sid}.json"
    return json.load(open(f)) if os.path.exists(f) else None


def nonpositive_90d(rec, min_ratings=5):
    """9d measure (principal rule, user 8 Dec): 1 - Keepa positive % over 90 days (1-3 star share)."""
    if not rec:
        return None
    n = (rec.get("ratingCounts") or {}).get("last90Days") or 0
    pos = (rec.get("positiveRatingPercent") or {}).get("last90Days")
    return None if n < min_ratings or pos is None else round(1 - pos / 100, 3)


def peers():
    """Full-screen peer benchmark re-measured on Keepa: runs/_benchmarks/seller_feedback_peers_keepa.csv."""
    src = sorted(glob.glob("runs/_benchmarks/seller_feedback_peers_2*.csv"))[-1]
    d = pd.read_csv(src)
    recs = {r: keepa_record(r) for r in d.seller_id}
    d["nonpositive_90d"] = [nonpositive_90d(recs[r]) for r in d.seller_id]
    d["ratings_90d_keepa"] = [((recs[r] or {}).get("ratingCounts") or {}).get("last90Days") for r in d.seller_id]
    d["source"] = "Keepa get_seller, 100 - positive % (90 days)"
    d.to_csv("runs/_benchmarks/seller_feedback_peers_keepa.csv", index=False)
    print(d[["category_group", "seller", "negative_90d", "nonpositive_90d", "ratings_90d_keepa", "note"]].to_string(index=False))
    print("missing:", d.nonpositive_90d.isna().sum())


# Which matched sellers count as the brand's own (principal rule: brand-owned, never a reseller).
# name_match = seller name carries the brand; these are owners whose company name differs (checked by hand, 8 Dec).
BRAND_OWNED = {"aquaguard": "Eureka Forbes (owner)", "partypropz": "Bracheium Brand Technologies (owner)",
               # user, 14 Dec: the 6 held sellers count as the brand's own ('Yes')
               "havells": "Unit99", "nilkamal": "Goodservices", "desidiya": "ELAAR Store", "agaro": "'AUTHORISED SELLER'",
               "faber": "Oflame store", "robustt": "AVA International"}
# 16 Dec re-check (Keepa seller_finder brands=...): Solimo's own seller = Clicktech Retail Private Ltd (Amazon-affiliated
# retail arm; Solimo is its top brand, 30,118 products). Mangaldeep (ITC) is sold only by grocery resellers (Sri kamadhenu,
# MORE stores, PARAS FOOD PRODUCTS) -> 'only resellers', 9d blank.
BRAND_OWNED["amazonbrandsolimo"] = "Clicktech Retail (Amazon-affiliated)"
# 17 Dec benchmark additions: haus & kinder's only big seller is Samara Retail (851 listings, haus & kinder its sole top
# brand). Scotch-Brite: 3M's own seller accounts list no Scotch-Brite (only resellers such as Global Decor) -> blank.
BRAND_OWNED["hauskinder"] = "Samara Retail (sole brand)"
# Wrong matches: blank until the brand's own seller is found.
HELD = {"philips": "'PHILIPS ORIGINAL STORE' matches the name but has 7 lifetime ratings and is not Philips/Versuni India (17 Dec)"}


def peer_group(super_category, category):
    """Tree placement -> the 4 seller-peer groups of runs/_benchmarks/seller_feedback_peers_keepa.csv."""
    if category == "Furniture":
        return "Furniture"
    return {"Home Appliances": "Kitchen & home appliances", "Kitchen & Dining": "Kitchen & home appliances",
            "Furnishings": "Home furnishings"}.get(super_category, "Home decor & candles")


def nined():
    """9d per audit brand -> runs/_brand_screen/brand_seller_9d.csv (read by brand_screen_bulk)."""
    d = pd.read_csv(OUT)
    a = pd.read_csv("runs/_brand_screen/audit_shortlist.csv")[["no", "super_category", "category"]]
    d = d.merge(a, on="no", how="left")
    pk = pd.read_csv("runs/_benchmarks/seller_feedback_peers_keepa.csv").dropna(subset=["nonpositive_90d"])
    med = pk[pk.note.fillna("") != "screened brand"].groupby("category_group").nonpositive_90d.median()
    rows = []
    for _, r in d.iterrows():
        grp = peer_group(r.super_category, r.category)
        n90 = r.get("ratings_last90Days")
        own = r.status == "brand-tagged" and r.key not in HELD and (r.name_match is True or r.name_match == "True"
                                                                   or r.key in BRAND_OWNED)
        if r.status != "brand-tagged":
            why, v = r.status, None
        elif r.key in HELD:
            why, v = "held: " + HELD[r.key], None
        elif not own:
            why, v = "not clearly brand-owned", None
        elif pd.isna(n90) or n90 < 5:
            why, v = "under 5 ratings in 90 days", None
        else:
            why, v = "brand-owned seller", round(1 - r.positive_last90Days / 100, 3)
        rows.append({"key": r.key, "brand": r.brand, "seller": r.seller, "seller_id": r.seller_id, "ratings_90d": n90,
                     "nonpositive_90d": v, "peer_group": grp, "peer_median": round(float(med[grp]), 3),
                     "9d": None if v is None else round(v / med[grp], 3), "status_9d": why,
                     "measure": "1-3 star share (Keepa, neutral included)"})
    o = pd.DataFrame(rows)
    o.to_csv("runs/_brand_screen/brand_seller_9d.csv", index=False)
    print(o[["key", "seller", "nonpositive_90d", "peer_group", "peer_median", "9d", "status_9d"]].to_string(index=False))
    print("9d set:", o["9d"].notna().sum(), "of", len(o))


if __name__ == "__main__":
    {"harvest": harvest, "build": build, "peers": peers, "nined": nined}[sys.argv[1]]()
