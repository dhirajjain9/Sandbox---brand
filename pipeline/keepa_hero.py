"""Keepa history for each brand's hero products -> bulk-screen inputs 3b, 4a, 10a, 10b, 10f (step B of the bulk/full gap).

    python -m pipeline.keepa_hero queue           # build runs/_keepa/hero_queue.csv from the bulk screen's product rows
    python -m pipeline.keepa_hero next [N]        # next N queued ASINs not yet saved (default 55)
    python -m pipeline.keepa_hero status
    python -m pipeline.keepa_hero harvest         # copy raw Keepa responses from agent transcripts into DIR
    python -m pipeline.keepa_hero metrics         # -> runs/_keepa/hero_metrics.csv (per ASIN) + hero_brand_metrics.csv

Queue: every brand in runs/_brand_screen/brand_scores.csv with Amazon home listings; up to 10 hero families (the full
screen's count) covering every category with 10%+ of its home revenue (see build_queue), each family's biggest ASIN. Ordered round-robin (every brand's hero #1, then #2, then #3) and within a round by
tag (Target, Established, Listed, Roll-up, Amazon private label, Not on our lists), then by revenue, so stopping
early still leaves each brand's top hero.
Fetch: Keepa get_price_history, domain in, days 400, dataTypes SALES, CATEGORY_SALES_RANKS, NEW, LISTPRICE,
maxPointsPerSeries 100 (1 token), saved verbatim as data/raw/keepa/hero_history/<ASIN>.json (gitignored).
Keepa refills 1 token a minute: about 55 an hour.

Metric definitions are the full screen's hero-history rules (pipeline/h10_history_metrics.py), on Keepa series:
  3b  = 1 - median rank, last 30 days / median, same 30 days a year earlier (one category with both windows, main first)
  4a  = months of the last 12 whose median sub-category rank (deepest category with a series) is 100 or better
  10a = 1 - median price (NEW) / list price, last 90 days
  10b = days a month with price at or below 90% of the 12-month median price
  10f = median rank on non-deal days / median rank on deal days (5+ deal days, else blank)
Brand value = over its fetched heroes, weighted by family revenue (3b, 10f: weighted median; others weighted mean).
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


TRANSCRIPTS = os.path.expanduser("~/.claude/projects/*/*/subagents/*.jsonl")


def harvest():
    """Fetching agents only call get_price_history; their transcripts keep each tool result verbatim, so files are
    written here from those results (agents retyping JSON added a point that Keepa never returned, 8 Dec).
    Hero fetches are told apart from the earlier history job by the CATEGORY_SALES_RANKS series."""
    os.makedirs(DIR, exist_ok=True)
    got, changed = {}, 0
    for f in sorted(glob.glob(TRANSCRIPTS), key=os.path.getmtime):
        for line in open(f, errors="ignore"):
            if '"apiTokens' not in line or "CATEGORY_SALES_RANKS" not in line:
                continue
            try:
                e = json.loads(line)
            except Exception:
                continue
            for b in (e.get("message") or {}).get("content") or []:
                if not isinstance(b, dict) or b.get("type") != "tool_result":
                    continue
                c = b.get("content")
                t = c if isinstance(c, str) else "".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
                try:
                    js = json.loads(t)
                except Exception:
                    continue
                if isinstance(js, dict) and js.get("asin") and js.get("rangeDays") == 400 and "CATEGORY_SALES_RANKS" in js.get("series", {}):
                    got[js["asin"]] = t
    strip = lambda js: {k: v for k, v in js.items() if k != "apiTokens"}
    for a, t in got.items():
        f = f"{DIR}/{a}.json"
        if os.path.exists(f):
            try:
                same = strip(json.load(open(f))) == strip(json.loads(t))
            except Exception:
                same = False
            changed += not same
        open(f, "w").write(t)
    print(f"{len(got)} hero responses found in transcripts; {changed} saved files differed and were replaced")
    stub = lambda f: '"error"' in open(f).read(200)  # error stubs for ASINs Keepa has no data on are kept
    bad = [os.path.basename(f)[:-5] for f in glob.glob(f"{DIR}/*.json") if os.path.basename(f)[:-5] not in got and not stub(f)]
    for a in bad:
        os.remove(f"{DIR}/{a}.json")
    if bad:
        print(f"{len(bad)} saved files had no transcript response and were removed (re-queued):", " ".join(bad))


def done():
    return {os.path.basename(f)[:-5] for f in glob.glob(f"{DIR}/*.json")}


MATERIAL = 0.10   # a category holding 10%+ of the brand's home revenue gets its own hero
MAX_HEROES = 10


def build_queue():
    """Heroes cover the whole brand (user, 8 Dec: score a brand overall, not within one sub-category): the biggest family
    of every tree category with 10%+ of the brand's home revenue, then the biggest remaining families, up to 10 (the full screen's hero count).
    Hero #1 = the brand's biggest family. Audit brands (runs/_brand_screen/audit_shortlist.csv) are queued first."""
    from pipeline.brand_screen_bulk import products
    from pipeline.category_tree import TREE
    sub2cat = {s: c for sc, cats in TREE.items() for c, subs in cats.items() for s in subs}
    r = pd.read_csv("runs/_brand_screen/brand_scores.csv")
    r = r[r.amazon_lakh_month > 0][["key", "brand", "tag", "amazon_lakh_month"]]
    d = products()
    d = d[d.key.isin(r.key) & (d.rev > 0)].copy()
    d["cat"] = d.sub_category.map(sub2cat)
    fam = d.groupby(["key", "family"]).agg(fam_rev=("rev", "sum")).reset_index()
    fcat = d.groupby(["key", "family", "cat"]).rev.sum().reset_index().sort_values("rev").drop_duplicates(["key", "family"], keep="last")
    fam = fam.merge(fcat[["key", "family", "cat"]], on=["key", "family"], how="left")
    picks = []
    for k, f in fam.sort_values("fam_rev", ascending=False).groupby("key", sort=False):
        # Home only (9 Dec fix): a family with no tree category is an API brand-pull row with no product detail and may be a
        # phone, laptop or bag (Samsung, Apple, HP heroes were). Use such families only for a brand with no placed family.
        if f.cat.notna().any():
            f = f[f.cat.notna()]
        cs = f.dropna(subset=["cat"]).groupby("cat").fam_rev.sum()
        cs = cs / cs.sum() if cs.sum() > 0 else cs
        sel = [f.index[0]]
        for c in cs[cs >= MATERIAL].sort_values(ascending=False).index:
            top = f[f.cat == c].index[0]
            if top not in sel:
                sel.append(top)
        n = MAX_HEROES
        for ix in f.index:
            if len(sel) >= n:
                break
            if ix not in sel:
                sel.append(ix)
        sel = sel[:n]
        fk = f.loc[sel].copy()
        fk["hero"] = range(1, len(fk) + 1)
        fk["cat_share"] = fk.cat.map(cs)
        picks.append(fk)
    fam = pd.concat(picks)
    best = d.sort_values(["detail", "rev"], ascending=False).drop_duplicates("family")[["family", "ASIN", "Title", "Price", "rev",
                                                                                       "Subcategory", "sub_category"]]
    q = fam.merge(best, on="family").merge(r, on="key")
    q["tag_order"] = q.tag.map({t: i for i, t in enumerate(TAGS)}).fillna(len(TAGS))
    au = pd.read_csv("runs/_brand_screen/audit_shortlist.csv").key if os.path.exists("runs/_brand_screen/audit_shortlist.csv") else []
    q["audit"] = (~q.key.isin(au)).astype(int)
    q = q.sort_values(["audit", "hero", "tag_order", "amazon_lakh_month"], ascending=[True, True, True, False]).drop_duplicates("ASIN")
    q = q[["key", "brand", "tag", "hero", "ASIN", "Title", "Price", "rev", "fam_rev", "cat", "cat_share", "Subcategory", "sub_category",
           "amazon_lakh_month"]]
    q.to_csv(QUEUE, index=False)
    print(f"{len(q)} hero ASINs for {q.key.nunique()} brands:", q.groupby("hero").size().to_dict())


