# Category tree (set by the user, 4 Dec 2026)

Built by `python -m pipeline.category_tree` (tree itself = `TREE` in `pipeline/category_tree.py`).

**Levels:** 4 super-categories (Kitchen & Dining, Home Appliances, Furnishings, Home Improvement & Decor) > 27 categories > 137 sub-categories. The sub-categories are our 123 Black Box
sub-categories (waves 1-4) plus 14 planned in wave 6. Sub-category is the working unit: Radar scores, brand pulls and
quick commerce all attach there.

| File | What |
|---|---|
| `tree.csv` | one row per sub-category: super, category, status, Amazon / Blinkit / Zepto / Instamart Rs Cr a month, team sub-categories linked |
| `categories.csv`, `super_categories.csv` | the same rolled up, with the quick-commerce aisles feeding each category |
| `team_subcategory_map.csv` | all 281 sub-categories of the team's Amazon map (CH dashboard, 'Sub Categories Updated') placed on the tree: covered (revenue in our pulls, with split), not pulled, wave 6, out of scope |
| `qcom_aisle_map.csv` | every Blinkit / Zepto / Instamart aisle (72): sales, % placed on the tree, main category, split across categories |
| `qcom_products.csv.gz` | product-level placement (product -> Amazon leaf -> sub-category -> category -> super) |
| `team_subcategories.csv` | the team's map as read from the workbook |

**How the links work.** Team sub-category -> ours: each Amazon listing in our pulls carries its Amazon category
path; a team sub-category goes to the sub-category of ours that holds most of its revenue (split shown when it is
spread). Names with no revenue in our pulls are placed by hand (`MANUAL`). Quick commerce: product -> Amazon leaf
(qcom_to_amazon matcher) -> our sub-category (as in the Radar, with its name rules); aisles are summarised from
their products.

**Amazon figures** are Black Box 30-day revenue to ~26 Nov (festive), our pulls (listings selling 5-50+ a month by
sub-category). **Quick commerce** is the Sep-Oct 2026 monthly average.
