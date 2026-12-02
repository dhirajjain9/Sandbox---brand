"""Our standard category tree for Indian home & kitchen brands: Amazon India's browse tree as the backbone,
Helium 10 Black Box leaves and quick-commerce products placed on it.

    python -m pipeline.taxonomy build                 # write everything below and print the coverage report
    python -m pipeline.taxonomy build --refresh-keepa # also re-read the Keepa Product Finder exports (slow, ~3 min)
    python -m pipeline.taxonomy check --n 30          # print random leaf_map and qcom_on_tree rows for a spot check

Inputs (all on disk, no API calls):
- runs/_taxonomy/keepa_in_tree.jsonl (Keepa category_lookup crawl, depth 1-4; Home Improvement to depth 3),
  frontier.json (IDs not looked up), truncated_children.json (child lists cut at 50)
- runs/_taxonomy/amazon_leaves.csv and the raw Black Box CSVs (via pipeline.qcom_to_amazon.load_amazon)
- data/raw/keepa/**/*.xlsx Product Finder exports: ASIN -> "Categories: Tree" (cached in keepa_asin_paths.csv),
  used to disambiguate and to place leaves deeper than the crawl
- runs/_taxonomy/qcom_amazon_match.csv, data/raw/gobblecube/rca_JulOct.csv.gz, runs/_qcom/qcom_brand_sales.csv
- runs/_categories/category_market.csv (wave category view; shown alongside where names line up)

Outputs (runs/_taxonomy/):
- tree.csv: one row per Amazon node (group = depth-1 branch, subcategory = depth 2, category = depth 3)
- leaf_map.csv: Black Box leaf -> tree node, with match_type / reason / candidates
- qcom_on_tree.csv: quick-commerce products with their tree node and Sep-Oct 2026 average monthly sales (Rs lakh)
- overlaps.csv: candidate merges of Amazon leaves that look like the same thing
- review_table.csv: sign-off table, one row per (group, subcategory, category)
- qcom_unplaced.csv: quick-commerce sales that could not be placed, by platform and platform category
- gaps.csv: Amazon and quick-commerce sales not on the tree, by reason

Placement rules for a Black Box leaf (first that applies):
1. exact name (case/accents/punctuation ignored) at one node of the leaf's Amazon root (Home & Kitchen branches vs
   Home Improvement); several nodes -> disambiguated by root, then by the ASINs' Keepa paths; else provisionally at
   the largest node and flagged "exact name ambiguous" with all candidates.
2. normalised name (singular/plural, "&"/"and", word order), same disambiguation.
3. ASIN paths: the leaf's ASINs' Keepa category trees agree (>= 50%, >= 3 ASINs) on a node of the crawled tree.
4. parent inferred: the leaf's head noun matches one node whose children were not crawled (depth-5 children, or
   Home Improvement depth 4) -> placed under that node.
5. MANUAL: a few large leaves placed by judgment (listed below).
Otherwise not placed, with a reason: non-home root, Outdoor Living not crawled, Home Improvement depth 4 not crawled,
deeper than depth 4, generic (no sub-category), unknown.
"""
import argparse
import glob
import json
import re
import sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

D = "runs/_taxonomy/"
TREE_SRC = D + "keepa_in_tree.jsonl"
FRONTIER = D + "frontier.json"
TRUNC = D + "truncated_children.json"
LEAVES = D + "amazon_leaves.csv"
MATCH = D + "qcom_amazon_match.csv"
ASIN_PATHS = D + "keepa_asin_paths.csv"
QCOM_SRC = "data/raw/gobblecube/rca_JulOct.csv.gz"
QCOM_SIZES = "runs/_qcom/qcom_brand_sales.csv"
WAVE_VIEW = "runs/_categories/category_market.csv"
MONTHS = ["2026-09", "2026-10"]
LOW_CONF = 0.55
HOME_ROOTS = {"Home & Kitchen", "Home Improvement"}

