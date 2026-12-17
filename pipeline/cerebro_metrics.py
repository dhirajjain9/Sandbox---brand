"""Cerebro (3c, 5a) and branded search (6a) per brand, from Helium 10 API pulls.

Inputs (written by the session that made the API calls, from the tool results, never retyped):
- data/raw/helium10/cerebro_audit/<ASIN>.csv (+ <ASIN>_p2.csv when the export ran past 10,000 rows):
  Keyword Research (Cerebro) on the brand's first hero ASIN, amazon.in, all keywords, parent + variations.
- data/raw/helium10/cerebro_audit/branded_search_volume.json: weekly search volume (trailing 30 days) of the brand
  name, Aug 2025 - Nov 2026.
The brand list is runs/_brand_screen/audit_shortlist.csv (first ASIN of hero_asins, keyword); pulled 8 Dec 2026 for
the 33 audit brands (user: 'use the API for the 33').

Rules are the full screens' (runs/2026-11-26_tekavo/keyword_paid_dependence.csv, h10_brand_search.csv):
- keywords containing the brand name (or a listed alias) are branded and left out of 3c and 5a;
- 3c = median organic rank over the 25 non-branded keywords with the highest search volume (unranked keywords not
  counted; fewer than 10 ranked = blank);
- 5a = search volume of keywords where the ASIN has a sponsored rank / search volume of keywords where it has an
  organic or sponsored rank (non-branded);
- 6a = median of the 3 monthly readings Sep-Nov 2026 / median Sep-Nov 2025 - 1 (user, 8 Dec: robust to one spike week),
  each month its last weekly point (run sheet D's reading, so the 33 API brands and the Chrome brands match; blank if any Sep-Nov 2025 month is missing or under 100). 6a_monthly_mean = the full
  screens' monthly-mean reading, kept for reference. Single-week spikes (5x+ the
  window's median) are flagged in spike_note, not removed (the full screens did not remove them either).

Chrome run sheet D (all 1,081 brands): data/raw/helium10/branded_search/branded_sv*.tsv, latest file; API rows win.
Output: runs/_brand_screen/h10_api_brand_metrics.csv (read by brand_screen_bulk when present).
Run: python -m pipeline.cerebro_metrics
"""
import glob
import json
import os
import re

import pandas as pd

RAW = "data/raw/helium10/cerebro_audit"
COMPANY = json.load(open("pipeline/brand_companies.json"))["groups"]
OUT = "runs/_brand_screen/h10_api_brand_metrics.csv"
# keyword actually queried when it differs from the shortlist's
SV_KEYWORD = {"amazon brand - solimo": "solimo"}
# other spellings / owner names that make a keyword branded
ALIASES = {
    "la opala": ["laopala", "la-opala"], "desidiya": ["desi diya"], "aquaguard": ["eureka forbes", "eureka"],
    "green soul": ["greensoul"], "mangaldeep": ["mangal deep"], "party propz": ["partypropz"],
    "story home": ["story@home", "story @ home", "storyhome"], "amazon brand solimo": ["solimo", "amazon brand"],
    "aura decor": ["auradecor"], "atomberg": ["atom berg"], "edt": ["edt "],
    # benchmark additions 17 Dec
    "borosil": ["larah"], "trident": ["mytrident", "my trident"], "nuuk": ["nuk"],
    "haus & kinder": ["haus kinder", "haus and kinder", "hausandkinder", "haus n kinder"],
    "scotch brite": ["scotch-brite", "scotchbrite", "scotch"],
}


def branded_re(keyword):
    words = [keyword] + ALIASES.get(keyword, [])
    pats = [r"\b" + re.escape(w.strip()) + r"\b" for w in words] + [re.escape(keyword.replace(" ", ""))]
    return re.compile("|".join(pats))


def cerebro(asin, keyword):
    fs = sorted(glob.glob(f"{RAW}/{asin}.csv") + glob.glob(f"{RAW}/{asin}_p2.csv"))
    if not fs:
        return {}
    k = pd.concat([pd.read_csv(f, encoding="utf-8-sig") for f in fs]).drop_duplicates("phrase_id")
    for c in ("organic_rank", "sponsored_rank"):  # a column is missing when the ASIN never ranks that way
        if c not in k:
            k[c] = float("nan")
    k["branded"] = k.phrase.astype(str).str.lower().str.contains(branded_re(keyword))
    nb = k[~k.branded]
    top = nb.sort_values("search_volume", ascending=False).head(25)
    ranked = top.organic_rank.dropna()
    vis = nb[nb.organic_rank.notna() | nb.sponsored_rank.notna()]
    paid = vis[vis.sponsored_rank.notna()]
    return {"cerebro_asin": asin, "cerebro_keywords": len(k), "branded_keywords": int(k.branded.sum()),
            "branded_sv": int(k[k.branded].search_volume.sum()), "visible_sv": int(vis.search_volume.sum()),
            "top25_ranked": len(ranked),
            "3c": float(ranked.median()) if len(ranked) >= 10 else None,
            "5a": float(paid.search_volume.sum() / vis.search_volume.sum()) if vis.search_volume.sum() > 0 else None}


