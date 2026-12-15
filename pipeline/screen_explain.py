"""Plain-language text for the brand screen (dashboard #/scores: column help and the per-brand "why" panel).

Everything here is wording only; the numbers come from the template (pipeline/templates/screen_scoring_inputs.csv)
and rescore.CHECKS, so the panel reproduces the brand's scores exactly.
"""

# the six checks: (plain one-liner, what a high score means)
CHECKS = {
    "SKU Spikiness": "Does the brand have several strong products, or does it live on one lucky hit? "
                     "High = many products selling well and growing faster than their categories.",
    "Demand Durability": "Will people keep buying it? High = products that have sold well for a long time, "
                         "with buyers searching for the brand by name and not just responding to ads.",
    "Qcomm Traction": "How well it sells on Blinkit, Zepto and Instamart. High = listed on all three, in stock, "
                      "with several products and a real share of its aisle.",
    "Customer Quality Signal": "Are buyers happy? High = few 1-2 star ratings, few complaints about damage or defects, "
                               "ratings above the category average. A must-clear gate.",
    "Pricing Power": "Can it sell without heavy discounting? High = small discounts, few deal days, prices at or above "
                     "the category, and it controls its own Buy Box. A must-clear gate.",
    "Concentration Risk": "Is the business spread out or hanging on a few listings? High = sales spread over many "
                          "products and channels, and few copycat listings.",
}

MODULES = {
    "M2": "Hero products", "M3": "Growth", "M4": "Staying power", "M5": "Paid dependence", "M6": "Brand pull",
    "M7": "Quick-commerce reach", "M8": "Quick-commerce sell-through", "M9": "Customer quality", "M10": "Discounting",
    "M11": "Price position", "M12": "Spread of sales", "M13": "Copycats",
}

