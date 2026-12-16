"""Subcategory Radar: score our Amazon sub-categories with the user's Subcategory Radar model.

    python -m pipeline.subcat_radar            # verify engine on the workbook, build inputs, score, write outputs
    python -m pipeline.subcat_radar verify     # only check the engine against the workbook's cached Scores

The model is data/raw/models/Subcategory_Radar_Sandbox.xlsx. Everything the user can edit there (Settings: size
gate, Qcomm months, tier cut-offs, scope; CT_Raw_to_Mid: direction, Rank/Fixed, floor, ceiling; CT_Mid_to_Output:
weights, clear threshold, must-clear) is read from the workbook at run time. The engine is a line-by-line port of
the workbook's Calc and Scores formulas; `verify` feeds it the workbook's own raw tabs and compares with the cached
Scores values.

Our data: Black Box category exports of waves 1-3 (112 sub-categories, 30 days to 26 Nov - 2 Dec 2026) and the
GobbleCube quick-commerce RCA (Sep-Oct 2026 monthly average), mapped to our sub-categories through
runs/_taxonomy/qcom_amazon_match.csv (quick-commerce product -> Amazon leaf). Outputs in runs/_radar/:
radar_inputs.csv, radar_scores.csv, radar_summary.md and Subcategory_Radar_filled.xlsx (the workbook with its
three raw tabs replaced by our values, so its own formulas score our data).
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import openpyxl
import pandas as pd

WB = "data/raw/models/Subcategory_Radar_Sandbox.xlsx"
OUT = "runs/_radar"
OUT_CATEGORY = "runs/_radar_category"
# Keepa history metrics (user, 6 Dec: "put keepa metrics into radar normalizing for festive"): metric id -> column of
# runs/_keepa/history_metrics*.csv. All six use normal (non-event) months only, except 4e, the event lift itself.
# 2b and 2e blanked (user, 6 Dec; 2e back the same day as a relative breakout): the normal-month versions tracked summer vs winter (2b vs Dec/May revenue: Spearman
# -0.62), the festive versions tracked festive exposure (vs 4e: 0.65). They return as year-on-year (Sep-Nov 2026 vs
# Sep-Nov 2025) once the 800-day Keepa pull (data/raw/keepa/history800/) is complete.
KEEPA_METRICS = {"2e": "2e_breakout_skus", "2f": "2f_top_sku_turnover", "4c": "4c_price_trend", "4d": "4d_discount_vs_mrp", "4e": "4e_sale_lift"}
BLANK_METRICS = ["2b"]  # 2e back on 6 Dec as a relative breakout (keepa_metrics)
TREE_PRODUCTS = "runs/_category_tree/qcom_products.csv.gz"   # product -> category placement used at category level   # python -m pipeline.subcat_radar --category: the same model on the 27 tree categories
W1 = "data/raw/helium10/wave1/w1_category_market_partA.csv"
W2_FINAL = "data/raw/helium10/wave2/final"
W2_BANDS = "data/raw/helium10/wave2/partA_bands2"
W2_BANDED = ["Wall Decor", "Showpieces & Figurines", "Vases", "Artificial Flowers", "Candles", "Clocks", "Photo Frames",
             "Wall Lamps", "LED Bulbs", "Party Decorations", "Gift Hampers", "Night Lights"]
W3 = "data/raw/helium10/wave3/partA_final"
W4 = "data/raw/helium10/wave4/partA_final"
W6 = "data/raw/helium10/wave6/partA_final"  # wave 6 (6 Dec): light furniture, mattresses, coolers, humidifiers, microwaves; + extra shoe racks / doormats
CAT_MARKET = "runs/_categories/category_market.csv"
QC_MATCH = "runs/_taxonomy/qcom_amazon_match.csv"
QC_RCA = "data/raw/gobblecube/rca_JulOct.csv.gz"
QC_SIZES = "runs/_qcom/qcom_brand_sales.csv"
QC_MONTHS = ["2026-09", "2026-10"]
PLATFORMS = ["Blinkit", "Zepto", "Instamart"]
GENERIC = {"", "generic", "(no brand)", "no brand", "unbranded", "nan"}
LB_TO_KG = 0.45359237
DEFAULT_QC_MAX_KG = 3.0          # no Qcomm max weight in the workbook
# User decision (3 Dec 2026): "Platforms selling it" (3a) and "Presence incl. broader aisle" (3g) are nearly the same
# for every sub-category, so they carry no weight; presence becomes a flag instead: a sub-category with no
# quick-commerce sales scores 0 on Qcomm Traction. Applied to our data run (the workbook itself is unchanged; set the
# two weights to 0 there to match).
# User decision (3 Dec 2026): Price Resilience re-weighted to five ideas. 4a price-sales link 0.30; premium share
# 0.20 (4b 0.15 + 4h 0.05, the two overlap at 0.82); discount dependence 0.25 (4d 0.15 + 4e 0.10); price trend 4c 0.10;
# brand pull 0.15 (4g; 4f branded share dropped: 98-100% almost everywhere, so its rank only spreads noise).
WEIGHT_OVERRIDES = {"3a": 0.0, "3g": 0.0,
                    "4a": 0.30, "4b": 0.15, "4h": 0.05, "4d": 0.15, "4e": 0.10, "4c": 0.10, "4f": 0.0, "4g": 0.15,
                    "6a": 0.20, "6c": 0.25, "6b": 0.30, "6d": 0.25}
# User decision (3 Dec 2026): Economics redesigned. Price (6a, higher better) and weight (6c, lower better) moved
# together and cancelled out (rank scores correlate -0.8). Now: 6a = ticket size, a band score (100 for an average
# price of Rs 500-3,000, falling on a log scale to 0 at Rs 150 and Rs 10,000), Fixed scale 0-100; 6c = freight burden,
# kg shipped per Rs 1,000 of selling price (lower better, Rank). 6b damage/returns 0.30 and 6d ad intensity 0.25 have
# no data yet, so today 6a and 6c count 0.20/0.45 = 44% and 0.25/0.45 = 56%.
TICKET_BAND = (150.0, 500.0, 3000.0, 10000.0)
METRIC_OVERRIDES = {
    "6a": {"name": "Ticket size (Rs 500-3,000 band)", "scale": "Fixed", "floor": 0.0, "ceiling": 100.0, "lower_better": False,
           "built": "Band score of average selling price: 100 inside Rs 500-3,000, log-linear to 0 at Rs 150 and Rs 10,000"},
    "6c": {"name": "Freight burden", "scale": "Rank", "lower_better": True,
           "built": "Order-weighted package weight (kg) per Rs 1,000 of average selling price"}}


def ticket_band(asp):
    """Ticket-size band score 0-100 from average selling price (array or scalar)."""
    lo0, lo1, hi1, hi0 = np.log10(TICKET_BAND)
    lp = np.log10(np.asarray(asp, dtype=float))
    v = np.where(lp < lo1, (lp - lo0) / (lo1 - lo0), np.where(lp > hi1, (hi0 - lp) / (hi0 - hi1), 1.0))
    return np.clip(v, 0, 1) * 100


def economics_inputs(c):
    """Turn calc's 6a (ASP) and 6c (kg) into the redesigned inputs; keeps ASP and kg as 6a_asp / 6c_kg."""
    c = c.copy()
    asp = pd.to_numeric(c["6a"], errors="coerce")
    kg = pd.to_numeric(c["6c"], errors="coerce")
    c["6a_asp"], c["6c_kg"] = asp, kg
    c["6a"] = pd.Series(ticket_band(asp.where(asp > 0)), index=c.index).where(asp > 0)
    c["6c"] = (kg / asp * 1000).where(asp > 0)
    c["6a"] = c["6a"].astype(object).where(c["6a"].notna(), None)
    c["6c"] = c["6c"].astype(object).where(c["6c"].notna(), None)
    return c


