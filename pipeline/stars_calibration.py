"""1-2 star share (9a) estimated from average rating (user, 14 Dec: 'try helium review insights versus the brands we
screened ... how far is it from actual output ... modify output accordingly and bridge this gap').

Why not Review Insights: the Helium 10 tool (get_asin_review_analysis) covers US, UK, FR, IT, DE, ES, JP only, not
India, and returns review topics, not the star split. What Helium 10 / Black Box do have for India is each product's
average rating and rating count, and those match Amazon exactly (HOKIPO B0BTD2QYGK: 679 ratings, 3.8 on 26 Nov in both).

Reference ("actual") = the Amazon.in star splits read in Claude in Chrome for the full screens, 24-26 Nov 2026
(data/raw/chrome/<brand>/stepB_part1_reviews.csv: 10 heroes each for Auradecor, Cadlec, HOKIPO, Tekavo; Milton and
DesiDiya have no per-product splits), copied to runs/_brand_screen/stars_all/validation/amazon_reference_nov.csv.
Across those 39 products the 1-2 star share is a straight line in the average rating (correlation -0.95):
    share_1_2 = a + b x average rating   (fitted weighted by sqrt(ratings); ~1.30 - 0.29 x rating)
Leave-one-brand-out check: brand 9a off by 0.5-2.2 points (9a score 2-11 points, Customer Quality up to ~3 points).

brand_screen_bulk uses it for every brand with no measured star split: 9a = rating-weighted mean of the line over the
brand's top 10 families (each family's pool = its listing with the most ratings), 3+ families with ratings needed;
column 9a_basis = 'estimated from rating'. A measured split (audit sprint / all-brand file) replaces it.

    python -m pipeline.stars_calibration      # refit + write the validation tables and the fit
"""
import json
import os

import numpy as np
import pandas as pd

D = "runs/_brand_screen/stars_all/validation"
REF = f"{D}/amazon_reference_nov.csv"
FIT = f"{D}/rating_to_12star_fit.json"
FLOOR, CEIL = 0.05, 0.25  # template 9a (dir L)


def ref():
    r = pd.read_csv(REF).dropna(subset=["pct_1", "pct_2", "avg_rating", "total_ratings"])
    r["share12"] = (r.pct_1 + r.pct_2) / 100
    return r


def fit_line(r):
    b, a = np.polyfit(r.avg_rating, r.share12, 1, w=np.sqrt(r.total_ratings))
    return float(a), float(b)


def load_fit():
    """(a, b) from the saved fit, else refit from the reference file; None if neither exists."""
    if os.path.exists(FIT):
        f = json.load(open(FIT))
        return f["a"], f["b"]
    return fit_line(ref()) if os.path.exists(REF) else None


def estimate(ratings, counts, ab):
    """Rating-weighted 1-2 star share over products (one row per rating pool)."""
    a, b = ab
    s = np.clip(a + b * np.asarray(ratings, float), 0, 1)
    w = np.asarray(counts, float)
    return float((s * w).sum() / w.sum())


def score(x):
    return float(np.clip((CEIL - x) / (CEIL - FLOOR) * 100, 0, 100))


def brand_level(r, ab):
    r = r.drop_duplicates(["brand", "total_ratings", "pct_5", "pct_1"])
    rows = []
    for brand, x in r.groupby("brand"):
        act = float((x.total_ratings * x.share12).sum() / x.total_ratings.sum())
        est = estimate(x.avg_rating, x.total_ratings, ab)
        rows.append((brand, act, est))
    return pd.DataFrame(rows, columns=["brand", "actual_9a", "estimated_9a"])


def main():
    r = ref()
    ab = fit_line(r)
    r["estimated"] = np.clip(ab[0] + ab[1] * r.avg_rating, 0, 1)
    r["gap_pts"] = (r.estimated - r.share12) * 100
    r.to_csv(f"{D}/comparison_by_product.csv", index=False)
    full = brand_level(r, ab)
    loo = []
    for b in r.brand.unique():
        ab_b = fit_line(r[r.brand != b])
        loo.append(brand_level(r[r.brand == b], ab_b).estimated_9a.iloc[0])
    full["estimated_9a_leave_brand_out"] = loo
    for c in ("actual_9a", "estimated_9a", "estimated_9a_leave_brand_out"):
        full[f"score_{c}"] = full[c].map(score)
    full["gap_pts_leave_brand_out"] = (full.estimated_9a_leave_brand_out - full.actual_9a) * 100
    full.to_csv(f"{D}/comparison_by_brand.csv", index=False)
    res = {"a": round(ab[0], 4), "b": round(ab[1], 4), "products": int(len(r)),
           "correlation": round(float(np.corrcoef(r.avg_rating, r.share12)[0, 1]), 3),
           "product_gap_pts_mean_abs": round(float(np.average(r.gap_pts.abs(), weights=r.total_ratings)), 2),
           "brand_gap_pts_leave_brand_out_max": round(float(full.gap_pts_leave_brand_out.abs().max()), 2),
           "source": "Amazon.in star splits of the full screens, 24-26 Nov 2026"}
    json.dump(res, open(FIT, "w"), indent=1)
    print(json.dumps(res, indent=1))
    print(full.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
