"""Bulk brand screen: the brand screening model run once over every target and established brand (user, 7 Dec).

    python -m pipeline.brand_screen_bulk        # -> runs/_brand_screen/ (inputs, scores, summary, validation)

Same model and method as a full screen (pipeline/rescore.py, pipeline/templates/screen_scoring_inputs.csv): each input
scores 0-100 between its floor and ceiling, missing inputs are left out and the weights rescaled, a check is met at 60,
FIT = both gates (Customer Quality, Pricing Power) met and 4+ of 6 checks met. Coverage = scored weight / total weight.
Only the inputs our bulk data can give are filled, so coverage is lower than a full screen (which adds Keepa, Chrome,
review samples, social, D2C); every brand gets the same set, so brands are comparable with each other.

Data:
- Amazon: every Helium 10 Black Box export on disk (category pulls of waves 1-6, brand pulls of waves 1-6, benchmark
  pulls), one row per ASIN (latest file), plus brand-pull rows kept only as ASIN / units / revenue (26 Nov API pulls:
  counted in size and concentration, not in the detail inputs, not filtered by category; only for brands whose CSV
  exports hold under 80% of that pull's revenue and whose Amazon sales are mostly home (target list's home share 50%+)), implausible estimates dropped (data_quality.json), MILTON split by seller,
  brand names merged by pipeline/brand_aliases.json. Home listings only: Amazon top category Home & Kitchen, Home
  Improvement or Outdoor Living, or the listing sits in one of our sub-categories. A family = listings sharing the same
  parent-level sales and revenue (Black Box has no parent ASIN column).
- Category references: per Amazon sub-category leaf (10+ listings), over all home listings on disk.
- Quick commerce: GobbleCube Sep-Oct 2026 (runs/_qcom/qcom_brand_sales.csv).

Inputs filled (template ids):
 2a hero families (500+ ratings, 300+ units a month); 2b hero families growing 50%+ year on year; 3a median YoY growth of
 the top-10 families minus their categories' growth; 3d share of the top-10 families under 12 months old; 4b median age
 of the top-10 families; 4c brand YoY growth minus its categories' (revenue-weighted, implied-base method as the Radar);
 7a platforms (of 3); 7c in-stock rate (sales-weighted OSA); 7d products per platform; 7e share of units 3 kg or less;
 8c quick-commerce category share (sales-weighted); 9c rating vs category (stars); 10e quick-commerce discount vs MRP;
 11a price index vs sub-category ASP; 11b own Buy Box share (largest seller's share of revenue); 11c sellers per listing;
 12a / 12b top listing / top 3 share; 12c largest channel share (Amazon vs quick commerce); 12e families launched in the
 last 90 days (listing age 3 months or less).
Blank (need per-brand work): 3b, 3c, 4a, all of M5 and M6, 7b, 8a, 8b, 9a, 9b, 9d, 9e, 10a-10d, 10f, 11d, 12d, 13a.

Brands: target list (957) + brands excluded as established / listed / roll-up + benchmark brands + every brand selling
Rs 1 Cr+ a month on Amazon in home listings. Tag: Target, Established, Listed, Roll-up, Amazon private label, Not on our lists.
Verdict "No Amazon data": no Amazon home listings, so the Customer Quality gate cannot be scored.
"""
import glob
import json
import os

import numpy as np
import pandas as pd

from pipeline.amazon_brand_sales import aliases as _aliases, slug

COMPANIES = json.load(open("pipeline/brand_companies.json"))
from pipeline.stars_calibration import estimate as estimate12, load_fit as _load_fit12
AB12 = _load_fit12()
# On (user, 14 Dec: 'ingest it', 'we will play with weights later'): the estimate matches measured 9a within 0.5-2.2
# points per brand; it flips 25 verdicts and the CQ gate matches the full screens 3 of 6 (5 of 6 without) - weights later.
# A measured star split (audit sprint / all-brand / verify file) replaces it.
SCORE_9A_ESTIMATE = True
# 7b dark-store listing and 8b quick-commerce search rank from the GobbleCube Chrome pull (pipeline/qcom_cic.py, 15 Dec):
# columns only (in_7b_cic, in_8b_cic) until the user confirms how they are combined across platforms / keywords.
SCORE_QC_CIC = True  # user, 15 Dec: score 7b/8b as proposed


def aliases():
    """Brand-name aliases, then company groups (pipeline/brand_companies.json: brands scored together as one company,
    e.g. Spaces -> Welspun; user, 14 Dec). Bulk screen only."""
    al, grp = _aliases(), COMPANIES["groups"]
    out = {k: grp.get(v, v) for k, v in al.items()}
    out.update({k: v for k, v in grp.items()})
    return out
