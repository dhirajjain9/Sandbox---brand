"""Wave 6 (light Furniture, Mattresses, Air Coolers, Humidifiers, Microwaves) Black Box files -> one file per sub-category.

    python -m pipeline.wave6_route    # reads data/raw/helium10/wave6/partA/w6_cat_NN_<sub-category>.csv, writes .../partA_final/

File numbers follow w6_partA_log.tsv (runs/_target/waves/wave6_partA_log.tsv). Files 3-6 were a mixed search (a
category-picker error) and are dropped; Bean Bags and Side Tables were re-pulled cleanly (files 7-9). Amazon's own
Subcategory column then removes what the run sheet keeps out:
- Stools & Folding Chairs: the Living Room Chairs node brings recliners, armchairs, rocking and tub chairs (sofa-type
  seating, out of scope) - dropped; Stools found among the office chairs (file 2) move here.
- Kitchen Trolleys & Carts: dining sets, chairs, tables and benches (out of scope) - dropped.
- Hallway & Entryway Furniture: shoe racks (Amazon's "Home Storage & Organisation" there) and doormats move to the
  existing Shoe Racks (wave 3) and Doormats (wave 2) sub-categories; the ones already there are dropped as duplicates.
- Bathroom Cabinets & Furniture: towel racks and corner shelves move to Bathroom Hardware (wave 3), duplicates dropped.
- Balcony & Outdoor Furniture: decorative pillows, cushions, cushion covers, tablecloths - dropped (as the Chrome
  session's own summary did).
Part B: of the household consumables (wave6_partB_log.tsv) only Outdoor Pest Control is in scope (user, 7 Dec: home;
laundry, cleaners, dishwashing, indoor pest control kept out). Its 10 price-band files (B06 + B06c) form the
"Outdoor Pest Control" sub-category (Garden Care on the tree).
Products already counted in waves 1-4 are dropped (the earlier wave keeps them); within wave 6 each product counts once.
"""
import glob
import os
import re

import pandas as pd

from pipeline.wave4_route import earlier_asins as earlier_w123

SRC, OUT = "data/raw/helium10/wave6/partA", "data/raw/helium10/wave6/partA_final"
PARTB = {"Outdoor Pest Control": ["data/raw/helium10/wave6/partB/w6_B_*_Outdoor Pest Control.csv",
                                  "data/raw/helium10/wave6/partB/w6_B_*_B06c_*.csv"]}
DROP = {
    "Stools & Folding Chairs": {"Recliners", "Armchairs", "Rocking Chairs", "Tub Chairs"},
    "Kitchen Trolleys & Carts": {"Dining Room Sets", "Dining Chairs", "Dining Tables", "Benches"},
    "Balcony & Outdoor Furniture": {"Decorative Pillows", "Patio Cushions", "Cushion Covers", "Tablecloths"},
}
MOVE = {("Study & Office Chairs", "Stools"): "Stools & Folding Chairs",
        # shoe racks and doormats found in the Hallway node join the existing sub-categories (only those not already there)
        ("Hallway & Entryway Furniture", "Home Storage & Organisation"): "Shoe Racks",
        ("Hallway & Entryway Furniture", "Doormats"): "Doormats",
        ("Bathroom Cabinets & Furniture", "Towel Racks"): "Bathroom Hardware",
        ("Bathroom Cabinets & Furniture", "Corner Shelves"): "Bathroom Hardware"}


def earlier_asins():
    s = earlier_w123()
    for f in glob.glob("data/raw/helium10/wave4/partA_final/*.csv"):
        s |= set(pd.read_csv(f, usecols=["ASIN"]).ASIN)
    return s


def main():
    rows = []
    for f in sorted(glob.glob(f"{SRC}/w6_cat_*.csv")):
        n, sub = re.match(r"w6_cat_(\d+)_(.+)\.csv", os.path.basename(f)).groups()
        if sub == "MIXED":
            continue
        d = pd.read_csv(f, low_memory=False)
        sc = d.Subcategory.fillna("")
        d["sub"] = [MOVE.get((sub, s), None if s in DROP.get(sub, ()) else sub) for s in sc]
        rows.append(d)
    for sub, pats in PARTB.items():
        for f in sorted(f for p in pats for f in glob.glob(p)):
            d = pd.read_csv(f, low_memory=False)
            d["sub"] = sub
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
        g.drop(columns=["sub"]).to_csv(f"{OUT}/w6_cat_{s}.csv", index=False)
    print(f"{n0} unique products in; {off.ASIN.nunique()} outside scope (Rs {rev(off):.1f} Cr) dropped; "
          f"{len(dup_prev)} already in waves 1-4 (Rs {rev(dup_prev):.1f} Cr) dropped; {len(d)} written to {d['sub'].nunique()} sub-categories")
    print("already counted, by wave 6 sub-category:", dup_prev.groupby("sub").size().sort_values(ascending=False).to_dict())
    for s, g in d.groupby("sub"):
        print(f"  {s}: {len(g)} products, Rs {rev(g):.1f} Cr")


if __name__ == "__main__":
    main()
