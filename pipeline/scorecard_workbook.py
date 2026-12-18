"""Workbook for the scorecard rebuild decision: old model vs proposed new model, one row per brand.

python -m pipeline.scorecard_workbook -> runs/_brand_screen/scorecard_old_vs_new.xlsx

Old = today's bulk screen (runs/_brand_screen/brand_scores.csv). New = proposal variant D
(runs/_brand_screen/scorecard_rebuild_variants.csv, built in the 17 Dec analysis; not applied).
Category sizes = runs/_category_tree/categories.csv (our pulls, Rs Cr a month -> x12).
"""
import json
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule, FormulaRule

OUT = "runs/_brand_screen/scorecard_old_vs_new.xlsx"
CHECKS = ["SKU Spikiness", "Demand Durability", "Qcomm Traction", "Customer Quality Signal", "Pricing Power",
          "Concentration Risk"]
PILLARS = ["Hero strength", "Momentum", "Customer", "Price discipline", "Quick commerce", "Breadth & defensibility"]
BAR = None  # read from the variants file


def build():
    r = pd.read_csv("runs/_brand_screen/brand_scores.csv")
    v = pd.read_csv("runs/_brand_screen/scorecard_rebuild_variants.csv", index_col=0)
    cats = pd.read_csv("runs/_category_tree/categories.csv")
    grp = json.load(open("pipeline/brand_companies.json"))["groups"]
    a = pd.read_csv("runs/_brand_screen/audit_shortlist.csv")
    a = a[a.role.isin(["Benchmark", "Backup"])]
    role = {grp.get(k, k): rl for k, rl in zip(a.key, a.role)}
    bench_keys = {grp.get(k, k) for k in a[a.role == "Benchmark"].key}
    bar = float(v[v.index.isin(bench_keys)].proposed_score.quantile(.25))
    # super-category bar (user, 17 Dec: 'it should be at a super category level vs overall'):
    # bar = 25th-percentile score of that super-category's own benchmark brands (4-7 each).
    bsc = r.set_index("key").super_category
    bv = v[v.index.isin(bench_keys)]
    sbar = bv.proposed_score.groupby(bsc.reindex(bv.index)).quantile(.25)

    # quick-commerce weight per category (same rule as the proposal)
    am = r[(r.amazon_lakh_month > 0) & r.super_category.notna()]
    cs = am.groupby("category")[["amazon_lakh_month", "qcom_lakh_month"]].sum()
    qs = cs.qcom_lakh_month / cs.sum(axis=1)
    qw = (qs / qs.median()).clip(0.25, 1.5)

    cat = cats.set_index("category")
    d = pd.DataFrame({"Brand": r.brand, "Tag": r.tag, "Benchmark role": r.key.map(role).fillna(""),
                      "Super-category": r.super_category, "Main category": r.category,
                      "Category mix (10%+ of sales)": r.category_mix.fillna("")})
    d.index = r.key
    vv = v.reindex(r.key)
    d["Peer group (new model)"] = vv.peer_group.values
    peer_n = v.peer_group.value_counts()
    d["Peers (N)"] = vv.peer_group.map(peer_n).values
    d["Amazon Rs Cr/yr"] = (r.amazon_lakh_month.fillna(0) * .12).round(1).values
    d["Qcom Rs Cr/yr"] = (r.qcom_lakh_month.fillna(0) * .12).round(1).values
    d["Total Rs Cr/yr"] = d["Amazon Rs Cr/yr"] + d["Qcom Rs Cr/yr"]
    d["Category Amazon Rs Cr/yr"] = (r.category.map(cat.amazon_cr) * 12).round(0).values
    d["Category qcom Rs Cr/yr"] = (r.category.map(cat.qcom_cr) * 12).round(0).values
    d["Brand share of category Amazon"] = (d["Amazon Rs Cr/yr"] / d["Category Amazon Rs Cr/yr"]).round(4)
    d["Brand share of category qcom"] = (d["Qcom Rs Cr/yr"] / d["Category qcom Rs Cr/yr"]).round(4)
    for c in CHECKS:
        d[f"Old: {c}"] = r[c].round(1).values
    d["Old: checks met (of 6)"] = r.checks_met.values
    d["Old: both gates met"] = r.gates_met.map({True: "Yes", False: "No"}).values
    d["Old: verdict"] = r.verdict.values
    d["Old: data coverage"] = r.coverage.round(2).values
    for p in PILLARS:
        d[f"New: {p}"] = vv[f"pillar_{p}"].values
    d["New: qcom weight"] = r.category.map(qw).round(2).where(vv.proposed_score.notna().values).values
    d["New: score"] = vv.proposed_score.round(1).values
    d["New: super-category bar"] = r.super_category.map(sbar).round(1).where(vv.proposed_score.notna().values).values
    d["New: benchmark-class (score >= bar)"] = np.where(vv.proposed_score.isna(), "",
                                                        np.where(vv.proposed_score.values >= d["New: super-category bar"].values, "Yes", "No"))
    d["New: above flat bar (reference)"] = np.where(vv.proposed_score.isna(), "", np.where(vv.proposed_score >= bar, "Yes", "No"))
    d["New: rank in peer group"] = vv.rank_in_peer_group.values
    d["New: top % of peers"] = (vv.rank_in_peer_group / vv.peer_group.map(peer_n)).round(3).values
    d["New: size-neutral score (variant C)"] = vv.size_neutral_score.round(1).values

    def change(row):
        if pd.isna(row["New: score"]):
            return "Not scored in new model (no Amazon home sales)"
        o = row["Old: verdict"] == "FIT"
        n = row["New: benchmark-class (score >= bar)"] == "Yes"
        return {(True, True): "FIT in both", (True, False): "FIT -> below bar", (False, True): "NO FIT -> above bar",
                (False, False): "Below in both"}[(o, n)]
    d["Old vs new"] = d.apply(change, axis=1)
    d = d.sort_values(["Super-category", "Main category", "New: score"], ascending=[True, True, False],
                      na_position="last")

    # categories sheet
    sc = d[d["New: score"].notna()]
    nz = lambda x: None if pd.isna(x) else round(x * 12)
    crow = []
    for _, c in cats.iterrows():
        b = sc[sc["Main category"] == c.category]
        crow.append({"Super-category": c.super_category, "Category": c.category,
                     "Amazon Rs Cr/yr": nz(c.amazon_cr), "Qcom Rs Cr/yr": nz(c.qcom_cr),
                     "Total Rs Cr/yr": nz(c.total_cr),
                     "Qcom share (tree)": round(c.qcom_cr / c.total_cr, 3) if c.total_cr else None,
                     "Qcom share used for weight (scored brands)": round(float(qs.get(c.category, np.nan)), 3) if c.category in qs else None,
                     "Qcom weight in new model": round(float(qw.get(c.category, np.nan)), 2) if c.category in qw else None,
                     "Peer group used": b["Peer group (new model)"].mode().iat[0] if len(b) else "",
                     "New: super-category bar": round(float(sbar.get(c.super_category, np.nan)), 1),
                     "Brands scored": len(b),
                     "Old: FIT brands": int((b["Old: verdict"] == "FIT").sum()),
                     "New: benchmark-class brands": int((b["New: benchmark-class (score >= bar)"] == "Yes").sum()),
                     "Benchmark brand(s)": ", ".join(b[b["Benchmark role"] == "Benchmark"].Brand)})
    C = pd.DataFrame(crow)

    # summary crosstab
    S = pd.crosstab(sc["Tag"], sc["Old vs new"], margins=True, margins_name="All")

    bm = d[d["Benchmark role"] == "Benchmark"].sort_values("New: score", ascending=False)
    return d, C, S, bm, bar, sbar