from pipeline.rescore import CHECKS, score

OUT = "runs/_brand_screen"
TEMPLATE = "pipeline/templates/screen_scoring_inputs.csv"
HOME = {"Home & Kitchen", "Home Improvement", "Outdoor Living"}
LB_TO_KG = 0.45359237
COLS = ["ASIN", "Title", "Brand", "Category", "Subcategory", "Price", "ASIN Sales", "ASIN Revenue", "Parent Level Sales",
        "Parent Level Revenue", "Review Count", "Reviews Rating", "Seller", "Number of Active Sellers",
        "Sales Year Over Year (%)", "Sales Trend (90 days) (%)", "Listing Age (Months)", "Weight"]
NUM = ["Price", "ASIN Sales", "ASIN Revenue", "Parent Level Sales", "Parent Level Revenue", "Review Count",
       "Reviews Rating", "Number of Active Sellers", "Sales Year Over Year (%)", "Sales Trend (90 days) (%)", "Listing Age (Months)", "Weight"]
QC_MONTHS = ["2026-09", "2026-10"]
FULL_SCREENS = {"auradecor": "runs/2026-11-24_auradecor", "cadlec": "runs/2026-11-25_cadlec",
                "hokipo": "runs/2026-11-25_hokipo", "milton": "runs/2026-11-25_milton",
                "desidiya": "runs/2026-11-26_desidiya", "tekavo": "runs/2026-11-26_tekavo"}


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce")


def products():
    """Every Black Box export on disk -> one row per ASIN (latest file)."""
    parts = []
    for f in glob.glob("data/raw/helium10/**/*.csv", recursive=True):
        try:
            h = pd.read_csv(f, nrows=0).columns
        except Exception:
            continue
        if not {"ASIN", "Brand", "ASIN Revenue", "Parent Level Sales"} <= set(h):
            continue
        d = pd.read_csv(f, usecols=[c for c in COLS if c in h], low_memory=False)
        d["mtime"] = os.path.getmtime(f)
        parts.append(d)
    d = pd.concat(parts, ignore_index=True).sort_values("mtime").drop_duplicates("ASIN", keep="last")
    # brand-pull rows whose raw export is not on disk (26 Nov API pulls kept only ASIN, brand, units, revenue, price):
    # they count toward size and concentration; their product detail (rating, age, seller, ...) is unknown
    # only for brands whose CSV exports do not already hold most of that pull (a later full CSV brand pull supersedes it)
    al = _aliases()  # per brand, before company groups: the 80% coverage test is about each brand's own pull
    br = pd.read_csv("data/raw/helium10/qcom_brands/rows.csv.gz").drop_duplicates("asin")
    br["k"] = br.brand.map(lambda b: al.get(slug(b), slug(b)))
    seen = br.revenue_rs.where(br.asin.isin(d.ASIN), 0).groupby(br.k).sum()
    cov = seen / br.revenue_rs.groupby(br.k).sum().replace(0, np.nan)
    w = pd.read_csv("runs/_target/master_list_with_exclusions.csv")
    home = dict(zip(w.brand.map(lambda b: al.get(slug(b), slug(b))), w.amazon_home_pct))  # % of the brand's Amazon sales in home
    br = br[~br.asin.isin(d.ASIN) & br.k.map(cov).lt(0.8) & br.k.map(lambda k: not (home.get(k, 100) < 50))]
    d = pd.concat([d, pd.DataFrame({"ASIN": br.asin, "Brand": br.brand, "ASIN Sales": br.units, "ASIN Revenue": br.revenue_rs,
                                    "Price": br.price_rs, "detail": False})], ignore_index=True)
    d["detail"] = d["detail"].fillna(True).astype(bool)
    for c in NUM:
        d[c] = num(d[c])
    dq = json.load(open("pipeline/data_quality.json"))["exclude_asins"]
    d = d[~d.ASIN.isin(dq) & d.Brand.notna()]
    from pipeline.brand_split import relabel
    d["Brand"] = relabel(d.Brand, d.ASIN, d.Seller)
    al = aliases()
    d["key"] = d.Brand.map(lambda b: al.get(slug(b), slug(b)))
    # placement in our sub-categories (the Radar's own product rows)
    from pipeline.subcat_radar import load_amazon
    a = load_amazon()[["ASIN", "sub_category"]].drop_duplicates("ASIN")
    d = d.merge(a, on="ASIN", how="left")
    d = d[d.Category.isin(HOME) | d.sub_category.notna() | ~d.detail].copy()
    d["rev"] = d["ASIN Revenue"].fillna(0)
    d["units"] = d["ASIN Sales"].fillna(0)
    d["kg"] = d.Weight * LB_TO_KG
    d["family"] = np.where(d["Parent Level Sales"].notna(),
                           d.key + "|" + d["Parent Level Sales"].astype(str) + "|" + d["Parent Level Revenue"].astype(str),
                           d.key + "|" + d.ASIN)
    return d.reset_index(drop=True)


