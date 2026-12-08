# Model audit: Claude in Chrome run sheet for the 29 biggest home brands + 4 added by the user

Set 8 Dec 2026. Give Claude in Chrome this file and `audit_shortlist.csv` (33 brands, A01-A33; A30-A33 = Lifelong, BERGNER, Nestasia, EDT, added by the user) with Amazon.in and
Helium 10 open and signed in. Helium 10 is needed only for seller feedback if you use it; no Cerebro runs.

Why: the user wants to vet the brand-fit model on the biggest home brands (top 10 by home sales overall + the
biggest brand in every one of the 27 categories, established or not). Our own data and Keepa fill the rest of each
brand's full screen; this run fills what only a browser can: star splits and reviews (9a, 9b), seller feedback (9d),
Meta ads (5d), Instagram (6d-6f), the brand's website (9e, 10c, 10d, 12d).
**Cerebro (3c, 5a) and branded search (6a) are already done for all 33 by Helium 10 API (8 Dec): skip Parts 6 and 7.**

Order: A01-A10 first (Philips, Wakefit, Sujata = FIT in the bulk screen; Prestige, Havells, MILTON, atomberg,
Nilkamal, La Opala, DesiDiya = NO FIT): enough for a first read of the model. Then A11-A33. About 90 minutes a brand (10 heroes), as in a full screen.

---

You are collecting public, outside-in information about well-known home brands for a brand evaluation. Work
read-only: do not post, follow, like, message, add to cart beyond what a step says, place orders, or change any
account or Helium 10 settings; do not add anything to Helium 10 trackers or lists. Do not guess numbers: if something
is not shown, write "not shown". If a site needs a login you do not have, payment or an upgrade, or Helium 10 shows
a usage limit, skip that part and say so. Marketplace: **Amazon India (.in)**.

For each row of `audit_shortlist.csv`, in order (columns: no, brand, hero_asins = up to 10 hero ASINs, the full screen's count, covering every category with 10%+ of the brand's sales, keyword):

## Part 1: Amazon.in star splits and reviews (about 50 minutes)

For each ASIN in `hero_asins`, open `https://www.amazon.in/dp/<ASIN>`:
1. **Star split:** total ratings, average rating, % for 5, 4, 3, 2, 1 star. If several products share one rating pool,
   say so. Note the **Buy Box seller** ("Sold by").
2. **Reviews:** read the **10 most recent reviews** and the **10 most recent critical (1-2 star)** reviews. Note each
   review's stars. Count mentions of: damaged on arrival; defect / stops working / poor build; smaller or missing
   parts; wrong or used item; safety issue (quote briefly); poor service (installation, warranty).
3. Top 3 complaints in a few words, and Amazon's "Customers say" summary if shown.

## Part 2: Seller page (2 minutes)

Open the Buy Box seller's page (click the seller name). Feedback rating, positive / neutral / negative % for 30 days,
90 days, 12 months and lifetime, and number of ratings. One seller per brand unless the 3 heroes have different sellers.

## Part 3: Meta Ad Library (4 minutes)

`https://www.facebook.com/ads/library/`, country India, All ads, search the brand. Active ads, how many started in
the last 30 days, platforms, 2-3 example ad themes, where the ads link to.

## Part 4: Instagram (6 minutes)

The brand's official Instagram (India account if there is one). Followers, total posts, posts in the last 30 days,
likes and comments on the 12 most recent posts (median likes of the brand's own posts), creator collaborations in
the last 90 days (count, up to 5 handles). If Instagram asks you to log in, record what is visible and move on.

## Part 5: The brand's website (6 minutes)

Its own website for India. If it sells online: number of products (Shopify: `<site>/products.json`), sold-out count
on the first two pages, sale banner and typical discount %, checkout terms (COD, COD fee, free-shipping threshold)
**without placing an order**; empty the cart afterwards. Owner company from the footer or policy pages.

## Part 6: Cerebro on the first hero - SKIP (done by API, 8 Dec)

Helium 10 > Cerebro, amazon.in, enter **only the first ASIN** of `hero_asins`, Get Keywords, no filters,
**Export > CSV** (must include Keyword Phrase, Search Volume, Organic Rank, Sponsored Rank). Name it `A01_<ASIN>.csv`
if the browser can rename; otherwise log the download name. Before the first brand, note the Cerebro searches left
this month; stop this part when 5 are left.

## Part 7: Branded search volume - SKIP (done by API and run sheet D, 8 Dec)

Cerebro (Plus Magnet): search the `keyword`, open the "Search Volume" chart, set 3 Years, and record the **last
weekly point of each month from Sep 2025 to Nov 2025 and from Sep 2026 to Nov 2026** (6 values) and the current
search volume. If the chart offers a CSV download, use it instead.

## What to give me at the end (CSV-ready, one set per sitting)

1. `no, asin, buy_box_seller, total_ratings, avg_rating, pct_5, pct_4, pct_3, pct_2, pct_1, pooled(y/n), recent_read,
   critical_read, problems_in_critical, problems_in_recent, damaged, defect, smaller_missing, wrong_used, safety,
   service, top_complaints, customers_say`
2. `no, seller, period, positive_pct, neutral_pct, negative_pct, ratings`
3. `no, active_ads, started_last_30d, platforms, links_to, example_themes`
4. `no, handle, followers, total_posts, posts_last_30d, avg_likes_12, median_likes_own, avg_comments_12,
   creator_collabs_90d, creator_handles`
5. `no, site, owner_company, products, sold_out_first_2_pages, sale_banner, typical_discount_pct, cod_available,
   cod_fee, free_shipping_threshold`
6. (skip - done) Cerebro CSVs (zip) + `no, asin, file, keywords, searches_left_after`
7. (skip - done) `no, keyword, current_sv, 2025-09, 2025-10, 2025-11, 2026-09, 2026-10, 2026-11, note`
8. `audit_resume_notes.md`: where you stopped, anything you could not do and why.