# Placed by judgment: Black Box leaf -> tree path (the leaf sits below that node or is its Black Box name).
MANUAL = {
    "Dinner Sets": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Dinnerware",
    "Teacups, Mugs & Saucers": "Kitchen & Dining > Tableware > Glassware & Drinkware > Cups, Mugs & Saucers",
    "Cups & Mugs": "Kitchen & Dining > Tableware > Glassware & Drinkware > Cups, Mugs & Saucers",
    "Mug Sets": "Kitchen & Dining > Tableware > Glassware & Drinkware > Cups, Mugs & Saucers",
    "Cup & Saucer Sets": "Kitchen & Dining > Tableware > Glassware & Drinkware > Cups, Mugs & Saucers",
    "Serving Trays": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Serveware",
    "Serving Trays, Dishes & Platters": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Serveware",
    "Serving Casseroles & Tureens": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Serveware",
    "Serving Bowls": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Serveware",
    "Serving Dish Covers": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Serveware",
    "Jugs": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Serveware",
    "Drink Servers": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Serveware",
    "Kitchen Knives": "Kitchen & Dining > Kitchen Tools > Kitchen Knives & Accessories",
    "Paring & Peeling Knives": "Kitchen & Dining > Kitchen Tools > Kitchen Knives & Accessories",
    "Baking Tools & Accessories": "Kitchen & Dining > Bakeware",
    "Chocolate Moulds": "Kitchen & Dining > Bakeware",
    "Cake Making Supplies": "Kitchen & Dining > Bakeware",
    "Loaf Pans": "Kitchen & Dining > Bakeware",
    "Stir-Fry Pans": "Kitchen & Dining > Cookware > Pots & Pans",
    "Gas Lighters": "Kitchen & Dining > Kitchen Tools",
    "Peelers": "Kitchen & Dining > Kitchen Tools",
    "Food Strainers": "Kitchen & Dining > Kitchen Tools > Strainers & Sieves",
    "Mandolines": "Kitchen & Dining > Kitchen Tools",
    "Fruit Slicers": "Kitchen & Dining > Kitchen Tools",
    "Oil Sprayers": "Kitchen & Dining > Kitchen Tools",
    "Measuring Spoon Sets": "Kitchen & Dining > Kitchen Tools",
    "Pour Spouts": "Kitchen & Dining > Kitchen Tools",
    "Container Sets": "Kitchen & Dining > Kitchen Storage & Containers",
    "Gas Stove Replacement Parts": "Kitchen & Dining > Gas Stoves",
    "Mini Blenders": "Kitchen & Home Appliances > Small Kitchen Appliances > Blenders, Mixers and Food Processors",
    "Single Auger Masticating Juicers": "Kitchen & Home Appliances > Small Kitchen Appliances > Juicers",
    "Pasta Machines": "Kitchen & Home Appliances > Small Kitchen Appliances",
    "Iced Drink Dispensers": "Kitchen & Dining > Bar Accessories > Cocktail Dispensing & Serving Supplies",
    "Barware": "Kitchen & Dining > Bar Accessories",
    "Graters": "Kitchen & Dining > Kitchen Tools",
    "Stick Vacuums & Electric Brooms": "Kitchen & Home Appliances > Vacuum, Cleaning & Ironing > Vacuums & Floor Care > Vacuums",
    "Pressure Washers": "Kitchen & Home Appliances > Vacuum, Cleaning & Ironing > Pressure Washers, Steam & Window Cleaners",
    "Stepladders": "Home Improvement > Hardware > Ladders",
    "Serving Bowls & Tureens": "Kitchen & Dining > Tableware > Dinnerware & Serving Pieces > Serveware",
    "Drill Drivers": "Home Improvement > Power & Hand Tools > Power Tools",
    "Impact Drivers": "Home Improvement > Power & Hand Tools > Power Tools",
    "Storage Container Lids": "Kitchen & Dining > Kitchen Storage & Containers",
}

# wave category view names (runs/_categories/category_market.csv) -> tree node / leaf names where the bulk sits
WAVE_ALIASES = {"Water Purifiers": ["Water Filters & Purifiers"], "Air Purifiers": ["HEPA Air Purifiers"],
                "Vacuum Cleaners": ["Vacuums & Floor Care"], "Water Heaters / Geysers": ["Storage Water Heaters"],
                "Kitchen Chimneys": ["Wall-Mount Hoods"], "Irons": ["Irons, Steamers & Accessories"],
                "Room Heaters": ["Electric Heaters"], "Table & Pedestal Fans": ["Table Fans"],
                "Rice Cookers": ["Rice & Pasta Cookers"], "Toasters": ["Pop-up Toasters"],
                "Flasks & Thermos": ["Thermos & Vacuum Flasks"], "Kitchen Storage Containers": ["Jars & Containers"],
                "Spice Racks & Organisers": ["Dressing, Seasoning & Spice Dispensers"], "Mugs": ["Teacups, Mugs & Saucers"],
                "Bedsheets": ["Bedsheets & Pillowcases"],
                "Tawas & Griddles": ["Tawas"], "Cookware Sets": ["Pot & Pan Sets"], "Kitchen Tools & Utensils": ["Kitchen Tools"],
                "Glasses": ["Glassware & Drinkware"], "Cutlery": ["Cutlery & Flatware"],
                "Choppers & Graters": ["Mini Food Processors & Choppers"]}

STOP = {"and", "for", "the", "of", "with", "a", "in", "to", "other"}


def _key(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower().replace("é", "e"))


def _sing(w):
    if len(w) <= 3 or w.endswith("ss") or w.endswith("us"):
        return w
    if w.endswith("ies"):
        return w[:-3] + "y"
    if re.search(r"(ch|sh|x|ss|zz)es$", w):
        return w[:-2]
    if w.endswith("s"):
        return w[:-1]
    return w


def tokens(s):
    s = str(s).lower().replace("é", "e").replace("'s", "")
    return [_sing(w) for w in re.findall(r"[a-z0-9]+", s) if w not in STOP]


def nkey(s):
    return " ".join(sorted(set(tokens(s))))


def root_of(branch):
    return "Home Improvement" if branch == "Home Improvement" else "Home & Kitchen"


