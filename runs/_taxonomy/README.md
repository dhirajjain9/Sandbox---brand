# Amazon India category tree (from Keepa)

`keepa_in_tree.jsonl`: one line per Amazon.in browse node under the home-related branches, pulled with
Keepa category_lookup (domain "in"). Fields: catId, name, parent, depth, path, productCount, brandCount,
isBrowseNode, avgBuyBoxPrice, childCategoryIds. `frontier.json`: node IDs still to look up (resume from it).
This tree is the base of our category taxonomy (sub-category = Amazon node; quick commerce and Master File
labels map onto it).

## Standard category tree (`python -m pipeline.taxonomy build`)

Amazon India's tree is the backbone; Black Box leaves and quick-commerce products are placed on it. Outputs here:
`tree.csv` (one row per node: group = depth-1 branch, subcategory = depth 2, category = depth 3), `leaf_map.csv`
(Black Box leaf -> node, match_type, reason when not placed), `qcom_on_tree.csv` (quick-commerce products with node and
Sep-Oct 2026 avg monthly sales, Rs lakh), `overlaps.csv` (candidate leaf merges), `review_table.csv` (sign-off table),
`qcom_unplaced.csv` and `gaps.csv` (sales not on the tree). `keepa_asin_paths.csv` caches ASIN -> Keepa category tree from
the Product Finder exports in data/raw/keepa (refresh with `--refresh-keepa`). Spot check: `python -m pipeline.taxonomy check`.
