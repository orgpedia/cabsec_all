"""What the site offers beyond its pages (ui-requirements U61, U61a, U62): the data to download (data/*.csv and its
page), sitemap.xml with each page's last change, robots.txt and llms.txt. Called by `make site` (cells.site) at its end.

A page's last change is kept between builds in output/site-pages.json (a hash of its HTML, without the build date),
so the sitemap's dates move only when a page does; the pages changed are listed for IndexNow (U76)."""

import csv
import hashlib
import io
import json
import re
from datetime import date
from pathlib import Path
from typing import Any

from .site import BASE, E, fmt, page

LICENCE = "https://creativecommons.org/licenses/by/4.0/"


def name_at(u: dict[str, Any], series: int) -> dict[str, Any]:
  ns = [n for n in u["names"] if n["from"] <= series]
  return (ns or u["names"])[-1]


def write_csv(path: Path, head: list[str], rows: list[list[Any]]) -> None:
  buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(head); w.writerows(rows)
  path.write_text(buf.getvalue(), encoding="utf-8")


def csvs(site: Path, tl: dict[str, Any]) -> dict[str, int]:
  """The data, to download (U62): one row per unit, per name, per unit and date, per change."""
  d = site / "data"; d.mkdir(parents=True, exist_ok=True)
  units, frames = tl["units"], tl["frames"]
  date_of = {f["series"]: f["date"] for f in frames}
  first = frames[0]["date"]
  pm = lambda iso: next((p["name"] for p in tl["people"] if p["office"] == "pm" and p["from"] <= iso and (not p.get("to") or iso < p["to"])), "")
  rows = []
  for uid, u in units.items():
    last = u["names"][-1]
    rows.append([uid, last["name"], last.get("kind", ""), u.get("sector", ""), date_of.get(u["born"], first),
                 date_of.get(u["ended"], "") if u.get("ended") is not None else "", " > ".join(u.get("line", [uid])),
                 f"{BASE}ministry/{u['slug']}/" if u.get("slug") else ""])
  write_csv(d / "ministries.csv", ["id", "name", "kind", "sector", "from", "to", "line", "page"], rows)
  rows = []
  for uid, u in units.items():
    ns = u["names"]
    for i, n in enumerate(ns):
      if i and n["name"] == ns[i - 1]["name"]: continue
      nxt = next((m for m in ns[i + 1:] if m["name"] != n["name"]), None)
      to = date_of.get(nxt["from"], "") if nxt else (date_of.get(u["ended"], "") if u.get("ended") is not None else "")
      rows.append([uid, n["name"], n.get("short", ""), n.get("kind", ""), date_of.get(n["from"], first), to])
  write_csv(d / "names.csv", ["id", "name", "short", "kind", "from", "to"], rows)
  rows = [[f["date"], f["series"], uid, name_at(units[uid], f["series"])["name"], n] for f in frames for uid, n in f["sizes"].items()]
  write_csv(d / "sizes.csv", ["date", "series", "id", "name", "subjects"], rows)
  nm = lambda ids, s: " | ".join(name_at(units[x], s)["name"] for x in ids if x in units)
  fsrc = {f["series"]: (f.get("source") or {}).get("url", "") for f in frames}   # before 1961: the Council of Ministers list (U41a)
  src = lambda e: f"{BASE}amendment/{e['series']}/" if e["series"] > 0 else fsrc.get(e["series"], "")
  rows = [[e["date"], e["series"], e["kind"], " | ".join(e["from"]), nm(e["from"], e["series"] - 1), " | ".join(e["to"]), nm(e["to"], e["series"]),
           e["series"] if e["series"] > 0 else "", e.get("story") or e.get("caption", ""), pm(e["date"]), src(e)] for e in tl["events"]]
  write_csv(d / "changes.csv", ["date", "series", "kind", "from_ids", "from", "to_ids", "to", "amendment", "what", "prime_minister", "source"], rows)
  return {"ministries.csv": len(units), "names.csv": sum(1 for _ in open(d / "names.csv")) - 1, "sizes.csv": sum(len(f["sizes"]) for f in frames), "changes.csv": len(tl["events"])}


