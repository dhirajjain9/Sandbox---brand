"""Radar metrics from the Keepa history of each sub-category's top 20 products (pipeline/keepa_history.py).

    python -m pipeline.keepa_metrics          # -> runs/_keepa/history_metrics.csv (+ per-product rows)

Inputs: runs/_keepa/history_queue.csv (sub-category, ASIN, revenue rank) and data/raw/keepa/history/<ASIN>.json
(NEW price, LISTPRICE = MRP, SALES = sales rank, MONTHLY_SOLD = Amazon's "bought in past month" bracket floor;
400 days, at most 40 points per series). Series are read as step functions: the value at a date is the last point
on or before it. A month's units are MONTHLY_SOLD at the month's last day (a trailing 30-day count); its revenue is
those units x the NEW price then. Each sub-category is the sum over its sampled products (top 20 by revenue).

Metrics (definitions from the user's Subcategory Radar app, as close as 400 days of history allows):
- 2b revenue growth, last 3 months: revenue Sep-Nov 2026 / Jun-Aug 2026 - 1 (products with both).
- 2e breakout SKUs: sampled products whose monthly units rose 25%+ in the last 4 weeks and are 300+ a month.
- 2f top-SKU turnover (proxy): share of the sampled top products that were not selling 300+ a month a year ago
  (new listing, or under 300 then). The app's "not in the top 100 a year ago" needs a year-old ranking we lack.
- 4c average price trend: NEW price over the last 30 days vs the same 30 days a year earlier, revenue-weighted
  (30 days, not 3 months: 400 days of history covers only one month a year back).
- 4d average discount vs MRP: 1 - NEW / LISTPRICE, time-averaged over the last 90 days, revenue-weighted.
- 4e sale-event lift: average monthly revenue in sale months (Jan, Jul, Oct 2026: Republic Day, Prime Day,
  Great Indian Festival) / average in the other months Dec 2025 - Nov 2026.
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
SALE = {"2026-01", "2026-07", "2026-10"}
BREAK_GROWTH, BREAK_MIN = 0.25, 300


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
    sale = [rev[m] for m in rev if m in SALE and rev[m] is not None]
    norm = [rev[m] for m in rev if m not in SALE and rev[m] is not None]
    if len(sale) >= 2 and len(norm) >= 4:
        r["rev_sale_avg"], r["rev_norm_avg"] = np.mean(sale), np.mean(norm)
    u_now, u_4w = at(ms, NOW), at(ms, NOW - timedelta(days=28))
    r["units_now"], r["units_4w_ago"] = u_now, u_4w
    r["breakout"] = bool(u_now is not None and u_4w and u_now >= BREAK_MIN and u_now / u_4w - 1 >= BREAK_GROWTH)
    year_ago = NOW - timedelta(days=365)
    u_y = at(ms, year_ago)
    listed = (new[0][0] <= year_ago) if new else False
    r["new_since_year_ago"] = not listed or u_y is None or u_y < BREAK_MIN
    p_now = tavg(new, NOW - timedelta(days=30), NOW)
    p_y = tavg(new, year_ago - timedelta(days=30), year_ago)
    r["price_30d"], r["price_30d_year_ago"] = p_now, p_y
    pn, pm = tavg(new, NOW - timedelta(days=90), NOW), tavg(mrp, NOW - timedelta(days=90), NOW)
    r["discount_90d"] = 1 - pn / pm if pn and pm and pm > 0 and pn <= pm * 1.05 else None
    return r


def build():
    q = pd.read_csv(QUEUE)
    rows = []
    for f in glob.glob(f"{DIR}/*.json"):
        d = json.load(open(f))
        rows.append({"ASIN": d.get("asin") or os.path.basename(f)[:-5], **product(d)})
    p = q.merge(pd.DataFrame(rows), on="ASIN", how="left")
    w = p["ASIN Revenue"]
    out = []
    for sub, g in p.groupby("sub_category"):
        gw = g["ASIN Revenue"]
        o = {"sub_category": sub, "group": g.group.iat[0], "sampled": len(g), "with_history": int(g.units_now.notna().sum() + 0)}
        a = g.dropna(subset=["rev_last3", "rev_prev3"])
        o["2b_rev_growth_3m"] = a.rev_last3.sum() / a.rev_prev3.sum() - 1 if len(a) >= 3 and a.rev_prev3.sum() > 0 else np.nan
        o["2b_n"] = len(a)
        o["2e_breakout_skus"] = int(g.breakout.fillna(False).astype(bool).sum())
        h = g[g.new_since_year_ago.notna()]
        o["2f_top_sku_turnover"] = h.new_since_year_ago.astype(bool).mean() if len(h) >= 5 else np.nan
        c = g.dropna(subset=["price_30d", "price_30d_year_ago"])
        c = c[c.price_30d_year_ago > 0]
        o["4c_price_trend"] = np.average(c.price_30d / c.price_30d_year_ago - 1, weights=c["ASIN Revenue"]) if len(c) >= 3 else np.nan
        o["4c_n"] = len(c)
        dd = g.dropna(subset=["discount_90d"])
        o["4d_discount_vs_mrp"] = np.average(dd.discount_90d.clip(0, 0.95), weights=dd["ASIN Revenue"]) if len(dd) >= 3 else np.nan
        o["4d_n"] = len(dd)
        e = g.dropna(subset=["rev_sale_avg", "rev_norm_avg"])
        o["4e_sale_lift"] = e.rev_sale_avg.sum() / e.rev_norm_avg.sum() if len(e) >= 3 and e.rev_norm_avg.sum() > 0 else np.nan
        o["4e_n"] = len(e)
        out.append(o)
    m = pd.DataFrame(out)
    os.makedirs(OUT, exist_ok=True)
    m.round(4).to_csv(f"{OUT}/history_metrics.csv", index=False)
    p.drop(columns=[c for c in p.columns if c.startswith("rev_20")]).to_csv(f"{OUT}/history_products.csv.gz", index=False)
    print(f"{len(m)} sub-categories, {p.units_now.notna().sum()} products with monthly units")
    print(m.describe().T[["count", "25%", "50%", "75%"]].round(3).to_string())


if __name__ == "__main__":
    build()
