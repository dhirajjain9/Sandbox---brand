# Subcategory Radar: our 112 Amazon sub-categories

Model: `data/raw/models/Subcategory_Radar_Sandbox.xlsx` (settings, scales, floors, ceilings, weights, thresholds and must-clear read from it at run time). Size gate Rs 50 lakh a month; tiers Priority 5/6, Worth a look 4/6 of scored checks; fewer than 4 scored outputs = Not enough data. Must-clear: none switched on.

## Engine check

- Engine check against the workbook's cached Scores (286 rows, 150 ranked): output-score mismatches 0, tier mismatches 0, rank mismatches 0.
- Vacuums & Floor Care: engine 81.9 / - / 20.0 / 98.5 / 61.3 / 98.0 | Worth a look #1; workbook 81.9 / - / 20.0 / 98.5 / 61.3 / 98.0 | Worth a look #1
- Cleaning Supplies: engine 96.9 / - / 96.2 / 62.0 / 75.0 / 6.0 | Worth a look #2; workbook 96.9 / - / 96.2 / 62.0 / 75.0 / 6.0 | Worth a look #2
- Pots & Pans: engine 77.6 / - / 71.6 / 70.1 / 47.8 / 64.4 | Worth a look #3; workbook 77.6 / - / 71.6 / 70.1 / 47.8 / 64.4 | Worth a look #3
- Gas Stoves: engine 76.5 / - / 71.2 / 60.6 / 53.3 / 65.8 | Worth a look #4; workbook 76.5 / - / 71.2 / 60.6 / 53.3 / 65.8 | Worth a look #4
- Study & Home Office Furniture: engine 86.4 / - / 0.0 / 67.9 / 74.7 / 69.8 | Worth a look #5; workbook 86.4 / - / 0.0 / 67.9 / 74.7 / 69.8 | Worth a look #5
- Safety & Security: engine 77.6 / - / 0.0 / 85.4 / 60.0 / 65.1 | Worth a look #6; workbook 77.6 / - / 0.0 / 85.4 / 60.0 / 65.1 | Worth a look #6
- Air Purifiers: engine 71.1 / - / 20.0 / 93.4 / 55.2 / 96.0 | Low priority #7; workbook 71.1 / - / 20.0 / 93.4 / 55.2 / 96.0 | Low priority #7
- Water Heaters & Geysers: engine 87.9 / - / 20.0 / 79.6 / 44.9 / 91.3 | Low priority #8; workbook 87.9 / - / 20.0 / 79.6 / 44.9 / 91.3 | Low priority #8

- LibreOffice recalculated the filled workbook: vs the Python engine (workbook semantics), tier mismatches 0, rank mismatches 0, output-score mismatches 0 over 123 sub-categories; Summary top 5 = Flasks & Thermos, Candles, Electric Kettles, Bedsheets, Table Linen.

## Tier counts

- Low priority: 108
- Worth a look: 11
- Priority: 3
- Below size gate: 1

## Top 25