# ---- tree -------------------------------------------------------------------------------------
def load_tree():
    t = pd.read_json(TREE_SRC, lines=True)
    trunc = {r["catId"] for r in json.load(open(TRUNC))}
    ids = set(t.catId)
    front_parents = {r["parent"] for r in json.load(open(FRONTIER))}

    def crawled(r):
        kids = r.childCategoryIds if isinstance(r.childCategoryIds, list) else []
        if r.catId in trunc:
            return "truncated"
        if not kids:
            return "yes"
        have = sum(k in ids for k in kids)
        return "yes" if have == len(kids) else ("no" if have == 0 else "partial")

    parts = t.path.str.split(" > ")
    out = pd.DataFrame({
        "catId": t.catId, "name": t.name, "depth": t.depth, "path": t.path,
        "group": parts.str[0], "subcategory": parts.str[1].fillna(""),
        "category": parts.str[2].fillna(""), "parent_catId": t.parent.astype("Int64"), "productCount": t.productCount,
        "children": t.childCategoryCount.fillna(0).astype(int),
        "crawled_children": [crawled(r) for r in t.itertuples()],
    })
    out["root"] = out.group.map(root_of)
    out["frontier_parent"] = out.catId.isin(front_parents) | out.crawled_children.isin(["no", "truncated", "partial"])
    return out.sort_values(["group", "depth", "path"]).reset_index(drop=True)


# ---- Keepa ASIN paths -------------------------------------------------------------------------
def keepa_asin_paths(refresh=False):
    import os
    if os.path.exists(ASIN_PATHS) and not refresh:
        return pd.read_csv(ASIN_PATHS)
    import warnings
    warnings.filterwarnings("ignore")
    cols = {"ASIN", "Categories: Root", "Categories: Tree"}
    ds = [pd.read_excel(f, usecols=lambda c: c in cols) for f in sorted(glob.glob("data/raw/keepa/**/*.xlsx", recursive=True))]
    k = pd.concat(ds).dropna(subset=["Categories: Tree"]).drop_duplicates("ASIN")
    k = k.rename(columns={"Categories: Root": "root", "Categories: Tree": "keepa_tree"})
    k.to_csv(ASIN_PATHS, index=False)
    return k


def tree_path(keepa_tree):
    """Keepa product category tree -> our path format (Home & Kitchen root dropped; Home Improvement kept)."""
    p = [x.strip() for x in str(keepa_tree).split("›")]
    if p and p[0] == "Home & Kitchen":
        p = p[1:]
    return p


GENERIC_HEAD = {"set", "supplie", "kit", "accessory", "part", "replacement", "system", "material", "supply", "tool", "product",
                "item", "piece", "holder", "dispenser", "rack", "organizer", "organiser", "cover", "container", "stand",
                "combination", "utensil", "equipment", "unit", "gadget"}
BUCKET_WORDS = {"supply", "equipment", "product", "material"}
KIDS = re.compile(r"Kids'|Children's|Baby|Nursery", re.I)


def _stem(w):
    """Light stem for head-noun matching only: mopping -> mop, scrubber -> scrub, cleaning -> clean."""
    if w.endswith("ing") and len(w) > 5:
        w = w[:-3]
        return w[:-1] if len(w) > 3 and w[-1] == w[-2] else w
    if w.endswith("er") and len(w) > 5 and w[-3] == w[-4]:
        return w[:-3]
    return w


def infer_parent(leaf, ok, fparents):
    """Place a leaf under a node whose children were not crawled: the parent's name phrase holding the leaf's head noun
    (generic words like supplies/accessories ignored) must be contained in the leaf's name ("Robotic Vacuums" ->
    "Vacuums", "Woks" -> "Kadhai & Woks", "Bucket Mops" -> "Mopping Supplies"; not "Condiment Racks" -> "Wine Racks").
    Generic heads (sets, parts, holders...) need a specific shared word. Kids'/baby nodes only for kids' leaves."""
    tk = [_stem(w) for w in tokens(leaf)]
    if not tk:
        return None, []
    head, tset = tk[-1], set(tk)
    hits = []
    for f in fparents.itertuples():
        if f.root not in ok or f.depth < 2 or (KIDS.search(f.path) and not KIDS.search(leaf)):
            continue
        for ph in re.split(r"\s*(?:&|,|\band\b)\s*", f.name):
            ptl = [_stem(w) for w in tokens(ph)]
            if not ptl:
                continue
            pt = set(ptl)
            core = pt - GENERIC_HEAD
            # the phrase must name the same object (its head = the leaf's head), or be a "<x> supplies" style bucket
            same_obj = ptl[-1] == head or (ptl[-1] in BUCKET_WORDS and head in core)
            if same_obj and core and core <= tset:
                hits.append((len(core), -len(pt - core), -f.depth, f.catId))
                break
    if not hits:
        return None, []
    hits.sort(reverse=True)
    if len(hits) > 1 and hits[0][:3] == hits[1][:3]:
        return None, [h[3] for h in hits[:5]]
    return hits[0][3], [h[3] for h in hits[1:5]]

# ---- leaf map ---------------------------------------------------------------------------------
def asin_evidence(a, kp, tree):
    """Per Black Box leaf: Keepa paths of its ASINs -> {catId: votes}, n ASINs with a path, and nodes named like the leaf."""
    path_id = dict(zip(tree.path, tree.catId))
    m = a[["ASIN", "Subcategory"]].merge(kp, on="ASIN")
    deepest, named = defaultdict(Counter), defaultdict(Counter)
    n = Counter()
    for sub, kt in zip(m.Subcategory, m.keepa_tree):
        p = tree_path(kt)
        n[sub] += 1
        for i in range(len(p), 0, -1):
            pid = path_id.get(" > ".join(p[:i]))
            if pid is not None:
                deepest[sub][pid] += 1
                break
        sk = nkey(sub)
        for i in range(len(p), 0, -1):
            if nkey(p[i - 1]) == sk or _key(p[i - 1]) == _key(sub):
                pid = path_id.get(" > ".join(p[:i]))
                if pid is not None:
                    named[sub][pid] += 1
                break
    return deepest, named, n


