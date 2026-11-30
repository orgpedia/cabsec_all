"""One-off (November 2026): cabsec.gov.in moved its documents from /writereaddata/... to /report_document/...
(https://cabsec.gov.in/writereaddata/allocationbusinessrule/amendment/english/1_Upload_100.pdf is now
 https://cabsec.gov.in/report_document/allocationbusinessrule/amendment/english/1_Upload_100.pdf).

  python3 input/src/onetime_report_document.py check   # tries a few documents of each collection at the new address (needs the network)
  python3 input/src/onetime_report_document.py apply   # rewrites file_url in input/documents/<collection>/items.json and downloads.json,
                                                       # for the collections that passed the check (input/documents/report_document_check.json)
"""
import json
import random
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "input" / "documents"
OLD, NEW = "/writereaddata/", "/report_document/"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:128.0) Gecko/20100101 Firefox/128.0"
CHECK = DOCS / "report_document_check.json"


def status(url: str) -> str:
  req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": "bytes=0-1023"})
  try:
    with urllib.request.urlopen(req, timeout=20) as r:
      head = r.read(8)
      return f"{r.status} {'pdf' if head.startswith(b'%PDF') else (r.headers.get('Content-Type') or '?')}"
  except Exception as e:   # an HTTP error, or no answer
    return f"error {getattr(e, 'code', '')} {type(e).__name__}".strip()


def check() -> None:
  out = {}
  for f in sorted(DOCS.glob("*/items.json")):
    items = [i for i in json.loads(f.read_text(encoding="utf-8")) if OLD in (i.get("file_url") or "")]
    if not items: continue
    folders = sorted({i["file_url"].split(OLD, 1)[1].split("/")[0] for i in items})
    random.seed(1); sample = []
    for fo in folders:   # one or two documents from each folder on the site
      sample += random.sample([i for i in items if i["file_url"].split(OLD, 1)[1].startswith(fo + "/")], k=min(2, sum(1 for i in items if i["file_url"].split(OLD, 1)[1].startswith(fo + "/"))))
    res = []
    for i in sample:
      new = i["file_url"].replace(OLD, NEW, 1)
      res.append({"new": new, "new_status": status(new), "old_status": status(i["file_url"])})
    ok = all(r["new_status"].endswith("pdf") for r in res)
    out[f.parent.name] = {"ok": ok, "folders": folders, "tried": res}
    print(f"{f.parent.name:12} {'OK  ' if ok else 'FAIL'} {len(items)} links, folders {', '.join(folders)}")
    for r in res: print(f"   new {r['new_status']:14} old {r['old_status']:14} {r['new']}")
  CHECK.write_text(json.dumps(out, indent=1), encoding="utf-8")
  print(f"\nWritten {CHECK.relative_to(ROOT)}. Then: python3 input/src/onetime_report_document.py apply")


def apply() -> None:
  res = json.loads(CHECK.read_text(encoding="utf-8"))
  for coll, r in res.items():
    if not r["ok"]: print(f"{coll}: left as it is (the check failed)"); continue
    for name in ("items.json", "downloads.json"):
      p = DOCS / coll / name
      if not p.exists(): continue
      text = p.read_text(encoding="utf-8"); n = text.count("cabsec.gov.in" + OLD)
      p.write_text(text.replace("cabsec.gov.in" + OLD, "cabsec.gov.in" + NEW), encoding="utf-8")
      print(f"{coll}/{name}: {n} links moved")


if __name__ == "__main__":
  {"check": check, "apply": apply}[sys.argv[1] if len(sys.argv) > 1 else "check"]()
