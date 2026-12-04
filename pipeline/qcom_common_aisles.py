"""Common aisles: one shelf list that lines Blinkit, Zepto and Instamart up product by product.

The platforms' own aisles do not line up (Blinkit's "Appliances" holds trimmers, hair dryers, massagers, ink cartridges
and egg boilers; Instamart gives personal-care appliances their own aisle; Zepto splits kitchen into nine aisles).
So every product gets a common aisle from what it is, not from where a platform shelved it:

  1. our category tree, where the matcher placed it (product -> Amazon leaf -> sub-category / category);
  2. otherwise name rules (NONHOME_RULES first, then HOME_RULES into a tree category);
  3. otherwise the platform aisle's default: an out-of-scope aisle's non-home shelf (AISLE_NONHOME), or the tree
     category that holds at least DOMINANT of the aisle's placed sales (Pooja Needs -> Pooja);
  4. otherwise "Other home products" (or "Other, not home" for out-of-scope aisles).

Home rules and aisle defaults feed the tree itself (category-only links, written by category_tree), so the Categories
page, the category-level Radar and the Quick commerce page keep one total. Products the matcher called out of scope
only get non-home shelves.
"""
import re

import numpy as np
import pandas as pd

OTHER_HOME = "Other home products"
OTHER_NONHOME = "Other, not home"
DOMINANT = 0.70

# non-home shelves (not on our tree); checked first so "yoga mat" never becomes a floor mat
NONHOME_RULES = [
    ("Personal Care Appliances", r"trimmer|shaver|hair ?dryer|dryer brush|straightener|curler|air ?wrap|air ?styler|multi-?styler|"
                                 r"epilator|facial steamer|vaporizer|blackhead|wax heater|grooming|volumi[sz]er|hair styler|body groomer"),
    ("Health & Wellness", r"massager|massage gun|heating pad|hot water bag|heat belt|menstrual|period pain|weighing machine|body fat|bmi|"
                          r"\btens\b|knee (support|cap)|ankle support|wrist (brace|support|strap)|orthop|back support|wedge.{0,10}cushion|"
                          r"neck pillow|hot ?/ ?cold pack|posture corrector|nebuli[sz]er|thermometer|pulse oximeter|bp monitor"),
    ("Sports & Fitness", r"shuttle ?cock|badminton|racket|racquet|football|cricket|\bbat\b|dumbbell|kettlebell|yoga (mat|block)|"
                         r"resistance (band|tube)|skipping|jump rope|pull ?up bar|hand ?grip|gym gloves|arm sleeves|swimming|goggles|"
                         r"push ?up|shaker|pickleball|paddle|ab roller|skates?|cycling gloves|table tennis|carrom|chess"),
    ("Bags, Luggage & Travel", r"trolley bag|trolley|rucksack|backpack|duffle|duffel|waist bag|school bag|sling bag|laptop bag|"
                               r"packing cubes?|travel (bag|pouch|kit)|toiletry (pouch|bag|kit)|cosmetic pouch|luggage|suitcase|tote bag"),
    ("Electronics & Accessories", r"charger|adapter|adaptor|cable\b|power ?bank|microphone|\bmic\b|tripod|gimbal|wi-?fi|router|"
                                  r"range extender|cartridge|printer|instax|camera|controller|gaming|playstation|"
                                  r"memory card|hard dis[kc]|\bssd\b|\bhdd\b|tf card|micro ?sd|pen ?drive|dual drive|flash drive|\bups\b|"
                                  r"car mount|mobile holder|mouse|keyboard|earphone|earbuds|headphone|neckband|bluetooth speaker|"
                                  r"smart ?watch|projector(?! lamp)|selfie stick|\\bring light|batter(y|ies)"),
    ("Automotive & Cycling", r"tyre inflator|tire inflator|bike chain|car (wash|shampoo|perfume|freshener|cover)|helmet|cycle lock|"
                             r"bike cover|car duster"),
    ("Clothing, Footwear & Rainwear", r"rain ?suit|raincoat|umbrella|socks|slipper|flip ?flop|t-?shirt|\bcap\b|"
                                      r"jacket|shoes?\b(?! rack)|sandals"),
    ("Toys & Kids", r"\btoy|plush|teddy|puzzle|building blocks|play ?set|kids (game|toy)|board game|slime|doll"),
    ("Stationery & Crafts", r"\bpens?\b|pencil|notebook|diary|sketch|crayon|(permanent|whiteboard|board|paint|sketch) markers?|highlighter|stapler|sticky notes|craft paper|"
                            r"geometry box"),
    ("Jewellery & Accessories", r"bracelet|pendant|necklace|earrings|\bring\b(?! light)"),
    ("Fresh Flowers & Bouquets", r"bouquet|carnations?|orchid|\broses\b(?! quartz)|gerbera|lilies"),
]

