"""The site's pictures, drawn by the engine in headless Chrome (ui-requirements U60, U71): written into ui/img/ and
copied by `make site`. Run on each update, after `make timeline`, where Playwright and its Chrome are installed:

  python -m cells.images ui            # or: make images

  ui/img/poster.webp, poster-750.webp   the chart's still picture (two sizes): the government of 15 August 1947, until the engine draws (U71)
  ui/img/og/home.jpg             the preview of the chart: 1947 and today side by side (U60)
  ui/img/og/docs.jpg             the preview of the amendment and Rules pages
  ui/img/og/ministry/<slug>.jpg  each ministry's preview: its line in colour, the rest grey
  ui/img/icon.svg, icon-*.png, apple-touch-icon.png   orgpedia's mark as the site's icon (U79)
"""

import argparse
import asyncio
import base64
import html
import http.server
import io
import json
import threading
from functools import partial
from pathlib import Path

from PIL import Image
from playwright.async_api import async_playwright

POSTER_T = 2.6   # the 1947 cells have popped in (INTRO + 1); the first change, 26 January 1950, comes at 2.72
E = html.escape


def serve(root: Path) -> int:
  class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
  srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(root)))
  threading.Thread(target=srv.serve_forever, daemon=True).start()
  return srv.server_address[1]


def save(png: bytes, out: Path, fmt: str = "WEBP", quality: int = 72, size: tuple[int, int] | None = None) -> None:
  im = Image.open(io.BytesIO(png)).convert("RGB")
  if size: im = im.resize(size, Image.LANCZOS)
  out.parent.mkdir(parents=True, exist_ok=True)
  im.save(out, fmt, quality=quality, **({"method": 6} if fmt == "WEBP" else {"optimize": True, "progressive": True}))


async def ready(pg, url: str) -> None:
  await pg.goto(url)
  await pg.wait_for_function("window.cellsReady === true", timeout=120000)
  await pg.evaluate("setPlaying(false)")
  await pg.evaluate("() => { const p = document.getElementById('poster'); if (p) p.remove(); }")


async def stage(pg, t, bare: bool = True) -> bytes:
  """The stage at time t (a number, or a JS expression such as 'player.dir.T'), its cells only when bare."""
  await pg.evaluate(f"renderAt({t})")
  hide = ["cap", "tip", "badges", "ccard"] + (["office"] if bare else [])
  await pg.evaluate(f"""() => {{ for (const id of {json.dumps(hide)}) {{ const e = document.getElementById(id); if (e) e.style.visibility = 'hidden'; }}
    {"for (const el of document.querySelectorAll('.yearbox')) el.style.visibility = 'hidden';" if bare else ""} }}""")
  await pg.evaluate("""() => Promise.all([...document.images].filter(i => !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r; })))""")
  await pg.wait_for_timeout(150)
  return await (await pg.query_selector("#stage")).screenshot(type="png")


def uri(png: bytes) -> str:
  return "data:image/png;base64," + base64.b64encode(png).decode()


CARD_CSS = """*{box-sizing:border-box;margin:0} body{width:1200px;height:630px;font-family:ui-sans-serif,system-ui,sans-serif;background:#f3f4f6;color:#111827;overflow:hidden}
.bar{height:64px;background:#000;color:#fff;display:flex;align-items:center;gap:14px;padding:0 40px;border-bottom:4px solid #3b82f6}
.op{width:38px;height:38px;border-radius:50%;background:#fff;color:#000;font-size:23px;font-weight:600;display:flex;align-items:center;justify-content:center} .op span{color:#3b82f6}
.bar b{font-size:22px;font-weight:600} .bar i{font-style:normal;color:#9ca3af;font-size:20px;margin-left:auto}
.foot{position:absolute;left:40px;right:40px;bottom:18px;font-size:17px;color:#4b5563;display:flex;justify-content:space-between}
img{display:block;border-radius:12px;border:1px solid #e5e7eb;background:#fff}"""
BAR = '<div class="bar"><div class="op"><span>o</span>p</div><b>Evolution of Ministries</b><i>ministry-evolution.orgpedia.in</i></div>'


