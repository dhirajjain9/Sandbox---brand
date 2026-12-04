"""Cross-platform quick-commerce view for the dashboard's Quick commerce page (outputs/dashboard/qview.json).

Same products, period and placement as the rest of the dashboard: GobbleCube product rows (Sep-Oct 2026 monthly
average), sales = Est. Category Share x category size (gross at MRP, net at selling price), each product placed on our
category tree by runs/_category_tree/qcom_products.csv.gz. Our tree is the axis that is comparable across Blinkit,
Zepto and Instamart (their aisles are not). Amazon alongside: runs/_category_tree/categories.csv (category) and
runs/_qcom/amazon_brand_sales_30d.csv (brand).

    python -m pipeline.qcom_view      # (also run by build_dashboard)
"""
import json
import re

import numpy as np
import pandas as pd

from pipeline.subcat_radar import QC_MONTHS, QC_RCA, QC_SIZES

TREE_PRODUCTS = "runs/_category_tree/qcom_products.csv.gz"
TREE_CATS = "runs/_category_tree/categories.csv"
AMZ_BRANDS = "runs/_qcom/amazon_brand_sales_30d.csv"
PL = {"Blinkit": "B", "Zepto": "Z", "Instamart": "I"}
NOT_HOME = "Not home"                 # common shelves outside home (personal care, sports, electronics, ...)
OFF_TREE = "Home, not on our tree"    # home products we could not place, or chose not to pull on Amazon


