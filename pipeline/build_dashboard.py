"""Build the static Brand Fit Screen dashboard from the run folders.

Usage:
    python -m pipeline.build_dashboard            # writes outputs/dashboard/index.html

Brands come from pipeline/brands.json (one entry per brand: key, name, group, category, run, about,
asof, channels, report, why). To add a brand, add an entry and rebuild. Reads, for each brand, runs/<run>/screen_scoring_inputs.csv, screen_scoring_mid.csv and
screen_scoring_outputs.csv, embeds them as JSON in one self-contained HTML page (no external
scripts), and writes it to outputs/dashboard/. Re-run after any rescore, then redeploy.
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "dashboard"

BRANDS = json.loads((ROOT / "pipeline" / "brands.json").read_text())

MID_FEEDS = {
    "M2": "SKU Spikiness, Concentration Risk", "M3": "SKU Spikiness", "M4": "Demand Durability",
    "M5": "Demand Durability", "M6": "Demand Durability", "M7": "Qcomm Traction", "M8": "Qcomm Traction",
    "M9": "Customer Quality Signal", "M10": "Pricing Power", "M11": "Pricing Power", "M12": "Concentration Risk",
    "M13": "Concentration Risk",
}
CHECK_MIDS = {
    "SKU Spikiness": "0.4 x M2 + 0.6 x M3", "Demand Durability": "0.4 x M4 + 0.3 x M5 + 0.3 x M6",
    "Qcomm Traction": "0.5 x M7 + 0.5 x M8", "Customer Quality Signal": "M9",
    "Pricing Power": "0.5 x M10 + 0.5 x M11", "Concentration Risk": "0.2 x M2 + 0.5 x M12 + 0.3 x M13",
}


def clean(v):
    return None if pd.isna(v) else (round(float(v), 4) if isinstance(v, float) else v)


STAGE_LABELS = [("brand_pull", "Brand pull"), ("competition", "Competition"), ("history", "Hero history"),
                ("keepa", "Keepa run"), ("chrome", "Chrome run"), ("scored", "Scored")]


def load(b):
    run = ROOT / b["run"]
    stages = [{"key": k, "label": l, "done": bool(b.get("stages", {}).get(k))} for k, l in STAGE_LABELS]
    if b.get("status") == "screening" or not (run / "screen_scoring_outputs.csv").exists():
        return {**b, "tier": "IN SCREENING", "clears": 0, "mustOk": False, "coverage": 0, "inputsScored": 0, "inputsTotal": 49,
                "checks": [], "mids": [], "inputs": [], "mustMissed": [], "stageList": stages}
    inp = pd.read_csv(run / "screen_scoring_inputs.csv")
    mid = pd.read_csv(run / "screen_scoring_mid.csv")
    out = pd.read_csv(run / "screen_scoring_outputs.csv")
    checks = [{"name": r.output, "must": r.must_clear == "Yes", "score": clean(r.score), "result": r.result,
               "coverage": int(r.input_coverage_pct), "formula": CHECK_MIDS.get(r.output, "")} for r in out.itertuples()]
    must_ok = not any(c["must"] and c["result"] == "Miss" for c in checks)
    clears = sum(c["result"] == "Clear" for c in checks)
    # Brand verdict: FIT = through both gates (must-clear checks) and 4+ of 6 checks met; otherwise NO FIT.
    tier = "FIT" if must_ok and clears >= 4 else "NO FIT"
    scored = inp["score"].notna()
    return {**b, "stageList": stages, "tier": tier, "clears": clears, "mustOk": must_ok,
            "coverage": round(float(inp.loc[scored, "weight"].sum() / inp["weight"].sum()) * 100),
            "inputsScored": int(scored.sum()), "mustMissed": [c["name"] for c in checks if c["must"] and c["result"] == "Miss"], "inputsTotal": len(inp), "checks": checks,
            "mids": [{"id": r.mid, "feeds": MID_FEEDS.get(r.mid, ""), "score": clean(r.score),
                      "coverage": round(float(r.weight_coverage) * 100), "scored": int(r.inputs_scored),
                      "total": int(r.inputs_total)} for r in mid.itertuples()],
            "inputs": [{"id": r.id, "mid": r.mid, "name": r.input, "dir": r.dir, "floor": clean(r.floor),
                        "ceiling": clean(r.ceiling), "weight": clean(r.weight), "value": clean(r.value),
                        "score": clean(r.score)} for r in inp.itertuples()]}


# Customer Quality before / after the category-relative method (26 Nov 2026), shown on the Method page
CQ_BEFORE = {"auradecor": 25.3, "milton": 29.2, "hokipo": 48.5, "cadlec": 21.7, "tekavo": 38.0}


def customer_quality(b):
    f = ROOT / b["run"] / "customer_quality.json"
    if not f.exists():
        return {}
    q = json.loads(f.read_text())
    d = q["derived"]
    cq = {k: q[k] for k in ["category_group", "rating", "category_rating", "rating_subcategories", "seller_negative_90d", "read"]}
    cq.update(d9b=d["9b"], d9c=d["9c"], d9d=d["9d"], median=d["category_seller_median"], peers=d["peer_sellers"])
    notes = {
        "9b": f"{q['sample_problem_share']:.0%} of reviews read; about {d['9b']:.0%} of buyers once corrected for a critical-heavy sample"
              if q["sample_design"] != "recent" else f"{q['sample_problem_share']:.0%} of the most recent reviews",
        "9c": f"{q['rating']:.2f} vs {q['category_rating']:.2f} for the same sub-categories",
        "9d": f"{q['seller_negative_90d']:.0%} negative vs a {d['category_seller_median']:.0%} median across {d['peer_sellers']} {q['category_group'].lower()} sellers",
    }
    return {"cq": cq, "inputNotes": notes}


def slug(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")


def categories(brands):
    """Group sub-category markets (runs/<run>/category_market.csv) under each brand's group."""
    norm = lambda s: str(s).casefold().replace(" ", "")
    groups = {}
    for b in brands:
        f = ROOT / b["run"] / "category_market.csv"
        if not f.exists():
            continue
        m = pd.read_csv(f)
        for name, t in m.groupby("subcategory"):
            g = groups.setdefault(b["group"], {})
            if name in g and g[name]["revenue"] >= t.revenue.sum():
                continue
            t = t.sort_values("revenue", ascending=False).reset_index(drop=True)
            rev, units = t.revenue.sum(), t.units.sum()
            y = t[t.yoy_pct.notna() & (t.yoy_units > 0)]
            prior = (y.yoy_units / (1 + y.yoy_pct / 100)).sum()
            screened = []
            for x in brands:
                keys = x["match"] if isinstance(x["match"], list) else [x["match"]]
                hit = t.index[t.brand.map(norm).isin(keys)]
                if len(hit):
                    i = hit[0]
                    screened.append({"key": x["key"], "rank": int(i) + 1, "revShare": round(t.revenue[i] / rev * 100, 1),
                                     "asp": clean(t.asp[i]), "rating": clean(t.rating[i])})
            g[name] = {"name": name, "slug": slug(name), "platform": t.platform[0], "period": t.period[0],
                       "revenue": float(rev), "units": int(units), "asp": round(rev / units), "brands": len(t),
                       "top5": round(t.revenue.head(5).sum() / rev * 100, 1),
                       "yoy": round((y.yoy_units.sum() / prior - 1) * 100, 1) if prior else None,
                       "yoyCoverage": round(y.yoy_units.sum() / units * 100) if units else 0,
                       "leader": t.brand[0], "screened": screened,
                       "top": [{"brand": r.brand, "revShare": round(r.revenue / rev * 100, 1), "unitShare": round(r.units / units * 100, 1),
                                "asp": clean(r.asp), "rating": clean(r.rating), "yoy": clean(r.yoy_pct),
                                "screened": next((x["key"] for x in brands if norm(r.brand) in (x["match"] if isinstance(x["match"], list) else [x["match"]])), None)}
                               for r in t.head(10).itertuples()]}
    wave = ROOT / "runs" / "_categories" / "category_market.csv"  # target-list category waves
    if wave.exists():
        w = pd.read_csv(wave)
        for (gname, name), t in w.groupby(["group", "subcategory"]):
            g = groups.setdefault(gname, {})
            if name in g:
                continue
            t = t.sort_values("revenue", ascending=False).reset_index(drop=True)
            rev, units = t.revenue.sum(), t.units.sum()
            y = t[t.yoy_pct.notna() & (t.yoy_units > 0)]
            prior = (y.yoy_units / (1 + y.yoy_pct / 100)).sum()
            g[name] = {"name": name, "slug": slug(name), "platform": t.platform[0], "period": t.period[0],
                       "revenue": float(rev), "units": int(units), "asp": round(rev / units) if units else 0, "brands": len(t),
                       "top5": round(t.revenue.head(5).sum() / rev * 100, 1) if rev else 0,
                       "yoy": round((y.yoy_units.sum() / prior - 1) * 100, 1) if prior else None,
                       "yoyCoverage": round(y.yoy_units.sum() / units * 100) if units else 0, "leader": t.brand[0], "screened": [],
                       "top": [{"brand": r.brand, "revShare": round(r.revenue / rev * 100, 1), "unitShare": round(r.units / units * 100, 1),
                                "asp": clean(r.asp), "rating": clean(r.rating), "yoy": clean(r.yoy_pct), "screened": None}
                               for r in t.head(10).itertuples()]}
    return [{"name": gname, "slug": slug(gname), "subs": sorted(subs.values(), key=lambda s: -s["revenue"]),
             "brandKeys": [b["key"] for b in brands if b["group"] == gname]} for gname, subs in sorted(groups.items())]


