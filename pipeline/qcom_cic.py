"""GobbleCube dark-store listing (7b) and quick-commerce search rank (8b) per brand, from the Claude in Chrome pull
of 15 Dec 2026 (run sheet runs/_brand_screen/qcom_cic_runsheet.md).

    python -m pipeline.qcom_cic        # -> runs/_brand_screen/qcom_cic/ (manifest, per-category detail, brand metrics)

Raw exports (gitignored): data/raw/gobblecube/cic/archive22/*.xlsx, the 252 files as exported.
- "Competition*.xlsx": one platform x category per file; rows = brand x month (Oct file: Sep + Oct; Nov file: Oct + Nov).
- "Keyword_Skus_*.xlsx": one keyword per file, the category's SKUs with organic / ad position by city, Oct-Nov 2026
  (and Aug-Sep as comparison).
The files name no platform or category, so each is placed from its contents: keyword files by their product IDs
(GobbleCube RCA export, data/raw/gobblecube/rca_JulOct.csv.gz: all matched one platform x category), competition files by
their brand list (best Jaccard match against our Sep-Oct quick-commerce brands per platform x category). Identical files
(same bytes) are kept once; the off-category keywords trimmer, gym, ice are dropped (as the Chrome session's manifest).

Per brand (bulk-screen key, aliases and company groups applied):
- 7b = DS Listing % (share of the platform's dark stores listing the brand), mean of Sep, Oct, Nov 2026 per
  platform x category, then averaged over the brand's platform x category rows weighted by its Sep-Oct quick-commerce sales.
- 8b = per keyword the brand's best organic position (City = ALL, Oct-Nov 2026); positions over 20, or a brand selling in
  the category but absent from the keyword, count as 21 (scores 0 on the template: floor 1, ceiling 20); per category the
  median over its keywords; per brand weighted by sales over the categories that have keyword data. Brands selling only
  in categories with no keyword data (most Zepto / Instamart categories) get no 8b.
Brand of a keyword SKU = GobbleCube's brand for that product ID (RCA export); unmatched SKUs are left out.
"""
import glob
import hashlib
import os
import re

import pandas as pd

RAW = "data/raw/gobblecube/cic/archive22"
OUT = "runs/_brand_screen/qcom_cic"
DROP_KEYWORDS = {"trimmer", "gym", "ice"}  # off-category (Chrome session's manifest)


