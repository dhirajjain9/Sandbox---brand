# Review: Chapter Fit Sandbox and Subcategory Radar web apps (3 Dec 2026)

User sent both apps (zips); asked to review and compare, then "store this, we are much ahead, ignore for now".
Copies here unchanged. Read-only review; nothing in our pipeline changed.

## Subcategory Radar app vs pipeline/subcat_radar.py
- Same scoring as the workbook (all Rank scale, bar 60, size gate Rs 50 lakh, tiers by share of checks cleared), but:
  no metric 3g (Qcomm weights 3a/3b/3f 0.25 each; ours 3a=3g=0); ignores workbook scope (ranks 175 vs 150, incl.
  Craft Materials, Large Appliances); parents and children scored side by side (double counting); qcomm aisle rows
  sit in rank pools; Momentum never scored (10 metrics filled vs our 22).
- Data: 286 nodes, listings capped ~300 per node; Amazon a median 2.7x below ours (27 matched pairs, 1.1-9.4x);
  qcomm on 30 rows only; Jul-Aug qcomm read as one month (qMonths=1, unconfirmed); Electric Kettles not captured.
- App result (defaults): Worth a look = Pots & Pans, Gas Stoves, Vacuums, Cleaning Supplies, Home Office Furniture,
  Safety & Security; none of our top 14 reaches Worth a look there.

## Chapter Fit Sandbox app vs Brand Fit Screen (pipeline/rescore.py)
- Same model (6 checks, 49 inputs, weights, 2 gates, bar 60). Differences: missing input scores 0 (ours: dropped and
  reweighted, coverage shown); several "lower is better" inputs score 100 when blank (no qcomm, no MRP, no ads);
  verdict Strong fit / Worth a look / "Pass" (ours FIT / NO FIT); Customer Quality absolute (ours category-relative);
  heroes = SKUs with 10,000+ ratings (ours families 500+ ratings & 300+ units/month); price index vs uploaded brands only.
- Data: Amazon listing data, qcomm SKU counts/share and Keepa we hold or can pull; pincode-weekly qcomm, weekly scans,
  Flipkart, web traffic, ad libraries, Instagram (except by hand) we cannot; needs a shared SKU id across channels.
- Bugs: first row per brand not latest; missing week = 0; sample files stay mixed in after partial upload.