def qcom_json():
    """Quick-commerce categories x brands with Amazon 30-day sales, written beside index.html as qcom.json."""
    f = ROOT / "runs" / "_qcom" / "qcom_amazon_by_category.csv"
    if not f.exists():
        return None
    m = pd.read_csv(f)
    q = pd.read_csv(ROOT / "runs" / "_qcom" / "qcom_brand_sales.csv")
    size = q.drop_duplicates(["platform", "category", "month"]).set_index(["platform", "category", "month"])
    n = lambda v: None if pd.isna(v) else round(float(v), 2)
    cats = []
    for (pf, cat), g in m.groupby(["platform", "category"]):
        g = g.assign(_o=g.sales_sp_lakh_10.fillna(g.sales_mrp_lakh_10.fillna(0) / 3)).sort_values("_o", ascending=False)
        s = lambda mo, col: n(size[col].get((pf, cat, mo))) if (pf, cat, mo) in size.index else None
        cats.append({"p": pf, "c": cat, "slug": slug(pf + "-" + cat), "n": int((g.share_mrp_pct_10.fillna(0) > 0).sum()),
                     "m10": s("2026-10", "size_mrp_cr"), "s10": s("2026-10", "size_sp_cr"), "s09": s("2026-09", "size_sp_cr"),
                     "rows": [[r.brand, r.brand_key, n(r.skus_10), n(r.sales_sp_lakh_09), n(r.sales_sp_lakh_10), n(r.sales_mrp_lakh_10),
                               n(r.share_mrp_pct_10), n(r.amazon_revenue_30d_lakh), n(r.amazon_units_30d),
                               "capped" if r.capped_top500 is True else (r.amazon_status if isinstance(r.amazon_status, str) else "")]
                              for r in g.itertuples() if (r.share_mrp_pct_09 or 0) > 0 or (r.share_mrp_pct_10 or 0) > 0]})
    return {"asof": "Quick commerce: GobbleCube, Sep and Oct 2026. Amazon: Helium 10, 30 days to 26 Nov 2026.", "cats": cats}


