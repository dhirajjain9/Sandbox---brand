# Wave 5: run sheet for Claude in Chrome (brand spellings + benchmark brands)

Give Claude in Chrome this file and the three files next to it: `wave5_alias_batches.tsv`, `wave5_alias_brands.csv`
and `wave5_benchmark_batches.tsv`. Helium 10 open and signed in. No category view in this wave: brands only.
Part A (our target brands that matched nothing) first, then Part B (benchmark brands). Two sittings is normal:
Part A uses about 60-90 Black Box searches plus amazon.in lookups (no Helium 10 limit); Part B about 150-200
searches. Keep logs and resume notes as in waves 2-4.

---

You are collecting Amazon India data from Helium 10 Black Box, open and signed in in this browser, and looking up
brand names on amazon.in. Work read-only: do not change account, billing or alert settings, do not save or delete
lists, do not buy anything, do not sign in to amazon.in or add anything to a cart. If something needs a login,
payment or upgrade, stop and tell me. If Helium 10 shows a usage or search limit, or "Unknown server error" three
times on the same search, stop, write resume notes and tell me how far you got.

Every Black Box search: Black Box > Products, marketplace **Amazon India (.in)** (check it each time), export as
CSV ("Export Data..." > "...as a CSV file"). Use element (ref) clicks, not screen coordinates; keep the window
full size. "Viewing 1-100 of N items": N = 500 means capped. The drawer's "Clear" button also wipes the ASIN Sales
minimum; re-enter it after using it. When a result count repeats the previous search's, check the results really
refreshed before exporting. Do not re-export a search you already exported (wave 4 left 7 duplicate files).

## Part A: find the Amazon spelling of our brands that matched nothing (do first)

493 brands from waves 1-4 returned nothing with Exact Brand Search: usually Amazon spells them differently
("Gullak" vs "GULLAK HOME", "Mr Mop" vs "MrMop"), or they do not sell on Amazon. `wave5_alias_brands.csv` lists
them with their wave, group and quick-commerce sales (`qc_month_lakh`; bigger = more worth finding).

**A1. Loose brand search (Black Box).** `wave5_alias_batches.tsv` has 44 batches of 10 (`A01`-`A44`).
Filters: **Brand** = the batch's names (comma-separated) with **Exact Brand Search OFF**, **ASIN Sales min 1**,
no category, no price. Export as `w5_alias_<batch>.csv`. If a batch hits 500, split it in halves (`_a`, `_b`);
if one name alone floods the result with other companies' products (it is a common word), stop splitting, note it,
and move that name to A2. For each batch, log which of our names now show products, under what Amazon brand
spelling, and the main seller.

**A2. amazon.in lookup (no Helium 10).** For the 56 rows marked `AMZ (amazon.in lookup)` in
`wave5_alias_brands.csv`, plus every A1 name that still showed nothing or only other companies' products: search
the brand name on amazon.in (add the product type from `group` if the name is a common word, e.g. "Pankh fan",
"Bio cleaner"). Open the first listing that is plainly this brand and record the brand as Amazon shows it ("Visit
the ___ Store" / "Brand" row) and the seller. If the first page shows nothing that is this brand, record
"not on Amazon". Spend at most about a minute per name. Log: `brand, amazon_spelling, seller, product_seen, verdict`
(verdict: found / not on Amazon / unsure).

**A3. Exact pull of the new spellings (Black Box).** Put every spelling found in A2 (not ones already pulled in
A1) into batches of 10: **Exact Brand Search ON** = the Amazon spellings, **ASIN Sales min 1**. Export as
`w5_alias_exact_<n>.csv`; same split rules.

Logs: `partA_alias_log.tsv` (`seq, batch, part, brands, rows, capped, notes` for A1 and A3) and
`alias_lookup.tsv` (A2).

## Part B: benchmark brands (do second)

`wave5_benchmark_batches.tsv` has 67 batches (`B01`-`B67`): the leading brands of each of our 123 sub-categories
and the established brands we left out of the target list, that we have not pulled yet (238 brands).

- **B01-B47: one big brand each** (Philips, Havells, Prestige, Aquaguard, Faber, Amazon Basics, ...). Filters:
  **Exact Brand Search ON** = the brand, **ASIN Sales min 20**, no category. Under 500: export once. At 500:
  split by **Price** into bands that each return under 500 (shared edges are fine; we de-duplicate on ASIN),
  split again if a band still shows 500, make the last band open-ended. Export as `w5_bench_<batch>__<band>.csv`.
- **B48-B67: 10 brands each.** **Exact Brand Search ON** = the batch's names, **ASIN Sales min 1**, no category,
  no price. Export as `w5_bench_<batch>.csv`; if a batch hits 500, split it in halves; a single brand at 500 gets
  the price split above (at ASIN Sales min 20).
- Amazon's own brands keep their exact Amazon names ("Amazon Brand - Solimo", "Amazon Brand – Presto!", "amazon
  basics"): copy them exactly from the file.

Log (`partB_bench_log.tsv`): `seq, batch, part / price band, brands, rows, capped, notes`.

## At the end

1. The logs above and short resume notes (`resume_notes_wave5.md`): what was done, what was skipped, any limit hit.
2. Upload all wave 5 downloads (a zip is fine), in download order if they could not be renamed.
