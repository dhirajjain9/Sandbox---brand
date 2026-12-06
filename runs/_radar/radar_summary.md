# Subcategory Radar: our 137 Amazon sub-categories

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

- LibreOffice recalculated the filled workbook: vs the Python engine (workbook semantics), tier mismatches 0, rank mismatches 0, output-score mismatches 0 over 137 sub-categories; Summary top 5 = Bedsheets, Flasks & Thermos, Curtains, Table Linen, Pillows.

## Tier counts

- Low priority: 119
- Worth a look: 12
- Priority: 4
- Below size gate: 2

## Top 25

| # | Sub-category | Group | Demand | Momentum | Qcomm | Price res. | Room | Economics | Cleared | Tier | Rs Cr/mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Bedsheets | Home Furnishing | 92 | 69 | 88 | 34 | 93 | 71 | 5/6 | Priority | 47.0 |
| 2 | Curtains | Home Furnishing | 78 | 66 | 79 | 50 | 60 | 67 | 5/6 | Priority | 23.3 |
| 3 | Table Linen | Home Furnishing | 69 | 75 | 66 | 26 | 84 | 76 | 5/6 | Priority | 16.2 |
| 4 | Pillows | Home Furnishing | 76 | 68 | 73 | 30 | 73 | 66 | 5/6 | Priority | 25.2 |
| 5 | Flasks & Thermos | Kitchen Storage & Bottles | 86 | 65 | 58 | 63 | 51 | 97 | 4/6 | Worth a look | 39.5 |
| 6 | Induction Cooktops | Appliances | 78 | 60 | 64 | 73 | 37 | 90 | 4/6 | Worth a look | 47.2 |
| 7 | Electric Kettles | Appliances | 80 | 56 | 68 | 36 | 76 | 85 | 4/6 | Worth a look | 30.9 |
| 8 | Serveware | Kitchen & Dining | 86 | 37 | 78 | 52 | 85 | 60 | 4/6 | Worth a look | 31.3 |
| 9 | Mixer Grinders | Appliances | 89 | 31 | 61 | 75 | 59 | 72 | 4/6 | Worth a look | 110.6 |
| 10 | Water Bottles | Kitchen Storage & Bottles | 87 | 44 | 78 | 33 | 66 | 69 | 4/6 | Worth a look | 29.5 |
| 11 | Party Decorations | Home Decor & Gifting | 65 | 76 | 82 | 49 | 40 | 60 | 4/6 | Worth a look | 13.4 |
| 12 | Irons | Appliances | 78 | 34 | 68 | 64 | 35 | 90 | 4/6 | Worth a look | 31.0 |
| 13 | Clothes Covers & Storage Bags | Storage & Organisation | 64 | 49 | 48 | 62 | 62 | 78 | 4/6 | Worth a look | 15.2 |
| 14 | Candles | Home Decor & Gifting | 70 | 63 | 82 | 44 | 65 | 34 | 4/6 | Worth a look | 14.9 |
| 15 | Pooja Lamps, Diyas & Bells | Pooja | 64 | 81 | 24 | 25 | 95 | 64 | 4/6 | Worth a look | 14.1 |
| 16 | Mugs | Kitchen & Dining | 67 | 34 | 78 | 62 | 78 | 34 | 4/6 | Worth a look | 14.4 |
| 17 | Showpieces & Figurines | Home Decor & Gifting | 70 | 57 | 56 | 43 | 74 | 94 | 3/6 | Low priority | 18.2 |
| 18 | Kitchen Tools & Utensils | Kitchen & Dining | 95 | 53 | 79 | 24 | 92 | 49 | 3/6 | Low priority | 55.7 |
| 19 | Mops & Mopping Supplies | Cleaning & Household | 80 | 28 | 86 | 77 | 54 | 60 | 3/6 | Low priority | 25.7 |
| 20 | Lunch Boxes | Kitchen Storage & Bottles | 82 | 36 | 81 | 43 | 54 | 83 | 3/6 | Low priority | 26.7 |
| 21 | Kitchen Storage Containers | Kitchen Storage & Bottles | 94 | 29 | 77 | 34 | 89 | 54 | 3/6 | Low priority | 50.8 |
| 22 | Cleaning Cloths & Dusters | Cleaning & Household | 60 | 66 | 86 | 69 | 59 | 34 | 3/6 | Low priority | 11.0 |
| 23 | Bathroom Fixtures | Bath & Laundry | 72 | 41 | 53 | 52 | 65 | 87 | 3/6 | Low priority | 22.8 |
| 24 | Cushion Covers | Home Furnishing | 43 | 74 | 46 | 39 | 81 | 86 | 3/6 | Low priority | 9.2 |
| 25 | Air Fryers | Appliances | 85 | 67 | 52 | 59 | 38 | 63 | 3/6 | Low priority | 129.9 |

