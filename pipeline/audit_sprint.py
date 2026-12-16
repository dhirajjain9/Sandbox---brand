"""Audit sprint (user, 14 Dec): star splits, Meta ads and Instagram for the 33 audit brands, collected in Claude in Chrome
from runs/_brand_screen/audit_sprint_runsheet.md -> inputs 9a, 5d, 6d, 6e, 6f per brand (full-screen rules).

    python -m pipeline.audit_sprint        # data/raw/audit/sprint/*.csv -> runs/_brand_screen/audit_sprint_metrics.csv

brand_screen_bulk reads the output when present. Rules:
  9a = rating-weighted share of 1-2 star ratings over the heroes; listings sharing one rating pool (same total and split)
       counted once; needs 3+ heroes with a split.
  5d = active Meta ads (Ad Library, India, the brand's own page).
  6d = Instagram followers.  6e = (median likes + median comments over the 12 own posts) / followers.
  6f = creator collaborations in the last 90 days.
"""
import os

import numpy as np
import pandas as pd

RAW = "data/raw/audit/sprint"
# Accounts not confirmed as the brand's own (Chrome notes, 14 Dec): blank, not 0 (0 ads would score as best).
# 'not shown' page / handle (Solimo) is blank by itself.
UNCONFIRMED_META = {"A26": "Robustt: page is equipment/car supplies, match uncertain",
                    # swing files (16 Dec): matches the Chrome session could not verify
                    "S14": "Star Work: likely page, not verified", "S19": "Alton Bath Decor: likely, not verified",
                    "S20": "Prime World page shows PrimeWay logo", "S36": "Bhalaria: likely, not verified"}
# v2 files (14 Dec): Story@Home (@storyathomeindia) and Aura Decor (@auradecorliving) found from handles the user supplied.
UNCONFIRMED_IG = {"A26": "Robustt: industrial equipment account, dormant since Jan 2026",
                  "S14": "starwork.in: likely, not verified", "S19": "altonbathdecor: likely, not verified",
                  "S36": "bhalaria_bombay: likely, not verified"}
OUT = "runs/_brand_screen/audit_sprint_metrics.csv"
ALL_STARS = "data/raw/audit/stars_all/stars_all.csv"
VERIFY = "data/raw/audit/stars_all/verify_stars.csv"
SWING = "data/raw/audit/swing"
SWING_LIST = "runs/_brand_screen/swing_social_list.csv"


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce")


def stars(f, by="no"):
    d = f if isinstance(f, pd.DataFrame) else pd.read_csv(f)
    pc = ["pct_5", "pct_4", "pct_3", "pct_2", "pct_1"]
    for c in ["total_ratings"] + pc:
        d[c] = num(d[c])
    # Helium 10 route B may give star counts instead of %: pooled == 'counts' -> convert
    cnt = d.pooled.astype(str).str.lower().eq("counts")
    tot = d.loc[cnt, pc].sum(axis=1)
    d.loc[cnt, pc] = d.loc[cnt, pc].div(tot.replace(0, np.nan), axis=0) * 100
    d.loc[cnt, "total_ratings"] = d.loc[cnt, "total_ratings"].fillna(tot)
    d = d[d.total_ratings > 0].dropna(subset=["pct_1", "pct_2"])
    d = d.drop_duplicates([by, "total_ratings", "pct_5", "pct_4", "pct_3", "pct_2", "pct_1"])  # shared pool once
    g = d.groupby(by)
    out = pd.DataFrame({"9a": g.apply(lambda x: (x.total_ratings * (x.pct_1 + x.pct_2) / 100).sum() / x.total_ratings.sum()),
                        "9a_heroes": g.size(), "9a_ratings": g.total_ratings.sum()})
    return out[out["9a_heroes"] >= 3]


# User, 16 Dec: 'treat zero ads as neutral and blank dormant engagement'.
# 5d: a page with 0 active ads is blank (neutral: the input drops out of Demand Durability instead of scoring as best).
# 6e: blank when the brand's own feed has no post in the 90 days before the pull (likes on old posts say nothing now).
PULL_DATE = pd.Timestamp("2026-12-16")
DORMANT_DAYS = 90
# Latest own post for audit rows whose notes give a date but no 'span' (posts_last_30d = 0 rows; others are active).
LAST_POST = {"A04": "2026-10-15", "A10": "2026-10-27", "A13": "2025-09-26", "A28": "2026-10-07"}


def meta(f):
    d = pd.read_csv(f)
    ads = num(d.active_ads).where(d.page_name.astype(str).str.strip().ne("not shown") & ~d.no.isin(UNCONFIRMED_META))
    ads = ads.where(ads != 0)  # zero ads = neutral (blank)
    return pd.DataFrame({"5d": ads.values}, index=d.no)


