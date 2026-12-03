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

- LibreOffice recalculated the filled workbook: vs the Python engine (workbook semantics), tier mismatches 0, rank mismatches 0, output-score mismatches 0 over 112 sub-categories; Summary top 5 = Candles, Bedsheets, Artificial Flowers, Flasks & Thermos, Table Linen.

## Tier counts

- Low priority: 100
- Worth a look: 11
- Priority: 1

## Top 25

| # | Sub-category | Group | Demand | Momentum | Qcomm | Price res. | Room | Economics | Cleared | Tier | Rs Cr/mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Candles | Home Decor & Gifting | 65 | 75 | 80 | 60 | 63 | 36 | 5/6 | Priority | 14.8 |
| 2 | Bedsheets | Home Furnishing | 90 | 67 | 89 | 35 | 92 | 51 | 4/6 | Worth a look | 47.5 |
| 3 | Artificial Flowers | Home Decor & Gifting | 78 | 66 | 85 | 41 | 76 | 39 | 4/6 | Worth a look | 20.2 |
| 4 | Flasks & Thermos | Kitchen Storage & Bottles | 86 | 66 | 63 | 53 | 50 | 64 | 4/6 | Worth a look | 41.2 |
| 5 | Table Linen | Home Furnishing | 66 | 77 | 61 | 43 | 82 | 51 | 4/6 | Worth a look | 15.9 |
| 6 | Air Fryers | Appliances | 83 | 79 | 51 | 64 | 37 | 63 | 4/6 | Worth a look | 129.9 |
| 7 | Air Purifiers | Appliances | 72 | 75 | 32 | 84 | 42 | 67 | 4/6 | Worth a look | 111.9 |
| 8 | Electric Kettles | Appliances | 79 | 63 | 65 | 35 | 68 | 59 | 4/6 | Worth a look | 30.9 |
| 9 | Pillows | Home Furnishing | 74 | 62 | 69 | 27 | 71 | 54 | 4/6 | Worth a look | 25.1 |
| 10 | Induction Cooktops | Appliances | 75 | 63 | 60 | 49 | 35 | 63 | 4/6 | Worth a look | 47.2 |
| 11 | Water Purifiers | Appliances | 77 | 61 | 14 | 87 | 35 | 63 | 4/6 | Worth a look | 130.7 |
| 12 | Kitchen Chimneys | Appliances | 61 | 76 | 0 | 62 | 14 | 64 | 4/6 | Worth a look | 46.1 |
| 13 | Curtains | Home Furnishing | 72 | 83 | 67 | 55 | 58 | 53 | 3/6 | Low priority | 21.6 |
| 14 | Kitchen Storage Containers | Kitchen Storage & Bottles | 93 | 34 | 79 | 39 | 96 | 40 | 3/6 | Low priority | 51.4 |
| 15 | Mixer Grinders | Appliances | 87 | 33 | 59 | 80 | 57 | 61 | 3/6 | Low priority | 110.7 |
| 16 | Serveware | Kitchen & Dining | 86 | 35 | 77 | 46 | 86 | 45 | 3/6 | Low priority | 31.8 |
| 17 | Kitchen Tools & Utensils | Kitchen & Dining | 95 | 36 | 79 | 29 | 91 | 42 | 3/6 | Low priority | 54.3 |
| 18 | Bakeware | Kitchen & Dining | 82 | 38 | 90 | 43 | 80 | 35 | 3/6 | Low priority | 22.1 |
| 19 | Showpieces & Figurines | Home Decor & Gifting | 67 | 49 | 59 | 56 | 74 | 62 | 3/6 | Low priority | 18.8 |
| 20 | Party Decorations | Home Decor & Gifting | 53 | 93 | 67 | 65 | 38 | 48 | 3/6 | Low priority | 11.1 |
| 21 | Mops & Mopping Supplies | Cleaning & Household | 80 | 21 | 84 | 75 | 52 | 48 | 3/6 | Low priority | 25.7 |
| 22 | Bath Towels | Home Furnishing | 73 | 60 | 92 | 25 | 64 | 42 | 3/6 | Low priority | 18.3 |
| 23 | Vacuum Cleaners | Appliances | 80 | 45 | 40 | 77 | 34 | 65 | 3/6 | Low priority | 151.2 |
| 24 | Water Bottles | Kitchen Storage & Bottles | 86 | 35 | 75 | 31 | 66 | 46 | 3/6 | Low priority | 30.2 |
| 25 | Pooja Supplies | Pooja | 89 | 17 | 96 | 44 | 64 | 29 | 3/6 | Low priority | 29.6 |

## Data coverage per metric (sub-categories with a value, of 112; ranked ones in brackets)

