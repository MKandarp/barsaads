"""Batch 2: 20 Barsa ads built on proven jewellery-ad patterns.
Prices/offers from barsabykcg.com (27 Nov 2026).  Run:
  CHROME_PATH=/path/to/chrome python build_batch2.py [01 02 ...]
"""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from build_ads import page, IMG, STRIP

HERE = Path(__file__).parent
OUT = HERE / "batch2" / "png"


def R(n):  # ₹ formatting
    return f"₹{n:,}"


def price_html(p, mrp=None, size=48, light=False, off=True):
    s = f"<span class='price' style='font-size:{size}px'>{R(p)}</span>"
    if mrp:
        op = "opacity:.55;" if light else "color:var(--mute);"
        s += f" <span style='text-decoration:line-through;{op}font-size:{int(size*.6)}px'>{R(mrp)}</span>"
        if off:
            pct = round(100 - 100 * p / mrp)
            col = "var(--gold2)" if light else "var(--gold)"
            s += f" <span style='color:{col};font-weight:600;font-size:{int(size*.55)}px'>{pct}% OFF</span>"
    return s


def logo(color="var(--ink)", size=26, align="left"):
    return f"<div class='logo' style='font-size:{size}px;color:{color};text-align:{align}'>BARSA</div>"


# ---------------------------------------------------------------- templates
def t_hero(w, h, img, l1, l2, name, p, mrp=None, dark=True, badge=None, pos="center 30%", sub=None):
    tall = h > 1500
    fg = "var(--cream)" if dark else "var(--ink)"
    acc = "var(--gold2)" if dark else "var(--gold)"
    shade = ("rgba(42,29,20,0) 40%,rgba(42,29,20,.9) 78%" if dark
             else "rgba(244,236,225,0) 42%,rgba(244,236,225,.96) 78%")
    b = f"<div class='badge' style='font-size:16px;padding:8px 14px;{'background:var(--gold2);color:var(--ink)' if dark else ''}'>{badge}</div>" if badge else ""
    return page(w, h, f"""
<div class='bg' style="background-image:url('{IMG(img)}');background-position:{pos}"></div>
<div style='position:absolute;inset:0;background:linear-gradient(180deg,{shade})'></div>
<div style='position:absolute;top:{140 if tall else 50}px;left:60px'>{logo(fg if dark else 'var(--ink)', 28)}</div>
<div style='position:absolute;left:60px;right:60px;bottom:{250 if tall else 100}px;color:{fg}'>
  {b}
  <div class='serif' style='font-size:{96 if tall else 88}px;line-height:1;font-weight:500;margin-top:{14 if b else 0}px'>{l1}</div>
  <div class='serif' style='font-size:{96 if tall else 88}px;line-height:1.03;font-style:italic;color:{acc}'>{l2}</div>
  {f"<div style='font-size:24px;margin-top:14px;opacity:.85'>{sub}</div>" if sub else ""}
  <div style='margin-top:18px;font-size:22px;letter-spacing:.18em;text-transform:uppercase;opacity:.85'>{name}</div>
  <div style='margin-top:4px'>{price_html(p, mrp, 50, light=dark)}</div>
</div>{STRIP}""")


def t_grid(w, h, title1, title2, sub, items, bg="var(--cream)"):
    tall = h > 1500
    tile = 470
    img_h = 470 if tall else 390
    tiles = "".join(f"""<div style='background:#fff;width:{tile}px'>
      <div style="height:{img_h}px;background:url('{IMG(f)}') center/cover"></div>
      <div style='padding:12px 16px'><div style='font-size:21px;font-weight:500'>{n}</div>
      <div style='font-size:24px;margin-top:2px'>{price_html(p, m, 24, off=False)}</div></div></div>"""
                    for f, n, p, m in items)
    return page(w, h, f"""<div style='position:absolute;inset:0;background:{bg}'></div>
<div style='position:relative;text-align:center;padding-top:{130 if tall else 44}px'>
  {logo(size=24, align='center')}
  <div class='serif' style='font-size:{90 if tall else 76}px;font-weight:500;line-height:1;margin-top:{30 if tall else 14}px'>{title1} <i style='color:var(--gold)'>{title2}</i></div>
  <div style='font-size:24px;color:var(--mute);margin-top:12px;letter-spacing:.04em'>{sub}</div>
</div>
<div style='position:relative;display:grid;grid-template-columns:{tile}px {tile}px;gap:20px;justify-content:center;margin-top:{60 if tall else 26}px'>{tiles}</div>
{STRIP}""")