def data_page(site: Path, tl: dict[str, Any], counts: dict[str, int]) -> None:
  f1 = tl["frames"][-1]; last = max(f["series"] for f in tl["frames"])
  what = {"ministries.csv": "one row per ministry, department or office: its id, today's (or last) name, kind, sector, dates, its line and its page",
          "names.csv": "one row per name a unit had, with its dates",
          "sizes.csv": "one row per unit and date: its number of subjects in the Second Schedule",
          "changes.csv": "one row per change: its date, kind, the units before and after, the amendment, the Prime Minister and its source (the amendment page, or before 1961 the Council of Ministers list)"}
  lis = "".join(f'<li><a href="{n}" download>{n}</a> <span>· {c:,} rows</span><br>{E(what[n])}</li>' for n, c in counts.items())
  cite = f"orgpedia (2026). The ministries of the Government of India, 1947–{f1['date'][:4]}, from the Allocation of Business Rules, 1961 (up to amendment #{last}). {BASE}"
  body = ('<h1>The data, to download</h1>'
          f'<p class="meta">Every ministry, department and office at the top of the Government of India since 15 August 1947, read from the Allocation of Business Rules, 1961 and its {last} amendments (up to {fmt(f1["date"])}). CSV, UTF-8, one header row; ids are the cells\' ids, which last through renames.</p>'
          f'<div class="card"><ul class="ix">{lis}<li><a href="../timeline.json">timeline.json</a><br>What the chart reads: the units, the frames, the changes and the office-holders.</li></ul></div>'
          f'<h2>Licence</h2><p><a href="{LICENCE}">Creative Commons Attribution 4.0</a>: use it for anything, with credit to orgpedia.</p>'
          f'<h2>How to cite</h2><div class="card"><p>{E(cite)}</p></div>'
          '<h2>What to know</h2><ul><li>Before 1961 the ministries come from the cabinet lists of 1947–1957; their sizes are worked back from 1961, so they are approximate.</li>'
          '<li>Before 2004 the readings of the scanned gazettes still have known gaps.</li>'
          '<li>The Rules pages are inferred: the amendments applied to the consolidated Rules. Each amendment page shows how its document was read.</li></ul>')
  html_ = page("../", "The data, to download: India's ministries since 1947", "Download every ministry of the Government of India since 1947, its names, its subjects by date and every change, as CSV, under CC BY 4.0.",
               [("Home", "https://www.orgpedia.in/"), ("Ministries as cells", "../"), ("The data", None)], body, path="data/", image="img/og/home.jpg")
  (site / "data" / "index.html").write_text(html_, encoding="utf-8")


def pages(site: Path) -> list[str]:
  out = []
  for p in sorted(site.rglob("index.html")):
    rel = p.parent.relative_to(site).as_posix(); path = "" if rel == "." else rel + "/"
    head = p.read_text(encoding="utf-8", errors="ignore")[:3000]
    if 'name="robots" content="noindex"' in head or 'http-equiv="refresh"' in head: continue
    out.append(path)
  return out


