"""Batch sheet fill: for each product link, render 4 different ads (feed + story, JPEG) and write copy.

  CHROME_PATH=... python ads/sheet_fill.py products_live.json rows.json  -> ads/sheet_ads/<handle>/ad{1-4}_{feed,story}.jpg
                                                                          + ads/sheet_ads/fill.json (cells for B..E per row)
rows.json: [[sheet_row_number, handle], ...]
Copy uses only facts from the product page + Barsa's site-wide offers (see AUTOFILL_RUNBOOK.md).
"""
import json
import math
import os
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from autofill import _html  # noqa: E402

IMG = HERE / "img"
OUT = HERE / "sheet_ads"
GH = "https://github.com/MKandarp/barsaads/blob/main/ads/sheet_ads"


def kind(p):
    title = p["title"].lower(); t = (" ".join(p["tags"]) + " " + title).lower()
    if re.search(r"\bset\b", title): return "set"
    if "belt" in title: return "belt"
    if "earring" in title or re.search(r"drops?\b|studs?\b|hoops?\b", title): return "earrings"
    if re.search(r"ear ?cuff|no pierce", title): return "earcuff"
    if re.search(r"\bring\b", title): return "ring"
    if re.search(r"cuff|bracelet|bangle|hand", title): return "cuff"
    if re.search(r"neck|chain|choker|necklace", title): return "necklace"
    if re.search(r"\bring\b|rings", t) and "earring" not in t: return "ring"
    if re.search(r"cuff|bracelet|bangle", t): return "cuff"
    if re.search(r"neck|chain|choker", t): return "necklace"
    return "earrings"


NOUN = {"earrings": "earrings", "earcuff": "ear cuff", "cuff": "cuff", "necklace": "necklace", "ring": "ring", "belt": "belt", "set": "set"}
STYLE = {
    "earrings": "Pair them with a sleek bun and a white shirt, or with your festive look.",
    "earcuff": "Slides on, no piercing needed. Stack it with your studs for an instant ear party.",
    "cuff": "Wear it solo for a statement, or stack it up. Office to dinner, no change needed.",
    "necklace": "Made for deep necks, camisoles and festive drapes alike.",
    "ring": "Stack it with your favourites or wear it solo.",
    "belt": "Cinch a dress, a saree or a co-ord set into a whole new look.",
    "set": "One set, every function this wedding season.",
}
HERO = [("Basic outfit?", "Not with these.", "Bold statement"), ("Statement {noun}.", "Not a statement price.", "Price anchor"),
        ("For no reason", "at all.", "Self-gifting"), ("Mehendi night.", "Main character.", "Occasion"),
        ("Looks like you splurged.", "You didn't.", "Price anchor"), ("New Year's Eve.", "Look, done.", "Occasion")]
BIG = [("WAIT.|₹{p}?", "{title} in anti-tarnish brass. Yes, really."), ("PAUSE.|LOOK.", "Your new favourite {noun} is ₹{p}."),
       ("SHINE|ON|REPEAT.", "The {noun} you'll reach for every single day."), ("ONE|PIECE.|ALL EYES.", "{title}. Made to be noticed.")]
STYLING = [("One {one}.", "Every outfit."), ("Desk to dinner.", "No change needed."), ("One piece.", "Three moods.")]
CHAT = [("where is your {noun} from?? 😍", "₹{p}. Barsa. you're welcome 💛"), ("omg did you splurge on that?", "₹{p} 😌 Barsa"),
        ("what do you want for christmas?? 🎄", "funny you should ask 👀 this."), ("need something for the sangeet!!", "sending you the link rn 💃")]


