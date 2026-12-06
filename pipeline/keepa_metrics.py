"""Radar metrics from the Keepa history of each sub-category's top 20 products (pipeline/keepa_history.py).

    python -m pipeline.keepa_metrics          # -> runs/_keepa/history_metrics.csv (+ per-product rows)

Inputs: runs/_keepa/history_queue.csv (sub-category, ASIN, revenue rank) and data/raw/keepa/history/<ASIN>.json
(NEW price, LISTPRICE = MRP, SALES = sales rank, MONTHLY_SOLD = Amazon's "bought in past month" bracket floor;
400 days, at most 40 points per series). Series are read as step functions: the value at a date is the last point
on or before it. A month's units are MONTHLY_SOLD at the month's last day (a trailing 30-day count); its revenue is
those units x the NEW price then. Each sub-category is the sum over its sampled products (top 20 by revenue).

Festive normalisation (user, 6 Dec). Summed over all 1,046 products with every month, monthly revenue is Rs 120-150 Cr
in Dec 2025 and Feb-Jun, Sep 2026 and lifted in event months: Jan (Republic Day) 143, Jul (Prime Day) 149, Aug (Freedom
sale) 184, Oct (Great Indian Festival) 328, Nov (Diwali, 8 Nov) 227. So every metric below uses only the NORMAL months
(Dec, Feb, Mar, Apr, May, Jun, Sep), except 4e, which measures the event lift itself. The Radar scores these by rank,
so a lift shared by every sub-category would not matter; what this removes is the festive lift that differs by
sub-category (decor, candles, gifting spike far more than appliances). Summer seasonality (May) is not removed.

Metrics (definitions from the user's Subcategory Radar app, as close as 400 days of history allows):
- 2b revenue growth, 3-month rate: log-linear trend of monthly revenue across the 7 normal months (like-for-like:
  products with revenue in all of them), as exp(3 x monthly slope) - 1.
- 2e breakout SKUs (relative, 6 Dec): sampled products whose Sep units / May-Jun units (base floored at 100) is at least
  1.5x their sub-category's own May-Jun -> Sep step, and 300+ a month in Sep. Both ends are normal months and the shared
  seasonal step cancels (Spearman with the step 0.03, with summer-vs-winter -0.10, with 4e 0.01; the absolute rule had
  0.42 with the step). Category level: breakouts per 20 sampled products. (breakout = the old absolute rule, kept.)
- 2f top-SKU turnover (proxy): share of the sampled top products that were not selling 300+ a month in Dec 2025 (new
  listing, or under 300 then). The app's "not in the top 100 a year ago" needs a year-old ranking we lack.
- 4c average price trend: NEW price in Sep 2026 vs Dec 2025 (both normal months), annualised (^12/9), revenue-weighted.
- 4d average discount vs MRP: 1 - NEW / LISTPRICE, averaged over the normal months, revenue-weighted.
- 4e sale-event lift: average monthly revenue in event months (Jan, Jul, Aug, Oct, Nov) / average in normal months.
The earlier festive-inclusive versions are kept as *_festive columns (2b Sep-Nov vs Jun-Aug, 4c last 30 days vs a
year earlier, 4d last 90 days) for reference.
"""
import glob
import json
import os
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