def root_shares(a):
    return a.groupby("Subcategory").Category.value_counts(normalize=True).rename("share").reset_index()


def build_leaf_map(lv, a, tree, kp):
    by_key = tree.groupby(tree.name.map(_key)).catId.apply(list).to_dict()
    by_nkey = tree.groupby(tree.name.map(nkey)).catId.apply(list).to_dict()
    node = tree.set_index("catId")
    path_id = dict(zip(tree.path, tree.catId))
    deepest, named, n_paths = asin_evidence(a, kp, tree)
    rs = root_shares(a)
    rshare = {(r.Subcategory, r.Category): r.share for r in rs.itertuples()}
    fparents = tree[tree.frontier_parent]

    def roots_ok(leaf, dom):
        ok = {dom} & HOME_ROOTS
        for r in HOME_ROOTS:
            if rshare.get((leaf, r), 0) >= 0.25:
                ok.add(r)
        return ok

    def pick(leaf, cands, ok):
        """-> (catId, how, candidates_text) from candidate node ids."""
        allc = list(cands)
        cands = [c for c in allc if node.root[c] in ok]
        if not cands:
            return None, "root", allc
        if len(cands) == 1:
            return cands[0], ("unique" if len(allc) == 1 else "root"), allc
        votes = named.get(leaf, Counter()) + deepest.get(leaf, Counter())
        sc = {}
        for c in cands:
            p = node.path[c]
            sc[c] = sum(v for pid, v in votes.items() if pid == c or node.path[pid].startswith(p + " > "))
        best = sorted(cands, key=lambda c: -sc[c])
        if sc[best[0]] > 0 and (len(best) == 1 or sc[best[0]] >= 2 * sc[best[1]]):
            return best[0], "ASIN paths", allc
        best = sorted(cands, key=lambda c: -(node.productCount[c] or 0))
        return best[0], "ambiguous", allc

    rows = []
    for r in lv.itertuples():
        leaf, dom = r.amazon_leaf, r.bb_category
        ok = roots_ok(leaf, dom)
        cat, mt, reason, cand = None, "", "", []
        # 1-2 exact / normalised name
        for kind, idx, k in (("exact name", by_key, _key(leaf)), ("normalised name", by_nkey, nkey(leaf))):
            if leaf in MANUAL:
                break
            if k in idx and ok:
                c, how, allc = pick(leaf, idx[k], ok)
                if c is not None:
                    cat = c
                    cand = allc if len(allc) > 1 else []
                    mt = {"unique": f"{kind} unique", "root": f"{kind} disambiguated (root)",
                          "ASIN paths": f"{kind} disambiguated (ASIN paths)", "ambiguous": f"{kind} ambiguous"}[how]
                    break
        # 3 ASIN paths
        if cat is None and ok:
            v = named.get(leaf) or deepest.get(leaf)
            if v:
                c, votes = v.most_common(1)[0]
                if votes >= 3 and votes / n_paths[leaf] >= 0.5 and node.root[c] in ok and node.depth[c] >= 2:
                    cat, mt = c, "ASIN paths"
        # exact name at a single home node although Black Box's dominant root is another one (e.g. Pooja Supplies
        # under Health & Personal Care): placed, flagged by match_type
        if cat is None and r.in_scope and not r.generic and dom not in HOME_ROOTS and dom != "Outdoor Living":
            c = by_key.get(_key(leaf), [])
            if len(c) == 1 and len(tokens(leaf)) >= 2:
                cat, mt = c[0], f"exact name unique (other root: {dom})"
        # judgment first: MANUAL overrides name matches (e.g. "Cups & Mugs" would otherwise land in Kids' Tableware)
        if cat is None and leaf in MANUAL and MANUAL[leaf] in path_id:
            cat, mt, cand = path_id[MANUAL[leaf]], "manual", []
        # 4 parent inferred from head noun
        if cat is None and ok:
            c, cand = infer_parent(leaf, ok, fparents)
            if c is not None:
                cat, mt = c, "parent inferred (head noun)"
        if cat is None:
            mt = "not in crawled tree"
            if r.generic and leaf not in by_key:
                reason = "generic (no sub-category)"
            elif dom == "Outdoor Living":
                reason = "Outdoor Living not crawled"
            elif dom not in HOME_ROOTS and not ok:
                reason = "non-home root"
            elif dom == "Home Improvement":
                reason = "Home Improvement depth 4 not crawled"
            elif dom == "Home & Kitchen":
                reason = "deeper than depth 4" if n_paths.get(leaf, 0) == 0 or deepest.get(leaf) else "unknown"
                if leaf in by_key or leaf in by_nkey:
                    reason = "unknown"
            else:
                reason = "unknown"
        # ASIN-path check: a name match that most of the leaf's ASINs contradict (e.g. Black Box "Bottles" = insulated
        # water bottles, not Home & Décor > ... > Bottles) is replaced by where the ASINs actually sit
        agree = np.nan
        if cat is not None and n_paths.get(leaf, 0) >= 3 and mt != "manual":
            votes = deepest.get(leaf, Counter())
            P = node.path[cat]
            same = sum(v for pid, v in votes.items() if node.path[pid].startswith(P) or P.startswith(node.path[pid] + " > "))
            agree = same / n_paths[leaf]
            if agree < 0.5 and votes:
                c, v = votes.most_common(1)[0]
                if v / n_paths[leaf] >= 0.5 and node.depth[c] >= 2:
                    cand = [cat]
                    cat, mt, agree = c, "ASIN paths (overrides name match)", v / n_paths[leaf]
        row = {"amazon_leaf": leaf, "bb_category": dom, "asins": r.asins, "revenue_lakh": round(r.revenue / 1e5, 2),
               "in_scope": r.in_scope, "generic": r.generic, "catId": cat, "match_type": mt, "reason": reason,
               "candidates": " | ".join(node.path[c] for c in cand) if cand else "",
               "asins_with_keepa_path": n_paths.get(leaf, 0), "asin_path_agreement": round(agree, 2)}
        if mt.startswith("parent inferred") or mt == "manual":
            row["reason"] = ("placed under the node whose children were not crawled" if mt.startswith("parent")
                             else "placed by judgment (leaf not in crawled tree)")
        rows.append(row)
    m = pd.DataFrame(rows)
    m["catId"] = m.catId.astype("Int64")
    t = tree.set_index("catId")
    for c in ["path", "depth", "group", "subcategory", "category"]:
        m[c] = m.catId.map(lambda x: t[c].get(x) if pd.notna(x) else None)
    m["ambiguous"] = m.match_type.str.contains("ambiguous")
    return m[["amazon_leaf", "bb_category", "asins", "revenue_lakh", "in_scope", "generic", "catId", "path", "depth",
              "group", "subcategory", "category", "match_type", "reason", "candidates", "ambiguous",
              "asins_with_keepa_path", "asin_path_agreement"]]


