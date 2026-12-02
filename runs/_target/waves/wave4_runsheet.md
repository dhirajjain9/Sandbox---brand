# Wave 4: run sheet for Claude in Chrome (Gardening, Stationery, Sports & Fitness, Bags & Apparel, Unassigned)

Give Claude in Chrome this file and `wave4_brand_batches.tsv` (same folder), with Helium 10 open and signed in.
Part B (brands) first, then Part A (Gardening categories, full price-split pull). One or two sittings. Keep the
logs and resume notes as in waves 2-3.

---

You are collecting Amazon India data from Helium 10 Black Box, open and signed in in this browser. Work read-only:
do not change account, billing or alert settings, do not save or delete lists, do not buy anything. If something
needs a login, payment or upgrade, stop and tell me. If Helium 10 shows a usage or search limit, or "Unknown server
error" three times on the same search, stop and tell me how far you got.

Every search: Black Box > Products, marketplace **Amazon India (.in)** (check it each time; a mis-click can reset it
to amazon.com), export as CSV ("Export Data..." > "...as a CSV file"). Use element (ref) clicks, not screen
coordinates; keep the window full size. "Viewing 1-100 of N items": N = 500 means capped. The drawer's "Clear"
button also wipes the ASIN Sales minimum; re-enter it after using it. When a result count repeats the previous
search's, check the results really refreshed (look at prices or brands) before exporting.

## Part B: brand batches (do first)

`wave4_brand_batches.tsv` has 12 batches (`batch <tab> category group <tab> brand | brand | ...`), 214 brands
(Stationery, Sports & Fitness, Bags/Travel/Apparel, Gardening, and brands with no clear group).
Filters: **Exact Brand Search** = the batch's names (comma-separated), **ASIN Sales min 1**, no category, no price.
Export each as `w4_brands_<batch>.csv`. If a batch hits 500, split it in halves (`_a`, `_b`); if one brand alone
hits 500, export it once and mark it CAPPED. If a name matches nothing, try the obvious Amazon spelling once
(e.g. without "India", "Pvt Ltd", accents) and log which spelling matched. Short or common names (one word,
generic words): note the seller and product types so we can check they are our brand.

Log (`partB_log.tsv`): `seq, batch, part, brands, rows, capped, notes`.

## Part A: Gardening category view, FULL pull split by price (do second)

Only Gardening gets a category view in this wave (Stationery, Sports, Bags and Apparel are outside our home scope).
For each sub-category below we want **every product with ASIN Sales (units) of 20 or more**.

1. First open the Category picker and expand **Outdoor Living > Gardening** (and Outdoor Living's other children)
   to see the real node names; log them. Then set **Category** to the path given (arrow buttons, not the search
   box). Where several nodes are listed with "+", select them all in one search. If a node differs, pick the
   closest and log it. If a node is empty at 20+, use its parent (we split it at merge using the Subcategory column)
   or a Title Keywords search, and log it.
2. **ASIN Sales min 20**. No brand or other filters. Sort by ASIN Revenue, highest first.
3. Under 500: export once. At 500 (capped): split by **Price** into bands that each return under 500 (shared edges
   are fine, we de-duplicate on ASIN); split a band again if it still shows 500; make the last band open-ended
   (e.g. 1999+).
4. File names `w4_cat_<sub-category>__<band>.csv` if the browser can rename; otherwise log each download's number.

Log (`partA_log.tsv`): `file_no, sub-category, category path used, price band, rows, capped`.

| Sub-category | Category path (Amazon India) |
|---|---|
| Plant Stands | Outdoor Living > Gardening > Plant Containers > Plant Stands |
| Flower Pots & Planters | Outdoor Living > Gardening > Plant Containers > Flower Pots + Planters + Window Boxes (+ any other pot/planter child except hanging and stands) |
| Hanging & Railing Planters | Outdoor Living > Gardening > Plant Containers > Hanging Planters (+ Plant Hangers / Outdoor Hanging Brackets wherever they sit) |
| Watering Equipment | Outdoor Living > Gardening > Watering Equipment (whole: hoses & accessories, watering cans, sprinklers, nozzles, drip kits) |
| Gardening Tools | Outdoor Living > Gardening > Gardening Tools (whole: hand tools, pruners, garden twine, gardening gloves, tool sets) |
| Seeds & Bulbs | Outdoor Living > Gardening > Seeds & Bulbs (or Plants, Seeds & Bulbs > Seeds) |
| Live Plants | Outdoor Living > Gardening > Plants, Seeds & Bulbs > Plants (live indoor/outdoor plants); if no node, Title Keywords "live plant" |
| Soil, Fertiliser & Plant Care | Outdoor Living > Gardening > Soils, Mulches & Planting Media + Fertilizers + Plant pest control / plant care |
| Plant Supports & Trellises | Outdoor Living > Gardening > Plant Cages & Supports + Trellises + Arbors |
| Grow Kits & Grow Lights | Outdoor Living > Gardening > Hydroponics / Growing Lamps / Grow kits |
| Garden Decor & Solar Lights | Outdoor Living > Garden Décor (statues, ornaments, wind chimes) + Outdoor Lighting > Solar Lights |

## At the end of each sitting

1. `partB_log.tsv`, `partA_log.tsv` and short resume notes (what is done, where to resume, node names found, anything odd).
2. Upload the CSVs (a zip is fine), in download order.