def sourcing_json():
    """The team's brand universe with our Amazon / quick-commerce figures, written as sourcing.json."""
    f = ROOT / "runs" / "_sourcing" / "universe.csv"
    if not f.exists():
        return None
    u = pd.read_csv(f)
    n = lambda v: None if pd.isna(v) else round(float(v), 2)
    s = lambda v: None if pd.isna(v) else str(v)
    cols = ["brand", "ch_category", "secondary", "subcategory", "status", "outreach", "owner", "skip_reason", "comment",
            "file_amazon_cr", "file_blinkit_cr", "file_instamart_cr", "file_zepto_cr", "file_total_cr",
            "amz_full_cr", "amz_ratio", "amz_full_status", "amz_12m_cr", "amz_coverage", "qc_blinkit_cr", "qc_instamart_cr", "qc_zepto_cr", "qc_total_cr",
            "screen_key", "screen_verdict", "website"]
    rows = [[n(r[c]) if c.endswith("_cr") or c == "amz_ratio" else s(r[c]) for c in cols] for _, r in u.iterrows()]
    return {"cols": cols, "rows": rows,
            "note": "Workbook: CH dashboard, 26 Nov 2026 (Amazon from bestseller lists, quick commerce from GobbleCube, annualised x12). "
                    "Ours: Amazon full brand pull (Helium 10 API and Black Box, 30 days to 26 Nov 2026) x12, with the trailing 12 months where Helium 10 reports it (about 0.65x the festive figure); quick commerce at selling price, Sep-Oct 2026 average x12. "
                    "Both periods include the festive season."}


def _radar_rows(d, place):
    """Rows of one Radar run (runs/_radar or runs/_radar_category) for radar.json; place(name) -> (category, super)."""
    f, g = d / "radar_scores.csv", d / "radar_inputs.csv"
    if not (f.exists() and g.exists()):
        return []
    sc, ip = pd.read_csv(f), pd.read_csv(g).set_index("subcategory")
    n = lambda v, k=3: None if pd.isna(v) else round(float(v), k)
    keep = ["1a", "1b", "2a", "2b", "2d", "3b", "3f", "3e", "4h", "4a", "4b", "4c", "4f", "5f", "5g", "5b", "5a", "5e", "6a", "6c"]
    extra = [k for k in ["6a_asp", "6c_kg"] if k in ip.columns]  # Economics redesign: raw price and weight behind the 6a/6c scores
    q = lambda i, c: i[c] if c in i and pd.notna(i[c]) else 0
    rows = []
    for _, r in sc.iterrows():
        i = ip.loc[r.subcategory]
        cat, sup = place(r.subcategory)
        rows.append({"name": r.subcategory, "slug": slug(r.subcategory), "cat": cat, "catSlug": slug(cat) if cat else None, "super": sup, "tier": r.tier, "rank": n(r["rank"], 0),
                     "cleared": n(r.checks_cleared, 0), "scored": n(r.outputs_scored, 0), "avg": n(r.average_score, 1),
                     "scores": [n(r[o], 1) for o in RADAR_OUTS], "clear": [n(r["clear_" + o], 0) for o in RADAR_OUTS],
                     "amz": n(i.amazon_revenue / 1e7, 2), "qc": n((q(i, "blinkit_revenue") + q(i, "zepto_revenue") + q(i, "instamart_revenue")) / 1e7, 2),
                     "leader": None if pd.isna(i.leading_brand) else str(i.leading_brand),
                     "m": {k: n(i[k], 4) for k in keep + extra if k in i}, "s": {k: n(r["s_" + k], 0) for k in keep if "s_" + k in r}})
    return rows


RADAR_OUTS = ["Demand Size", "Momentum", "Qcomm Traction", "Price Resilience", "Room to Win", "Economics"]


