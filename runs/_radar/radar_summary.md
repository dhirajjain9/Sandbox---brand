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

- LibreOffice recalculated the filled workbook: vs the Python engine (workbook semantics), tier mismatches 0, rank mismatches 0, output-score mismatches 0 over 123 sub-categories; Summary top 5 = Bedsheets, Table Linen, Pillows, Curtains, Showpieces & Figurines.

## Tier counts

- Low priority: 106
- Worth a look: 12
- Priority: 3
- Below size gate: 2

## Top 25

| # | Sub-category | Group | Demand | Momentum | Qcomm | Price res. | Room | Economics | Cleared | Tier | Rs Cr/mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Bedsheets | Home Furnishing | 91 | 64 | 87 | 35 | 93 | 69 | 5/6 | Priority | 47.0 |
| 2 | Table Linen | Home Furnishing | 68 | 75 | 64 | 27 | 83 | 74 | 5/6 | Priority | 16.2 |
| 3 | Pillows | Home Furnishing | 75 | 65 | 71 | 31 | 72 | 63 | 5/6 | Priority | 25.2 |
| 4 | Curtains | Home Furnishing | 78 | 69 | 77 | 51 | 59 | 65 | 4/6 | Worth a look | 23.3 |
| 5 | Showpieces & Figurines | Home Decor & Gifting | 69 | 64 | 53 | 43 | 73 | 93 | 4/6 | Worth a look | 18.2 |
| 6 | Electric Kettles | Appliances | 79 | 51 | 65 | 37 | 76 | 83 | 4/6 | Worth a look | 30.9 |
| 7 | Induction Cooktops | Appliances | 76 | 52 | 61 | 73 | 35 | 89 | 4/6 | Worth a look | 47.2 |
| 8 | Water Bottles | Kitchen Storage & Bottles | 87 | 47 | 76 | 33 | 65 | 67 | 4/6 | Worth a look | 29.5 |
| 9 | Scrubs, Sponges & Brushes | Cleaning & Household | 60 | 70 | 61 | 75 | 45 | 55 | 4/6 | Worth a look | 11.0 |
| 10 | Candles | Home Decor & Gifting | 69 | 72 | 81 | 44 | 64 | 31 | 4/6 | Worth a look | 14.9 |
| 11 | Mugs | Kitchen & Dining | 65 | 43 | 77 | 62 | 77 | 32 | 4/6 | Worth a look | 14.4 |
| 12 | Clothes Covers & Storage Bags | Storage & Organisation | 63 | 47 | 45 | 62 | 61 | 76 | 4/6 | Worth a look | 15.2 |
| 13 | Incense & Dhoop | Pooja | 74 | 62 | 93 | 46 | 76 | 3 | 4/6 | Worth a look | 15.2 |
| 14 | Irons | Appliances | 77 | 22 | 66 | 64 | 33 | 89 | 4/6 | Worth a look | 31.0 |
| 15 | Pooja Lamps, Diyas & Bells | Pooja | 62 | 86 | 20 | 25 | 95 | 62 | 4/6 | Worth a look | 14.1 |
| 16 | Flasks & Thermos | Kitchen Storage & Bottles | 85 | 59 | 55 | 63 | 50 | 97 | 3/6 | Low priority | 39.5 |
| 17 | Serveware | Kitchen & Dining | 86 | 37 | 77 | 53 | 85 | 57 | 3/6 | Low priority | 31.3 |
| 18 | Kitchen Storage Containers | Kitchen Storage & Bottles | 93 | 41 | 76 | 33 | 96 | 50 | 3/6 | Low priority | 48.2 |
| 19 | Kitchen Tools & Utensils | Kitchen & Dining | 95 | 53 | 78 | 23 | 91 | 45 | 3/6 | Low priority | 52.3 |
| 20 | Mops & Mopping Supplies | Cleaning & Household | 80 | 24 | 85 | 77 | 53 | 56 | 3/6 | Low priority | 25.7 |
| 21 | Lunch Boxes | Kitchen Storage & Bottles | 81 | 34 | 79 | 44 | 53 | 82 | 3/6 | Low priority | 26.7 |
| 22 | Party Decorations | Home Decor & Gifting | 63 | 81 | 81 | 49 | 38 | 59 | 3/6 | Low priority | 13.4 |
| 23 | Mixer Grinders | Appliances | 88 | 20 | 59 | 75 | 57 | 70 | 3/6 | Low priority | 110.6 |
| 24 | Night Lights | Lighting & Electricals | 53 | 60 | 73 | 53 | 43 | 84 | 3/6 | Low priority | 11.1 |
| 25 | Cleaning Cloths & Dusters | Cleaning & Household | 57 | 66 | 85 | 69 | 58 | 31 | 3/6 | Low priority | 11.0 |

