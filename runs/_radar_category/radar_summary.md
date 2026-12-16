# Subcategory Radar: our 27 Amazon categories (the 27 of the category tree; group = super-category)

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

- LibreOffice recalculated the filled workbook: vs the Python engine (workbook semantics), tier mismatches 0, rank mismatches 0, output-score mismatches 0 over 27 sub-categories; Summary top 5 = Home Decor, Cooking & Beverage Appliances, Bottles, Flasks & Lunch Boxes, Bedding, Hardware, Tools & Electricals.

## Tier counts

- Low priority: 26
- Worth a look: 1

## Top 25

| # | Sub-category | Group | Demand | Momentum | Qcomm | Price res. | Room | Economics | Cleared | Tier | Rs Cr/mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Home Decor | Home Improvement & Decor | 65 | 67 | 59 | 19 | 90 | 69 | 4/6 | Worth a look | 91.8 |
| 2 | Cooking & Beverage Appliances | Home Appliances | 81 | 53 | 46 | 61 | 53 | 84 | 3/6 | Low priority | 357.8 |
| 3 | Bottles, Flasks & Lunch Boxes | Kitchen & Dining | 65 | 47 | 70 | 46 | 44 | 96 | 3/6 | Low priority | 97.7 |
| 4 | Hardware, Tools & Electricals | Home Improvement & Decor | 72 | 37 | 31 | 55 | 76 | 70 | 3/6 | Low priority | 118.9 |
| 5 | Lighting | Home Improvement & Decor | 63 | 58 | 73 | 12 | 50 | 78 | 3/6 | Low priority | 90.4 |
| 6 | Pooja | Home Improvement & Decor | 69 | 48 | 93 | 40 | 75 | 4 | 3/6 | Low priority | 91.1 |
| 7 | Cookware & Bakeware | Kitchen & Dining | 68 | 24 | 49 | 82 | 32 | 74 | 3/6 | Low priority | 134.7 |
| 8 | Bath & Table Linen | Furnishings | 15 | 68 | 72 | 43 | 55 | 64 | 3/6 | Low priority | 35.1 |
| 9 | Kitchen Storage | Kitchen & Dining | 41 | 25 | 69 | 50 | 69 | 60 | 3/6 | Low priority | 64.1 |
| 10 | Food Prep Appliances | Home Appliances | 60 | 26 | 35 | 74 | 27 | 87 | 3/6 | Low priority | 142.9 |
| 11 | Air & Water Purification | Home Appliances | 65 | 75 | 5 | 72 | 24 | 57 | 3/6 | Low priority | 248.1 |
| 12 | Floor & Garment Care | Home Appliances | 64 | 39 | 26 | 62 | 7 | 86 | 3/6 | Low priority | 193.3 |
| 13 | Fans, Heating & Cooling | Home Appliances | 69 | 25 | 12 | 67 | 28 | 74 | 3/6 | Low priority | 229.1 |
| 14 | Bedding | Furnishings | 78 | 59 | 60 | 52 | 53 | 64 | 2/6 | Low priority | 186.5 |
| 15 | Curtains, Rugs & Covers | Furnishings | 31 | 80 | 58 | 26 | 59 | 72 | 2/6 | Low priority | 59.1 |
| 16 | Kitchen Tools | Kitchen & Dining | 51 | 47 | 65 | 31 | 90 | 37 | 2/6 | Low priority | 68.6 |
| 17 | Tableware & Drinkware | Kitchen & Dining | 56 | 21 | 75 | 54 | 69 | 41 | 2/6 | Low priority | 84.7 |
| 18 | Bathroom | Home Improvement & Decor | 31 | 43 | 43 | 36 | 66 | 80 | 2/6 | Low priority | 58.8 |
| 19 | Garden Care | Home Improvement & Decor | 31 | 57 | 24 | 62 | 66 | 53 | 2/6 | Low priority | 56.3 |
| 20 | Household Consumables & Waste | Home Improvement & Decor | 78 | 35 | 93 | 56 | 26 | 2 | 2/6 | Low priority | 104.3 |
| 21 | Festive, Party & Gifting | Home Improvement & Decor | 9 | 79 | 63 | 45 | 11 | 57 | 2/6 | Low priority | 17.1 |
| 22 | Cleaning Tools | Home Improvement & Decor | 59 | 37 | 91 | 55 | 48 | 30 | 1/6 | Low priority | 83.4 |
| 23 | Laundry & Wardrobe | Home Improvement & Decor | 45 | 41 | 34 | 59 | 64 | 57 | 1/6 | Low priority | 70.4 |
| 24 | Plants & Planters | Home Improvement & Decor | 5 | 71 | 34 | 59 | 39 | 52 | 1/6 | Low priority | 19.6 |
| 25 | Home Storage | Home Improvement & Decor | 22 | 53 | 24 | 38 | 70 | 53 | 1/6 | Low priority | 56.2 |