def t_notes(w, h, title, rows, total, imgs, footer):
    tall = h > 1500
    lines = "".join(f"<div style='display:flex;justify-content:space-between;padding:14px 0;border-bottom:1px solid #e9e4dc'>"
                    f"<span>{'☑️ ' if True else ''}{n}</span><b>{R(p)}</b></div>" for n, p in rows)
    thumbs = "".join(f"<div style=\"flex:1;height:{600 if tall else 340}px;background:url('{IMG(f)}') center/cover;border-radius:14px\"></div>" for f in imgs)
    return page(w, h, f"""<div style='position:absolute;inset:0;background:#FBF8F2'></div>
<div style='position:relative;padding:{260 if tall else 60}px 70px 0;font-family:-apple-system,"Inter",sans-serif;color:#1c1c1e'>
  <div style='color:#C9962E;font-size:26px;font-weight:600'>‹ Notes</div>
  <div style='font-size:{68 if tall else 52}px;font-weight:800;margin-top:24px;line-height:1.1'>{title}</div>
  <div style='font-size:20px;color:#8e8e93;margin-top:8px'>27 November · Barsa by KCG</div>
  <div style='font-size:{42 if tall else 33}px;margin-top:26px'>{lines}</div>
  <div style='font-size:{38 if tall else 34}px;font-weight:700;margin-top:22px'>{total}</div>
  <div style='display:flex;gap:14px;margin-top:{50 if tall else 30}px'>{thumbs}</div>
  <div style='font-size:24px;color:#8e8e93;margin-top:24px'>{footer}</div>
</div>{STRIP}""")


def t_checklist(w, h, img, title1, title2, ticks, pos="center 25%"):
    tall = h > 1500
    tk = "".join(f"<div style='display:flex;gap:16px;align-items:center;margin-top:{20 if tall else 14}px'>"
                 f"<span style='width:38px;height:38px;border-radius:50%;background:var(--gold);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:22px;flex:none'>✓</span>"
                 f"<span>{t}</span></div>" for t in ticks)
    return page(w, h, f"""
<div style='display:flex;flex-direction:{"column" if tall else "row"};height:100%'>
  <div style="flex:{"0 0 820px" if tall else "0 0 470px"};background:url('{IMG(img)}') {pos}/cover"></div>
  <div style='flex:1;padding:{"50px 70px 120px" if tall else "60px 50px 90px"};display:flex;flex-direction:column;justify-content:center'>
    {logo(size=24)}
    <div class='serif' style='font-size:{78 if tall else 60}px;line-height:1.02;font-weight:500;margin-top:24px'>{title1}<br><i style='color:var(--gold)'>{title2}</i></div>
    <div style='font-size:{30 if tall else 25}px;margin-top:20px'>{tk}</div>
  </div>
</div>
<div class='strip' style='{"" if tall else "left:470px;"}'>Shop at barsabykcg.com</div>""")


def t_triptych(w, h, imgs, l1, l2, name, p, mrp):
    tall = h > 1500
    panels = "".join(f"<div style=\"flex:1;background:url('{IMG(f)}') center/cover\"></div>" for f in imgs)
    return page(w, h, f"""
<div style='text-align:center;padding-top:{130 if tall else 46}px'>
  {logo(size=24, align='center')}
  <div class='serif' style='font-size:{96 if tall else 82}px;line-height:1;font-weight:500;margin-top:{30 if tall else 16}px'>{l1} <i style='color:var(--gold)'>{l2}</i></div>
</div>
<div style='display:flex;gap:14px;padding:0 40px;margin-top:{50 if tall else 30}px;height:{1150 if tall else 830}px;flex-direction:{"column" if tall else "row"}'>{panels}</div>
<div style='position:absolute;left:0;right:0;bottom:{90 if tall else 70}px;text-align:center'>
  <span style='font-size:22px;letter-spacing:.18em;text-transform:uppercase'>{name}</span> &nbsp; {price_html(p, mrp, 40)}
</div>{STRIP}""")


