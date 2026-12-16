# Notes for Claude

## Quick-commerce sales by brand (ready to use)

`runs/_qcom/qcom_brand_sales.csv`: every brand in our GobbleCube exports, by platform (Blinkit, Zepto,
Instamart), category and month. 1,669 brands, Jul-Oct 2026 for all three platforms, plus Blinkit Home Decor
top-5 brands back to Aug 2025. Sales = Est. Category Share x category size (Rs lakh, at MRP and at selling
price); months without a category size keep the share and leave sales blank.

- Look up a brand: `python -m pipeline.qcom_brand_sales brand <name> [--by category]`
- Rebuild after adding a GobbleCube export to `data/raw/gobblecube/`: `python -m pipeline.qcom_brand_sales build`
  (see the module docstring for sources and how to add one)
- Use this before asking the user for a GobbleCube run. A brand absent from it is not listed in the
  exported home and kitchen categories; say that, not "no data".
- Brand names are as GobbleCube shows them ("Milton" there mixes Hydro Valves and the original Milton).

## Amazon 30-day sales for the quick-commerce brands

`runs/_qcom/amazon_brand_sales_30d.csv` (brand totals) and `runs/_qcom/qcom_amazon_by_category.csv`
(quick-commerce category x brand, Sep/Oct 2026, with Amazon alongside); shown on the dashboard's Quick
commerce page (`outputs/dashboard/qcom.json`). Helium 10 pull of 26 Nov 2026: 580 brands queried (96% of
quick-commerce sales); 1,189 small brands have amazon_status "not queried". PROPER NUMBERS (user, 16 Dec: 'rebuilt with proper numbers'): build now counts every listing seen in any pull once (26 Nov brand-search rows first, then the latest Black Box export per ASIN, amazon_brand_sales.blackbox_rows; column source on the rows) - the brand searches missed listings (Shreeji Creations Rs 7.8 -> 104.6 lakh, HOOBRO 33.6 -> 129.8, Solimo 1,733 -> 2,682). Total Rs 6,136 -> 6,520 Cr a month; of 1,640 brands found before, 1,183 unchanged, 325 up 1-20%, 121 up 20%+, none down; 346 more brands found (not queried 666 -> 336). Target list 1,093 -> 1,094: A-WELL, Ayodhya Bhakti, Pan Aromas now mostly home (in); Imeco and Kleenest now mostly non-home (Health & Personal Care) (out). To extend: run search_products
batches with context starting "Amazon 30-day sales for quick-commerce brands", then
`python -m pipeline.amazon_brand_sales extract` and `build`, then rebuild the dashboard. Splitting capped
batches is expensive (about one call per brand); budget Helium 10 calls (1,000 a month).

## TARGET: master extraction list (set by the user, 26 Nov 2026)