## Data coverage per metric (sub-categories with a value, of 112; ranked ones in brackets)

| Metric | Name | With value | Note |
|---|---|---|---|
| 1a | Monthly revenue | 27 (27) | Amazon 30 days + quick commerce Sep-Oct monthly average |
| 1b | Monthly units | 27 (27) | Amazon units + quick-commerce est. units (sales / selling price) |
| 1c | Monthly search volume | 0 (0) | no source: blank |
| 2a | Revenue growth, year on year | 27 (27) | listings with non-zero Sales YoY %: revenue / implied last-year revenue - 1 |
| 2b | Revenue growth, last 3 months | 0 (0) | BLANK: to come as this year's Jun-Aug -> Sep-Nov revenue step / last year's search-volume step |
| 2c | Search trend (12 months) | 0 (0) | no source: blank |
| 2d | Revenue from SKUs under 12 months old | 27 (27) | Listing Age < 12 months |
| 2e | Breakout SKUs | 27 (27) | Keepa: top-20 products whose May-Jun -> Sep growth is 1.5x+ their sub-category's, selling 300+ in Sep |
| 2f | Top-SKU turnover | 27 (27) | Keepa: share of the top 20 not selling 300+ a month in Dec 2025 |
| 3a | Qcomm platforms selling it | 26 (26) | platforms with mapped sales > 0 |
| 3b | Qcomm share of revenue | 26 (26) |  |
| 3f | Qcomm monthly revenue | 26 (26) |  |
| 3g | Qcomm presence incl. broader aisle | 27 (27) | max(3a, platforms selling the aisle of the mapped products; group aisle when none map) |
| 3c | Qcomm growth | 0 (0) | no source: blank |
| 3d | Restocks per slot per week | 0 (0) | no source: blank |
| 3e | Format fit | 27 (27) | share of SKUs <= 3 kg (no max weight in the workbook; Black Box weight in pounds) |
| 4h | Price paid vs median listing | 27 (27) | Amazon revenue / units / median listing price |
| 4a | Price–sales link | 27 (27) | Spearman, price vs units, top 100 SKUs by revenue |
| 4b | Premium share of revenue | 27 (27) |  |
| 4c | Average price trend | 27 (27) | Keepa: price Sep 2026 vs Dec 2025, annualised, revenue-weighted |
| 4d | Average discount vs MRP | 27 (27) | Keepa: 1 - price / MRP over normal months, revenue-weighted |
| 4e | Sale-event lift | 27 (27) | Keepa: event-month revenue / normal-month revenue |
| 4f | Branded share of revenue | 27 (27) | brand not Generic / blank |
| 4g | Branded search share | 0 (0) | no source: blank |
| 5f | Brands selling | 27 (27) | non-generic brands with sales |
| 5g | Leading brand share | 27 (27) |  |
| 5b | Top-5 brand share | 27 (27) |  |
| 5a | Brands of meaningful size | 27 (27) | brands with 30-day revenue x 12 >= Rs 1 Cr (no Parameters tab in the workbook) |
| 5c | Meaningful brands with a D2C site | 0 (0) | no source: blank |
| 5d | New-brand success | 0 (0) | no source: blank |
| 5e | Price bands with demand | 27 (27) | bands <0.6x, 0.6-1x, 1-1.6x, >1.6x median price with >= 10% of revenue |
| 6a | Average selling price | 27 (27) | ticket-size band score (100 at Rs 500-3,000 average price, (Amazon + qcom revenue) / units) |
| 6b | Damage and defect complaints | 0 (0) | no source: blank |
| 6c | Average package weight | 27 (27) | freight burden: order-weighted kg per Rs 1,000 of average price |
| 6d | Ad intensity | 0 (0) | no source: blank |

