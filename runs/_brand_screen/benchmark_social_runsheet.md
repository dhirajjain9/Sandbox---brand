# Benchmark brands: Claude in Chrome run sheet for Meta ads and Instagram (3 brands)

Set 17 Dec 2026. Three benchmark brands added this week have no Meta or Instagram readings yet: **S38 haus & kinder,
S39 Trident (incl. myTrident), S40 Scotch-Brite**. Same steps and columns as `swing_social_runsheet.md`; about 7 minutes
a brand, ~20 minutes in all.

Give Claude in Chrome this file and `swing_social_list.csv` (rows S38-S40). Instagram signed in if possible (not required).
No Amazon pages are needed. **Append** the rows to the existing `swing_meta.csv` and `swing_instagram.csv` (do not
overwrite the 37 rows already there).

---

You are collecting public, outside-in information about home brands for a brand evaluation. Work read-only: do not
post, follow, like, comment, message or change any account setting. Do not guess numbers: if something is not shown,
write `not shown`. If a site asks for a login you do not have, record what is visible and move on.

**Pick the right brand.** Use `product_hint` and `top_sub_category` to confirm a page or account is this brand:
- S38 haus & kinder: the Indian home-textiles brand (bedsheets, comforters); not any German or kids' brand of a similar name.
- S39 Trident (incl. myTrident): Trident Group's home textiles (towels, bedsheets). Record the main Trident home-textiles
  page/account; if myTrident has its own Meta page or Instagram, record it in `note` with its numbers (we score the two
  as one company). Not Trident gum or Trident Hotels.
- S40 Scotch-Brite: 3M India's Scotch-Brite cleaning brand (mops, scrub pads). Use the Scotch-Brite India page/account;
  if only a global or 3M India account exists, use it and say so in `note`.
If you cannot find a page or account you are confident is the brand, leave the numbers blank, write `not found` in
`page_name` / `handle` and say what you checked in `note`. A blank is better than a wrong match.

For each brand S38, S39, S40 in `swing_social_list.csv`, in order:

## Part 1: Meta Ad Library (about 3 minutes a brand)

Open `https://www.facebook.com/ads/library/`, Country **India**, Ad category **All ads**, search the brand name and pick
the brand's own page from the suggestions (not a reseller). Record:
- `page_name` you picked; `active_ads` (the "~N results" count for active ads); `started_last_30d` (how many active ads
  started on or after 17 Nov 2026, counting from the cards; write `30+` if more than 30);
- `platforms` (Facebook, Instagram, Messenger, Audience Network); `links_to` (Amazon, own website, quick commerce, other);
- if the brand's page exists but runs no ads: `active_ads` = 0 and say so in `note`;
- if no page can be confirmed: `page_name` = `not found`, `active_ads` blank.

## Part 2: Instagram (about 4 minutes a brand)

Find the brand's **official** Instagram (the India account if there is one; verified tick, or linked from its website or
Amazon store). Record:
- `handle`, `followers` (exact number from the profile; convert "1.2M" to 1200000 only if no exact count shows and set
  `followers_rounded` = `y`, else `n`), `total_posts`;
- `posts_last_30d` (posts dated on or after 17 Nov 2026);
- for the **12 most recent posts made by the brand itself** (skip pinned posts older than 90 days and reposts):
  likes and comments of each, as `likes/comments` separated by `;` (e.g. `1520/34;890/12;...`); write `hidden` where
  likes are hidden;
- `creator_collabs_90d`: posts in the last 90 days (since 18 Sep 2026) that are collaborations with creators or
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

One row per brand in each file; `no` = S38-S40 exactly as in the list. Plain numbers (no commas, no `%`).

## After the run (for me)

`python -m pipeline.audit_sprint` reads both files (mapped to brand keys via `swing_social_list.csv`) and gives 5d, 6d,
6e, 6f to these brands, by the full screen's rules: 5d = active Meta ads; 6d = followers; 6e = (median likes + median
comments of the 12 own posts) / followers; 6f = creator collaborations in 90 days. Then
`python -m pipeline.brand_screen_bulk` and `python -m pipeline.build_dashboard`. Blanks stay blank (not 0).
