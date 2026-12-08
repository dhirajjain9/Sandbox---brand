"""Keepa history for each brand's hero products -> bulk-screen inputs 3b, 4a, 10a, 10b, 10f (step B of the bulk/full gap).

    python -m pipeline.keepa_hero queue           # build runs/_keepa/hero_queue.csv from the bulk screen's product rows
    python -m pipeline.keepa_hero next [N]        # next N queued ASINs not yet saved (default 55)
    python -m pipeline.keepa_hero status
    python -m pipeline.keepa_hero metrics         # -> runs/_keepa/hero_metrics.csv (per ASIN) + hero_brand_metrics.csv

Queue: every brand in runs/_brand_screen/brand_scores.csv with Amazon home listings; its top 3 families by revenue,
each family's biggest ASIN. Ordered round-robin (every brand's hero #1, then #2, then #3) and within a round by
tag (Target, Established, Listed, Roll-up, Amazon private label, Not on our lists), then by revenue, so stopping
early still leaves each brand's top hero.
Fetch: Keepa get_price_history, domain in, days 400, dataTypes SALES, CATEGORY_SALES_RANKS, NEW, LISTPRICE,
maxPointsPerSeries 100 (1 token), saved verbatim as data/raw/keepa/hero_history/<ASIN>.json (gitignored).
Keepa refills 1 token a minute: about 55 an hour.

Metric definitions are the full screen's hero-history rules (pipeline/h10_history_metrics.py), on Keepa series:
  3b  = 1 - median main-category rank, last 30 days / median, same 30 days a year earlier
  4a  = months of the last 12 whose median sub-category rank (deepest category with a series) is 100 or better
  10a = 1 - median price (NEW) / list price, last 90 days
  10b = days a month with price at or below 90% of the 12-month median price
  10f = median rank on non-deal days / median rank on deal days (5+ deal days, else blank)
Brand value = revenue-weighted mean over its fetched heroes (4a, 10b: plain mean; 3b, 10f: median).
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

QUEUE = "runs/_keepa/hero_queue.csv"
DIR = "data/raw/keepa/hero_history"
TAGS = ["Target", "Established", "Listed", "Roll-up", "Amazon private label", "Not on our lists"]


def done():
    return {os.path.basename(f)[:-5] for f in glob.glob(f"{DIR}/*.json")}


def build_queue():
    from pipeline.brand_screen_bulk import products
    r = pd.read_csv("runs/_brand_screen/brand_scores.csv")
    r = r[r.amazon_lakh_month > 0][["key", "brand", "tag", "amazon_lakh_month"]]
    d = products()
    d = d[d.key.isin(r.key) & (d.rev > 0)]
    fam = d.groupby(["key", "family"]).rev.sum().rename("fam_rev").reset_index()
    fam["hero"] = fam.groupby("key").fam_rev.rank(ascending=False, method="first").astype(int)
    fam = fam[fam.hero <= 3]
    best = d.sort_values(["detail", "rev"], ascending=False).drop_duplicates("family")[["family", "ASIN", "Title", "Price", "rev",
                                                                                       "Subcategory", "sub_category"]]
    q = fam.merge(best, on="family").merge(r, on="key")
    q["tag_order"] = q.tag.map({t: i for i, t in enumerate(TAGS)}).fillna(len(TAGS))
    q = q.sort_values(["hero", "tag_order", "amazon_lakh_month"], ascending=[True, True, False]).drop_duplicates("ASIN")
    q = q[["key", "brand", "tag", "hero", "ASIN", "Title", "Price", "rev", "fam_rev", "Subcategory", "sub_category", "amazon_lakh_month"]]
    q.to_csv(QUEUE, index=False)
    print(f"{len(q)} hero ASINs for {q.key.nunique()} brands:", q.groupby("hero").size().to_dict())


def series(js, name):
    s = js.get("series", {}).get(name) or {}
    p = pd.DataFrame(s.get("points", []))
    if p.empty:
        return pd.Series(dtype=float)
    return pd.Series(p.value.values, index=pd.to_datetime(p.date)).astype(float)


def daily(s, end):
    """step series -> one value a day (last known), from first point to end"""
    if s.empty:
        return s
    s = s[~s.index.duplicated(keep="last")].sort_index()
    idx = pd.date_range(s.index.min().normalize(), end.normalize(), freq="D", tz=s.index.tz)
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def asin_metrics(js):
    end = pd.Timestamp("now", tz="UTC")
    out = {}
    rank = daily(series(js, "SALES"), end)
    price = daily(series(js, "NEW"), end)
    lp = daily(series(js, "LISTPRICE"), end)
    if len(rank.dropna()):
        now = rank[rank.index > end - pd.Timedelta(days=30)].median()
        ya = rank[(rank.index > end - pd.Timedelta(days=395)) & (rank.index <= end - pd.Timedelta(days=365))].median()
        if pd.notna(now) and pd.notna(ya) and ya > 0:
            out["3b"] = 1 - now / ya
    # sub-category rank: deepest non-main category with the longest series
    cats = (js.get("series", {}).get("CATEGORY_SALES_RANKS") or {}).get("categories", [])
    best = None
    for c in cats:
        if c.get("main"):
            continue
        p = pd.DataFrame(c.get("points", []))
        if p.empty or p.value.notna().sum() < 3:
            continue
        if best is None or p.value.notna().sum() > best.value.notna().sum():
            best = p
    if best is not None:
        sr = daily(pd.Series(best.value.values, index=pd.to_datetime(best.date)).astype(float), end)
        sr = sr[sr.index > end - pd.Timedelta(days=365)]
        m = sr.groupby(sr.index.to_period("M")).median().dropna()
        out["4a"] = int((m <= 100).sum())
    yr = price[price.index > end - pd.Timedelta(days=365)].dropna()
    if len(yr) >= 60:
        med = yr.median()
        deal = yr <= 0.9 * med
        out["10b"] = deal.sum() / 12
        rk = rank.reindex(yr.index)
        if deal.sum() >= 5 and rk[deal].notna().any() and rk[~deal].notna().any():
            out["10f"] = rk[~deal].median() / rk[deal].median()
    p90 = price[price.index > end - pd.Timedelta(days=90)].dropna()
    l90 = lp[lp.index > end - pd.Timedelta(days=90)].dropna()
    if len(p90) and len(l90) and l90.median() > 0:
        out["10a"] = max(0.0, 1 - p90.median() / l90.median())
    return out


def metrics():
    q = pd.read_csv(QUEUE)
    rows = []
    for f in glob.glob(f"{DIR}/*.json"):
        a = os.path.basename(f)[:-5]
        try:
            js = json.load(open(f))
        except Exception:
            continue
        rows.append({"ASIN": a, **asin_metrics(js)})
    m = q.merge(pd.DataFrame(rows), on="ASIN")
    m.to_csv("runs/_keepa/hero_metrics.csv", index=False)

    def agg(g):
        w = g.fam_rev
        o = {}
        for k in ("10a",):
            x = g[k].notna()
            o[k] = np.average(g[k][x], weights=w[x]) if x.any() and w[x].sum() > 0 else np.nan
        for k in ("4a", "10b"):
            o[k] = g[k].mean()
        for k in ("3b", "10f"):
            o[k] = g[k].median()
        o["heroes"] = len(g)
        return pd.Series(o)
    cols = [c for c in ("3b", "4a", "10a", "10b", "10f") if c not in m]
    for c in cols:
        m[c] = np.nan
    b = m.groupby("key").apply(agg)
    b.to_csv("runs/_keepa/hero_brand_metrics.csv")
    print(f"{len(m)} heroes, {len(b)} brands;", b.notna().sum().to_dict())


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "queue":
        return build_queue()
    if cmd == "metrics":
        return metrics()
    q = pd.read_csv(QUEUE)
    d = done()
    if cmd == "next":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 55
        print(" ".join(q[~q.ASIN.isin(d)].ASIN.head(n)))
    else:
        q["done"] = q.ASIN.isin(d)
        print(f"{q.done.sum()} of {len(q)} hero ASINs saved;", q.groupby("hero").done.agg(["sum", "count"]).to_dict("index"))


if __name__ == "__main__":
    main()
