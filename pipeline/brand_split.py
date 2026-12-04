"""Split an Amazon brand name shared by two companies, by the listing's seller (pipeline/brand_splits.json).

MILTON on Amazon India is both the original Milton housewares brand (Hamilton Housewares; sold mostly via RetailEZ)
and Milton Home Appliances (Hydro Valves). Only the seller tells them apart, so a listing whose Black Box 'Seller'
contains the rule's text is renamed to the rule's brand. Brand-pull rows without a seller column get it by ASIN from
every raw Black Box export (cached in data/raw/helium10/asin_seller.csv.gz; rebuilt when missing or with --rebuild).

    python -m pipeline.brand_split [--rebuild]   # rebuild the ASIN -> seller cache and print each split's size
"""
import glob
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(__file__)
CACHE = "data/raw/helium10/asin_seller.csv.gz"


def rules():
    return json.load(open(os.path.join(HERE, "brand_splits.json")))["splits"]


def seller_map(rebuild=False):
    """ASIN -> seller (the buy-box seller at export time) from every raw Helium 10 export that has a Seller column."""
    if os.path.exists(CACHE) and not rebuild:
        return pd.read_csv(CACHE).set_index("ASIN").Seller
    parts = []
    for f in glob.glob("data/raw/helium10/**/*.csv", recursive=True) + glob.glob("data/raw/helium10/**/*.csv.gz", recursive=True):
        if f.endswith(os.path.basename(CACHE)):
            continue
        try:
            d = pd.read_csv(f, usecols=lambda c: c in ("ASIN", "Seller"), low_memory=False)
        except Exception:
            continue
        if {"ASIN", "Seller"} <= set(d.columns):
            parts.append(d.dropna())
    s = pd.concat(parts).drop_duplicates("ASIN") if parts else pd.DataFrame(columns=["ASIN", "Seller"])
    s.to_csv(CACHE, index=False)
    return s.set_index("ASIN").Seller


def relabel(brand, asin, seller=None):
    """New brand names: rows of a split brand whose seller matches the rule take the rule's name."""
    out = brand.copy()
    rs = rules()
    if not rs:
        return out
    if seller is None:
        seller = asin.map(seller_map())
    else:  # fill gaps from the cache
        seller = seller.where(seller.notna(), asin.map(seller_map()))
    b, s = brand.astype(str).str.strip().str.lower(), seller.astype(str)
    for r in rs:
        hit = (b == r["brand"].lower()) & s.str.contains(r["seller_contains"], case=False, regex=False)
        out = out.where(~hit, r["as"])
    return out


if __name__ == "__main__":
    sm = seller_map(rebuild="--rebuild" in sys.argv)
    print(f"{len(sm):,} ASINs with a seller in {CACHE}")
    d = pd.read_csv("data/raw/helium10/qcom_brands/rows.csv.gz")
    nb = relabel(d.brand, d.asin)
    for r in rules():
        x = d[nb == r["as"]]
        print(f"{r['brand']} -> {r['as']}: {len(x)} listings, Rs {x.revenue_rs.sum() / 1e7:.1f} Cr in the brand pull")