# Pillar inputs of the proposed model (variant D; same lists as the 17 Dec analysis that wrote the variants file).
PILLAR_INPUTS = {"Hero strength": ["2a", "2b", "4a", "4b"], "Momentum": ["3a", "3b", "3d", "4c", "6a"],
                 "Customer": ["9a", "9c"], "Price discipline": ["10a", "10e", "11a"],
                 "Quick commerce": ["7a", "7b", "7c", "7d", "8b", "8c"],
                 "Breadth & defensibility": ["12a", "12b", "12c", "12e", "13a"]}


def input_percentiles():
    """Bottom-up of the proposed model: each input's percentile among the brand's peers (tree category with 25+ scored
    brands, else super-category; 'lower is better' inputs flipped), the pillar = mean of the measured inputs, quick
    commerce = 0 for brands with no quick-commerce sales. Returns (raw values, percentiles, peer group), indexed by key."""
    r = pd.read_csv("runs/_brand_screen/brand_scores.csv")
    t = pd.read_csv("pipeline/templates/screen_scoring_inputs.csv").set_index("id")
    am = r[(r.amazon_lakh_month > 0) & r.super_category.notna()].copy().set_index("key")
    cnt = am.category.map(am.category.value_counts())
    am["peer"] = np.where(cnt >= 25, am.category, am.super_category)
    ids = [i for p in PILLAR_INPUTS.values() for i in p]
    raw = am[["in_" + i for i in ids]].copy()
    raw.columns = ids
    pct = pd.DataFrame(index=am.index)
    for i in ids:
        g = raw[i] if t.loc[i, "dir"] == "H" else -raw[i]
        pct[i] = g.groupby(am.peer).rank(pct=True) * 100
    noqc = ~(am.in_7a > 0)
    return raw, pct, am.peer, noqc

