"""One category tree: super-category > category > sub-category, with Amazon and quick commerce linked to it.

The sub-category is our working unit: the 123 Black Box sub-categories of waves 1-4, plus the 14 planned for wave 6.
On top of it:
  * the team's Amazon map (CH dashboard, 'Sub Categories Updated': 281 Amazon sub-categories under 4 primary and 9
    secondary categories) is placed on the tree. A team sub-category is linked to the one of ours that holds most
    of its Amazon revenue in our pulls (product level, via each listing's Amazon category path), or else to a
    category by hand (MANUAL), or marked out of scope.
  * quick commerce is linked two ways: product level (each Blinkit / Zepto / Instamart product -> Amazon leaf -> our
    sub-category, as in the Subcategory Radar), and aisle level (each platform category -> the tree categories its
    products land in, with shares).

    python -m pipeline.category_tree            # writes runs/_category_tree/
"""
import json
import os
import re
import sys

import numpy as np
import pandas as pd

OUT = "runs/_category_tree"
TEAM = os.path.join(OUT, "team_subcategories.csv")
RADAR = "runs/_radar/radar_inputs.csv"
LEAF_MAP = "runs/_taxonomy/leaf_map.csv"
PLATFORMS = ["Blinkit", "Zepto", "Instamart"]

# super-category -> category -> our sub-categories (waves 1-4; wave 6 planned ones marked in WAVE6 below)
TREE = {
    "Kitchen & Dining": {
        "Cookware & Bakeware": ["Cookware Sets", "Kadhais & Woks", "Pressure Cookers", "Tawas & Griddles", "Bakeware"],
        "Tableware & Drinkware": ["Dinner Sets", "Serveware", "Cutlery", "Glasses", "Mugs"],
        "Kitchen Tools": ["Kitchen Tools & Utensils", "Choppers & Graters", "Kitchen Knives"],
        "Kitchen Storage": ["Kitchen Storage Containers", "Spice Racks & Organisers"],
        "Bottles, Flasks & Lunch Boxes": ["Water Bottles", "Flasks & Thermos", "Lunch Boxes"],
    },
    "Home Appliances": {
        "Food Prep Appliances": ["Mixer Grinders", "Hand Blenders", "Juicers"],
        "Cooking & Beverage Appliances": ["Air Fryers", "Oven Toaster Grills", "Toasters", "Sandwich Makers", "Rice Cookers",
                                          "Induction Cooktops", "Gas Stoves", "Electric Kettles", "Coffee Makers",
                                          "Microwave Ovens"],
        "Large Kitchen Appliances": ["Kitchen Chimneys"],
        "Fans, Heating & Cooling": ["Ceiling Fans", "Table & Pedestal Fans", "Room Heaters", "Water Heaters / Geysers",
                                    "Air Coolers"],
        "Air & Water Purification": ["Air Purifiers", "Water Purifiers", "Humidifiers & Dehumidifiers"],
        "Floor & Garment Care": ["Vacuum Cleaners", "Irons"],
    },
    "Furnishings": {
        "Bedding": ["Bedsheets", "Blankets & Dohars", "Comforters & Quilts", "Pillows", "Mattress Protectors", "Mattresses"],
        "Bath & Table Linen": ["Bath Towels", "Table Linen"],
        "Curtains, Rugs & Covers": ["Curtains", "Carpets & Rugs", "Doormats", "Cushion Covers", "Sofa Covers"],
    },
    "Home Improvement & Decor": {
        "Home Decor": ["Wall Decor", "Showpieces & Figurines", "Vases", "Clocks", "Photo Frames", "Decorative Trays & Bowls",
                       "Artificial Flowers", "Candles", "Wallpaper & Wall Stickers"],
        "Lighting": ["LED Bulbs", "Ceiling Lights", "Wall Lamps", "Table Lamps", "Decorative Lamps", "LED Strips",
                     "String & Fairy Lights", "Night Lights"],
        "Festive, Party & Gifting": ["Party Decorations", "Gift Hampers"],
        "Pooja": ["Deity Idols & Frames", "Incense & Dhoop", "Pooja Lamps, Diyas & Bells", "Pooja Mandir & Chowki",
                  "Pooja Supplies", "Pooja Thalis & Sets"],
        "Cleaning Tools": ["Brooms & Dustpans", "Mops & Mopping Supplies", "Squeegees & Wipers", "Scrubs, Sponges & Brushes",
                           "Cleaning Cloths & Dusters", "Cleaning Gloves", "Buckets & Bowls"],
        "Household Consumables & Waste": ["Tissues & Paper Towels", "Foil, Cling Wrap & Baking Paper", "Garbage Bags",
                                          "Dustbins"],
        "Bathroom": ["Bathroom Accessories", "Bathroom Fixtures", "Bathroom Hardware", "Toilet Brushes",
                     "Shower Curtains & Rods"],
        "Laundry & Wardrobe": ["Cloth Drying Stands", "Ironing Boards & Accessories", "Laundry Baskets & Bags", "Hangers",
                               "Clothes Covers & Storage Bags", "Drawer & Wardrobe Organisers"],
        "Home Storage": ["Shelves & Drawer Units", "Shoe Racks", "Storage Boxes & Baskets", "Wall Hooks & Key Holders"],
        "Hardware, Tools & Electricals": ["Cabinet & Furniture Hardware", "Door Hardware & Locks", "Kitchen Fixtures",
                                          "Home Safety & Security", "Hand Tools & Tool Kits", "Power Tools", "Ladders",
                                          "Paint & Painting Tools", "Extension Boards", "Electrical Accessories"],
        "Furniture": ["Study Tables & Laptop Desks", "Study & Office Chairs", "Bean Bags & Poufs", "Side, Coffee & End Tables",
                      "Stools & Folding Chairs", "Kids' Furniture", "Hallway & Entryway Furniture",
                      "Bathroom Cabinets & Furniture", "Kitchen Trolleys & Carts", "Balcony & Outdoor Furniture"],
        "Plants & Planters": ["Live Plants", "Flower Pots & Planters", "Hanging & Railing Planters", "Plant Stands",
                              "Plant Supports & Trellises", "Garden Decor & Solar Lights"],
        "Garden Care": ["Seeds & Bulbs", "Soil, Fertiliser & Plant Care", "Watering Equipment", "Gardening Tools",
                        "Grow Kits & Grow Lights", "Outdoor Pest Control"],
    },
}
WAVE6 = set(json.load(open("runs/_target/waves/wave6_subcats.json")))

