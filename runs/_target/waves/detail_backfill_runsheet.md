# Product-detail backfill (8 Dec): run sheet for Claude in Chrome

Why: the bulk brand screen gets these brands' Amazon sales from the 26 Nov API brand pulls, which kept only ASIN, units, revenue and price.
Without ratings, listing age, YoY and 90-day trend, those listings cannot be heroes, have no age, and give no growth figure (2a, 2b, 3a, 3d, 4b, 4c, 9c, 11b).
Scope: 165 brands (Target brands with 20%+ of their Amazon revenue in such rows, plus NUUK), 16,826 listings, Rs 122 Cr a month.

Method (same as the wave brand pulls): Helium 10 Black Box, Amazon India, Brand = exact name, ASIN Sales min 1; if 500 rows (capped), redo that brand alone at min 20; still capped -> price bands. Log as `detail_backfill_log.tsv` (file_no, batch, brands, asin_min, rows, note) and upload with the files. Then: amazon_brand_sales import-csv, build, brand_screen_bulk, build_dashboard.

| Batch | Brands | Listings without detail | Rs lakh a month without detail |
|---|---|---|---|
| D001 | Caresmith, EVM | 211 | 1,687 |
| D002 | Slovic | 301 | 637 |
| D003 | DesiDiya, Crosscut Furniture | 182 | 1,024 |
| D004 | CraftVatika | 505 | 424 |
| D005 | VGR | 126 | 346 |
| D006 | Jd Fresh | 432 | 344 |
| D007 | Dr Physio, Bombae | 89 | 581 |
| D008 | Jaspo | 500 | 248 |
| D009 | Winston | 36 | 217 |
| D010 | Yoho | 500 | 216 |
| D011 | Imagimake | 222 | 213 |
| D012 | Brustro | 498 | 193 |
| D013 | Oakter, NUUK, Xergy, Instacuppa, Jialto | 146 | 869 |
| D014 | Wiselife, Cruise, Daluci | 426 | 425 |
| D015 | FunBlast | 468 | 128 |
| D016 | Impulse, XECH, Flo | 315 | 365 |
| D017 | Hokipo, Homesake, Spinbot, MetaShot, Soul & Scents | 335 | 543 |
| D018 | Moonlitdreams, Wakeup India, Bathla | 318 | 305 |
| D019 | Toyshine | 498 | 93 |
| D020 | Shalimar, Divine Trends, KILIG, Stahl, Nova | 197 | 428 |
| D021 | Tied Ribbons, Zulaxy, Libra Appliances, Goodscity, Billebon | 342 | 400 |
| D022 | Homemonde, Xtrim | 310 | 139 |
| D023 | Hauser, Bameos | 204 | 133 |
| D024 | The Earth Store | 387 | 65 |
| D025 | Boss, Fizzytech, Travalate | 238 | 193 |
| D026 | Nasher Miles | 410 | 64 |
| D027 | TIMEMORE | 7 | 62 |
| D028 | Flite | 500 | 61 |
| D029 | Cortina, EHA, ZdalaMit | 300 | 176 |
| D030 | Parage | 162 | 56 |
| D031 | Paper Plane Design | 489 | 52 |
| D032 | Ultracare PRO, Docat | 43 | 100 |
| D033 | Huesland | 308 | 46 |
| D034 | Apsara | 374 | 46 |
| D035 | Konquer Times, Praylady, Anjali | 244 | 127 |
| D036 | eCraftIndia | 326 | 41 |
| D037 | Clearline, Filliska, Torche, RiverSoft, Go Hooked | 187 | 196 |
| D038 | Ekhasa | 293 | 38 |
| D039 | Zoci Voci | 335 | 37 |
| D040 | Bersache | 500 | 37 |
| D041 | Lorazzo, ExclusiveLane, Cinagro | 450 | 104 |
| D042 | Forus, Gubb, Festivora, Mumma's Life, Freemans | 378 | 150 |
| D043 | Akway, Unify, Wynhard | 139 | 81 |
| D044 | Home Sizzler | 381 | 25 |
| D045 | La Verne, HEM, Allo innoware, Wow craft | 49 | 91 |
| D046 | Cutting Edge | 455 | 19 |
| D047 | Femora, Urban Born, Spread - Spain, Sleepezee, Gloxy Enterprises | 308 | 88 |
| D048 | Aksharveda, Avias, Sipologie, Avro, Clasiko | 82 | 80 |
| D049 | Newtone, Shay, EcoRight, Classic Essentials, Servdharm | 306 | 63 |
| D050 | Blendlife, Urban Chef, Sahyog Wellness, Cpensus, Oye Happy | 281 | 51 |
| D051 | Heartily, TruTrtl, Kian, Enliwish, Joyo | 130 | 45 |
| D052 | Ireka Homes, EcoLink, WonderStand, Dream Weaverz, Royalkart | 371 | 35 |
| D053 | Aazeem, Hindcraft, MorivaHomes, Kaco | 277 | 23 |
| D054 | Awestuffs, KCL, Mr. Pen, Asian Aura, Dream living | 381 | 19 |
| D055 | Yera, Bahamas, Kidara, Toytales, Jensons | 252 | 10 |
| D056 | NAFA, Unbranded, Monkey 555, Flyloons, Jager-Smith | 81 | 5 |
| D057 | Macclite, Hemito, Bianca, Homefresh, Drape My Home | 97 | 2 |
| D058 | Saral Home, Visko, Grishva, Steelo, Fendo | 86 | 1 |
| D059 | Elegant Weavers, HOOM, Arlavya, Bombay Kookware, hotgown | 48 | 0 |
| D060 | YouBee, Roxmac, CutTales, Sapana, Teckle | 9 | 0 |
| D061 | averx | 1 | 0 |
