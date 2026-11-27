"""Check every internal link and anchor of the built site (ui-requirements U36a, U79): python -m cells.linkcheck <site>."""
import re, sys
from pathlib import Path
from urllib.parse import urlsplit, unquote

HREF = re.compile(r'(?:href|src)="([^"]+)"')
ID = re.compile(r'\sid="([^"]+)"')


def main(site: Path) -> int:
  pages = {p.resolve(): p for p in site.rglob("*.html")}
  ids: dict[Path, set[str]] = {}
  def anchors(p: Path) -> set[str]:
    if p not in ids: ids[p] = set(ID.findall(p.read_text(encoding="utf-8", errors="ignore")))
    return ids[p]
  bad, n = [], 0
  for p in pages:
    if p.name == "404.html": continue
    text = p.read_text(encoding="utf-8", errors="ignore")
    for h in HREF.findall(text):
      if "${" in h or h.startswith(("http:", "https:", "mailto:", "data:", "javascript:", "#")) and not h.startswith("#"): continue
      u = urlsplit(h); n += 1
      tgt = p if not u.path else (p.parent / unquote(u.path)).resolve()
      if tgt.is_dir(): tgt = tgt / "index.html"
      if not tgt.exists(): bad.append(f"{p.relative_to(site.resolve())}: {h} (missing)"); continue
      if u.fragment and "=" not in u.fragment and not u.fragment.startswith("pm-") and tgt.suffix == ".html" and u.fragment not in anchors(tgt): bad.append(f"{p.relative_to(site.resolve())}: {h} (no anchor)")
  print(f"{len(pages)} pages, {n} links, {len(bad)} broken")
  for b in bad[:40]: print("  ", b)
  return 1 if bad else 0


if __name__ == "__main__":
  sys.exit(main(Path(sys.argv[1])))