def radar_json():
    """Subcategory Radar scores at both levels, written as radar.json for the Radar page: sub-categories (runs/_radar)
    and the 27 tree categories (runs/_radar_category, the same model with categories as units)."""
    tf = ROOT / "runs" / "_category_tree" / "tree.csv"
    t = pd.read_csv(tf) if tf.exists() else pd.DataFrame(columns=["super_category", "category", "sub_category"])
    s2c = {r.sub_category: (r.category, r.super_category) for r in t.itertuples()}
    c2s = {r.category: (r.category, r.super_category) for r in t.itertuples()}
    subs = _radar_rows(ROOT / "runs" / "_radar", lambda x: s2c.get(x, (None, None)))
    if not subs:
        return None
    cats = _radar_rows(ROOT / "runs" / "_radar_category", lambda x: c2s.get(x, (x, None)))
    for c in cats:  # which sub-categories sit under each category, with their own tiers (best first)
        c["subs"] = sorted([{"name": x["name"], "slug": x["slug"], "tier": x["tier"], "rank": x["rank"]} for x in subs if x["cat"] == c["name"]],
                           key=lambda x: x["rank"] or 1e9)
    try:  # which metrics feed each check, with the weights in use (workbook + WEIGHT_OVERRIDES), for the hover explanations
        from pipeline import subcat_radar
        model = subcat_radar.ours(subcat_radar.read_model())
        mets = [{"id": x["id"], "out": x["output"], "w": x["weight"]} for x in model["metrics"] if x["weight"] > 0]
        # the full metric list for the Method page: name, scale, direction, weight in use, coverage and how it is measured
        cov = {}
        summ = ROOT / "runs" / "_radar" / "radar_summary.md"
        if summ.exists():
            for ln in summ.read_text().splitlines():
                f = [x.strip() for x in ln.strip().strip("|").split("|")]
                if len(f) == 4 and re.fullmatch(r"\d[a-z]", f[0]):
                    cov[f[0]] = {"n": int(f[2].split()[0]), "note": f[3]}
        method = {"settings": {k: model["settings"][k] for k in ("gate_lakh", "min_outputs", "priority", "worth")},
                  "outs": [{"out": o, "bar": model["outputs"][o]["threshold"], "must": model["outputs"][o]["must"]} for o in model["output_order"]],
                  "metrics": [{"id": x["id"], "out": x["output"], "name": x["name"], "scale": x["scale"], "lower": bool(x["lower_better"]),
                               "w": round(x["weight"], 3), "n": cov.get(x["id"], {}).get("n"), "note": cov.get(x["id"], {}).get("note", "")}
                              for x in model["metrics"]]}
    except Exception:
        mets, method = None, None
    if mets is None and (OUT / "radar.json").exists():  # workbook not on this machine: keep the last metric map
        prev = json.loads((OUT / "radar.json").read_text())
        mets, method = prev.get("mets"), prev.get("method")
    supers = list(dict.fromkeys(t.super_category))
    return {"outs": RADAR_OUTS, "rows": subs, "cats": cats, "mets": mets, "method": method, "supers": supers,
            "catOrder": list(dict.fromkeys(t.category)),
            "note": "Subcategory Radar (the team's model, data/raw/models/Subcategory_Radar_Sandbox.xlsx; weights, thresholds and tiers read from it). "
                    "Amazon: Helium 10 Black Box, every listing selling 20+ a month (wave 1: 5, 20 or 50), 30 days to 26 Nov-2 Dec 2026. "
                    "Quick commerce: GobbleCube, Sep-Oct 2026 average, matched to Amazon categories by product name. Scores rank each unit against the others at the same level (100 = best); "
                    "the category view scores the 27 categories of the category tree as units (Furniture has no data until wave 6). "
                    "19 of 35 metrics have data; search, complaints, ads, D2C and quick-commerce growth are still blank. Festive window."}


