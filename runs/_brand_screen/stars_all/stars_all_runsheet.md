# Star splits for every brand: Helium 10 Review Insights (Claude in Chrome run sheet, 14 Dec 2026)

**Why:** Customer Quality is a gate and is 20-35% measured. Its biggest input, 9a (share of 1-2 star ratings), needs the
Amazon star split of each brand's hero products. Claude in Chrome cannot open Amazon pages (blocked since about 5 Dec),
and the Helium 10 connector has no review tool, so this goes through **Helium 10 Review Insights in the browser**.

**List:** `stars_all_list.csv` (same folder): **7,082 hero products for 1,000 brands**, in **119 batches of 60** (S001-S119).

| Pass | Batches | Rows | Brands | What |
|---|---|---|---|---|
| 0 | S001-S006 | 325 | 33 | the audit brands, all 10 heroes |
| 1 | S006-S073 | 4,008 | 967 | heroes 1-5 of every other brand (Target first, then by Amazon sales) |
| 2 | S073-S119 | 2,749 | 632 | heroes 6-10 (refines the same brands) |

A brand's score needs at least 3 heroes, so **the end of pass 1 already gives a 9a to every brand with 3+ heroes**. Pass 2 is a refinement and can wait.

---

You are collecting public star-rating figures for Amazon India products from Helium 10. Work read-only: do not change
Helium 10 settings, trackers, lists or alerts, and do not open Amazon pages. Do not guess numbers: if something is not
shown, write `not shown`.

## Step 0: test first (5 minutes), then report back

1. In Helium 10 open **Review Insights**, marketplace **Amazon India (.in)**, enter `B0D14BB5XY` (Philips air fryer), run it.
2. Report:
   - Does it accept amazon.in?
   - Does it show the **star split** (5, 4, 3, 2, 1 star, as % or counts) and the **total ratings**? (Total *ratings*, not only
     written reviews: if it only counts written reviews, say so; it still works, but write `reviews_only` in `note`.)
   - Does each product use a credit or a "review analysis" from a monthly allowance? How many are left this month?
   - Can it take **several ASINs at once** (bulk / list upload)? If yes, how many per run?
   - Is there an **export** (CSV / Excel) with the star split? If yes, export the test and keep the file.
3. Stop and report if any answer rules it out, or if the allowance is under ~400 (then we do pass 0 + the top Target brands only).

## Step 1: run the batches

For each row of `stars_all_list.csv`, in `seq` order, batch by batch:
- run Review Insights on the `asin` (Amazon India);
- write one row in `stars_all.csv` (below):
  - `total_ratings` and `avg_rating`;
  - `pct_5` ... `pct_1` as plain numbers (`72`, not `72%`); if the tool shows **counts**, write the counts there and set `pooled` = `counts`;
  - `pooled` = `y` if the tool says the ratings cover several variants, else `n` (or `counts`);
  - `page_status` = `h10` when you got a split, `missing` when the product has no ratings or Helium 10 cannot find it;
- optional `note`: the top 3 complaint themes if the tool groups them (damage, defect, missing parts, wrong item, size ...).

If an export exists, use it instead of retyping: export per batch, name it `stars_<batch>.csv` (e.g. `stars_S001.csv`) and
keep it as it is; I will map it. Do not edit exported files.

**Save after every batch** (append rows) so a sitting can stop anywhere. At a usage limit, stop and note the last `seq` done.
Keep a one-line log per batch in `stars_all_log.tsv`: `batch	rows_done	rows_missing	credits_left	note`.

## Output

Save in `data/raw/audit/stars_all/` (or hand them to me in chat):

`stars_all.csv`
`seq,batch,key,brand,hero,asin,total_ratings,avg_rating,pct_5,pct_4,pct_3,pct_2,pct_1,pooled,page_status,note`

Copy `seq,batch,key,brand,hero,asin` straight from the list.

## After the run (for me)

`python -m pipeline.audit_sprint` reads `data/raw/audit/stars_all/stars_all.csv` too: 9a per brand = rating-weighted share
of 1-2 star ratings over its heroes (a rating pool shared by several listings counted once; 3+ heroes needed). The audit
sprint's own `sprint_stars.csv` wins for the 33 if it ever exists. Then `python -m pipeline.brand_screen_bulk` and
`python -m pipeline.build_dashboard`.
