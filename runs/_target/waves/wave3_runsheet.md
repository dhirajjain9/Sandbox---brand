# Wave 3: run sheet for Claude in Chrome (Cleaning, Pooja, Storage, Bath, Home Improvement)

Give Claude in Chrome this file and `wave3_brand_batches.tsv` (same folder), with Helium 10 open and signed in.
Part B (brands) first, then Part A (categories, full price-split pull). Expect two or three sittings; keep the
logs and resume notes as in wave 2.

---

You are collecting Amazon India data from Helium 10 Black Box, open and signed in in this browser. Work read-only:
do not change account, billing or alert settings, do not save or delete lists, do not buy anything. If something
needs a login, payment or upgrade, stop and tell me. If Helium 10 shows a usage or search limit, or "Unknown server
error" three times, stop and tell me how far you got.

Every search: Black Box > Products, marketplace **Amazon India (.in)** (check it each time), export as CSV
("Export Data..." > "...as a CSV file"). Use element (ref) clicks, not screen coordinates; keep the window full
size. "Viewing 1-100 of N items": N = 500 means the result is capped. The drawer's "Clear" button also wipes the
ASIN Sales minimum; re-enter it after using it.

## Part B: brand batches (do first)

`wave3_brand_batches.tsv` has 17 batches (`batch <tab> category group <tab> brand | brand | ...`), 307 brands.
Filters: **Exact Brand Search** = the batch's names (comma-separated), **ASIN Sales min 1**, no category, no price.
Export each as `w3_brands_<batch>.csv`. If a batch hits 500, split it in halves (`_a`, `_b`); if one brand alone
hits 500, export it once and mark it CAPPED. Short or common names (one word, generic words): note the seller and
product types so we can check they are our brand.

Log (`partB_log.tsv`): `seq, batch, part, brands, rows, capped, notes`.

## Part A: category view, FULL pull split by price (do second)

For each sub-category below we want **every product with ASIN Sales (units) of 20 or more**, not just the top 500.

1. Set **Category** to the path given (expand the tree with the arrow buttons; the picker's search box is
   unreliable). Where several nodes are listed with "+", select them all in one search. If a node name differs,
   pick the closest and log the path you used. If a node returns 0 products at 20+, try the parent or the
   suggested Title Keywords search (no category), and log it.
2. **ASIN Sales min 20**. No brand or other filters. Sort by ASIN Revenue, highest first.
3. If the result is **under 500**, export it once.
4. If it is **500 (capped)**, split by **Price**: choose bands so each returns under 500 (e.g. 0-299, 299-499,
   499-799, ...; shared edges are fine, we de-duplicate on ASIN). If a band still shows 500, split that band again.
   Export every band. Make the last band open-ended (e.g. 1999+), so no product is missed.
5. File names: `w3_cat_<sub-category>__<band>.csv` if the browser can rename; otherwise log each download's
   number against its row.

Log (`partA_log.tsv`): `file_no, sub-category, category path used, price band, rows, capped`.