def t_bigtype(w, h, img, words, sub, name, p, mrp, bg="#A87A2F", fg="#2A1D14"):
    tall = h > 1500
    size = 210 if tall else 190
    return page(w, h, f"""<div style='position:absolute;inset:0;background:{bg}'></div>
<div style='position:absolute;top:{140 if tall else 54}px;left:64px'>{logo(fg, 28)}</div>
<div style='position:absolute;left:58px;top:{260 if tall else 120}px;color:{fg};font-family:Jost;font-weight:600;font-size:{size}px;line-height:.86;letter-spacing:-.02em'>{words}</div>
<div style="position:absolute;right:-60px;bottom:{400 if tall else 40}px;width:{600 if tall else 640}px;height:{600 if tall else 640}px;border-radius:50%;background:url('{IMG(img)}') center/cover;border:14px solid var(--cream)"></div>
<div style='position:absolute;left:64px;bottom:{230 if tall else 110}px;color:{fg};max-width:{480 if tall else 420}px'>
  <div style='font-size:28px;line-height:1.35'>{sub}</div>
  <div style='margin-top:18px;font-size:20px;letter-spacing:.16em;text-transform:uppercase'>{name}</div>
  <div style='margin-top:4px'><span class='price' style='font-size:56px'>{R(p)}</span> <span style='text-decoration:line-through;opacity:.6;font-size:30px'>{R(mrp)}</span></div>
</div>
<div class='strip' style='background:{fg};color:{bg}'>Anti-tarnish brass · Free delivery above ₹899</div>""")


def t_bundle(w, h, title1, title2, items, total_line, extra, dark=False):
    tall = h > 1500
    bg, fg = ("var(--ink)", "var(--cream)") if dark else ("var(--cream)", "var(--ink)")
    n = len(items)
    cw = (960 - 30 * (n - 1)) // n
    ch = (1180 if tall else 790) if n == 2 else (1120 if tall else 720)
    cards = "<div style='font-size:60px;align-self:center;color:var(--gold)'>+</div>".join(
        f"""<div style='width:{cw}px'><div style="height:{ch}px;background:url('{IMG(f)}') center/cover"></div>
        <div style='font-size:22px;margin-top:10px'>{nm}</div><div style='font-size:28px'>{price_html(p, None, 28)}</div></div>"""
        for f, nm, p in items)
    return page(w, h, f"""<div style='position:absolute;inset:0;background:{bg}'></div>
<div style='position:relative;color:{fg};text-align:center;padding-top:{130 if tall else 44}px'>
  {logo(fg, 24, 'center')}
  <div class='serif' style='font-size:{90 if tall else 76}px;line-height:1;font-weight:500;margin-top:{26 if tall else 12}px'>{title1} <i style='color:var(--gold2)'>{title2}</i></div>
</div>
<div style='position:relative;color:{fg};display:flex;gap:0;justify-content:space-between;padding:0 60px;margin-top:{50 if tall else 24}px'>{cards}</div>
<div style='position:relative;color:{fg};text-align:center;margin-top:{40 if tall else 18}px'>
  <div style='font-size:{50 if tall else 44}px;font-weight:600'>{total_line}</div>
  <div style='font-size:{28 if tall else 25}px;color:var(--gold2);margin-top:6px'>{extra}</div>
</div>{STRIP}""")


def t_chat(w, h, img, msgs, name, p, mrp, pos="center 30%"):
    tall = h > 1500
    bub = ""
    for who, text in msgs:
        me = who == "me"
        bub += (f"<div style='display:flex;justify-content:{'flex-end' if me else 'flex-start'};margin-top:16px'>"
                f"<div style='max-width:640px;padding:18px 24px;border-radius:30px;font-size:{38 if tall else 34}px;line-height:1.3;"
                f"background:{'#C9962E' if me else '#ECE6DC'};color:{'#fff' if me else '#1c1c1e'}'>{text}</div></div>")
    return page(w, h, f"""<div style='position:absolute;inset:0;background:#FBF8F2'></div>
<div style='position:relative;padding:{140 if tall else 50}px 60px 0;font-family:-apple-system,"Inter",sans-serif'>
  <div style='text-align:center;font-size:26px;color:#8e8e93'>Bestie 💛</div>
  {bub}
  <div style='display:flex;justify-content:flex-end;margin-top:16px'>
    <div style='width:{660 if tall else 600}px;border-radius:26px;overflow:hidden;background:#fff;box-shadow:0 6px 24px rgba(0,0,0,.08)'>
      <div style="height:{880 if tall else 640}px;background:url('{IMG(img)}') {pos}/cover"></div>
      <div style='padding:18px 22px;font-size:27px'><div style='color:#8e8e93;font-size:17px'>barsabykcg.com</div><b>{name}</b> · {R(p)} <span style='text-decoration:line-through;color:#8e8e93'>{R(mrp)}</span></div>
    </div>
  </div>
</div>{STRIP}""")