# ---- quick commerce ---------------------------------------------------------------------------
def qcom_sales():
    """(platform, product_id) -> Sep-Oct 2026 average monthly sales, Rs lakh at selling price."""
    d = pd.read_csv(QCOM_SRC, low_memory=False, dtype={"Product ID": str},
                    usecols=["Platform", "Date", "Product ID", "Category", "Est. Category Share SP"])
    d["month"] = d.Date.astype(str).str[:7]
    d = d[d.month.isin(MONTHS)]
    sz = pd.read_csv(QCOM_SIZES, usecols=["platform", "category", "month", "size_sp_cr"])
    sz = sz[sz.month.isin(MONTHS)].drop_duplicates(["platform", "category", "month"])
    d = d.merge(sz, left_on=["Platform", "Category", "month"], right_on=["platform", "category", "month"], how="left")
    # share % / 100 x size (Rs cr) x 100 = Rs lakh
    d["sales"] = d["Est. Category Share SP"] * d.size_sp_cr
    s = d.groupby(["Platform", "Product ID"]).sales.sum(min_count=1) / len(MONTHS)
    return s.rename("sales_lakh_month").reset_index().rename(columns={"Platform": "platform", "Product ID": "product_id"})


def build_qcom(lm):
    q = pd.read_csv(MATCH, dtype={"product_id": str})
    q = q.merge(qcom_sales(), on=["platform", "product_id"], how="left")
    q["sales_lakh_month"] = q.sales_lakh_month.fillna(0).round(4)
    lk = lm.set_index("amazon_leaf")
    for c in ["catId", "group", "subcategory", "category", "path"]:
        q[c] = q.amazon_leaf.map(lk[c])
    q["catId"] = q.catId.astype("Int64")
    q["status"] = np.select(
        [q.method.eq("out_of_scope"), q.amazon_leaf.astype(str).str.startswith("Awaiting"), q.method.eq("unmatched"),
         q.catId.isna()],
        ["out of scope", "awaiting wave", "unmatched", "leaf not on tree"], "placed")
    return q


# ---- overlaps ---------------------------------------------------------------------------------
def title_centroids(a, leaves, min_asins=10):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import normalize
    from pipeline.qcom_to_amazon import clean
    d = a[a.Subcategory.isin(leaves)].copy()
    cnt = d.Subcategory.value_counts()
    d = d[d.Subcategory.isin(cnt[cnt >= min_asins].index)]
    d["text"] = [clean(t, b) for t, b in zip(d.Title, d.Brand)]
    rng = np.random.RandomState(0)
    ho = rng.rand(len(d)) < 0.2
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=60000)
    X = vec.fit_transform(d.text)
    labs = np.array(sorted(d.Subcategory.unique()))
    LI = {l: i for i, l in enumerate(labs)}
    y = d.Subcategory.map(LI).values
    import scipy.sparse as sp
    oh = sp.csr_matrix((np.ones(len(y)), (y, np.arange(len(y)))), shape=(len(labs), len(y)))
    C_all = normalize(oh @ X)
    tr = ~ho
    oh_tr = sp.csr_matrix((np.ones(tr.sum()), (y[tr], np.arange(tr.sum()))), shape=(len(labs), tr.sum()))
    C_tr = normalize(oh_tr @ X[tr])
    pred = np.asarray((X[ho] @ C_tr.T).argmax(1)).ravel()
    conf = Counter()
    for t_, p_ in zip(y[ho], pred):
        if t_ != p_:
            conf[(t_, p_)] += 1
    nho = Counter(y[ho])
    sim = (C_all @ C_all.T).toarray()
    return labs, sim, conf, nho