QC_PRESENCE_FLAG = True
# sub-categories built from title searches or empty Amazon nodes have no Amazon leaf for the quick-commerce matcher to
# point at; their quick-commerce products are matched by name (only products not already mapped elsewhere)
QC_NAME_RULES = {
    "Sofa Covers": r"sofa cover|sofa slipcover|couch cover|sofa protector|diwan set|divan set|diwan cover|divan cover",
    "Shoe Racks": r"shoe rack|shoe stand|shoe organi[sz]er|shoe cabinet|chappal stand",
    "Ceiling Lights": r"ceiling light|ceiling lamp|panel light|chandelier|pendant light|hanging light|jhoomar",
    "Decorative Lamps": r"decorative lamp|lantern|moon lamp|salt lamp|table lamp shade",
    "Home Safety & Security": r"\bsafe locker|digital safe|smoke detector|fire extinguisher|door alarm|security alarm",
    "Deity Idols & Frames": r"\bidol|murti|god photo|deity|bhagwan",
    "Pooja Thalis & Sets": r"pooja thali|puja thali|aarti thali|thali set",
    # seen in the common-aisle view (4 Dec): the model had put face-tissue boxes in Bathroom Accessories and food
    # wrapping paper in Bakeware
    "Tissues & Paper Towels": r"face tissue|facial tissue|tissue box|toilet roll|toilet tissue|kitchen tissue|kitchen roll|paper napkin",
    "Foil, Cling Wrap & Baking Paper": r"wrapping paper|food wrap|cling (film|wrap)|aluminium foil"}
# Gardening (wave 4). The leaf matcher ran before these sub-categories existed: in the gardening aisles live potted
# plants had gone to Artificial Plants and fresh rose/carnation bouquets to Artificial Flowers, and outside them gym and
# disposable gloves had gone to Gardening Tools and lotus seeds (pooja) to Live Plants. Products in a gardening aisle are
# matched by name (first rule wins; None = no home sub-category, e.g. fresh-cut flowers); products elsewhere keep a
# gardening sub-category only if the name says gardening; fresh bouquets never count as Artificial Flowers.
QC_GARDEN_AISLE = r"garden|plant"
QC_ARTIFICIAL = r"artificial|fake|faux|crochet|satin|plastic flower|paper flower|ribbon|everlasting|preserved"
QC_FRESH_FLOWERS = r"bouquet|\broses?\b|carnation|orchid|lil(y|ies)\b|gerbera|tulip|single flower|flower box|flower basket"
QC_GARDEN_RULES = [
    ("Plant Stands", r"plant stand|pot stand|planter stand|plant rack"),
    ("Soil, Fertiliser & Plant Care", r"soil|fertili|compost|coco ?peat|cocopeat|manure|neem|potting mix|perlite|vermi|plant food|"
                                      r"pesticide|insecticide|fungicide|growth promoter|sprayer|bone meal|epsom|mulch|plant tonic|booster"),
    ("Seeds & Bulbs", r"\bseeds?\b|\bbulbs?\b"),
    ("Plant Supports & Trellises", r"trellis|plant support|support stick|stake|netting|plant clip|garden net"),
    ("Watering Equipment", r"watering|\bhose|sprinkler|drip|nozzle|spray gun"),
    ("Gardening Tools", r"trowel|pruner|pruning|shears?\b|cutter|rake|gloves|garden tool|gardening tool|weeder|digger|khurpi|cultivator|tool set|tool kit"),
    ("Grow Kits & Grow Lights", r"grow kit|grow light|hydroponic|germination|growing kit|diy kit"),
    ("Garden Decor & Solar Lights", r"pebble|solar|statue|figurine|wind chime|fountain|garden decor|gnome|garden light"),
    ("Hanging & Railing Planters", r"hanging|railing"),
    ("Artificial Flowers", QC_ARTIFICIAL),
    (None, QC_FRESH_FLOWERS),
    ("Live Plants", r"\bplants?\b|bamboo|succulent|cactus|bonsai|palm\b|sansevieria|aglaonema|tulsi|money plant|snake plant|"
                    r"jade|peace lily|syngonium|pothos|philodendron|zz\b|rubber plant|areca|croton|anthurium"),
    ("Flower Pots & Planters", r"\bpots?\b|planter|grow bag|gamla|plant bag|saucer")]
QC_GARDEN_NAME = r"garden|plant|soil|seed|pot\b|planter|compost|fertili|trowel|pruner|hose|sprinkler|watering|cocopeat|bulb"
DEFAULT_MEANINGFUL_RS_YR = 1e7   # no Parameters tab in the workbook: Rs 1 Cr a year
OUTPUT_NAMES = ["Demand Size", "Momentum", "Qcomm Traction", "Price Resilience", "Room to Win", "Economics"]


def num(s):
    return pd.to_numeric(pd.Series(s).astype(str).str.replace(",", "").str.strip(), errors="coerce")


# ----------------------------------------------------------------------------------------------- model settings
def read_model(path=WB):
    """Everything editable in the workbook, read by label so moved rows still work."""
    wb = openpyxl.load_workbook(path, data_only=False)
    st = wb["Settings"]
    lab = {}
    scope = {}
    in_scope_table = False
    for r in range(1, st.max_row + 1):
        a, b = st.cell(r, 1).value, st.cell(r, 2).value
        if a is None:
            continue
        a = str(a)
        if a.startswith("Scope: group"):
            in_scope_table = True
            continue
        if in_scope_table:
            scope[a] = str(b or "Yes")
        else:
            lab[a] = b

    def find(prefix):
        for k, v in lab.items():
            if k.startswith(prefix):
                return v
        raise KeyError(prefix)

    settings = {"gate_lakh": float(find("Size gate")), "qc_months": float(find("Months covered by the Qcomm")),
                "min_outputs": int(find("Minimum outputs")), "priority": float(find("Priority:")),
                "worth": float(find("Worth a look:")), "focus": find("Focus subcategory"), "scope": scope}
    ct1 = wb["CT_Raw_to_Mid"]
    hdr = {str(ct1.cell(4, c).value): c for c in range(1, ct1.max_column + 1) if ct1.cell(4, c).value}
    metrics = []
    for r in range(5, ct1.max_row + 1):
        mid = ct1.cell(r, hdr["ID"]).value
        if not mid:
            continue
        metrics.append({"id": str(mid), "output": ct1.cell(r, hdr["Output"]).value, "name": ct1.cell(r, hdr["Mid metric"]).value,
                        "source": ct1.cell(r, hdr["Source"]).value,
                        "lower_better": "lower" in str(ct1.cell(r, hdr["Direction (fixed)"]).value).lower(),
                        "scale": str(ct1.cell(r, hdr["Scale"]).value).strip(),
                        "floor": float(ct1.cell(r, hdr["Floor (Fixed)"]).value),
                        "ceiling": float(ct1.cell(r, hdr["Ceiling (Fixed)"]).value)})
    ct2 = wb["CT_Mid_to_Output"]
    weights, outputs, cur = {}, {}, None
    for r in range(5, ct2.max_row + 1):
        a = ct2.cell(r, 1).value
        if not a:
            continue
        m = re.match(r"\s*\d+\.\s*([^:]+):", str(a))
        if m:
            cur = m.group(1).strip()
            outputs[cur] = {"must": str(ct2.cell(r, 7).value).strip().lower() == "yes", "threshold": float(ct2.cell(r, 8).value)}
            continue
        m = re.match(r"\s*(\d[a-z])\s*·", str(a))
        if m:
            weights[m.group(1)] = float(ct2.cell(r, 2).value or 0)
    for m in metrics:
        m["weight"] = weights.get(m["id"], 0.0)
    order = [o for o in outputs]
    return {"settings": settings, "metrics": metrics, "outputs": outputs, "output_order": order}


# ------------------------------------------------------------------------------------- Calc (port of the formulas)
OTHER_IDS = ["1c", "2a", "2b", "2c", "2d", "2e", "2f", "3c", "3d", "3e", "4a", "4b", "4c", "4d", "4e", "4f", "4g",
             "5a", "5c", "5d", "5e", "6b", "6c", "6d"]
SNAP_COLS = ["subcat_id", "amazon_window", "qcomm_window", "amazon_revenue", "amazon_units", "listings", "brands",
             "median_price", "leading_brand", "leading_brand_share", "top5_share", "blinkit_revenue", "zepto_revenue",
             "instamart_revenue", "qcomm_units", "amazon_status", "qcomm_aisle", "aisle_platforms", "aisle_revenue"]
SUB_COLS = ["subcat_id", "subcategory", "group", "category", "marketplace_mapping", "chapter_present", "in_scope"]


def _isnum(v):
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool) and not pd.isna(v)


def _n(v):  # Excel N()
    return float(v) if _isnum(v) else 0.0