| # | Sub-category | Group | Demand | Momentum | Qcomm | Price res. | Room | Economics | Cleared | Tier | Rs Cr/mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Flasks & Thermos | Kitchen Storage & Bottles | 88 | 65 | 65 | 70 | 50 | 65 | 5/6 | Priority | 41.2 |
| 2 | Candles | Home Decor & Gifting | 69 | 75 | 82 | 72 | 64 | 37 | 5/6 | Priority | 14.8 |
| 3 | Electric Kettles | Appliances | 81 | 62 | 67 | 52 | 68 | 60 | 5/6 | Priority | 30.9 |
| 4 | Bedsheets | Home Furnishing | 91 | 66 | 90 | 43 | 93 | 53 | 4/6 | Worth a look | 47.5 |
| 5 | Table Linen | Home Furnishing | 69 | 76 | 63 | 46 | 83 | 52 | 4/6 | Worth a look | 15.9 |
| 6 | Air Fryers | Appliances | 84 | 78 | 52 | 63 | 37 | 63 | 4/6 | Worth a look | 129.9 |
| 7 | Showpieces & Figurines | Home Decor & Gifting | 70 | 48 | 61 | 48 | 73 | 63 | 4/6 | Worth a look | 18.8 |
| 8 | Pillows | Home Furnishing | 76 | 61 | 70 | 26 | 72 | 55 | 4/6 | Worth a look | 25.1 |
| 9 | Air Purifiers | Appliances | 73 | 74 | 33 | 67 | 41 | 66 | 4/6 | Worth a look | 111.9 |
| 10 | Artificial Flowers | Home Decor & Gifting | 67 | 65 | 65 | 39 | 77 | 40 | 4/6 | Worth a look | 14.5 |
| 11 | Induction Cooktops | Appliances | 77 | 63 | 61 | 41 | 35 | 63 | 4/6 | Worth a look | 47.2 |
| 12 | Irons | Appliances | 79 | 29 | 65 | 72 | 34 | 61 | 4/6 | Worth a look | 31.0 |
| 13 | Water Purifiers | Appliances | 79 | 60 | 16 | 75 | 36 | 63 | 4/6 | Worth a look | 130.7 |
| 14 | Kitchen Chimneys | Appliances | 62 | 75 | 0 | 71 | 15 | 64 | 4/6 | Worth a look | 46.1 |
| 15 | Curtains | Home Furnishing | 74 | 83 | 69 | 59 | 59 | 54 | 3/6 | Low priority | 21.6 |
| 16 | Kitchen Storage Containers | Kitchen Storage & Bottles | 94 | 33 | 79 | 42 | 96 | 39 | 3/6 | Low priority | 51.3 |
| 17 | Bakeware | Kitchen & Dining | 84 | 37 | 90 | 50 | 81 | 36 | 3/6 | Low priority | 22.1 |
| 18 | Serveware | Kitchen & Dining | 87 | 35 | 77 | 42 | 86 | 45 | 3/6 | Low priority | 31.8 |
| 19 | Kitchen Tools & Utensils | Kitchen & Dining | 95 | 36 | 79 | 27 | 91 | 42 | 3/6 | Low priority | 54.1 |
| 20 | Mixer Grinders | Appliances | 88 | 32 | 59 | 69 | 58 | 61 | 3/6 | Low priority | 110.7 |
| 21 | Bath Towels | Home Furnishing | 76 | 59 | 92 | 25 | 65 | 42 | 3/6 | Low priority | 18.3 |
| 22 | Mops & Mopping Supplies | Cleaning & Household | 82 | 22 | 84 | 65 | 54 | 49 | 3/6 | Low priority | 25.7 |
| 23 | Mugs | Kitchen & Dining | 62 | 38 | 77 | 59 | 77 | 39 | 3/6 | Low priority | 13.9 |
| 24 | Pooja Lamps, Diyas & Bells | Pooja | 64 | 81 | 23 | 39 | 95 | 46 | 3/6 | Low priority | 14.1 |
| 25 | Clothes Covers & Storage Bags | Storage & Organisation | 63 | 46 | 46 | 74 | 61 | 54 | 3/6 | Low priority | 15.2 |

## Data coverage per metric (sub-categories with a value, of 112; ranked ones in brackets)

| Metric | Name | With value | Note |
|---|---|---|---|
| 1a | Monthly revenue | 123 (122) | Amazon 30 days + quick commerce Sep-Oct monthly average |
| 1b | Monthly units | 123 (122) | Amazon units + quick-commerce est. units (sales / selling price) |
| 1c | Monthly search volume | 0 (0) | no source: blank |
| 2a | Revenue growth, year on year | 123 (122) | listings with non-zero Sales YoY %: revenue / implied last-year revenue - 1 |
| 2b | Revenue growth, last 3 months | 123 (122) | PROXY: Sales Trend (90 days) %, same aggregation |
| 2c | Search trend (12 months) | 0 (0) | no source: blank |
| 2d | Revenue from SKUs under 12 months old | 123 (122) | Listing Age < 12 months |
| 2e | Breakout SKUs | 0 (0) | no source: blank |
| 2f | Top-SKU turnover | 0 (0) | no source: blank |
| 3a | Qcomm platforms selling it | 122 (121) | platforms with mapped sales > 0 |
| 3b | Qcomm share of revenue | 122 (121) |  |
| 3f | Qcomm monthly revenue | 122 (121) |  |
| 3g | Qcomm presence incl. broader aisle | 123 (122) | max(3a, platforms selling the aisle of the mapped products; group aisle when none map) |
| 3c | Qcomm growth | 0 (0) | no source: blank |
| 3d | Restocks per slot per week | 0 (0) | no source: blank |
| 3e | Format fit | 123 (122) | share of SKUs <= 3 kg (no max weight in the workbook; Black Box weight in pounds) |
| 4h | Price paid vs median listing | 123 (122) | Amazon revenue / units / median listing price |
| 4a | Price–sales link | 123 (122) | Spearman, price vs units, top 100 SKUs by revenue |
| 4b | Premium share of revenue | 123 (122) |  |
| 4c | Average price trend | 123 (122) | PROXY: Price Trend (90 days) %, same aggregation; not 3 months vs a year earlier |
| 4d | Average discount vs MRP | 0 (0) | no source: blank |
| 4e | Sale-event lift | 0 (0) | no source: blank |
| 4f | Branded share of revenue | 123 (122) | brand not Generic / blank |
| 4g | Branded search share | 0 (0) | no source: blank |
| 5f | Brands selling | 123 (122) | non-generic brands with sales |
| 5g | Leading brand share | 123 (122) |  |
| 5b | Top-5 brand share | 123 (122) |  |
| 5a | Brands of meaningful size | 123 (122) | brands with 30-day revenue x 12 >= Rs 1 Cr (no Parameters tab in the workbook) |
| 5c | Meaningful brands with a D2C site | 0 (0) | no source: blank |
| 5d | New-brand success | 0 (0) | no source: blank |
| 5e | Price bands with demand | 123 (122) | bands <0.6x, 0.6-1x, 1-1.6x, >1.6x median price with >= 10% of revenue |
| 6a | Average selling price | 123 (122) | (Amazon + qcom revenue) / (Amazon + qcom units) |
| 6b | Damage and defect complaints | 0 (0) | no source: blank |
| 6c | Average package weight | 123 (122) | order-weighted, kg |
| 6d | Ad intensity | 0 (0) | no source: blank |

