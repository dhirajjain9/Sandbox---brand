# Subcategory Radar: our 123 Amazon sub-categories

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

- LibreOffice recalculated the filled workbook: vs the Python engine (workbook semantics), tier mismatches 0, rank mismatches 0, output-score mismatches 0 over 123 sub-categories; Summary top 5 = Bedsheets, Curtains, Electric Kettles, Table Linen, Candles.

## Tier counts

- Low priority: 105
- Worth a look: 10
- Priority: 6
- Below size gate: 2

## Top 25

| # | Sub-category | Group | Demand | Momentum | Qcomm | Price res. | Room | Economics | Cleared | Tier | Rs Cr/mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Bedsheets | Home Furnishing | 92 | 67 | 87 | 39 | 93 | 69 | 5/6 | Priority | 47.0 |
| 2 | Curtains | Home Furnishing | 78 | 83 | 77 | 60 | 59 | 66 | 5/6 | Priority | 23.3 |
| 3 | Electric Kettles | Appliances | 79 | 62 | 65 | 41 | 76 | 83 | 5/6 | Priority | 30.9 |
| 4 | Table Linen | Home Furnishing | 68 | 76 | 63 | 38 | 83 | 74 | 5/6 | Priority | 16.2 |
| 5 | Candles | Home Decor & Gifting | 69 | 75 | 80 | 68 | 64 | 31 | 5/6 | Priority | 14.9 |
| 6 | Pillows | Home Furnishing | 75 | 62 | 71 | 26 | 72 | 64 | 5/6 | Priority | 25.2 |
| 7 | Flasks & Thermos | Kitchen Storage & Bottles | 85 | 65 | 54 | 66 | 50 | 97 | 4/6 | Worth a look | 39.5 |
| 8 | Party Decorations | Home Decor & Gifting | 62 | 93 | 80 | 63 | 38 | 59 | 4/6 | Worth a look | 13.4 |
| 9 | Air Fryers | Appliances | 83 | 78 | 51 | 66 | 37 | 63 | 4/6 | Worth a look | 129.9 |
| 10 | Induction Cooktops | Appliances | 77 | 63 | 61 | 51 | 35 | 89 | 4/6 | Worth a look | 47.2 |
| 11 | Scrubs, Sponges & Brushes | Cleaning & Household | 60 | 74 | 60 | 76 | 45 | 55 | 4/6 | Worth a look | 11.0 |
| 12 | Irons | Appliances | 78 | 29 | 65 | 68 | 33 | 89 | 4/6 | Worth a look | 31.0 |
| 13 | Clothes Covers & Storage Bags | Storage & Organisation | 62 | 46 | 45 | 69 | 61 | 76 | 4/6 | Worth a look | 15.2 |
| 14 | Pooja Lamps, Diyas & Bells | Pooja | 62 | 80 | 20 | 34 | 95 | 62 | 4/6 | Worth a look | 14.1 |
| 15 | Water Bottles | Kitchen Storage & Bottles | 88 | 34 | 76 | 22 | 65 | 67 | 4/6 | Worth a look | 29.5 |
| 16 | Mugs | Kitchen & Dining | 64 | 38 | 75 | 61 | 77 | 32 | 4/6 | Worth a look | 14.4 |
| 17 | Serveware | Kitchen & Dining | 86 | 35 | 77 | 48 | 85 | 57 | 3/6 | Low priority | 31.3 |
| 18 | Mixer Grinders | Appliances | 87 | 32 | 59 | 78 | 57 | 70 | 3/6 | Low priority | 110.6 |
| 19 | Kitchen Storage Containers | Kitchen Storage & Bottles | 93 | 33 | 76 | 36 | 96 | 48 | 3/6 | Low priority | 48.5 |
| 20 | Showpieces & Figurines | Home Decor & Gifting | 69 | 48 | 53 | 47 | 73 | 93 | 3/6 | Low priority | 18.2 |
| 21 | Mops & Mopping Supplies | Cleaning & Household | 80 | 22 | 84 | 76 | 53 | 57 | 3/6 | Low priority | 25.7 |
| 22 | Kitchen Tools & Utensils | Kitchen & Dining | 95 | 36 | 78 | 21 | 91 | 46 | 3/6 | Low priority | 52.3 |
| 23 | Bathroom Fixtures | Bath & Laundry | 71 | 50 | 50 | 43 | 64 | 86 | 3/6 | Low priority | 22.8 |
| 24 | Cushion Covers | Home Furnishing | 40 | 71 | 42 | 44 | 80 | 85 | 3/6 | Low priority | 9.2 |
| 25 | Lunch Boxes | Kitchen Storage & Bottles | 82 | 21 | 79 | 41 | 53 | 82 | 3/6 | Low priority | 26.7 |

## Data coverage per metric (sub-categories with a value, of 112; ranked ones in brackets)