def growth(rev, yoy):
    """Revenue now / implied base revenue - 1 over listings with a usable YoY (as the Radar's 2a)."""
    ok = yoy.notna() & (yoy != 0) & (yoy > -100)
    base = (rev[ok] / (1 + yoy[ok] / 100)).sum()
    return rev[ok].sum() / base - 1 if base > 0 else np.nan


T90 = "Sales Trend (90 days) (%)"


def t90_ok(x):
    return x[T90].notna() & (x[T90] > -100)


def proxy_90d(g, fam, refs):
    """2b / 3a from 90-day sales trends, as pipeline/new_brand_growth.py does for a full screen: each family's 90-day
    growth relative to its sub-category's (other brands only, same window, so the season cancels out)."""
    t = g[t90_ok(g) & g.Subcategory.isin(refs.index)].copy()
    if t.empty:
        return np.nan, np.nan
    t["base"] = t.rev / (1 + t[T90] / 100)
    own = t.groupby("Subcategory")[["rev", "base"]].sum()
    lr, lb = refs.r90.reindex(own.index) - own.rev, refs.b90.reindex(own.index) - own.base
    k = (lr / lb.where(lb > 0) - 1).rename("k")
    h = t.groupby(["family", "Subcategory"]).agg(units=("units", "sum"), rev=("rev", "sum"), base=("base", "sum")).reset_index()
    h = h.join(k, on="Subcategory").dropna(subset=["k"])
    h = h[h.base > 0]
    if h.empty:
        return np.nan, np.nan
    h["rel"] = (h.rev / h.base) / (1 + h.k) - 1
    h = h.sort_values("rev", ascending=False)
    return int(((h.units >= 300) & (h.rel >= 0.5)).sum()), float(h.head(10).rel.median())


def leaf_refs(d):
    g = d.groupby("Subcategory")
    r = pd.DataFrame({"n": g.size(), "rev": g.rev.sum(), "units": g.units.sum()})
    r["asp"] = r.rev / r.units.replace(0, np.nan)
    rt = d[d["Reviews Rating"].notna() & (d.rev > 0)]
    r["rating"] = rt.groupby("Subcategory").apply(lambda x: np.average(x["Reviews Rating"], weights=x.rev))
    r["growth"] = g.apply(lambda x: growth(x.rev, x["Sales Year Over Year (%)"]))
    # 90-day trend totals per leaf (revenue and implied base 90 days ago), so a brand's own rows can be taken out
    t = d[t90_ok(d)]
    r["r90"] = t.groupby("Subcategory").rev.sum()
    r["b90"] = (t.rev / (1 + t[T90] / 100)).groupby(t.Subcategory).sum()
    return r[r.n >= 10]


def qcom():
    q = pd.read_csv("runs/_qcom/qcom_brand_sales.csv")
    q = q[q.month.isin(QC_MONTHS)].copy()
    al = aliases()
    q["key"] = q.brand.map(lambda b: al.get(slug(b), slug(b)))
    q["sp"] = q.sales_sp_lakh.fillna(0)
    out = {}
    for k, g in q.groupby("key"):
        live = g[(g.sp > 0) | (g.share_sp_pct.fillna(0) > 0)]
        plat = live.groupby("platform")
        w = g[g.sp > 0]
        skus = live.groupby(["platform", "month"]).skus.sum().groupby("platform").mean()
        out[k] = {"qc_platforms": live.platform.nunique(),
                  "qc_lakh_month": g.sp.sum() / len(QC_MONTHS),
                  "qc_osa": np.average(w.osa_pct, weights=w.sp) / 100 if len(w) and w.osa_pct.notna().all() else np.nan,
                  "qc_skus_per_platform": skus.mean() if len(skus) else np.nan,
                  "qc_share": np.average(w.share_sp_pct, weights=w.sp) / 100 if len(w) else np.nan,
                  "qc_discount": np.average(w.discount_pct.fillna(w.discount_pct.mean()), weights=w.sp) / 100
                  if len(w) and w.discount_pct.notna().any() else np.nan}
    return pd.DataFrame.from_dict(out, orient="index")


STOP = set("for with and the of in to a an set pack pcs pc piece pieces x by from on 1 2 3 4 5 6 home kitchen ml l ltr litre cm mm inch".split())


def toks(t):
    import re
    return frozenset(w for w in re.findall(r"[a-z]+", str(t).lower()) if len(w) > 2 and w not in STOP)