def build_overlaps(lm, a):
    lv = lm[lm.in_scope & ~lm.generic & lm.bb_category.isin(HOME_ROOTS | {"Outdoor Living"})].copy()
    labs, sim, conf, nho = title_centroids(a, set(lv.amazon_leaf))
    info = lv.set_index("amazon_leaf")
    cand = {}
    names = list(labs)
    tok = {l: tokens(l) for l in names}
    pth = {l: (info.path.get(l) if isinstance(info.path.get(l), str) else "") for l in names}
    for i, x in enumerate(names):
        tx = set(tok[x])
        for j in range(i + 1, len(names)):
            y = names[j]
            ty = set(tok[y])
            if sim[i, j] < 0.45:
                continue
            s = sim[i, j]
            cxy = conf.get((i, j), 0) / max(nho.get(i, 0), 1)
            cyx = conf.get((j, i), 0) / max(nho.get(j, 0), 1)
            cmax = max(cxy, cyx)
            ca, cb = info.catId.get(x), info.catId.get(y)
            same_node = pd.notna(ca) and pd.notna(cb) and ca == cb
            pa, pb = pth[x], pth[y]
            same_parent = bool(pa) and bool(pb) and pa.rsplit(" > ", 1)[0] == pb.rsplit(" > ", 1)[0]
            stem = bool(tx & ty) and (tx <= ty or ty <= tx or tok[x][-1] == tok[y][-1]
                                      or any(u.startswith(v) or v.startswith(u) for u in tx for v in ty if min(len(u), len(v)) >= 4))
            reasons = []
            if stem:
                reasons.append("same name stem")
            if same_node:
                reasons.append("same tree node")
            elif same_parent:
                reasons.append("same parent")
            if s >= 0.5:
                reasons.append(f"title similarity {s:.2f}")
            if cmax >= 0.15:
                reasons.append(f"hold-out confusion {cmax:.0%}")
            s, cmax = float(s), float(cmax)
            score = int(s >= 0.62) + int(s >= 0.75) + int(stem) + int(same_node or same_parent) + int(cmax >= 0.15) + int(cmax >= 0.3)
            if (score >= 3 or (stem and s >= 0.6)) and s >= 0.5:
                cand[(x, y)] = (score + s, "; ".join(reasons), s)
    # name-only: same words once "-ware" and plurals are ignored (e.g. Dinner Sets / Dinnerware Sets), any ASIN count
    allv = lv.set_index("amazon_leaf")
    k2 = defaultdict(list)
    for l in allv.index:
        k2[" ".join(sorted({re.sub(r"ware$", "", w) for w in tokens(l)}))].append(l)
    for k, ls in k2.items():
        for i in range(len(ls)):
            for j in range(i + 1, len(ls)):
                x, y = sorted((ls[i], ls[j]))
                if (x, y) not in cand:
                    cand[(x, y)] = (2.0, "same name after normalising (-ware, plurals, word order)", np.nan)
    info = allv
    rows = []
    for (x, y), (sc, why, s) in sorted(cand.items(), key=lambda kv: -kv[1][0]):
        rx, ry = info.revenue_lakh[x], info.revenue_lakh[y]
        if max(rx, ry) < 5:      # both tiny: not worth a sign-off line
            continue
        into = x if rx >= ry else y     # merge the smaller into the one with more revenue
        rows.append({"leaf_a": x, "leaf_b": y, "path_a": info.path[x], "path_b": info.path[y], "reason": why,
                     "revenue_a_lakh": rx, "revenue_b_lakh": ry, "proposed": f"merge {y if into == x else x} into {into}",
                     "score": round(sc, 2)})
    o = pd.DataFrame(rows)
    return o.head(59)


