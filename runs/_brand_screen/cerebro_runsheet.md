# Run sheet C: Cerebro, one hero ASIN per brand (bulk screen 3c + 5a)

Set 8 Dec 2026. Give Claude in Chrome this file and `cerebro_list.csv` (1,081 brands, C0001-C1081) with Helium 10
open and signed in. Not at the same time as another Helium 10 job (run sheet D, detail backfill).

Why: the bulk screen leaves 3c (search rank on top 25 category keywords) and 5a (paid share of visible search volume)
blank. The full screens take both from Cerebro on the brand's hero ASINs. One single-ASIN run per brand gives both:
its organic ranks (3c) and its sponsored ranks (5a; a multi-ASIN run shows sponsored rank for the first ASIN only).

Order of the list: the 10 Target brands that are FIT in the bulk screen (C0001-C0010), the other Target brands by
Amazon sales (to C0557), then Established, Listed, Roll-up, Amazon private label, Not on our lists. Stopping early
still covers the brands that matter.

Budget: the Milton run (25 Nov) showed a monthly Cerebro allowance (one search per ASIN). **Before starting, note the
Cerebro searches left this month** in the resume notes, and **stop when 5 are left**. Do not buy or upgrade.

---

You are collecting Amazon India keyword data from Helium 10 Cerebro in this browser. Work read-only: do not change
account, billing or alert settings, do not add anything to trackers or lists, do not buy anything. If something
needs a login, payment or upgrade, or Helium 10 shows a usage limit, stop, write resume notes and tell me how far
you got.

Marketplace: **Amazon India (.in)** every time (check it).

## Each row of cerebro_list.csv, in order

1. Helium 10 > **Cerebro**, marketplace amazon.in, enter the row's **one** `asin` only.
2. **Get Keywords**, no filters.
3. **Export > CSV** (all keywords). The file must include `Keyword Phrase`, `Search Volume`, `Organic Rank` and
   `Sponsored Rank` columns. Name it `C0001_<ASIN>.csv` if the browser can rename; otherwise log the download name.
4. Check the export is for the ASIN you entered (the file name or the product shown) and is amazon.in (Rs prices,
   amazon.in links). If not, discard and redo.
5. If Cerebro returns no keywords or says the ASIN is not found, log `no data` and move on. Do not substitute
   another ASIN.

## Log

`cerebro_log.tsv`, one row per brand: `no, brand, asin, file, keywords (row count), searches_left_after, note`.
`resume_notes_cerebro.md` at the end of each sitting: searches left, where to resume, anything odd.
Upload the CSVs (a zip is fine) and the log when done or at the end of a sitting.

## After merge (us, not Chrome)

Per brand, from its export (the full screens' rules, runs/2026-11-26_tekavo/keyword_paid_dependence.csv):
- keywords containing the brand name are branded and left out of both;
- **3c** = median organic rank over the 25 non-branded keywords with the highest search volume (unranked = not
  counted; fewer than 10 ranked keywords = blank);
- **5a** = search volume of keywords where the ASIN has a sponsored rank / search volume of keywords where it has
  any rank (organic or sponsored).
Files go to data/raw/helium10/cerebro_bulk/; the bulk screen reads them as one hero per brand (the full screens use
up to 5), so the column notes say "1 hero ASIN".