| Group | Sub-category | Category path (Home & Kitchen > ... unless it says Home Improvement) |
|---|---|---|
| Cleaning & Household | Mops & Mopping Supplies | Home Improvement > Cleaning Supplies > Mopping Supplies |
| Cleaning & Household | Brooms & Dustpans | Home Improvement > Cleaning Supplies > Brooms + Dustpan & Brush Sets + Sweeping Parts & Accessories |
| Cleaning & Household | Cleaning Cloths & Dusters | Home Improvement > Cleaning Supplies > Cleaning Cloths + Feather Dusters |
| Cleaning & Household | Scrubs, Sponges & Brushes | Home Improvement > Cleaning Supplies > Scrubs & Sponges + Brushes + Cleaning Sets |
| Cleaning & Household | Cleaning Gloves | Home Improvement > Cleaning Supplies > Cleaning Gloves |
| Cleaning & Household | Buckets & Bowls | Home Improvement > Cleaning Supplies > Buckets & Bowls |
| Cleaning & Household | Squeegees & Wipers | Home Improvement > Cleaning Supplies > Squeegees |
| Cleaning & Household | Dustbins | Home & Kitchen > Home Storage & Organisation > Waste & Recycling > Dustbins (+ Bathroom Bins) |
| Cleaning & Household | Garbage Bags | Home & Kitchen > Home Storage & Organisation > Waste & Recycling > Dustbin Bags |
| Cleaning & Household | Foil, Cling Wrap & Baking Paper | Kitchen & Dining: find the foil / cling film / wraps node; else Title Keywords "aluminium foil", "cling wrap", "butter paper" (Home & Kitchen) |
| Pooja | Deity Idols & Frames | Religious & Spiritual Items > Pooja Articles > Deity Idols, Photo Frames & Accessories |
| Pooja | Pooja Thalis & Sets | Religious & Spiritual Items > Pooja Articles > Pooja Thali Set + Pooja Thali |
| Pooja | Pooja Mandir & Chowki | Religious & Spiritual Items > Pooja Articles > Pooja Mandir + Pooja Chowkis |
| Pooja | Pooja Lamps, Diyas & Bells | Religious & Spiritual Items > Pooja Articles > Pooja Lamps + Pooja Bells + Dhoop & Camphor Holders + Pooja Kalash + Shankh |
| Pooja | Incense & Dhoop | Religious & Spiritual Items > Religious Incense Sticks + Sambrani Dhoop; ALSO check Health & Personal Care for incense/agarbatti nodes (Black Box files much pooja there) |
| Pooja | Pooja Supplies | Religious & Spiritual Items > Pooja Supplies (wicks, camphor, samagri, cow dung cakes) + Prayer Beads/Rudraksha Items |
| Storage & Organisation | Clothes Covers & Storage Bags | Home Storage & Organisation > Clothing & Wardrobe Storage > Clothes Covers + Clothes Bags + Space Saver Bags |
| Storage & Organisation | Hangers | Home Storage & Organisation > Clothing & Wardrobe Storage > Clothes Hangers |
| Storage & Organisation | Drawer & Wardrobe Organisers | Home Storage & Organisation > Clothing & Wardrobe Storage > Drawer Organisers + Wardrobe Storage Accessories + Hanging Shelves + Collapsible Wardrobe + Wardrobe Jewelry Organisers |
| Storage & Organisation | Storage Boxes & Baskets | Home Storage & Organisation > Boxes, Baskets & Bins (whole node) |
| Storage & Organisation | Wall Hooks & Key Holders | Home Storage & Organisation > Home Storage Hooks (whole node) |
| Storage & Organisation | Laundry Baskets & Bags | Home Storage & Organisation > Laundry Organization (whole node) |
| Storage & Organisation | Shoe Racks | Home Storage & Organisation > Shoe Organization (whole node) |
| Storage & Organisation | Shelves & Drawer Units | Home Storage & Organisation > Racks, Shelves & Drawers (whole node) |
| Storage & Organisation | Cloth Drying Stands | find a drying rack / clothes airer node under Laundry Organization; else Title Keywords "cloth drying stand" (Home & Kitchen) |
| Bath & Laundry | Bathroom Accessories | Home Storage & Organisation > Bathroom Accessories & Organization > Soap Dispensers + Toothbrush Holders + Bathroom Accessory Sets + Cosmetic Organizers + Tissue Holders + Shower Caddies + Bathroom Trays + Tissue Paper Boxes |
| Bath & Laundry | Toilet Brushes | Home Storage & Organisation > Bathroom Accessories & Organization > Toilet Brushes & Holders |
| Bath & Laundry | Shower Curtains & Rods | Home Storage & Organisation > Bathroom Accessories & Organization > Shower Curtains + Shower Curtain Rods |
| Bath & Laundry | Bathroom Hardware | Home Improvement > Hardware > Bathroom Hardware (towel bars, bathroom shelves, hooks) |
| Bath & Laundry | Bathroom Fixtures | Home Improvement > Kitchen & Bath Fixtures > Bathroom Fixtures (taps, showers, health faucets) |
| Home Improvement & Tools | Wallpaper & Wall Stickers | Home Improvement > Painting Supplies, Tools & Wall Treatments > Wallpaper & Wallpapering Supplies + Wall Stickers & Murals |
| Home Improvement & Tools | Paint & Painting Tools | Home Improvement > Painting Supplies, Tools & Wall Treatments > Paint & Primer + Painting Supplies & Tools |
| Home Improvement & Tools | Hand Tools & Tool Kits | Home Improvement > Power & Hand Tools > Hand Tools + Tool Organisers + Measuring & Layout Tools |
| Home Improvement & Tools | Power Tools | Home Improvement > Power & Hand Tools > Power Tools + Power Tool Accessories |
| Home Improvement & Tools | Door Hardware & Locks | Home Improvement > Hardware > Door Hardware & Locks + Padlocks & Hasps |
| Home Improvement & Tools | Cabinet & Furniture Hardware | Home Improvement > Hardware > Cabinet Hardware + Furniture Hardware + Shelf Brackets & Supports |
| Home Improvement & Tools | Electrical Accessories | Home Improvement > Electrical > Switches & Dimmers + Adapters & Multi-Outlets + Cord Management + Smart & Remote Controlled Plugs + Door Chimes & Bells (NOT Power Strips: done in wave 2) |
| Home Improvement & Tools | Home Safety & Security | Home Improvement > Safety & Security > Home Security Systems + Safes & Safe Accessories + Fire Safety + Household Alarms |
| Home Improvement & Tools | Kitchen Fixtures | Home Improvement > Kitchen & Bath Fixtures > Kitchen Fixtures (sinks, kitchen taps) |
| Home Improvement & Tools | Ladders | Home Improvement > Hardware > Ladders |

Suggested order: Pooja, Cleaning & Household, Storage & Organisation, Bath & Laundry, then Home Improvement &
Tools (largest; Wallpaper, Hand Tools and Door Hardware may need many bands).

## At the end of each sitting

1. `partB_log.tsv`, `partA_log.tsv` and short resume notes (what is done, where to resume, anything odd).
2. Upload the CSVs (a zip is fine).