QUEUE = "runs/_keepa/history_queue.csv"
DIR = "data/raw/keepa/history"
OUT = "runs/_keepa"
NOW = datetime(2026, 12, 4, tzinfo=timezone.utc)  # the job started 3 Dec; pulls ran 3-5 Dec
MONTHS = pd.period_range("2025-12", "2026-11", freq="M")
SALE = {"2026-01", "2026-07", "2026-08", "2026-10", "2026-11"}   # event months
NORMAL = ["2025-12", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06", "2026-09"]
NORMAL_X = [0, 2, 3, 4, 5, 6, 9]  # months since Dec 2025
TREE_LEVEL = "runs/_keepa/history_metrics_category.csv"
BREAK_GROWTH, BREAK_MIN = 0.25, 300
RELATIVE_BREAKOUT = 1.5


def series(d, k):
    s = (d.get("series") or {}).get(k) or {}
    pts = [(datetime.fromisoformat(p["date"].replace("Z", "+00:00")), p["value"]) for p in (s.get("points") or [])]
    return sorted(pts)


def at(pts, t):
    v = None
    for d, x in pts:
        if d > t:
            break
        v = x
    return v if pts and pts[0][0] <= t else None


def tavg(pts, a, b):
    """Time-weighted average of a step series over [a, b]; None if the series does not cover a."""
    if not pts or pts[0][0] > a:
        return None
    tot = w = 0.0
    cur = at(pts, a)
    t = a
    for d, x in pts:
        if d <= a:
            continue
        if d >= b:
            break
        if cur is not None:
            tot += cur * (d - t).total_seconds(); w += (d - t).total_seconds()
        cur, t = x, d
    if cur is not None:
        tot += cur * (b - t).total_seconds(); w += (b - t).total_seconds()
    return tot / w if w else None


def month_end(p):
    return datetime(p.year, p.month, 1, tzinfo=timezone.utc) + pd.offsets.MonthEnd(1) - timedelta(seconds=1)


def product(d):
    new, mrp, ms = series(d, "NEW"), series(d, "LISTPRICE"), series(d, "MONTHLY_SOLD")
    r = {}
    rev = {}
    for p in MONTHS:
        e = month_end(p).to_pydatetime() if hasattr(month_end(p), "to_pydatetime") else month_end(p)
        u, pr = at(ms, e), at(new, e)
        rev[str(p)] = u * pr if u is not None and pr is not None else None
    r.update({f"rev_{k}": v for k, v in rev.items()})
    last3, prev3 = ["2026-09", "2026-10", "2026-11"], ["2026-06", "2026-07", "2026-08"]
    if all(rev[m] is not None for m in last3 + prev3):
        r["rev_last3"], r["rev_prev3"] = sum(rev[m] for m in last3), sum(rev[m] for m in prev3)
    if all(rev[m] for m in NORMAL):
        for m in NORMAL:
            r[f"norm_{m}"] = rev[m]
    sale = [rev[m] for m in rev if m in SALE and rev[m] is not None]
    norm = [rev[m] for m in NORMAL if rev[m] is not None]
    if len(sale) >= 3 and len(norm) >= 5:
        r["rev_sale_avg"], r["rev_norm_avg"] = np.mean(sale), np.mean(norm)
    u_now, u_4w = at(ms, NOW), at(ms, NOW - timedelta(days=28))
    r["units_now"], r["units_4w_ago"] = u_now, u_4w
    u_sep = at(ms, month_end(pd.Period("2026-09")))
    u_mj = [at(ms, month_end(pd.Period(m))) for m in ["2026-05", "2026-06"]]
    u_mj = [u for u in u_mj if u is not None]
    r["u_mj"], r["u_sep"] = (float(np.mean(u_mj)) if u_mj else 0.0), u_sep
    r["breakout"] = bool(u_sep is not None and u_mj and u_sep >= BREAK_MIN and np.mean(u_mj) > 0
                         and u_sep / np.mean(u_mj) - 1 >= BREAK_GROWTH)
    r["breakout_festive"] = bool(u_now is not None and u_4w and u_now >= BREAK_MIN and u_now / u_4w - 1 >= BREAK_GROWTH)
    year_ago = NOW - timedelta(days=365)
    dec = month_end(pd.Period("2025-12"))
    u_y = at(ms, dec)
    listed = (new[0][0] <= dec) if new else False
    r["new_since_year_ago"] = not listed or u_y is None or u_y < BREAK_MIN  # vs Dec 2025, a normal month
    p_now = tavg(new, NOW - timedelta(days=30), NOW)
    p_y = tavg(new, year_ago - timedelta(days=30), year_ago)
    r["price_30d"], r["price_30d_year_ago"] = p_now, p_y
    pn, pm = tavg(new, NOW - timedelta(days=90), NOW), tavg(mrp, NOW - timedelta(days=90), NOW)
    def mwin(p):
        a = datetime(p.year, p.month, 1, tzinfo=timezone.utc)
        return a, month_end(p)
    p_sep, p_dec = tavg(new, *mwin(pd.Period("2026-09"))), tavg(new, *mwin(pd.Period("2025-12")))
    r["price_trend_normal"] = (p_sep / p_dec) ** (12 / 9) - 1 if p_sep and p_dec else None
    ds = []
    for m in NORMAL:
        w = mwin(pd.Period(m))
        a_, b_ = tavg(new, *w), tavg(mrp, *w)
        if a_ and b_ and b_ > 0 and a_ <= b_ * 1.05:
            ds.append(1 - a_ / b_)
    r["discount_normal"] = float(np.mean(ds)) if len(ds) >= 4 else None
    r["discount_90d"] = 1 - pn / pm if pn and pm and pm > 0 and pn <= pm * 1.05 else None
    return r


def aggregate(g, per20=False):
    """One row of metrics for a set of sampled products (a sub-category, or a tree category)."""
    o = {"sampled": len(g), "with_history": int(g.units_now.notna().sum())}
    nc = [f"norm_{m}" for m in NORMAL]
    a = g.dropna(subset=nc)
    if len(a) >= 3:
        y = np.log(a[nc].sum().values.astype(float))
        o["2b_rev_growth_3m"] = float(np.exp(3 * np.polyfit(NORMAL_X, y, 1)[0]) - 1)
    else:
        o["2b_rev_growth_3m"] = np.nan
    o["2b_n"] = len(a)
    f = g.dropna(subset=["rev_last3", "rev_prev3"])
    o["2b_festive"] = f.rev_last3.sum() / f.rev_prev3.sum() - 1 if len(f) >= 3 and f.rev_prev3.sum() > 0 else np.nan
    br = g.breakout_rel.fillna(False).astype(bool)
    o["2e_breakout_skus"] = br.mean() * 20 if per20 else int(br.sum())
    o["2e_festive"] = int(g.breakout_festive.fillna(False).astype(bool).sum())
    h = g[g.new_since_year_ago.notna()]
    o["2f_top_sku_turnover"] = h.new_since_year_ago.astype(bool).mean() if len(h) >= 5 else np.nan
    c = g.dropna(subset=["price_trend_normal"])
    o["4c_price_trend"] = np.average(c.price_trend_normal.clip(-0.9, 2), weights=c["ASIN Revenue"]) if len(c) >= 3 else np.nan
    o["4c_n"] = len(c)
    c = g.dropna(subset=["price_30d", "price_30d_year_ago"])
    c = c[c.price_30d_year_ago > 0]
    o["4c_festive"] = np.average(c.price_30d / c.price_30d_year_ago - 1, weights=c["ASIN Revenue"]) if len(c) >= 3 else np.nan
    dd = g.dropna(subset=["discount_normal"])
    o["4d_discount_vs_mrp"] = np.average(dd.discount_normal.clip(0, 0.95), weights=dd["ASIN Revenue"]) if len(dd) >= 3 else np.nan
    o["4d_n"] = len(dd)
    dd = g.dropna(subset=["discount_90d"])
    o["4d_festive"] = np.average(dd.discount_90d.clip(0, 0.95), weights=dd["ASIN Revenue"]) if len(dd) >= 3 else np.nan
    e = g.dropna(subset=["rev_sale_avg", "rev_norm_avg"])
    o["4e_sale_lift"] = e.rev_sale_avg.sum() / e.rev_norm_avg.sum() if len(e) >= 3 and e.rev_norm_avg.sum() > 0 else np.nan
    o["4e_n"] = len(e)
    return o


def build():
    q = pd.read_csv(QUEUE)
    rows = []
    for f in glob.glob(f"{DIR}/*.json"):
        d = json.load(open(f))
        rows.append({"ASIN": d.get("asin") or os.path.basename(f)[:-5], **product(d)})
    p = q.merge(pd.DataFrame(rows), on="ASIN", how="left")
    # 2e relative breakout (user, 6 Dec): Sep units / May-Jun units (base floored at 100) at least 1.5x the sub-category's
    # own May-Jun -> Sep step (sum over its sampled products with both), and 300+ in Sep. The shared seasonal step cancels.
    h = p[(p.u_mj > 0) & p.u_sep.notna()].groupby("sub_category")
    step = (h.u_sep.sum() / h.u_mj.sum()).where(h.size() >= 3)
    p["sub_step"] = p.sub_category.map(step)
    p["breakout_rel"] = ((p.u_sep / p.u_mj.clip(lower=100)) / p.sub_step >= RELATIVE_BREAKOUT) & (p.u_sep >= BREAK_MIN)
    m = pd.DataFrame([{"sub_category": sub, "group": g.group.iat[0], **aggregate(g)} for sub, g in p.groupby("sub_category")])
    from pipeline.category_tree import TREE
    tr = {sc: (c, s) for s, cats in TREE.items() for c, subs in cats.items() for sc in subs}
    p["category"] = p.sub_category.map(lambda x: tr.get(x, (None,))[0])
    p["super_category"] = p.sub_category.map(lambda x: tr.get(x, (None, None))[1])
    mc = pd.DataFrame([{"category": c, "group": g.super_category.iat[0], **aggregate(g, per20=True)}
                       for c, g in p.dropna(subset=["category"]).groupby("category")])
    os.makedirs(OUT, exist_ok=True)
    m.round(4).to_csv(f"{OUT}/history_metrics.csv", index=False)
    mc.round(4).to_csv(TREE_LEVEL, index=False)
    p.drop(columns=[c for c in p.columns if c.startswith("rev_20")]).to_csv(f"{OUT}/history_products.csv.gz", index=False)
    print(f"{len(m)} sub-categories, {len(mc)} categories, {p.units_now.notna().sum()} products with monthly units")
    cols = ["2b_rev_growth_3m", "2b_festive", "2e_breakout_skus", "2e_festive", "2f_top_sku_turnover", "4c_price_trend",
            "4c_festive", "4d_discount_vs_mrp", "4d_festive", "4e_sale_lift"]
    print(m[cols].describe().T[["count", "25%", "50%", "75%"]].round(3).to_string())


if __name__ == "__main__":
    build()