## Data coverage per metric (sub-categories with a value, of 112; ranked ones in brackets)

| Metric | Name | With value | Note |
|---|---|---|---|
| 1a | Monthly revenue | 137 (135) | Amazon 30 days + quick commerce Sep-Oct monthly average |
| 1b | Monthly units | 137 (135) | Amazon units + quick-commerce est. units (sales / selling price) |
| 1c | Monthly search volume | 0 (0) | no source: blank |
| 2a | Revenue growth, year on year | 137 (135) | listings with non-zero Sales YoY %: revenue / implied last-year revenue - 1 |
| 2b | Revenue growth, last 3 months | 0 (0) | BLANK: to come as this year's Jun-Aug -> Sep-Nov revenue step / last year's search-volume step |
| 2c | Search trend (12 months) | 0 (0) | no source: blank |
| 2d | Revenue from SKUs under 12 months old | 137 (135) | Listing Age < 12 months |
| 2e | Breakout SKUs | 123 (121) | Keepa: top-20 products whose May-Jun -> Sep growth is 1.5x+ their sub-category's, selling 300+ in Sep |
| 2f | Top-SKU turnover | 123 (121) | Keepa: share of the top 20 not selling 300+ a month in Dec 2025 |
| 3a | Qcomm platforms selling it | 128 (126) | platforms with mapped sales > 0 |
| 3b | Qcomm share of revenue | 128 (126) |  |
| 3f | Qcomm monthly revenue | 128 (126) |  |
| 3g | Qcomm presence incl. broader aisle | 137 (135) | max(3a, platforms selling the aisle of the mapped products; group aisle when none map) |
| 3c | Qcomm growth | 0 (0) | no source: blank |
| 3d | Restocks per slot per week | 0 (0) | no source: blank |
| 3e | Format fit | 137 (135) | share of SKUs <= 3 kg (no max weight in the workbook; Black Box weight in pounds) |
| 4h | Price paid vs median listing | 137 (135) | Amazon revenue / units / median listing price |
| 4a | Price–sales link | 137 (135) | Spearman, price vs units, top 100 SKUs by revenue |
| 4b | Premium share of revenue | 137 (135) |  |
| 4c | Average price trend | 123 (121) | Keepa: price Sep 2026 vs Dec 2025, annualised, revenue-weighted |
| 4d | Average discount vs MRP | 123 (121) | Keepa: 1 - price / MRP over normal months, revenue-weighted |
| 4e | Sale-event lift | 122 (120) | Keepa: event-month revenue / normal-month revenue |
| 4f | Branded share of revenue | 137 (135) | brand not Generic / blank |
| 4g | Branded search share | 0 (0) | no source: blank |
| 5f | Brands selling | 137 (135) | non-generic brands with sales |
| 5g | Leading brand share | 137 (135) |  |
| 5b | Top-5 brand share | 137 (135) |  |
| 5a | Brands of meaningful size | 137 (135) | brands with 30-day revenue x 12 >= Rs 1 Cr (no Parameters tab in the workbook) |
| 5c | Meaningful brands with a D2C site | 0 (0) | no source: blank |
| 5d | New-brand success | 0 (0) | no source: blank |
| 5e | Price bands with demand | 137 (135) | bands <0.6x, 0.6-1x, 1-1.6x, >1.6x median price with >= 10% of revenue |
| 6a | Average selling price | 137 (135) | ticket-size band score (100 at Rs 500-3,000 average price, (Amazon + qcom revenue) / units) |
| 6b | Damage and defect complaints | 0 (0) | no source: blank |
| 6c | Average package weight | 137 (135) | freight burden: order-weighted kg per Rs 1,000 of average price |
| 6d | Ad intensity | 0 (0) | no source: blank |

