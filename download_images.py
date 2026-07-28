#!/usr/bin/env python3
"""Download Riftbound card art from Riot's CDN, using the URLs in cards.json.

Images are NOT redistributed in this repository - this pulls them from Riot
directly, for personal use. Be polite: the default rate limit is deliberate.

    python download_images.py                # everything (~1 GB, ~1200 files)
    python download_images.py --limit 20     # try a small batch first
    python download_images.py --no-variants  # skip alt arts and signed printings

Standard library only. Safe to stop and re-run - it skips what you already have.
"""

import argparse, io, json, os, sys, time, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "images")
UA = "riftbound-card-data/1.0"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="stop after N downloads")
    ap.add_argument("--no-variants", action="store_true",
                    help="skip alternate arts and signed printings")
    ap.add_argument("--delay", type=float, default=0.25, help="seconds between requests")
    ap.add_argument("--out", default=OUT, help="output folder")
    args = ap.parse_args()

    cards = json.load(io.open(os.path.join(ROOT, "cards.json"), encoding="utf-8"))
    os.makedirs(args.out, exist_ok=True)

    todo = []
    for c in cards:
        if args.no_variants and c.get("isVariant"):
            continue
        if not c.get("imageUrl"):
            continue
        name = c["publicCode"].split("/")[0].replace("*", "_signed") + ".png"
        dest = os.path.join(args.out, name)
        if not os.path.exists(dest):
            todo.append((c["publicCode"], c["imageUrl"], dest))

    if args.limit:
        todo = todo[:args.limit]

    print("to download:", len(todo))
    ok = fail = 0
    for i, (code, url, dest) in enumerate(todo, 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            tmp = dest + ".part"
            open(tmp, "wb").write(data)
            os.replace(tmp, dest)
            ok += 1
        except Exception as e:
            fail += 1
            print("FAIL", code, str(e)[:80])
        if i % 25 == 0:
            print("  %d / %d" % (i, len(todo)))
        time.sleep(args.delay)

    print("downloaded:", ok, "failed:", fail)
    print("folder:", args.out)


if __name__ == "__main__":
    main()
