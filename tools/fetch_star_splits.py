#!/usr/bin/env python3
"""
Fill sprint_stars.csv (Part 1 of the audit sprint run sheet) from Amazon.in listing pages.

Reads  audit_sprint_list.csv   (no,brand,hero,asin,url,title_hint)
Writes sprint_stars.csv        (no,brand,hero,asin,total_ratings,avg_rating,pct_5,pct_4,pct_3,pct_2,pct_1,pooled,sold_by,page_status)

Run it on your own machine (Amazon.in must open in your browser normally).

  pip install requests beautifulsoup4
  python fetch_star_splits.py --list audit_sprint_list.csv --out data/raw/audit/sprint/sprint_stars.csv

Options
  --brands A01-A10     only these brand numbers (range or comma list, e.g. A01,A05,A11-A15)
  --browser            use a real Chrome window via Playwright instead of plain requests
                       (pip install playwright && playwright install chromium). Use this if
                       Amazon starts showing CAPTCHA pages; you can solve a CAPTCHA by hand
                       in the window and the script carries on.
  --delay 4            average seconds between pages (default 4; randomised +/-50%)

The script is resumable: rows already in the output file are skipped, so you can stop
(Ctrl+C) and rerun at any time. Read-only: it only loads product pages.
"""
import argparse, csv, os, random, re, sys, time

FIELDS = ["no", "brand", "hero", "asin", "total_ratings", "avg_rating",
          "pct_5", "pct_4", "pct_3", "pct_2", "pct_1", "pooled", "sold_by", "page_status"]

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
    "Accept-Language": "en-IN,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

CAPTCHA_MARKERS = ("Type the characters you see", "Enter the characters you see",
                   "api-services-support@amazon.com", "/errors/validateCaptcha")


# ---------------------------------------------------------------- parsing
def _num(s):
    s = re.sub(r"[^\d.]", "", s or "")
    return s or None


