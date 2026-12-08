# Keepa Product Viewer pull for the bulk screen (Claude in Chrome)

Set 8 Dec 2026. Give Claude in Chrome this file and the chunk files `V001.txt` ... `V038.txt` (1,000 ASINs each) with
Keepa open and signed in. Can run alongside other jobs (it uses the Keepa website, not Helium 10).

Why: the user asked for full evaluation in the bulk screen, not top-3 products, and suggested Keepa through Chrome for
speed. The Keepa API gives about 55 products an hour, so the 9,380 hero families (up to 10 per brand, as in a full
screen) take about 7 days there. The Product Viewer exports thousands of listings at once with Keepa's statistics
columns, which give 10a (discount vs list price, revenue-weighted across every listing, as in a full screen) for all
1,081 brands at once.

Chunks: V001-V010 = the 9,380 hero ASINs (the 33 audit brands first); V011-V038 = every other listing of these brands
by revenue, down to 95% of their Amazon revenue (V028 = 90%). The other 101 chunks (the long tail) are in
`asins_all.csv.gz`; not needed.

---

You are collecting Amazon India product data from Keepa in this browser. Keepa is open and signed in. Work read-only:
do not change account, subscription or notification settings, do not buy tokens or upgrades, do not track products,
do not delete saved searches or lists. If something needs a login, payment or upgrade, or Keepa shows a limit, stop,
write resume notes and tell me how far you got.

## Step 0: route check (on V001, 5 minutes)

1. Keepa > **Data > Product Viewer**, locale **.in** (check it).
2. Paste the ASINs of V001.txt (one per line). If the box takes fewer than 1,000, note the limit and split the chunk.
3. Columns: **Show all** (or tick at least): ASIN, Title, Brand, Parent ASIN, Categories: Sub, List Price: Current,
   List Price: 90 days avg., Buy Box: Current, Buy Box: 30 / 90 / 180 / 365 days avg., Buy Box: Lowest 365 days,
   New: Current, New: 90 days avg., Sales Rank: Current, Sales Rank: 30 / 90 / 180 / 365 days avg., Sales Rank: Drops
   last 30 / 90 / 365 days, Buy Box: Buy Box Seller, Buy Box: % Amazon 90 days, Buy Box: 90 days OOS, Monthly Sales
   Trends: Bought in past month, Reviews: Rating, Reviews: Rating Count, New Offer Count: Current, Listed since,
   Deals: Current Deal / Lightning Deal columns if present.
4. **Export** (CSV). Check the file has the rows and the columns above (List Price and Buy Box at least).
5. Also look whether any export option includes **price or sales-rank history** (time series, not averages). If one
   does, note exactly what it offers and its limits; do not use it yet, tell me.

## Step 1: all chunks

V001 to V038 in order: paste, same columns, export. Name each file `keepa_V001.csv` if the browser can rename; else log
the download name. Check the row count against the chunk (Keepa may drop ASINs it does not know: log how many).

## Log

`keepa_viewer_log.tsv`: `chunk, file, rows_in, rows_out, note`. `keepa_viewer_resume.md` at the end of each sitting:
the Step 0 findings (box limit, column names exactly as exported, history option), where to resume, anything odd.
Upload the CSVs (a zip is fine) and the log.

## After merge (us, not Chrome)

- **10a** for every brand = 1 - (Buy Box 90-day average / List Price), revenue-weighted over all its listings (the full
  screen's definition; listings with no list price left out).
- Hero history inputs 3b, 4a, 10b, 10f keep coming from the Keepa API job (daily series; the Viewer has averages only)
  unless Step 0 finds a history export.