# home products we chose not to pull on Amazon (HPC household supplies): a common shelf, not on the tree
HOME_CARE = "Home care liquids (not pulled)"
HOME_CARE_RX = (r"cleaner|cleaning (spray|liquid)|degreaser|wd-? ?40|naphthalene|detergent|dish ?wash|air freshener|"
                r"room freshener|repellent|mosquito (coil|liquid|spray)|insect killer|fabric conditioner|disinfectant")

# home shelves: name -> our tree category (only for products the matcher could not place)
HOME_RULES = [
    ("Pooja", r"diya batti|batti|wicks?\b|puja ghee|pooja ghee|matchbox|betel|supari|\bmoli\b|kalawa|haldi|turmeric whole|camphor|"
              r"kapoor|coconut with husk|bel ?patra|marigold|lotus flower|flower mix|banana leaves|rose water|mango (wood|bark)|"
              r"\bpuja\b|\bpooja\b|havan|samagri|agarbatti|dhoop|rudraksha|rose quartz|gangajal|kumkum|roli|chandan|"
              r"janeu|mauli|button roses|loose flowers|garland|toran|deepa\b|panchdeep"),
    ("Festive, Party & Gifting", r"party popper|confetti|sash|cake (stick )?candle|birthday|balloon|banner|backdrop|party (prop|hat)|"
                                 r"gift set|gift box|hamper|rakhi|festive decor"),
    ("Cooking & Beverage Appliances", r"egg boiler|egg cooker|moka pot|coffee maker|kettle|induction|sandwich maker|toaster|"
                                      r"air fryer|curd maker|yogurt maker"),
    ("Food Prep Appliances", r"mixer grinder|blender|hand mixer|coffee grinder|nutribullet|electric (vegetable )?chopper|electric juicer"),
    ("Floor & Garment Care", r"garment steamer|steam iron|\biron\b|vacuum|pressure washer"),
    ("Air & Water Purification", r"humidifier|purifier"),
    ("Fans, Heating & Cooling", r"\bfan\b|heater|geyser|air cooler"),
    ("Household Consumables & Waste", r"zip ?lock|"
                                      r"chopsticks?|stirrer|disposable|kitchen roll|tissue|toilet roll|wet wipes|garbage bag|dustbin|"
                                      r"aluminium foil|cling|butter paper|straws?\b|paper (plate|cup)|napkin|bagasse|dona\b"),
    ("Cleaning Tools", r"sponge|scrub|scotch brite|brush|broom|\bmop|duster|wiper|squeegee|cleaning cloth|microfib|"
                       r"kitchen towels?|wipe\b"),
    ("Bathroom", r"bathroom|hand jet|health faucet|shower|soap (dish|holder|dispenser)|toilet|bath stool|posture stool|bath mug|"
                 r"plunger"),
    ("Kitchen Tools", r"knife|sieve|chalni|coconut opener|juicer|skewer|cutting board|chopping board|serving board|sealer clip|"
                      r"dispenser pump|water dispenser|peeler|grater|ladle|spatula|\btongs?\b|\\bwhisks?\\b|strainer|opener|kitchen tool"),
    ("Bottles, Flasks & Lunch Boxes", r"thermo|thermal bottle|flask|bottle|lunch box|tiffin|sipper"),
    ("Home Decor", r"diffuser|aroma oil|essential oil|dry flower|showpiece|wall decor|figurine|vase|photo frame|clock|candle|"
                   r"artificial (flower|plant)|scented"),
    ("Cookware & Bakeware", r"milk pan|milk boiler|\bpan\b|kadai|kadhai|tawa|cake mou?ld|mou?ld|pressure cooker|cooker|cookware|"
                            r"baking|idli|steamer pot"),
    ("Tableware & Drinkware", r"tea cup|cup set|\bmugs?\b|plates?\b|bowls?\b|glass(es)?\b|tumbler|cutlery|spoon|dinner set|serving"),
    ("Lighting", r"string light|rice light|fairy light|projector lamp|led lamp|night lamp|\blamp\b|bulb|led strip|lights?\b"),
    ("Curtains, Rugs & Covers", r"floor ?mat|kitchen mat|door ?mat|chatai|\brug\b|carpet|runner|cushion cover|sofa cover|curtain|"
                                r"seat cushion|cushion"),
    ("Bedding", r"bed ?sheet|mosquito net|pillow|blanket|dohar|comforter|quilt|mattress"),
    ("Bath & Table Linen", r"bath towel|towel|table cover|table runner|placemat"),
    ("Kitchen Storage", r"container|\bjars?\b|spice rack|masala box|canister"),
    ("Home Storage", r"organi[sz]er|storage (bag|box|basket)|under-?bed|shoe rack|hook|key holder|shelf"),
    ("Laundry & Wardrobe", r"cloth(es)? ?line|drying (stand|rack)|hanger|laundry|bungee|rope|cloth organizer|\bpegs?\b"),
    ("Hardware, Tools & Electricals", r"glue|fevi|m-seal|\btape\b|drill|tool kit|screwdriver|spike|surge|extension|switch|\block\b|"
                                      r"padlock|plug|socket|hammer|plier|wrench|ladder|paint|sealant|adhesive"),
    ("Furniture", r"folding stool|\bstool\b|chair|\btable\b(?! (cover|runner))"),
    ("Plants & Planters", r"\bplants?\b|planter|flower ?pot|plant pot|gamla"),
    ("Garden Care", r"seeds?\b|fertili[sz]er|potting mix|cocopeat|soil|watering|gardening"),
]