def tree_json(cats):
    """The category tree (runs/_category_tree): super-category > category > sub-category with Amazon and quick
    commerce side by side, Radar tier, and the quick-commerce aisles and team sub-categories behind each category."""
    d = ROOT / "runs" / "_category_tree"
    if not (d / "tree.csv").exists():
        return None
    t, c, s = pd.read_csv(d / "tree.csv"), pd.read_csv(d / "categories.csv"), pd.read_csv(d / "super_categories.csv")
    am, tm = pd.read_csv(d / "qcom_aisle_map.csv"), pd.read_csv(d / "team_subcategory_map.csv")
    sc = ROOT / "runs" / "_radar" / "radar_scores.csv"
    rs = pd.read_csv(sc).set_index("subcategory") if sc.exists() else pd.DataFrame()
    cc = ROOT / "runs" / "_radar_category" / "radar_scores.csv"   # the same Radar run with categories as units
    rc = pd.read_csv(cc).set_index("subcategory") if cc.exists() else pd.DataFrame()
    checks = ["Demand Size", "Momentum", "Qcomm Traction", "Price Resilience", "Room to Win", "Economics"]
    n = lambda v, k=2: None if pd.isna(v) else round(float(v), k)
    # sub-category brand stats from the same product rows the Radar scores (radar_inputs + sub_top_brands)
    ri = ROOT / "runs" / "_radar" / "radar_inputs.csv"
    ri = pd.read_csv(ri).set_index("subcategory") if ri.exists() else pd.DataFrame()
    tb = pd.read_csv(d / "sub_top_brands.csv") if (d / "sub_top_brands.csv").exists() else pd.DataFrame(columns=["sub_category"])
    tops = {k: [{"b": x.brand, "cr": n(x.amazon_cr, 2), "s": n(x.share * 100, 1)} for x in g.itertuples()] for k, g in tb.groupby("sub_category")}
    out_c = []
    for r in c.itertuples():
        subs = []
        for x in t[t.category == r.category].itertuples():
            q = rs.loc[x.sub_category] if x.sub_category in rs.index else None
            i = ri.loc[x.sub_category] if x.sub_category in ri.index else None
            subs.append({"name": x.sub_category, "status": x.status, "amz": n(x.amazon_cr), "bl": n(x.blinkit_cr),
                         "ze": n(x.zepto_cr), "im": n(x.instamart_cr), "qc": n(x.qcom_cr),
                         "tier": None if q is None else q.tier, "rank": None if q is None else n(q["rank"], 0),
                         "cleared": None if q is None else n(q.checks_cleared, 0),
                         "leader": None if i is None or pd.isna(i.leading_brand) else str(i.leading_brand),
                         "lshare": None if i is None else n(i["5g"] * 100, 0), "top5": None if i is None else n(i["5b"] * 100, 0),
                         "brands": None if i is None else n(i["5f"], 0), "yoy": None if i is None else n(i["2a"] * 100, 1),
                         "top": tops.get(x.sub_category, []),
                         "team": None if pd.isna(x.team_subcategories) else x.team_subcategories})
        a = am[am.split.fillna("").str.contains(re.escape(r.category) + r" \d", regex=True)].copy()
        a["share"] = a.split.str.extract(re.escape(r.category) + r" (\d+)%")[0].astype(float) / 100
        a["cr"] = a.mapped_cr * a.share
        a = a.sort_values("cr", ascending=False)
        team = tm[tm.category == r.category]
        k = rc.loc[r.category] if r.category in rc.index else None
        radar = None if k is None else {
            "tier": k.tier, "rank": n(k["rank"], 0), "cleared": n(k.checks_cleared, 0), "avg": n(k.average_score, 1),
            "checks": [{"name": h, "score": n(k[h], 1), "met": bool(k["clear_" + h]) if pd.notna(k["clear_" + h]) else None}
                       for h in checks]}
        out_c.append({"radar": radar, "name": r.category, "slug": slug(r.category), "super": r.super_category, "n": int(r.sub_categories),
                      "covered": int(r.covered), "amz": n(r.amazon_cr), "bl": n(r.blinkit_cr), "ze": n(r.zepto_cr),
                      "im": n(r.instamart_cr), "qc": n(r.qcom_cr), "qcCat": n(r.qcom_category_only_cr),
                      "aisles": [{"p": x.platform, "a": x.aisle, "share": n(x.share, 3), "cr": n(x.cr)} for x in a.itertuples()],
                      "team": [{"name": x.team_subcategory, "status": x.status, "sub": None if pd.isna(x.sub_category) else x.sub_category}
                               for x in team.itertuples()],
                      "subs": subs})
    oos = tm[tm.status == "out of scope"]
    sup = [{"name": r.super_category, "slug": slug(r.super_category), "amz": n(r.amazon_cr), "qc": n(r.qcom_cr),
            "n": int(r.sub_categories), "cats": [x["slug"] for x in out_c if x["super"] == r.super_category]} for r in s.itertuples()]
    unl = am.assign(un=am.sales_cr - am.mapped_cr.fillna(0)).sort_values("un", ascending=False)
    return {"supers": sup, "cats": out_c, "nSubRanked": int(rs["rank"].notna().sum()) if len(rs) else None,
            "nCatRanked": int(rc["rank"].notna().sum()) if len(rc) else None,
            "qcom": {"total": n(am.sales_cr.sum()), "linked": n(am.mapped_cr.sum()),
                     "unlinked": [{"p": x.platform, "a": x.aisle, "cr": n(x.un)} for x in unl.head(12).itertuples()]},
            "team": {"total": len(tm), "status": tm.status.value_counts().to_dict(),
                     "oos": oos.groupby("amazon_category").team_subcategory.apply(list).to_dict()},
            "note": "Amazon: Helium 10 Black Box, our sub-category pulls (listings selling 5+ or 20+ a month), 30 days to 26 Nov-2 Dec 2026. "
                    "Quick commerce: GobbleCube, Sep-Oct 2026 monthly average at selling price; each product matched to an Amazon "
                    "category by name, then to our sub-category (or only to a category when its Amazon category is outside our "
                    "sub-categories). Team sub-categories: CH dashboard, 'Sub Categories Updated' (281)."}


# A screened brand whose own business is not in our category pulls (wave 6 furniture, or an Amazon brand name the
# pulls do not carry) is placed on the tree by its screening group instead.
GROUP_TO_TREE = {"Home fragrance": "Home Decor", "Kitchen appliances": "Cooking & Beverage Appliances",
                 "Home furnishing": "Curtains, Rugs & Covers", "Home & office furniture": "Furniture",
                 "Home decor & lighting": "Lighting"}
MIN_PULL_CR = 0.25   # brand sales in our pulls (Rs Cr a month) needed to place it by its own sales


def tree_place(data):
    """Put each screened brand on the category tree (pipeline/category_tree.TREE): the category holding most of its
    Amazon sales in our sub-category pulls, with its mix across categories; else GROUP_TO_TREE."""
    from pipeline.category_tree import TREE
    s2c = {sc: (c, sp) for sp, cs in TREE.items() for c, ss in cs.items() for sc in ss}
    c2s = {c: sp for sp, cs in TREE.items() for c in cs}
    try:
        from pipeline.subcat_radar import load_amazon
        a = load_amazon()
    except Exception as e:  # raw pulls not on this machine: keep the screening group mapping
        print("tree_place: pulls unavailable, using screening groups:", e)
        a = None
    for d in data:
        m = d.get("match") or d["key"]
        m = m if isinstance(m, list) else [m]
        mix = []
        if a is not None:
            own = a[a.brand_key.map(lambda k: re.sub(r"[^a-z0-9()]", "", k)).isin(m)]  # brands.json match keys drop spaces
            r = own.assign(cat=lambda x: x.sub_category.map(lambda v: s2c.get(v, (None,))[0]))
            r = r.groupby("cat")["ASIN Revenue"].sum().sort_values(ascending=False)
            if r.sum() / 1e7 >= MIN_PULL_CR:
                mix = [{"cat": c, "slug": slug(c), "share": round(v / r.sum() * 100)} for c, v in r.items() if v / r.sum() >= 0.05]
        cat = mix[0]["cat"] if mix else GROUP_TO_TREE.get(d["group"])
        d.update({"treeCat": cat, "treeSlug": slug(cat) if cat else None, "super": c2s.get(cat, "Other"), "mix": mix,
                  "placedBy": "sales" if mix else "screening group"})