# ---- review table -----------------------------------------------------------------------------
def build_review(lm, q, ov, tree):
    keys = ["group", "subcategory", "category"]
    placed = lm[lm.catId.notna()].copy()
    flag_ov = set(ov.leaf_a) | set(ov.leaf_b) if len(ov) else set()
    placed["is_ov"] = placed.amazon_leaf.isin(flag_ov)
    placed["amb_big"] = placed.ambiguous & (placed.revenue_lakh >= 1)
    placed["not_crawled"] = placed.match_type.isin(["manual"]) | placed.match_type.str.startswith("parent inferred")
    am = placed.groupby(keys, dropna=False).agg(
        amazon_sales_lakh=("revenue_lakh", "sum"), amazon_leaves=("amazon_leaf", "size"),
        leaves=("amazon_leaf", lambda s: "; ".join(s.head(12))),
        ov=("is_ov", "any"), amb=("amb_big", "any"), nc=("not_crawled", "any"))
    qp = q[q.status.eq("placed")]
    qs = qp.pivot_table(index=keys, columns="platform", values="sales_lakh_month", aggfunc="sum", fill_value=0)
    qs = qs.reindex(columns=["Blinkit", "Zepto", "Instamart"], fill_value=0)
    qs.columns = [f"{c.lower()}_sales_lakh" for c in qs.columns]
    qp = qp.assign(low=qp.confidence < LOW_CONF, low_sales=np.where(qp.confidence < LOW_CONF, qp.sales_lakh_month, 0))
    qn = qp.groupby(keys).agg(qcom_products=("product_id", "size"), low=("low", "mean"),
                              low_sales=("low_sales", "sum"), qsales=("sales_lakh_month", "sum"))
    r = am.join(qs, how="outer").join(qn, how="outer").reset_index()
    # tree nodes for the row: is the depth-3 (or shallower) node itself not crawled below?
    t = tree.copy()
    t["key"] = list(zip(t.group, t.subcategory, t.category))
    nodeinfo = t[t.depth <= 3].drop_duplicates("key").set_index("key")
    r["catId"] = [nodeinfo.catId.get((g, s, c)) for g, s, c in zip(r.group, r.subcategory, r.category)]
    r["catId"] = r.catId.astype("Int64")
    sub_nc = t[t.crawled_children.ne("yes")].groupby(["group", "subcategory", "category"]).size()
    num = ["amazon_sales_lakh", "amazon_leaves", "blinkit_sales_lakh", "zepto_sales_lakh", "instamart_sales_lakh", "qcom_products"]
    r[num] = r[num].fillna(0)
    r["qcom_sales_lakh"] = r[["blinkit_sales_lakh", "zepto_sales_lakh", "instamart_sales_lakh"]].sum(axis=1)
    r["total_sales_lakh"] = r.amazon_sales_lakh + r.qcom_sales_lakh
    r["low_conf_share_products"] = (r.low * 100).round(1)
    r["low_conf_share_sales"] = (r.low_sales / r.qsales.replace(0, np.nan) * 100).round(1)
    flags = []
    for x in r.itertuples():
        f = []
        if x.ov is True:
            f.append("overlap candidate")
        if x.amb is True:
            f.append("ambiguous mapping")
        if x.nc is True or (x.group, x.subcategory, x.category) in sub_nc.index:
            f.append("not crawled")
        if x.amazon_sales_lakh == 0 and x.qcom_sales_lakh > 0:
            f.append("quick-commerce only")
        flags.append(", ".join(f))
    r["flags"] = flags
    # wave category view, where the name lines up with a leaf or node in the row
    try:
        w = pd.read_csv(WAVE_VIEW).groupby("subcategory").revenue.sum() / 1e5
        wk = {nkey(k): k for k in w.index}
        for k, al in WAVE_ALIASES.items():
            wk.update({nkey(a): k for a in al})
        lk = placed.groupby(keys).amazon_leaf.apply(list).to_dict()
        wv, wn = [], []
        for x in r.itertuples():
            nm = [x.category if isinstance(x.category, str) and x.category else x.subcategory] + \
                lk.get((x.group, x.subcategory, x.category), [])
            hit = [wk[nkey(n)] for n in nm if nkey(n) in wk]
            wn.append("; ".join(dict.fromkeys(hit)))
            wv.append(round(sum(w[h] for h in dict.fromkeys(hit)), 1) if hit else np.nan)
        r["wave_view_subcategory"], r["wave_view_amazon_lakh"] = wn, wv
    except FileNotFoundError:
        pass
    r["amazon_sales_source"] = "Helium 10 Black Box ASIN revenue (30 days to ~26 Nov 2026), summed over leaves placed in the node; union of our pulls, not a full-market total"
    for c in ["amazon_sales_lakh", "blinkit_sales_lakh", "zepto_sales_lakh", "instamart_sales_lakh", "qcom_sales_lakh",
              "total_sales_lakh"]:
        r[c] = r[c].round(2)
    r = r.sort_values(["group", "total_sales_lakh"], ascending=[True, False])
    cols = ["group", "subcategory", "category", "catId", "amazon_sales_lakh", "amazon_leaves", "blinkit_sales_lakh",
            "zepto_sales_lakh", "instamart_sales_lakh", "qcom_sales_lakh", "total_sales_lakh", "qcom_products",
            "low_conf_share_products", "low_conf_share_sales", "flags", "leaves", "wave_view_subcategory",
            "wave_view_amazon_lakh", "amazon_sales_source"]
    return r[[c for c in cols if c in r.columns]]


def build_unplaced(q):
    u = q[q.status.ne("placed")].copy()
    u["what"] = np.where(u.status.eq("awaiting wave"), u.amazon_leaf, u.status)
    g = u.groupby(["platform", "platform_category", "what"]).agg(products=("product_id", "size"),
                                                                 sales_lakh_month=("sales_lakh_month", "sum")).reset_index()
    tot = q.groupby(["platform", "platform_category"]).sales_lakh_month.sum()
    g["share_of_platform_category_pct"] = [round(s / tot.get((p, c), np.nan) * 100, 1) if tot.get((p, c)) else np.nan
                                           for s, p, c in zip(g.sales_lakh_month, g.platform, g.platform_category)]
    g["sales_lakh_month"] = g.sales_lakh_month.round(2)
    return g.sort_values("sales_lakh_month", ascending=False)


