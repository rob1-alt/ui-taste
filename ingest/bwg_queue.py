#!/usr/bin/env python3
"""
Fill the capture queue from bestwebsite.gallery (David Hellmann's hand-picked "site of the
day", about 2600 entries since 2008, plus ~2500 dated "links", mostly product and tool sites;
robots.txt allows the site pages). Second source after
minimal.gallery (gallery_queue.py), which is caught up.

    python3 ingest/bwg_queue.py [--since 2020] [--max 400]
        -> appends new entries to ingest/queue.json, newest picks first, skipping every URL
           already in sources.json, skipped.tsv or the queue.

Old picks link to sites that were redesigned or are gone: --since keeps only the picks
from that year on (default 2020). Run ingest/prefilter.py on each batch before capturing.
"""

from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gallery_queue import SKIP_HOSTS, UA  # noqa: E402
from prefilter import norm, seen  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "ingest/queue.json"
BASE = "https://bestwebsite.gallery"
LINK = re.compile(r'data-cabin-event="click: view (?:website|link) \(external\)"[^>]*?href="(https?://[^"]+)"')
# "links" picks are often an article or a docs page: keep only homepages and one-level product pages
DEEP = re.compile(r"/(blog|docs?|articles?|posts?|news|changelog|p|tutorials?|guides?|learn|20\d\d)/|\.(pdf|html?)$", re.I)


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def entries(since: int) -> list[str]:
    index = get(f"{BASE}/sitemaps-2-sitemap.xml")
    maps = [u for u in re.findall(r"<loc>([^<]+)</loc>", index) if "bwg_websites" in u or "bwg_links" in u]
    pages = []
    for m in maps:
        try:
            pages += re.findall(r"<loc>([^<]+)</loc>", get(m))
        except Exception:
            continue
    dated = [(re.search(r"/(?:sotd|links)/(\d{4})/(\d\d)/(\d\d)/", p), p) for p in pages]
    dated = [(m.groups(), p) for m, p in dated if m and int(m.group(1)) >= since]
    return [p for _, p in sorted(dated, reverse=True)]


def outbound(page: str) -> dict | None:
    try:
        doc = get(page)
    except Exception:
        return None
    m = LINK.search(doc)
    if not m or re.search(SKIP_HOSTS, m.group(1)):
        return None
    path = re.sub(r"^https?://[^/]+", "", m.group(1)).split("?")[0].rstrip("/")
    # batch 74: a "links" pick with any path was an article 27 times out of 32; homepages only
    if ("/links/" in page and path) or DEEP.search(path + "/") or path.count("/") > 1 or re.search(r"github\.com|youtube|twitter|x\.com/", m.group(1)):
        return None
    t = re.search(r"<title>([^<|]+)", doc)
    name = re.split(r" [|–—·•-] |: |\. ", html.unescape(t.group(1)).strip())[0][:40] if t else page.rstrip("/").rsplit("/", 1)[-1]
    return {"site": name, "url": m.group(1).rstrip("/"), "type": "landing", "tags": [],
            "note": "", "via": "bestwebsite.gallery"}


def main() -> int:
    args = sys.argv[1:]
    since = int(args[args.index("--since") + 1]) if "--since" in args else 2020
    cap = int(args[args.index("--max") + 1]) if "--max" in args else 400
    queue = json.loads(QUEUE.read_text()) if QUEUE.exists() else []
    known = seen() | {norm(e["url"]) for e in queue}
    new = []
    with ThreadPoolExecutor(6) as ex:  # a small gallery: stay polite
        for e in ex.map(outbound, entries(since)):
            if e and norm(e["url"]) not in known:
                known.add(norm(e["url"])); new.append(e)
                if len(new) >= cap:
                    break
    QUEUE.write_text(json.dumps(queue + new, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(new)} new entries, queue now {len(queue) + len(new)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