def first_sentence(html, title=""):
    """A clean one-line description from the product page: 'Finish/Style' facts when present, else the first real sentence."""
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).replace("&amp;", "&").strip()
    t = re.sub(r"\s+([,.!])", r"\1", t)
    fin = re.search(r"Finish:\s*([^:]+?)\s+(?:Style|Best|Perfect|SEO|Size|Material|Details|$)", t)
    sty = re.search(r"Style:\s*([^:]+?)\s+(?:Best|Perfect|SEO|Size|Material|Finish|Details|$)", t)
    if fin and sty:
        f, st = fin.group(1).strip().rstrip("."), sty.group(1).strip().rstrip(".")
        if len(st) < 70 and len(f) < 40 and "/" not in st and "/" not in f and len(st.split()) >= 2:
            st = st.lower()
            return f"{st[0].upper() + st[1:]} in premium brass with a {f.lower()} finish."
    t = re.sub(r"^(Product Description:?\s*)", "", t)
    t = re.sub(r"^((?:[A-Z][\w’']*[ ,–-]+){2,}?)(?=(?:Elegant|Delicate|Gracefully|Hypnotic|Subtle|Bold|Inspired|Make|Add|Meet)\b)", "", t)
    t = re.sub(r"^Barsa [\w ’'-]+? (?=(?:Elegant|Delicate|Gracefully|Minimal|Subtle|Bold|Inspired)\b)", "", t)
    t = t.replace(" • ", ". ").replace("•", "")
    m = re.match(r"(.{30,200}?[.!])\s", t + " ")
    out = (m.group(1) if m else (t[:160].rsplit(" ", 1)[0].rstrip(",;:–-") + "." if len(t) > 160 else t)).strip()
    if not m and len(out) > 90:  # run-on bullet text with no full stop: cut at the next capitalised word
        mm = re.match(r"^(.{20,}?[a-z]) (?=[A-Z][a-z]+ )", out)
        if mm: out = mm.group(1) + "."
    short = re.sub(r"\s*\(.*?\)", "", re.sub(r"^Barsa\s*[-–]?\s*", "", title)).strip()
    def _name(m):  # the site sometimes names a different product inside the description
        n = m.group(1).strip()
        return m.group(0) if (not short or n.lower() in short.lower() or short.lower() in n.lower()) else "Barsa " + short + m.group(2)
    out = re.sub(r"Barsa ((?:[A-Z][\w-]*\s?){1,5}?)(\s(?:are|is|feature|features|bring|brings|celebrates|necklace|earrings|bracelet)\b)", _name, out)
    if "silver" in short.lower():
        out = out.replace("Golden", "Silver").replace("golden", "silver")
    return out


def price_line(p, m):
    if not m or m <= p:
        return f"₹{p:,}"
    off = round(100 - 100 * p / m)
    return f"₹{p:,} (was ₹{m:,}) – {off}% off" if off >= 40 else f"Now ₹{p:,} (was ₹{m:,})"


def offer_line(p):
    if p >= 899:
        return "✔ Anti-tarnish brass ✔ Free delivery above ₹899 ✔ 10% off your first order above ₹499"
    return "✔ Anti-tarnish brass ✔ 10% off your first order above ₹499\nAdd another piece to unlock free delivery (₹899+)"


def fit(h, limit=40):
    return h if len(h) <= limit else h[:limit - 1].rstrip(" –·,") + "…"


def plan(i, prod, n_imgs):
    """Return 4 ad specs for product index i (rotates hooks across products)."""
    k = kind(prod); noun = NOUN[k]; p = prod["price"]; title = prod["title"]
    one = "pair" if k == "earrings" else noun
    fmt = lambda s: s.format(noun=noun, p=p, title=title, one=one)
    model = 1 if n_imgs > 1 else 0
    h1 = HERO[i % len(HERO)]
    b2 = BIG[i % len(BIG)]
    s3 = STYLING[i % len(STYLING)]
    c4 = CHAT[i % len(CHAT)]
    ads = [
        dict(layout="hero", img=model, l1=fmt(h1[0]), l2=fmt(h1[1]), pattern=h1[2]),
        dict(layout="bigtype", img=model, l1=fmt(b2[0]), l2=fmt(b2[1]), pattern="Pattern interrupt"),
        (dict(layout="triptych", img=0, l1=fmt(s3[0]), l2=fmt(s3[1]), pattern="Styling / demonstration") if n_imgs >= 3
         else dict(layout="hero-light", img=0, l1="Looks like you splurged." if h1[2] != "Price anchor" else fmt(s3[0]),
                   l2="You didn't." if h1[2] != "Price anchor" else fmt(s3[1]), pattern="Price anchor" if h1[2] != "Price anchor" else "Styling")),
        (dict(layout="chat", img=model, l1=fmt(c4[0]), l2=fmt(c4[1]), pattern="UGC-style chat") if i % 2 == 0
         else dict(layout="checklist", img=model, l1="What comes with", l2="every Barsa piece", pattern="Reassurance")),
    ]
    return ads