`runs/_target/master_list.csv`: **1,098 brands** (8 Dec: +141 from the bulk screen's 'Not on our lists' review, user: '89 + 30 + 41 - lets add them as Targets ... dont add the ones which have raised investments'; list and held-back reasons in pipeline/target_additions.json, outcome runs/_target/additions_8dec.csv; 17 held back = 14 funded / roll-up owned (NUUK, SleepyCat, Frido, CÜRAA, Basil, The Artment, Happi Planet, Nester, EDT, HEELIUM, KYARI, Nurturing Green, Balwaan Krishi, TrustBasket) + 3 listed-owned (Command, CamPure, MANGALAM); ShineXPro, UN1QUE out as mostly non-home; added brands override 'Established (workbook)'; Master File 'Skipped (Established)' brands on no list are Established in the bulk screen. 957 on 7 Dec, after wave 6 brand pulls: Pan Aromas now flagged mostly non-home, 55% Health & Personal Care once Part B filled its categories; 958 on 6 Dec after wave 5 and its gap-fill; 965 before the gap-fill; 989 on 3 Dec after wave 4 brands and name checks; 1,093 after wave 3: 227 flagged "Mostly non-home on Amazon" = under 50% of Amazon sales in Home & Kitchen, Home Improvement or Outdoor Living, applied where category is known for at least half the sales; wave 4 added 104 more, mostly toys, sports, shoes, bags, office; review now due. Generic and Disney excluded; 6 duplicates merged via aliases, Snapple un-excluded; after wave 1 Part B listed-company and licence additions and 27 no-product-fit electronics/gaming brands) = Master File brands excluding "Skipped" and
"Skipped (Established)" (336) + quick-commerce brands not in the Master File (1,233), minus 215 exclusions
(established per workbook or well-known, listed-company owned, roll-up owned: Mensa, GlobalBees, Upscalio, GOAT;
lists in `pipeline/target_exclusions.py`; excluded rows kept in master_list_with_exclusions.csv).
This is the list data extraction must cover. Rebuild after each pull: `python -m pipeline.target_list <workbook.xlsx>`.
Coverage at setting: Amazon full pull 290 (239 found, 51 none selling), 1,064 not yet; quick commerce 1,060.
Extraction runs in category waves (`runs/_target/master_list_waves.csv`, groups in `pipeline/category_groups.py`):
wave 1 Appliances + Kitchen & Dining + Kitchen Storage (250 brands), wave 2 Home Furnishing + Decor & Gifting +
Lighting (292), wave 3 Cleaning, Pooja, Storage, Home Improvement, Bath (308), wave 4 the rest (214). Each wave =
Black Box sub-category exports (category view) + brand batches (`runs/_target/waves/`).
Status 27 Nov: WAVE 1 COMPLETE. Brand pulls: 214 found, 115 no match. Categories: 39 sub-categories on the dashboard
(Appliances 20, Kitchen & Dining 14, Kitchen Storage & Bottles 5; Egg Boilers had nothing to export). Sales floors differ
and are labelled per sub-category: 5 (most), 20 (Bakeware, Mugs, Glasses, Bottles, Flasks, Lunch Boxes, Spice, and since 6 Dec Kitchen
Tools, Storage Containers). Brand-name aliases (our name -> Amazon brand) in `pipeline/brand_aliases.json`, applied by amazon_brand_sales build and target_list (merges Master File + quick-commerce duplicates); alias checks are parked until all 4 waves are done, then one combined round: `runs/_target/alias_check_pending.tsv` (add each wave's no-match brands to it). Kitchen Tools excludes products already in Knives, Choppers, Bakeware, Serveware, Cutlery; Glasses excludes Mugs and Flasks products; Cutlery = cutlery
sub-categories only. WAVE 2 (2 Dec): brand pulls COMPLETE (152 found, 121 no match; no-match list added to alias_check_pending.tsv). Categories: ALL 31 merged (source: Chrome session's w2_category_market_partA, raw copy data/raw/helium10/wave2/w2_category_market_partA_dec02.csv.gz). Home Furnishing (12) = every listing selling 20+ a month (price-split, 2 Dec). Decor & Gifting (10) and Lighting (9) also complete (2 Dec): the 12 that were capped re-pulled by price split (48 files, data/raw/helium10/wave2/partA_bands2; keyword sub-categories filtered to the Amazon categories kept earlier and de-duplicated against node-based sub-categories); the other 7 were under 500. All 31 = every listing selling 20+ a month. The 27 Nov Decor top-500 files lost ~90-130 products each by 2 Dec (Rs 13.6 Cr), same Helium 10 data change; excluded like Home Furnishing. Keyword searches (filtered): Sofa Covers, Party Decorations, Gift Hampers, String & Fairy Lights, Extension Boards, Night Lights. 925 products seen 27 Nov but gone from Helium 10 on 2 Dec (not active, not out of stock) are excluded from totals (snapshot='nov27_only' in the raw file, about Rs 18 Cr). WAVE 2 COMPLETE.
WAVE 3 COMPLETE (2 Dec): brand pulls 122 found, 154 no match in target (no-match list in alias_check_pending.tsv; Maybelline/Lakme aliases). Categories: 42 sub-categories (Pooja 6, Cleaning & Household 11 incl. new Tissues & Paper Towels, Storage & Organisation 10 incl. Ironing Boards, Bath & Laundry 5, Home Improvement & Tools 10), every listing selling 20+ a month, built by `python -m pipeline.wave3_route` (routes keyword and whole-node searches by Amazon Subcategory; Amazon's HPC > Pooja Supplies node routed by title; Bathroom Fixtures vs Hardware split by subcategory; drops products already in waves 1-2: 986 deity idols stay in wave 2 Showpieces & Figurines, butter paper in wave 1 Bakeware) then category_wave with wave3_subcats.json. Cloth Drying Stands keyword file (#87) never uploaded; drying racks come from Laundry Organization. Not pulled (offered): HPC > Household Supplies > cleaners, dishwashing, laundry, air fresheners, pest control. Data quality: `pipeline/data_quality.json` lists ASINs with implausible Helium 10 estimates (Robustt glove bulk packs, Rs 34 Cr), dropped in amazon_brand_sales and category_wave; it also holds the wave 3 brand-name check exclusions (12 common-name brands that are other companies, e.g. Plush, Roots, Century, Giri; unrelated products of Maruti, Pyramid, Everyday, Ambica, Moksh; runs/_target/waves/wave3_brand_name_checks.csv). Sales-estimate review across waves 1-3: runs/_target/waves/suspect_estimates_reviewed.csv (only Robustt implausible; wave 1 robot vacuums, Rs 103 Cr of Vacuum Cleaners' Rs 147 Cr, are high and unverified, kept). Harrison (padlocks): OUT (user, 16 Dec: 'Its locks - not even a home category'): target_exclusions.OTHER 'Not a home category: locks' (target list 1,096 -> 1,093 with Robustt and Johnson) and brand_screen_bulk.NOT_HOME_MANUAL (listed in removed_non_home.csv). Robustt OUT the same way (user, 16 Dec: 'its more commercials - remove from home'; audit brand A26, its sprint/9d rows now unused). Johnson (H&R Johnson) excluded as Listed: Prism Johnson (user, 16 Dec: 'remove').
WAVE 4 COMPLETE (3 Dec): brand pulls (45 exports in data/raw/helium10/wave4/partB; duplicate re-exports dropped) 161 of 246 wave 4 brands found; 104 now flagged mostly non-home; 87 no match in target added to alias_check_pending.tsv (W4-1..5). Name checks: runs/_target/waves/wave4_brand_name_checks.csv (Sss, Sterling excluded as other companies; Johnson = H&R Johnson, owned by listed Prism Johnson - excluded 16 Dec). Gardening: 11 sub-categories, every listing selling 20+ a month, Rs ~29 Cr a month, built by `python -m pipeline.wave4_route` (Outdoor Decor node, solar-light and plant-stand title searches filtered by Amazon Subcategory; household pressure pumps dropped from Watering Equipment, Rs 1.9 Cr; products in waves 1-3 dropped) then category_wave with wave4_subcats.json. Not pulled: outdoor pest control, indoor grow-light node. ALL 4 WAVES DONE: next is the combined alias round and the non-home review.
WAVE 5 (run sheet 3 Dec, brands only): runs/_target/waves/wave5_runsheet.md. Part A = 493 target brands with no Amazon match (waves 1-4 + R1/R2 spellings; wave5_alias_brands.csv): loose Black Box brand search in 44 batches, amazon.in lookup for 56 short/common names and leftovers, exact pull of found spellings. Part B = 238 benchmark brands not yet pulled (runs/_benchmark/benchmark_brands.csv = top-5 brands of every sub-category + excluded established/listed/roll-up brands selling in our sub-categories; 67 batches, 47 single big brands split by price at 20+ a month).
WAVE 5 COMPLETE (6 Dec): Part B merged (442 of 443 benchmark brands; Bombay Greens has no rows). Part A: exact pulls X01-X15 merged (data/raw/helium10/wave5/raw3 + raw4, log wave5_exact_pull_log.tsv P1-P47; Omizoo X02r and duplicate Story@Home Rs1500+ dropped; Story@Home and Boldfit kept at min 1 = complete). 31 aliases added (incl. Aristoplast -> ARISTO); name checks in runs/_target/waves/wave5_brand_name_checks.csv (new Plush/Giri/Enn/Sss ASINs excluded as in waves 3-4; Doctor, Nandini not the target companies). Master list now 965 (35 newly found, 22 flagged mostly non-home, Florida and Aurave merged by alias); Amazon found 549, no selling listing 416. Errai Homes found via X01.
WAVE 5 GAP-FILL (6 Dec, Archive 19, log wave5_gapfill_log.tsv; files 46/47 were downloaded in swapped order, mapped by price): Bombay Greens found (443 of 443 benchmark brands); 36 unsure spellings pulled (data/raw/helium10/wave5/raw5), verdicts in wave5_brand_name_checks.csv (aliases Trendy Home -> Senego, Krishna Furniture -> Krishna Wood Decor, Swarajya, Greenland, Keep-It-Fresh, Ratnas, Bombay Greens; Roots/Star/Zep ASINs excluded; Karpure (Cycle line) added to established, Steelgrip to Pidilite listed). Master list 958 (11 found). Kitchen Tools & Utensils and Kitchen Storage Containers now 20+ a month like the other wave 1 floor-20 sub-categories (20-49 band appended to w1_category_market_partA.csv, deduped against wave 1; pre-gap copy w1_category_market_partA_before_gapfill.csv; category_market rows rebuilt from data/raw/helium10/wave1/partA_floor20_kitchen): Rs 38.7 -> 41.6 Cr and 36.3 -> 38.9 Cr a month; no Radar tier changed. Swarajya (pooja ghee) is flagged non-home only because Amazon files it under Grocery.
WAVE 6 MERGED (6 Dec, Archive 20; logs runs/_target/waves/wave6_partA_log.tsv, wave6_partB_log.tsv, wave6_resume_notes.md): Part A = 14 sub-categories (light Furniture 11 incl. Mattresses, Air Coolers, Humidifiers & Dehumidifiers, Microwave Ovens), every listing selling 20+ a month, built by `python -m pipeline.wave6_route` (data/raw/helium10/wave6/partA -> partA_final; mixed files 3-6 skipped; armchairs/recliners dropped from Stools, dining sets from Kitchen Trolleys, cushions/tablecloths from Outdoor; shoe racks -> Shoe Racks, doormats -> Doormats, bathroom towel racks/corner shelves -> Bathroom Hardware; 979 products already in waves 1-4 dropped) then category_wave on wave6/cat_market_input (those 3 existing sub-categories = earlier file + wave 6 additions). Mattresses Rs 73 Cr, Microwaves 37, Study Chairs 34, Study Tables 26 a month. Wave 6 sub-categories got Keepa history 7 Dec (300 products, 15 sub-categories incl. Outdoor Pest Control; 2e/2f/4c/4d/4e now filled for all 138; no tier changed at either level, Outdoor Pest Control #9 -> #5, Kids' Furniture #54 -> #98). Part B (household consumables: Laundry ~Rs 97 Cr, Dishwashing 26, Indoor pest 4.6; Cleaners and Outdoor pest only up to Rs 250; Air Fresheners empty) in data/raw/helium10/wave6/partB, NOT merged - user to decide (off-tree today as 'Home care liquids (not pulled)'). 7 Dec (Archive 21, 59 files, logs wave6_partB_log.tsv + wave6_brand_log.tsv): Part B COMPLETE, Cleaners and Outdoor pest Rs 250+ added (files 44-54): Laundry Rs 97 Cr, Household Cleaners 51, Outdoor Pest Control 38 (mosquito nets 11), Dishwashing 26, Indoor pest 4.6 a month, 7,178 products, Rs 216 Cr; still not on the tree. Wave 6 brand pulls (files 55-102, data/raw/helium10/wave6/brands, batches wave6_brand_batches.tsv): 63 top-5 brands of the wave 6 sub-categories and consumables (furniture, mattresses, LG/IFB/Bajaj/Symphony, Harpic/Ariel/Tide/Finish/HIT...), all found; single capped brands at 20+ a month, Plantex in 5 price bands. Name check (wave6_brand_name_checks.csv): FORTUNE grocery listings (Adani Wilmar oils/atta, 55 ASINs, Rs 21 Cr) excluded in data_quality.json; the FORTUNE kept is a dishwasher-detergent brand.
KEEPA HISTORY JOB: COMPLETE (5 Dec; wave 6 added 7 Dec, 2,747 in all). All histories in data/raw/keepa/history/ (gitignored); hourly task deleted. Spot-check: 20 products re-fetched (data/raw/keepa/history_check/), all 1,532 overlapping points identical. `python -m pipeline.keepa_metrics` -> runs/_keepa/history_metrics.csv (+ _category.csv). IN THE RADAR since 6 Dec: 2f, 4c, 4d, 4e (KEEPA_METRICS in subcat_radar; 4c replaces the Black Box proxy), normal months only (Dec 2025, Feb-Jun, Sep 2026; Jan, Jul, Aug, Oct, Nov are event months, Oct = 2.4x normal); 4e = event / normal months. 2b and 2e BLANK (user, 6 Dec, BLANK_METRICS): the normal-month trend tracked summer vs winter (Spearman -0.62 with Dec/May revenue: fans +109%, air purifiers -57%), the festive version tracked festive exposure (0.65 with 4e). Year-on-year Keepa job STOPPED (user, 6 Dec) after 56 products (data/raw/keepa/history_yoy/, unused: only 25 had both Sep-Nov windows, and YoY repeats 2a). 2e BACK (6 Dec) as a relative breakout: Sep / May-Jun units 1.5x+ the sub-category's own step, 300+ in Sep (no link to season, festive or the step). 2b STILL BLANK, to come from Amazon search-volume history (tested 3 keywords via Helium 10 tools; full pull by Claude in Chrome, user 6 Dec): runs/_search/search_volume_runsheet.md + keyword_list.csv (274 keywords, 2 per sub-category, 137 incl. wave 6); 2b = Keepa revenue step Sep-Nov/Jun-Aug 2026 / search step Sep-Nov/Jun-Aug 2025 - 1; same pull fills 1c and 2c.
PARKED until wave 5 is merged (user, 3 Dec) - raise it then: Radar's 16 blank metrics via Helium 10 tools (keyword search volume/trend, review complaints, ad share) and Keepa (discount vs MRP, sale-event lift), sampled per sub-category, roughly 250-600 Helium 10 calls from the 1,000/month budget; plus optional gaps: household consumables nodes, a non-festive (January) re-pull.
PARKED FOR LATER AGENTS (user, 7 Dec: 'we will build agents later'; do not raise until asked): search-volume 2b/1c/2c (keyword run or monthly repeat pulls), 4g branded search, 6d ad intensity, 6b review complaints, January re-pull, Amazon pull for the 1,189 small quick-commerce brands. Focus is completion of waves 1-6.
RADAR CHANGES (3 Dec): suggested tweaks (established-brand share, Room to Win must-clear, de-seasonalise, higher size gate, fixed scales, ASP band) judged not good enough by the user; do not raise or push them - the user will start a fuller discussion.
Roles: we do data and diligence; outreach decisions belong to the outreach team.

## Subcategory Radar (sub-category scoring model, added 3 Dec)

User's model `data/raw/models/Subcategory_Radar_Sandbox.xlsx` (gitignored; control towers = weights, thresholds, floors,
ceilings, size gate, tiers, read at run time). `python -m pipeline.subcat_radar` scores our 112 wave sub-categories from
product-level Black Box rows (waves 1-3) + quick commerce mapped via runs/_taxonomy; writes runs/_radar/ (inputs, scores,
summary, Subcategory_Radar_filled.xlsx = the user's workbook with our data, formulas recalculate to the same result).
Engine reproduces the workbook's own Scores tab exactly. 19 of 35 metrics filled; search, complaints, ads, D2C, qcom
growth/restocks still blank. Growth metrics use revenue / implied base - 1 (raw listing % means are unusable).
Quick-commerce check (user decision, 3 Dec): 3a platforms and 3g broader-aisle presence carry weight 0
(WEIGHT_OVERRIDES in pipeline/subcat_radar.py; the workbook itself still has the old weights) and presence is a flag:
no quick-commerce sales = 0 on Qcomm Traction. Unmatched sub-categories (Sofa Covers, Shoe Racks, Ceiling Lights, ...)
get quick-commerce products by name (QC_NAME_RULES), overriding the matcher's model guesses.
Gardening quick commerce (3 Dec): products in gardening aisles matched by name (QC_GARDEN_RULES; fresh bouquets count nowhere, live potted plants go to Live Plants, not Artificial Plants/Flowers); gardening sub-categories keep products from other aisles only if the name says gardening. Artificial Flowers' quick commerce fell from Rs 8.6 Cr to 2.9 Cr a month.
Price Resilience re-weighted (user decision, 3 Dec; WEIGHT_OVERRIDES): 4a 0.30, 4b 0.15, 4h 0.05, 4d 0.15, 4e 0.10, 4c 0.10, 4f 0, 4g 0.15 (five ideas: price-sales link, premium share, discount dependence, price trend, brand pull); the workbook itself still has the old weights. Possible next step the user may take up: this check's bar 60 -> 55; 4b by units instead of revenue; 4e as lift on sale days, not sale months.
Economics redesigned (user decision, 3 Dec; WEIGHT_OVERRIDES + METRIC_OVERRIDES): price (6a) and weight (6c) cancelled out (scores correlate -0.8). Now 6a = ticket size, band score (100 for average price Rs 500-3,000, log-linear to 0 at Rs 150 and Rs 10,000, Fixed 0-100), weight 0.20; 6c = freight burden, kg per Rs 1,000 of price (lower better, Rank), 0.25; 6b damage/returns 0.30 and 6d ad intensity 0.25 still blank, so today 44% / 56%. The filled workbook carries it (Calc 6a band formula, CT_Raw_to_Mid rows, 6c input as the ratio); radar_inputs keeps raw 6a_asp / 6c_kg. Repeat purchase is a known gap, left out.
Current run (7 Dec, after wave 6 + Outdoor Pest Control; Keepa 2e/2f/4c/4d/4e in, 2b blank; 138 sub-categories, Rs 2,387 Cr): Priority 4 (Bedsheets, Flasks & Thermos, Table Linen, Pillows), Worth a look 16 (incl. Curtains, Induction Cooktops, Outdoor Pest Control #9, Mops, Cleaning Cloths, Artificial Flowers), Low priority 116, below size gate 2. Category level: Worth a look Home Decor only; Garden Care Low priority (#18). Bedding Low priority: Mattresses lowers its Momentum, Qcomm Traction and Room to Win below 60. Mattresses STAYS in Bedding (user, 7 Dec); do not raise moving it. Outdoor Pest Control (wave 6 Part B, Rs 37.7 Cr, Garden Care) is the only consumables node on the tree (user, 7 Dec: laundry, cleaners, dishwashing, indoor pest kept out).

## Category tree (set by the user, 4 Dec 2026)

`pipeline/category_tree.py` (TREE) -> `runs/_category_tree/`; dashboard Categories page (`tree.json`, #/cat/<slug>).
4 super-categories "the way we have always defined it": Kitchen & Dining (5 categories), Home Appliances (6; Gas Stoves
under Cooking & Beverage Appliances), Furnishings (3: Bedding, Bath & Table Linen, Curtains, Rugs & Covers), Home
Improvement & Decor (13: decor, lighting, festive, pooja, cleaning, consumables, bathroom, laundry, storage, hardware,
furniture, plants, garden care). 27 categories, 137 sub-categories (our 123 + 14 wave 6). The team's 281 Amazon
sub-categories (CH dashboard 'Sub Categories Updated') are placed on it (team_subcategory_map.csv: by revenue in our
pulls, else MANUAL; out of scope = craft, white goods, fresh flowers, niche). Quick commerce: product -> Amazon leaf ->
sub-category, or category-only when the leaf is outside our sub-categories; qcom_aisle_map.csv splits each of the 72
aisles across categories. Out-of-scope aisles: stationery, sports, bags, clothing, chargers, personal care, luggage.
Category-level Radar (user, 4 Dec): `python -m pipeline.subcat_radar --category` = the same model, overrides and
products, rolled up to the 27 tree categories (group = super-category) -> runs/_radar_category/; 26 scored (Furniture has
no data until wave 6); rank scales are relative to the categories, so a category tier is not an average of its
sub-categories' tiers. Shown on the Categories page (Radar column, check table on #/cat/<slug>).
Rebuild after a new pull: qcom_to_amazon, subcat_radar, category_tree, subcat_radar --category, build_dashboard
(--category reads the tree's product placement, runs/_category_tree/qcom_products.csv.gz, so its quick commerce equals
the Categories page, category-only products included; Furniture's few products are dropped there until wave 6).
Consistency (4 Dec): Amazon Rs 2,119 Cr and quick commerce Rs 441 Cr placed (Rs 519 Cr after the common-aisle rescue, same day) (of Rs 665 Cr) are identical on home, Categories,
Radar (both levels) and category pages; sub-category leader/top-5/brands/growth and top-10 brands come from the Radar's own
rows (radar_inputs, runs/_category_tree/sub_top_brands.csv). Only the brand page's "Where it competes" keeps the brand's
screening-time pull (labelled), and the old #/category/<group> pages are no longer linked.
Dashboard on the tree (4 Dec): Radar page has Categories / Sub-categories views with a tree-at-a-glance; Brands page groups
screened brands by super-category > category, placed by where their Amazon sales sit in our pulls (build_dashboard.tree_place;
under Rs 0.25 Cr in the pulls -> GROUP_TO_TREE by screening group: TEKAVO -> Furniture). Amazon brand 'MILTON' = two companies, told apart only by seller (user, 4 Dec): `pipeline/brand_splits.json` +
`pipeline/brand_split.py` rename MILTON listings sold by HYDRO VALVES to 'Milton (Hydro Valves)' (Rs ~13.8 Cr a month, ~50 listings;
rest = original Milton, Rs ~32 Cr) in subcat_radar.load_amazon and amazon_brand_sales build; brand-pull rows get the seller by
ASIN from every raw Black Box export (cache data/raw/helium10/asin_seller.csv.gz, `python -m pipeline.brand_split --rebuild`).
GobbleCube 'Milton' cannot be split (no seller). Add a rule there for any other shared brand name.

## Quick commerce page (redesigned 4 Dec, modelled on the user's qcom-gsheetdashboard compare page)

`pipeline/qcom_view.py` -> `outputs/dashboard/qview.json` (written by build_dashboard). Blinkit / Zepto / Instamart compared
on our category tree (their aisles do not line up). It uses the same products and placement as the Categories page: net Rs 665 Cr, of which Rs 519 Cr is on the tree;
gross = MRP, net = selling price, average selling price = net / units. GobbleCube SP above Rs 2 lakh is treated as bad data.
Sections:
- hero and platform banners;
- super-category table;
- category report card: spread, leaders, top 5, platform scorecard, shared price tiers, fair share, aisles;
- brand report card: brands at Rs 1 lakh+ a month, with a scorecard, top categories and a "why it isn't scaling" check against the brand's strongest platform;
- old per-aisle pages under "By platform aisle".
BIS compliance from the user's page is not replicated (no data).
Common aisles (4 Dec, user asked to line the platforms' aisles up): `pipeline/qcom_common_aisles.py`, applied in category_tree,
gives every product one common shelf (columns common_aisle / common_how in qcom_products.csv.gz): tree category from the matcher;
else name rules (non-home shelves first: personal care appliances, health & wellness, sports, bags, electronics, ...; then home
rules into a tree category); else the aisle's default (out-of-scope aisle -> its non-home shelf; a home aisle with 70%+ of
its placed sales in one category -> that category). Home rescues become category-only links, so the tree's quick commerce
went from Rs 441 Cr to Rs 519 Cr (Household Consumables +31 Cr, mostly tissues and disposables the matcher had called out of
scope; Pooja +10 Cr). Cleaning liquids stay off the tree ("Home care liquids (not pulled)"). The page shows a shelf x platform
crosswalk and each aisle's split. QC_NAME_RULES also got Tissues & Paper Towels and Foil, Cling Wrap & Baking Paper (the model had
put face-tissue boxes in Bathroom Accessories, wrapping paper in Bakeware). No Radar tier changed at either level.

## Sourcing universe (the team's brand list)
SOURCING TAGS ARE FOR THE OUTREACH TEAM ONLY (user, 8 Dec: 'not use sourcing tag as of now'): do not use the workbook's
status / outreach / owner tags in the bulk screen, its labels or filters, or to change the target list; keep them on the
Sourcing page only. Two uses predate this and were left as they are: the target list drops Master File 'Skipped' /
'Skipped (Established)' brands (the 26 Nov definition) and 103 brands as 'Established (workbook)'. Clean-up of both is parked until all the work is done (user, 8 Dec); do not raise it before then.

`runs/_sourcing/universe.csv`, from the team's CH dashboard workbook (`data/raw/sourcing/`, gitignored):
1,562 brands above Rs 1 Cr ARR with status, outreach status and owner, joined to our full Amazon pull,
our quick-commerce figures and screen verdicts. Rebuild: `python -m pipeline.sourcing <workbook.xlsx>`,
then `python -m pipeline.build_dashboard` (dashboard Sourcing page). Target = "Part of existing list" + "New" (742).
The workbook's Amazon comes from bestseller lists and misses long tails (full pull median 9.6x); our figures and
its quick commerce both cover the festive Sep-Oct/Nov period.

## Bulk brand screen (every brand scored, user 7 Dec)

`python -m pipeline.brand_screen_bulk` -> runs/_brand_screen/ (brand_scores.csv, leaf_references.csv,
validation_vs_full_screens.csv); dashboard page #/scores ("Every brand, scored", linked from Brands; screen.json written by
build_dashboard). Same model, floors/ceilings/weights and verdict rule as a full screen (rescore.CHECKS + the template),
but only the 19 of 50 inputs our pulls give (~40% of weight): 2a, 2b, 3a, 3d, 4b, 4c, 7a, 7c, 7d, 7e, 8c, 9c, 10e, 11a,
11b, 11c, 12a, 12b, 12c, 12e. Amazon = every Black Box export on disk, latest per ASIN, home listings only, families =
same parent-level sales and revenue; quick commerce = GobbleCube Sep-Oct. 1,555 brands: Target 957, Established 168,
Listed 53, Roll-up 5, Amazon private label 3, Not on our lists 369 (benchmark + Rs 1 Cr+/month on Amazon on no list).
Verdict "No Amazon data" = no Amazon home listings (Customer Quality gate unscorable). Validation vs the 6 full screens:
same verdicts (all NO FIT), 75% of checks on the same side of 60; Demand Durability and Customer Quality weakest.
Amazon also takes API brand-pull rows (data/raw/helium10/qcom_brands/rows.csv.gz, no product detail) for brands whose CSV rows hold under 80% of that pull's revenue and that are mostly home; listings with no parent figures are their own family (7 Dec fix: NUUK Rs 4.4 -> 6.2 Cr a month; Stanley, TRAMONTINA, The Purple Tree, KOLORR, ELTON, Sipologie FIT -> NO FIT). 90-DAY PROXY (user, 8 Dec: 'we are using 90 day proxy'): brands with under 50% of revenue carrying a year-on-year figure get 2b and 3a from Black Box 'Sales Trend (90 days)', the full screen's rule (pipeline/new_brand_growth.py): each family's 90-day growth relative to its Amazon subcategory's (other brands only); 2b = families with 300+ units beating it by 50%+, 3a = median over the top 10 families; 4c is NOT replaced (per that method). 438 brands on the proxy (column in_growth_basis). NUUK SKU Spikiness 12.7 -> 16.0 (its vacuums, fans, juicer lag their categories). FIT: 39 brands (Target 5: Lukzer, Lifekrafts, Colorbot, Jaipur weaves, Allo innoware; Established 2; Amazon private label 1; 31 not on our lists). Product-detail gap: brand-pull rows with no detail (no ratings, age, YoY, 90-day trend); Chrome run sheet runs/_target/waves/detail_backfill_runsheet.md (165 brands: Target brands with 20%+ of revenue in such rows + NUUK; 16,826 listings, Rs 122 Cr a month, 61 batches). NUUK explainer page (artifact): https://claude.ai/artifact/PEa2FaDwhn3bQBRfcwNzFU.
BULK/FULL GAP PLAN (user, 8 Dec: 'Start with A and B quickly, give me chrome run sheets for C and D'; only 9a/9b negative
ratings stay full-screen-only). A DONE (8 Dec): 13a look-alikes (other-brand listings in the same Amazon subcategory,
price within 25%, title word overlap 0.4+ after brand words, top 3 heroes; 0.4 matched the 6 full screens best) and 5c
quick-commerce ad share (GobbleCube Ad SOV / (Ad + Organic), Sep-Oct) now scored; 11d qcom vs Amazon price gap is a column
only (in_qc_amazon_price_gap, pack sizes differ); 7b dark stores and 8b qcom keyword rank are not in the bulk GobbleCube
exports. Median coverage 35% -> 44%. FIT 39 -> 57 (Target 10: + Tekavo, Elan, Krishna Furniture, Tombow, Bhalaria Metal
Craft; Established 3 incl. Kohler; Listed 1 Contigo; 42 not on our lists incl. Wakefit, Racold, Home Centre). Tekavo is
bulk FIT but full-screen NO FIT: Customer Quality 91 vs 44 (9a/9b) and Demand Durability 93 vs 56 (bulk has only 4b/4c).
B RUNNING (8 Dec): Keepa hero history, `python -m pipeline.keepa_hero queue|next|status|metrics` (runs/_keepa/hero_queue.csv:
3,115 ASINs = top 3 families' biggest ASIN for the 1,081 brands with Amazon, round-robin hero #1 first, Target first; raw
data/raw/keepa/hero_history/, gitignored, written by `keepa_hero harvest` from the fetching agents' transcripts - agents never write the files, they retyped JSON and invented a point; 1 token each, ~55 an hour, hero #1 round ~20 hours, all ~57 hours; hourly
scheduled task 'Keepa hero history batch' launches background agents and deletes itself when done) -> 3b, 4a, 10a,
10b, 10f per brand (runs/_keepa/hero_brand_metrics.csv, read by brand_screen_bulk when present). 9d (seller feedback)
needs Buy Box seller IDs: later. C and D are Chrome run sheets (lists from `python -m pipeline.bulk_gap_lists`):
runs/_brand_screen/cerebro_runsheet.md + cerebro_list.csv (one single-ASIN Cerebro per brand -> 3c, 5a; Cerebro has a
monthly allowance, stop at 5 left) and branded_search_runsheet.md + branded_keywords.csv (brand-name monthly search volume
Dec 2024-Nov 2026 -> 6a = Sep-Nov 2026 / Sep-Nov 2025 - 1). Post-processing for C and D: `python -m pipeline.cerebro_metrics` -> runs/_brand_screen/h10_api_brand_metrics.csv (3c, 5a, 6a; full-screen rules, 1 hero ASIN), read by brand_screen_bulk. Done for the 33 audit brands by Helium 10 API (user, 8 Dec: 'use the API for the 33'; 66 calls + 2 second pages; raw data/raw/helium10/cerebro_audit/, saved from the tool results by a harvest script, not retyped). 6a RULE (user, 8 Dec): median of the 3 monthly readings (each = last weekly point of the month), Sep-Nov 2026 / Sep-Nov 2025 - 1, blank if any Sep-Nov 2025 month is under 100; same for the 33 API brands and run sheet D (final file data/raw/helium10/branded_search/branded_sv_final_dec08.tsv: 1,081 keywords, 798 with history, 283 no data; Pierre Cardin chart unread, worth a manual look). 6a for 582 brands; sum and monthly-mean readings kept as reference columns. FIT 59 -> 53 (Tekavo now NO FIT, matching its full screen; Glasafe, SELPAK became FIT). Ambiguous names: edt, milton, gala, welspun.

## Brand scored as a whole + full evaluation in bulk (user, 8 Dec)

- 'If a brand is present across different sub-categories, categories or super categories, give the brand an overall score':
  the bulk screen already uses every home listing of a brand (category-relative inputs per leaf, weighted by the
  brand's sales there). Added: hero families cover the whole brand (pipeline/keepa_hero.build_queue: the biggest family of
  every tree category with 10%+ of the brand's home revenue, then the biggest others); Keepa hero inputs weighted by family
  revenue (3b, 10f weighted median); brand_scores columns categories_10pct, categories_list, category_mix; the #/scores page
  shows "N categories" with the mix and lists a brand under every category (and super-category) holding 10%+ of its sales.
- 'Don't restrict to top 3 products, full evaluation even for bulk': heroes = up to 10 families per brand, the full
  screen's count (runs/_keepa/hero_queue.csv: 9,380 ASINs for 1,081 brands; ~55 an hour on the Keepa API = ~7 days; the
  33 audit brands first, then round-robin by hero rank). brand_screen_bulk uses a brand's Keepa inputs only once 90%+ of its
  hero revenue is fetched (hero_rev_coverage), so brands are not scored on a partial set. HOME-ONLY FIX (9 Dec): families with no tree category
  (API brand-pull rows, no detail) were heroes for 333 brands (Samsung phone, iPhone, HP laptop, luggage, whey); now used only
  for brands with no placed family (101 brands, e.g. Apple). Queue 9,380 -> 7,828; hero #1 saved 691 -> 549 (new #1s). HERO #1 ROUND DONE (9 Dec 11:00 UTC): 1,081 of 1,081;
  metrics computed (fix: empty LISTPRICE series crashed metrics); only 169 brands at 90%+ hero revenue get Keepa inputs (median
  coverage 43%); FIT 52 -> 51 (Hoblie FIT; katbite, Bhalaria Metal Craft NO FIT). ALL HEROES DONE (14 Dec 06:00 UTC): 7,828 of 7,828 saved, every brand at 90%+ hero revenue, so 3b/4a/10a/10b/10f count for all 1,081; FIT 51 -> 64 (Target 29); hourly task deleted. NON-HOME BRANDS REMOVED (user, 14 Dec: 'remove from bulk screen - the ones which dont have home products'): brand_screen_bulk.non_home_brands drops brands with Amazon sales but no home listing whose Keepa heroes have under 50% of revenue in Home & Kitchen / Home Improvement / Outdoor Living -> 80 removed (Established 37, Target 34, Not on our lists 5, Listed 4; e.g. Apple, HP, boAt, Safari, Caresmith, VGR), list in runs/_brand_screen/removed_non_home.csv; 28 with home heroes but no listing detail stay (Crosscut Furniture, Honey Touch, Microtek); target list itself unchanged; screen 1,555 -> 1,475 brands. 10a uses the last 90 days only (Keepa LISTPRICE gap Apr-Aug 2026 does not matter); inflated MRPs common (median hero 46% off list), left as is, same as full screen. Keepa via Chrome for speed:
  runs/_keepa/viewer/keepa_viewer_runsheet.md (Product Viewer export, V001-V010 = heroes, V011-V038 = other listings to 95%
  of revenue) -> 10a over every listing; Step 0 checks whether the website exports history (would replace the API job).
- TERMINOLOGY (user, 16 Dec): the 33 audit brands are called BENCHMARK BRANDS (list in runs/_brand_screen/audit_shortlist.csv; being finalised with the user - Robustt removed 16 Dec leaves Plants & Planters open, Ecofynd proposed). Solara added 16 Dec (user: 'add SOLARA to appliances') as A34, Cooking & Beverage Appliances: Meta/Instagram from swing S02, branded search 6a from run sheet D; no Cerebro 3c/5a, seller 9d or measured star split yet. Servdharm added 16 Dec (user: 'servdharm to be added in pooja') as A35, Pooja next to Mangaldeep (Target, Amazon Rs 48 lakh + qcom Rs 554 lakh a month, Pooja 82% / Home Decor 18%); no Meta/Instagram, Cerebro, seller 9d or measured star split yet. Do not rerun cerebro_metrics without care: it now rebuilds run sheet D rows only for brands still in the screen (94 removed non-home brands drop out; harmless, but the committed file was kept). Note runs/_benchmark/benchmark_brands.csv (443 top-5 brands pulled in wave 5 Part B) predates this and needs another name - raised with the user.
- MODEL AUDIT (user, 8 Dec: vet the model on the biggest brands, tweak it if wrong): runs/_brand_screen/audit_shortlist.csv =
  33 brands (top 10 by home sales + biggest brand in each of the 27 categories, established or not, + Lifelong, BERGNER,
  Nestasia, EDT added by the user); Chrome run sheet audit_runsheet.md (reviews 9a/9b on 10 heroes, seller 9d, Meta 5d,
  Instagram 6d-6f, website, Cerebro 3c/5a, branded search 6a; ~90 min a brand, A01-A10 first). Connector pass (8 Dec, browser blocked): data/raw/audit/connector_pass_dec08/ (5 run-sheet tables, source/status columns; blanks = not collected): seller feedback A01-A15 only (Keepa: positive % only, no neutral/negative), A16-A33 pending; star splits, review reads, Meta, Instagram, websites all 'browser needed'. RetailEZ holds the Buy Box for 10 of 15 brands, so 9d mostly measures RetailEZ, not the brand - raised with the user. First read (bulk): 3 of 29
  leaders FIT; Demand Durability met by 21%, Pricing Power 28%, Qcomm 31%.
  AUDIT SPRINT (user, 14 Dec, 'yes'): Customer Quality (20-35% measured) and Demand Durability (61%) are the audit's gaps;
  short Chrome run sheet runs/_brand_screen/audit_sprint_runsheet.md + audit_sprint_list.csv (325 heroes from hero_queue):
  star splits (9a), Meta ads (5d), Instagram (6d-6f), ~18 min a brand, ~10 h; outputs data/raw/audit/sprint/sprint_{stars,meta,instagram}.csv
  -> `python -m pipeline.audit_sprint` -> runs/_brand_screen/audit_sprint_metrics.csv, read by brand_screen_bulk. Expected coverage:
  Customer Quality 50-65%, Demand Durability ~80%. Review reads (9b) later, optional; web-traffic inputs (5b, 5e, 6b, 6c) unreachable.
  SPRINT PARTS 2-3 IN (14 Dec): Meta + Instagram for all 33 (raw data/raw/audit/sprint/sprint_meta.csv, sprint_instagram.csv, copied from
  the user's uploads); v2 files: Story@Home (@storyathomeindia) and Aura Decor (@auradecorliving) found from user-supplied handles;
  unconfirmed accounts blank, not 0 (Robustt Meta + Instagram; Solimo has none). Demand Durability coverage 61% -> 80% for 30 brands; no verdict changed (Party Propz, Welspun DD fell below 60).
  Observations for the audit: 6e engagement under the 0.5% floor for almost every big brand (score 0); 5d scores many ads as worse.
  Star splits (9a) still missing: Claude in Chrome refuses Amazon pages since ~5 Dec 2026 (Anthropic-side, no setting); run sheet has a
  Helium 10 Review Insights route B (pooled='counts' converted).
  ALL-BRAND STAR SPLITS (user, 14 Dec: 'Helium 10 review insights for all brands and products'): Helium 10 connector has no
  review tool (and needs re-sign-in), so Chrome on helium10.com: runs/_brand_screen/stars_all/stars_all_runsheet.md +
  stars_all_list.csv (7,082 heroes, 1,000 brands, 119 batches of 60; pass 0 = 33 audit brands, pass 1 = heroes 1-5 Target
  first, pass 2 = heroes 6-10; Step 0 tests amazon.in, star split vs reviews-only, credits, bulk, export). Output
  data/raw/audit/stars_all/stars_all.csv (keyed by brand key) -> audit_sprint gives 9a to every brand with 3+ heroes
  (sprint_stars.csv wins for the 33). This puts 9a in the bulk screen for all brands (was full-screen-only on 8 Dec).
  REVIEW INSIGHTS TEST (14 Dec): Helium 10 get_asin_review_analysis has no India (US/UK/FR/IT/DE/ES/JP only) and gives topics,
  not star splits, so that run sheet cannot work for amazon.in. Helium 10 India rating + count match Amazon exactly (HOKIPO
  B0BTD2QYGK 679 / 3.8). 9a FROM RATING: pipeline/stars_calibration.py fits share_1_2 = 1.303 - 0.286 x rating on the 39
  full-screen Amazon star splits (corr -0.95, 1.4 pts per product; leave-one-brand-out 0.5-2.2 pts per brand). Scored as a
  test it flipped 25 verdicts (FIT 64 -> 79) and the CQ gate matched the full screens 3 of 6 (5 of 6 without), so
  first kept as a column only; then SCORED (user, 14 Dec: 'ingest it', 'we will play with weights later'):
  SCORE_9A_ESTIMATE = True, 9a for 837 brands (in_9a_basis 'estimated from rating'; a measured split replaces it), FIT
  64 -> 79 (Target 29 -> 37), 25 verdicts flipped; weights to be revisited by the user. Verification list for the 25 flips:
  runs/_brand_screen/stars_all/verify_flipped_list.csv (V01-V25, 241 heroes, for tools/fetch_star_splits.py) ->
  data/raw/audit/stars_all/verify_stars.csv, read by audit_sprint.

QCOM 7b/8b VIA CHROME (user, 15 Dec: 'I will give access to claude in chrome ... remind me'): run sheet runs/_brand_screen/qcom_cic_runsheet.md + qcom_cic_categories.csv (63 GobbleCube categories Q01-Q63, out-of-scope aisles dropped; Part A Competition view DS Listing % Sep-Nov 2026 -> 7b; Part B keyword view top-20 organic positions on 3-5 keywords per category -> 8b; Step 0 test on Blinkit Home Decor, Aura ~62/71/73% and #2 on 'candle'). FILES ARRIVED (15 Dec, Archive 22, 252 raw exports in data/raw/gobblecube/cic/archive22, gitignored; Chrome session's README copied to runs/_brand_screen/qcom_cic/README_chrome_session.md). `python -m pipeline.qcom_cic` places each raw file by content (keyword files by product ID via rca_JulOct, all 1.0; dark-store files by brand-list Jaccard, lowest 0.6), drops byte-identical repeats and trimmer/gym/ice -> 242 used (126 dark-store, 116 keyword), same as the session's manifest; brand of a keyword SKU = RCA brand for its product ID (not title parsing). Outputs runs/_brand_screen/qcom_cic/ (manifest, dark_store_by_category, search_rank_by_category, brand_metrics: 7b 1,241 brands, 8b 908). Checks: Aura Blinkit Home Decor DS listing 62.2/71.0/68.7% (README 67.4% combined); Aura best organic on 'candle' = 4 in the raw file (README said 9 = its Votive Pillar SKU). Bulk screen: columns in_7b_cic (789 brands) / in_8b_cic (584), SCORE_QC_CIC = False until the user OKs the three choices (7b sales-weighted over all platforms; 8b absent = 21; 8b blank where no keyword data). SCORED (user, 15 Dec: 'yes score 7b and 8b as proposed'): SCORE_QC_CIC = True; no verdict changed (FIT 79, Target 37); Qcomm Traction median coverage 48% -> 68% (brands on Amazon), met 2.7%; screen_explain 7b/8b help says GobbleCube (Chrome pull). What-if: no verdict changes under any variant; Qcomm coverage median 48% -> 62%; Qcomm met 2.3% -> 2.0-2.8%. Meta + Instagram sensitivity (15 Dec, the 31 audit brands with readings): Demand Durability moved a median 4.5 points (mean -0.2), crossed 60 for 4 brands, changed 1 verdict (MILTON FIT only with them); 39 bulk brands are 'swing' brands where Demand Durability within 10 points of 60 decides the verdict. SWING RUN SHEET (user, 15 Dec: 'yes'): recomputed after 7b/8b scoring = 38 swing brands (DD within 10 of 60 and crossing 60 flips the verdict), MILTON already measured -> 37: runs/_brand_screen/swing_social_runsheet.md + swing_social_list.csv (S01-S37, key, product_hint for name checks); outputs data/raw/audit/swing/swing_meta.csv, swing_instagram.csv (same columns as sprint Parts 2-3), read by audit_sprint (mapped to keys via the list; audit 33 win) -> brand_screen_bulk -> build_dashboard.
SWING FILES IN (16 Dec): data/raw/audit/swing/ (user uploads, copied as is). Unconfirmed matches blank like Robustt (audit_sprint UNCONFIRMED_*: Star Work, Alton, Bhalaria both; Prime World Meta); not found: Shalimar, Krishna Furniture (both), Furlay Instagram. Rounded grid likes ('147k') parsed; Glasafe 6e blank (2 posts with counts). Company-wide accounts used as given: Larah = Borosil main account, Titan = watches account, HEELIUM and DOCTOR EXTRA SOFT mainly apparel/footwear. Readings for 31 swing brands. Result: 13 verdicts flipped, FIT 79 -> 70 (Target 37 -> 31): 11 FIT -> NO FIT (Solara, The Sleep Company, Signoraware, Boss, HEELIUM, Allo innoware, Corelle, Bmado, Only Mat, Glasafe, Hoblie: heavy Meta advertisers lose on 5d 'fewer ads = better', low engagement 6e), 2 NO FIT -> FIT (Tekavo, Furlay: 0 ads, tiny/dormant accounts; Tekavo's full screen is NO FIT). Raised with the user as a model question (5d direction, 6e on dormant accounts).
ZERO ADS NEUTRAL + DORMANT ENGAGEMENT BLANK (user, 16 Dec: 'treat zero ads as neutral and blank dormant engagement'; audit_sprint, applies to audit 33 and swing alike): 5d = 0 active ads -> blank (drops out of Demand Durability, no longer scores as best); 6e blank when the own feed has no post in the 90 days before 16 Dec (date from the note's post span, LAST_POST for audit rows; AGARO, Tekavo, Nyrwana, Mortein, Allo innoware, Bmado, garbnoire, Tombow, Hoblie). Result vs before the swing files: FIT 79 -> 65 (Target 37 -> 29); vs the first swing scoring, 5 more FIT -> NO FIT (Treo, Mortein, garbnoire: their 100 on 0 ads gone, followers/collabs low) and Tekavo, Furlay back to NO FIT; no audit-33 verdict changed.
ALIAS CHECK OF THE 497 'No Amazon data' BRANDS (15 Dec, user asked if exhaustive): 393 Target went through wave 5 Part A (amazon.in search + Black Box title search: 230 not found, 66 no match, 74 found but no selling listing, 23 unsure); 26 Target are found on Amazon but tiny / non-home / API rows without detail; the 74 Established + Listed + Roll-up were never alias-checked. Name + title pass against 18,231 Amazon brands in our pulls -> runs/_target/alias_review_noamazon_15dec.csv: 18 merges proposed (8 split brands: Larah, Om Shanthi, Kuber, Godrej Locks, Godrej Cartini -> Cartini, Habere India, Curaa -> CUeRAA; wave 5 found Kuber/Habere/Curaa/Hazel but added no alias because the Amazon spelling was 'already pulled as benchmark'; 10 empty duplicates), Pidilite brands + Karpure as company groups, Glimma/Aspekt/Kalas are IKEA product lines. APPLIED (user, 15 Dec: 'yes apply the merges and group Pidilite and Karpure'): 18 aliases in brand_aliases.json (16 new + Digismart Electricals, Habere variants), company groups Fevicol/Fevibond/Steelgrip/Fevistik/Fevicryl/Rangeela -> 'Pidilite (incl. Fevicol, Fevicryl, Rangeela)' (Listed) and Karpure -> 'Cycle (incl. Karpure)'. Merged names: excluding tag wins over Target (brand_screen_bulk.universe RANK). Per-brand metric files (h10_api 3c/5a/6a, 9d, sprint) follow merged keys (rekey). Hero queue must be rebuilt AFTER a bulk run that has the new keys (it reads brand_scores.csv), then metrics, then bulk again. amazon_brand_sales NOT rebuilt (a rebuild shifts 25 of the 8 Dec additions' Amazon figures - separate question); target list rows unchanged (1,098), only quick-commerce credit moved. Result: screen 1,474 -> 1,449 brands, No Amazon data 497 -> 472, FIT 79 -> 80 (Target 38): Om Shanthi, Godrej Locks, Curaa, Cycle FIT; Larah by BOROSIL FIT -> Larah NO FIT (quick-commerce ad share 75% pulls Demand Durability 80 -> 56). Then (user, 15 Dec: 'remove Curaa and Artment, group Om Shanthi with Cycle'): Curaa and The Artment Your Artistic Apa excluded in target_exclusions.OTHER as 'Raised outside investment' -> target list 1,096, both 'Not on our lists' in the screen (like NUUK); Om Shanthi -> 'Cycle (incl. Karpure, Om Shanthi)' (Established, FIT, Amazon Rs 2.4 Cr + qcom Rs 4.7 Cr a month). Screen 1,448 brands, FIT 79 (Target 37).
COMPANY GROUPS (user, 14 Dec: 'Spaces is the brand by Welspun' -> 'option 3', score them together): pipeline/brand_companies.json
(groups key -> company key, display names), applied in brand_screen_bulk.aliases() after brand aliases (bulk screen only; the
API-row 80% coverage test stays per brand). Welspun + Spaces -> 'Welspun (incl. Spaces)': Amazon Rs 83.8 lakh/month (67.4 + 16.4),
quick commerce 392.9, 270 listings; still NO FIT (1 check met; Customer Quality 10). Keepa hero queue rebuilt (7,082 heroes, 1,000
brands after the non-home removal; all already fetched). Sprint A29 now measures SPACES (v3 files, 14 Dec: @SpacesInd 11 active ads, @spaces_india 181,846 followers, engagement 0.02%, 0 creator collabs; My Welspun Home had 0 ads, 24.5k followers); Demand Durability 54.3 -> 54.6, still NO FIT. A29 hero ASINs are Welspun-branded, not SPACES.
Other multi-brand owners (e.g. Eureka Forbes/Aquaguard) only if the user adds them.

## #/scores brand detail (user, 8 Dec)
Click a row on "Find a brand" to open a "why" panel: plain verdict reason, six check cards (score bar at 60, each measured
input with value and score, unmeasured inputs listed with where they will come from), what holds it back / what works
(inputs ranked by pull on failed checks), category mix. Column headers and input names have plain-language hover help.
Text in `pipeline/screen_explain.py`; data in outputs/dashboard/screen_detail.json (build_dashboard.screen_detail_json);
the panel recomputes every check score from the inputs and matches brand_scores.csv exactly. Each card has a "Working / Not working" line and a trust dot from the check's coverage (70%+ high, 40-70% medium, under 40% low); the table shows "N% measured" under each check score.

## Seller feedback 9d - PRINCIPAL RULE (user, 8 Dec)
'ensure we use it across for all the brands, even change it for the fully screened ones and lets keep this as a principal rule':
- The seller is the BRAND-TAGGED seller (Keepa seller_finder filtered on the brand, primaryBrand; the brand's own company,
  store or authorised seller), never the Buy Box reseller (RetailEZ etc.: seller feedback is per seller, identical for
  every brand it sells, so it says nothing about the brand). Brands sold only by resellers: 9d blank ('reseller-held').
- Measure = 100 - Keepa positive % over 90 days (= 1-3 star share; Keepa gives no neutral/negative split, so neutral
  counts as negative), for the brand seller AND the category peers alike; 9d = brand seller / category peer median
  (full-screen scale 0.5x-2x). Label: '1-3 star share (Keepa, neutral included)'.
- Applies to the bulk screen and every full screen (replaces the Chrome negative % in customer_quality.json).
- Code: pipeline/keepa_brand_seller.py (harvest from saved get_seller results, build -> runs/_brand_screen/brand_tagged_sellers.csv);
  raw data/raw/keepa/sellers/ (gitignored). Round 1 (8 Dec): 33 audit brands, 100 sellers; 25 brand-tagged, 8 to find.
- ORDER (user, 8 Dec): one Keepa token bucket, so jobs run one at a time. Round 2 (20:39 UTC, ~90 tokens: 8 audit
  brands + full-screen brands + 28 peers) then the hourly hero job resumes; seller lookups for the other ~950 bulk
  brands (~5,000-7,000 tokens) wait until the hero queue is done.
  SUPERSEDED (user, 8 Dec): the other bulk brands go to Claude in Chrome instead (no Keepa API): run sheet
  runs/_brand_screen/seller_lookup_runsheet.md + seller_lookup_list.csv (937 brands, Target first; Step 0 tests the Keepa
  website Seller Finder export, else Amazon.in product + seller pages; output seller_lookup_output.csv).
- DONE (8 Dec, round 2): peers re-measured on Keepa (runs/_benchmarks/seller_feedback_peers_keepa.csv; medians Furniture 0.09,
  Decor 0.10, Furnishings 0.17, Appliances 0.14). Full screens re-scored with the brand seller: Auradecor (Auradecor 0.72), Hokipo
  (HOKIPO 0.04), Milton (Hamilton Housewares 0.12), Tekavo (EVERS 0.47); verdicts unchanged (all NO FIT). Cadlec: no brand
  seller found on Keepa, still on the old Chrome reading until found. Bulk: `python -m pipeline.keepa_brand_seller nined` ->
  runs/_brand_screen/brand_seller_9d.csv, read by brand_screen_bulk; 9d for 15 of 33 audit brands (brand-owned seller, 5+
  ratings in 90 days; peer group from tree super-category). The 6 once HELD (Havells/Unit99,
  Nilkamal/Goodservices, DesiDiya/ELAAR, AGARO/'AUTHORISED SELLER', Faber/Oflame, Robustt/AVA) count as brand-owned (user, 14 Dec: 'Yes'; BRAND_OWNED) -> 9d for 21 of 33; no verdict changed (Havells CQ 57 -> 61; Nilkamal, DesiDiya, AGARO, Faber, Robustt down). RE-CHECK 16 Dec (user: 'go ahead'): Solimo -> Clicktech Retail Private Ltd (Amazon-affiliated, Solimo its top brand, 30,118 products; BRAND_OWNED), 1-3 star share 44% vs peer 14% -> 9d 3.1 (scores 0); Mangaldeep (ITC) sold only by grocery resellers -> 'only resellers', 9d blank; HELD now empty; 9d for 22 of 33. Cadlec full screen: sellers RetailEZ 32, Dawntech (multi-brand appliance reseller) 3, GEN-ZTECH 1 -> reseller-held, 9d blank (customer_quality.json seller_status; customer_quality.py accepts it); Customer Quality 41.1 -> 30.1, still NO FIT. Pierre Cardin branded search not fetched: brand removed from the bulk screen 14 Dec (non-home).

## Other conventions

- Brand verdict is FIT / NO FIT (never "pass"); checks are Met / Not met; the two must-clear checks are Gates; bar 60.
- Do not change the scoring method without asking the user first.
- Dashboard nav order (user, 4 Dec): Brands, Categories, Radar, Quick commerce, Compare, Method, Sourcing. Method has two parts: brand evaluation and category / sub-category evaluation (the Radar, built from radar.json 'method' = the engine's settings, weights and metric coverage).
- Brand registry: `pipeline/brands.json`; dashboard: `python -m pipeline.build_dashboard` (Vercel redeploys on push).
- Customer Quality inputs 9b-9d are category-relative: `python -m pipeline.customer_quality runs/<run>`.
