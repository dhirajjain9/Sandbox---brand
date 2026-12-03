"""Build the static Brand Fit Screen dashboard from the run folders.

Usage:
    python -m pipeline.build_dashboard            # writes outputs/dashboard/index.html

Brands come from pipeline/brands.json (one entry per brand: key, name, group, category, run, about,
asof, channels, report, why). To add a brand, add an entry and rebuild. Reads, for each brand, runs/<run>/screen_scoring_inputs.csv, screen_scoring_mid.csv and
screen_scoring_outputs.csv, embeds them as JSON in one self-contained HTML page (no external
scripts), and writes it to outputs/dashboard/. Re-run after any rescore, then redeploy.
"""
import json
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


def radar_json():
    """Subcategory Radar scores (runs/_radar), written as radar.json for the Radar page."""
    f, g = ROOT / "runs" / "_radar" / "radar_scores.csv", ROOT / "runs" / "_radar" / "radar_inputs.csv"
    if not (f.exists() and g.exists()):
        return None
    sc, ip = pd.read_csv(f), pd.read_csv(g).set_index("subcategory")
    n = lambda v, d=3: None if pd.isna(v) else round(float(v), d)
    outs = ["Demand Size", "Momentum", "Qcomm Traction", "Price Resilience", "Room to Win", "Economics"]
    keep = ["1a", "1b", "2a", "2b", "2d", "3b", "3f", "3e", "4h", "4a", "4b", "4c", "4f", "5f", "5g", "5b", "5a", "5e", "6a", "6c"]
    extra = [k for k in ["6a_asp", "6c_kg"] if k in ip.columns]  # Economics redesign: raw price and weight behind the 6a/6c scores
    try:  # which metrics feed each check, with the weights in use (workbook + WEIGHT_OVERRIDES), for the hover explanations
        from pipeline import subcat_radar
        mets = [{"id": x["id"], "out": x["output"], "w": x["weight"]} for x in subcat_radar.ours(subcat_radar.read_model())["metrics"] if x["weight"] > 0]
    except Exception:
        mets = None
    rows = []
    for _, r in sc.iterrows():
        i = ip.loc[r.subcategory]
        rows.append({"name": r.subcategory, "slug": slug(r.subcategory), "group": r.group, "tier": r.tier, "rank": n(r["rank"], 0),
                     "cleared": n(r.checks_cleared, 0), "scored": n(r.outputs_scored, 0), "avg": n(r.average_score, 1),
                     "scores": [n(r[o], 1) for o in outs], "clear": [n(r["clear_" + o], 0) for o in outs],
                     "amz": n(i.amazon_revenue / 1e7, 2), "qc": n(((i.blinkit_revenue if pd.notna(i.blinkit_revenue) else 0) + (i.zepto_revenue if pd.notna(i.zepto_revenue) else 0)
                                                                  + (i.instamart_revenue if pd.notna(i.instamart_revenue) else 0)) / 1e7, 2),
                     "wave": n(i.wave, 0), "leader": None if pd.isna(i.leading_brand) else str(i.leading_brand),
                     "m": {k: n(i[k], 4) for k in keep + extra}, "s": {k: n(r["s_" + k], 0) for k in keep}})
    if mets is None and (OUT / "radar.json").exists():  # workbook not on this machine: keep the last metric map
        mets = json.loads((OUT / "radar.json").read_text()).get("mets")
    return {"outs": outs, "rows": rows, "mets": mets,
            "note": "Subcategory Radar (the team's model, data/raw/models/Subcategory_Radar_Sandbox.xlsx; weights, thresholds and tiers read from it). "
                    "Amazon: Helium 10 Black Box, every listing selling 20+ a month (wave 1: 5, 20 or 50), 30 days to 26 Nov-2 Dec 2026. "
                    "Quick commerce: GobbleCube, Sep-Oct 2026 average, matched to Amazon categories by product name. Scores rank each sub-category against the others (100 = best). "
                    "19 of 35 metrics have data; search, complaints, ads, D2C and quick-commerce growth are still blank. Festive window."}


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
        print(f"wrote radar.json ({len(rj['rows'])} sub-categories)")
    qj = qcom_json()
    if qj:
        (OUT / "qcom.json").write_text(json.dumps(qj, ensure_ascii=False, separators=(",", ":")))
        print(f"wrote qcom.json ({len(qj['cats'])} categories, {sum(len(c['rows']) for c in qj['cats']):,} brand rows)")
    (OUT / "index.html").write_text(html)
    print(f"wrote {OUT / 'index.html'} ({len(html):,} bytes, {len(data)} brands, {len(cats)} categories, {sum(len(c['subs']) for c in cats)} sub-categories)")


if __name__ == "__main__":
    main()