def screen_json():
    """Bulk brand screen (pipeline/brand_screen_bulk.py): every target and established brand on the six checks."""
    f = ROOT / "runs" / "_brand_screen" / "brand_scores.csv"
    if not f.exists():
        return None
    import numpy as np
    from pipeline.rescore import CHECKS
    r = pd.read_csv(f)
    names = [n for n, _, _ in CHECKS]
    cols = ["key", "brand", "tag", "tag_detail", "super_category", "category", "top_sub_category", "amazon_lakh_month",
            "qcom_lakh_month", "listings", "families"] + names + [n + " coverage" for n in names] + ["checks_met", "checks_scored", "gates_met", "verdict",
            "average_score", "coverage", "categories_10pct", "categories_list", "category_mix"]
    rows = [[None if (isinstance(v, float) and np.isnan(v)) else (round(v, 3) if isinstance(v, float) else v)
             for v in rec] for rec in r[cols].itertuples(index=False)]
    am = r[r.amazon_lakh_month > 0]
    by_tag = []
    for tag, g in r.groupby("tag"):
        a = am[am.tag == tag]
        by_tag.append({"tag": tag, "n": len(g), "fit": int((g.verdict == "FIT").sum()), "nofit": int((g.verdict == "NO FIT").sum()),
                       "nodata": int((g.verdict == "No Amazon data").sum()),
                       "med": [None if a.empty or pd.isna(a[n].median()) else round(float(a[n].median()), 1) for n in names],
                       "met": [None if a.empty else round(float((a[n] >= 60).mean()), 3) for n in names],
                       "avg": None if a.empty else round(float(a.average_score.median()), 1)})
    est = {"Established", "Listed", "Roll-up"}
    by_cat = []
    for (sup, cat), g in am.groupby(["super_category", "category"]):
        t, e = g[g.tag == "Target"], g[g.tag.isin(est)]
        by_cat.append({"super": sup, "cat": cat, "n": len(g), "target": len(t), "est": len(e),
                       "other": len(g) - len(t) - len(e), "fit": int((g.verdict == "FIT").sum()),
                       "t_avg": None if t.empty else round(float(t.average_score.median()), 1),
                       "e_avg": None if e.empty else round(float(e.average_score.median()), 1),
                       "best": g.sort_values("average_score", ascending=False).head(3).brand.tolist()})
    val = ROOT / "runs" / "_brand_screen" / "validation_vs_full_screens.csv"
    v = pd.read_csv(val) if val.exists() else pd.DataFrame()
    t = pd.read_csv(ROOT / "pipeline" / "templates" / "screen_scoring_inputs.csv")
    ids = [i for i in t.id if "in_" + i in r.columns and r["in_" + i].notna().any()]
    keepa = [i for i in ("3b", "4a", "10a", "10b", "10f") if "in_" + i in r.columns]
    bv = r.set_index("key").verdict
    vb = sorted(v.brand.unique()) if len(v) else []
    mism = [b for b in vb if b in bv.index and bv[b] != "NO FIT"]  # the full screens are all NO FIT
    cover = {"inputs": len(ids), "total": len(t), "weight": round(float(t[t.id.isin(ids)].weight.sum() / t.weight.sum()), 3),
             "median_coverage": round(float(am.coverage.median()), 3),
             "keepa_brands": int(r[["in_" + i for i in keepa]].notna().any(axis=1).sum()) if keepa else 0,
             "verdict_match": len(vb) - len(mism), "mismatch": [r.loc[r.key == b, "brand"].iloc[0] for b in mism],
             "by_check": {c: round(float((g.full_met == g.bulk_met).mean()), 2) for c, g in v.groupby("check")} if len(v) else {}}
    return {"cols": cols, "rows": rows, "checks": names, "by_tag": by_tag, "by_cat": by_cat, "cover": cover,
            "validation": {"brands": int(v.brand.nunique()) if len(v) else 0,
                           "agree": round(float((v.full_met == v.bulk_met).mean()), 2) if len(v) else None,
                           "rows": v.where(v.notna(), None).to_dict("records") if len(v) else []}}