# Team sub-categories our pulls hold no revenue for: category on our tree (status 'not pulled'), or None = out of scope
OUT_REASON = {
    "Craft Materials": "craft supplies",
    "Fresh Flowers": "perishable",
}
MANUAL = {
    # appliances
    "Air Conditioners": None, "Parts & Accessories": None, "Extended Warranty": None, "Dishwashers": None,
    "Freezerless Refrigerators": None, "Freezers": None, "Standard Refrigerators": None, "Washing Machines & Dryers": None,
    "Range Cooktops": None, "Wall Ovens": None, "Small Appliance Parts & Accessories": None, "Coffee Maker Parts": None,
    "Air Coolers": "Air Coolers", "Humidifiers": "Humidifiers & Dehumidifiers", "Dehumidifiers": "Humidifiers & Dehumidifiers",
    "Microwave Ovens": "Microwave Ovens",
    "Deodorisers": "Air & Water Purification", "Water Cartridges": "Air & Water Purification",
    "Water Purifier & Accessories": "Air & Water Purification",
    "Pressure Washers": "Floor & Garment Care", "Steam & Window Cleaners": "Floor & Garment Care",
    **{k: "Food Prep Appliances" for k in ["Blenders, Mixers and Food Processors", "Food Processors", "Hand Mixers",
                                            "Juicer Mixer Grinders", "Mills & Grinders", "Mini Food Processors & Choppers",
                                            "Stand Mixers", "Electric Cheese Graters", "Electric Knife Sharpeners",
                                            "Vacuum Sealers", "Vacuum Sealers and Bags", "Pasta Machines",
                                            "Coffee Grinders", "Green Tea Grinders"]},
    **{k: "Cooking & Beverage Appliances" for k in ["Bread Makers", "Bread Makers and Baking Appliances", "Chocolate Fountains",
                                                     "Countertop Cooktops", "Electric Pans and Hot Plates", "Electric Grills",
                                                     "Electric Pots and Soup Kettles", "Electric Pressure, Steam & Slow Cookers",
                                                     "Electric Utensils", "Electric Woks", "Ice Cream Makers", "Popcorn Makers",
                                                     "Roti Makers", "Soup Kettles & Makers", "Specialty Appliances",
                                                     "Waffle Makers & Irons", "Beverage Warmers", "Coffee Maker Accessories",
                                                     "Coffee Roasters", "Kettles & Tea Machines", "Milk Frothers"]},
    # kitchen
    **{k: "Tableware & Drinkware" for k in ["Drink Stirrers", "Iced Tea Pitchers", "Mug and Cup Covers", "Tea Accessories",
                                             "Tea Presses", "Turkish Coffeepots", "Stovetop Espresso Pots", "Bar Accessories",
                                             "Kids' Tableware"]},
    **{k: "Cookware & Bakeware" for k in ["Cookware", "Cookware Accessories", "Specialty Cookware", "Steamers & Idli Makers",
                                           "Microwave Cookers"]},
    **{k: None for k in ["Au Gratin Dishes", "Couscoussiers", "Terrines", "Reusable Papillote Containers", "Jubako",
                         "Morio ke and Moridai", "Makisu", "Oshibori Trays", "Tokoroten Makers"]},
    **{k: "Kitchen Storage" for k in ["Kitchen Storage & Containers", "Cereal Dispensers", "Food Storage",
                                       "Kitchen Storage Accessories", "Kitchen Storage and Organisation Sets",
                                       "Vertical Plate Holders"]},
    "Travel and To-Go Drinkware": "Bottles, Flasks & Lunch Boxes",
    **{k: "Kitchen Tools" for k in ["Cutting Boards, Mats and Sets", "Measuring Spoons", "Measuring Tools and Scales",
                                     "Pizza and Pasta Tools", "Salad Tools and Spinners", "Skewers", "Straw Dispensers",
                                     "Sugar Shakers", "Vegetable Cutter Molds", "Vegetable Mills", "Whipped Cream Dispensers"]},
    # furnishing, decor, lighting
    "Fresh Flowers": None,
    "Diwan Cover Sets": "Curtains, Rugs & Covers", "Fabric": None, "Inflatable Beds": "Bedding",
    "Pillows & Accessories": "Pillows",
    **{k: "Home Decor" for k in ["Ashtrays", "Children's Room Décor", "Decorative Memo Boards",
                                  "Decorative Pebbles & Vase Fillers", "Decorative Stickers", "Draft Stoppers", "Dream Catchers",
                                  "Dried & Preserved Flora", "Indoor Fountains", "Magnets", "Mirrors", "Money Boxes",
                                  "Signs & Plaques", "Wind Chimes"]},
    "Ceiling-Mounted Lights": "Ceiling Lights",
    **{k: "Lighting" for k in ["Clip Lights", "Lamp Bases", "Lamp Shades", "Tube Lights & Battens", "Under-Cabinet Lights"]},
    # home care
    "Kitchen & Bath Fixtures": "Bathroom Fixtures",
    **{k: "Home Storage" for k in ["Holiday Decor Storage", "Home Office Storage", "Storage", "Storage Lockers",
                                    "Utility Shelves"]},
    # furniture (wave 6 covers the light pieces; the rest is not pulled)
    "Furniture Warranties": None, "Kids' Furniture": "Kids' Furniture", "Bathroom Furniture": "Bathroom Cabinets & Furniture",
    "Hallway Furniture": "Hallway & Entryway Furniture", "Garden & Outdoor Furniture": "Balcony & Outdoor Furniture",
    "Study & Home Office Furniture": "Study Tables & Laptop Desks", "Home Office Furniture": "Study & Office Chairs",
    "Kitchen Furniture": "Kitchen Trolleys & Carts",
    **{k: "Furniture" for k in ["Bedroom Furniture", "Dining Room Furniture", "Home Bar Furniture",
                                 "Home Entertainment Furniture", "Living Room Furniture", "Seating Furniture",
                                 "Storage Furniture"]},
}


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower().replace("&", "and").replace("é", "e"))


