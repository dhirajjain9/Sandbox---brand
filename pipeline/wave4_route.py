"""Wave 4 (Gardening) Black Box category files -> one clean file per sub-category.

    python -m pipeline.wave4_route    # reads data/raw/helium10/wave4/partA/w4_cat_NN_<search>.csv, writes .../partA_final/

Category-node searches are kept whole. The three searches that could not use a clean node are filtered by Amazon's
own Subcategory column: Outdoor Decor (whole node) -> statues, ornaments, chimes, fountains, pebbles, wall art;
the "solar light" and "plant stand" title searches -> the matching outdoor subcategories. Household
pressure-booster pumps (Amazon's High Pressure Pumps, inside Watering Equipment) are dropped as plumbing. Products already counted
in waves 1-3 are dropped (the earlier wave keeps them), and within wave 4 each product is counted once (file order:
node searches first).
"""
import glob
import os
import re

import pandas as pd

from pipeline.wave3_route import earlier_asins as earlier_w12

SRC, OUT = "data/raw/helium10/wave4/partA", "data/raw/helium10/wave4/partA_final"
DECOR = {"Plaques & Wall Art", "Garden Figurines", "Garden Statues", "Garden Sculptures & Statues", "Sun Catchers", "Fountains",
         "Fountain Accessories", "Outdoor Décor", "Pebbles", "Resin Glow in Dark Pebbles", "Decorative Pebbles & Vase Fillers",
         "Decorative Stones", "Wind Spinners", "Wind Chimes", "Decorative Garden Stools", "Birdbaths", "Gazing Balls"}
SOLAR = {"Solar Lights, Heaters & Gadgets", "Decking & Patio Lighting", "Pathway Lighting", "Post Lights", "Security Lighting",
         "Lighting", "Landscape Lighting", "Wind Chimes"}
STANDS = {"Plant Stands", "Plant Caddies"}
NOT_GARDEN = {"High Pressure Pumps"}  # household pressure-booster pumps (Havells, Crompton) filed under Watering Equipment
FILTERED = {"Garden Decor (Outdoor Decor node)": ("Garden Decor & Solar Lights", DECOR),
            "Garden Decor (solar light title)": ("Garden Decor & Solar Lights", SOLAR),
            "Plant Stands (plant stand title)": ("Plant Stands", STANDS)}


def earlier_asins():
    s = earlier_w12()
    for f in glob.glob("data/raw/helium10/wave3/partA_final/*.csv"):
        s |= set(pd.read_csv(f, usecols=["ASIN"]).ASIN)
    return s


def main():
    rows = []
    for f in sorted(glob.glob(f"{SRC}/w4_cat_*.csv")):
        d = pd.read_csv(f, low_memory=False)
        search = re.sub(r"^w4_cat_\d+_", "", os.path.basename(f)[:-4]).split("__")[0]
        d["search"] = search
        if search in FILTERED:
            sub, keep = FILTERED[search]
            d["sub"] = [sub if s in keep else None for s in d.Subcategory.fillna("")]
        else:
            d["sub"] = [None if s in NOT_GARDEN else search for s in d.Subcategory.fillna("")]
        rows.append(d)
    d = pd.concat(rows, ignore_index=True)
    rev = lambda x: pd.to_numeric(x["ASIN Revenue"].astype(str).str.replace(",", ""), errors="coerce").sum() / 1e7
    n0 = d.ASIN.nunique()
    off = d[d["sub"].isna()].drop_duplicates("ASIN")
    d = d[d["sub"].notna()]
    prev = earlier_asins()
    dup_prev = d[d.ASIN.isin(prev)].drop_duplicates("ASIN")
    d = d[~d.ASIN.isin(prev)].drop_duplicates("ASIN")
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(f"{OUT}/*.csv"):
        os.remove(f)
    for s, g in d.groupby("sub"):
        g.drop(columns=["search", "sub"]).to_csv(f"{OUT}/w4_cat_{s}.csv", index=False)
    print(f"{n0} unique products in; {off.ASIN.nunique()} outside the kept subcategories (Rs {rev(off):.1f} Cr) dropped; "
          f"{len(dup_prev)} already in waves 1-3 (Rs {rev(dup_prev):.1f} Cr) dropped; {len(d)} written to {d['sub'].nunique()} sub-categories")
    print("already counted, by wave 4 sub-category:", dup_prev.groupby("sub").size().sort_values(ascending=False).to_dict())


if __name__ == "__main__":
    main()