## Data coverage per metric (sub-categories with a value, of 112; ranked ones in brackets)

| Metric | Name | With value | Note |
|---|---|---|---|
| 1a | Monthly revenue | 123 (121) | Amazon 30 days + quick commerce Sep-Oct monthly average |
| 1b | Monthly units | 123 (121) | Amazon units + quick-commerce est. units (sales / selling price) |
| 1c | Monthly search volume | 0 (0) | no source: blank |
| 2a | Revenue growth, year on year | 123 (121) | listings with non-zero Sales YoY %: revenue / implied last-year revenue - 1 |
| 2b | Revenue growth, last 3 months | 115 (113) | Keepa: 3-month rate of the revenue trend over normal months (top 20 per sub-category) |
| 2c | Search trend (12 months) | 0 (0) | no source: blank |
| 2d | Revenue from SKUs under 12 months old | 123 (121) | Listing Age < 12 months |
| 2e | Breakout SKUs | 123 (121) | Keepa: top-20 products with Sep units 25%+ above May-Jun and 300+ a month |
| 2f | Top-SKU turnover | 123 (121) | Keepa: share of the top 20 not selling 300+ a month in Dec 2025 |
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
| 4c | Average price trend | 123 (121) | Keepa: price Sep 2026 vs Dec 2025, annualised, revenue-weighted |
| 4d | Average discount vs MRP | 123 (121) | Keepa: 1 - price / MRP over normal months, revenue-weighted |
| 4e | Sale-event lift | 122 (120) | Keepa: event-month revenue / normal-month revenue |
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
- **Quick-commerce mapping.** Rs 665 Cr a month of quick-commerce sales in the export; 72% is matched to an Amazon leaf (676 leaves) and 66% lands on one of our sub-categories (451 leaves). 121 of 112 sub-categories have mapped quick-commerce sales; for the other 2 the quick-commerce metrics 3a/3b/3f are left blank (3g still uses the group's aisle). The leaf-to-sub-category map takes the sub-category holding most of that leaf's Amazon revenue. Quick-commerce units are estimated as sales / selling price.
- **Blank vs zero.** The workbook's own formulas treat blank platform revenue as 0 (3a = 0 platforms, 3b = 0%, 3f = Rs 0) whenever Amazon revenue exists, so the filled workbook scores those 2 sub-categories with zeros. Scoring them as zeros (workbook behaviour) instead of blank changes the tier of 0 sub-categories.
- **Keepa history (6 Dec).** 2b, 2e, 2f, 4c, 4d, 4e come from the Keepa history of each sub-category's top 20 products (pipeline/keepa_metrics.py, runs/_keepa/history_metrics.csv). Festive-normalised: only normal months (Dec 2025, Feb-Jun, Sep 2026) are used; Jan, Jul, Aug, Oct, Nov carry sale or Diwali lift (Oct was 2.4x a normal month). 4e is the event lift itself. Summer and winter seasonality is not removed (Electric Kettles' -20% trend is winter Dec vs Sep). Category level: the same products pooled by tree category; 2e as breakouts per 20 sampled.
- **Growth aggregation.** 2a is aggregated as revenue now / implied base revenue - 1, where each listing's base is its revenue / (1 + its %): the growth of the listing set, weighted by revenue. A plain revenue-weighted mean of the listing %s (columns *_wmean_raw in radar_inputs.csv) is dominated by a few listings at +1,000% to +400,000% (pooled listing YoY: median +17%, 99th percentile +4,100%) and gives a median sub-category YoY of +150%; the aggregate gives +16%. 2a covers only listings reporting a non-zero YoY (new listings have none); coverage in 2a_coverage.
- **Not filled (no source yet):** 1c, 2c, 3c, 3d, 4g, 5c, 5d, 6b, 6d. Their weights drop out of each output's average, so Economics rests on 6a ticket size (44%) and 6c freight burden (56%).
- **Brands.** Brand names case-folded; Generic / blank / (no brand) count as unbranded and are excluded from 5f, 5g, 5b, 5a.
- **Revenue check vs runs/_categories/category_market.csv:** 123 sub-categories compared; median difference +0.0%, 123 within 3%, largest Cutlery +1.2%; total Rs 2,119 Cr vs Rs 2,119 Cr.
- Data-quality ASIN exclusions (pipeline/data_quality.json) applied; wave 2 products seen only on 27 Nov are excluded.