## Caveats

- **Festive window.** Amazon covers the 30 days to 26 Nov (wave 1) / 2 Dec (waves 2-3), right after Diwali; quick commerce is the Sep-Oct 2026 monthly average. Size and growth carry festive lift, unevenly by sub-category (gifting, decor, lights).
- **Sales floors differ.** Wave 1 exports keep listings selling 5+ a month (20+ for Bakeware, Mugs, Glasses, Bottles, Flasks, Lunch Boxes, Spice; 50+ for Kitchen Tools, Storage Containers); waves 2-3 keep 20+. Brand counts (5f, 5a), price bands and medians are not fully like for like across waves; wave-1 sub-categories at floor 5 show more small brands and listings.
- **Quick-commerce mapping.** Rs 665 Cr a month of quick-commerce sales in the export; 69% is matched to an Amazon leaf (528 leaves) and 59% lands on one of our sub-categories (342 leaves). 122 of 112 sub-categories have mapped quick-commerce sales; for the other 1 the quick-commerce metrics 3a/3b/3f are left blank (3g still uses the group's aisle). The leaf-to-sub-category map takes the sub-category holding most of that leaf's Amazon revenue. Quick-commerce units are estimated as sales / selling price.
- **Blank vs zero.** The workbook's own formulas treat blank platform revenue as 0 (3a = 0 platforms, 3b = 0%, 3f = Rs 0) whenever Amazon revenue exists, so the filled workbook scores those 1 sub-categories with zeros. Scoring them as zeros (workbook behaviour) instead of blank changes the tier of 0 sub-categories.
- **Proxies and growth aggregation.** 2b uses Black Box Sales Trend (90 days) and 4c Price Trend (90 days), not 3-month-vs-3-month history. 2a, 2b and 4c are aggregated as revenue now / implied base revenue - 1, where each listing's base is its revenue / (1 + its %): the growth of the listing set, weighted by revenue. A plain revenue-weighted mean of the listing %s (columns *_wmean_raw in radar_inputs.csv) is dominated by a few listings at +1,000% to +400,000% (pooled listing YoY: median +17%, 99th percentile +4,100%) and gives a median sub-category YoY of +150%; the aggregate gives +16%. 2a covers only listings reporting a non-zero YoY (new listings have none); coverage in 2a_coverage.
- **Not filled (no source yet):** 1c, 2c, 2e, 2f, 3c, 3d, 4d, 4e, 4g, 5c, 5d, 6b, 6d. Their weights drop out of each output's average, so Momentum rests on 2a/2b/2d and Economics on 6a/6c.
- **Brands.** Brand names case-folded; Generic / blank / (no brand) count as unbranded and are excluded from 5f, 5g, 5b, 5a.
- **Revenue check vs runs/_categories/category_market.csv:** 123 sub-categories compared; median difference +0.0%, 123 within 3%, largest Cutlery +1.2%; total Rs 2,119 Cr vs Rs 2,119 Cr.
- Data-quality ASIN exclusions (pipeline/data_quality.json) applied; wave 2 products seen only on 27 Nov are excluded.