async def card(b, body: str, out: Path) -> None:
  pg = await b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
  await pg.set_content(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CARD_CSS}</style></head><body>{body}</body></html>")
  await pg.evaluate("""() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })))""")
  save(await pg.screenshot(type="png"), out, "JPEG", 84)
  await pg.close()


async def poster_and_home(b, port: int, ui: Path, tl: dict) -> None:
  pg = await b.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=2)
  await ready(pg, f"http://127.0.0.1:{port}/index.html")
  first = await stage(pg, POSTER_T)
  save(first, ui / "img" / "poster.webp", "WEBP", 70, (1500, 900))
  save(first, ui / "img" / "poster-750.webp", "WEBP", 72, (750, 450))   # for screens of normal density (U72)
  last = await stage(pg, "player.dir.T - 0.05")
  n0, n1 = await pg.evaluate(f"""() => {{ const c = t => {{ seek(t); return Object.values(player.st.cells).filter(c => (c.r > 2 || c.rt > 0) && c.kind === 'ministry').length; }};
    return [c({POSTER_T}), c(player.dir.T - 0.05)]; }}""")
  await pg.close()
  y1 = tl["frames"][-1]["date"][:4]
  body = (BAR + '<div style="padding:22px 40px 0"><div style="font-size:38px;font-weight:800;letter-spacing:-.01em;line-height:1.1">How India\'s ministries divided, fused and popped</div>'
          '<div style="display:flex;gap:24px;margin-top:18px">'
          f'<div><img src="{uri(first)}" style="width:548px;height:329px;object-fit:cover"><div style="font-size:20px;margin-top:8px"><b>1947</b> · {n0} ministries</div></div>'
          f'<div><img src="{uri(last)}" style="width:548px;height:329px;object-fit:cover"><div style="font-size:20px;margin-top:8px"><b>{y1}</b> · {n1} ministries</div></div>'
          '</div></div><div class="foot"><span>Size of a cell = the number of subjects the Allocation of Business Rules give it</span><span>orgpedia.in</span></div>')
  await card(b, body, ui / "img" / "og" / "home.jpg")
  body = (BAR + '<div style="display:flex;gap:30px;padding:34px 40px 0">'
          '<div style="flex:1"><div style="font-size:40px;font-weight:800;line-height:1.12;letter-spacing:-.01em">The Allocation of Business Rules, 1961</div>'
          '<div style="font-size:23px;color:#4b5563;margin-top:16px;line-height:1.4">Every amendment, read from the gazette, and the Rules as they stood after each: which ministry handles which subject.</div></div>'
          f'<img src="{uri(last)}" style="width:560px;height:336px;object-fit:cover"></div>'
          '<div class="foot"><span>Source: cabsec.gov.in · read and checked by orgpedia</span><span>orgpedia.in</span></div>')
  await card(b, body, ui / "img" / "og" / "docs.jpg")
  print("poster, home and docs previews")


def years(tl: dict, u: dict) -> tuple[str, str | None]:
  date = {f["series"]: f["date"] for f in tl["frames"]}
  a = (date.get(u["born"]) or tl["frames"][0]["date"])[:4]
  return a, (None if u.get("ended") is None else (date.get(u["ended"]) or "")[:4])


