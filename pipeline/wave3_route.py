"""Wave 3 Black Box category files -> one clean file per sub-category.

    python -m pipeline.wave3_route    # reads data/raw/helium10/wave3/partA/w3_cat_*.csv, writes .../partA_final/

Keyword searches and whole parent nodes are routed by Amazon's own Subcategory column; anything outside
the allow-lists is dropped. Products already counted in wave 1 or wave 2 category files are dropped
(earlier wave keeps them), and within wave 3 each product is counted once (first sub-category in ORDER).
"""
import glob
import os

import pandas as pd

SRC, OUT = "data/raw/helium10/wave3/partA", "data/raw/helium10/wave3/partA_final"
FILE_KW = {  # source search -> the pooja sub-category its generic rows belong to
    "Incense & Dhoop": "Incense & Dhoop", "Pooja Thalis & Sets": "Pooja Thalis & Sets",
    "Pooja Mandir & Chowki": "Pooja Mandir & Chowki", "Pooja Lamps, Diyas & Bells": "Pooja Lamps, Diyas & Bells",
    "Pooja Supplies": "Pooja Supplies", "Deity Idols & Frames": "Deity Idols & Frames"}
SUB_FIXED = {  # Amazon subcategory -> our sub-category, whatever search found it
    "Incense Sticks": "Incense & Dhoop", "Incense Holders": "Incense & Dhoop", "Home Fragrance Accessories": "Incense & Dhoop",
    "Home Temple": "Pooja Mandir & Chowki",
    "Idols & Figurines": "Deity Idols & Frames", "Figurines": "Deity Idols & Frames",
    "Wicks": "Pooja Supplies",
    "Dustbin Bags": "Garbage Bags", "Waste & Recycling": "Dustbins", "Recycling Bins": "Dustbins", "In-Home Compost Bins": "Dustbins",
    "Standing Dry Racks": "Cloth Drying Stands", "Hanging Dry Racks": "Cloth Drying Stands", "Wall-Mounted Dry Racks": "Cloth Drying Stands",
    "Clothes Drying Racks": "Cloth Drying Stands", "Clotheslines": "Cloth Drying Stands", "Clothes Pegs": "Cloth Drying Stands",
    "Laundry Baskets": "Laundry Baskets & Bags", "Laundry Bins": "Laundry Baskets & Bags", "Pop-Up Laundry Hampers": "Laundry Baskets & Bags",
    "Laundry Organization": "Laundry Baskets & Bags",
    "Ironing Boards": "Ironing Boards & Accessories", "Ironing Accessories": "Ironing Boards & Accessories",
    "Ironing Board Covers": "Ironing Boards & Accessories"}
SUB_BY_SEARCH = {  # generic Amazon subcategories kept only for these searches (routed to the search's sub-category)
    "Pooja Supplies": set(FILE_KW), "Home & Décor": set(FILE_KW) - {"Incense & Dhoop"}, "Home Fragrance": {"Incense & Dhoop", "Pooja Supplies"},
    "Decorative Accessories": {"Pooja Mandir & Chowki"}, "Bells": {"Pooja Lamps, Diyas & Bells", "Pooja Mandir & Chowki"},
    "Decorative Bowls": {"Pooja Lamps, Diyas & Bells"}, "Tealight Candle Holders": {"Pooja Lamps, Diyas & Bells"},
    "Candle Lights": {"Pooja Lamps, Diyas & Bells"}, "Home Fragrance Lamps": {"Pooja Lamps, Diyas & Bells", "Pooja Supplies"},
    "Decorative Trays": {"Pooja Thalis & Sets"}, "Serving Trays": {"Pooja Thalis & Sets"}, "Decorative Plates": {"Pooja Thalis & Sets"},
    "Serving Trays, Dishes & Platters": {"Pooja Thalis & Sets"}, "Wall Sculptures": {"Deity Idols & Frames"},
    "Home Storage & Organisation": {"Shoe Racks"}, "Slipper Racks": {"Shoe Racks"},
    "Baking Tools & Accessories": {"Foil, Cling Wrap & Baking Paper"}, "Parchment Paper": {"Foil, Cling Wrap & Baking Paper"},
    "Food Storage": {"Foil, Cling Wrap & Baking Paper"}, "Food and Sandwich Bags": {"Foil, Cling Wrap & Baking Paper"},
    "Food Covers": {"Foil, Cling Wrap & Baking Paper"}}
KEYWORD_SEARCHES = set(FILE_KW) | {"Dustbins + Garbage Bags", "Laundry Baskets & Bags", "Shoe Racks", "Foil, Cling Wrap & Baking Paper"}

BATH_HW = {"Bathroom Shelves", "Racks & Holders", "Soap Holders & Dispensers", "Drain Strainers", "Toilet Paper Holders",
           "Bath Towel Hooks", "Towel Racks", "Bathroom Hardware", "Bathroom Fixture Hardware Parts", "Shower Mounting Brackets",
           "Shaving Mirrors", "Hand Dryers", "Towel Bars", "Towel Rings", "Robe Hooks"}