def lookalikes(g, d, leaf_tokens):
    """13a: other-brand listings per hero (top 3 families, their biggest listing) in the same Amazon subcategory,
    priced within +/-25% and with a near-identical title (word overlap >= 0.4 after dropping brand words; 0.4 matched
    the six full screens best, mean score gap 10 points).
    The full screen does the same on Helium 10 competitor searches with hand-picked phrases."""
    if g.empty or "Title" not in g:
        return np.nan
    bw = toks(" ".join(g.Brand.dropna().astype(str).unique()))
    heroes = g[g.detail & g.Title.notna() & g.Subcategory.notna() & (g.Price > 0)].sort_values("rev", ascending=False)
    heroes = heroes.drop_duplicates("family").head(3)
    out = []
    for h in heroes.itertuples():
        if h.Subcategory not in leaf_tokens:
            continue
        L = leaf_tokens[h.Subcategory]
        ht = toks(h.Title) - bw
        if len(ht) < 3:
            continue
        c = L[(L.key != h.key) & L.Price.between(0.75 * h.Price, 1.25 * h.Price)]
        j = c.tk.map(lambda t: len(ht & t) / len(ht | t) if t else 0)
        out.append(int((j >= 0.4).sum()))
    return float(np.mean(out)) if out else np.nan


def qcom_extra(d):
    """5c quick-commerce ad share of voice (ad / (ad + organic) SOV over the brand's products, Sep-Oct) and 11d
    quick-commerce vs Amazon price gap (same brand, same Amazon subcategory: |median quick-commerce selling price /
    median Amazon price - 1|, weighted by quick-commerce sales)."""
    r = pd.read_csv("data/raw/gobblecube/rca_JulOct.csv.gz", low_memory=False)
    r = r[r.Date.astype(str).str[:7].isin(QC_MONTHS)].copy()
    al = aliases()
    r["key"] = r.Brand.map(lambda b: al.get(slug(b), slug(b)))
    sov = r.groupby("key")[["Ad SOV", "Organic SOV"]].sum()
    out = pd.DataFrame({"5c": sov["Ad SOV"] / (sov["Ad SOV"] + sov["Organic SOV"]).replace(0, np.nan)})
    q = pd.read_csv("runs/_category_tree/qcom_products.csv.gz")[["Platform", "Product ID", "amazon_leaf"]]
    r["Product ID"] = r["Product ID"].astype(str)
    q["Product ID"] = q["Product ID"].astype(str)
    r = r.merge(q, on=["Platform", "Product ID"], how="left")
    r = r[r.amazon_leaf.notna() & (r.SP > 0) & (r.SP < 2e5)]
    qp = r.groupby(["key", "amazon_leaf"]).agg(qsp=("SP", "median"), w=("Est. Category Share SP", "sum"))
    ap = d[d.Price > 0].groupby(["key", "Subcategory"]).Price.median().rename("asp")
    ap.index.names = ["key", "amazon_leaf"]
    m = qp.join(ap, how="inner")
    m = m[m.asp > 0]
    m["gap"] = (m.qsp / m.asp - 1).abs()
    m["w"] = m.w.fillna(0) + 1e-9
    out["11d"] = m.groupby(level=0).apply(lambda x: np.average(x.gap, weights=x.w))
    return out