def sitemap(site: Path, state_file: Path) -> list[str]:
  """sitemap.xml, with each page's last change kept between builds; returns the pages changed since the last build."""
  today = date.today().isoformat()
  old = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {}
  new, changed = {}, []
  for path in pages(site):
    text = (site / path / "index.html").read_text(encoding="utf-8", errors="ignore")
    text = re.sub(r"<!--asof-->.*?<!--/asof-->", "", text, flags=re.S)
    h = hashlib.sha1(text.encode()).hexdigest()[:16]
    if path in old and old[path][0] == h: new[path] = old[path]
    else: new[path] = [h, today]; changed.append(path)
  state_file.parent.mkdir(parents=True, exist_ok=True)
  state_file.write_text(json.dumps(new, indent=0, sort_keys=True), encoding="utf-8")
  urls = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{m}</lastmod></url>\n" for p, (_, m) in sorted(new.items()))
  (site / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n", encoding="utf-8")
  (site / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
  return changed


def llms(site: Path, tl: dict[str, Any]) -> None:
  f1 = tl["frames"][-1]; last = max(f["series"] for f in tl["frames"])
  (site / "llms.txt").write_text(f"""# Evolution of Ministries (orgpedia)

> How the ministries of the Government of India divided, fused and were abolished from 15 August 1947 to {fmt(f1['date'])}: every change to the Government of India (Allocation of Business) Rules, 1961 and its {last} amendments, read from the gazettes published by the Cabinet Secretariat (cabsec.gov.in). A ministry's size is its number of subjects in the Second Schedule. Data under CC BY 4.0.

## Pages
- [The chart]({BASE}): every ministry as a cell, played from 1947, or by Prime Minister's term
- [The ministries and their histories]({BASE}ministry/): one page per ministry, department or office, with its names, its line, every change and its subjects
- Each amendment: {BASE}amendment/<n>/ (n from 1 to {last}): the order's pages, the changes read from it, and how it was read
- The Rules after each amendment: {BASE}rules/<n>/ (n from 0, the Rules of 1961, to {last}); inferred, not official

## Data
- [Download page, how to cite]({BASE}data/)
- [ministries.csv]({BASE}data/ministries.csv), [names.csv]({BASE}data/names.csv), [sizes.csv]({BASE}data/sizes.csv), [changes.csv]({BASE}data/changes.csv), [timeline.json]({BASE}timeline.json)

## Notes
- Before 1961 the ministries come from the cabinet lists; their sizes are approximate. Before 2004 the readings of the scanned gazettes have known gaps.
- Source: https://cabsec.gov.in/documents/rules-of-business
""", encoding="utf-8")


def build(site: Path, out_dir: Path) -> list[str]:
  tl = json.loads((site / "timeline.json").read_text(encoding="utf-8"))
  counts = csvs(site, tl); data_page(site, tl, counts); llms(site, tl)
  reliability(site, tl, out_dir.parent / "src", out_dir.parent)
  changed = sitemap(site, out_dir / "site-pages.json")
  (out_dir / "site-changed.txt").write_text("".join(BASE + p + "\n" for p in changed), encoding="utf-8")
  print(f"data: {', '.join(f'{k} {v:,}' for k, v in counts.items())}; sitemap: {len(changed)} pages changed since the last build")
  return changed


# ---------- reliability and updates (U79, U79a, U80, U81, U76) ----------
DOMAIN = BASE.split("//")[1].strip("/")


def names_index(site: Path, tl: dict[str, Any]) -> None:
  """data/names.json: every ministry's page and names, for the missing-address page's suggestions and search (U79a)."""
  date_of = {f["series"]: f["date"] for f in tl["frames"]}; first = tl["frames"][0]["date"]
  units = [[u["slug"], u["names"][-1]["name"], (date_of.get(u["born"], first)[:4] + "–" + date_of.get(u["ended"], "")[:4]) if u.get("ended") is not None else "since " + date_of.get(u["born"], first)[:4],
            sorted({n["name"] for n in u["names"]})] for u in tl["units"].values() if u.get("slug")]
  (site / "data" / "names.json").write_text(json.dumps({"last": max(f["series"] for f in tl["frames"]), "units": units}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


NOT_FOUND_JS = r"""<script>
// the missing-address page (U79a): it reads the address asked for and helps, with links relative to the site's root (the <base> above)
(function(){
  var segs = location.pathname.split("/").filter(Boolean);
  if (/github\.io$/.test(location.hostname)) segs.shift();   // only on a github.io copy (the site is on Cloudflare Pages)
  var path = segs.join("/") + (location.pathname.slice(-1) === "/" && segs.length ? "/" : "");
  var $ = function(id){ return document.getElementById(id); };
  var esc = function(s){ return String(s).replace(/[&<>"]/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); };
  try { if (window.clarity) { clarity("set", "missing", "/" + path); clarity("event", "404"); } } catch (e){}
  $("rep").href = "https://github.com/orgpedia/site.cabsec-aob/issues/new?title=" + encodeURIComponent("Broken link: /" + path) + "&body=" + encodeURIComponent("This address gave 'page not found': " + location.href + "\nI came from: " + (document.referrer || "(unknown)"));
  var m = path.match(/^amend\/(\d+)(\/.*)?$/);
  if (m){ location.replace("amendment/" + m[1] + "/" + location.hash); return; }   // the old address of the amendment pages
  fetch("data/names.json").then(function(r){ return r.json(); }).then(function(ix){
    var words = function(s){ return s.toLowerCase().replace(/&/g, " and ").split(/[^a-z0-9]+/).filter(function(w){ return w.length > 2 && ["ministry","department","the","and","for","of"].indexOf(w) < 0; }); };
    var near = function(a, b){   // a typing mistake: at most one edit in five letters (edukation ~ education)
      if (Math.abs(a.length - b.length) > 2 || a.length < 4) return false;
      var d = []; for (var i = 0; i <= a.length; i++){ d[i] = [i]; } for (var j = 1; j <= b.length; j++) d[0][j] = j;
      for (i = 1; i <= a.length; i++) for (j = 1; j <= b.length; j++) d[i][j] = Math.min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
      return d[a.length][b.length] <= Math.max(1, Math.floor(a.length / 5)); };
    var item = function(u){ return '<li><a href="ministry/' + u[0] + '/">' + esc(u[1]) + '</a> <span>' + esc(u[2]) + '</span></li>'; };
    var d = path.match(/^(amendment|rules)\/(\d+)/), mm = path.match(/^ministry\/([^/]+)/);
    if (d && +d[2] > ix.last){
      $("why").textContent = "There " + (d[1] === "rules" ? "are Rules pages" : "are amendment pages") + " for numbers up to " + ix.last + ".";
      $("did").innerHTML = '<p>The latest: <a href="' + d[1] + '/' + ix.last + '/">' + (d[1] === "rules" ? "The Rules after amendment #" : "Amendment #") + ix.last + '</a>.</p>';
    } else if (mm){
      var q = words(mm[1]), scored = ix.units.map(function(u){ var w = words(u[3].join(" ")), s = 0; q.forEach(function(x){ if (w.indexOf(x) >= 0) s += 2; else if (w.some(function(y){ return y.indexOf(x) === 0 || x.indexOf(y) === 0 || near(x, y); })) s += 1; }); return [s, u]; })
        .filter(function(x){ return x[0] > 0; }).sort(function(a, b){ return b[0] - a[0] || (/^since/.test(b[1][2]) - /^since/.test(a[1][2])) || a[1][1].length - b[1][1].length; }).slice(0, 4);
      if (scored.length) $("did").innerHTML = "<p>Did you mean:</p><ul class='ix'>" + scored.map(function(x){ return item(x[1]); }).join("") + "</ul>";
    }
    var box = $("q"), out = $("found");
    box.oninput = function(){ var q = words(box.value); if (!q.length){ out.innerHTML = ""; return; }
      var hits = ix.units.filter(function(u){ var w = words(u[3].join(" ")); return q.every(function(x){ return w.some(function(y){ return y.indexOf(x) === 0 || near(x, y); }); }); }).slice(0, 12);
      out.innerHTML = hits.length ? hits.map(item).join("") : "<li>No ministry by that name.</li>"; };
    var g = path.match(/^ministry\/([^/]+)/); if (g){ box.value = g[1].replace(/-/g, " "); box.oninput(); }
  }).catch(function(){});
})();
</script>"""


def not_found(site: Path) -> None:
  body = ('<h1>This page isn\'t here</h1><p class="meta" id="why">The address may have changed, or have a typing mistake.</p><div id="did"></div>'
          '<div class="card"><label for="q"><b>Find a ministry</b> (any of its names, at any time)</label><br>'
          '<input id="q" type="search" autocomplete="off" placeholder="education, railways, jal shakti…" style="font:inherit;width:100%;max-width:420px;margin-top:6px;padding:7px 10px;border:1px solid #d1d5db;border-radius:8px">'
          '<ul class="ix" id="found"></ul></div>'
          '<h2>Or go to</h2><ul class="ix"><li><a href="./">The chart: India\'s ministries as cells, 1947 to today</a></li><li><a href="ministry/">The ministries and their histories</a></li>'
          '<li><a href="data/">The data, to download</a></li><li><a href="about/">About this site</a></li></ul>'
          '<p><a id="rep" href="https://github.com/orgpedia/site.cabsec-aob/issues/new">Report this broken link</a></p>')
  html_ = page("", "Page not found · Evolution of Ministries", "This page isn't here.", [("Home", "https://www.orgpedia.in/"), ("Ministries as cells", "./"), ("Page not found", None)],
               body, NOT_FOUND_JS, noindex=True)
  base = """<script>(function(){var s=location.pathname.split("/").filter(Boolean);if(/github\\.io$/.test(location.hostname))s.shift();var n=location.pathname.slice(-1)==="/"?s.length:s.length-1;document.write('<base href="'+(n>0?"../".repeat(n):"./")+'">');})();</script>"""
  (site / "404.html").write_text(html_.replace("<head>", "<head>" + base, 1), encoding="utf-8")


def feed(site: Path, tl: dict[str, Any]) -> None:
  """feed.xml (Atom): an entry per amendment, the latest 40, for those following the updates (U80)."""
  by: dict[int, list[dict[str, Any]]] = {}
  for e in tl["events"]:
    if e["series"] > 0: by.setdefault(e["series"], []).append(e)
  ent = []
  for s in sorted(by, reverse=True)[:40]:
    es = by[s]; d = es[0]["date"]; url = f"{BASE}amendment/{s}/"
    txt = "; ".join(e.get("story") or e.get("caption", "") for e in es)
    ent.append(f"<entry><id>{url}</id><title>{E(f'Amendment #{s}, {fmt(d)}')}</title><link href=\"{url}\"/><updated>{d}T00:00:00Z</updated>"
               f"<summary>{E(txt)}</summary></entry>")
  upd = max((by[s][0]["date"] for s in by), default=date.today().isoformat())
  (site / "feed.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
    f"<id>{BASE}</id><title>Evolution of Ministries: changes to the Allocation of Business Rules</title><link href=\"{BASE}\"/><link rel=\"self\" href=\"{BASE}feed.xml\"/>"
    f"<updated>{upd}T00:00:00Z</updated><author><name>orgpedia</name></author>\n" + "\n".join(ent) + "\n</feed>\n", encoding="utf-8")


def about(site: Path, tl: dict[str, Any]) -> None:
  """The About page (U81)."""
  f1 = tl["frames"][-1]; last = max(f["series"] for f in tl["frames"])
  body = ('<h1>About this site</h1>'
          f'<p class="meta">How the ministries of the Government of India divided, fused and were abolished, from 15 August 1947 to {fmt(f1["date"])}, drawn from the rules that say which ministry handles which subject.</p>'
          '<h2>What it is</h2><div class="card"><p>The <a href="https://cabsec.gov.in/documents/rules-of-business">Government of India (Allocation of Business) Rules, 1961</a> list every ministry, department and office (the First Schedule) and the subjects given to each (the Second Schedule). '
          f'The Cabinet Secretariat publishes them and their amendments: {last} so far. This site reads every amendment, works out the Rules after each, and shows the result: the <a href="../">chart</a>, where each ministry is a cell sized by its number of subjects, '
          'a <a href="../ministry/">history of each ministry</a>, a page for every amendment with its scanned pages and what was read from them, and the Rules as they stood after each amendment.</p></div>'
          '<h2>How the data was read</h2><div class="card"><ul><li>Each order\'s text was extracted from the gazette PDF; its changes (insert, omit, substitute, renumber) were detected, applied to the Rules, and checked by a person.</li>'
          '<li>Every edit made to get the data from a document is shown on that amendment\'s page, with the inferences used and the known issues.</li>'
          '<li>Before 1961 the ministries come from the cabinet lists of 1947–1957; their sizes are worked back from 1961, so they are approximate. Before 2004 the readings of the scanned gazettes still have known gaps.</li>'
          '<li>The Rules pages are inferred, not official.</li></ul></div>'
          '<h2>The data</h2><div class="card"><p><a href="../data/">Download the data</a> (CSV) under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, with how to cite it. New amendments are added when they are published; <a href="../feed.xml">follow the updates</a>.</p></div>'
          '<h2>For the press</h2><div class="card"><p>Use the pictures with credit to orgpedia: <a href="../img/og/home.jpg">India\'s ministries in 1947 and today</a> (1200 × 630), <a href="../img/poster.webp">the government of 15 August 1947</a>. '
          'Each ministry has its own picture on its page. Videos of the whole run (4:5, for LinkedIn and X) are available on request.</p></div>'
          '<h2>Errors</h2><div class="card"><p>Found something wrong? <a href="https://github.com/orgpedia/site.cabsec-aob/issues">Report it on GitHub</a>, with the page and what you expected.</p></div>'
          '<h2>Privacy</h2><div class="card"><p>This site uses a tool that records how its pages are used (pages visited, clicks and scrolling), to improve it; it does not collect names or what is typed.</p></div>')
  d = site / "about"; d.mkdir(parents=True, exist_ok=True)
  (d / "index.html").write_text(page("../", "About: Evolution of Ministries", "What this site is, where its data comes from, how it was read, how to cite it, and how to report an error.",
                                     [("Home", "https://www.orgpedia.in/"), ("Ministries as cells", "../"), ("About", None)], body, path="about/", image="img/og/home.jpg"), encoding="utf-8")


CF_REDIRECTS = """# Cloudflare Pages (ui-requirements U63, U79a): the old addresses of the amendment pages, redirected by the server
/amend/* /amendment/:splat 301
"""
CF_HEADERS = """# Cloudflare Pages (ui-requirements U72): files that change only with an update are kept longer by browsers
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
/pages/*
  Cache-Control: public, max-age=2592000
/img/*
  Cache-Control: public, max-age=604800
/people/*
  Cache-Control: public, max-age=604800
/assets/*
  Cache-Control: public, max-age=86400
"""
README = """# Evolution of Ministries

How the Government of India's ministries divided, fused and were abolished since 15 August 1947, from the Government of India
(Allocation of Business) Rules, 1961 and their amendments: an animated chart (each ministry a cell, sized by its number of
subjects), a page for every amendment and every version of the Rules, a history of every ministry, and the data.

**Live at https://ministry-evolution.orgpedia.in/**, served by Cloudflare Pages from this repository's `main` branch: a push
deploys it. The site is static (no build step, no server). It is written by `make site` in `cabsec_all/flow/aob-cells_`;
do not edit it here.

| Path | What it is |
|---|---|
| `index.html`, `engine.js`, `timeline.json` | the chart, its engine and its data |
| `amendment/<n>/`, `pages/` | a page for each amendment, with its page images |
| `rules/<n>/` | the Rules after each amendment (inferred) |
| `ministry/<name>/`, `ministry/` | a history of each ministry, department and office; the index |
| `data/` | the data to download (CSV), how to cite |
| `about/`, `404.html`, `feed.xml` | the About page, the page for a missing address, the updates feed |
| `sitemap.xml`, `robots.txt`, `llms.txt` | for search engines and AI tools |
| `img/`, `people/`, `assets/` | previews, icons, photos, styles |
| `_headers`, `_redirects` | Cloudflare Pages' caching and redirects |
| `.github/workflows/check.yml`, `tools/` | the link check and Lighthouse, on every push |

Data and text: CC BY 4.0, orgpedia. Report an error: https://github.com/orgpedia/site.cabsec-aob/issues
"""


def extras(site: Path, src: Path, flow_dir: Path) -> None:
  """Cloudflare Pages' redirects and headers (U63), the README, the web manifest (U79), the IndexNow key (U76), and the
  check run on every push (U79)."""
  import secrets, shutil
  (site / "_redirects").write_text(CF_REDIRECTS, encoding="utf-8")
  (site / "_headers").write_text(CF_HEADERS, encoding="utf-8")
  (site / "README.md").write_text(README, encoding="utf-8")
  # the custom domain (U63) is set in the Cloudflare Pages project, which keeps its DNS record; no CNAME file is needed
  (site / "site.webmanifest").write_text(json.dumps({"name": "Evolution of Ministries · orgpedia", "short_name": "Ministries", "start_url": "./", "display": "standalone",
    "background_color": "#f3f4f6", "theme_color": "#000000", "icons": [{"src": "img/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "img/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1), encoding="utf-8")
  kf = src / "indexnow.key"
  if not kf.exists(): kf.write_text(secrets.token_hex(16) + "\n", encoding="utf-8")
  key = kf.read_text(encoding="utf-8").strip(); (site / f"{key}.txt").write_text(key, encoding="utf-8")
  (site / "tools").mkdir(exist_ok=True); shutil.copy2(flow_dir / "cells" / "linkcheck.py", site / "tools" / "linkcheck.py")
  wf = site / ".github" / "workflows"; wf.mkdir(parents=True, exist_ok=True)
  (wf / "check.yml").write_text("""# Checks the site on every push (ui-requirements U79): every internal link and anchor, then Lighthouse on four pages.
name: check
on: [push, workflow_dispatch]
jobs:
  links:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.12"}
      - run: python tools/linkcheck.py .
  lighthouse:
    runs-on: ubuntu-latest
    needs: links
    steps:
      - uses: actions/checkout@v4
      - uses: treosh/lighthouse-ci-action@v12
        with:
          configPath: ./tools/lighthouserc.json
          uploadArtifacts: true
          temporaryPublicStorage: true
""", encoding="utf-8")
  (site / "tools" / "lighthouserc.json").write_text(json.dumps({"ci": {"collect": {"staticDistDir": ".", "numberOfRuns": 1,
    "url": ["http://localhost/index.html", "http://localhost/amendment/106/index.html", "http://localhost/rules/106/index.html", "http://localhost/ministry/education/index.html"]},
    "assert": {"assertions": {}}}}, indent=1), encoding="utf-8")


def reliability(site: Path, tl: dict[str, Any], src: Path, flow_dir: Path) -> None:
  names_index(site, tl); not_found(site); feed(site, tl); about(site, tl); extras(site, src, flow_dir)