## Caveats

- **Festive window.** Amazon covers the 30 days to 26 Nov (wave 1) / 2 Dec (waves 2-3), right after Diwali; quick commerce is the Sep-Oct 2026 monthly average. Size and growth carry festive lift, unevenly by sub-category (gifting, decor, lights).
- **Sales floors differ.** Wave 1 exports keep listings selling 5+ a month (20+ for Bakeware, Mugs, Glasses, Bottles, Flasks, Lunch Boxes, Spice, Kitchen Tools, Storage Containers); waves 2-3 keep 20+. Brand counts (5f, 5a), price bands and medians are not fully like for like across waves; wave-1 sub-categories at floor 5 show more small brands and listings.
- **Quick-commerce mapping.** Rs 665 Cr a month of quick-commerce sales in the export; 72% is matched to an Amazon leaf (676 leaves) and 66% lands on one of our sub-categories (460 leaves). 128 of 112 sub-categories have mapped quick-commerce sales; for the other 9 the quick-commerce metrics 3a/3b/3f are left blank (3g still uses the group's aisle). The leaf-to-sub-category map takes the sub-category holding most of that leaf's Amazon revenue. Quick-commerce units are estimated as sales / selling price.
- **Blank vs zero.** The workbook's own formulas treat blank platform revenue as 0 (3a = 0 platforms, 3b = 0%, 3f = Rs 0) whenever Amazon revenue exists, so the filled workbook scores those 9 sub-categories with zeros. Scoring them as zeros (workbook behaviour) instead of blank changes the tier of 2 sub-categories (Artificial Flowers, Flasks & Thermos).
- **Keepa history (6 Dec).** 2e, 2f, 4c, 4d, 4e come from the Keepa history of each sub-category's top 20 products (pipeline/keepa_metrics.py, runs/_keepa/history_metrics.csv). Festive-normalised: only normal months (Dec 2025, Feb-Jun, Sep 2026) are used; Jan, Jul, Aug, Oct, Nov carry sale or Diwali lift (Oct was 2.4x a normal month). 4e is the event lift itself. 2e counts products growing 1.5x+ faster than their own sub-category (May-Jun -> Sep), so the shared seasonal swing cancels. 2b is blank: the normal-month trend tracked summer vs winter (fans +109%, air purifiers -57%); it is to come as this year's revenue step divided by last year's Amazon search-volume step. Category level: the same products pooled by tree category.
- **Growth aggregation.** 2a is aggregated as revenue now / implied base revenue - 1, where each listing's base is its revenue / (1 + its %): the growth of the listing set, weighted by revenue. A plain revenue-weighted mean of the listing %s (columns *_wmean_raw in radar_inputs.csv) is dominated by a few listings at +1,000% to +400,000% (pooled listing YoY: median +17%, 99th percentile +4,100%) and gives a median sub-category YoY of +150%; the aggregate gives +16%. 2a covers only listings reporting a non-zero YoY (new listings have none); coverage in 2a_coverage.
- **Not filled (no source yet):** 1c, 2b, 2c, 3c, 3d, 4g, 5c, 5d, 6b, 6d. Their weights drop out of each output's average, so Economics rests on 6a ticket size (44%) and 6c freight burden (56%).
- **Brands.** Brand names case-folded; Generic / blank / (no brand) count as unbranded and are excluded from 5f, 5g, 5b, 5a.
- **Revenue check vs runs/_categories/category_market.csv:** 137 sub-categories compared; median difference +0.0%, 137 within 3%, largest Cutlery +1.2%; total Rs 2,350 Cr vs Rs 2,350 Cr.
- Data-quality ASIN exclusions (pipeline/data_quality.json) applied; wave 2 products seen only on 27 Nov are excluded.