def brand_inputs(g, refs):
    v = {}
    R = g.rev.sum()
    fam = g.groupby("family").agg(rev=("rev", "sum"), units=("units", "sum"), reviews=("Review Count", "max"),
                                  age=("Listing Age (Months)", "max"))
    fam["growth"] = g.groupby("family").apply(lambda x: growth(x.rev, x["Sales Year Over Year (%)"]))
    fam = fam.sort_values("rev", ascending=False)
    hero = fam[(fam.reviews >= 500) & (fam.units >= 300)]
    top = fam.head(10)
    v["2a"] = len(hero)
    v["2b"] = int(((fam.units >= 300) & (fam.growth >= 0.5)).sum())
    lr = g.groupby("Subcategory").rev.sum()
    lr = lr[lr.index.isin(refs.index) & (lr > 0)]
    cat_growth = np.average(refs.loc[lr.index, "growth"].fillna(refs.growth.median()), weights=lr) if len(lr) else np.nan
    tg = top.growth.dropna()
    v["3a"] = tg.median() - cat_growth if len(tg) and pd.notna(cat_growth) else np.nan
    # young brands (under half the revenue with a year-ago figure): 2b and 3a from the 90-day proxy, as in a full screen
    y = g["Sales Year Over Year (%)"]
    v["yoy_coverage"] = g.rev[y.notna() & (y != 0) & (y > -100)].sum() / R if R > 0 else np.nan
    v["growth_basis"] = "YoY"
    if v["yoy_coverage"] < 0.5:
        p2b, p3a = proxy_90d(g, fam, refs)
        if pd.notna(p3a):
            v["2b"], v["3a"], v["growth_basis"] = p2b, p3a, "90-day proxy"
    ta = top.age.dropna()
    v["3d"] = (ta <= 12).mean() if len(ta) else np.nan
    v["4b"] = ta.median() if len(ta) else np.nan
    bg = growth(g.rev, g["Sales Year Over Year (%)"])
    v["4c"] = bg - cat_growth if pd.notna(bg) and pd.notna(cat_growth) else np.nan
    wk = g[g.kg.notna() & (g.kg > 0)]
    v["7e"] = wk.units[wk.kg <= 3].sum() / wk.units.sum() if wk.units.sum() > 0 else np.nan
    # 9c rating vs category, 11a price index: per leaf, weighted by the brand's revenue there
    rows = []
    for leaf, x in g[g.Subcategory.isin(refs.index)].groupby("Subcategory"):
        rv, un = x.rev.sum(), x.units.sum()
        if rv <= 0:
            continue
        xr = x[x["Reviews Rating"].notna() & (x.rev > 0)]
        rows.append((rv, np.average(xr["Reviews Rating"], weights=xr.rev) - refs.at[leaf, "rating"] if len(xr) else np.nan,
                     (rv / un) / refs.at[leaf, "asp"] if un > 0 and refs.at[leaf, "asp"] > 0 else np.nan))
    if rows:
        t = pd.DataFrame(rows, columns=["w", "dr", "pi"])
        a = t.dropna(subset=["dr"])
        v["9c"] = np.average(a.dr, weights=a.w) if len(a) else np.nan
        b = t.dropna(subset=["pi"])
        v["11a"] = np.average(b.pi, weights=b.w) if len(b) else np.nan
    # 9a estimated from average rating where no star split is measured (pipeline/stars_calibration.py, user 14 Dec):
    # top 10 families, each family's rating pool = its listing with the most ratings; 3+ pools needed
    if AB12 is not None:
        rr = g[g["Reviews Rating"].notna() & (g["Review Count"] > 0)]
        pool = rr.sort_values("Review Count").groupby("family").tail(1).set_index("family")
        pool = pool[pool.index.isin(top.index)]
        if len(pool) >= 3:
            est = estimate12(pool["Reviews Rating"], pool["Review Count"], AB12)
            v["9a_est"] = est  # reference column (in_9a_est)
            if SCORE_9A_ESTIMATE:
                v["9a"], v["9a_basis"] = est, "estimated from rating"
    s = g.groupby(g.Seller.fillna("?")).rev.sum()
    v["11b"] = s.max() / R if R > 0 else np.nan
    ns = g[g["Number of Active Sellers"].notna() & (g.rev > 0)]
    v["11c"] = np.average(ns["Number of Active Sellers"].clip(lower=1), weights=ns.rev) if len(ns) else np.nan
    lst = g.rev.sort_values(ascending=False)
    v["12a"] = lst.iloc[0] / R if R > 0 else np.nan
    v["12b"] = lst.head(3).sum() / R if R > 0 else np.nan
    v["12e"] = int((fam.age <= 3).sum())
    return v


def score_brand(v, tpl):
    t = tpl.copy()
    t["value"] = t.id.map(v)
    t["score"] = [score(x, d, lo, hi) for x, d, lo, hi in zip(t.value, t.dir, t.floor, t.ceiling)]
    mids = {}
    for m, g in t.groupby("mid", sort=False):
        a = g.dropna(subset=["score"])
        mids[m] = (np.average(a.score, weights=a.weight) if len(a) else np.nan, a.weight.sum() / g.weight.sum())
    out = {}
    for name, w, mc in CHECKS:
        av = {k: x for k, x in w.items() if not np.isnan(mids[k][0])}
        out[name] = sum(mids[k][0] * x for k, x in av.items()) / sum(av.values()) if av else np.nan
        out[name + " coverage"] = sum(mids[k][1] * x for k, x in w.items()) / sum(w.values())
    met = {n: (out[n] >= 60) if pd.notna(out[n]) else np.nan for n, _, _ in CHECKS}
    gates = [n for n, _, mc in CHECKS if mc == "Yes"]
    scored = [n for n in met if pd.notna(met[n])]
    out["checks_scored"] = len(scored)
    out["checks_met"] = int(sum(bool(met[n]) for n in scored))
    out["gates_met"] = all(met[n] is True or met[n] == True for n in gates)  # noqa: E712
    out["verdict"] = ("FIT" if out["gates_met"] and out["checks_met"] >= 4 else "NO FIT") if all(pd.notna(met[n]) for n in gates) else "No Amazon data"
    out["average_score"] = np.nanmean([out[n] for n, _, _ in CHECKS]) if scored else np.nan
    out["coverage"] = t.weight[t.score.notna()].sum() / t.weight.sum()
    return out