PARENT_SEARCH = {  # whole-node searches split by Amazon subcategory: search -> {subcategory: our sub-category, "*": default}
    "Bathroom Accessories + Toilet Brushes + Shower Curtains": {
        "Toilet Brushes & Holders": "Toilet Brushes", "Shower Curtains": "Shower Curtains & Rods",
        "Shower Curtain Rods": "Shower Curtains & Rods", "First Aid & Medical Cabinets": None, "*": "Bathroom Accessories"},
    "Bathroom Fixtures": {**{k: "Bathroom Hardware" for k in BATH_HW}, "*": "Bathroom Fixtures"},
    "Bathroom Hardware": {"*": "Bathroom Hardware"},
    "Garbage Bags + Foil & Cling Wrap": {
        "Plastic Wrap": "Foil, Cling Wrap & Baking Paper", "Aluminium Foil": "Foil, Cling Wrap & Baking Paper",
        "Food Bags & Sealer Rolls": "Foil, Cling Wrap & Baking Paper", "Papers, Wraps & Bags": "Foil, Cling Wrap & Baking Paper",
        "Paper Towels": "Tissues & Paper Towels", "Toilet Tissue": "Tissues & Paper Towels", "Box Tissues": "Tissues & Paper Towels",
        "Facial Tissue": "Tissues & Paper Towels", "Pocket Tissues": "Tissues & Paper Towels", "Table Napkins": "Tissues & Paper Towels",
        "Towelettes": "Tissues & Paper Towels", "*": None}}
POOJA_TITLE = [  # Amazon's Health & Personal Care > Pooja Supplies node, routed by title (first match wins)
    ("Incense & Dhoop", r"agarbatt|incense|dhoop|dhup|sambrani|loban|guggal"),
    ("Pooja Thalis & Sets", r"thali"),
    ("Pooja Mandir & Chowki", r"mandir|chowki|chauki|temple|singhasan|sinhasan"),
    ("Deity Idols & Frames", r"idol|murti|statue|photo frame|god frame"),
    ("Pooja Lamps, Diyas & Bells", r"diya|deepak|diyas|\bbell|ghanti|kalash|shankh|kapoor dani|camphor holder|aarti|akhand|lamp"),
    ("Pooja Supplies", r".")]


def earlier_asins():
    fs = glob.glob("data/raw/helium10/wave1/**/*.csv", recursive=True) + glob.glob("data/raw/helium10/wave2/partA_bands/*.csv") \
        + glob.glob("data/raw/helium10/wave2/partA_bands2/*.csv") + glob.glob("data/raw/helium10/wave2/final/*.csv")
    s = set()
    for f in fs:
        try:
            s |= set(pd.read_csv(f, usecols=["ASIN"]).ASIN)
        except Exception:
            pass
    return s


def main():
    rows = []
    for f in sorted(glob.glob(f"{SRC}/w3_cat_*.csv")):
        d = pd.read_csv(f, low_memory=False)
        d["search"] = os.path.basename(f).split("__")[0][7:]
        rows.append(d)
    d = pd.concat(rows, ignore_index=True)
    d["Category"] = d.Category.fillna("")
    d["Subcategory"] = d.Subcategory.fillna("")

    import re

    def route(r):
        if r.search in PARENT_SEARCH:
            m = PARENT_SEARCH[r.search]
            return m.get(r.Subcategory, m["*"])
        if r.search == "Pooja":
            t = str(r.Title).lower()
            return next(s for s, pat in POOJA_TITLE if re.search(pat, t))
        if r.search not in KEYWORD_SEARCHES:
            return r.search  # clean category node
        if r.Subcategory in SUB_FIXED:
            return SUB_FIXED[r.Subcategory]
        ok = SUB_BY_SEARCH.get(r.Subcategory, set())
        return r.search if r.search in ok else None

    d["sub"] = d.apply(route, axis=1)
    n0 = len(d.drop_duplicates("ASIN"))
    d = d[d["sub"].notna()]
    prev = earlier_asins()
    before = d.ASIN.nunique()
    dup_prev = d[d.ASIN.isin(prev)]
    d = d[~d.ASIN.isin(prev)]
    d = d.drop_duplicates("ASIN")  # first occurrence wins (file order: pooja keyword files, then nodes)
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(f"{OUT}/*.csv"):
        os.remove(f)
    for s, g in d.groupby("sub"):
        g.drop(columns=["search", "sub"]).to_csv(f"{OUT}/w3_cat_{s}.csv", index=False)
    rev = lambda x: pd.to_numeric(x["ASIN Revenue"].astype(str).str.replace(",", ""), errors="coerce").sum() / 1e7
    print(f"{n0} unique products in; {before} kept by routing; {dup_prev.ASIN.nunique()} already in waves 1-2 "
          f"(Rs {rev(dup_prev.drop_duplicates('ASIN')):.1f} Cr) dropped; {len(d)} written to {d['sub'].nunique()} sub-categories")
    print(dup_prev.drop_duplicates("ASIN").groupby("sub").size().sort_values(ascending=False).head(8).to_dict())


if __name__ == "__main__":
    main()
