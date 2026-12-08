# Run sheet: brand-tagged seller feedback (9d) for 937 bulk brands

Set 8 Dec 2026. Give Claude in Chrome this file and `seller_lookup_list.csv` (937 rows: no S0001-S0937, key, brand,
tag, category, super_category, amazon_lakh_month, top_asins = up to 3 of the brand's biggest Amazon.in products).
Order: as listed (Target brands first, biggest first). Do NOT use the Keepa API or Keepa MCP tools: they share one token
allowance with another job. The Keepa website and Amazon.in pages are fine.

Why: seller feedback (9d) must describe the brand, not a reseller. Rule set by the user on 8 Dec: take the seller
TIED TO THE BRAND (the brand's own company or store, or its authorised seller), never a multi-brand reseller such as
RetailEZ, Cloudtail, Appario, ETrade Online, DAWNTECH, Frootle; their feedback is the same for every brand they sell.
The measure is 100 - positive % over 90 days, so record positive % (and neutral / negative where shown).

Work read-only: no sign-ins beyond your existing sessions, no cart, no orders, no messages, no changes to any account.
Do not guess: leave a cell blank and explain in `note`. Do not retype a figure you are unsure of.

## Step 0 (once, 10 minutes): can the Keepa website do this in bulk?

Open keepa.com > Data > Seller Finder (Amazon.in). If it works without an upgrade or payment:
- Filter "Brands" (or "Primary brand") with up to 50 brands of the list at a time, India, active sellers only.
- Show columns: seller name, seller ID, primary brand / top brands, ratings (90 days), positive rating (30 / 90 / 365
  days, lifetime), Buy Box ownership.
- If it exports CSV, export each batch of 50 brands (files `seller_finder_S0001-S0050.csv` and so on) and skip Steps 1-2,
  then do Step 3 only for brands with no clearly brand-tied seller in the export.
If the Seller Finder needs an upgrade, shows a usage limit, or cannot filter by brand, note it and use Steps 1-3.

## Step 1 (per brand, about 3 minutes): find the brand-tied seller on Amazon.in

For each ASIN in `top_asins`, open `https://www.amazon.in/dp/<ASIN>`:
- Note "Sold by" and the seller link. Click "Other sellers on Amazon" / "See all buying options" if shown and note
  the sellers offering it.
A seller is BRAND-TIED if any of: its name or business name contains the brand or its owner company; the brand's
store page names it; it is the only seller of most of the brand's listings and is not a known multi-brand reseller.
If only resellers sell the brand, write `tie = reseller only` and move on (no seller page needed).

## Step 2 (per brand, about 1 minute): the seller's feedback

Open the brand-tied seller's page (click its name; the URL has `seller=<ID>`). Record from the feedback table:
positive / neutral / negative % and the rating count for 30 days, 90 days, 12 months and lifetime. If the
seller page shows only lifetime figures, record them and say so in `note`.

## Step 3: the brand-tied seller not found on the product pages

Search Amazon.in for the brand name, open "Visit the <brand> Store" if shown, and check the sellers there. If still
not found, `tie = not found`.

## Output

`seller_lookup_output.csv`, one row per brand (two rows if two brand-tied sellers each sell a large share):

`no, key, brand, seller, seller_id, tie (own company | own store | authorised | reseller only | not found),
evidence (short: e.g. 'business name = brand owner', 'store page'), asins_checked, buy_box_seller_top_asin,
ratings_90d, positive_90d, neutral_90d, negative_90d, positive_30d, positive_12m, positive_lifetime,
ratings_lifetime, source (keepa website | amazon seller page), note`

Save after every 25 brands; download the CSV at the end of each sitting (ask first if your settings require it).
Add `seller_lookup_resume_notes.md`: where you stopped, the Step 0 outcome, and anything that looked wrong.