def universe(d):
    al = aliases()
    k = lambda b: al.get(slug(b), slug(b))
    w = pd.read_csv("runs/_target/master_list_with_exclusions.csv")
    w["key"] = w.brand.map(k)
    rows = {}
    RANK = {"Target": 1, "Established": 2, "Roll-up": 3, "Listed": 4}
    for r in w.itertuples():
        why = str(r.exclude_reason) if pd.notna(r.exclude_reason) else ""
        tag = ("Target" if not why else "Listed" if why.startswith("Listed") else "Roll-up" if why.startswith("Roll-up")
               else "Established" if why.startswith("Established") else None)
        # two list names merged by alias / company group (15 Dec): the excluding tag wins over Target, whatever the row order
        if tag and RANK[tag] >= RANK.get(rows.get(r.key, {}).get("tag"), 0):
            rows[r.key] = {"brand": r.brand, "tag": tag, "tag_detail": why or "Target list", "source": r.source}
    bm = pd.read_csv("runs/_benchmark/benchmark_brands.csv")
    for r in bm.itertuples():
        kk = k(r.brand)
        if kk not in rows:
            why = str(r.why)
            tag = ("Listed" if "Listed" in why else "Roll-up" if "Roll-up" in why else "Established" if "Established" in why
                   else "Not on our lists")
            rows[kk] = {"brand": r.brand, "tag": tag, "tag_detail": "Benchmark: " + why, "source": "Benchmark"}
    tot = d.groupby("key").agg(rev=("rev", "sum"), name=("Brand", lambda s: s.mode().iat[0]))
    for kk, r in tot[tot.rev >= 1e7].iterrows():
        if kk not in rows:
            rows[kk] = {"brand": r["name"], "tag": "Not on our lists", "tag_detail": "Rs 1 Cr+ a month on Amazon, on no list",
                        "source": "Amazon pulls"}
    u = pd.DataFrame.from_dict(rows, orient="index")
    for kk, nm in COMPANIES["names"].items():  # company groups shown under the company name
        if kk in u.index:
            u.loc[kk, "brand"] = nm
    pl = u.index.str.startswith("amazonbrand") | u.index.isin(["amazonbasics", "solimo"])
    u.loc[pl, "tag"], u.loc[pl, "tag_detail"] = "Amazon private label", "Amazon's own brand"
    # user, 8 Dec: Master File 'Skipped (Established)' brands that are on no list go to the Established bucket
    f = "runs/_sourcing/universe.csv"
    if os.path.exists(f):
        mf = pd.read_csv(f).drop_duplicates("key").set_index("key").mf_status
        se = (u.tag == "Not on our lists") & u.index.map(lambda x: mf.get(x) == "Skipped (Established)")
        u.loc[se, "tag"], u.loc[se, "tag_detail"] = "Established", "Established (Master File: Skipped (Established))"
    return u


NOT_HOME_MANUAL = {"harrison": "Locks - not a home category (user, 16 Dec)",
                   "robustt": "Mostly commercial / industrial - not home (user, 16 Dec)"}


def non_home_brands(r):
    """Brands with Amazon sales but no home listing (verdict 'No Amazon data'; their rows are API brand-pull rows with no
    category). Their Keepa hero products carry Amazon's main category: a brand goes when under half its hero revenue is in
    Home & Kitchen, Home Improvement or Outdoor Living (Crosscut Furniture, Honey Touch, Microtek stay; Apple, boAt go)."""
    x = r[(r.verdict == "No Amazon data") & (r.amazon_lakh_month > 0)][["key", "brand", "tag", "amazon_lakh_month", "qcom_lakh_month"]]
    f = "runs/_keepa/hero_queue.csv"
    if x.empty or not os.path.exists(f):
        return x.iloc[0:0]
    q = pd.read_csv(f)
    q = q[q.key.isin(x.key)]
    rows = []
    for _, h in q.iterrows():
        p = f"data/raw/keepa/hero_history/{h.ASIN}.json"
        if not os.path.exists(p):
            continue
        js = json.load(open(p))
        cats = (js.get("series", {}).get("CATEGORY_SALES_RANKS") or {}).get("categories", [])
        main = next((c.get("name") for c in cats if c.get("main")), None)
        rows.append({"key": h.key, "rev": h.rev, "main": main, "home": main in HOME})
    if not rows:
        return x.iloc[0:0]
    h = pd.DataFrame(rows)
    share = h.groupby("key").apply(lambda g: (g.rev * g.home).sum() / g.rev.sum() if g.rev.sum() > 0 else g.home.mean())
    cats = h.groupby("key").main.agg(lambda m: "; ".join(m.dropna().value_counts().index[:3]))
    x = x.assign(hero_home_share=x.key.map(share).fillna(0).round(2), hero_categories=x.key.map(cats))
    return x[x.hero_home_share < 0.5]