async def ministries(b, port: int, ui: Path, tl: dict, only: list[str] | None) -> None:
  units = tl["units"]
  pg = await b.new_page(viewport={"width": 1000, "height": 700}, device_scale_factor=1.5)
  n = 0
  for uid, u in units.items():
    if not u.get("slug") or (only and u["slug"] not in only and uid not in only): continue
    await ready(pg, f"http://127.0.0.1:{port}/index.html?unit={uid}")
    png = await stage(pg, "player.dir.T - 0.05")
    # crop in around the ministry's cell, so it reads at a preview's size
    fx, fy, fr = await pg.evaluate("""() => { const st = player.st, id = [...data.tl.center].reverse().find(i => st.cells[i]) || Object.keys(st.cells)[0], c = st.cells[id];
      const [x, y] = renderer.toScreen(st, c.x, c.y); return [x / W, y / H, Math.max(c.r, 8) * st.cam.s / W]; }""")
    im = Image.open(io.BytesIO(png)); w, h = im.size; z = max(1.0, min(2.2, 0.11 / max(fr, 1e-3)))
    cw, ch = w / z, h / z; x0 = min(max(fx * w - cw / 2, 0), w - cw); y0 = min(max(fy * h - ch / 2, 0), h - ch)
    buf = io.BytesIO(); im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((w, h), Image.LANCZOS).save(buf, "PNG"); png = buf.getvalue()
    names = list(dict.fromkeys(nm["name"] for nm in u["names"]))
    line = [x for x in u.get("line", [uid]) if x in units]
    a, z = years(tl, u)
    since = (f"since {a}" if z is None else f"{a}–{z}") + (f" · its line since {years(tl, units[line[0]])[0]}" if len(line) > 1 and line[0] != uid else "")
    formerly = " · ".join(names[:-1][::-1][:3])
    t = names[-1]
    body = (BAR + '<div style="display:flex;gap:30px;padding:34px 40px 0">'
            f'<div style="flex:1;min-width:0"><div style="font-size:{40 if len(t) < 40 else 32}px;font-weight:800;line-height:1.12;letter-spacing:-.01em">{E(t)}</div>'
            f'<div style="font-size:23px;color:#4b5563;margin-top:14px">{E(since)}</div>'
            + (f'<div style="font-size:19px;color:#4b5563;margin-top:12px;line-height:1.35">Formerly {E(formerly)}</div>' if formerly else "")
            + '<div style="font-size:21px;margin-top:22px;color:#111827">Its history: every change, the orders that made them, its subjects.</div></div>'
            f'<img src="{uri(png)}" style="width:540px;height:324px;object-fit:cover"></div>'
            '<div class="foot"><span>From the Allocation of Business Rules, 1961</span><span>orgpedia.in</span></div>')
    await card(b, body, ui / "img" / "og" / "ministry" / f"{u['slug']}.jpg")
    n += 1
    if n % 20 == 0: print(f"{n} ministries", flush=True)
  await pg.close()
  print(f"{n} ministry previews")


ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#000"/><circle cx="32" cy="32" r="25" fill="#fff"/><text x="32" y="41.5" font-family="ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif" font-size="27" font-weight="600" text-anchor="middle" fill="#000"><tspan fill="#3b82f6">o</tspan>p</text></svg>"""


async def icons(b, ui: Path) -> None:
  """orgpedia's mark as the site's icon (U79): an SVG, and PNGs for older browsers and phones' home screens."""
  (ui / "img").mkdir(parents=True, exist_ok=True); (ui / "img" / "icon.svg").write_text(ICON, encoding="utf-8")
  for name, px in (("apple-touch-icon.png", 180), ("icon-32.png", 32), ("icon-192.png", 192), ("icon-512.png", 512)):
    pg = await b.new_page(viewport={"width": px, "height": px})
    svg = ICON.replace("<svg ", f'<svg width="{px}" height="{px}" ')
    await pg.set_content(f"<html><body style='margin:0;background:transparent'>{svg}</body></html>")
    (ui / "img" / name).write_bytes(await pg.screenshot(type="png", omit_background=True)); await pg.close()
  print("icons")


async def main_async(ui: Path, what: str, only: list[str] | None) -> None:
  port = serve(ui)
  tl = json.loads((ui / "timeline.json").read_text(encoding="utf-8"))
  async with async_playwright() as p:
    b = await p.chromium.launch(args=["--no-sandbox", "--no-proxy-server"])
    if what in ("all", "home"): await poster_and_home(b, port, ui, tl); await icons(b, ui)
    if what in ("all", "ministries"): await ministries(b, port, ui, tl, only)
    await b.close()


def main() -> None:
  ap = argparse.ArgumentParser()
  ap.add_argument("ui", nargs="?", default="ui")
  ap.add_argument("--what", default="all", choices=["all", "home", "ministries"])
  ap.add_argument("--only", nargs="*", help="ministry slugs or ids")
  a = ap.parse_args()
  asyncio.run(main_async(Path(a.ui).resolve(), a.what, a.only))


if __name__ == "__main__":
  main()