HEAD = PatternFill("solid", fgColor="1F3A5F")
OLDF = PatternFill("solid", fgColor="F3E9DC")
NEWF = PatternFill("solid", fgColor="E3EEF9")
SIZEF = PatternFill("solid", fgColor="EAF4EA")
GREEN = PatternFill("solid", fgColor="CDEBC9")
RED = PatternFill("solid", fgColor="F7CFCB")
THIN = Border(bottom=Side(style="thin", color="BBBBBB"))


def sheet(ws, df, widths=None, index=False):
    df = df.reset_index() if index else df
    cols = list(df.columns)
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=1, column=j, value=c)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for i, row in enumerate(df.itertuples(index=False), 2):
        for j, val in enumerate(row, 1):
            if isinstance(val, float) and np.isnan(val):
                val = None
            ws.cell(row=i, column=j, value=val)
    ws.row_dimensions[1].height = 48
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    for j, c in enumerate(cols, 1):
        L = get_column_letter(j)
        w = (widths or {}).get(c, max(10, min(28, len(str(c)) * 0.55 + 4)))
        ws.column_dimensions[L].width = w
        band = OLDF if c.startswith("Old") else NEWF if c.startswith("New") else SIZEF if ("Rs Cr" in c or "share" in c) else None
        fmt = None
        if "share" in c or "top %" in c or "coverage" in c:
            fmt = "0.0%"
        elif "Rs Cr" in c:
            fmt = "#,##0.0"
        for i in range(2, len(df) + 2):
            cell = ws.cell(row=i, column=j)
            if band is not None:
                cell.fill = band
            if fmt:
                cell.number_format = fmt
    return cols