def slug(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def products():
    """One row per platform product: monthly-average gross (MRP) and net (SP), units, and weighted attributes."""
    r = pd.read_csv(QC_RCA, dtype={"Product ID": str}, low_memory=False)
    r["month"] = r.Date.str[:7]
    r = r[r.month.isin(QC_MONTHS)]
    sz = pd.read_csv(QC_SIZES).drop_duplicates(["platform", "category", "month"])[["platform", "category", "month", "size_mrp_cr", "size_sp_cr"]]
    r = r.merge(sz, left_on=["Platform", "Category", "month"], right_on=["platform", "category", "month"], how="left")
    r["net"] = r["Est. Category Share SP"] / 100 * r.size_sp_cr * 1e7
    r["gross"] = r["Est. Category Share"] / 100 * r.size_mrp_cr * 1e7
    r["SP"] = r.SP.where((r.SP > 0) & (r.SP <= 2e5))   # a few GobbleCube rows carry impossible prices (Rs 10 crore stools)
    r["units"] = r.net / r.SP
    w = r.net.fillna(0)
    for c in ["Wt. OSA %", "SP", "Overall SOV"]:
        r["w_" + c] = r[c] * w
    g = r.groupby(["Platform", "Product ID", "Category"]).agg(
        name=("Product Name", "first"), brand=("Brand", "first"), gross=("gross", "sum"), net=("net", "sum"), units=("units", "sum"),
        w_osa=("w_Wt. OSA %", "sum"), w_sp=("w_SP", "sum"), w_sov=("w_Overall SOV", "sum"), wsum=("net", "sum"),
        osa=("Wt. OSA %", "mean"), sp=("SP", "mean"), sov=("Overall SOV", "mean")).reset_index()
    g[["gross", "net", "units", "w_osa", "w_sp", "w_sov"]] /= len(QC_MONTHS)
    g["wsum"] /= len(QC_MONTHS)
    t = pd.read_csv(TREE_PRODUCTS, dtype={"Product ID": str})[["Platform", "Product ID", "aisle", "method", "category",
                                                                 "super_category", "common_aisle", "common_how"]]
    g = g.merge(t, left_on=["Platform", "Product ID", "Category"], right_on=["Platform", "Product ID", "aisle"], how="left")
    # the common shelf: our tree category, else a non-home or off-tree home shelf (pipeline/qcom_common_aisles.py)
    from pipeline.qcom_common_aisles import NONHOME, OTHER_NONHOME
    g["common_aisle"] = g.common_aisle.fillna(OTHER_NONHOME)
    off = g.category.isna()
    g.loc[off, "super_category"] = np.where(g.loc[off, "common_aisle"].isin(NONHOME + [OTHER_NONHOME]), NOT_HOME, OFF_TREE)
    g["category"] = g.common_aisle
    g["p"] = g.Platform.map(PL)
    g["brand"] = g.brand.fillna("Unbranded").astype(str).str.strip()
    g["bkey"] = g.brand.map(slug)
    return g


def stats(d):
    """Gross, net, products, brands, net-weighted OSA / SP, summed SOV (share of voice, % points)."""
    net = d.net.sum()
    nz = d[d.net > 0]
    return {"g": round(float(d.gross.sum())), "n": round(float(net)), "k": int(len(nz)), "b": int(nz.bkey.nunique()),
            "u": round(float(d.units.sum())),
            "o": round(float(d.w_osa.sum() / net), 1) if net else None, "sp": round(float(net / d.units.sum())) if d.units.sum() else None,   # average selling price = net / units
            "sov": round(float(d.sov.fillna(0).sum()), 2)}


def by_platform(d):
    out = {"tot": stats(d)}
    for pf, k in PL.items():
        x = d[d.Platform == pf]
        if x.net.sum() > 0:
            out[k] = stats(x)
            b = x.groupby("brand").net.sum().sort_values(ascending=False)
            out[k]["top"] = b.index[0] if len(b) else None
    return out


def tiers(d, n=5):
    """Shared Rs price tiers (net-weighted quintiles of SP across all platforms) and each platform's net mix on them."""
    x = d[(d.net > 0) & d.sp.notna()].sort_values("sp")
    if len(x) < 10:
        return None
    cw = x.net.cumsum() / x.net.sum()
    edges = [float(x.sp.iloc[(cw >= q).values.argmax()]) for q in np.linspace(0, 1, n + 1)[1:-1]]
    edges = sorted(set(round(e) for e in edges))
    bins = [-np.inf] + edges + [np.inf]
    x["tier"] = pd.cut(x.sp, bins, labels=False)
    mix = {}
    for pf, k in PL.items():
        y = x[x.Platform == pf]
        if y.net.sum() > 0:
            mix[k] = [round(float(v), 3) for v in (y.groupby("tier").net.sum().reindex(range(len(bins) - 1)).fillna(0) / y.net.sum())]
    return {"edges": edges, "mix": mix}


def build():
    g = products()
    tot = by_platform(g)
    share = {k: tot[k]["n"] / tot["tot"]["n"] for k in PL.values() if k in tot}   # each platform's fair share
    cats = pd.read_csv(TREE_CATS)
    amz_c = cats.set_index("category").amazon_cr
    order = list(cats.category)
    ab = pd.read_csv(AMZ_BRANDS)
    ab = ab.set_index("brand_key")
    sup_rows, cat_rows = [], []
    for s, d in g.groupby("super_category"):
        sup_rows.append({"s": s, **by_platform(d)})
    for c, d in g.groupby("category"):
        top = d.groupby("brand").agg(n=("net", "sum"), g=("gross", "sum")).sort_values("n", ascending=False)
        row = {"c": c, "slug": slug(c), "s": d.super_category.iloc[0], **by_platform(d),
               "amz": None if c not in amz_c.index or pd.isna(amz_c[c]) or not amz_c[c] else round(float(amz_c[c]) * 1e7),
               "lead": [[b, round(float(v.n))] for b, v in top.head(5).iterrows()],
               "c5": round(float(top.n.head(5).sum() / top.n.sum() * 100)) if top.n.sum() else None,
               "tiers": tiers(d)}
        aisles = d.groupby(["Platform", "Category"]).net.sum().sort_values(ascending=False)
        row["aisles"] = [[pf, a, round(float(v))] for (pf, a), v in aisles.head(8).items() if v > 0]
        # crosswalk: which aisles of each platform feed this shelf (share of the platform's sales on the shelf)
        row["xw"] = {PL[pf]: [[a, round(float(v)), round(float(v / x.sum()), 3)] for a, v in x.sort_values(ascending=False).items() if v > 0]
                     for pf, x in d.groupby(["Platform", "Category"]).net.sum().groupby(level=0)
                     for x in [x.droplevel(0)]}
        cat_rows.append(row)
    cat_rows.sort(key=lambda r: (order.index(r["c"]) if r["c"] in order else 99, -r["tot"]["n"]))
    brand_rows = []
    for (k, b), d in g[g.net > 0].groupby(["bkey", "brand"]):
        if d.net.sum() < 1e5:   # under Rs 1 lakh a month across platforms
            continue
        tc = d.groupby("category").net.sum().sort_values(ascending=False)
        a = ab.loc[k] if k in ab.index else None
        brand_rows.append({"t": b, "key": k, **by_platform(d),
                           "types": [[c, round(float(v))] for c, v in tc.head(5).items()],
                           "pc": {p: (d[d.Platform == pf].groupby("category").net.sum().idxmax() if (d.Platform == pf).any() else None)
                                  for pf, p in PL.items()},
                           "amz": None if a is None or pd.isna(a.amazon_revenue_30d_lakh) else round(float(a.amazon_revenue_30d_lakh) * 1e5),
                           "amzStatus": None if a is None or pd.isna(a.amazon_status) else a.amazon_status})
    brand_rows.sort(key=lambda r: -r["tot"]["n"])
    onTree = g[~g.super_category.isin([NOT_HOME, OFF_TREE])]
    # each platform aisle split onto the common shelves (the reverse view)
    ais = []
    for (pf, a), d in g.groupby(["Platform", "Category"]):
        x = d.groupby("category").net.sum().sort_values(ascending=False)
        if x.sum() <= 0:
            continue
        ais.append({"p": PL[pf], "a": a, "n": round(float(x.sum())), "k": int((d.net > 0).sum()),
                    "sh": [[c, round(float(v / x.sum()), 3)] for c, v in x.items() if v / x.sum() >= 0.02]})
    how = g.groupby("common_how").net.sum()
    return {"asof": "GobbleCube, Sep-Oct 2026 monthly average (gross at MRP, net at selling price). Amazon: Helium 10, 30 days to 26 Nov-2 Dec 2026.",
            "tot": tot, "fair": {k: round(v, 4) for k, v in share.items()}, "onTree": stats(onTree),
            "supers": sup_rows, "cats": cat_rows, "brands": brand_rows, "ais": ais,
            "how": {k: round(float(v)) for k, v in how.items()}}


if __name__ == "__main__":
    j = build()
    t = j["tot"]["tot"]
    print(f"gross Rs {t['g'] / 1e7:,.0f} Cr, net Rs {t['n'] / 1e7:,.0f} Cr, on tree net Rs {j['onTree']['n'] / 1e7:,.0f} Cr; "
          f"{len(j['cats'])} categories, {len(j['brands'])} brands; {len(json.dumps(j)) / 1e6:.2f} MB")
    for s in j["supers"]:
        print(f"  {s['s']}: net Rs {s['tot']['n'] / 1e7:,.1f} Cr")
