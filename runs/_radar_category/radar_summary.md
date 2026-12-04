# Subcategory Radar: our 26 Amazon categories (the 27 of the category tree; group = super-category)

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

- LibreOffice recalculated the filled workbook: vs the Python engine (workbook semantics), tier mismatches 0, rank mismatches 0, output-score mismatches 0 over 26 sub-categories; Summary top 5 = Bedding, Home Decor, Lighting, Cooking & Beverage Appliances, Bottles, Flasks & Lunch Boxes.

## Tier counts

- Low priority: 23
- Worth a look: 2
- Priority: 1

## Top 25

| # | Sub-category | Group | Demand | Momentum | Qcomm | Price res. | Room | Economics | Cleared | Tier | Rs Cr/mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Bedding | Furnishings | 71 | 60 | 77 | 29 | 66 | 71 | 5/6 | Priority | 111.9 |
| 2 | Home Decor | Home Improvement & Decor | 72 | 64 | 54 | 32 | 91 | 71 | 4/6 | Worth a look | 90.2 |
| 3 | Lighting | Home Improvement & Decor | 68 | 69 | 65 | 12 | 55 | 82 | 4/6 | Worth a look | 85.7 |
| 4 | Cooking & Beverage Appliances | Home Appliances | 80 | 68 | 44 | 56 | 54 | 87 | 3/6 | Low priority | 317.2 |
| 5 | Bottles, Flasks & Lunch Boxes | Kitchen & Dining | 69 | 39 | 62 | 44 | 48 | 93 | 3/6 | Low priority | 96.2 |
| 6 | Hardware, Tools & Electricals | Home Improvement & Decor | 71 | 29 | 23 | 58 | 77 | 78 | 3/6 | Low priority | 124.7 |
| 7 | Curtains, Rugs & Covers | Furnishings | 31 | 87 | 53 | 33 | 62 | 69 | 3/6 | Low priority | 57.6 |
| 8 | Bath & Table Linen | Furnishings | 19 | 70 | 73 | 51 | 55 | 66 | 3/6 | Low priority | 34.6 |
| 9 | Cookware & Bakeware | Kitchen & Dining | 75 | 22 | 51 | 79 | 36 | 67 | 3/6 | Low priority | 137.9 |
| 10 | Food Prep Appliances | Home Appliances | 61 | 37 | 31 | 78 | 29 | 82 | 3/6 | Low priority | 142.6 |
| 11 | Pooja | Home Improvement & Decor | 71 | 49 | 96 | 19 | 77 | 4 | 3/6 | Low priority | 82.7 |
| 12 | Tableware & Drinkware | Kitchen & Dining | 60 | 25 | 74 | 41 | 70 | 42 | 3/6 | Low priority | 82.2 |
| 13 | Air & Water Purification | Home Appliances | 65 | 80 | 1 | 80 | 21 | 53 | 3/6 | Low priority | 242.4 |
| 14 | Festive, Party & Gifting | Home Improvement & Decor | 7 | 95 | 58 | 61 | 12 | 65 | 3/6 | Low priority | 13.8 |
| 15 | Floor & Garment Care | Home Appliances | 63 | 45 | 21 | 62 | 8 | 86 | 3/6 | Low priority | 181.9 |
| 16 | Fans, Heating & Cooling | Home Appliances | 71 | 25 | 11 | 70 | 29 | 72 | 3/6 | Low priority | 227.4 |
| 17 | Laundry & Wardrobe | Home Improvement & Decor | 45 | 34 | 30 | 78 | 66 | 58 | 2/6 | Low priority | 69.2 |
| 18 | Cleaning Tools | Home Improvement & Decor | 63 | 33 | 95 | 42 | 51 | 28 | 2/6 | Low priority | 78.9 |
| 19 | Kitchen Storage | Kitchen & Dining | 36 | 27 | 67 | 57 | 66 | 57 | 2/6 | Low priority | 60.4 |
| 20 | Bathroom | Home Improvement & Decor | 40 | 43 | 46 | 37 | 67 | 66 | 2/6 | Low priority | 60.9 |
| 21 | Kitchen Tools | Kitchen & Dining | 51 | 27 | 63 | 25 | 89 | 36 | 2/6 | Low priority | 63.2 |
| 22 | Plants & Planters | Home Improvement & Decor | 8 | 67 | 24 | 73 | 40 | 54 | 2/6 | Low priority | 18.9 |
| 23 | Large Kitchen Appliances | Home Appliances | 11 | 76 | 0 | 72 | 3 | 44 | 2/6 | Low priority | 46.1 |
| 24 | Home Storage | Home Improvement & Decor | 25 | 55 | 20 | 33 | 74 | 51 | 1/6 | Low priority | 49.2 |
| 25 | Household Consumables & Waste | Home Improvement & Decor | 59 | 29 | 85 | 38 | 27 | 2 | 1/6 | Low priority | 65.6 |

## Data coverage per metric (sub-categories with a value, of 112; ranked ones in brackets)

