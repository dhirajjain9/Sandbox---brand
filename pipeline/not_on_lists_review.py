"""Review of the bulk screen's 'Not on our lists' brands (user, 8 Dec): should each join the target list?

Ownership / nature notes are general knowledge, to be checked before any brand is added.
-> runs/_target/not_on_lists_review.csv
"""
import pandas as pd

MNC_OR_GROUP = {  # owned by a listed company, an MNC or a large group, or itself long established
    "nativebyuc": "Urban Company (listed)", "elica": "Elica (Italian MNC)", "ninja": "SharkNinja (MNC)",
    "shark": "SharkNinja (MNC)", "delonghi": "De'Longhi (MNC)", "nespresso": "Nestle (MNC)",
    "godreinlockingsolutionsandsystems": "Godrej group", "godrejlockingsolutionsandsystems": "Godrej group",
    "instantpot": "Instant Brands (MNC)", "miltonprocook": "Milton (established)", "spotzerobymilton": "Milton (established)",
    "tineco": "Ecovacs group (MNC)", "kurlon": "Sheela Foam (listed)", "sleepwell": "Sheela Foam (listed)",
    "livpuresmart": "Livpure (established)", "nilkamalsleep": "Nilkamal (listed)", "hit": "Godrej Consumer (listed)",
    "mortein": "Reckitt (MNC)", "maxforce": "Bayer (MNC)", "hicare": "Rentokil JV", "winix": "Winix (MNC)",
    "levoit": "VeSync (MNC)", "emma": "Emma Sleep (MNC)", "duroflex": "Duroflex (established, large)",
    "whirlpool": "Whirlpool (listed)", "hindwaresmartappliances": "Hindware (listed)", "rr": "RR Kabel (listed)",
    "ingco": "INGCO (MNC)", "starfrit": "Starfrit (MNC)", "nutricook": "Capital Brands (MNC)",
    "ajantaquartz": "Ajanta / Oreva (established)", "iffcourbangardens": "IFFCO (co-operative group)",
    "malabargolddiamonds": "Malabar Gold (jewellery group)", "yeti": "check: may be YETI (US MNC)",
}
NON_HOME = {"antesports": "gaming peripherals", "hammer": "audio", "sg": "sports", "dubstep": "audio",
            "toyimagine": "toys", "microtek": "power backup", "honeytouch": "no home listings", "evereve": "no home listings",
            "striff": "no home listings", "novamilkfrother": "no home listings", "digitek": "camera / mobile accessories"}
SELLER_LABEL = {"generic", "misamoenterprise", "stylexstore", "fancymart", "amazelocart", "curatedcart", "webelkart",
                "dukaan", "kaameribazaar", "xtore", "homekart", "gostore", "one94store"}
LICENSEE = {"miltonhydrovalves": "makes Milton-branded appliances (seller Hydro Valves); brand owned by Milton"}


def main():
    r = pd.read_csv("runs/_brand_screen/brand_scores.csv")
    n = r[r.tag == "Not on our lists"].copy()
    u = pd.read_csv("runs/_sourcing/universe.csv").drop_duplicates("key").set_index("key")
    n["master_file_status"] = n.key.map(u.mf_status).fillna("")
    n["master_file_skip_reason"] = n.key.map(u.skip_reason).fillna("")
    n["total_lakh_month"] = n.amazon_lakh_month.fillna(0) + n.qcom_lakh_month.fillna(0)
    rec, why = [], []
    for x in n.itertuples():
        k, st, sk, size = x.key, x.master_file_status, x.master_file_skip_reason, x.total_lakh_month
        if k in NON_HOME or x.verdict == "No Amazon data":
            rec.append("Don't add"); why.append("Not a home brand: " + NON_HOME.get(k, "no home listings on Amazon"))
        elif k in SELLER_LABEL:
            rec.append("Don't add"); why.append("Looks like a seller / generic label, not a brand")
        elif k in LICENSEE:
            rec.append("Your call"); why.append(LICENSEE[k])
        elif st == "Skipped (Established)":
            rec.append("Don't add"); why.append("Team's Master File: Skipped (Established)")
        elif k in MNC_OR_GROUP:
            rec.append("Don't add"); why.append("Owned by / is: " + MNC_OR_GROUP[k])
        elif st == "Skipped" and sk in ("Part of a Larger Group", "Products Not Relevant", "B2B / OEM"):
            rec.append("Don't add"); why.append("Team's Master File: Skipped - " + sk)
        elif st == "Skipped":
            strong = x.verdict == "FIT" or size >= 300
            rec.append("Your call (team skipped)" if not strong else "Reconsider (team skipped)")
            why.append("Team's Master File: Skipped" + (f" - {sk}" if sk else "") +
                       ("; " + ("bulk FIT" if x.verdict == "FIT" else f"Rs {size / 100:.1f} Cr a month") if strong else ""))
        elif size >= 50:
            rec.append("Add"); why.append("Independent home brand (check ownership), not in the team's workbook")
        else:
            rec.append("Add if small brands wanted"); why.append("Under Rs 50 lakh a month")
    n["recommendation"], n["reason"] = rec, why
    cols = ["brand", "recommendation", "reason", "tag_detail", "amazon_lakh_month", "qcom_lakh_month", "listings",
            "category", "top_sub_category", "category_mix", "verdict", "checks_met", "average_score", "coverage",
            "master_file_status", "master_file_skip_reason"]
    order = ["Add", "Reconsider (team skipped)", "Your call", "Your call (team skipped)", "Add if small brands wanted", "Don't add"]
    n["o"] = n.recommendation.map(order.index)
    n = n.sort_values(["o", "total_lakh_month"], ascending=[True, False])
    n[cols].round(3).to_csv("runs/_target/not_on_lists_review.csv", index=False)
    print(n.groupby("recommendation", sort=False).agg(brands=("brand", "size"), fit=("verdict", lambda s: (s == "FIT").sum()),
                                                      amazon_cr=("amazon_lakh_month", lambda s: round(s.sum() / 100))).to_string())
    for g, d in n.groupby("recommendation", sort=False):
        print(f"\n{g} ({len(d)}):", ", ".join(f"{b}{' (FIT)' if v == 'FIT' else ''}" for b, v in zip(d.brand, d.verdict)))


if __name__ == "__main__":
    main()
