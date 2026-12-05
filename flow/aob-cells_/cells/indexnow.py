"""Tell Bing (and the other IndexNow engines) which pages changed in the last `make site` (ui-requirements U76):
output/site-changed.txt, written by cells.publish. Run after the site is pushed and Cloudflare Pages has published it:

  python -m cells.indexnow        # or: make indexnow
"""
import json
import sys
import urllib.request
from pathlib import Path

from .site import BASE

HOST = BASE.split("//")[1].strip("/")


def main() -> int:
  here = Path(__file__).resolve().parent.parent
  urls = [u.strip() for u in (here / "output" / "site-changed.txt").read_text(encoding="utf-8").splitlines() if u.strip()]
  if not urls: print("no page changed"); return 0
  key = (here / "src" / "indexnow.key").read_text(encoding="utf-8").strip()
  for i in range(0, len(urls), 10000):
    body = json.dumps({"host": HOST, "key": key, "keyLocation": f"{BASE}{key}.txt", "urlList": urls[i:i + 10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r: print(f"IndexNow: {len(urls[i:i + 10000])} pages, HTTP {r.status}")
  return 0


if __name__ == "__main__":
  sys.exit(main())
