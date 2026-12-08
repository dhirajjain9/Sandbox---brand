"""ASIN and keyword lists for the bulk-screen gap run sheets (Claude in Chrome, Helium 10).

    python -m pipeline.bulk_gap_lists

C (Cerebro, 3c + 5a): runs/_brand_screen/cerebro_list.csv, one hero ASIN per brand (its biggest family's biggest ASIN,
  from runs/_keepa/hero_queue.csv). D (branded search, 6a): runs/_brand_screen/branded_keywords.csv, the brand name
  lowercased, one keyword per brand
  (the full screens' 6a is the brand term's like-for-like trend). Order: Target brands that are FIT in the bulk screen, then the other Target
  brands by Amazon revenue, then Established / Listed / ..., so a run that stops early covers the brands that matter.
"""
import re

import pandas as pd

TAGS = ["Target", "Established", "Listed", "Roll-up", "Amazon private label", "Not on our lists"]


def main():
    r = pd.read_csv("runs/_brand_screen/brand_scores.csv")
    q = pd.read_csv("runs/_keepa/hero_queue.csv")
    h = q[q.hero == 1].set_index("key")
    r = r[r.key.isin(h.index)].copy()
    r["fit_first"] = (r.verdict != "FIT").astype(int)
    r["tag_order"] = r.tag.map({t: i for i, t in enumerate(TAGS)}).fillna(len(TAGS))
    r = r.sort_values(["tag_order", "fit_first", "amazon_lakh_month"], ascending=[True, True, False]).reset_index(drop=True)
    r["no"] = [f"C{i + 1:04d}" for i in range(len(r))]
    c = pd.DataFrame({"no": r.no, "brand": r.brand, "tag": r.tag, "verdict_now": r.verdict,
                      "amazon_lakh_month": r.amazon_lakh_month.round(1), "asin": r.key.map(h.ASIN),
                      "product": r.key.map(h.Title).str.slice(0, 70), "sub_category": r.key.map(h.sub_category.fillna(h.Subcategory))})
    c.to_csv("runs/_brand_screen/cerebro_list.csv", index=False)
    rows = []
    for _, x in c.iterrows():
        b = re.sub(r"[^a-z0-9 &]", " ", str(x.brand).lower())
        b = re.sub(r"\s+", " ", b).strip()
        rows.append({"no": x.no.replace("C", "B"), "brand": x.brand, "tag": x.tag, "keyword": b})
    pd.DataFrame(rows).to_csv("runs/_brand_screen/branded_keywords.csv", index=False)
    print(f"C: {len(c)} brands ({(c.tag == 'Target').sum()} Target); D: {len(rows)} keywords")
    print(c.head(12).to_string())


if __name__ == "__main__":
    main()