| Metric | Name | With value | Note |
|---|---|---|---|
| 1a | Monthly revenue | 123 (121) | Amazon 30 days + quick commerce Sep-Oct monthly average |
| 1b | Monthly units | 123 (121) | Amazon units + quick-commerce est. units (sales / selling price) |
| 1c | Monthly search volume | 0 (0) | no source: blank |
| 2a | Revenue growth, year on year | 123 (121) | listings with non-zero Sales YoY %: revenue / implied last-year revenue - 1 |
| 2b | Revenue growth, last 3 months | 123 (121) | PROXY: Sales Trend (90 days) %, same aggregation |
| 2c | Search trend (12 months) | 0 (0) | no source: blank |
| 2d | Revenue from SKUs under 12 months old | 123 (121) | Listing Age < 12 months |
| 2e | Breakout SKUs | 0 (0) | no source: blank |
| 2f | Top-SKU turnover | 0 (0) | no source: blank |
| 3a | Qcomm platforms selling it | 121 (119) | platforms with mapped sales > 0 |
| 3b | Qcomm share of revenue | 121 (119) |  |
| 3f | Qcomm monthly revenue | 121 (119) |  |
| 3g | Qcomm presence incl. broader aisle | 123 (121) | max(3a, platforms selling the aisle of the mapped products; group aisle when none map) |
| 3c | Qcomm growth | 0 (0) | no source: blank |
| 3d | Restocks per slot per week | 0 (0) | no source: blank |
| 3e | Format fit | 123 (121) | share of SKUs <= 3 kg (no max weight in the workbook; Black Box weight in pounds) |
| 4h | Price paid vs median listing | 123 (121) | Amazon revenue / units / median listing price |
| 4a | Price–sales link | 123 (121) | Spearman, price vs units, top 100 SKUs by revenue |
| 4b | Premium share of revenue | 123 (121) |  |
| 4c | Average price trend | 123 (121) | PROXY: Price Trend (90 days) %, same aggregation; not 3 months vs a year earlier |
| 4d | Average discount vs MRP | 0 (0) | no source: blank |
| 4e | Sale-event lift | 0 (0) | no source: blank |
| 4f | Branded share of revenue | 123 (121) | brand not Generic / blank |
| 4g | Branded search share | 0 (0) | no source: blank |
| 5f | Brands selling | 123 (121) | non-generic brands with sales |
| 5g | Leading brand share | 123 (121) |  |
| 5b | Top-5 brand share | 123 (121) |  |
| 5a | Brands of meaningful size | 123 (121) | brands with 30-day revenue x 12 >= Rs 1 Cr (no Parameters tab in the workbook) |
| 5c | Meaningful brands with a D2C site | 0 (0) | no source: blank |
| 5d | New-brand success | 0 (0) | no source: blank |
| 5e | Price bands with demand | 123 (121) | bands <0.6x, 0.6-1x, 1-1.6x, >1.6x median price with >= 10% of revenue |
| 6a | Average selling price | 123 (121) | ticket-size band score (100 at Rs 500-3,000 average price, (Amazon + qcom revenue) / units) |
| 6b | Damage and defect complaints | 0 (0) | no source: blank |
| 6c | Average package weight | 123 (121) | freight burden: order-weighted kg per Rs 1,000 of average price |
| 6d | Ad intensity | 0 (0) | no source: blank |

## Caveats

- **Festive window.** Amazon covers the 30 days to 26 Nov (wave 1) / 2 Dec (waves 2-3), right after Diwali; quick commerce is the Sep-Oct 2026 monthly average. Size and growth carry festive lift, unevenly by sub-category (gifting, decor, lights).
- **Sales floors differ.** Wave 1 exports keep listings selling 5+ a month (20+ for Bakeware, Mugs, Glasses, Bottles, Flasks, Lunch Boxes, Spice; 50+ for Kitchen Tools, Storage Containers); waves 2-3 keep 20+. Brand counts (5f, 5a), price bands and medians are not fully like for like across waves; wave-1 sub-categories at floor 5 show more small brands and listings.
- **Quick-commerce mapping.** Rs 665 Cr a month of quick-commerce sales in the export; 72% is matched to an Amazon leaf (676 leaves) and 63% lands on one of our sub-categories (451 leaves). 121 of 112 sub-categories have mapped quick-commerce sales; for the other 2 the quick-commerce metrics 3a/3b/3f are left blank (3g still uses the group's aisle). The leaf-to-sub-category map takes the sub-category holding most of that leaf's Amazon revenue. Quick-commerce units are estimated as sales / selling price.
- **Blank vs zero.** The workbook's own formulas treat blank platform revenue as 0 (3a = 0 platforms, 3b = 0%, 3f = Rs 0) whenever Amazon revenue exists, so the filled workbook scores those 2 sub-categories with zeros. Scoring them as zeros (workbook behaviour) instead of blank changes the tier of 0 sub-categories.
- **Proxies and growth aggregation.** 2b uses Black Box Sales Trend (90 days) and 4c Price Trend (90 days), not 3-month-vs-3-month history. 2a, 2b and 4c are aggregated as revenue now / implied base revenue - 1, where each listing's base is its revenue / (1 + its %): the growth of the listing set, weighted by revenue. A plain revenue-weighted mean of the listing %s (columns *_wmean_raw in radar_inputs.csv) is dominated by a few listings at +1,000% to +400,000% (pooled listing YoY: median +17%, 99th percentile +4,100%) and gives a median sub-category YoY of +150%; the aggregate gives +16%. 2a covers only listings reporting a non-zero YoY (new listings have none); coverage in 2a_coverage.
- **Not filled (no source yet):** 1c, 2c, 2e, 2f, 3c, 3d, 4d, 4e, 4g, 5c, 5d, 6b, 6d. Their weights drop out of each output's average, so Momentum rests on 2a/2b/2d and Economics on 6a ticket size (44%) and 6c freight burden (56%).
- **Brands.** Brand names case-folded; Generic / blank / (no brand) count as unbranded and are excluded from 5f, 5g, 5b, 5a.
- **Revenue check vs runs/_categories/category_market.csv:** 123 sub-categories compared; median difference +0.0%, 123 within 3%, largest Cutlery +1.2%; total Rs 2,119 Cr vs Rs 2,119 Cr.
- Data-quality ASIN exclusions (pipeline/data_quality.json) applied; wave 2 products seen only on 27 Nov are excluded.
