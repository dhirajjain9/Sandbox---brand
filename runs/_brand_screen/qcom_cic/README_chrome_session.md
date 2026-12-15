# GobbleCube quick-commerce exports: dark-store listing (7b) and search rank (8b)

Exported 2026-12-15 with Claude in Chrome from GobbleCube (workspace `pharmeasy_explore`, which belongs to
another brand, so only the Competition / Search Visibility views were used), following
`runs/_brand_screen/qcom_cic_runsheet.md` and the 63-category list `runs/_brand_screen/qcom_cic_categories.csv`.

**Treat every `.xlsx` here as raw: never edit, resave or retype it.** Derived tables go elsewhere.

## What is in this folder

| File | What it is |
|---|---|
| `cic_manifest.csv` | **Start here.** One row per file received (252), mapping original GobbleCube file name → renamed file, platform, category, Q-number, period, keyword, row count and a `note` column. |
| `cic7b_<Qno>_<platform>_<category>_<yyyy-mm>.xlsx` | Part A, dark-store listing. 126 usable + 2 duplicates. |
| `cic8b_<Qno>_<platform>_<category>_<keyword>_2026-10_to_2026-11.xlsx` | Part B, keyword SKU positions. 116 usable + 3 off-category. |
| `cic7b_file_summary.csv` | One row per usable 7b file: brand count, brands listed, median and top DS Listing %. |
| `cic8b_missing_downloads.csv` | Keywords that never downloaded. Empty now: all were recovered. |

Of 252 files received, 242 are usable. **Skip any manifest row whose `note` ends in "drop"**:
- 2 duplicate clicks of Blinkit Appliances, October (`..._duplicateN.xlsx`)
- 3 off-category keywords: Blinkit Appliances `trimmer` and `gym`, and Blinkit Kitchen & Dining Needs `ice`
- 5 repeat saves of keywords already present. These have no renamed file.

GobbleCube's own file names (`Competition (17).xlsx`, `Keyword_Skus_(...) (42).xlsx`) do not say platform
or category. Those were matched from save-time order against the download log and checked against the
brand counts shown on screen. **Use the renamed files or the manifest, never the original names.**

## Part A: dark-store listing (7b), `cic7b_*`

- **Source:** Digital Shelf > Availability > [category] > Competition > Brands > Download excel.
- **Coverage:** all 63 categories (15 Blinkit, 24 Zepto, 24 Instamart), one file per month, Oct and Nov 2026.
- **Sheet1 columns:** `period`, `Brand`, `Wt. OSA% in LS`, `DS Listing %`, `Wt. DS Listing %` (percentages as 0–100).
- **Two periods per file:** the selected month plus GobbleCube's comparison period.
  - October files: `2026-10-01 - 2026-10-31` plus **`2026-09-01 - 2026-09-30`**. This is the only source of September, because GobbleCube refuses exports older than 90 days.
  - November files: `2026-11-01 - 2026-11-30` plus `2026-10-01 - 2026-10-30`. That comparison is **only 30 days**, so take October from the October files.
  - So use: Sep from the Oct files, Oct from the Oct files, Nov from the Nov files.
- **Blank values:** `Wt. OSA% in LS` can be blank where a brand is listed in 0 dark stores.
- **Check value:** Blinkit Home Decor, Auradecor, Sep–Nov combined on screen = 67.4% DS Listing. The full screen said about 62/71/73%.
- **Instamart:** many Instamart brand counts are the same in Oct and Nov. The values were checked and do differ, so the files are genuine.

## Part B: search rank (8b), `cic8b_*`

- **Source:** Search Visibility > [category] > Drilldown > Keywords > generic > [keyword] > All SKUs > Download excel.
- **Period:** 2026-10-01 to 2026-11-30. Each file also holds 2026-08-01 to 2026-09-30 as comparison rows: **filter on `period`**.
- **Sheet1 columns:** `period`, `Product ID`, `SKU Title`, `Grammage`, `Keyword`, `City`, `Ad Position`,
  `Organic Position`, `Wt. OSA %`, `Wt. Disc %`, `# Shelf Presence (Top 5/10/20)`.
- **Rows per city:** files hold one row per SKU per city. **Use `City == "ALL"`** for national rank.
- **Positions:**
  - `Organic Position` is the SKU's *most-viewed* organic slot. It is not a ranked top-N list, and values run past 20.
  - Blank or "-" means no organic (or ad) appearance.
- **No brand column:** brand must be parsed from `SKU Title`, which comes in forms like "… by Auradecor", "Auradecor Jar Candle …" or "Philips OneBlade …".
  Match it to brand keys via `pipeline/brand_aliases.json` and `brand_companies.json`.
- **Coverage is partial:** GobbleCube has keyword data only for:
  - Blinkit: all 15 categories (5 keywords each; Appliances 6).
  - Zepto: Home Decor, Home Furnishing, Tissues & Disposables (5 each). **The other 21 Zepto categories have none.**
  - Instamart: Cleaning Tools, Home Decor, Home Furnishing, Pooja Needs, Tissues & Disposables (5 each). **The other 19 have none.**
- **Keyword choice** (this departs from the run sheet, agreed with the user):
  - Keywords can't be typed, so they come from GobbleCube's own list (`keyword_source = gobblecube_top`). Our suggested keywords in the CSV were not used.
  - Each category gets the top 5 **category-relevant** keywords by search volume. Grocery, gift and generic terms were skipped, such as ghee, oil, rose, gift, plastic, black and small.
  - Zepto shows no search volume, so its keywords follow GobbleCube's order (category impression share). Singular/plural repeats were skipped.
  - The keywords used per category are in the manifest `keyword` column.
- **Check value:** Blinkit `candle`, Auradecor's best organic most-viewed position = **9** (Votive Pillar Candle).
  The full screen's "#2" was on a different basis, so expect 8b values to differ from earlier full screens.

## Scoring: agreed and still open

Agreed: **8b = each brand's best organic most-viewed position** across its SKUs, per keyword, from these files.

Proposed in the run sheet, still **needing the user's OK before scoring**:
1. **7b:**
   - Average DS Listing % per platform × category over Sep–Nov.
   - Then a sales-weighted average across the brand's rows, using `runs/_qcom/qcom_brand_sales.csv`.
   - All three platforms, not Blinkit only.
   - Template: floor 0.10, ceiling 0.80, weight 0.30 in M7.
2. **8b:**
   - Median across keywords of each brand's best position, weighted by sales.
   - A brand **absent** from a keyword's list counts as **21** (scores 0).
   - Template: lower is better, floor 1, ceiling 20, weight 0.25 in M8.
3. **8b, untracked categories (new question):** for brands selling only in categories with no keyword data, leave 8b **blank**, not 21.

After that: brand-key matching → `brand_screen_bulk` → `build_dashboard`.