# ---------------------------------------------------------------- the 20 ads
S = "barsa-"
ADS = {
 "01_basic-outfit": lambda w, h: t_hero(w, h, S+"solara-spiral-hoops_1.jpg", "Basic outfit?", "Not with these.",
        "Solara Spiral Hoops", 399, 699, pos="center 20%"),
 "02_wait-299": lambda w, h: t_bigtype(w, h, S+"aura-oval-hoops-small_1.jpg", "WAIT.<br>₹299?", "Everyday gold hoops that go with literally everything.",
        "Aura Oval Hoops", 299, 499),
 "03_notes-on-repeat": lambda w, h: t_notes(w, h, "jewellery I wear on repeat 🤍",
        [("Celeste Hoops (small)", 349), ("Veya Woven Brass Ring", 320), ("Linked Hearts Chain", 315), ("Chunky Cuff", 399)],
        "Total: ₹1,383 → free delivery ✨",
        [S+"celeste-hoops-small_1.jpg", S+"veya-woven-brass-ring_1.jpg", S+"linked-hearts-chain_1.jpg", "untitled-oct17_03-35-46_0.jpg"],
        "Anti-tarnish brass · 10% off your first order above ₹499"),
 "04_secret-santa": lambda w, h: t_grid(w, h, "Secret Santa,", "sorted.", "Gifts she'll actually wear – all under ₹350.",
        [(S+"tulip-earrings_0.jpg", "Tulip Earrings", 349, 499), (S+"ripple-wave-ring_0.jpg", "Ripple Wave Ring", 210, 450),
         (S+"feather-cuff-no-pierce_1.jpg", "Feather Ear Cuff", 275, 500), (S+"golden-orb-drops_0.jpg", "Golden Orb Drops", 329, 550)]),
 "05_nye-look": lambda w, h: t_bundle(w, h, "New Year's Eve", "look, done.",
        [(S+"celestial-orbit-layered-necklace_1.jpg", "Celestial Orbit Layered Necklace", 899), (S+"molten-disc-drops_1.jpg", "Molten Disc Drops", 399)],
        "Both for ₹1,298", "+ free delivery · anti-tarnish brass", dark=True),
 "06_splurged": lambda w, h: t_hero(w, h, S+"elara-statement-brass-cuff_1.jpg", "Looks like you splurged.", "You didn't.",
        "Elara Statement Brass Cuff", 449, 899, dark=False, pos="center 40%"),
 "07_three-moods": lambda w, h: t_triptych(w, h, ["untitled-aug24_17-19-41_0.jpg", "untitled-aug24_17-19-41_1.jpg", "untitled-aug24_17-19-41_2.jpg"],
        "One cuff.", "Three moods.", "Wild Muse Cuff", 499, 1000),
 "08_every-piece": lambda w, h: t_checklist(w, h, S+"infinity-collar-necklace_1.jpg", "What comes with", "every Barsa piece",
        ["Premium brass, gold-tone finish", "Anti-tarnish plating", "Dispatched in 1–2 working days", "Metro delivery in 2–4 days",
         "Free delivery above ₹899", "10% off your first order above ₹499"]),
 "09_no-reason": lambda w, h: t_hero(w, h, "untitled-sep10_18-42-08_1.jpg", "For no reason", "at all. 🤍",
        "Iridescent Dragonfly Earrings", 799, 1000, sub="Because you don't need an occasion to treat yourself.", pos="center 25%"),
 "10_mehendi-night": lambda w, h: t_hero(w, h, S+"noorika-jewellery-set_1.jpg", "Mehendi night.", "Main character.",
        "Noorika Jewellery Set", 1999, 2500, badge="Wedding season edit", sub="Add earrings → free gift on orders ₹2,499+", pos="center 20%"),
 "11_9to5": lambda w, h: t_bundle(w, h, "9 to 5.", "5 to 9.",
        [(S+"aster-golden-hoops_1.jpg", "Aster Golden Hoops", 399), (S+"link-necklace_1.jpg", "Link Necklace", 629)],
        "Both for ₹1,028", "Office to dinner, no change needed · free delivery"),
 "12_ear-stack": lambda w, h: t_grid(w, h, "Build your", "ear stack.", "No piercing needed. Slide on, stay put. ₹275 each.",
        [(S+"golden-dragonfly-whisper-ear-cuff-no-pierce-copy_1.jpg", "Golden Dragonfly Cuff", 275, 500), ("untitled-sep9_13-37-56_1.jpg", "Silver Dragonfly Cuff", 275, 500),
         (S+"feather-cuff-no-pierce_0.jpg", "Feather Cuff", 275, 500), (S+"tidal-ear-cuff-no-pierce_1.jpg", "Tidal Ear Cuff", 275, 500)]),
 "13_free-gift": lambda w, h: t_bundle(w, h, "Unlock a", "free gift. 🎁",
        [(S+"rajsi-coin-set_1.jpg", "Rajsi Coin Set", 1999), (S+"aster-silver-hoops_0.jpg", "Aster Silver Hoops", 399), (S+"silver-teardrop-earrings_0.jpg", "Silver Teardrop Earrings", 199)],
        "₹2,597 → free gift unlocked", "Free gift on every order above ₹2,499", dark=True),
 "14_just-landed": lambda w, h: t_grid(w, h, "Just", "landed.", "The new drop – sculpted, hammered, made to be noticed.",
        [(S+"celeste-starburst-studs_0.jpg", "Celeste Starburst Studs", 399, 599), (S+"art-form-drops_0.jpg", "Art Form Drops", 349, 599),
         (S+"seashell-radiance-drops_0.jpg", "Seashell Radiance Drops", 399, 599), (S+"sienna-hammered-hoops_0.jpg", "Sienna Hammered Hoops", 399, 599)]),
 "15_team-silver": lambda w, h: t_hero(w, h, S+"silver-teardrop-earrings_1.jpg", "Team silver?", "This one's for you.",
        "Silver Teardrop Earrings", 199, 450, pos="center 20%"),
 "16_belt": lambda w, h: t_hero(w, h, S+"eclipse-belt_1.jpg", "The accessory", "nobody else is wearing.",
        "Eclipse Belt", 999, 1599, dark=False, pos="center 35%"),
 "17_ring-stack": lambda w, h: t_grid(w, h, "Stack 3 rings", "under ₹700.", "Serpentine + Ripple Wave + Ripple = ₹699.",
        [(S+"the-serpentine-antique-brass-ring_0.jpg", "Serpentine Antique Ring", 189, None), (S+"ripple-wave-ring_1.jpg", "Ripple Wave Ring", 210, 450),
         (S+"ripple-ring_0.jpg", "Ripple Ring", 300, 499), (S+"veya-woven-brass-ring_1.jpg", "Veya Woven Ring", 320, 490)]),
 "18_all-drama": lambda w, h: t_bigtype(w, h, S+"feather-cascade-ear-cuff-single_1.jpg", "ONE EAR.<br>ALL THE<br>DRAMA.",
        "A cascading feather ear cuff. No second earring needed.", "Feather Cascade Ear Cuff", 669, 1200, bg="#2A1D14", fg="#F4ECE1"),
 "19_price-drop": lambda w, h: t_hero(w, h, S+"tassel-cascade-necklace_1.jpg", "The only necklace", "your outfit needs.",
        "Tassel Cascade Necklace", 599, 1300, badge="Price drop", pos="center 25%"),
 "20_christmas-hint": lambda w, h: t_chat(w, h, S+"pisces-paradigm-cuff_1.jpg",
        [("them", "what do you want for christmas?? 🎄"), ("me", "funny you should ask 👀"), ("me", "this. just this.")],
        "Pisces Paradigm Cuff", 399, 799),
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sel = {k: v for k, v in ADS.items() if len(sys.argv) < 2 or k[:2] in sys.argv[1:]}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        for name, fn in sel.items():
            for label, (w, h) in {"feed": (1080, 1350), "story": (1080, 1920)}.items():
                html = HERE / f"_tmp_{name}_{label}.html"
                html.write_text(fn(w, h), encoding="utf-8")
                pg = b.new_page(viewport={"width": w, "height": h})
                pg.goto(html.as_uri())
                pg.wait_for_load_state("networkidle")
                pg.evaluate("document.fonts.ready")
                pg.screenshot(path=str(OUT / f"{name}_{label}.png"))
                pg.close()
                html.unlink()
        b.close()
    print("rendered", len(sel), "ads")