# platform aisles that are not home: their leftover products go to this shelf
AISLE_NONHOME = {
    "Stationery Needs": "Stationery & Crafts", "Stationery & Crafts": "Stationery & Crafts",
    "Sports & Fitness": "Sports & Fitness", "Sports & Gym": "Sports & Fitness",
    "Bags": "Bags, Luggage & Travel", "Travel And Luggage": "Bags, Luggage & Travel",
    "Clothing, Footwear & Accessories": "Clothing, Footwear & Rainwear",
    "Powerbanks Chargers Cables": "Electronics & Accessories",
    "Personal Care Appliances": "Personal Care Appliances",
}
# platform aisles that are out of scope as a whole (stationery, sports, bags, clothing, chargers, personal care, luggage)
OOS_AISLES = set(AISLE_NONHOME)
NONHOME = [n for n, _ in NONHOME_RULES]  # not home + [OTHER_NONHOME]

_NH = [(n, re.compile(r, re.I)) for n, r in NONHOME_RULES]
_HM = [(n, re.compile(r, re.I)) for n, r in HOME_RULES]


def _first(name, rules):
    for n, rx in rules:
        if rx.search(name):
            return n
    return None


def assign(p, tree_cat):
    """p: product rows with Platform, Category (platform aisle), name, method, category (tree, NaN if unplaced), sales.
    tree_cat: {tree category: super-category}. Returns p with common_aisle, common_how and (for home rescues) category."""
    p = p.copy()
    p["common_how"] = np.where(p.category.notna(), "tree (matcher)", None)
    names = p.name.fillna("").astype(str)
    oos = p.method.eq("out_of_scope")
    # dominant tree category of each platform aisle, from products the matcher placed
    placed = p[p.category.notna()].groupby(["Platform", "Category", "category"]).sales.sum()
    sh = placed / placed.groupby(level=[0, 1]).transform("sum")
    dom = sh[sh >= DOMINANT].reset_index().set_index(["Platform", "Category"]).category
    nh = pd.Series([None] * len(p), index=p.index, dtype=object)
    todo = p.category.isna()
    for i in p.index[todo]:
        n = names[i]
        r = _first(n, _NH)
        if r:
            nh[i], p.at[i, "common_how"] = r, "name rule (not home)"
            continue
        if re.search(HOME_CARE_RX, n, re.I) and not oos[i]:
            nh[i], p.at[i, "common_how"] = HOME_CARE, "name rule (home, not pulled)"
            continue
        r = _first(n, _HM)
        # the matcher's out-of-scope call stands, except household consumables and products shelved in a home aisle
        if oos[i] and r != "Household Consumables & Waste" and p.at[i, "Category"] in OOS_AISLES:
            continue
        if r:
            p.at[i, "category"], p.at[i, "common_how"] = r, "name rule"
    left = p.category.isna() & nh.isna()
    for i in p.index[left]:
        a = p.at[i, "Category"]
        if a in AISLE_NONHOME:
            nh[i], p.at[i, "common_how"] = AISLE_NONHOME[a], "aisle default (not home)"
        elif not oos[i] and (p.at[i, "Platform"], a) in dom.index:
            p.at[i, "category"], p.at[i, "common_how"] = dom[(p.at[i, "Platform"], a)], "aisle default"
        else:
            nh[i] = OTHER_NONHOME if oos[i] else OTHER_HOME
            p.at[i, "common_how"] = "unplaced"
    p["common_aisle"] = p.category.where(p.category.notna(), nh)
    resc = p.common_how.isin(["name rule", "aisle default"])
    p.loc[resc, "super_category"] = p.loc[resc, "category"].map(tree_cat)
    p.loc[resc, "link"] = "category (" + p.loc[resc, "common_how"] + ")"
    return p
