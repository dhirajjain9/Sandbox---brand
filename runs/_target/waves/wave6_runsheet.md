# Wave 6: run sheet for Claude in Chrome (light Furniture, Mattresses, Air Coolers, Humidifiers, Microwaves)

PARKED: run after wave 5 is complete (user, 3 Dec). Categories only, same method as wave 4 Part A.
Why: the user's Subcategory Radar workbook scores Furniture and Heating & Cooling as in scope; our waves 1-4 had
no Furniture and missed Air Coolers / Humidifiers. Kept out on purpose: ACs, fridges, washing machines, dishwashers
(big-ticket, installation and service, MNC-led), beds, wardrobes, sofas, dining sets, TV units (heavy, slow), Craft
Materials (out of scope in the workbook). Expected size: about 25-40 Black Box searches, one sitting.
Give Claude in Chrome this file with Helium 10 open and signed in. Keep a log and resume notes as in waves 2-5.

---

You are collecting Amazon India data from Helium 10 Black Box, open and signed in in this browser. Work read-only:
do not change account, billing or alert settings, do not save or delete lists, do not buy anything. If something
needs a login, payment or upgrade, stop and tell me. If Helium 10 shows a usage or search limit, or "Unknown server
error" three times on the same search, stop, write resume notes and tell me how far you got.

Every search: Black Box > Products, marketplace **Amazon India (.in)** (check it each time), export as CSV
("Export Data..." > "...as a CSV file"). Use element (ref) clicks, not screen coordinates; keep the window full
size. "Viewing 1-100 of N items": N = 500 means capped. The drawer's "Clear" button also wipes the ASIN Sales
minimum; re-enter it after using it. When a result count repeats the previous search's, check the results really
refreshed before exporting. Do not re-export a search you already exported.

## Category view, FULL pull split by price

For each sub-category below we want **every product with ASIN Sales (units) of 20 or more**.

1. First open the Category picker and expand **Home & Kitchen > Furniture** (all children, two levels) and
   **Home & Kitchen > Heating, Cooling & Air Quality** and **Large Appliances / Kitchen & Home Appliances >
   Microwave Ovens**; log the real node names. Set **Category** to the path given (arrow buttons, not the search
   box). Where several nodes are listed with "+", select them all in one search. If a node differs, pick the
   closest and log it. If a node is empty at 20+, use its parent (we split it at merge using the Subcategory
   column) and log it.
2. **ASIN Sales min 20**. No brand or other filters. Sort by ASIN Revenue, highest first.
3. Under 500: export once. At 500 (capped): split by **Price** into bands that each return under 500 (shared edges
   are fine, we de-duplicate on ASIN); split a band again if it still shows 500; make the last band open-ended.
4. File names `w6_cat_<NN>_<sub-category>__<band>.csv` if the browser can rename; otherwise log each download's number.

Log (`w6_partA_log.tsv`): `file_no, sub-category, category path used, price band, rows, capped`.

| # | Sub-category | Category path (Amazon India) |
|---|---|---|
| 01 | Study Tables & Laptop Desks | Furniture > Home Office Furniture (or Study & Home Office) > Desks + Computer/Study Tables + Laptop Tables / Lap Desks |
| 02 | Study & Office Chairs | Furniture > Home Office Furniture > Chairs (office, study, gaming chairs) |
| 03 | Bean Bags & Poufs | Furniture > Living Room Furniture > Bean Bags + Ottomans / Poufs (+ Bean Bag fillers if a separate node) |
| 04 | Side, Coffee & End Tables | Furniture > Living Room Furniture > Tables (coffee, side, end, nesting, console) |
| 05 | Stools & Folding Chairs | Furniture > Seating / Living Room > Stools + Folding Chairs + Plastic Chairs (not sofas, recliners) |
| 06 | Kids' Furniture | Furniture > Kids' Furniture (whole) |
| 07 | Hallway & Entryway Furniture | Furniture > Hallway / Entryway Furniture (whole; shoe racks there are dropped at merge, they are in wave 3) |
| 08 | Bathroom Cabinets & Furniture | Furniture > Bathroom Furniture (whole) |
| 09 | Kitchen Trolleys & Carts | Furniture > Kitchen Furniture (whole: trolleys, carts, kitchen racks/cabinets) |
| 10 | Balcony & Outdoor Furniture | Outdoor Living > Garden & Outdoor Furniture (or Furniture > Garden & Outdoor), whole |
| 11 | Mattresses | Furniture > Bedroom Furniture > Mattresses (+ Mattress Toppers if separate; not protectors, they are in wave 2) |
| 12 | Air Coolers | Heating, Cooling & Air Quality > Air Coolers |
| 13 | Humidifiers & Dehumidifiers | Heating, Cooling & Air Quality > Humidifiers + Dehumidifiers (+ Humidifier accessories if separate) |
| 14 | Microwave Ovens | Large Appliances (or Kitchen & Home Appliances) > Microwave Ovens (solo, grill, convection; not OTGs, they are in wave 1) |

## At the end of each sitting

1. `w6_partA_log.tsv` and short resume notes (`resume_notes_wave6.md`): what is done, where to resume, node names
   found, anything odd.
2. Upload the CSVs (a zip is fine), in download order.

## After merge (us, not Chrome)

Route with a `wave6_route` like wave 4 (drop products already in waves 1-5: shoe racks, mattress protectors, OTGs,
bathroom shelves), `category_wave` with `wave6_subcats.json`, add "Furniture" to the Radar's groups, rerun the Radar,
then add the top-5 brands of each new sub-category that we have not pulled to the benchmark list (brand pulls).