def screen_detail_json():
    """Per-brand inputs + template + plain-language text for the #/scores "why" panel (loaded on first expand)."""
    f = ROOT / "runs" / "_brand_screen" / "brand_scores.csv"
    if not f.exists():
        return None
    import numpy as np
    from pipeline.rescore import CHECKS
    from pipeline import screen_explain as X
    r = pd.read_csv(f)
    t = pd.read_csv(ROOT / "pipeline" / "templates" / "screen_scoring_inputs.csv")
    tpl = [{"id": x.id, "mid": x.mid, "dir": x.dir, "lo": x.floor, "hi": x.ceiling, "w": x.weight,
            "label": X.INPUTS[x.id][0], "explain": X.INPUTS[x.id][1], "fmt": X.INPUTS[x.id][2],
            "src": X.INPUTS[x.id][3], "tech": x.input} for x in t.itertuples()]
    ids = [x["id"] for x in tpl if "in_" + x["id"] in r.columns]
    brands = {}
    for rec in r.itertuples(index=False):
        d = rec._asdict()
        vals = [None if pd.isna(d["in_" + i]) else round(float(d["in_" + i]), 6) for i in ids]
        brands[d["key"]] = {"v": vals, "basis": None if pd.isna(d.get("in_growth_basis")) else d["in_growth_basis"]}
    return {"ids": ids, "tpl": tpl, "modules": X.MODULES, "columns": X.COLUMNS,
            "checks": [{"name": n, "w": w, "gate": mc == "Yes", "explain": X.CHECKS[n]} for n, w, mc in CHECKS],
            "brands": brands}


def benchmarks_json():
    """Benchmark brands (runs/_brand_screen/audit_shortlist.csv, role Benchmark / Backup; user, 16-17 Dec): grouped by
    super-category and category group, keyed to the bulk screen (company groups applied) for the #/benchmarks page."""
    f = ROOT / "runs" / "_brand_screen" / "audit_shortlist.csv"
    if not f.exists():
        return None
    a = pd.read_csv(f)
    a = a[a.role.isin(["Benchmark", "Backup"])].copy()
    grp = json.loads((ROOT / "pipeline" / "brand_companies.json").read_text())["groups"]
    a["key_screen"] = a.key.map(lambda k: grp.get(k, k))
    if "group" not in a:
        a["group"] = None
    a["group"] = a.group.where(a.group.notna(), a.category)
    sup = ["Home Appliances", "Kitchen & Dining", "Furnishings", "Home Improvement & Decor"]
    t = pd.read_csv(ROOT / "pipeline" / "templates" / "screen_scoring_inputs.csv")
    rows = [{"key": r.key_screen, "no": r.no, "role": r.role, "super": r.super_category, "group": r.group,
             "category": r.category} for r in a.itertuples()]
    return {"rows": rows, "supers": sup, "n_inputs": int(len(t)), "n_modules": int(t.mid.nunique()),
            "groups": {"Home Improvement & Decor": ["Hardware, Laundry & Bathroom", "Consumables & Cleaning",
                                                   "Home Decor, Pooja, Lighting & Festive", "Garden & Plants",
                                                   "Furniture & Home Storage"]}}


def newscore_json():
    """Proposed new scorecard (variant D, NOT applied; doc 'Brand scorecard rebuild: proposal') for the #/newmodel page:
    every brand's six pillars, score, super-category bar and rank in its peer group, from pipeline.scorecard_workbook."""
    try:
        from pipeline.scorecard_workbook import build as sw_build, PILLARS
    except Exception:
        return None
    if not (ROOT / "runs" / "_brand_screen" / "scorecard_rebuild_variants.csv").exists():
        return None
    d, C, S, bm, flat, sbar = sw_build()
    d = d.reset_index()
    ren = {"key": "key", "Brand": "brand", "Tag": "tag", "Benchmark role": "role", "Super-category": "super",
           "Main category": "cat", "Category mix (10%+ of sales)": "mix", "Peer group (new model)": "peer", "Peers (N)": "peers",
           "Amazon Rs Cr/yr": "amz", "Qcom Rs Cr/yr": "qc", "Category Amazon Rs Cr/yr": "cat_amz", "Category qcom Rs Cr/yr": "cat_qc",
           "Old: checks met (of 6)": "old_met", "Old: verdict": "old_verdict", "New: qcom weight": "qw", "New: score": "score",
           "New: super-category bar": "bar", "New: benchmark-class (score >= bar)": "above", "New: rank in peer group": "rank",
           "New: size-neutral score (variant C)": "score_c", "Old vs new": "move"}
    for p in PILLARS:
        ren[f"New: {p}"] = "p_" + p
    d = d.rename(columns=ren)[list(ren.values())]
    n_all = len(d)
    d = d[d.score.notna()]
    cols = list(d.columns)
    rows = [[None if (isinstance(v, float) and v != v) else (v.item() if hasattr(v, "item") else v) for v in r]
            for r in d.itertuples(index=False)]
    # bottom-up (user, 18 Dec: 'weighted bottom up of new model and proper comparison of bottom up vs old model'):
    # every input's raw value and percentile among peers per brand; old-model side comes from screen_detail.json
    from pipeline.scorecard_workbook import input_percentiles, PILLAR_INPUTS
    from pipeline import screen_explain as X
    from pipeline.rescore import CHECKS as OLDC
    raw, pct, peer, noqc = input_percentiles()
    t = pd.read_csv(ROOT / "pipeline" / "templates" / "screen_scoring_inputs.csv").set_index("id")
    ids = [i for ins in PILLAR_INPUTS.values() for i in ins]
    pil_of = {i: p for p, ins in PILLAR_INPUTS.items() for i in ins}
    inputs = []
    for i in ids:
        m = t.loc[i, "mid"]
        oc = [(n, w[m]) for n, w, _ in OLDC if m in w]
        inputs.append({"id": i, "pillar": pil_of[i], "label": X.INPUTS[i][0], "explain": X.INPUTS[i][1], "fmt": X.INPUTS[i][2],
                       "dir": t.loc[i, "dir"], "module": X.MODULES.get(m, m),
                       "old": [{"check": n, "share": round(mw * float(t.loc[i, "weight"]), 4)} for n, mw in oc]})
    # old-model inputs the new model does not score (shown as notes / gaps)
    dropped = []
    for i, x in t.iterrows():
        if i in pil_of:
            continue
        oc = [(n, w[x.mid]) for n, w, _ in OLDC if x.mid in w]
        dropped.append({"id": i, "label": X.INPUTS[i][0], "module": X.MODULES.get(x.mid, x.mid),
                        "old": [{"check": n, "share": round(mw * float(x.weight), 4)} for n, mw in oc],
                        "measured": bool(("in_" + i) in pd.read_csv(ROOT / "runs" / "_brand_screen" / "brand_scores.csv", nrows=1).columns)})
    rd = lambda v, k: None if pd.isna(v) else round(float(v), k)
    det = {k: {"v": [rd(raw.at[k, i], 6) for i in ids], "p": [rd(pct.at[k, i], 1) for i in ids], "nq": bool(noqc.at[k])}
           for k in d.key if k in raw.index}
    bs = pd.read_csv(ROOT / "runs" / "_brand_screen" / "brand_scores.csv").set_index("key")
    oldc = [n for n, _, _ in OLDC]
    for k in det:
        det[k]["o"] = [rd(bs.at[k, n], 1) for n in oldc]
        det[k]["oc"] = [rd(bs.at[k, n + " coverage"], 2) if (n + " coverage") in bs.columns else None for n in oldc]
    return {"cols": cols, "rows": rows, "pillars": PILLARS, "flat_bar": round(flat, 1),
            "inputs": inputs, "dropped": dropped, "det": det,
            "old_checks": [{"name": n, "gate": g == "Yes", "explain": X.CHECKS[n]} for n, _, g in OLDC],
            "bars": {k: round(float(v), 1) for k, v in sbar.items()},
            "summary": {k: int(v) for k, v in d.move.value_counts().items()}, "not_scored": int(n_all - len(d))}