def main():
    os.makedirs(OUT, exist_ok=True)
    tpl = pd.read_csv(TEMPLATE)
    d = products()
    refs = leaf_refs(d)
    qc = qcom()
    u = universe(d)
    qx = qcom_extra(d)
    hk = pd.read_csv("runs/_keepa/hero_brand_metrics.csv", index_col=0) if os.path.exists("runs/_keepa/hero_brand_metrics.csv") \
        else pd.DataFrame()  # step B: Keepa hero history (pipeline/keepa_hero.py)
    al = aliases()

    def rekey(x):
        """Per-brand files keyed before a merge (15 Dec): old keys follow the aliases / company groups; where both the
        surviving key and a merged key have a row, the surviving key's own row wins."""
        x = x.assign(_own=x.key.map(lambda k: k not in al), key=x.key.map(lambda k: al.get(k, k)))
        return x.sort_values("_own", ascending=False).drop_duplicates("key").drop(columns="_own").set_index("key")
    f = "runs/_brand_screen/h10_api_brand_metrics.csv"
    hc = rekey(pd.read_csv(f).dropna(subset=["3c", "5a", "6a"], how="all")) if os.path.exists(f) else pd.DataFrame()
    f = "runs/_brand_screen/brand_seller_9d.csv"  # 9d principal rule: brand-owned seller, Keepa (pipeline/keepa_brand_seller.py nined)
    s9 = rekey(pd.read_csv(f).dropna(subset=["9d"])) if os.path.exists(f) else pd.DataFrame()
    f = "runs/_brand_screen/audit_sprint_metrics.csv"
    sp = rekey(pd.read_csv(f)) if os.path.exists(f) else pd.DataFrame()
    f = "runs/_brand_screen/qcom_cic/brand_metrics.csv"
    cic = rekey(pd.read_csv(f)) if os.path.exists(f) else pd.DataFrame()
    lt = d[d.detail & d.Title.notna() & d.Subcategory.notna() & (d.Price > 0)][["key", "Subcategory", "Price", "Title"]].copy()
    lt["tk"] = lt.Title.map(toks)
    leaf_tokens = {k: x for k, x in lt.groupby("Subcategory")}
    from pipeline.category_tree import TREE
    sub2cat = {s: (c, sc) for sc, cats in TREE.items() for c, subs in cats.items() for s in subs}
    recs = []
    for key, meta in u.iterrows():
        spread = {}
        g = d[d.key == key]
        v = brand_inputs(g, refs) if len(g) and g.rev.sum() > 0 else {}
        if len(g):
            v["13a"] = lookalikes(g, d, leaf_tokens)
        if key in qx.index and pd.notna(qx.at[key, "11d"]):
            v["qc_amazon_price_gap"] = qx.at[key, "11d"]
        if key in qx.index:
            v.update({k: x for k, x in qx.loc[key].items() if pd.notna(x) and k in ("5c",)})  # 11d kept as a column only: pack sizes differ, too noisy to score
        if key in hk.index and hk.at[key, "hero_rev_coverage"] >= 0.9:  # only once (nearly) all its heroes are fetched
            v.update({k: hk.at[key, k] for k in ("3b", "4a", "10a", "10b", "10f") if k in hk and pd.notna(hk.at[key, k])})
        if key in hc.index:  # Cerebro 3c/5a + branded search 6a (pipeline/cerebro_metrics.py; 1 hero ASIN)
            v.update({k: hc.at[key, k] for k in ("3c", "5a", "6a") if k in hc and pd.notna(hc.at[key, k])})
        if key in s9.index:
            v["9d"] = float(s9.at[key, "9d"])
        if key in cic.index:  # GobbleCube dark-store listing 7b / search rank 8b (pipeline/qcom_cic.py)
            for m in ("7b", "8b"):
                if m in cic and pd.notna(cic.at[key, m]):
                    v[m + "_cic"] = float(cic.at[key, m])
                    if SCORE_QC_CIC:
                        v[m] = float(cic.at[key, m])
        if key in sp.index:  # audit sprint (Chrome): 9a star splits, 5d Meta ads, 6d-6f Instagram (pipeline/audit_sprint.py)
            v.update({k: float(sp.at[key, k]) for k in ("9a", "5d", "6d", "6e", "6f") if k in sp and pd.notna(sp.at[key, k])})
            if "9a" in sp and pd.notna(sp.at[key, "9a"]):
                v["9a_basis"] = "measured star split"
        q = qc.loc[key] if key in qc.index else None
        amz = g.rev.sum() / 1e5 if len(g) else 0.0
        qcl = float(q.qc_lakh_month) if q is not None else 0.0
        if q is not None:
            v.update({"7a": q.qc_platforms, "7c": q.qc_osa, "7d": q.qc_skus_per_platform, "8c": q.qc_share, "10e": q.qc_discount})
        else:
            v["7a"] = 0
        if amz + qcl > 0:
            v["12c"] = max(amz, qcl) / (amz + qcl)
        s = score_brand(v, tpl)
        sub = g.groupby("sub_category").rev.sum().sort_values(ascending=False) if len(g) else pd.Series(dtype=float)
        top_sub = sub.index[0] if len(sub) else None
        cat, sup = sub2cat.get(top_sub, (None, None))
        # the score covers the whole brand (every home listing, every category); show where its sales sit
        cmix = sub.groupby(sub.index.map(lambda x: sub2cat.get(x, (None,))[0])).sum().sort_values(ascending=False) if len(sub) else sub
        cmix = cmix / cmix.sum() if len(cmix) and cmix.sum() > 0 else cmix
        smix = sub / sub.sum() if len(sub) and sub.sum() > 0 else sub
        spread = {"categories_10pct": int((cmix >= 0.10).sum()), "sub_categories_10pct": int((smix >= 0.10).sum()),
                  "super_categories": int(len({sub2cat.get(x, (None, None))[1] for x in sub.index} - {None})),
                  "categories_list": "|".join(c for c, x in cmix.items() if x >= 0.10 and c),
                  "category_mix": "; ".join(f"{c} {x:.0%}" for c, x in cmix.head(4).items() if x >= 0.02)}
        recs.append({"key": key, **meta.to_dict(), "amazon_lakh_month": round(amz, 2), "qcom_lakh_month": round(qcl, 2),
                     "listings": len(g), "families": g.family.nunique() if len(g) else 0, "top_sub_category": top_sub,
                     "category": cat, "super_category": sup, **spread, **{f"in_{k}": x for k, x in v.items()}, **s})
    r = pd.DataFrame(recs)
    r["total_lakh_month"] = r.amazon_lakh_month + r.qcom_lakh_month
    r = r.sort_values("total_lakh_month", ascending=False)
    # user, 14 Dec: 'remove from bulk screen - the ones which dont have home products'
    gone = non_home_brands(r)
    # brands the user ruled not home, whatever Amazon files them under (user, 16 Dec: Harrison 'Its locks - not even a home category')
    man = r[r.key.isin(NOT_HOME_MANUAL)][["key", "brand", "tag", "amazon_lakh_month", "qcom_lakh_month"]]
    gone = pd.concat([gone, man.assign(hero_categories=man.key.map(NOT_HOME_MANUAL))], ignore_index=True)
    gone.to_csv(f"{OUT}/removed_non_home.csv", index=False)
    r = r[~r.key.isin(gone.key)]
    print(f"{len(gone)} brands with no home products removed (runs/_brand_screen/removed_non_home.csv)")
    r.to_csv(f"{OUT}/brand_scores.csv", index=False)
    refs.to_csv(f"{OUT}/leaf_references.csv")
    # validation against the six full screens
    val = []
    for k, run in FULL_SCREENS.items():
        f = f"{run}/screen_scoring_outputs.csv"
        if not os.path.exists(f) or not (r.key == k).any():
            continue
        o = pd.read_csv(f).set_index("output")
        b = r[r.key == k].iloc[0]
        for n, _, _ in CHECKS:
            val.append({"brand": k, "check": n, "full_screen": o.at[n, "score"], "bulk": round(b[n], 1) if pd.notna(b[n]) else np.nan,
                        "full_met": o.at[n, "result"] == "Clear", "bulk_met": b[n] >= 60 if pd.notna(b[n]) else np.nan})
    pd.DataFrame(val).to_csv(f"{OUT}/validation_vs_full_screens.csv", index=False)
    print(f"{len(d):,} home listings, {d.key.nunique():,} brands on Amazon; {len(refs)} reference leaves")
    print(f"{len(r)} brands scored:", r.tag.value_counts().to_dict())
    print(pd.crosstab(r.tag, r.verdict).to_string())
    names = [n for n, _, _ in CHECKS]
    has = r[r.amazon_lakh_month > 0]
    print("median check scores (brands on Amazon):\n", has.groupby("tag")[names + ["average_score", "coverage"]].median().round(1).to_string())


if __name__ == "__main__":
    main()