def calc(subs, snap, other, model):
    """subs/snap/other: DataFrames shaped like the raw tabs (None/NaN = blank). Returns one row per sub-category with
    status, ranked flag and the 35 mid-metric values (None = blank), as the workbook's Calc tab computes them."""
    st = model["settings"]
    snap = snap.set_index("subcat_id")
    other = other.set_index("subcat_id") if len(other) else other
    rows = []
    for _, s in subs.iterrows():
        sid = s.subcat_id
        sn = snap.loc[sid] if sid in snap.index else pd.Series(dtype=object)
        ot = other.loc[sid] if (len(other) and sid in other.index) else pd.Series(dtype=object)

        def g(row, col):
            v = row.get(col) if len(row) else None
            if v is None or (isinstance(v, float) and np.isnan(v)) or v == "":
                return None
            return v
        flag = s.in_scope
        flag_ok = not (flag is None or (isinstance(flag, float) and np.isnan(flag)) or (_isnum(flag) and flag == 0))
        in_scope = 1 if flag_ok and st["scope"].get(s.group, "Yes") == "Yes" else 0
        E, F, G, H = g(sn, "amazon_revenue"), g(sn, "amazon_units"), g(sn, "median_price"), g(sn, "brands")
        I, J = g(sn, "leading_brand_share"), g(sn, "top5_share")
        K, L, M, N = g(sn, "blinkit_revenue"), g(sn, "zepto_revenue"), g(sn, "instamart_revenue"), g(sn, "qcomm_units")
        R_ = g(sn, "aisle_platforms")
        O = 0 if R_ is None else str(R_).count("/") + 1
        KLM = [K, L, M]
        P = None if sum(_isnum(x) for x in KLM) == 0 else sum(_n(x) for x in KLM) / st["qc_months"]
        Q = None if (E is None and P is None) else _n(E) + _n(P)
        R = _n(F) + _n(N) / st["qc_months"]
        U = Q if _n(Q) > 0 else None
        status = "Out of scope" if in_scope == 0 else ("No data" if U is None else
                                                      ("Ranked" if U / 1e5 >= st["gate_lakh"] else "Below size gate"))
        pos = sum(1 for x in KLM if _isnum(x) and x > 0)
        v = {"1a": U, "1b": R if (Q is not None and R > 0) else None,
             "3a": None if Q is None else pos, "3b": _n(P) / Q if _n(Q) > 0 else None,
             "3f": _n(P) if _n(Q) > 0 else None, "3g": max(pos, O) if _n(Q) > 0 else None,
             "4h": (E / F) / G if (_n(E) > 0 and _n(F) > 0 and _n(G) > 0) else None,
             "5f": H if (H is not None and _n(E) > 0) else None, "5g": I if (I is not None and _n(E) > 0) else None,
             "5b": J if (J is not None and _n(E) > 0) else None,
             "6a": Q / R if (R > 0 and _n(Q) > 0) else None}
        for k in OTHER_IDS:
            v[k] = g(ot, k)
        rows.append({"subcat_id": sid, "subcategory": s.subcategory, "group": s.group, "in_scope": in_scope,
                     "status": status, "ranked": int(status == "Ranked"), "monthly_revenue": Q, **v})
    return pd.DataFrame(rows)


def score(c, model, qc_flag=False):
    """Port of the Scores tab: metric scores, output scores, checks cleared, tier, rank. qc_flag: a sub-category with
    no quick-commerce revenue (3f blank or 0) scores 0 on Qcomm Traction (user decision, 3 Dec 2026)."""
    st = model["settings"]
    c = c.reset_index(drop=True).copy()
    qc_absent = ~(pd.to_numeric(c["3f"], errors="coerce").fillna(0) > 0).values if qc_flag else None
    ranked = c.ranked == 1
    out = c[["subcat_id", "subcategory", "group", "status", "ranked"]].copy()
    for m in model["metrics"]:
        vals = pd.to_numeric(c[m["id"]], errors="coerce")
        pool = vals[ranked & vals.notna()].values
        sc = []
        for i, x in enumerate(vals):
            if not ranked[i] or pd.isna(x):
                sc.append(np.nan)
                continue
            if m["scale"] == "Rank":
                below, above = (pool < x).sum(), (pool > x).sum()
                if below + above == 0:
                    sc.append(50.0)
                else:
                    sc.append((above if m["lower_better"] else below) / (below + above) * 100)
            else:
                f, ce = m["floor"], m["ceiling"]
                if ce == f:
                    sc.append(50.0)
                else:
                    raw = (ce - x) / (ce - f) if m["lower_better"] else (x - f) / (ce - f)
                    sc.append(max(0.0, min(100.0, raw * 100)))
        out["s_" + m["id"]] = sc
    for o in model["output_order"]:
        ms = [m for m in model["metrics"] if m["output"] == o]
        w = np.array([m["weight"] for m in ms])
        S = out[["s_" + m["id"] for m in ms]].values.astype(float) if ms else np.zeros((len(out), 0))
        has = ~np.isnan(S)
        den = (has * w).sum(1)
        num_ = np.nansum(np.where(has, S, 0) * w, 1)
        val = np.where(den == 0, np.nan, num_ / np.where(den == 0, 1, den))
        if qc_flag and o == "Qcomm Traction":
            val = np.where(qc_absent, 0.0, val)
        val[~ranked.values] = np.nan
        out[o] = val
        out["clear_" + o] = np.where(np.isnan(val), np.nan, (val >= model["outputs"][o]["threshold"] - 1e-9).astype(float))  # tolerance: Excel rounds 59.99999999999999 to 60
    O = out[model["output_order"]].values.astype(float)
    CL = out[["clear_" + o for o in model["output_order"]]].values.astype(float)
    out["outputs_scored"] = (~np.isnan(O)).sum(1)
    out["checks_cleared"] = np.nansum(CL, 1).astype(int)
    out["share_cleared"] = np.where(out.outputs_scored == 0, 0, out.checks_cleared / out.outputs_scored.replace(0, 1))
    out["average_score"] = [np.nanmean(r) if (~np.isnan(r)).any() else 0 for r in O]
    must = np.array([model["outputs"][o]["must"] for o in model["output_order"]])
    out["must_clears_ok"] = [int(not any(must[j] and not np.isnan(O[i, j]) and CL[i, j] == 0 for j in range(len(must))))
                             for i in range(len(out))]
    tiers = []
    for i, r in out.iterrows():
        if r.ranked != 1:
            tiers.append(r.status)
        elif r.outputs_scored < st["min_outputs"]:
            tiers.append("Not enough data")
        elif r.must_clears_ok == 0:
            tiers.append("Low priority")
        elif r.share_cleared >= st["priority"] / 6 - 1e-9:
            tiers.append("Priority")
        elif r.share_cleared >= st["worth"] / 6 - 1e-9:
            tiers.append("Worth a look")
        else:
            tiers.append("Low priority")
    out["tier"] = tiers
    rowno = np.arange(len(out)) + 5  # Scores rows start at 5
    key = np.where(out.ranked == 1, (out.outputs_scored >= st["min_outputs"]) * 1e6 + out.share_cleared.round(6) * 1e4
                   + out.average_score - rowno / 1e6, np.nan)
    out["sort_key"] = key
    out["rank"] = [np.nan if np.isnan(k) else int((key[~np.isnan(key)] > k).sum() + 1) for k in key]
    return out


# ------------------------------------------------------------------------------------ verification on the workbook
def _sheet_df(ws, header_row=1, first_data=2):
    hdr = [ws.cell(header_row, c).value for c in range(1, ws.max_column + 1)]
    rows = []
    for r in ws.iter_rows(min_row=first_data, values_only=True):
        if r[0] is None:
            continue
        rows.append(dict(zip(hdr, r)))
    return pd.DataFrame(rows, columns=hdr)


def verify(model=None, path=WB, n_show=8):
    model = model or read_model(path)
    wb = openpyxl.load_workbook(path, data_only=True)
    subs = _sheet_df(wb["Raw_Subcategories"])
    snap = _sheet_df(wb["Raw_Snapshot"])
    other = _sheet_df(wb["Raw_Other_Metrics"], 1, 3)
    other = other[other.subcat_id.astype(str).str.startswith("SC")] if len(other) else other
    sc = score(calc(subs, snap, other, model), model)
    ws = wb["Scores"]
    hdr = {ws.cell(4, c).value: c for c in range(1, ws.max_column + 1)}
    cached = {}
    for r in range(5, ws.max_row + 1):
        sid = ws.cell(r, 1).value
        if sid:
            cached[sid] = {k: ws.cell(r, hdr[k]).value for k in OUTPUT_NAMES + ["Tier", "Rank", "Checks cleared", "Outputs scored"]}
    bad_out = bad_tier = bad_rank = 0
    for _, r in sc.iterrows():
        cv = cached[r.subcat_id]
        for o in OUTPUT_NAMES:
            a, b = r[o], cv[o]
            if (pd.isna(a) and b not in (None, "")) or (not pd.isna(a) and (not _isnum(b) or abs(a - b) > 1e-6)):
                bad_out += 1
        bad_tier += r.tier != cv["Tier"]
        bad_rank += not ((pd.isna(r["rank"]) and cv["Rank"] in (None, "")) or r["rank"] == cv["Rank"])
    lines = [f"Engine check against the workbook's cached Scores ({len(sc)} rows, {int(sc.ranked.sum())} ranked): "
             f"output-score mismatches {bad_out}, tier mismatches {bad_tier}, rank mismatches {bad_rank}."]
    sample = sc[sc.ranked == 1].sort_values("rank").head(n_show)
    for _, r in sample.iterrows():
        cv = cached[r.subcat_id]
        ours = " / ".join("-" if pd.isna(r[o]) else f"{r[o]:.1f}" for o in OUTPUT_NAMES)
        theirs = " / ".join("-" if cv[o] in (None, "") else f"{cv[o]:.1f}" for o in OUTPUT_NAMES)
        lines.append(f"  {r.subcategory}: engine {ours} | {r.tier} #{int(r['rank'])}; workbook {theirs} | {cv['Tier']} #{cv['Rank']}")
    print("\n".join(lines))
    return bad_out + bad_tier + bad_rank == 0, lines


