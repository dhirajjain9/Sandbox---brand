# Claude in Chrome run sheet: GobbleCube dark-store listing (7b) and quick-commerce search rank (8b)

Purpose: fill the two Qcomm Traction inputs the bulk screen cannot get from the RCA exports.

- **7b, dark-store listing %:** the share of a platform's dark stores where the brand is listed.
- **8b, search rank:** where the brand shows up in quick-commerce search on its categories' main keywords.

Both are read at **category level**, so one view covers every brand in that category. That is about 63
categories, not 1,000 brands.

Category list: `runs/_brand_screen/qcom_cic_categories.csv`. It has 63 rows, Q01-Q63: platform, GobbleCube
category, brands, Sep-Oct sales and 3-5 suggested keywords. Out-of-scope aisles (stationery, sports, bags,
clothing, chargers, personal care, luggage) are already left out.

How the full screens got these: Aura Decor's 7b = 0.724 came from the Competition brand view's "DS Listing %"
(Blinkit, Sep-Nov 2026). Its 8b = rank #2 came from Blinkit's keyword view on "candle".
Source: `runs/2026-11-24_auradecor/RUN_NOTES.md` and `gobblecube_deep_dive_blinkit_monthly.csv`.

---

Copy everything below the line into Claude in Chrome, with GobbleCube open and signed in.

---

You are collecting quick-commerce data from GobbleCube, which is open and signed in in this browser.

## Rules

- **Work read-only.** Do not change account, alert, team or billing settings. Do not share anything. Do not
  start paid add-ons. If something needs a login, approval or payment, stop and tell me.
- **Note on access:** the login is another brand's workspace. The "own brand" views (Trends, own-brand keyword
  SOV, Offtake / Units) will be empty for most brands. Use the **Competition** views, which work for every
  brand.
- **Use the tool's own Download / Export button** wherever it exists. Only read numbers off the screen when
  there is no export.
  - Never guess or round. If a value is not shown, write `not shown`.
  - Keep brand and category names exactly as GobbleCube shows them.
  - Write dates as YYYY-MM-DD.

## Step 0: test first (about 15 minutes), then report and wait for my go-ahead

Use **Blinkit > Home Decor** (Q-row "Blinkit, Home Decor") for the test.

1. **Dark-store listing.** Find the Competition / brand-level view that shows **DS Listing %** and
   **Wt. DS Listing %** per brand.
   - Report the menu path.
   - Does the export list every brand in the category, or only the top N?
   - Can the date range be set to **2026-09-01 to 2026-11-30**, and can it be split **monthly**?
   - Are the columns filled?
   - Check: Auradecor should read about 62 / 71 / 73% DS Listing for Sep / Oct / Nov 2026.
2. **Keyword rank.** Find the keyword view (share of search / keyword ranking) for keyword `candle` on
   Blinkit.
   - Report the menu path.
   - Does it show each brand's or SKU's **organic rank** (position), or only SOV %?
   - How many positions are shown (top 10, 20, 50)?
   - Is there an export?
   - Can the period be set to Oct-Nov 2026?
   - Can any keyword be typed, or only a fixed list? If a fixed list, does the category have a "top
     keywords" list with search volumes?
   - Check: Auradecor should rank about #2 organic on `candle`.
3. Repeat 1 and 2 quickly on **Zepto** and **Instamart** (any one category each): do the same views exist
   there?

Report Step 0 as a table with these columns: View | Platform | Menu path | Export? (all brands / top N /
none) | Date range and monthly? | Columns filled? | Check value matched?

Then wait for my go-ahead.

## Part A: dark-store listing, every category (Q01-Q63)

For each row in `qcom_cic_categories.csv`:

- Platform and category as given.
- Competition brand view, **2026-09-01 to 2026-11-30, monthly** (or three single-month exports if monthly
  split is not offered).
- Export it, keeping all brands, all columns.
- Save each file as `cic7b_<Qno>_<platform>_<category>_<yyyy-mm or sep-nov>.csv`, using lowercase and
  underscores.
- Log one line per file in the log below.

Order: Blinkit first, then Zepto, then Instamart. Within each platform, follow the order in the file
(biggest category first).

## Part B: keyword rank (top keywords per category)

For each row in `qcom_cic_categories.csv`, use the `keywords` column (3-5 keywords, separated by `;`).

- If the category has its own "top keywords" list in GobbleCube, use its **top 5 by search volume**
  instead.
  - Write which keywords you used.
- For each keyword, take **Oct-Nov 2026** (or the latest 30 days if fixed).
- Export the keyword view if possible. Otherwise read the **top 20 organic positions** off the screen.
- Ad and organic positions:
  - Record organic and ad positions separately where shown.
  - If only SOV % is shown, record SOV and leave rank blank.

Order: Blinkit first (all its categories), then Zepto, then Instamart. Stop after about 2 hours of work
and report progress, even if you are not finished.

Screen-read rows go in this table, ready to paste as TSV:

```
qno	platform	category	keyword	keyword_source	period	position	brand	sku_name	organic_or_ad	organic_sov_pct	ad_sov_pct	search_volume
```

- `keyword_source` = `ours` or `gobblecube_top`.
- `position` = 1, 2, 3 ... as shown on screen.

## Log (one line per export or screen read)

```
qno	platform	category	part	file_name_or_screen	period	rows	brands_shown	note
```

## What to give me at the end

1. The Step 0 table.
2. The log.
3. The Part B screen-read table, if any.
4. Anything locked, blank or unavailable, and any category where GobbleCube's name differs from the list.

---

## For Claude (post-processing, after the files are uploaded)

- **Save raw files untouched** to `data/raw/gobblecube/cic/`, as uploads or exports copied as files, never
  retyped.
- **7b per brand (proposed, needs the user's OK before scoring):**
  - Take DS Listing % per platform x category, averaged over Sep-Nov 2026.
  - Then average across the brand's rows, weighted by the brand's Sep-Oct quick-commerce sales
    (`runs/_qcom/qcom_brand_sales.csv`).
  - Full screens used Blinkit only. Using all three platforms keeps Zepto- and Instamart-only brands in.
  - Template: floor 0.10, ceiling 0.80, weight 0.30 in M7.
- **8b per brand (proposed, needs the user's OK before scoring):**
  - Take the brand's best organic position on each category keyword.
  - Then the median across the keywords of the brand's categories, weighted by sales.
  - A brand not in the top 20 on a keyword counts as 21, which scores 0.
  - Template: lower is better, floor 1, ceiling 20, weight 0.25 in M8.
- **Then:** brand-key matching through `pipeline/brand_aliases.json` and `brand_companies.json`, then
  `brand_screen_bulk`, then `build_dashboard`.
