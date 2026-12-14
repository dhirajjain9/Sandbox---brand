# Audit sprint: Claude in Chrome run sheet for the 33 audit brands (star splits, Meta ads, Instagram)

Set 14 Dec 2026. A short version of `audit_runsheet.md`, for the two checks that are under-measured:
Customer Quality (only 20-35% measured) and Demand Durability (61%). About **18 minutes a brand, ~10 hours for all 33**.

Give Claude in Chrome this file and `audit_sprint_list.csv` (325 rows: no, brand, hero, asin, url, title_hint;
A01-A33, 10 heroes each, 5 for one brand). Amazon.in open; Instagram signed in if possible (not required).

What it fills: **9a** share of 1-2 star ratings (Part 1), **5d** active Meta ads (Part 2), **6d / 6e / 6f** Instagram
followers, engagement and creator collaborations (Part 3).
Not in this sprint: review reads (9b), seller pages (9d is done by Keepa), websites, Cerebro, branded search.

**Amazon pages are blocked for Claude in Chrome (since ~5 Dec 2026): run Parts 2 and 3 for all brands first,
then try Part 1 route B (Helium 10 Review Insights).** If Amazon opens again, Part 1 as written works.

Order: A01-A10 first, then A11-A33. Save the three output files after every brand (append rows), so a sitting can stop anywhere.

---

You are collecting public, outside-in information about well-known home brands for a brand evaluation. Work
read-only: do not post, follow, like, comment, message, add to cart or change any account setting. Do not guess
numbers: if something is not shown, write `not shown`. If a site asks for a login you do not have, record what is
visible and move on. Marketplace: **Amazon India (.in)**.

For each brand (`no`) in `audit_sprint_list.csv`, in order:

## Part 1: Amazon.in star split, every hero (about 8 minutes a brand)

For each of the brand's rows, open the `url`. Scroll to the customer reviews box and record:
- total ratings, average rating (stars), and the **% for 5, 4, 3, 2 and 1 star** as shown on the bars;
- `pooled` = `y` if the page says the ratings cover several variants or sizes (many listings share one pool), else `n`;
- `sold_by` = the "Sold by" name next to Add to Cart (or `not shown`);
- `page_status` = `ok`, `unavailable` (page says currently unavailable but ratings show), or `missing` (page not found / no ratings).

Do **not** read reviews in this sprint.

### Part 1, route B: Helium 10 Review Insights (use this while Claude in Chrome cannot open Amazon pages)

Since about 5 Dec 2026 Claude in Chrome refuses every Amazon page, so do Parts 2 and 3 first, then try this.
Helium 10 opens normally.

1. **Test on one product first:** in Helium 10 open **Review Insights**, marketplace **Amazon India (.in)**,
   enter `B0D14BB5XY` (Philips air fryer), run it. Check, and report back before going further:
   - does it accept amazon.in?
   - does it show the **star split** (% or counts for 5, 4, 3, 2, 1 star) and the total ratings?
   - does it cost a usage credit per ASIN, and how many are left this month?
   If any answer is no, or credits are too few for 325 products, stop route B and say so.
2. If the test works, do every row of `audit_sprint_list.csv` the same way and fill `sprint_stars.csv` as in
   Part 1, with `sold_by` = `not shown` (Review Insights does not show it) and `page_status` = `h10`.
   If it shows counts instead of percentages, write the counts in the pct columns and set `pooled` = `counts`;
   I will convert them.
3. If Review Insights also groups review complaints (damage, defect, missing parts, wrong item), note the top
   3 per product in a `note` column at the end of the row. That helps 9b later; it is optional.
4. Stop when Helium 10 shows a usage limit; note the last row done.

Do not change any Helium 10 settings, trackers or lists.

## Part 2: Meta Ad Library (about 4 minutes a brand)

Open `https://www.facebook.com/ads/library/`, Country **India**, Ad category **All ads**, search the brand name and pick
the brand's own page from the suggestions (not a reseller). Record:
- `page_name` you picked; `active_ads` (the "~N results" count for active ads); `started_last_30d` (how many active ads
  started on or after 14 Nov 2026, counting from the cards; write `30+` if more than 30);
- `platforms` (Facebook, Instagram, Messenger, Audience Network); `links_to` (Amazon, own website, quick commerce, other);
- if no page or no ads: `active_ads` = 0 and say why in `note`.

## Part 3: Instagram (about 6 minutes a brand)

Find the brand's **official** Instagram (the India account if there is one; verified tick or link from its website).
Record:
- `handle`, `followers` (exact number from the profile; convert "1.2M" to 1200000 only if no exact count shows and set `followers_rounded` = `y`), `total_posts`;
- `posts_last_30d` (posts dated on or after 14 Nov 2026);
- for the **12 most recent posts made by the brand itself** (skip pinned posts older than 90 days and reposts):
  likes and comments of each, as `likes/comments` separated by `;` (e.g. `1520/34;890/12;...`); write `hidden` where likes are hidden;
- `creator_collabs_90d`: posts in the last 90 days (since 15 Sep 2026) that are collaborations with creators or influencers
  (Collab posts with two handles, "paid partnership" label, or posts that tag and feature a creator); count them and
  list up to 5 handles in `creator_handles`.
If Instagram blocks the profile without login, record what the profile header shows and set `note` = `login wall`.

---

## Output: three CSV files (append rows brand by brand)

Save in `data/raw/audit/sprint/` (or hand them to me in chat if you cannot save files):

1. `sprint_stars.csv`
   `no,brand,hero,asin,total_ratings,avg_rating,pct_5,pct_4,pct_3,pct_2,pct_1,pooled,sold_by,page_status`
2. `sprint_meta.csv`
   `no,brand,page_name,active_ads,started_last_30d,platforms,links_to,note`
3. `sprint_instagram.csv`
   `no,brand,handle,followers,followers_rounded,total_posts,posts_last_30d,posts_12,creator_collabs_90d,creator_handles,note`

Percentages as plain numbers (`72`, not `72%`). One row per hero in file 1; one row per brand in files 2 and 3.

## After the run (for me)

`python -m pipeline.audit_sprint` turns the three files into 9a, 5d, 6d, 6e, 6f per brand
(`runs/_brand_screen/audit_sprint_metrics.csv`), which `python -m pipeline.brand_screen_bulk` reads; then
`python -m pipeline.build_dashboard`. Rules (the full screen's): 9a = rating-weighted share of 1-2 star ratings over the
heroes (a shared rating pool counted once); 5d = active Meta ads; 6d = followers; 6e = (median likes + median comments
of the 12 own posts) / followers; 6f = creator collaborations in 90 days.