# ------------------------------------------------------------------------------------------------ our Amazon data
def group_map():
    gm = {}
    for w in (1, 2, 3, 4, 6):
        gm.update(json.load(open(f"runs/_target/waves/wave{w}_subcats.json")))
    cm = pd.read_csv(CAT_MARKET)
    gm.update(cm.drop_duplicates("subcategory").set_index("subcategory").group.to_dict())
    return gm


def _slug(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


VACUUM_TITLE = r"vacuum\s*cleaner|wet\s*(?:&|and|n|/)?\s*dry\s*vac|vacuum\s*blower|shop\s*vac"
VACUUM_ACCESSORY = r"mop\s*pad|replacement|compatible\s*(?:with|for)|^\W*\d+\s*pcs|accessor(?:y|ies)\s*(?:kit|set)"  # spare parts, not machines


def load_amazon():
    dq = json.load(open("pipeline/data_quality.json"))["exclude_asins"]
    gm = group_map()
    names = {_slug(k): k for k in gm}
    parts = []
    w1 = pd.read_csv(W1, low_memory=False)
    w1["wave"] = 1
    cut = w1.sub_category == "Cutlery"
    w1 = w1[~cut | w1.Subcategory.isin(["Tableware", "Flatware Sets", "Spoons", "Sets", "Cutlery"])]
    # Kitchen Tools & Utensils and Kitchen Storage Containers: 50+ a month at first, 20-49 band added by the 6 Dec gap-fill
    parts.append(w1)
    for f in sorted(glob.glob(os.path.join(W2_FINAL, "w2_cat_*.csv"))):
        label = os.path.basename(f)[len("w2_cat_"):-4]
        if label in W2_BANDED:
            continue
        d = pd.read_csv(f, low_memory=False)
        d["sub_category"] = names.get(_slug(label), label)
        d["wave"] = 2
        parts.append(d)
    for label in W2_BANDED:
        fs = sorted(glob.glob(os.path.join(W2_BANDS, f"w2_cat_{label}__*.csv")))
        if not fs:
            raise SystemExit(f"no price-split files for {label}")
        d = pd.concat([pd.read_csv(f, low_memory=False) for f in fs]).drop_duplicates("ASIN")
        d["sub_category"] = names.get(_slug(label), label)
        d["wave"] = 2
        parts.append(d)
    for w, folder in ((3, W3), (4, W4), (6, W6)):
        for f in sorted(glob.glob(os.path.join(folder, f"w{w}_cat_*.csv"))):
            label = os.path.basename(f)[len(f"w{w}_cat_"):-4]
            d = pd.read_csv(f, low_memory=False)
            d["sub_category"] = names.get(_slug(label), label)
            d["wave"] = w
            parts.append(d)
    cols = ["sub_category", "wave", "ASIN", "Title", "Brand", "Category", "Subcategory", "Price", "ASIN Sales", "ASIN Revenue",
            "Sales Year Over Year (%)", "Last Year Sales", "Sales Trend (90 days) (%)", "Price Trend (90 days) (%)",
            "Listing Age (Months)", "Weight", "Review Count", "Reviews Rating", "snapshot", "Seller"]
    a = pd.concat([p.reindex(columns=cols) for p in parts], ignore_index=True)
    a = a[a.snapshot.astype(str) != "nov27_only"]
    a = a.drop_duplicates(["sub_category", "ASIN"])
    a = a[~a.ASIN.isin(dq)]
    # Vacuum cleaners are appliances, not hardware (user, 16 Dec): Amazon files wet & dry vacuums under Power Tools
    # (AGARO Ace Rs 5.1 Cr a month, Karcher, Bissell, Black+Decker) and a car vacuum under Glasses. Accessories stay.
    vac = (a.sub_category != "Vacuum Cleaners") & a.Title.astype(str).str.contains(VACUUM_TITLE, case=False) \
        & ~a.Title.astype(str).str.contains(VACUUM_ACCESSORY, case=False)
    a.loc[vac, "sub_category"] = "Vacuum Cleaners"
    a = a.drop_duplicates(["sub_category", "ASIN"])
    for c in ["Price", "ASIN Sales", "ASIN Revenue", "Sales Year Over Year (%)", "Last Year Sales", "Sales Trend (90 days) (%)",
              "Price Trend (90 days) (%)", "Listing Age (Months)", "Weight", "Review Count", "Reviews Rating"]:
        a[c] = num(a[c]).values
    a["group"] = a.sub_category.map(gm)
    from pipeline.brand_split import relabel  # one Amazon brand name, two companies (MILTON): split by seller
    a["Brand"] = relabel(a.Brand, a.ASIN, a.Seller)
    a["brand"] = a.Brand.fillna("").astype(str).str.strip()
    a["brand_key"] = a.brand.str.lower()
    a["generic"] = a.brand_key.isin(GENERIC)
    a["weight_kg"] = a.Weight * LB_TO_KG  # Black Box India exports weight in pounds (chimneys ~35, kettles ~2)
    return a.reset_index(drop=True)


def amazon_metrics(a, meaningful_rs_yr, qc_max_kg):
    rows = []
    for sc, d in a.groupby("sub_category"):
        rev, units = d["ASIN Revenue"].fillna(0), d["ASIN Sales"].fillna(0)
        tot, tot_u = rev.sum(), units.sum()
        price = d.Price
        med = price.median()
        br = d[~d.generic].groupby("brand_key").agg(rev=("ASIN Revenue", "sum"), name=("brand", "first"))
        br = br[br.rev > 0].sort_values("rev", ascending=False)
        top100 = d.sort_values("ASIN Revenue", ascending=False).head(100)
        t = top100[["Price", "ASIN Sales"]].dropna()
        rho = t["Price"].rank().corr(t["ASIN Sales"].rank()) if len(t) >= 10 else np.nan
        yo = d[d["Sales Year Over Year (%)"].notna() & (d["Sales Year Over Year (%)"] != 0)]
        tr = d[d["Sales Trend (90 days) (%)"].notna()]
        pt = d[d["Price Trend (90 days) (%)"].notna()]
        ag = d[d["Listing Age (Months)"].notna()]
        wt = d[d.weight_kg.notna() & (d.weight_kg > 0)]
        bands = pd.cut(price / med, [-np.inf, 0.6, 1.0, 1.6, np.inf], right=False) if med > 0 else None
        band_share = rev.groupby(bands, observed=False).sum() / tot if bands is not None else pd.Series(dtype=float)

        def wavg(x, col):  # plain revenue-weighted mean of the listing %s (kept for reference: outliers dominate it)
            w = x["ASIN Revenue"].fillna(0)
            return (x[col] * w).sum() / w.sum() / 100 if w.sum() > 0 else np.nan

        def agg(x, col):  # revenue now / implied base revenue (revenue / (1 + listing %)) - 1, i.e. growth of the set
            x = x[x[col] > -100]
            base = (x["ASIN Revenue"].fillna(0) / (1 + x[col] / 100)).sum()
            return x["ASIN Revenue"].fillna(0).sum() / base - 1 if base > 0 else np.nan
        rows.append({
            "subcategory": sc, "group": d.group.iloc[0], "wave": int(d.wave.iloc[0]),
            "amazon_revenue": tot, "amazon_units": tot_u, "listings": len(d), "brands": len(br),
            "median_price": med, "leading_brand": br.name.iloc[0] if len(br) else None,
            "leading_brand_share": br.rev.iloc[0] / tot if len(br) and tot else np.nan,
            "top5_share": br.rev.head(5).sum() / tot if len(br) and tot else np.nan,
            "2a": agg(yo, "Sales Year Over Year (%)"),
            "2a_coverage": yo["ASIN Revenue"].sum() / tot if tot else np.nan,
            "2a_wmean_raw": wavg(yo, "Sales Year Over Year (%)"),
            "2b": agg(tr, "Sales Trend (90 days) (%)"),
            "2b_wmean_raw": wavg(tr, "Sales Trend (90 days) (%)"),
            "2b_coverage": tr["ASIN Revenue"].sum() / tot if tot else np.nan,
            "2d": ag.loc[ag["Listing Age (Months)"] < 12, "ASIN Revenue"].sum() / ag["ASIN Revenue"].sum() if ag["ASIN Revenue"].sum() else np.nan,
            "2d_coverage": ag["ASIN Revenue"].sum() / tot if tot else np.nan,
            "3e": (wt.weight_kg <= qc_max_kg).mean() if len(wt) else np.nan,
            "3e_coverage": len(wt) / len(d),
            "4a": rho,
            "4b": rev[price > med].sum() / tot if tot else np.nan,
            "4c": agg(pt, "Price Trend (90 days) (%)"),
            "4c_wmean_raw": wavg(pt, "Price Trend (90 days) (%)"),
            "4f": rev[~d.generic].sum() / tot if tot else np.nan,
            "5a": int((br.rev * 12 >= meaningful_rs_yr).sum()),
            "5e": int((band_share >= 0.10).sum()) if len(band_share) else np.nan,
            "6c": (wt.weight_kg * wt["ASIN Sales"].fillna(0)).sum() / wt["ASIN Sales"].fillna(0).sum() if wt["ASIN Sales"].sum() else np.nan,
            "6c_coverage": wt["ASIN Sales"].sum() / tot_u if tot_u else np.nan,
            "leaves": "; ".join(d.groupby("Subcategory")["ASIN Revenue"].sum().sort_values(ascending=False).head(4).index.astype(str)),
        })
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------- quick commerce
def load_qcom(a, products=False, relabel=None):
    """Quick-commerce Rs a month (Sep-Oct 2026 average) and est. units per our sub-category and platform.
    products=True also returns the product-level table (Platform, Product ID, Category = aisle, sales, sub_category)."""
    leaf = (a.groupby(["Subcategory", "sub_category"])["ASIN Revenue"].sum().reset_index()
            .sort_values("ASIN Revenue", ascending=False))
    leaf_tot = leaf.groupby("Subcategory")["ASIN Revenue"].transform("sum")
    leaf["leaf_share"] = leaf["ASIN Revenue"] / leaf_tot
    leaf = leaf.drop_duplicates("Subcategory").set_index("Subcategory")
    m = pd.read_csv(QC_MATCH, dtype={"product_id": str})
    r = pd.read_csv(QC_RCA, dtype={"Product ID": str}, low_memory=False)
    r["month"] = r.Date.str[:7]
    r = r[r.month.isin(QC_MONTHS)]
    sz = pd.read_csv(QC_SIZES).drop_duplicates(["platform", "category", "month"])[["platform", "category", "month", "size_sp_cr"]]
    r = r.merge(sz, left_on=["Platform", "Category", "month"], right_on=["platform", "category", "month"], how="left")
    r["sales"] = r["Est. Category Share SP"] / 100 * r.size_sp_cr * 1e7
    r["units"] = r.sales / r.SP.where(r.SP > 0)
    p = (r.groupby(["Platform", "Product ID", "Category"]).agg(sales=("sales", "sum"), units=("units", "sum"),
                                                               name=("Product Name", "first")).reset_index())
    p[["sales", "units"]] = p[["sales", "units"]] / len(QC_MONTHS)  # monthly average (absent month = 0 share)
    p = p.merge(m[["platform", "product_id", "amazon_leaf", "method"]], left_on=["Platform", "Product ID"],
                right_on=["platform", "product_id"], how="left")
    p["sub_category"] = p.amazon_leaf.map(leaf.sub_category)
    p.loc[~p.method.isin(["rule", "model"]), "sub_category"] = np.nan
    for sc_name, pat in QC_NAME_RULES.items():  # name fallback for sub-categories the leaf matcher cannot reach
        # a clear product name beats the matcher's model guess (sofa covers had gone to Table Cloths / Comforters,
        # shoe racks to Shelf Units); idols stay where wave 2 counted them (Showpieces & Figurines)
        free = p.sub_category.isna() | ((p.method == "model") & (sc_name != "Deity Idols & Frames"))
        hit = free & p.name.astype(str).str.contains(pat, case=False, regex=True)
        p.loc[hit, "sub_category"] = sc_name
    import re as _re
    name = p.name.astype(str).str.lower()
    garden_subs = {s for s, _ in QC_GARDEN_RULES if s and s != "Artificial Flowers"}
    in_aisle = p.Category.astype(str).str.contains(QC_GARDEN_AISLE, case=False, regex=True)
    def garden_rule(n):
        for s, pat in QC_GARDEN_RULES:
            if _re.search(pat, n):
                return s
        return None
    p.loc[in_aisle, "sub_category"] = name[in_aisle].map(garden_rule)
    stray = ~in_aisle & p.sub_category.isin(garden_subs) & ~name.str.contains(QC_GARDEN_NAME, regex=True)
    p.loc[stray, "sub_category"] = np.nan
    fresh = (p.sub_category == "Artificial Flowers") & name.str.contains(QC_FRESH_FLOWERS, regex=True) & ~name.str.contains(QC_ARTIFICIAL, regex=True)
    p.loc[fresh, "sub_category"] = np.nan
    if relabel is not None:  # category level: each product's category exactly as the category tree placed it
        # (sub-category match, or category-only when its Amazon leaf is outside our sub-categories), so category
        # figures here equal the Categories page; run `python -m pipeline.category_tree` first
        if not os.path.exists(TREE_PRODUCTS):
            raise SystemExit(f"{TREE_PRODUCTS} missing: run python -m pipeline.category_tree before --category")
        tp = pd.read_csv(TREE_PRODUCTS, dtype={"Product ID": str}).set_index(["Platform", "Product ID", "aisle"]).category
        key = pd.MultiIndex.from_arrays([p.Platform, p["Product ID"].astype(str), p.Category])
        p["sub_category"] = tp.reindex(key).values
        p.loc[~p.sub_category.isin(set(a.sub_category)), "sub_category"] = np.nan  # Furniture: no Amazon pull until wave 6
    cov = {"qcom_sales_total": p.sales.sum(), "qcom_sales_matched_leaf": p.loc[p.method.isin(["rule", "model"]), "sales"].sum(),
           "qcom_sales_mapped": p.loc[p.sub_category.notna(), "sales"].sum(),
           "leaves_matched": p.loc[p.method.isin(["rule", "model"]), "amazon_leaf"].nunique(),
           "leaves_mapped": p.loc[p.sub_category.notna(), "amazon_leaf"].nunique()}
    mapped = p[p.sub_category.notna()]
    by = mapped.pivot_table(index="sub_category", columns="Platform", values="sales", aggfunc="sum").reindex(columns=PLATFORMS)
    units = mapped.groupby("sub_category").units.sum()
    # aisle = the quick-commerce platform categories the sub-category's products sit in; for a sub-category with no
    # mapped products, the categories its group's other sub-categories sit in (the broad aisle it belongs to)
    cat_sales = p.groupby(["Platform", "Category"]).sales.sum()
    aisle_cats = mapped.groupby("sub_category").apply(lambda x: sorted(set(zip(x.Platform, x.Category))), include_groups=False)
    gm = a.drop_duplicates("sub_category").set_index("sub_category").group
    g_cats = {}
    for sc, cats in aisle_cats.items():
        g_cats.setdefault(gm[sc], set()).update(cats)
    aisle = {}
    for sc in gm.index:
        own = sc in aisle_cats.index
        cats = set(aisle_cats[sc]) if own else g_cats.get(gm[sc], set())
        cats = {c for c in cats if cat_sales.get(c, 0) > 0}
        plats = [pl for pl in PLATFORMS if any(c[0] == pl for c in cats)]
        aisle[sc] = {"qcomm_aisle": "; ".join(f"{pl}: {c}" for pl, c in sorted(cats)) + ("" if own else " (group aisle)") if cats else None,
                     "aisle_platforms": "/".join(plats) if plats else None,
                     "aisle_revenue": sum(cat_sales.get(c, 0) for c in cats) if cats else None}
    q = pd.DataFrame(index=gm.index)
    for pl in PLATFORMS:
        q[pl.lower() + "_revenue"] = by[pl] if pl in by else np.nan
    q["qcomm_units"] = units
    q["qcom_products"] = mapped.groupby("sub_category").size()
    for k in ["qcomm_aisle", "aisle_platforms", "aisle_revenue"]:
        q[k] = [aisle[sc][k] for sc in q.index]
    leafmap = leaf.reset_index()[["Subcategory", "sub_category", "leaf_share"]]
    if products:
        return q, cov, leafmap, p
    return q, cov, leafmap


# ---------------------------------------------------------------------------------------------- build raw tabs
def tree_relabel():
    """Sub-category -> (category, super-category) from the category tree (pipeline/category_tree.TREE)."""
    from pipeline.category_tree import TREE
    return {sc: (c, s) for s, cats in TREE.items() for c, subs in cats.items() for sc in subs}


def build_raw(model, qcom_missing="blank", level="subcategory"):
    """Our sub-categories in the workbook's raw-tab shapes. qcom_missing='blank' leaves quick-commerce metrics blank
    for sub-categories with no mapped quick-commerce products (as asked); 'zero' reproduces what the workbook's own
    formulas do with blank platform revenue (3a = 0, 3b = 0, 3f = 0)."""
    a = load_amazon()
    relabel = None
    if level == "category":  # same products, rolled up to the 27 tree categories (group = super-category)
        tr = tree_relabel()
        miss = set(a.sub_category) - set(tr)
        if miss:
            raise SystemExit(f"sub-categories not on the category tree: {sorted(miss)}")
        relabel = {k: v[0] for k, v in tr.items()}
        a["group"] = a.sub_category.map(lambda x: tr[x][1])
        a["sub_category"] = a.sub_category.map(relabel)
    am = amazon_metrics(a, DEFAULT_MEANINGFUL_RS_YR, DEFAULT_QC_MAX_KG)
    q, cov, leafmap = load_qcom(a, relabel=relabel)
    am = am.merge(q, left_on="subcategory", right_index=True, how="left")
    am = am.sort_values(["group", "amazon_revenue"], ascending=[True, False]).reset_index(drop=True)
    am.insert(0, "subcat_id", [f"SC{i + 1:03d}" for i in range(len(am))])
    subs = pd.DataFrame({"subcat_id": am.subcat_id, "subcategory": am.subcategory, "group": am.group, "category": "Home",
                         "marketplace_mapping": "Amazon: " + am.leaves.fillna("") + np.where(am.qcomm_aisle.notna() & am.qcom_products.notna(),
                                                                                           " | Qcomm: " + am.qcomm_aisle.fillna(""), ""),
                         "chapter_present": 0, "in_scope": 1})
    snap = pd.DataFrame({"subcat_id": am.subcat_id, "amazon_window": "Last 30 days (to 26 Nov - 2 Dec 2026)",
                         "qcomm_window": np.where(am.qcom_products.notna(), "Sep-Oct 2026 monthly avg", None),
                         **{c: am[c] for c in ["amazon_revenue", "amazon_units", "listings", "brands", "median_price", "leading_brand",
                                               "leading_brand_share", "top5_share", "blinkit_revenue", "zepto_revenue",
                                               "instamart_revenue", "qcomm_units"]},
                         "amazon_status": "Complete", "qcomm_aisle": am.qcomm_aisle, "aisle_platforms": am.aisle_platforms,
                         "aisle_revenue": am.aisle_revenue})
    has_qc = am.qcom_products.notna()
    if qcom_missing == "zero":
        pass  # blank platform revenue; the workbook's formulas turn it into 0 platforms / 0 share / Rs 0
    other = pd.DataFrame({"subcat_id": am.subcat_id, "subcategory": am.subcategory})
    for k in OTHER_IDS:
        other[k] = am[k] if k in am else np.nan
    other["2f"] = np.nan
    other["6b"] = np.nan
    if KEEPA_METRICS:  # Keepa history of each sub-category's top 20 (pipeline/keepa_metrics.py), normal months only
        f = "runs/_keepa/history_metrics_category.csv" if level == "category" else "runs/_keepa/history_metrics.csv"
        k = pd.read_csv(f).set_index("category" if level == "category" else "sub_category")
        for mid, col in KEEPA_METRICS.items():
            other[mid] = other.subcategory.map(k[col])  # replaces the Black Box proxy for 4c
    for mid in BLANK_METRICS:
        other[mid] = np.nan
    return subs, snap, other, am, cov, leafmap, has_qc


def run_engine(subs, snap, other, model, has_qc=None, qcom_missing="blank", qc_flag=False):
    c = calc(subs, snap.replace({np.nan: None}), other.replace({np.nan: None}), model)
    if model.get("economics_v2"):
        c = economics_inputs(c)
    if qcom_missing == "blank" and has_qc is not None:
        no = ~has_qc.values
        for k in ["3a", "3b", "3f"]:
            c.loc[no, k] = None
    return c, score(c, model, qc_flag)


def ours(model):
    """The model as applied to our data: workbook settings plus WEIGHT_OVERRIDES."""
    import copy
    m = copy.deepcopy(model)
    for x in m["metrics"]:
        if x["id"] in WEIGHT_OVERRIDES:
            x["weight"] = WEIGHT_OVERRIDES[x["id"]]
        for k, v in METRIC_OVERRIDES.get(x["id"], {}).items():
            if k != "built":
                x[k] = v
    m["economics_v2"] = True
    return m


# ---------------------------------------------------------------------------------------------- filled workbook
def write_filled(subs, snap, other, model, focus, path):
    wb = openpyxl.load_workbook(WB)
    n_tpl = wb["Raw_Subcategories"].max_row - 1
    if len(subs) > n_tpl:
        raise SystemExit(f"{len(subs)} sub-categories > {n_tpl} template rows: extend Calc/Scores rows first")

    def fill(ws, df, first_row, cols):
        for r in range(first_row, ws.max_row + 1):
            for c in range(1, ws.max_column + 1):
                ws.cell(r, c).value = None
        for i, row in enumerate(df[cols].itertuples(index=False)):
            for j, v in enumerate(row):
                if v is None or (isinstance(v, float) and np.isnan(v)):
                    v = None
                elif isinstance(v, (np.integer,)):
                    v = int(v)
                elif isinstance(v, (np.floating,)):
                    v = float(v)
                ws.cell(first_row + i, j + 1).value = v
    ct2 = wb["CT_Mid_to_Output"]
    for r in range(5, ct2.max_row + 1):
        mm = re.match(r"\s*(\d[a-z])\s*·", str(ct2.cell(r, 1).value or ""))
        if mm and mm.group(1) in WEIGHT_OVERRIDES:
            ct2.cell(r, 2).value = WEIGHT_OVERRIDES[mm.group(1)]
    if model.get("economics_v2"):  # Economics redesign: CT_Raw_to_Mid rows and the Calc 6a (ticket-size band) formula
        ct1 = wb["CT_Raw_to_Mid"]
        h1 = {str(ct1.cell(4, cc).value): cc for cc in range(1, ct1.max_column + 1) if ct1.cell(4, cc).value}
        for r in range(5, ct1.max_row + 1):
            o = METRIC_OVERRIDES.get(str(ct1.cell(r, h1["ID"]).value))
            if not o:
                continue
            ct1.cell(r, h1["Mid metric"]).value = o["name"]
            ct1.cell(r, h1["How it's built"]).value = o["built"]
            ct1.cell(r, h1["Direction (fixed)"]).value = "Lower is better" if o["lower_better"] else "Higher is better"
            ct1.cell(r, h1["Scale"]).value = o["scale"]
            if o["scale"] == "Fixed":
                ct1.cell(r, h1["Floor (Fixed)"]).value, ct1.cell(r, h1["Ceiling (Fixed)"]).value = o["floor"], o["ceiling"]
        cw = wb["Calc"]
        col = next(cc for cc in range(1, cw.max_column + 1) if str(cw.cell(4, cc).value or "").startswith("6a"))
        cw.cell(4, col).value = "6a Ticket size (band score)"
        a, b, cc_, d = TICKET_BAND
        for r in range(5, 5 + len(subs)):
            asp = f"Q{r}/R{r}"
            cw.cell(r, col).value = (f'=IF(AND(R{r}>0,N(Q{r})>0),100*MAX(0,MIN(1,IF({asp}<{b:g},(LOG10({asp})-LOG10({a:g}))/(LOG10({b:g})-LOG10({a:g})),'
                                     f'IF({asp}>{cc_:g},(LOG10({d:g})-LOG10({asp}))/(LOG10({d:g})-LOG10({cc_:g})),1)))),"")')
    fill(wb["Raw_Subcategories"], subs, 2, SUB_COLS)
    fill(wb["Raw_Snapshot"], snap, 2, SNAP_COLS)
    fill(wb["Raw_Other_Metrics"], other, 3, ["subcat_id", "subcategory"] + OTHER_IDS)
    # template rows beyond ours: clear Calc/Scores formula rows so empty rows do not show as "Out of scope";
    # the ranges ($5:$290) are unchanged, so copying a formula row down restores a row
    last = 4 + len(subs)
    for name in ["Calc", "Scores"]:
        ws = wb[name]
        for r in range(last + 1, ws.max_row + 1):
            for c in range(1, ws.max_column + 1):
                ws.cell(r, c).value = None
    # scope table: our groups (all scored); focus: our top-ranked sub-category
    st = wb["Settings"]
    groups = sorted(subs.group.unique())
    for r in range(14, 35):
        st.cell(r, 1).value = groups[r - 14] if r - 14 < len(groups) else None
        st.cell(r, 2).value = "Yes" if r - 14 < len(groups) else None
    for r in range(1, st.max_row + 1):
        if str(st.cell(r, 1).value or "").startswith("Focus subcategory"):
            st.cell(r, 2).value = focus
        if str(st.cell(r, 1).value or "").startswith("Months covered by the Qcomm"):
            st.cell(r, 3).value = "Our Qcomm figure is already the Sep-Oct 2026 monthly average, so 1"
    rd = wb["README"]
    rd["A2"] = ("FILLED COPY: raw tabs hold our 112 Amazon sub-categories (Black Box waves 1-3, 30 days to 26 Nov - 2 Dec 2026) "
                "and quick commerce (GobbleCube, Sep-Oct 2026 monthly average). Built by python -m pipeline.subcat_radar. "
                "Calc/Scores rows past our last sub-category were cleared; copy a formula row down to add rows.")
    wb.save(path)


def libreoffice_check(path, expected):
    """Recalculate the filled workbook with LibreOffice and compare tiers/ranks with the Python engine."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return "LibreOffice not available: the filled workbook was not recalculated here."
    tmp = tempfile.mkdtemp()
    try:
        subprocess.run([soffice, "--headless", "--calc", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", tmp, path],
                       check=True, capture_output=True, timeout=300)
    except Exception as e:  # noqa: BLE001
        return f"LibreOffice recalculation failed ({e}); not verified."
    out = os.path.join(tmp, os.path.basename(path))
    wb = openpyxl.load_workbook(out, data_only=True)
    ws = wb["Scores"]
    hdr = {ws.cell(4, c).value: c for c in range(1, ws.max_column + 1)}
    got = {}
    for r in range(5, 5 + len(expected)):
        got[ws.cell(r, 1).value] = {k: ws.cell(r, hdr[k]).value for k in OUTPUT_NAMES + ["Tier", "Rank"]}
    bad_t = bad_o = bad_r = 0
    for _, e in expected.iterrows():
        g = got.get(e.subcat_id)
        if g is None:
            bad_t += 1
            continue
        bad_t += g["Tier"] != e.tier
        bad_r += not ((pd.isna(e["rank"]) and g["Rank"] in (None, "")) or g["Rank"] == e["rank"])
        for o in OUTPUT_NAMES:
            a, b = e[o], g[o]
            if (pd.isna(a) and b not in (None, "")) or (not pd.isna(a) and (not _isnum(b) or abs(a - b) > 1e-6)):
                bad_o += 1
    summ = wb["Summary"]
    top = [summ.cell(r, 2).value for r in range(31, 36)]
    shutil.rmtree(tmp, ignore_errors=True)
    return (f"LibreOffice recalculated the filled workbook: vs the Python engine (workbook semantics), tier mismatches "
            f"{bad_t}, rank mismatches {bad_r}, output-score mismatches {bad_o} over {len(expected)} sub-categories; "
            f"Summary top 5 = {', '.join(str(t) for t in top)}.")


# ------------------------------------------------------------------------------------------------------- report
def fmt_cr(x):
    return "-" if pd.isna(x) else f"{x / 1e7:,.1f}"


def summary_md(model, sc, inputs, cov, leafmap, verify_lines, lo_line, mode_diff, has_qc, cm_check):
    st = model["settings"]
    unit = "categories (the 27 of the category tree; group = super-category)" if OUT == OUT_CATEGORY else "sub-categories"
    L = [f"# Subcategory Radar: our {len(sc)} Amazon {unit}", "",
         f"Model: `{WB}` (settings, scales, floors, ceilings, weights, thresholds and must-clear read from it at run time). "
         f"Size gate Rs {st['gate_lakh']:.0f} lakh a month; tiers Priority {st['priority']:.0f}/6, Worth a look {st['worth']:.0f}/6 "
         f"of scored checks; fewer than {st['min_outputs']} scored outputs = Not enough data. "
         f"Must-clear: {', '.join(o for o, v in model['outputs'].items() if v['must']) or 'none switched on'}.", "",
         "## Engine check", ""] + [f"- {l.strip()}" for l in verify_lines] + ["", f"- {lo_line}", "",
         "## Tier counts", ""]
    tc = sc.tier.value_counts()
    L += [f"- {k}: {v}" for k, v in tc.items()]
    L += ["", "## Top 25", "",
          "| # | Sub-category | Group | Demand | Momentum | Qcomm | Price res. | Room | Economics | Cleared | Tier | Rs Cr/mo |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    t = sc[sc["rank"].notna()].sort_values("rank").head(25)
    for _, r in t.iterrows():
        L.append(f"| {int(r['rank'])} | {r.subcategory} | {r.group} | " + " | ".join("-" if pd.isna(r[o]) else f"{r[o]:.0f}" for o in OUTPUT_NAMES)
                 + f" | {int(r.checks_cleared)}/{int(r.outputs_scored)} | {r.tier} | {fmt_cr(r.monthly_revenue)} |")
    L += ["", "## Data coverage per metric (sub-categories with a value, of 112; ranked ones in brackets)", "",
          "| Metric | Name | With value | Note |", "|---|---|---|---|"]
    notes = {"1a": "Amazon 30 days + quick commerce Sep-Oct monthly average",
             "1b": "Amazon units + quick-commerce est. units (sales / selling price)",
             "2a": "listings with non-zero Sales YoY %: revenue / implied last-year revenue - 1", "2b": "BLANK: to come as this year's Jun-Aug -> Sep-Nov revenue step / last year's search-volume step",
             "2e": "Keepa: top-20 products whose May-Jun -> Sep growth is 1.5x+ their sub-category's, selling 300+ in Sep", "2f": "Keepa: share of the top 20 not selling 300+ a month in Dec 2025",
             "4d": "Keepa: 1 - price / MRP over normal months, revenue-weighted", "4e": "Keepa: event-month revenue / normal-month revenue",
             "2d": "Listing Age < 12 months", "3a": "platforms with mapped sales > 0", "3b": "", "3f": "",
             "3g": "max(3a, platforms selling the aisle of the mapped products; group aisle when none map)",
             "3e": f"share of SKUs <= {DEFAULT_QC_MAX_KG:.0f} kg (no max weight in the workbook; Black Box weight in pounds)",
             "4h": "Amazon revenue / units / median listing price", "4a": "Spearman, price vs units, top 100 SKUs by revenue",
             "4b": "", "4c": "Keepa: price Sep 2026 vs Dec 2025, annualised, revenue-weighted",
             "4f": "brand not Generic / blank", "5f": "non-generic brands with sales", "5g": "", "5b": "",
             "5a": "brands with 30-day revenue x 12 >= Rs 1 Cr (no Parameters tab in the workbook)",
             "5e": "bands <0.6x, 0.6-1x, 1-1.6x, >1.6x median price with >= 10% of revenue",
             "6a": "ticket-size band score (100 at Rs 500-3,000 average price, (Amazon + qcom revenue) / units)", "6c": "freight burden: order-weighted kg per Rs 1,000 of average price"}
    ranked = sc.ranked == 1
    for m in model["metrics"]:
        v = pd.to_numeric(inputs[m["id"]], errors="coerce")
        L.append(f"| {m['id']} | {m['name']} | {int(v.notna().sum())} ({int((v.notna() & ranked.values).sum())}) | {notes.get(m['id'], 'no source: blank')} |")
    L += ["", "## Caveats", "",
          "- **Festive window.** Amazon covers the 30 days to 26 Nov (wave 1) / 2 Dec (waves 2-3), right after Diwali; quick commerce "
          "is the Sep-Oct 2026 monthly average. Size and growth carry festive lift, unevenly by sub-category (gifting, decor, lights).",
          "- **Sales floors differ.** Wave 1 exports keep listings selling 5+ a month (20+ for Bakeware, Mugs, Glasses, Bottles, Flasks, "
          "Lunch Boxes, Spice, Kitchen Tools, Storage Containers); waves 2-3 keep 20+. Brand counts (5f, 5a), price bands and "
          "medians are not fully like for like across waves; wave-1 sub-categories at floor 5 show more small brands and listings.",
          f"- **Quick-commerce mapping.** Rs {cov['qcom_sales_total'] / 1e7:,.0f} Cr a month of quick-commerce sales in the export; "
          f"{cov['qcom_sales_matched_leaf'] / cov['qcom_sales_total']:.0%} is matched to an Amazon leaf "
          f"({cov['leaves_matched']} leaves) and {cov['qcom_sales_mapped'] / cov['qcom_sales_total']:.0%} lands on one of our sub-categories "
          f"({cov['leaves_mapped']} leaves). {int(has_qc.sum())} of 112 sub-categories have mapped quick-commerce sales; "
          f"for the other {int((~has_qc).sum())} the quick-commerce metrics 3a/3b/3f are left blank (3g still uses the group's aisle). "
          "The leaf-to-sub-category map takes the sub-category holding most of that leaf's Amazon revenue. Quick-commerce units are "
          "estimated as sales / selling price.",
          f"- **Blank vs zero.** The workbook's own formulas treat blank platform revenue as 0 (3a = 0 platforms, 3b = 0%, 3f = Rs 0) "
          f"whenever Amazon revenue exists, so the filled workbook scores those {int((~has_qc).sum())} sub-categories with zeros. "
          f"{mode_diff}",
          "- **Keepa history (6 Dec).** 2e, 2f, 4c, 4d, 4e come from the Keepa history of each sub-category's top 20 "
          "products (pipeline/keepa_metrics.py, runs/_keepa/history_metrics.csv). Festive-normalised: only normal months "
          "(Dec 2025, Feb-Jun, Sep 2026) are used; Jan, Jul, Aug, Oct, Nov carry sale or Diwali lift (Oct was 2.4x a normal month). "
          "4e is the event lift itself. 2e counts products growing 1.5x+ faster than their own sub-category (May-Jun -> Sep), so "
          "the shared seasonal swing cancels. 2b is blank: the normal-month trend tracked summer vs winter (fans +109%, air "
          "purifiers -57%); it is to come as this year's revenue step divided by last year's Amazon search-volume step. "
          "Category level: the same products pooled by tree category.",
          "- **Growth aggregation.** 2a is aggregated as revenue now / implied base revenue - 1, where each listing's "
          "base is its revenue / (1 + its %): the growth of the listing set, weighted by revenue. A plain revenue-weighted mean of "
          "the listing %s (columns *_wmean_raw in radar_inputs.csv) is dominated by a few listings at +1,000% to +400,000% "
          "(pooled listing YoY: median +17%, 99th percentile +4,100%) and gives a median sub-category YoY of +150%; the aggregate "
          "gives +16%. 2a covers only listings reporting a non-zero YoY (new listings have none); coverage in 2a_coverage.",
          "- **Not filled (no source yet):** 1c, 2b, 2c, 3c, 3d, 4g, 5c, 5d, 6b, 6d. Their weights drop out of each "
          "output's average, so Economics rests on 6a ticket size (44%) and 6c freight burden (56%).",
          "- **Brands.** Brand names case-folded; Generic / blank / (no brand) count as unbranded and are excluded from 5f, 5g, 5b, 5a.",
          f"- **Revenue check vs runs/_categories/category_market.csv:** {cm_check}",
          "- Data-quality ASIN exclusions (pipeline/data_quality.json) applied; wave 2 products seen only on 27 Nov are excluded."]
    return "\n".join(L) + "\n"


def main():
    global OUT
    model = read_model()
    ok, vlines = verify(model)
    if len(sys.argv) > 1 and sys.argv[1] == "verify":
        return
    if not ok:
        print("WARNING: engine does not reproduce the workbook; continuing so the differences can be inspected")
    level = "category" if "--category" in sys.argv else "subcategory"
    if level == "category":
        OUT = OUT_CATEGORY
    subs, snap, other, am, cov, leafmap, has_qc = build_raw(model, level=level)
    mo = ours(model)
    c, sc = run_engine(subs, snap, other, mo, has_qc, "blank", QC_PRESENCE_FLAG)
    cz, scz = run_engine(subs, snap, other, mo, None, "zero")  # workbook formulas: zeros, no presence flag
    os.makedirs(OUT, exist_ok=True)
    ids = [m["id"] for m in model["metrics"]]
    inputs = c[["subcat_id", "subcategory", "group", "status", "monthly_revenue"] + ids + ["6a_asp", "6c_kg"]].copy()
    extra = am.set_index("subcat_id")[["wave", "amazon_revenue", "amazon_units", "listings", "median_price", "leading_brand",
                                       "blinkit_revenue", "zepto_revenue", "instamart_revenue", "qcomm_units", "qcom_products",
                                       "aisle_platforms", "2a_coverage", "2a_wmean_raw", "2b_coverage", "2b_wmean_raw", "4c_wmean_raw", "2d_coverage",
                                       "3e_coverage", "6c_coverage", "leaves"]]
    inputs = inputs.merge(extra, left_on="subcat_id", right_index=True)
    inputs.to_csv(f"{OUT}/radar_inputs.csv", index=False)
    scores = sc.drop(columns=["sort_key"]).merge(c[["subcat_id", "monthly_revenue"]], on="subcat_id")
    scores.sort_values(["rank", "subcategory"], na_position="last").to_csv(f"{OUT}/radar_scores.csv", index=False)
    leafmap.to_csv(f"{OUT}/qcom_leaf_to_subcategory.csv", index=False)
    # cross-checks
    cm = pd.read_csv(CAT_MARKET)
    if level == "category":
        tr = tree_relabel()
        cm["subcategory"] = cm.subcategory.map(lambda x: tr.get(x, (x,))[0])
    cm = cm.groupby("subcategory").revenue.sum()
    rv = am.set_index("subcategory").amazon_revenue
    d = (rv / cm.reindex(rv.index) - 1).dropna()
    cm_check = (f"{len(d)} sub-categories compared; median difference {d.median():+.1%}, {int((d.abs() <= 0.03).sum())} within 3%, "
                f"largest {d.abs().idxmax()} {d.loc[d.abs().idxmax()]:+.1%}; total Rs {rv.sum() / 1e7:,.0f} Cr vs Rs {cm.reindex(rv.index).sum() / 1e7:,.0f} Cr.")
    print("revenue check:", cm_check)
    big = d[d.abs() > 0.03]
    if len(big):
        print("over 3%:", big.round(3).to_dict())
    mt = scores.merge(scz[["subcat_id", "tier"]].rename(columns={"tier": "tier_zero"}), on="subcat_id")
    nd = int((mt.tier != mt.tier_zero).sum())
    mode_diff = (f"Scoring them as zeros (workbook behaviour) instead of blank changes the tier of {nd} sub-categories"
                 + (f" ({', '.join(mt.loc[mt.tier != mt.tier_zero, 'subcategory'].head(8))})." if nd else "."))
    focus = scores.sort_values("rank").subcategory.iloc[0]
    path = f"{OUT}/Subcategory_Radar_filled.xlsx"
    other_wb = other.copy()  # Economics redesign: the workbook's 6c input is kg per Rs 1,000 (6a's band is a Calc formula)
    other_wb["6c"] = other_wb.subcat_id.map(c.set_index("subcat_id")["6c"])
    write_filled(subs, snap, other_wb, mo, focus, path)
    lo = libreoffice_check(path, scz)
    print(lo)
    open(f"{OUT}/radar_summary.md", "w").write(summary_md(model, sc.merge(c[["subcat_id", "monthly_revenue"]], on="subcat_id"),
                                                         inputs, cov, leafmap, vlines, lo, mode_diff, has_qc, cm_check))
    print(f"wrote {OUT}/radar_inputs.csv, radar_scores.csv, radar_summary.md, Subcategory_Radar_filled.xlsx")
    print(sc.tier.value_counts().to_string())


if __name__ == "__main__":
    main()
