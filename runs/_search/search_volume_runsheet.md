# Search-volume history: run sheet for Claude in Chrome (Radar 2b, 1c, 2c)

Set 6 Dec 2026. Give Claude in Chrome this file and `keyword_list.csv` (274 keywords = 2 head keywords for each of
the 137 sub-categories on our category tree, wave 6 included) with Helium 10 open and signed in. Can run before,
after or between wave 6 sittings; not at the same time as another Helium 10 job.

Why: the Radar's 2b (3-month growth) needs last year's seasonal pattern per sub-category: Amazon search volume
Jun-Aug 2025 -> Sep-Nov 2025. The same pull fills 1c (monthly search volume) and 2c (12-month search trend), which are
blank today. Tested on 3 keywords through the Helium 10 tools on 6 Dec (candles, electric kettle, bedsheet: weekly
points back to June 2025, seasonal shapes as expected). Those 3 are K125 (candles), K057 (electric kettle) and
K085 (bedsheet); their values are kept in data/raw/helium10/search_volume/test_3_keywords.csv to check yours against.

---

You are collecting Amazon India keyword search-volume history from Helium 10 in this browser. Work read-only: do not
change account, billing or alert settings, do not add keywords to trackers or lists unless a step below says so and
you can remove them afterwards, do not buy anything. If something needs a login, payment or upgrade, or Helium 10
shows a usage limit, stop, write resume notes and tell me how far you got.

Marketplace: **Amazon India (.in)** every time (check it).

## Step 1: find the route (on K057 "electric kettle" first)

We need, for each keyword, **monthly search volume from December 2024 to November 2026** (24 months). Try in order
and use the first that works; log which one in the resume notes:

1. **Magnet** (or Cerebro / Keyword Research): search the keyword, find its row, open the **search volume history**
   chart (the chart / trend icon next to Search Volume). Set the longest range (1-2 years or "All"). If the chart has a
   **download / export** button, export it (CSV) - best case.
2. If there is no export: read the chart's values by hovering, **one value per month** (the point nearest the middle
   or end of each month; the chart may be weekly - then take the last point of each month). Write them to the log.
3. If neither route shows history back to Dec 2024, record how far back it goes and tell me before continuing.

Check: your K057 values should be close to these (trailing 30-day volume, weekly points, end of month):
Jun 2025 ~72,600, Aug 2025 ~104,200, Nov 2025 ~159,000, Feb 2026 ~75,600, Aug 2026 ~114,100, Nov 2026 ~153,700.
If they are off by more than about 10%, stop and tell me (the web app may use a different measure).

## Step 2: all keywords

For every row of `keyword_list.csv` (K001-K274), in order: the 24 monthly values (Dec 2024 - Nov 2026) and the
keyword's **current Search Volume** as shown in the results table. If Helium 10 suggests a different spelling or the
keyword has no data, log it (`no data` / the spelling shown) and move on; do not substitute keywords yourself.

## Log

- If exported: name files `sv_<kw_no>.csv` if the browser can rename; otherwise log each download's number.
- Otherwise `sv_history.tsv`, one row per keyword:
  `kw_no, keyword, current_sv, 2024-12, 2025-01, ..., 2026-11, route, note` (24 month columns).
- `resume_notes_search.md` at the end of each sitting: route used, where to resume, anything odd.

Upload the log (and any CSVs, a zip is fine) when done or at the end of a sitting.

## After merge (us, not Chrome)

`pipeline/search_volume.py` (to write): per sub-category, sum its 2 keywords' monthly volumes, then
- **2b** = Keepa revenue step this year (Sep-Nov 2026 / Jun-Aug 2026, runs/_keepa/history_metrics.csv 2b_festive + 1)
  / search step last year (Sep-Nov 2025 / Jun-Aug 2025) - 1;
- **1c** = average monthly search volume, Dec 2025 - Nov 2026;
- **2c** = search volume Dec 2025 - Nov 2026 / Dec 2024 - Nov 2025 - 1 (12 months vs 12 months: no seasonal bias);
- category level: the same sums over the category's sub-categories;
then take 2b out of BLANK_METRICS, add 1c / 2c, rebuild the Radar (both levels) and the dashboard.
