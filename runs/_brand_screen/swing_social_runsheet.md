# Swing brands: Claude in Chrome run sheet for Meta ads and Instagram (37 brands)

Set 15 Dec 2026. These are the bulk-screen brands whose verdict turns on **Demand Durability**: its score is within
10 points of the 60 bar, and crossing the bar would flip the brand between FIT and NO FIT. Today that check is only
~44% measured for a typical brand; Meta ads and Instagram fill the missing part. (38 brands qualify; MILTON was in
the audit sprint and already has readings, so 37 here.)

About **6-7 minutes a brand, ~4 hours for all 37**. Same steps and columns as Parts 2 and 3 of `audit_sprint_runsheet.md`.

Give Claude in Chrome this file and `swing_social_list.csv` (37 rows: no S01-S37, key, brand, tag, verdict_now,
demand_durability_now, amazon_lakh_month, top_sub_category, product_hint). Instagram signed in if possible (not required).
No Amazon pages are needed.

Order: S01 to S37 (largest Amazon sales first). Save both output files after every brand (append rows), so a sitting
can stop anywhere.

---

You are collecting public, outside-in information about home brands for a brand evaluation. Work read-only: do not
post, follow, like, comment, message or change any account setting. Do not guess numbers: if something is not shown,
write `not shown`. If a site asks for a login you do not have, record what is visible and move on.

**Pick the right brand.** Several names are common words or shared with other businesses. Use `product_hint` and
`top_sub_category` (what the brand sells on Amazon) to confirm a page or account is this brand. Watch especially:
- S11 Titan: the Titan watches/clocks company (Titan Company); use its main India page/account and note in `note`
  that it covers watches, not only clocks.
- S12 Larah: Larah by Borosil (opalware dinner sets); a separate page from Borosil if one exists, else Borosil's, noted.
- S15 Treo: Treo by Milton (glass lunch boxes, storage).
- S23 Boss: BOSS kitchen appliances (hand blenders), not Hugo Boss.
- S26 Anchor: Anchor by Panasonic (electricals), not Anchor butter or other Anchor brands.
- S31 Krishna Furniture: sells on Amazon as Krishna Wood Decor (sheesham sofas).
- S32 Only Mat: sells as Onlymat (doormats).
- S34 Tombow: Tombow (Japanese stationery); use an India account if any, else the global one, noted.
- S18 Mortein: Reckitt's Mortein India.
- S07 NUUK: NUUK home appliances (India).
If you cannot find a page or account you are confident is the brand, leave the numbers blank, write `not found` in
`page_name` / `handle` and say what you checked in `note`. A blank is better than a wrong match.

For each brand (`no`) in `swing_social_list.csv`, in order:

## Part 1: Meta Ad Library (about 3 minutes a brand)

Open `https://www.facebook.com/ads/library/`, Country **India**, Ad category **All ads**, search the brand name and pick
the brand's own page from the suggestions (not a reseller). Record:
- `page_name` you picked; `active_ads` (the "~N results" count for active ads); `started_last_30d` (how many active ads
  started on or after 15 Nov 2026, counting from the cards; write `30+` if more than 30);
- `platforms` (Facebook, Instagram, Messenger, Audience Network); `links_to` (Amazon, own website, quick commerce, other);
- if the brand's page exists but runs no ads: `active_ads` = 0 and say so in `note`;
- if no page can be confirmed: `page_name` = `not found`, `active_ads` blank.

## Part 2: Instagram (about 4 minutes a brand)

Find the brand's **official** Instagram (the India account if there is one; verified tick, or linked from its website or
Amazon store). Record:
- `handle`, `followers` (exact number from the profile; convert "1.2M" to 1200000 only if no exact count shows and set
  `followers_rounded` = `y`, else `n`), `total_posts`;
- `posts_last_30d` (posts dated on or after 15 Nov 2026);
- for the **12 most recent posts made by the brand itself** (skip pinned posts older than 90 days and reposts):
  likes and comments of each, as `likes/comments` separated by `;` (e.g. `1520/34;890/12;...`); write `hidden` where
  likes are hidden;
- `creator_collabs_90d`: posts in the last 90 days (since 16 Sep 2026) that are collaborations with creators or
  influencers (Collab posts with two handles, "paid partnership" label, or posts that tag and feature a creator); count
  them and list up to 5 handles in `creator_handles`.
If Instagram blocks the profile without login, record what the profile header shows and set `note` = `login wall`.
If no official account can be confirmed: `handle` = `not found`, numbers blank.

---

## Output: two CSV files (append rows brand by brand)

Save in `data/raw/audit/swing/` (or hand them to me in chat if you cannot save files):

1. `swing_meta.csv`
   `no,brand,page_name,active_ads,started_last_30d,platforms,links_to,note`
2. `swing_instagram.csv`
   `no,brand,handle,followers,followers_rounded,total_posts,posts_last_30d,posts_12,creator_collabs_90d,creator_handles,note`

One row per brand in each file; `no` = S01-S37 exactly as in the list. Plain numbers (no commas, no `%`).

## After the run (for me)

`python -m pipeline.audit_sprint` reads both files (mapped to brand keys via `swing_social_list.csv`) and gives 5d, 6d,
6e, 6f to these brands, by the full screen's rules: 5d = active Meta ads; 6d = followers; 6e = (median likes + median
comments of the 12 own posts) / followers; 6f = creator collaborations in 90 days. Then
`python -m pipeline.brand_screen_bulk` and `python -m pipeline.build_dashboard`. Blanks stay blank (not 0).