def copy_for(ad, prod):
    k = kind(prod); p, m, title = prod["price"], prod["mrp"], prod["title"]
    desc = prod["desc"]
    off = round(100 - 100 * p / m) if m and m > p else 0
    hook = {
        "hero": f"{ad['l1']} {ad['l2']} ✨", "hero-light": f"{ad['l1']} {ad['l2']} 😌",
        "bigtype": f"{ad['l1'].replace('|', ' ').title() if 'WAIT' not in ad['l1'] else 'Wait… ₹' + str(p) + '?'} 👀",
        "triptych": f"{ad['l1']} {ad['l2']} 💫", "chat": "Screenshot this and send it to your bestie 😉",
        "checklist": "What comes with every Barsa piece 🤍",
    }[ad["layout"]]
    if ad["layout"] == "checklist":
        body = [hook, "✔ Premium brass  ✔ Anti-tarnish plating  ✔ Dispatched in 1–2 working days  ✔ Metro delivery in 2–4 days",
                f"Pictured: {title}, {price_line(p, m).replace('Now ', 'now ')}.", desc, offer_line(p)]
    else:
        body = [hook, desc, price_line(p, m) + ".", STYLE[k], offer_line(p)]
    heads = {
        "hero": f"{title} – ₹{p:,}", "hero-light": f"{title} – {off}% Off" if off >= 20 else f"{title} – ₹{p:,}",
        "bigtype": f"{title} for ₹{p:,}", "triptych": f"One {'pair' if k == 'earrings' else NOUN[k]}, every outfit – ₹{p:,}",
        "chat": f"The {NOUN[k]} everyone asks about", "checklist": "Anti-tarnish brass, fast delivery",
    }
    h = heads[ad["layout"]]
    if len(h) > 40:
        short = re.sub(r"\s*\(.*?\)", "", title).strip()
        for cand in (h.replace(title, short), f"{short} – ₹{p:,}", re.sub(r"\s+(Earrings|Necklace)$", "", short) + f" – ₹{p:,}", short):
            if len(cand) <= 40:
                h = cand; break
        else:
            h = fit(short)
    return "\n".join(body), h


def main(products_json, rows_json):
    live = {p["handle"]: p for p in json.load(open(products_json))}
    rows = json.load(open(rows_json))
    OUT.mkdir(exist_ok=True)
    results = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        pages = {sz: b.new_page(viewport={"width": 1080, "height": h}) for sz, h in (("feed", 1350), ("story", 1920))}
        for i, (row, handle) in enumerate(rows):
            raw = live[handle]; v = raw["variants"][0]
            imgs = [str(IMG / f"{handle}_{j}.jpg") for j in range(3) if (IMG / f"{handle}_{j}.jpg").exists()]
            prod = {"handle": handle, "title": re.sub(r"^Barsa\s*[-–]?\s*", "", raw["title"]).strip(), "price": int(float(v["price"])),
                    "mrp": int(float(v["compare_at_price"])) if v.get("compare_at_price") else None,
                    "tags": raw["tags"], "desc": first_sentence(raw.get("body_html"), raw["title"]),
                    "available": any(x["available"] for x in raw["variants"])}
            if not prod["available"]:
                results.append({"row": row, "handle": handle, "oos": True}); continue
            if not imgs:
                results.append({"row": row, "handle": handle, "nophoto": True}); continue
            d = OUT / handle; d.mkdir(exist_ok=True)
            ads = plan(i, prod, len(imgs))
            cells = []
            for n, ad in enumerate(ads, 1):
                img = Path(imgs[min(ad["img"], len(imgs) - 1)]).name
                badge = "★ Bestseller" if "tag__Bestseller" in prod["tags"] and ad["layout"].startswith("hero") else None
                only = os.environ.get("RENDER_ONLY")
                for sz, (w, h) in (() if only is not None and handle not in only.split(",") else (("feed", (1080, 1350)), ("story", (1080, 1920)))):
                    html = HERE / f"_tmp_fill_{sz}.html"
                    html.write_text(_html(ad["layout"], w, h, prod, imgs, img, ad["l1"], ad["l2"], badge), encoding="utf-8")
                    pg = pages[sz]; pg.goto(html.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
                    pg.screenshot(path=str(d / f"ad{n}_{sz}.jpg"), type="jpeg", quality=86)
                pt, hl = copy_for(ad, prod)
                cells.append({"n": n, "pattern": ad["pattern"], "layout": ad["layout"], "primary": pt, "headline": hl,
                              "feed": f"{GH}/{handle}/ad{n}_feed.jpg", "story": f"{GH}/{handle}/ad{n}_story.jpg"})
            results.append({"row": row, "handle": handle, "ads": cells})
            print(f"✓ row {row} {handle}", flush=True)
        b.close()
    for f in HERE.glob("_tmp_fill_*.html"):
        f.unlink()
    (OUT / "fill.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