## Caveats

- **Festive window.** Amazon covers the 30 days to 26 Nov (wave 1) / 2 Dec (waves 2-3), right after Diwali; quick commerce is the Sep-Oct 2026 monthly average. Size and growth carry festive lift, unevenly by sub-category (gifting, decor, lights).
- **Sales floors differ.** Wave 1 exports keep listings selling 5+ a month (20+ for Bakeware, Mugs, Glasses, Bottles, Flasks, Lunch Boxes, Spice, Kitchen Tools, Storage Containers); waves 2-3 keep 20+. Brand counts (5f, 5a), price bands and medians are not fully like for like across waves; wave-1 sub-categories at floor 5 show more small brands and listings.
- **Quick-commerce mapping.** Rs 665 Cr a month of quick-commerce sales in the export; 75% is matched to an Amazon leaf (704 leaves) and 78% lands on one of our sub-categories (586 leaves). 26 of 112 sub-categories have mapped quick-commerce sales; for the other 1 the quick-commerce metrics 3a/3b/3f are left blank (3g still uses the group's aisle). The leaf-to-sub-category map takes the sub-category holding most of that leaf's Amazon revenue. Quick-commerce units are estimated as sales / selling price.
- **Blank vs zero.** The workbook's own formulas treat blank platform revenue as 0 (3a = 0 platforms, 3b = 0%, 3f = Rs 0) whenever Amazon revenue exists, so the filled workbook scores those 1 sub-categories with zeros. Scoring them as zeros (workbook behaviour) instead of blank changes the tier of 1 sub-categories (Home Decor).
- **Keepa history (6 Dec).** 2e, 2f, 4c, 4d, 4e come from the Keepa history of each sub-category's top 20 products (pipeline/keepa_metrics.py, runs/_keepa/history_metrics.csv). Festive-normalised: only normal months (Dec 2025, Feb-Jun, Sep 2026) are used; Jan, Jul, Aug, Oct, Nov carry sale or Diwali lift (Oct was 2.4x a normal month). 4e is the event lift itself. 2e counts products growing 1.5x+ faster than their own sub-category (May-Jun -> Sep), so the shared seasonal swing cancels. 2b is blank: the normal-month trend tracked summer vs winter (fans +109%, air purifiers -57%); it is to come as this year's revenue step divided by last year's Amazon search-volume step. Category level: the same products pooled by tree category.
- **Growth aggregation.** 2a is aggregated as revenue now / implied base revenue - 1, where each listing's base is its revenue / (1 + its %): the growth of the listing set, weighted by revenue. A plain revenue-weighted mean of the listing %s (columns *_wmean_raw in radar_inputs.csv) is dominated by a few listings at +1,000% to +400,000% (pooled listing YoY: median +17%, 99th percentile +4,100%) and gives a median sub-category YoY of +150%; the aggregate gives +16%. 2a covers only listings reporting a non-zero YoY (new listings have none); coverage in 2a_coverage.
- **Not filled (no source yet):** 1c, 2b, 2c, 3c, 3d, 4g, 5c, 5d, 6b, 6d. Their weights drop out of each output's average, so Economics rests on 6a ticket size (44%) and 6c freight burden (56%).
- **Brands.** Brand names case-folded; Generic / blank / (no brand) count as unbranded and are excluded from 5f, 5g, 5b, 5a.
- **Revenue check vs runs/_categories/category_market.csv:** 27 sub-categories compared; median difference +0.0%, 25 within 3%, largest Hardware, Tools & Electricals -7.5%; total Rs 2,387 Cr vs Rs 2,387 Cr.
- Data-quality ASIN exclusions (pipeline/data_quality.json) applied; wave 2 products seen only on 27 Nov are excluded.