def slug(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def load():
    comp, kw, seen = [], [], set()
    for f in sorted(glob.glob(f"{RAW}/*.xlsx")):
        h = hashlib.md5(open(f, "rb").read()).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        d = pd.read_excel(f).assign(file=os.path.basename(f))
        (comp if "Brand" in d.columns else kw).append(d)
    return pd.concat(comp, ignore_index=True), pd.concat(kw, ignore_index=True)


def main():
    from pipeline.brand_screen_bulk import aliases
    al = aliases()
    key = lambda b: al.get(slug(b), slug(b))
    os.makedirs(OUT, exist_ok=True)
    comp, kw = load()
    q = pd.read_csv("runs/_qcom/qcom_brand_sales.csv")
    q = q[q.month.astype(str).isin(["2026-09", "2026-10"])]
    q["key"] = q.brand.map(key)
    sales = q.groupby(["key", "platform", "category"]).sales_sp_lakh.sum().div(2).rename("sales").reset_index()
    # --- place files
    r = pd.read_csv("data/raw/gobblecube/rca_JulOct.csv.gz", low_memory=False,
                    usecols=["Platform", "Product ID", "Category", "Brand"])
    r["Product ID"] = r["Product ID"].astype(str)
    pid = r.groupby(["Platform", "Product ID", "Category"]).size().reset_index().sort_values(0).drop_duplicates(
        ["Platform", "Product ID"], keep="last")
    pbrand = r.drop_duplicates(["Platform", "Product ID"]).set_index(["Platform", "Product ID"]).Brand
    pid_any = pid.drop_duplicates("Product ID", keep="last").set_index("Product ID")
    kw["Product ID"] = kw["Product ID"].astype(str)
    man = []
    for f, g in kw.groupby("file"):
        m = pid_any.reindex(g["Product ID"]).dropna(subset=["Platform"])
        top = m.groupby(["Platform", "Category"]).size().sort_values()
        man.append(dict(file=f, kind="keyword", keyword=g.Keyword.iat[0], platform=top.index[-1][0], category=top.index[-1][1],
                        match=round(top.iat[-1] / len(g), 3), rows=len(g),
                        drop="off-category" if g.Keyword.iat[0] in DROP_KEYWORDS else ""))
    bsets = {pc: set(x.key) for pc, x in q.groupby(["platform", "category"])}
    for f, g in comp.groupby("file"):
        b = set(g.Brand.map(key))
        best = max(bsets, key=lambda pc: len(b & bsets[pc]) / len(b | bsets[pc]))
        per = "+".join(sorted({p[:7] for p in g.period}))
        man.append(dict(file=f, kind="dark-store listing", keyword="", platform=best[0], category=best[1],
                        match=round(len(b & bsets[best]) / len(b | bsets[best]), 3), rows=len(g), period=per, drop=""))
    man = pd.DataFrame(man)
    man.to_csv(f"{OUT}/manifest.csv", index=False)
    use = man[man["drop"] == ""]
    # --- 7b
    c = comp.merge(use[["file", "platform", "category"]], on="file")
    c["month"] = c.period.str[:7]
    c["fmonths"] = c.file.map(man.set_index("file").period)
    # Sep and Oct from the Oct file (full month), Nov from the Nov file
    c = c[((c.fmonths == "2026-09+2026-10") & c.month.isin(["2026-09", "2026-10"])) |
          ((c.fmonths == "2026-10+2026-11") & (c.month == "2026-11"))]
    c["key"] = c.Brand.map(key)
    cd = c.groupby(["key", "platform", "category"]).agg(
        ds_listing=("DS Listing %", "mean"), wt_ds_listing=("Wt. DS Listing %", "mean"), months=("month", "nunique"),
        brand=("Brand", "first")).reset_index()
    cd["ds_listing"] /= 100
    cd["wt_ds_listing"] /= 100
    cd = cd.merge(sales, on=["key", "platform", "category"], how="left")
    cd.to_csv(f"{OUT}/dark_store_by_category.csv", index=False)
    w = cd[cd.sales > 0]
    b7 = w.groupby("key").apply(lambda x: pd.Series({
        "7b": (x.ds_listing * x.sales).sum() / x.sales.sum(), "7b_rows": len(x),
        "7b_platforms": ", ".join(sorted(x.platform.unique()))}))
    # --- 8b
    k = kw.merge(use[use.kind == "keyword"][["file", "platform", "category"]], on="file")
    k = k[(k.City == "ALL") & k.period.str.startswith("2026-10")]
    k["brand"] = [pbrand.get((p, i)) for p, i in zip(k.platform, k["Product ID"])]
    k = k.dropna(subset=["brand"])
    k["key"] = k.brand.map(key)
    best = k.groupby(["platform", "category", "Keyword", "key"])["Organic Position"].min().clip(upper=21)
    kws = k.groupby(["platform", "category"]).Keyword.unique()
    rows = []
    for (p, cat), words in kws.items():
        sellers = sales[(sales.platform == p) & (sales.category == cat) & (sales.sales > 0)]
        for r_ in sellers.itertuples():
            pos = [best.get((p, cat, wd, r_.key), 21) for wd in words]
            pos = [21 if pd.isna(x) else x for x in pos]
            rows.append(dict(key=r_.key, platform=p, category=cat, keywords=len(words),
                             best_positions=" ".join(str(int(x)) for x in pos), rank=float(pd.Series(pos).median()),
                             sales=r_.sales))
    kd = pd.DataFrame(rows)
    kd.to_csv(f"{OUT}/search_rank_by_category.csv", index=False)
    b8 = kd.groupby("key").apply(lambda x: pd.Series({
        "8b": (x["rank"] * x.sales).sum() / x.sales.sum(), "8b_categories": len(x),
        "8b_top20_any": int((x.best_positions.str.split().map(lambda L: min(map(int, L))) <= 20).any())}))
    out = b7.join(b8, how="outer")
    out.index.name = "key"
    out.to_csv(f"{OUT}/brand_metrics.csv")
    print(f"files: {len(man)} unique, {len(use)} used ({(use.kind == 'keyword').sum()} keyword, "
          f"{(use.kind != 'keyword').sum()} dark-store); lowest match {use.match.min()}")
    print(f"7b for {out['7b'].notna().sum()} brands, 8b for {out['8b'].notna().sum()} "
          f"({int(out['8b_top20_any'].sum())} in a top 20 somewhere)")


if __name__ == "__main__":
    main()