# id: (plain label, plain explanation, format, where it comes from when blank)
# formats: n count, pct share, pp growth points, mo months, x ratio, st stars, rank, k big count, rs rupees
INPUTS = {
    "2a": ("Hero products", "Product families with 500+ ratings that sell 300+ a month. More = more proven winners.", "n", ""),
    "2b": ("Fast-growing products", "Products (300+ a month) growing 50%+ a year, or beating their category by 50%+ over 90 days for young brands.", "n", ""),
    "3a": ("Growth vs category", "How much faster the top 10 products grow than their categories (0.10 = 10 points faster).", "pp", ""),
    "3b": ("Sales-rank change, year on year", "Whether the hero products rank better on Amazon than a year ago. Positive = climbing.", "pp", "Keepa history (running)"),
    "3c": ("Search rank on category keywords", "Where the hero shows up on Amazon for the 25 biggest category searches. Lower = easier to find.", "rank", "Cerebro (Chrome run sheet C)"),
    "3d": ("Newly launched share", "Share of the top 10 products launched in the last year. Some new launches = a brand still building.", "pct", ""),
    "4a": ("Months in the top 100", "Of the last 12 months, how many the hero products held a top-100 rank in their sub-category.", "mo", "Keepa history (running)"),
    "4b": ("Age of top products", "Median age of the top 10 products. Older products still selling = lasting demand.", "mo", ""),
    "4c": ("Brand growth vs category", "The whole brand's year-on-year growth minus its categories' growth.", "pp", ""),
    "5a": ("Amazon ad dependence", "Share of the search traffic it shows up for that comes through paid ads. Lower = sells on its own merit.", "pct", "Cerebro (Chrome run sheet C)"),
    "5b": ("Quick-commerce sponsored placements", "Share of its quick-commerce placements that are paid.", "pct", "full screen only"),
    "5c": ("Quick-commerce ad share", "Share of its quick-commerce visibility that is ads rather than organic.", "pct", ""),
    "5d": ("Active Meta ads", "Ads running on Facebook / Instagram. Fewer = less reliance on paid reach.", "n", "Chrome (Meta Ad Library)"),
    "5e": ("Paid web traffic", "Share of website visits from paid ads.", "pct", "full screen only"),
    "6a": ("Branded search trend", "Growth in people searching Amazon for the brand's name, this festive season vs last.", "pp", "Branded search (Chrome run sheet D)"),
    "6b": ("Website visits", "Monthly visits to the brand's own website.", "k", "full screen only"),
    "6c": ("Website visit growth", "Growth in website visits.", "pp", "full screen only"),
    "6d": ("Instagram followers", "Followers on the brand's Instagram.", "k", "Chrome (Instagram)"),
    "6e": ("Instagram engagement", "Likes and comments per follower on its own posts.", "pct", "Chrome (Instagram)"),
    "6f": ("Creator collaborations", "Posts with creators in the last 90 days.", "n", "Chrome (Instagram)"),
    "7a": ("Quick-commerce platforms", "How many of Blinkit, Zepto, Instamart sell it (of 3).", "n", ""),
    "7b": ("Dark-store reach", "Share of dark stores that list it (GobbleCube DS Listing %, Sep-Nov 2026, weighted by its quick-commerce sales across platforms).", "pct", "GobbleCube (Chrome pull)"),
    "7c": ("In stock", "How often it is in stock where listed.", "pct", ""),
    "7d": ("Products per platform", "How many of its products each quick-commerce platform carries.", "n", ""),
    "7e": ("Light products", "Share of units weighing 3 kg or less (easy for quick commerce).", "pct", ""),
    "8a": ("Restocks", "How often its slots are restocked each week.", "x", "full screen only"),
    "8b": ("Quick-commerce search rank", "Its typical best organic position on the top quick-commerce keywords of its categories (Oct-Nov 2026, all cities; not in the top 20 = 21). Lower is better.", "rank", "GobbleCube (Chrome pull)"),
    "8c": ("Quick-commerce category share", "Its share of sales in the quick-commerce aisles it sells in.", "pct", ""),
    "9a": ("1-2 star ratings", "Share of ratings that are 1 or 2 stars. Lower = happier buyers. Where no star split was read, estimated from the average rating of the top 10 products (fitted on 39 Amazon star splits from the full screens; about 1-2 points off per brand).", "pct", "Amazon star splits; else estimated from rating"),
    "9b": ("Product problems", "Share of buyers reporting damage, defects, missing parts or wrong items.", "pct", "Chrome (Amazon reviews)"),
    "9c": ("Rating vs category", "Its average star rating minus its categories' average (0.1 = a tenth of a star better).", "st", ""),
    "9d": ("Seller complaints", "1-3 star share of the brand's own seller (Keepa, 90 days, neutral included) vs the category's typical seller (1 = typical).", "x", "Keepa (brand-owned seller)"),
    "9e": ("COD fee", "Cash-on-delivery fee on its own website.", "rs", "Chrome (website)"),
    "10a": ("Discount vs list price", "Average discount off the list price on Amazon. Lower = less price-cutting.", "pct", "Keepa (Chrome / API)"),
    "10b": ("Deal days a month", "Days a month the hero products sell at 10%+ below their usual price.", "n", "Keepa history (running)"),
    "10c": ("Website sales", "Site-wide sales on its own website in the last 90 days.", "n", "Chrome (website)"),
    "10d": ("Website sale discount", "Typical discount during website sales.", "pct", "Chrome (website)"),
    "10e": ("Quick-commerce discount", "Discount off MRP on quick commerce.", "pct", ""),
    "10f": ("Sale-day lift", "How much better the hero ranks on deal days than normal days. Lower = sells without deals.", "x", "Keepa history (running)"),
    "11a": ("Price vs category", "Its average selling price vs its sub-categories' average (1.2 = 20% dearer).", "x", ""),
    "11b": ("Own Buy Box", "Share of its Amazon sales where its main seller holds the Buy Box.", "pct", ""),
    "11c": ("Sellers per listing", "Sellers competing on each listing. Fewer = more control over price.", "x", ""),
    "11d": ("Quick-commerce vs Amazon price gap", "Price difference between quick commerce and Amazon.", "pct", "not scored in bulk (pack sizes differ)"),
    "12a": ("Top listing share", "Share of Amazon sales from its single biggest listing. Lower = less risk.", "pct", ""),
    "12b": ("Top 3 listings share", "Share of Amazon sales from its 3 biggest listings.", "pct", ""),
    "12c": ("Biggest channel share", "Share of sales from its biggest channel (Amazon or quick commerce).", "pct", ""),
    "12d": ("Website catalogue", "Products on its own website.", "n", "Chrome (website)"),
    "12e": ("New products, last 90 days", "Product families launched in the last 90 days.", "n", ""),
    "13a": ("Copycat listings", "Other brands' near-identical listings per hero product (same sub-category, price within 25%, similar title).", "x", ""),
}

# dashboard column headers
COLUMNS = {
    "Brand": "The brand and which list it is on: Target (our extraction list), Established / Listed / Roll-up (excluded "
             "from the target list), or Not on our lists (big benchmark brands).",
    "Category": "Where its Amazon sales sit on our category tree. '2 categories' = 10%+ of sales in each; the score covers the whole brand.",
    "Amazon": "Amazon home sales a month (Helium 10 estimate, 30 days, festive season), and how many listings.",
    "Quick comm.": "Blinkit + Zepto + Instamart sales a month at selling price (Sep-Oct average).",
    "Met": "How many of the six checks score 60 or more. FIT needs 4+ and both gates.",
    "Verdict": "FIT = both gates (Customer quality, Pricing power) at 60+ and at least 4 of the 6 checks at 60+. "
               "Click a row to see why.",
    "Check coverage": "Under each check score: the share of that check's inputs (by weight) we measured for the brand. 70%+ = trust it; 40-70% = indicative; under 40% (red) = rough signal.",
    "Coverage": "Share of the model's inputs (by weight) we could measure for this brand. The rest need a full screen "
                "or are still being pulled; low coverage = treat the verdict as provisional.",
}