def branded_search(points):
    s = pd.DataFrame(points)
    if s.empty:
        return {}
    s["month"] = s.date.str[:7]
    mean = s.groupby("month").search_volume.mean()
    m = s.sort_values("date").groupby("month").search_volume.last()  # run sheet D: last weekly point of each month
    a = [m.get(f"2025-{x}") for x in ("09", "10", "11")]
    b = [m.get(f"2026-{x}") for x in ("09", "10", "11")]
    out = {f"sv_{y}": round(v, 1) if v is not None else None for y, v in zip(
        ["2025-09", "2025-10", "2025-11", "2026-09", "2026-10", "2026-11"], a + b)}
    if None in a or None in b or sum(a) <= 0:
        return out
    if min(a) >= 100:  # run sheet D: any Sep-Nov 2025 month under 100 = too small to read
        out["6a"] = float(pd.Series(b).median() / pd.Series(a).median() - 1)  # median of the 3 monthly readings (user, 8 Dec)
        out["6a_sum_rule"] = sum(b) / sum(a) - 1  # run sheet D's sum, for reference
    am = [mean.get(f"2025-{x}") for x in ("09", "10", "11")]
    bm = [mean.get(f"2026-{x}") for x in ("09", "10", "11")]
    if None not in am + bm and sum(am) > 0:
        out["6a_monthly_mean"] = sum(bm) / sum(am) - 1  # the full screens' reading, for reference
    notes = []
    for y0, y1 in (("2025-09", "2025-11"), ("2026-09", "2026-11")):
        w = s[(s.month >= y0) & (s.month <= y1)].search_volume
        big = w[w > 5 * w.median()]
        if len(big):
            notes.append(f"{y0[:4]}: {len(big)} week(s) at {int(big.max()):,} vs median {int(w.median()):,}")
    out["spike_note"] = "; ".join(notes)
    return out


CHROME_SV = "data/raw/helium10/branded_search"  # run sheet D output (branded_sv*.tsv, latest file wins)
MONTHS_25, MONTHS_26 = ["2025-09", "2025-10", "2025-11"], ["2026-09", "2026-10", "2026-11"]


def chrome_branded():
    fs = sorted(glob.glob(f"{CHROME_SV}/branded_sv*.tsv"), key=os.path.getmtime)
    if not fs:
        return pd.DataFrame()
    t = pd.read_csv(fs[-1], sep="\t")
    lst = pd.read_csv("runs/_brand_screen/cerebro_list.csv")[["no", "brand"]]
    lst["no"] = lst["no"].str.replace("C", "B")
    sc = pd.read_csv("runs/_brand_screen/brand_scores.csv", usecols=["key", "brand"]).drop_duplicates("brand")
    t = t.merge(lst, on="no", how="left").merge(sc, on="brand", how="left")
    a, b = t[MONTHS_25].sum(axis=1, min_count=3), t[MONTHS_26].sum(axis=1, min_count=3)
    ok = a.notna() & b.notna() & (t[MONTHS_25].min(axis=1) >= 100)  # run sheet D: every Sep-Nov 2025 month 100+
    t["6a"] = (t[MONTHS_26].median(axis=1) / t[MONTHS_25].median(axis=1) - 1).where(ok)  # median rule (user, 8 Dec)
    t["6a_sum_rule"] = (b / a - 1).where(ok)
    t["sv_status"] = t.note.fillna("").map(lambda n: "no chart (re-read pending)" if n.startswith("no chart")
                                           else "no data" if n.startswith(("no data", "not in")) else "ok")
    t.loc[(t.sv_status == "ok") & t["6a"].isna(), "sv_status"] = "too short or under 100 a month"
    t["source"] = "Chrome run sheet D (" + os.path.basename(fs[-1]) + ")"
    return t.rename(columns={m: f"sv_{m}" for m in MONTHS_25 + MONTHS_26})[
        ["key", "brand", "keyword", "6a", "6a_sum_rule", "sv_status", "source"] + [f"sv_{m}" for m in MONTHS_25 + MONTHS_26]]


def main():
    a = pd.read_csv("runs/_brand_screen/audit_shortlist.csv")
    sv = json.load(open(f"{RAW}/branded_search_volume.json")) if os.path.exists(f"{RAW}/branded_search_volume.json") else {}
    recs = []
    for r in a.itertuples():
        asin = r.hero_asins.split()[0]
        kw = SV_KEYWORD.get(r.brand.lower(), r.keyword)
        rec = {"key": COMPANY.get(r.key, r.key),  # company group key (Frootle row is keyed ecovacs)
               "list_key": r.key, "no": r.no, "brand": r.brand, "keyword": kw, **cerebro(asin, r.keyword.lower())}
        d = sv.get(kw)
        if d and d.get("data"):
            rec.update(branded_search(d["data"]["points"]))
        rec["source"] = "Helium 10 API 8 Dec 2026 (1 hero ASIN)"
        if not os.path.exists(f"{RAW}/{asin}.csv") and not (d and d.get("data")):
            continue  # added to the list after the API pull (Solara, 16 Dec): keep its run sheet D reading
        recs.append(rec)
    out = pd.DataFrame(recs)
    ch = chrome_branded()
    if len(ch):
        ch = ch[ch.key.notna() & ~ch.key.isin(out.key)]
        out = pd.concat([out, ch], ignore_index=True)
        print("Chrome branded search:", ch.sv_status.value_counts().to_dict())
    if os.path.exists(OUT):  # keep earlier rows for keys this run no longer produces (e.g. brands removed from the screen)
        prev = pd.read_csv(OUT)
        out = pd.concat([out, prev[~prev.key.isin(out.key)]], ignore_index=True)
    out.to_csv(OUT, index=False)
    print(f"{len(out)} brands: 3c {out['3c'].notna().sum()}, 5a {out['5a'].notna().sum()}, 6a {out['6a'].notna().sum()}")
    print(out[out.no.notna()][["no", "brand", "3c", "5a", "6a", "6a_monthly_mean", "spike_note"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