def tree_frame():
    rows = [dict(super_category=s, category=c, sub_category=sc, order=i)
            for i, (s, c, sc) in enumerate((s, c, sc) for s, cats in TREE.items() for c, subs in cats.items() for sc in subs)]
    t = pd.DataFrame(rows)
    dup = t.sub_category[t.sub_category.duplicated()]
    if len(dup):
        raise SystemExit(f"sub-category in two places: {list(dup)}")
    return t


def team_links(a, t):
    """Team sub-category -> our sub-category by Amazon revenue in our pulls (listing's Amazon path)."""
    team = pd.read_csv(TEAM)
    tn = {_norm(x): x for x in team.team_subcategory}
    lm = pd.read_csv(LEAF_MAP)
    path = lm.drop_duplicates("amazon_leaf").set_index("amazon_leaf").path

    def team_of(leaf):
        p = path.get(leaf)
        for n in [leaf] + (list(reversed(str(p).split(" > "))) if isinstance(p, str) else []):
            if _norm(n) in tn:
                return tn[_norm(n)]
        return None

    a = a.assign(team_sub=a.Subcategory.map({l: team_of(l) for l in a.Subcategory.dropna().unique()}))
    x = a[a.team_sub.notna()].groupby(["team_sub", "sub_category"])["ASIN Revenue"].sum().reset_index()
    x["share"] = x["ASIN Revenue"] / x.groupby("team_sub")["ASIN Revenue"].transform("sum")
    x = x.sort_values(["team_sub", "ASIN Revenue"], ascending=[True, False])
    best = x.drop_duplicates("team_sub").set_index("team_sub")
    also = x[x.share >= 0.05].groupby("team_sub").apply(
        lambda g: "; ".join(f"{r.sub_category} {r.share:.0%}" for r in g.itertuples()), include_groups=False)
    cat_of = t.set_index("sub_category").category
    sup_of = t.drop_duplicates("category").set_index("category").super_category
    sub_of_cat = {c: c for c in t.category}
    rows = []
    for r in team.itertuples():
        d = dict(team_primary=r.team_primary, team_secondary=r.team_secondary, amazon_category=r.amazon_category,
                 team_subcategory=r.team_subcategory)
        if r.team_subcategory in best.index and best.loc[r.team_subcategory, "ASIN Revenue"] > 0:
            b = best.loc[r.team_subcategory]
            d.update(sub_category=b.sub_category, link="revenue in our pulls", our_revenue_month=round(b["ASIN Revenue"]),
                     share_in_top=round(b.share, 3), split=also.get(r.team_subcategory, ""))
        elif r.amazon_category in OUT_REASON:
            d.update(link="out of scope", note=OUT_REASON[r.amazon_category])
        elif r.team_subcategory in MANUAL:
            m = MANUAL[r.team_subcategory]
            if m is None:
                d.update(link="out of scope", note="white goods, parts, warranties or niche (near-zero India sales)")
            elif m in cat_of.index:
                d.update(sub_category=m, link="by hand (no revenue in our pulls)")
            elif m in sub_of_cat:
                d.update(category=m, link="by hand (not pulled)")
            else:
                raise SystemExit(f"MANUAL target not on the tree: {m}")
        else:
            d.update(link="UNPLACED")
        rows.append(d)
    m = pd.DataFrame(rows)
    m["category"] = m.category.fillna(m.sub_category.map(cat_of)) if "category" in m else m.sub_category.map(cat_of)
    m["super_category"] = m.category.map(sup_of)
    m.loc[m.link == "out of scope", ["super_category", "category"]] = ["Out of scope", "Out of scope"]
    m["status"] = np.select([m.link == "out of scope", m.sub_category.isin(WAVE6), m.link.str.startswith("by hand (not"),
                             m.link == "revenue in our pulls"],
                            ["out of scope", "wave 6 (planned)", "not pulled", "covered"], "covered (no revenue)")
    cols = ["super_category", "category", "sub_category", "status", "team_primary", "team_secondary", "amazon_category",
            "team_subcategory", "link", "our_revenue_month", "share_in_top", "split", "note"]
    return m.reindex(columns=cols)