| Metric | Name | With value | Note |
|---|---|---|---|
| 1a | Monthly revenue | 112 (112) | Amazon 30 days + quick commerce Sep-Oct monthly average |
| 1b | Monthly units | 112 (112) | Amazon units + quick-commerce est. units (sales / selling price) |
| 1c | Monthly search volume | 0 (0) | no source: blank |
| 2a | Revenue growth, year on year | 112 (112) | listings with non-zero Sales YoY %: revenue / implied last-year revenue - 1 |
| 2b | Revenue growth, last 3 months | 112 (112) | PROXY: Sales Trend (90 days) %, same aggregation |
| 2c | Search trend (12 months) | 0 (0) | no source: blank |
| 2d | Revenue from SKUs under 12 months old | 112 (112) | Listing Age < 12 months |
| 2e | Breakout SKUs | 0 (0) | no source: blank |
| 2f | Top-SKU turnover | 0 (0) | no source: blank |
| 3a | Qcomm platforms selling it | 112 (112) | platforms with mapped sales > 0 |
| 3b | Qcomm share of revenue | 112 (112) |  |
| 3f | Qcomm monthly revenue | 112 (112) |  |
| 3g | Qcomm presence incl. broader aisle | 112 (112) | max(3a, platforms selling the aisle of the mapped products; group aisle when none map) |
| 3c | Qcomm growth | 0 (0) | no source: blank |
| 3d | Restocks per slot per week | 0 (0) | no source: blank |
| 3e | Format fit | 112 (112) | share of SKUs <= 3 kg (no max weight in the workbook; Black Box weight in pounds) |
| 4h | Price paid vs median listing | 112 (112) | Amazon revenue / units / median listing price |
| 4a | Price–sales link | 112 (112) | Spearman, price vs units, top 100 SKUs by revenue |
| 4b | Premium share of revenue | 112 (112) |  |
| 4c | Average price trend | 112 (112) | PROXY: Price Trend (90 days) %, same aggregation; not 3 months vs a year earlier |
| 4d | Average discount vs MRP | 0 (0) | no source: blank |
| 4e | Sale-event lift | 0 (0) | no source: blank |
| 4f | Branded share of revenue | 112 (112) | brand not Generic / blank |
| 4g | Branded search share | 0 (0) | no source: blank |
| 5f | Brands selling | 112 (112) | non-generic brands with sales |
| 5g | Leading brand share | 112 (112) |  |
| 5b | Top-5 brand share | 112 (112) |  |
| 5a | Brands of meaningful size | 112 (112) | brands with 30-day revenue x 12 >= Rs 1 Cr (no Parameters tab in the workbook) |
| 5c | Meaningful brands with a D2C site | 0 (0) | no source: blank |
| 5d | New-brand success | 0 (0) | no source: blank |
| 5e | Price bands with demand | 112 (112) | bands <0.6x, 0.6-1x, 1-1.6x, >1.6x median price with >= 10% of revenue |
| 6a | Average selling price | 112 (112) | (Amazon + qcom revenue) / (Amazon + qcom units) |
| 6b | Damage and defect complaints | 0 (0) | no source: blank |
| 6c | Average package weight | 112 (112) | order-weighted, kg |
| 6d | Ad intensity | 0 (0) | no source: blank |

## Caveats

- **Festive window.** Amazon covers the 30 days to 26 Nov (wave 1) / 2 Dec (waves 2-3), right after Diwali; quick commerce is the Sep-Oct 2026 monthly average. Size and growth carry festive lift, unevenly by sub-category (gifting, decor, lights).
- **Sales floors differ.** Wave 1 exports keep listings selling 5+ a month (20+ for Bakeware, Mugs, Glasses, Bottles, Flasks, Lunch Boxes, Spice; 50+ for Kitchen Tools, Storage Containers); waves 2-3 keep 20+. Brand counts (5f, 5a), price bands and medians are not fully like for like across waves; wave-1 sub-categories at floor 5 show more small brands and listings.
- **Quick-commerce mapping.** Rs 665 Cr a month of quick-commerce sales in the export; 69% is matched to an Amazon leaf (528 leaves) and 59% lands on one of our sub-categories (324 leaves). 112 of 112 sub-categories have mapped quick-commerce sales; for the other 0 the quick-commerce metrics 3a/3b/3f are left blank (3g still uses the group's aisle). The leaf-to-sub-category map takes the sub-category holding most of that leaf's Amazon revenue. Quick-commerce units are estimated as sales / selling price.
- **Blank vs zero.** The workbook's own formulas treat blank platform revenue as 0 (3a = 0 platforms, 3b = 0%, 3f = Rs 0) whenever Amazon revenue exists, so the filled workbook scores those 0 sub-categories with zeros. Scoring them as zeros (workbook behaviour) instead of blank changes the tier of 0 sub-categories.
- **Proxies and growth aggregation.** 2b uses Black Box Sales Trend (90 days) and 4c Price Trend (90 days), not 3-month-vs-3-month history. 2a, 2b and 4c are aggregated as revenue now / implied base revenue - 1, where each listing's base is its revenue / (1 + its %): the growth of the listing set, weighted by revenue. A plain revenue-weighted mean of the listing %s (columns *_wmean_raw in radar_inputs.csv) is dominated by a few listings at +1,000% to +400,000% (pooled listing YoY: median +17%, 99th percentile +4,100%) and gives a median sub-category YoY of +150%; the aggregate gives +16%. 2a covers only listings reporting a non-zero YoY (new listings have none); coverage in 2a_coverage.
- **Not filled (no source yet):** 1c, 2c, 2e, 2f, 3c, 3d, 4d, 4e, 4g, 5c, 5d, 6b, 6d. Their weights drop out of each output's average, so Momentum rests on 2a/2b/2d and Economics on 6a/6c.
- **Brands.** Brand names case-folded; Generic / blank / (no brand) count as unbranded and are excluded from 5f, 5g, 5b, 5a.
- **Revenue check vs runs/_categories/category_market.csv:** 112 sub-categories compared; median difference +0.0%, 112 within 3%, largest Cutlery +1.2%; total Rs 2,090 Cr vs Rs 2,090 Cr.
- Data-quality ASIN exclusions (pipeline/data_quality.json) applied; wave 2 products seen only on 27 Nov are excluded.