def series(js, name):
    s = js.get("series", {}).get(name) or {}
    p = pd.DataFrame(s.get("points", []))
    if p.empty:  # empty but time-indexed, so date filters work (a listing with no LISTPRICE history broke metrics, 9 Dec)
        return pd.Series(dtype=float, index=pd.DatetimeIndex([], tz="UTC"))
    return pd.Series(p.value.values, index=pd.to_datetime(p.date)).astype(float)


def daily(s, end):
    """step series -> one value a day (last known), from first point to end"""
    if s.empty:
        return s
    s = s[~s.index.duplicated(keep="last")].sort_index()
    idx = pd.date_range(s.index.min().normalize(), end.normalize(), freq="D", tz=s.index.tz)
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def cat_series(js, end):
    """daily rank series per category (CATEGORY_SALES_RANKS), main first"""
    out = []
    for c in (js.get("series", {}).get("CATEGORY_SALES_RANKS") or {}).get("categories", []):
        p = pd.DataFrame(c.get("points", []))
        if p.empty or p.value.notna().sum() < 3:
            continue
        out.append((bool(c.get("main")), daily(pd.Series(p.value.values, index=pd.to_datetime(p.date)).astype(float), end)))
    return sorted(out, key=lambda x: not x[0])


def asin_metrics(js):
    """Keepa's SALES series falls back to another category's rank when the main rank is missing, so ranks are read
    per category: 3b and 10f from one category that has data in both windows (main first, else the most complete)."""
    end = pd.Timestamp("now", tz="UTC")
    out = {}
    price = daily(series(js, "NEW"), end)
    lp = daily(series(js, "LISTPRICE"), end)
    cats = cat_series(js, end)
    now_w = lambda r: r[r.index > end - pd.Timedelta(days=30)]
    ya_w = lambda r: r[(r.index > end - pd.Timedelta(days=395)) & (r.index <= end - pd.Timedelta(days=365))]
    both = [(m, r) for m, r in cats if now_w(r).notna().sum() >= 5 and ya_w(r).notna().sum() >= 5]
    if both:
        main = [r for m, r in both if m]
        r = main[0] if main else max((r for _, r in both), key=lambda r: r.notna().sum())
        out["3b"] = 1 - now_w(r).median() / ya_w(r).median()
        out["3b_cat"] = "main" if main else "sub"
    # 4a: the sub-category (non-main) series with the most points; months = last 12 complete calendar months
    subs = [r for m, r in cats if not m]
    if subs:
        sr = max(subs, key=lambda r: r.notna().sum())
        mon = sr.groupby(sr.index.tz_localize(None).to_period("M")).median()
        last = pd.Period(end.tz_localize(None), "M") - 1
        mon = mon[(mon.index > last - 12) & (mon.index <= last)].dropna()
        if len(mon) >= 3:
            out["4a"] = int((mon <= 100).sum())
    yr = price[price.index > end - pd.Timedelta(days=365)].dropna()
    if len(yr) >= 60:
        med = yr.median()
        deal = yr <= 0.9 * med
        out["10b"] = deal.sum() / 12
        # rank for 10f: the category series with the most points over the year
        rk = max((r.reindex(yr.index) for _, r in cats), key=lambda r: r.notna().sum(), default=None)
        if rk is not None and deal.sum() >= 5 and rk[deal].notna().any() and rk[~deal].notna().any():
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

    def wmed(x, w):
        o = np.argsort(x.values)
        x, w = x.values[o], w.values[o]
        return x[np.searchsorted(np.cumsum(w), w.sum() / 2)]

    def agg(g):
        """brand value over all its heroes, each weighted by its family's revenue (heroes span the brand's categories)"""
        o = {}
        for k in ("3b", "4a", "10a", "10b", "10f"):
            x = g[k].notna() & (g.fam_rev > 0)
            if not x.any():
                o[k] = np.nan
            elif k in ("3b", "10f"):  # ratios with long tails: weighted median
                o[k] = wmed(g[k][x], g.fam_rev[x])
            else:
                o[k] = np.average(g[k][x], weights=g.fam_rev[x])
        o["heroes"] = len(g)
        return pd.Series(o)
    cols = [c for c in ("3b", "4a", "10a", "10b", "10f") if c not in m]
    for c in cols:
        m[c] = np.nan
    b = m.groupby("key").apply(agg)
    # share of the brand's hero revenue fetched: the bulk screen uses a brand's Keepa inputs only once all heroes are in
    b["hero_rev_coverage"] = (m.groupby("key").fam_rev.sum() / q.groupby("key").fam_rev.sum()).reindex(b.index)
    b.to_csv("runs/_keepa/hero_brand_metrics.csv")
    print(f"{len(m)} heroes, {len(b)} brands;", b.notna().sum().to_dict())


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "queue":
        return build_queue()
    if cmd == "harvest":
        return harvest()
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
