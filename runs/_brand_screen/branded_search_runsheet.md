# Run sheet D: branded search volume history (bulk screen 6a)

Set 8 Dec 2026. Give Claude in Chrome this file and `branded_keywords.csv` (1,081 brand-name keywords, B0001-B1081,
same order as run sheet C) with Helium 10 open and signed in. Same route as runs/_search/search_volume_runsheet.md;
the two can share a sitting one after the other, not at the same time.

Why: 6a (branded search trend, like-for-like) is blank in the bulk screen. The full screens took it from the brand
term's monthly Amazon search volume, this year's months vs the same months last year.

Order: the 10 Target brands that are FIT now, the other Target brands by Amazon sales, then Established, Listed,
Roll-up, Amazon private label, Not on our lists.

---

You are collecting Amazon India keyword search-volume history from Helium 10 in this browser. Work read-only: do not
change account, billing or alert settings, do not add keywords to trackers or lists unless a step below says so and
you can remove them afterwards, do not buy anything. If something needs a login, payment or upgrade, or Helium 10
shows a usage limit, stop, write resume notes and tell me how far you got.

Marketplace: **Amazon India (.in)** every time (check it).

## Step 1: route (on B0011 "solara" first)

We need, for each keyword, **monthly search volume from December 2024 to November 2026** (24 months).

1. **Magnet** (or Keyword Research): search the keyword, find the row whose phrase is exactly the keyword, open its
   **search volume history** chart, set the longest range, and **export CSV** if the chart offers it.
2. If no export: hover the chart and take **one value per month** (the last point of each month if weekly).
3. If history does not go back to Dec 2024, log how far back it goes and carry on (a shorter history still gives
   Sep-Nov 2026 vs Sep-Nov 2025 if it reaches Sep 2025).

## Step 2: all keywords

For every row of `branded_keywords.csv`, in order: the 24 monthly values and the keyword's **current Search Volume**.
If the exact phrase has no row or no data, log `no data` and the closest brand spelling Helium 10 shows (e.g.
"desi diya" for "desidiya") **without** pulling it; we decide on spellings afterwards. Do not substitute keywords.

## Log

- Exported: name files `sv_B0001.csv` if the browser can rename; otherwise log each download's name.
- Otherwise `branded_sv.tsv`, one row per keyword: `no, keyword, current_sv, 2024-12, 2025-01, ..., 2026-11, route,
  note` (24 month columns).
- `resume_notes_branded.md` at the end of each sitting: route, where to resume, anything odd.

Upload the log (and any CSVs, a zip is fine) when done or at the end of a sitting.

## After merge (us, not Chrome)

**6a** = branded search volume Sep-Nov 2026 / Sep-Nov 2025 - 1 (like-for-like, both festive); if Sep-Nov 2025 is
missing or under 100 a month, 6a stays blank (too small to read). Brands whose keyword had no data stay blank until
we settle spellings.