| Metric | Name | With value | Note |
|---|---|---|---|
| 1a | Monthly revenue | 26 (26) | Amazon 30 days + quick commerce Sep-Oct monthly average |
| 1b | Monthly units | 26 (26) | Amazon units + quick-commerce est. units (sales / selling price) |
| 1c | Monthly search volume | 0 (0) | no source: blank |
| 2a | Revenue growth, year on year | 26 (26) | listings with non-zero Sales YoY %: revenue / implied last-year revenue - 1 |
| 2b | Revenue growth, last 3 months | 26 (26) | PROXY: Sales Trend (90 days) %, same aggregation |
| 2c | Search trend (12 months) | 0 (0) | no source: blank |
| 2d | Revenue from SKUs under 12 months old | 26 (26) | Listing Age < 12 months |
| 2e | Breakout SKUs | 0 (0) | no source: blank |
| 2f | Top-SKU turnover | 0 (0) | no source: blank |
| 3a | Qcomm platforms selling it | 25 (25) | platforms with mapped sales > 0 |
| 3b | Qcomm share of revenue | 25 (25) |  |
| 3f | Qcomm monthly revenue | 25 (25) |  |
| 3g | Qcomm presence incl. broader aisle | 26 (26) | max(3a, platforms selling the aisle of the mapped products; group aisle when none map) |
| 3c | Qcomm growth | 0 (0) | no source: blank |
| 3d | Restocks per slot per week | 0 (0) | no source: blank |
| 3e | Format fit | 26 (26) | share of SKUs <= 3 kg (no max weight in the workbook; Black Box weight in pounds) |
| 4h | Price paid vs median listing | 26 (26) | Amazon revenue / units / median listing price |
| 4a | Price–sales link | 26 (26) | Spearman, price vs units, top 100 SKUs by revenue |
| 4b | Premium share of revenue | 26 (26) |  |
| 4c | Average price trend | 26 (26) | PROXY: Price Trend (90 days) %, same aggregation; not 3 months vs a year earlier |
| 4d | Average discount vs MRP | 0 (0) | no source: blank |
| 4e | Sale-event lift | 0 (0) | no source: blank |
| 4f | Branded share of revenue | 26 (26) | brand not Generic / blank |
| 4g | Branded search share | 0 (0) | no source: blank |
| 5f | Brands selling | 26 (26) | non-generic brands with sales |
| 5g | Leading brand share | 26 (26) |  |
| 5b | Top-5 brand share | 26 (26) |  |
| 5a | Brands of meaningful size | 26 (26) | brands with 30-day revenue x 12 >= Rs 1 Cr (no Parameters tab in the workbook) |
| 5c | Meaningful brands with a D2C site | 0 (0) | no source: blank |
| 5d | New-brand success | 0 (0) | no source: blank |
| 5e | Price bands with demand | 26 (26) | bands <0.6x, 0.6-1x, 1-1.6x, >1.6x median price with >= 10% of revenue |
| 6a | Average selling price | 26 (26) | ticket-size band score (100 at Rs 500-3,000 average price, (Amazon + qcom revenue) / units) |
| 6b | Damage and defect complaints | 0 (0) | no source: blank |
| 6c | Average package weight | 26 (26) | freight burden: order-weighted kg per Rs 1,000 of average price |
| 6d | Ad intensity | 0 (0) | no source: blank |

## Caveats

- **Festive window.** Amazon covers the 30 days to 26 Nov (wave 1) / 2 Dec (waves 2-3), right after Diwali; quick commerce is the Sep-Oct 2026 monthly average. Size and growth carry festive lift, unevenly by sub-category (gifting, decor, lights).
- **Sales floors differ.** Wave 1 exports keep listings selling 5+ a month (20+ for Bakeware, Mugs, Glasses, Bottles, Flasks, Lunch Boxes, Spice; 50+ for Kitchen Tools, Storage Containers); waves 2-3 keep 20+. Brand counts (5f, 5a), price bands and medians are not fully like for like across waves; wave-1 sub-categories at floor 5 show more small brands and listings.
- **Quick-commerce mapping.** Rs 665 Cr a month of quick-commerce sales in the export; 72% is matched to an Amazon leaf (676 leaves) and 66% lands on one of our sub-categories (492 leaves). 25 of 112 sub-categories have mapped quick-commerce sales; for the other 1 the quick-commerce metrics 3a/3b/3f are left blank (3g still uses the group's aisle). The leaf-to-sub-category map takes the sub-category holding most of that leaf's Amazon revenue. Quick-commerce units are estimated as sales / selling price.
- **Blank vs zero.** The workbook's own formulas treat blank platform revenue as 0 (3a = 0 platforms, 3b = 0%, 3f = Rs 0) whenever Amazon revenue exists, so the filled workbook scores those 1 sub-categories with zeros. Scoring them as zeros (workbook behaviour) instead of blank changes the tier of 0 sub-categories.
- **Proxies and growth aggregation.** 2b uses Black Box Sales Trend (90 days) and 4c Price Trend (90 days), not 3-month-vs-3-month history. 2a, 2b and 4c are aggregated as revenue now / implied base revenue - 1, where each listing's base is its revenue / (1 + its %): the growth of the listing set, weighted by revenue. A plain revenue-weighted mean of the listing %s (columns *_wmean_raw in radar_inputs.csv) is dominated by a few listings at +1,000% to +400,000% (pooled listing YoY: median +17%, 99th percentile +4,100%) and gives a median sub-category YoY of +150%; the aggregate gives +16%. 2a covers only listings reporting a non-zero YoY (new listings have none); coverage in 2a_coverage.
- **Not filled (no source yet):** 1c, 2c, 2e, 2f, 3c, 3d, 4d, 4e, 4g, 5c, 5d, 6b, 6d. Their weights drop out of each output's average, so Momentum rests on 2a/2b/2d and Economics on 6a ticket size (44%) and 6c freight burden (56%).
- **Brands.** Brand names case-folded; Generic / blank / (no brand) count as unbranded and are excluded from 5f, 5g, 5b, 5a.
- **Revenue check vs runs/_categories/category_market.csv:** 26 sub-categories compared; median difference +0.0%, 26 within 3%, largest Tableware & Drinkware +0.0%; total Rs 2,119 Cr vs Rs 2,119 Cr.
- Data-quality ASIN exclusions (pipeline/data_quality.json) applied; wave 2 products seen only on 27 Nov are excluded.