def insta(f):
    d = pd.read_csv(f)
    d = d[~d.no.isin(UNCONFIRMED_IG)]
    fol = num(d.followers)

    def med(s):
        p = [x.split("/") for x in str(s).split(";") if "/" in x and "hidden" not in x]
        if len(p) < 3:
            return np.nan
        def f(v):  # grid shows big counts rounded: '147k', '48.3k'
            v = v.strip().lower()
            return float(v[:-1]) * 1000 if v.endswith("k") else float(v or 0)
        likes = np.median([f(a) for a, _ in p])
        comm = np.median([f(b) for _, b in p])
        return likes + comm

    eng = d.posts_12.map(med) / fol.replace(0, np.nan)
    last = pd.to_datetime(d.note.astype(str).str.extract(r"\d{4}-\d\d-\d\d\.\.(\d{4}-\d\d-\d\d)")[0], errors="coerce")
    last = last.fillna(pd.to_datetime(d.no.map(LAST_POST)))
    active = num(d.posts_last_30d).gt(0) | last.ge(PULL_DATE - pd.Timedelta(days=DORMANT_DAYS))
    eng = eng.where(active.values)  # dormant feed = blank engagement
    return pd.DataFrame({"6d": fol.values, "6e": eng.values, "6f": num(d.creator_collabs_90d).values}, index=d.no)


def main():
    a = pd.read_csv("runs/_brand_screen/audit_shortlist.csv")[["no", "key", "brand"]].set_index("no")
    parts = []
    for name, fn in (("sprint_stars.csv", stars), ("sprint_meta.csv", meta), ("sprint_instagram.csv", insta)):
        f = f"{RAW}/{name}"
        if os.path.exists(f):
            parts.append(fn(f))
        else:
            print(f"missing {f}")
    m = a.join(pd.concat(parts, axis=1), how="inner") if parts else a.iloc[:0]
    m = m.dropna(how="all", subset=[c for c in ("9a", "5d", "6d", "6e", "6f") if c in m]).reset_index()
    # Swing brands (user, 15 Dec): Meta + Instagram for the bulk brands whose verdict turns on Demand Durability
    # (within 10 points of 60). runs/_brand_screen/swing_social_runsheet.md + swing_social_list.csv (S01-S37 -> key)
    # -> data/raw/audit/swing/swing_meta.csv, swing_instagram.csv (same columns and rules as Parts 2-3 above).
    sw = []
    for name, fn in (("swing_meta.csv", meta), ("swing_instagram.csv", insta)):
        f = f"{SWING}/{name}"
        if os.path.exists(f):
            sw.append(fn(f))
    if sw:
        sl = pd.read_csv(SWING_LIST).set_index("no")[["key", "brand"]]
        sm = sl.join(pd.concat(sw, axis=1), how="inner").dropna(how="all", subset=[c for c in ("5d", "6d", "6e", "6f") if c in pd.concat(sw, axis=1)])
        sm = sm.reset_index().set_index("key")
        sm = sm[~sm.index.isin(set(m.key))] if len(m) else sm
        m = pd.concat([m, sm.reset_index()], ignore_index=True)
        print(f"swing brands: Meta/Instagram for {len(sm)} brands")
    # All-brand star splits (user, 14 Dec): Helium 10 Review Insights for every bulk brand's heroes, keyed by brand key.
    # runs/_brand_screen/stars_all/stars_all_runsheet.md -> data/raw/audit/stars_all/stars_all.csv (append-only, batches).
    # The audit sprint's own stars win for its 33 brands; other brands get 9a from this file (same rule, 3+ heroes).
    # Verification run for brands whose verdict flipped on the rating estimate (user's local script, 14 Dec):
    # runs/_brand_screen/stars_all/verify_flipped_list.csv (no V01-V25 -> key) -> data/raw/audit/stars_all/verify_stars.csv
    frames = []
    if os.path.exists(ALL_STARS):
        frames.append(pd.read_csv(ALL_STARS))
    if os.path.exists(VERIFY):
        vl = pd.read_csv("runs/_brand_screen/stars_all/verify_flipped_list.csv").drop_duplicates("no").set_index("no").key
        vd = pd.read_csv(VERIFY)
        vd["key"] = vd["no"].map(vl)
        frames.append(vd)
    if frames:
        d = pd.concat(frames, ignore_index=True)
        d = d[d.page_status.astype(str).str.lower().isin(["h10", "ok", "unavailable"])]
        al = stars(d.drop_duplicates(["key", "asin"], keep="last"), by="key")
        have = set(m.key[m["9a"].notna()]) if "9a" in m else set()
        al = al[~al.index.isin(have)]
        m = m.set_index("key").combine_first(al).reset_index() if len(m) else al.rename_axis("key").reset_index()
        print(f"all-brand stars: 9a for {len(al)} more brands")
    m.to_csv(OUT, index=False)
    print(f"{len(m)} brands -> {OUT}")
    print(m.round(3).to_string())


if __name__ == "__main__":
    main()