def main():
    data = [{**load(b), **customer_quality(b)} for b in BRANDS]
    changes = []
    for d in data:
        c = next((x for x in d["checks"] if x["name"] == "Customer Quality Signal"), None)
        if c and d["key"] in CQ_BEFORE:
            changes.append({"key": d["key"], "before": CQ_BEFORE[d["key"]], "after": c["score"],
                            "gate": "Met" if c["result"] == "Clear" else "Not met", "verdict": d["tier"]})
    for d in data:
        d["groupSlug"] = slug(d["group"])
    tree_place(data)
    cats = categories(BRANDS)
    html = (Path(__file__).with_name("dashboard_template.html").read_text()
            .replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
            .replace("/*__CATS__*/null", json.dumps(cats, ensure_ascii=False))
            .replace("/*__CQ__*/null", json.dumps(changes, ensure_ascii=False)))
    OUT.mkdir(parents=True, exist_ok=True)
    sj = sourcing_json()
    if sj:
        (OUT / "sourcing.json").write_text(json.dumps(sj, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote sourcing.json ({len(sj['rows']):,} brands)")
    rj = radar_json()
    if rj:
        (OUT / "radar.json").write_text(json.dumps(rj, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote radar.json ({len(rj['rows'])} sub-categories, {len(rj['cats'])} categories)")
    scj = screen_json()
    if scj:
        (OUT / "screen.json").write_text(json.dumps(scj, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote screen.json ({len(scj['rows']):,} brands scored)")
        sd = screen_detail_json()
        (OUT / "screen_detail.json").write_text(json.dumps(sd, ensure_ascii=False, separators=(",", ":")))
    bj = benchmarks_json()
    if bj:
        (OUT / "benchmarks.json").write_text(json.dumps(bj, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote benchmarks.json ({sum(r['role'] == 'Benchmark' for r in bj['rows'])} benchmark brands)")
    nj = newscore_json()
    if nj:
        (OUT / "newscore.json").write_text(json.dumps(nj, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote newscore.json ({len(nj['rows']):,} brands on the proposed new model)")
    tj = tree_json(cats)
    if tj:
        (OUT / "tree.json").write_text(json.dumps(tj, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote tree.json ({len(tj['supers'])} super-categories, {len(tj['cats'])} categories)")
    try:  # cross-platform quick-commerce view on the category tree (pipeline/qcom_view.py)
        from pipeline.qcom_view import build as qview_build
        qv = qview_build()
        (OUT / "qview.json").write_text(json.dumps(qv, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote qview.json ({len(qv['cats'])} categories, {len(qv['brands']):,} brands)")
    except FileNotFoundError as e:
        print("qview.json skipped (raw GobbleCube rows not on this machine):", e)
    qj = qcom_json()
    if qj:
        (OUT / "qcom.json").write_text(json.dumps(qj, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote qcom.json ({len(qj['cats'])} categories, {sum(len(c['rows']) for c in qj['cats']):,} brand rows)")
    (OUT / "index.html").write_text(html)
    print(f"wrote {OUT / 'index.html'} ({len(html):,} bytes, {len(data)} brands, {len(cats)} categories, {sum(len(c['subs']) for c in cats)} sub-categories)")


if __name__ == "__main__":
    main()