def write():
    d, C, S, bm, bar, sbar = build()
    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    lines = [
        ("Brand scorecard: old model vs proposed new model", True),
        ("One row per brand in the bulk screen. Proposal only: the new model is not applied anywhere yet.", False),
        ("", False),
        ("Sheets", True),
        ("All brands: every brand, its size, old check scores and verdict, new pillar scores, new score and rank vs peers.", False),
        ("Benchmarks (21): the same columns for the 21 benchmark brands, sorted by new score.", False),
        ("Categories: total Amazon and quick-commerce size of each tree category, its quick-commerce weight, FIT and benchmark-class counts.", False),
        ("Old vs new summary: how many brands move between FIT / NO FIT and above / below the new bar, by tag.", False),
        ("", False),
        ("Size", True),
        ("Brand sales = Amazon last 30 days (Helium 10 Black Box, every export on disk, home listings) and quick commerce Sep-Oct 2026 (GobbleCube), x12 = Rs Cr a year at festive run-rate.", False),
        ("Category size = our category pulls (listings selling 5-20+ a month) placed on the category tree, Rs Cr a month x12. A brand's share can exceed what the category pull holds because brand pulls go below the category sales floor.", False),
        ("", False),
        ("Old model (today)", True),
        ("Six checks scored 0-100 on fixed bands; a check is met at 60. FIT = both gates (Customer Quality Signal, Pricing Power) met and 4+ of 6 checks met. Data coverage = share of the model's weight with measured inputs.", False),
        ("", False),
        ("New model (proposal, variant D)", True),
        ("Six pillars from 25 inputs every brand has. Each input = the brand's percentile among its peers (tree category if it has 25+ brands, else super-category); 50 = median brand.", False),
        ("Hero strength 2a, 2b, 4a, 4b | Momentum 3a, 3b, 3d, 4c, 6a | Customer 9a, 9c | Price discipline 10a, 10e, 11a | Quick commerce 7a, 7b, 7c, 7d, 8b, 8c (0 if not on quick commerce) | Breadth 12a, 12b, 12c, 12e, 13a.", False),
        ("Score = average of the pillars, quick commerce weighted by its category's quick-commerce share / median category share (14%), kept between 0.25 and 1.5.", False),
        ("Bar is set per super-category (user, 17 Dec): the 25th-percentile score of that super-category's own benchmark brands, so three in four of its benchmarks clear it. " + ", ".join(f"{k} {x:.1f}" for k, x in sbar.items()) + ". Benchmark-class = score at or above the brand's super-category bar.", False),
        (f"For reference, 'New: above flat bar' uses one bar of {bar:.1f} for all categories (the 25th-percentile benchmark score). The 'Old vs new' column and the summary use the super-category bar.", False),
        ("Size-neutral score (variant C) = the same without the count inputs 2a, 2b, 7d, 8c, 12e, for comparison.", False),
        ("Brands with no Amazon home sales are not scored in the new model (shown blank).", False),
        ("", False),
        ("Sources: runs/_brand_screen/brand_scores.csv, runs/_brand_screen/scorecard_rebuild_variants.csv, runs/_category_tree/categories.csv. Rebuild: python -m pipeline.scorecard_workbook. 17 Dec 2026.", False),
    ]
    for i, (t, b) in enumerate(lines, 1):
        c = ws.cell(row=i, column=1, value=t)
        c.font = Font(bold=b, size=14 if i == 1 else 11)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 140

    widths = {"Brand": 30, "Category mix (10%+ of sales)": 40, "Old vs new": 26, "Peer group (new model)": 26,
              "Main category": 24, "Super-category": 20, "Tag": 14}
    for name, df in [("All brands", d), ("Benchmarks (21)", bm)]:
        w = wb.create_sheet(name)
        cols = sheet(w, df, widths)
        n = len(df) + 1
        vj = get_column_letter(cols.index("Old: verdict") + 1)
        w.conditional_formatting.add(f"{vj}2:{vj}{n}", CellIsRule(operator="equal", formula=['"FIT"'], fill=GREEN))
        bj = get_column_letter(cols.index("New: benchmark-class (score >= bar)") + 1)
        w.conditional_formatting.add(f"{bj}2:{bj}{n}", CellIsRule(operator="equal", formula=['"Yes"'], fill=GREEN))
        for c in CHECKS:
            j = get_column_letter(cols.index(f"Old: {c}") + 1)
            w.conditional_formatting.add(f"{j}2:{j}{n}", CellIsRule(operator="greaterThanOrEqual", formula=["60"], fill=GREEN))
            w.conditional_formatting.add(f"{j}2:{j}{n}", CellIsRule(operator="lessThan", formula=["60"], fill=RED))
        sj = get_column_letter(cols.index("New: score") + 1)
        cj = get_column_letter(cols.index("New: super-category bar") + 1)
        w.conditional_formatting.add(f"{sj}2:{sj}{n}", FormulaRule(formula=[f'AND(ISNUMBER({sj}2),{sj}2>={cj}2)'], fill=GREEN))
    w = wb.create_sheet("Categories")
    sheet(w, C, {"Category": 30, "Benchmark brand(s)": 40, "Peer group used": 28})
    w = wb.create_sheet("Old vs new summary")
    sheet(w, S, {"Tag": 22}, index=True)
    wb.save(OUT)
    print(OUT, len(d), "brands;", d["New: score"].notna().sum(), "scored in new model; bar", round(bar, 1))
    print(d["Old vs new"].value_counts().to_string())


if __name__ == "__main__":
    write()
