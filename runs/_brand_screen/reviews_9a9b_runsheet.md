# Run sheet: Amazon.in star splits and reviews (9a, 9b) for the 33 audit brands

Set 8 Dec 2026. Give Claude in Chrome this file and `reviews_9a9b_list.csv` (325 rows: no, brand, hero, asin, url,
title_hint; A01-A33, up to 10 hero products per brand). Only Amazon.in is needed; no Helium 10, no Keepa.

Why: 9a (share of 1-2 star ratings) and 9b (product problems per buyer: damage, defect, missing parts, wrong item)
are the brand's own customer-quality signals. They can only be read on the product page.

Order: A01-A10 first (Philips, Wakefit, Sujata, Prestige, Havells, MILTON, atomberg, Nilkamal, La Opala, DesiDiya),
then A11-A33. About 4-5 minutes a product, 40-50 minutes a brand.

---

You are collecting public information from Amazon.in product pages for a brand evaluation. Work read-only: do not
sign in to anything new, add to cart, post, vote "helpful", report, or change any setting. Do not guess numbers: if
something is not shown, leave the cell blank and say why in `note`. Do not retype a figure you are unsure of.

For each row of `reviews_9a9b_list.csv`, open the `url`:

1. **Check it is the right product:** the title should match `title_hint` (same brand and product type). If the page
   is gone, redirects to another brand, or is unavailable, write it in `note` and move on.
2. **Star split:** total global ratings, average rating, % for 5, 4, 3, 2 and 1 star (from the rating histogram).
   If the ratings are shared across variants (sizes/colours), write `pooled = y`.
3. **Buy Box seller:** the "Sold by" name. (Only record it; no seller page needed.)
4. **Reviews:** open "See more reviews". Read the **10 most recent reviews** (sort by "Most recent") and the **10 most
   recent critical reviews** (filter 1 and 2 stars, sort by "Most recent"). If Amazon asks you to sign in to see
   more reviews, read what is visible on the product page (top reviews) and set `review_view = page only`.
   For each set of 10, count how many reviews mention:
   - `damaged`: arrived damaged, broken, dented
   - `defect`: stopped working, defective, poor build, leaks, malfunction
   - `missing`: smaller than shown, missing parts or accessories
   - `wrong_used`: wrong item, used or opened item, fake
   - `safety`: burns, shocks, fire, sharp edges, harmful smell (quote briefly in `safety_quote`)
   - `service`: installation, warranty or service complaints
   One review can count in several columns. Also count how many of the 10 reviews mention at least one of damaged,
   defect, missing or wrong_used (`problem_reviews`).
5. **Summary:** top 3 complaints in a few words, and Amazon's "Customers say" text if shown (first 2 sentences).

## Output (one CSV, one row per product per review set)

`reviews_9a9b_output.csv` with columns:

`no, brand, hero, asin, title_ok(y/n), total_ratings, avg_rating, pct_5, pct_4, pct_3, pct_2, pct_1, pooled(y/n),
buy_box_seller, review_set (recent|critical), reviews_read, oldest_review_date, damaged, defect, missing, wrong_used,
safety, service, problem_reviews, safety_quote, top_complaints, customers_say, review_view (full|page only), note`

Star-split and seller columns repeat on both rows of a product. Save after every brand. At the end add
`reviews_resume_notes.md`: where you stopped, products skipped and why, anything that looked wrong.

Download the CSV with the browser at the end of each sitting (ask before downloading if your settings require it).