def parse(html):
    """Return dict of the star-split fields from one listing page's HTML."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)
    out = {k: "not shown" for k in ["total_ratings", "avg_rating", "pct_5", "pct_4",
                                    "pct_3", "pct_2", "pct_1", "sold_by"]}
    out["pooled"] = "n"

    if "Page Not Found" in text or "Sorry! We couldn't find that page" in text:
        out["page_status"] = "missing"
        return out

    # total ratings
    for sel in ['[data-hook="total-review-count"]', "#acrCustomerReviewText"]:
        el = soup.select_one(sel)
        if el and _num(el.get_text()):
            out["total_ratings"] = _num(el.get_text()).replace(".", "")
            break

    # average rating ("4.4 out of 5 stars")
    for sel in ['[data-hook="rating-out-of-text"]', "#acrPopover", "#averageCustomerReviews .a-icon-alt"]:
        el = soup.select_one(sel)
        if el:
            src = el.get("title") or el.get_text(" ", strip=True)
            m = re.search(r"(\d(?:\.\d)?)\s*out of\s*5", src or "")
            if m:
                out["avg_rating"] = m.group(1)
                break

    # histogram: aria-labels like "73 percent of reviews have 5 stars"
    found = {}
    for el in soup.select("[aria-label]"):
        m = re.search(r"(\d{1,3})\s*(?:percent|%)\s*of reviews have\s*(\d)\s*stars?", el["aria-label"], re.I)
        if m:
            found.setdefault(m.group(2), m.group(1))
    if len(found) < 5:  # fallback: the histogram table text "5 star 73%"
        hist = soup.select_one("#histogramTable") or soup.select_one('[data-hook="cr-histogram"]') or soup
        htxt = hist.get_text(" ", strip=True)
        for star, pct in re.findall(r"([1-5])\s*star\s*(\d{1,3})\s*%", htxt, re.I):
            found.setdefault(star, pct)
    for s in "54321":
        if s in found:
            out[f"pct_{s}"] = found[s]
    # a missing bar means 0% only when the bars that were read already add up to ~100;
    # otherwise the histogram was read partly (lazy load) and the row is left 'not shown'
    if 1 <= len(found) < 5:
        if 98 <= sum(int(v) for v in found.values()) <= 102:
            for s in "54321":
                if out[f"pct_{s}"] == "not shown":
                    out[f"pct_{s}"] = "0"
        else:
            for s in "54321":
                out[f"pct_{s}"] = "not shown"

    # sold by
    for sel in ["#sellerProfileTriggerId",
                "#merchantInfoFeature_feature_div .offer-display-feature-text-message",
                '[offer-display-feature-name="desktop-merchant-info"] .offer-display-feature-text-message',
                "#merchant-info a", "#merchant-info"]:
        el = soup.select_one(sel)
        if el and el.get_text(strip=True):
            out["sold_by"] = re.sub(r"^\s*Sold by\s*", "", el.get_text(" ", strip=True))[:80]
            break
    if out["sold_by"] == "not shown":
        m = re.search(r"Sold by\s+([^\n]{2,60}?)(?:\s+and|\s+Fulfilled|\s*\.|$)", text)
        if m:
            out["sold_by"] = m.group(1).strip()

    # pooled: Amazon sometimes says ratings cover other sizes/colours/variants
    if re.search(r"(ratings?|reviews?)[^.]{0,60}(all|other|across)[^.]{0,20}(sizes|colou?rs|variants|styles|patterns|options)", text, re.I):
        out["pooled"] = "y"

    # page status
    avail = soup.select_one("#availability")
    unavailable = bool(avail and "currently unavailable" in avail.get_text(" ", strip=True).lower())
    if out["total_ratings"] == "not shown" and out["pct_5"] == "not shown":
        out["page_status"] = "missing"
    elif unavailable:
        out["page_status"] = "unavailable"
    else:
        out["page_status"] = "ok"
    return out


# ---------------------------------------------------------------- fetching
class RequestsFetcher:
    def __init__(self):
        import requests
        self.s = requests.Session()
        self.s.headers.update(HEADERS)

    def get(self, url):
        r = self.s.get(url, timeout=30)
        if r.status_code == 404:
            return "Page Not Found"
        return r.text

    def close(self):
        pass


class BrowserFetcher:
    """Real Chrome window (Playwright). A CAPTCHA can be solved by hand; the script waits."""
    def __init__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        self.ctx = self.pw.chromium.launch_persistent_context(
            os.path.abspath(".amazon_profile"), headless=False, locale="en-IN",
            user_agent=HEADERS["User-Agent"])
        self.page = self.ctx.new_page()

    def get(self, url):
        resp = self.page.goto(url, wait_until="domcontentloaded", timeout=60000)
        if resp is not None and resp.status == 404:
            return "Page Not Found"
        html = self.page.content()
        if any(m in html for m in CAPTCHA_MARKERS):
            print("   CAPTCHA shown - solve it in the Chrome window; waiting up to 3 minutes...")
            for _ in range(90):
                time.sleep(2)
                html = self.page.content()
                if not any(m in html for m in CAPTCHA_MARKERS):
                    break
        try:  # the review histogram sits lower on the page; scroll so it renders
            self.page.mouse.wheel(0, 6000)
            self.page.wait_for_timeout(1500)
            html = self.page.content()
        except Exception:
            pass
        return html

    def close(self):
        self.ctx.close()
        self.pw.stop()


# ---------------------------------------------------------------- helpers
def brand_filter(spec):
    if not spec:
        return None
    keep = set()
    for part in spec.split(","):
        part = part.strip().upper()
        if "-" in part:
            a, b = part.split("-")
            for i in range(int(a[1:]), int(b[1:]) + 1):
                keep.add(f"A{i:02d}")
        elif part:
            keep.add(part)
    return keep


def mark_shared_pools(path):
    """Heroes of one brand with identical total ratings and identical star split share a
    rating pool; mark them pooled=y so the pipeline counts that pool once."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    groups = {}
    for r in rows:
        if r["total_ratings"] not in ("not shown", "", None):
            key = (r["no"], r["total_ratings"], r["pct_5"], r["pct_1"])
            groups.setdefault(key, []).append(r)
    changed = 0
    for g in groups.values():
        if len(g) > 1:
            for r in g:
                if r["pooled"] != "y":
                    r["pooled"] = "y"
                    changed += 1
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", default="audit_sprint_list.csv")
    ap.add_argument("--out", default="sprint_stars.csv")
    ap.add_argument("--brands", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--delay", type=float, default=4.0)
    args = ap.parse_args()

    with open(args.list, newline="", encoding="utf-8-sig") as f:
        heroes = list(csv.DictReader(f))
    keep = brand_filter(args.brands)
    if keep:
        heroes = [h for h in heroes if h["no"].upper() in keep]

    done = set()
    if os.path.exists(args.out):
        with open(args.out, newline="", encoding="utf-8") as f:
            done = {(r["no"], r["hero"]) for r in csv.DictReader(f)}
    else:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()

    todo = [h for h in heroes if (h["no"], h["hero"]) not in done]
    print(f"{len(heroes)} heroes selected, {len(heroes) - len(todo)} already done, {len(todo)} to fetch")
    fetcher = BrowserFetcher() if args.browser else RequestsFetcher()
    captcha_streak = 0
    try:
        for i, h in enumerate(todo, 1):
            url = h.get("url") or f"https://www.amazon.in/dp/{h['asin']}"
            row = {"no": h["no"], "brand": h["brand"], "hero": h["hero"], "asin": h["asin"]}
            try:
                html = fetcher.get(url)
            except Exception as e:
                print(f"[{i}/{len(todo)}] {h['no']} #{h['hero']} {h['asin']}: error {e}; will retry on next run")
                time.sleep(args.delay)
                continue
            if any(m in html for m in CAPTCHA_MARKERS):
                captcha_streak += 1
                print(f"[{i}/{len(todo)}] {h['asin']}: CAPTCHA page, not saved")
                if captcha_streak >= 3:
                    print("Amazon keeps showing CAPTCHAs. Stop here and rerun later, or rerun with --browser.")
                    break
                time.sleep(args.delay * 5)
                continue
            captcha_streak = 0
            row.update(parse(html))
            with open(args.out, "a", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=FIELDS).writerow(row)
            print(f"[{i}/{len(todo)}] {h['no']} #{h['hero']} {h['asin']}: {row['total_ratings']} ratings, "
                  f"avg {row['avg_rating']}, 5*={row['pct_5']}% 1*={row['pct_1']}%, {row['page_status']}")
            time.sleep(args.delay * random.uniform(0.5, 1.5))
    except KeyboardInterrupt:
        print("\nStopped. Rerun the same command to continue where you left off.")
    finally:
        fetcher.close()

    n = mark_shared_pools(args.out)
    if n:
        print(f"Marked {n} rows pooled=y (same brand, identical rating count and split).")
    print(f"Saved: {args.out}")


if __name__ == "__main__":
    main()