def leaf_categories(team):
    """Amazon leaf -> tree category, through the team sub-category it sits under (deepest node first)."""
    on = team[team.category.notna() & (team.category != "Out of scope")]
    cat = {_norm(r.team_subcategory): r.category for r in on.itertuples()}
    paths = {}
    for f, lc, pc in ((LEAF_MAP, "amazon_leaf", "path"), ("runs/_taxonomy/amazon_leaves.csv", "amazon_leaf", "amazon_path")):
        d = pd.read_csv(f)
        for leaf, path in zip(d[lc], d[pc]):
            if isinstance(path, str) and path:
                paths.setdefault(leaf, path)
    out = {}
    for leaf in set(paths) | set(pd.read_csv("runs/_taxonomy/amazon_leaves.csv").amazon_leaf):
        for n in [leaf] + list(reversed(str(paths.get(leaf, "")).split(" > "))):
            if _norm(n) in cat:
                out[leaf] = cat[_norm(n)]
                break
    return pd.Series(out)


def main():
    from pipeline.subcat_radar import load_amazon, load_qcom
    os.makedirs(OUT, exist_ok=True)
    t = tree_frame()
    r = pd.read_csv(RADAR).set_index("subcategory")
    ours = set(r.index)
    missing = ours - set(t.sub_category)
    if missing:
        raise SystemExit(f"radar sub-categories not on the tree: {sorted(missing)}")
    t["status"] = np.where(t.sub_category.isin(ours), "covered", np.where(t.sub_category.isin(WAVE6), "wave 6 (planned)", "?"))
    t["wave_group"] = t.sub_category.map(r.group)
    t["amazon_cr"] = t.sub_category.map(r.amazon_revenue) / 1e7
    for pl in PLATFORMS:
        t[pl.lower() + "_cr"] = t.sub_category.map(r[pl.lower() + "_revenue"]) / 1e7
    t["qcom_cr"] = t[[pl.lower() + "_cr" for pl in PLATFORMS]].sum(axis=1, min_count=1)
    t["total_cr"] = t[["amazon_cr", "qcom_cr"]].sum(axis=1, min_count=1)
    t["radar_tier"] = t.sub_category.map(r.get("tier")) if "tier" in r else np.nan

    a = load_amazon()
    team = team_links(a, t)
    tl = team[team.sub_category.notna()].groupby("sub_category").team_subcategory.apply("; ".join)
    t["team_subcategories"] = t.sub_category.map(tl)

    # quick commerce: product level -> our sub-category; aisle level -> categories
    _, cov, _, p = load_qcom(a, products=True)
    p = p.merge(t[["sub_category", "category", "super_category"]], on="sub_category", how="left")
    p["link"] = np.where(p.sub_category.notna(), "sub-category", None)
    # category-level fallback: a product matched to an Amazon leaf outside our sub-categories (container lids, saucepans)
    # goes to the category of the team sub-category its leaf sits under in Amazon's tree
    lc = leaf_categories(team)
    fb = p.category.isna() & p.method.isin(["rule", "model"]) & p.amazon_leaf.isin(lc.index)
    p.loc[fb, "category"] = p.loc[fb, "amazon_leaf"].map(lc)
    p.loc[fb, "super_category"] = p.loc[fb, "category"].map(t.drop_duplicates("category").set_index("category").super_category)
    p.loc[fb, "link"] = "category (Amazon leaf outside our sub-categories)"
    # common aisles: name rules and aisle defaults place what the matcher could not (pipeline/qcom_common_aisles.py)
    from pipeline.qcom_common_aisles import assign
    p = assign(p, t.drop_duplicates("category").set_index("category").super_category.to_dict())
    aisle = p.groupby(["Platform", "Category"]).agg(products=("Product ID", "size"), sales_cr=("sales", "sum")).reset_index()
    aisle["sales_cr"] /= 1e7
    m = p[p.category.notna()].groupby(["Platform", "Category", "category"]).sales.sum().reset_index()
    m["sales_cr"] = m.sales / 1e7
    m["share"] = m.sales / m.groupby(["Platform", "Category"]).sales.transform("sum")
    m = m.sort_values(["Platform", "Category", "sales"], ascending=[True, True, False])
    top = m.drop_duplicates(["Platform", "Category"]).set_index(["Platform", "Category"])
    split = m[m.share >= 0.05].groupby(["Platform", "Category"]).apply(
        lambda g: "; ".join(f"{x.category} {x.share:.0%}" for x in g.itertuples()), include_groups=False)
    mapped = p[p.category.notna()].groupby(["Platform", "Category"]).sales.sum() / 1e7
    aisle = aisle.set_index(["Platform", "Category"])
    aisle["mapped_cr"] = mapped
    aisle["mapped_pct"] = (aisle.mapped_cr / aisle.sales_cr * 100).round(1)
    aisle["main_category"] = top.category
    aisle["main_share_of_mapped"] = top.share.round(3)
    aisle["super_category"] = aisle.main_category.map(t.drop_duplicates("category").set_index("category").super_category)
    aisle["split"] = split
    aisle = aisle.reset_index().rename(columns={"Platform": "platform", "Category": "aisle"}).sort_values(
        ["platform", "sales_cr"], ascending=[True, False])
    al = (m[m.share >= 0.05].assign(lab=lambda d: d.Platform + ": " + d.Category).groupby("category").lab.apply("; ".join))
    cat = (t.groupby(["super_category", "category"], sort=False)
           .agg(sub_categories=("sub_category", "size"), covered=("status", lambda s: (s == "covered").sum()),
                amazon_cr=("amazon_cr", "sum"), blinkit_cr=("blinkit_cr", "sum"), zepto_cr=("zepto_cr", "sum"),
                instamart_cr=("instamart_cr", "sum"), qcom_cr=("qcom_cr", "sum"), total_cr=("total_cr", "sum")).reset_index())
    # quick commerce per category from products: sub-category links plus category-only links
    pc = p[p.category.notna()].pivot_table(index="category", columns="Platform", values="sales", aggfunc="sum") / 1e7
    for pl in PLATFORMS:
        cat[pl.lower() + "_cr"] = cat.category.map(pc[pl]) if pl in pc else np.nan
    cat["qcom_cr"] = cat[[pl.lower() + "_cr" for pl in PLATFORMS]].sum(axis=1, min_count=1)
    cat["qcom_category_only_cr"] = cat.category.map(p[p.link.astype(str).str.startswith("category")].groupby("category").sales.sum() / 1e7)
    cat["total_cr"] = cat[["amazon_cr", "qcom_cr"]].sum(axis=1, min_count=1)
    cat["qcom_aisles"] = cat.category.map(al)
    tc = team.groupby("category").size()
    cat["team_subcategories"] = cat.category.map(tc).fillna(0).astype(int)
    sup = cat.groupby("super_category", sort=False)[["sub_categories", "covered", "amazon_cr", "qcom_cr", "total_cr",
                                                     "team_subcategories"]].sum().reset_index()
    sup["categories"] = sup.super_category.map(cat.groupby("super_category").size())

    rnd = lambda d: d.round({c: 2 for c in d.columns if c.endswith("_cr")})
    # top brands per sub-category from the same product rows the Radar scores (not the screened brands' run snapshots)
    b = a[~a.generic].groupby(["sub_category", "brand"])["ASIN Revenue"].sum().reset_index()
    b["share"] = b["ASIN Revenue"] / b.sub_category.map(a.groupby("sub_category")["ASIN Revenue"].sum())
    b = b.sort_values(["sub_category", "ASIN Revenue"], ascending=[True, False]).groupby("sub_category").head(10)
    b["rank"] = b.groupby("sub_category").cumcount() + 1
    b.assign(amazon_cr=b["ASIN Revenue"] / 1e7)[["sub_category", "rank", "brand", "amazon_cr", "share"]].round(
        {"amazon_cr": 3, "share": 4}).to_csv(os.path.join(OUT, "sub_top_brands.csv"), index=False)
    rnd(t.drop(columns="order")).to_csv(os.path.join(OUT, "tree.csv"), index=False)
    rnd(cat).to_csv(os.path.join(OUT, "categories.csv"), index=False)
    rnd(sup).to_csv(os.path.join(OUT, "super_categories.csv"), index=False)
    team.to_csv(os.path.join(OUT, "team_subcategory_map.csv"), index=False)
    rnd(aisle).to_csv(os.path.join(OUT, "qcom_aisle_map.csv"), index=False)
    p.assign(sales_cr=p.sales / 1e7)[["Platform", "Product ID", "name", "Category", "amazon_leaf", "method", "link",
                                      "sub_category", "category", "super_category", "common_aisle", "common_how", "sales_cr"]].rename(
        columns={"Category": "aisle"}).round({"sales_cr": 4}).to_csv(os.path.join(OUT, "qcom_products.csv.gz"), index=False)

    print(f"tree: {len(sup)} super-categories, {len(cat)} categories, {len(t)} sub-categories "
          f"({(t.status == 'covered').sum()} covered, {(t.status != 'covered').sum()} wave 6)")
    print(f"team map: {len(team)} rows; " + ", ".join(f"{k} {v}" for k, v in team.status.value_counts().items()))
    if (team.link == "UNPLACED").any():
        print("UNPLACED:", list(team.loc[team.link == "UNPLACED", "team_subcategory"]))
    q_tot = aisle.sales_cr.sum()
    print(f"quick commerce: Rs {q_tot:.0f} Cr a month in {len(aisle)} aisles; on the tree Rs {aisle.mapped_cr.sum():.0f} Cr "
          f"({aisle.mapped_cr.sum() / q_tot:.0%}; sub-category level Rs {p.loc[p.link == 'sub-category', 'sales'].sum() / 1e7:.0f} Cr)")
    print(sup.to_string(index=False))


if __name__ == "__main__":
    sys.exit(main())
