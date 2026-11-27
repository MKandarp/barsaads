"""Sheet autofill helper: product link -> product data + rendered ad images.

Used by the scheduled "Barsa sheet autofill" run (see ads/AUTOFILL_RUNBOOK.md).

  python ads/autofill.py fetch  <product-url>                       # prints product JSON, downloads photos
  python ads/autofill.py render <handle> --variant 1..4 --layout hero|hero-light|bigtype|triptych|checklist|chat
                                --l1 "..." --l2 "..." [--img N] [--badge TEXT]
                                # writes ads/autofill/png/<handle>_ad<variant>_{feed,story}.png

barsabykcg.com sits behind a Cloudflare check, so product data is read through a real
(headless) browser session, never with plain HTTP.
"""
import argparse
import json
import os
import re
import ssl
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
IMG_DIR = HERE / "img"
OUT = HERE / "autofill"
CHROME = os.environ.get("CHROME_PATH") or None


def _ssl_ctx():
    ca = "/root/.ccr/ca-bundle.crt"
    return ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()


def handle_from_url(url: str) -> str:
    m = re.search(r"/products/([^/?#]+)", url)
    if not m:
        raise SystemExit(f"Not a product link: {url}")
    return m.group(1)


def fetch(url: str) -> dict:
    from playwright.sync_api import sync_playwright
    handle = handle_from_url(url)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page()
        pg.goto("https://barsabykcg.com/", timeout=60000)
        pg.wait_for_timeout(5000)  # let the Cloudflare check finish
        data = pg.evaluate("""async (h) => { const r = await fetch('/products/' + h + '.js');
                                             return r.ok ? r.json() : {error: r.status}; }""", handle)
        b.close()
    if "error" in data:
        raise SystemExit(f"Could not read product {handle}: HTTP {data['error']}")
    v = data["variants"][0]
    imgs = []
    IMG_DIR.mkdir(exist_ok=True)
    for i, src in enumerate(data.get("images", [])[:4]):
        src = ("https:" + src) if src.startswith("//") else src
        fn = IMG_DIR / f"{handle}_{i}.jpg"
        for attempt in range(4):
            if fn.exists():
                break
            try:
                req = urllib.request.Request(src + ("&" if "?" in src else "?") + "width=1200",
                                             headers={"User-Agent": "Mozilla/5.0"})
                fn.write_bytes(urllib.request.urlopen(req, context=_ssl_ctx(), timeout=30).read())
            except Exception as e:  # 429s from the CDN are common: back off, then skip the photo
                print(f"image {i}: {e}", file=sys.stderr)
                time.sleep(3 * 2 ** attempt)
        if fn.exists():
            imgs.append(str(fn))
    if not imgs:
        raise SystemExit(f"No photos could be downloaded for {handle}")
    out = {
        "handle": handle,
        "url": f"https://barsabykcg.com/products/{handle}",
        "title": re.sub(r"^Barsa\s*[-–]\s*", "", data["title"]).strip(),
        "price": v["price"] // 100,
        "mrp": (v.get("compare_at_price") or 0) // 100 or None,
        "available": data.get("available"),
        "tags": data.get("tags", []),
        "description": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", data.get("description", ""))).strip()[:1500],
        "images": imgs,
    }
    return out


LAYOUTS = ["hero", "hero-light", "bigtype", "triptych", "checklist", "chat"]
TICKS = ["Premium brass, gold-tone finish", "Anti-tarnish plating", "Dispatched in 1–2 working days",
         "Metro delivery in 2–4 days", "Free delivery above ₹899", "10% off your first order above ₹499"]


def _html(layout, w, h, m, imgs, img, l1, l2, badge):
    import build_batch2 as B
    name, p, mrp = m["title"], m["price"], m["mrp"]
    if layout == "hero":
        return B.t_hero(w, h, img, l1, l2, name, p, mrp, dark=True, badge=badge, pos="center 25%")
    if layout == "hero-light":
        return B.t_hero(w, h, img, l1, l2, name, p, mrp, dark=False, badge=badge, pos="center 30%")
    if layout == "bigtype":   # l1 = big words (use | for line breaks), l2 = supporting sentence
        return B.t_bigtype(w, h, img, l1.upper().replace("|", "<br>"), l2, name, p, mrp or p)
    if layout == "triptych":  # needs 3 photos; repeats the best one if fewer
        three = [Path(x).name for x in imgs[:3]]
        while len(three) < 3:
            three.append(img)
        return B.t_triptych(w, h, three, l1, l2, name, p, mrp or p)
    if layout == "checklist":
        return B.t_checklist(w, h, img, l1, l2, TICKS)
    if layout == "chat":      # l1 = friend's message, l2 = your reply
        return B.t_chat(w, h, img, [("them", l1), ("me", l2)], name, p, mrp or p)
    raise SystemExit(f"Unknown layout {layout}; choose from {LAYOUTS}")


def render(handle, l1, l2, img_idx=1, badge=None, layout="hero", variant=1):
    from playwright.sync_api import sync_playwright
    meta_f = OUT / f"{handle}.json"
    if not meta_f.exists():
        raise SystemExit(f"Run fetch first (missing {meta_f})")
    m = json.loads(meta_f.read_text())
    imgs = m["images"]
    img = Path(imgs[min(img_idx, len(imgs) - 1)]).name
    (OUT / "png").mkdir(parents=True, exist_ok=True)
    paths = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        for label, (w, h) in {"feed": (1080, 1350), "story": (1080, 1920)}.items():
            html = HERE / f"_tmp_af_{handle}_{variant}_{label}.html"
            html.write_text(_html(layout, w, h, m, imgs, img, l1, l2, badge), encoding="utf-8")
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto(html.as_uri())
            pg.wait_for_load_state("networkidle")
            pg.evaluate("document.fonts.ready")
            out = OUT / "png" / f"{handle}_ad{variant}_{label}.png"
            pg.screenshot(path=str(out))
            pg.close()
            html.unlink()
            paths.append(str(out))
        b.close()
    return paths


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch"); f.add_argument("url")
    r = sub.add_parser("render"); r.add_argument("handle")
    r.add_argument("--l1", required=True); r.add_argument("--l2", required=True)
    r.add_argument("--img", type=int, default=1); r.add_argument("--badge")
    r.add_argument("--layout", default="hero", choices=LAYOUTS); r.add_argument("--variant", type=int, default=1)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    if a.cmd == "fetch":
        info = fetch(a.url)
        (OUT / f"{info['handle']}.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
        print(json.dumps(info, indent=1, ensure_ascii=False))
    else:
        for pth in render(a.handle, a.l1, a.l2, a.img, a.badge, a.layout, a.variant):
            print(pth)