def build_gaps(lm, unpl):
    am = lm[lm.catId.isna()].groupby(["reason", "bb_category"]).agg(
        leaves=("amazon_leaf", "size"), sales_lakh=("revenue_lakh", "sum"),
        examples=("amazon_leaf", lambda s: "; ".join(s.head(6)))).reset_index()
    am.insert(0, "source", "Amazon (30-day, Black Box)")
    am = am.rename(columns={"reason": "gap", "bb_category": "detail"})
    qc = unpl[unpl.what.ne("out of scope")].groupby(["what", "platform_category"]).agg(
        leaves=("products", "sum"), sales_lakh=("sales_lakh_month", "sum")).reset_index()
    qc["examples"] = ""
    qc.insert(0, "source", "Quick commerce (monthly, Sep-Oct avg)")
    qc = qc.rename(columns={"what": "gap", "platform_category": "detail", "leaves": "leaves"})
    g = pd.concat([am, qc]).rename(columns={"leaves": "leaves_or_products"})
    g["sales_lakh"] = g.sales_lakh.round(2)
    return g.sort_values("sales_lakh", ascending=False)


# ---- report -----------------------------------------------------------------------------------
def report(lm, q, ov, rv, gaps):
    tot = lm.revenue_lakh.sum()
    on = lm.catId.notna()
    home = lm.bb_category.isin(HOME_ROOTS)
    print("\n=== Amazon (Black Box leaves, 30-day revenue) ===")
    print(f"leaves placed: {on.sum():,} of {len(lm):,}; revenue placed {lm.revenue_lakh[on].sum():,.0f} of {tot:,.0f} lakh "
          f"({lm.revenue_lakh[on].sum() / tot:.1%})")
    print(f"Home & Kitchen + Home Improvement roots: {lm.revenue_lakh[on & home].sum() / lm.revenue_lakh[home].sum():.1%} "
          f"of {lm.revenue_lakh[home].sum():,.0f} lakh; in-scope leaves: "
          f"{lm.revenue_lakh[on & lm.in_scope].sum() / lm.revenue_lakh[lm.in_scope].sum():.1%}")
    mt = lm.groupby("match_type").agg(leaves=("amazon_leaf", "size"), lakh=("revenue_lakh", "sum"))
    mt["pct_rev"] = (mt.lakh / tot * 100).round(1)
    print(mt.round(0).sort_values("lakh", ascending=False).to_string())
    rs = lm[~on].groupby("reason").agg(leaves=("amazon_leaf", "size"), lakh=("revenue_lakh", "sum"))
    print("not placed, by reason:\n" + rs.round(0).sort_values("lakh", ascending=False).to_string())
    print("\n=== Quick commerce (Sep-Oct 2026 avg, Rs lakh / month) ===")
    for p, g in [("ALL", q)] + list(q.groupby("platform")):
        s = g.groupby("status").sales_lakh_month.sum()
        t = s.sum()
        ins = t - s.get("out of scope", 0)
        print(f"{p:9s} total {t:8,.0f}; placed {s.get('placed', 0):8,.0f} ({s.get('placed', 0) / t:.1%} of all, "
              f"{s.get('placed', 0) / ins:.1%} of in-scope); " +
              ", ".join(f"{k} {v / t:.1%}" for k, v in s.items() if k != "placed"))
    print("\n=== Biggest gaps (sales not on the tree) ===")
    print(gaps.head(15)[["source", "gap", "detail", "leaves_or_products", "sales_lakh"]].to_string(index=False))
    print(f"\noverlap candidates: {len(ov)}; review rows: {len(rv)}")


def write(df, name):
    df.to_csv(D + name, index=False)
    print(f"wrote {D + name} ({len(df):,} rows)")


def build(refresh=False):
    sys.path.insert(0, ".")
    from pipeline.qcom_to_amazon import load_amazon
    tree = load_tree()
    write(tree.drop(columns=["root", "frontier_parent", "children"]), "tree.csv")
    lv = pd.read_csv(LEAVES)
    a = load_amazon()
    kp = keepa_asin_paths(refresh)
    lm = build_leaf_map(lv, a, tree, kp)
    write(lm, "leaf_map.csv")
    q = build_qcom(lm)
    cols = ["platform", "product_id", "product_name", "platform_category", "brand", "amazon_leaf", "amazon_path",
            "confidence", "method", "model_guess", "status", "catId", "group", "subcategory", "category", "path",
            "sales_lakh_month"]
    write(q[cols], "qcom_on_tree.csv")
    ov = build_overlaps(lm, a)
    write(ov, "overlaps.csv")
    rv = build_review(lm, q, ov, tree)
    write(rv, "review_table.csv")
    un = build_unplaced(q)
    write(un, "qcom_unplaced.csv")
    gaps = build_gaps(lm, un)
    write(gaps, "gaps.csv")
    report(lm, q, ov, rv, gaps)


def check(n):
    lm = pd.read_csv(D + "leaf_map.csv")
    q = pd.read_csv(D + "qcom_on_tree.csv", dtype={"product_id": str})
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 90)
    print(lm[lm.catId.notna()].sample(n, random_state=7)[["amazon_leaf", "bb_category", "match_type", "path"]].to_string())
    s = q[q.status.eq("placed")].sample(n, random_state=7)
    print(s[["product_name", "platform_category", "confidence", "path"]].to_string())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "check"])
    ap.add_argument("--refresh-keepa", action="store_true")
    ap.add_argument("--n", type=int, default=30)
    a = ap.parse_args()
    build(a.refresh_keepa) if a.cmd == "build" else check(a.n)


if __name__ == "__main__":
    main()
