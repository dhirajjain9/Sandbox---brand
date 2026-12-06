"""Keepa price / rank history for the top products of every sub-category (Radar metrics 4c, 4d, 4e, 2b, 2e, 2f).

    python -m pipeline.keepa_history next [N]     # next N queued ASINs not yet saved (default 58)
    python -m pipeline.keepa_history status       # progress by rank-in-sub-category round

Queue: runs/_keepa/history_queue.csv, top 20 ASINs by revenue per sub-category (waves 1-4), ordered round-robin
(every sub-category's #1, then every #2, ...) so stopping early still leaves the top N everywhere.
Each ASIN's history comes from the Keepa get_price_history tool (locale in, 400 days, NEW / LISTPRICE / SALES /
MONTHLY_SOLD, 40 points per series, 1 token) and is saved verbatim as data/raw/keepa/history/<ASIN>.json.
Keepa refills 1 token a minute (bucket 60), so about 58 ASINs an hour: the full queue takes about 42 hours.

Year-on-year job (user, 6 Dec): `--yoy` uses data/raw/keepa/history_yoy/ instead: same queue, get_price_history with
days 480 (back to mid-Aug 2025), dataTypes NEW + MONTHLY_SOLD, maxPointsPerSeries 60, so 2b and 2e can compare
Sep-Nov 2026 with Sep-Nov 2025 (both festive, both seasons alike).
"""
import glob
import os
import sys

import pandas as pd

QUEUE = "runs/_keepa/history_queue.csv"
DIR = "data/raw/keepa/history"


if "--yoy" in sys.argv:
    sys.argv.remove("--yoy")
    DIR = "data/raw/keepa/history_yoy"


def done():
    return {os.path.basename(f)[:-5] for f in glob.glob(f"{DIR}/*.json")}


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    q = pd.read_csv(QUEUE)
    d = done()
    if cmd == "next":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 58
        print(" ".join(q[~q.ASIN.isin(d)].ASIN.head(n)))
    else:
        q["done"] = q.ASIN.isin(d)
        r = q.groupby("rank_in_sub").done.agg(["sum", "count"])
        print(f"{q.done.sum()} of {len(q)} ASINs saved; complete rounds: "
              f"{int((r['sum'] == r['count']).cumprod().sum())} of {len(r)} (top-N per sub-category)")


if __name__ == "__main__":
    main()
