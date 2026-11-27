"""Renders Barsa by KCG ad creatives (feed 1080x1350 + story 1080x1920) to PNG.
Every product, price and offer below comes from barsabykcg.com (27 Nov 2026)."""
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
IMG = lambda n: (HERE / "img" / n).as_uri()

CSS = """
@import url('fonts.css');
*{box-sizing:border-box;margin:0;padding:0}
:root{--cream:#F4ECE1;--sand:#E8D9C4;--ink:#2A1D14;--gold:#A87A2F;--gold2:#C9A15A;--mute:#7A6656}
body{width:var(--w);height:var(--h);overflow:hidden;background:var(--cream);color:var(--ink);font-family:'Jost',sans-serif}
.serif{font-family:'Cormorant Garamond',serif}
.logo{font-family:'Cormorant Garamond',serif;font-weight:600;letter-spacing:.32em;font-size:34px}
.logo small{display:block;font-family:'Jost';font-weight:500;letter-spacing:.4em;font-size:13px;margin-top:2px;text-align:center}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
.badge{display:inline-block;background:var(--ink);color:var(--cream);font-weight:500;letter-spacing:.18em;font-size:20px;padding:10px 20px;text-transform:uppercase}
.price{font-family:'Jost';font-weight:600}
.mrp{text-decoration:line-through;color:var(--mute);font-weight:400}
.off{color:var(--gold);font-weight:600}
.cta{display:inline-block;background:var(--ink);color:var(--cream);font-weight:500;letter-spacing:.2em;font-size:24px;padding:20px 40px;text-transform:uppercase}
.strip{position:absolute;left:0;right:0;bottom:0;background:var(--ink);color:var(--sand);font-size:21px;letter-spacing:.12em;text-transform:uppercase;text-align:center;padding:18px}
"""


def page(w, h, body):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head>" \
           f"<body style='--w:{w}px;--h:{h}px;position:relative'>{body}</body></html>"


STRIP = "<div class='strip'>Anti-tarnish brass · Free delivery above ₹899 · Ships across India</div>"

# ------------------------------------------------------------------ ad 1
def ad_price_hero(w, h):
    tall = h > 1500
    return page(w, h, f"""
<div class='bg' style="background-image:url('{IMG('barsa-amara-cascade-drops_0.jpg')}');background-position:center 40%"></div>
<div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(244,236,225,.97) 0%,rgba(244,236,225,.85) {"22" if tall else "26"}%,rgba(244,236,225,0) {"38" if tall else "44"}%)'></div>
<div style='position:absolute;top:{"140" if tall else "56"}px;left:0;right:0;text-align:center'>
  <div class='logo'>BARSA<small>BY KCG</small></div>
  <div class='serif' style='font-size:{"92" if tall else "84"}px;line-height:1;font-weight:500;margin-top:{"48" if tall else "30"}px'>Statement earrings.</div>
  <div class='serif' style='font-size:{"92" if tall else "84"}px;line-height:1.05;font-style:italic;color:var(--gold)'>Not a statement price.</div>
</div>
<div style='position:absolute;left:56px;bottom:{"260" if tall else "110"}px;background:var(--cream);padding:28px 34px;box-shadow:0 10px 40px rgba(42,29,20,.15)'>
  <div class='badge' style='font-size:16px;padding:8px 14px'>★ Bestseller</div>
  <div class='serif' style='font-size:40px;font-weight:600;margin-top:14px'>Amara Cascade Drops</div>
  <div style='font-size:44px;margin-top:6px'><span class='price'>₹349</span>
    <span class='mrp' style='font-size:30px;margin-left:10px'>₹699</span> <span class='off' style='font-size:28px'>50% OFF</span></div>
</div>{STRIP}""")

# ------------------------------------------------------------------ ad 2
def ad_no_pierce(w, h):
    tall = h > 1500
    return page(w, h, f"""
<div class='bg' style="background-image:url('{IMG('barsa-golden-dragonfly-whisper-ear-cuff-no-pierce-copy_0.jpg')}');background-position:center 30%"></div>
<div style='position:absolute;inset:0;background:linear-gradient(90deg,rgba(42,29,20,.82) 0%,rgba(42,29,20,.55) 42%,rgba(42,29,20,0) 70%)'></div>
<div style='position:absolute;top:{"150" if tall else "70"}px;left:64px;color:var(--cream)'>
  <div class='logo' style='font-size:28px'>BARSA</div>
  <div class='serif' style='font-size:{"108" if tall else "96"}px;line-height:.95;font-weight:500;margin-top:{"90" if tall else "60"}px'>No<br>piercing?</div>
  <div class='serif' style='font-size:{"108" if tall else "96"}px;line-height:1;font-style:italic;color:var(--gold2)'>No<br>problem.</div>
  <div style='font-size:28px;margin-top:34px;max-width:430px;line-height:1.4;color:var(--sand)'>Brass ear cuffs that slide on and stay put. Zero holes needed.</div>
</div>
<div style='position:absolute;left:64px;bottom:{"280" if tall else "120"}px;color:var(--cream)'>
  <div style='font-size:22px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold2)'>Dragonfly Whisper Ear Cuff</div>
  <div style='font-size:52px;margin-top:6px'><span class='price'>₹275</span>
   <span style='text-decoration:line-through;opacity:.6;font-size:32px;margin-left:8px'>₹500</span></div>
</div>{STRIP}""")

# ------------------------------------------------------------------ ad 3
def ad_under_399(w, h):
    tall = h > 1500
    items = [("barsa-seashell-radiance-drops_0.jpg", "Seashell Radiance Drops", 399, 599),
             ("barsa-sienna-hammered-hoops_0.jpg", "Sienna Hammered Hoops", 399, 599),
             ("barsa-solara-spiral-hoops_0.jpg", "Solara Spiral Hoops", 399, 699),
             ("barsa-veya-geometric-studs_0.jpg", "Veya Geometric Studs", 359, 699)]
    tile = 470 if not tall else 470
    tiles = "".join(f"""<div style='background:#fff;width:{tile}px'>
      <div style="height:{tile - 70 if not tall else tile}px;background:url('{IMG(f)}') center/cover"></div>
      <div style='padding:12px 16px'><div style='font-size:21px;font-weight:500'>{n}</div>
      <div style='font-size:24px;margin-top:2px'><span class='price'>₹{p}</span> <span class='mrp' style='font-size:19px'>₹{m}</span></div></div></div>"""
                    for f, n, p, m in items)
    return page(w, h, f"""
<div style='text-align:center;padding-top:{"130" if tall else "46"}px'>
  <div class='logo' style='font-size:26px'>BARSA</div>
  <div class='serif' style='font-size:{"96" if tall else "80"}px;font-weight:500;line-height:1;margin-top:{"34" if tall else "18"}px'>Earrings <i style='color:var(--gold)'>under ₹399</i></div>
  <div style='font-size:24px;color:var(--mute);margin-top:12px;letter-spacing:.06em'>Pick 3 for every mood. Still under ₹1,200.</div>
</div>
<div style='display:grid;grid-template-columns:{tile}px {tile}px;gap:22px;justify-content:center;margin-top:{"60" if tall else "30"}px'>{tiles}</div>
{STRIP}""")

# ------------------------------------------------------------------ ad 4
def ad_wedding_set(w, h):
    tall = h > 1500
    return page(w, h, f"""
<div style='position:absolute;inset:0;background:#2A1D14'></div>
<div class='bg' style="left:{"0" if tall else "470"}px;top:{"620" if tall else "0"}px;background-image:url('{IMG('barsa-ganesh-heritage-set_0.jpg')}');background-position:center 35%"></div>
{"" if tall else "<div style='position:absolute;left:470px;top:0;bottom:0;width:120px;background:linear-gradient(90deg,#2A1D14,rgba(42,29,20,0))'></div>"}
{"<div style='position:absolute;left:0;right:0;top:620px;height:160px;background:linear-gradient(180deg,#2A1D14,rgba(42,29,20,0))'></div>" if tall else ""}
<div style='position:absolute;top:{"130" if tall else "70"}px;left:60px;width:{"960" if tall else "430"}px;color:var(--cream)'>
  <div class='logo' style='font-size:26px;color:var(--gold2)'>BARSA</div>
  <div style='font-size:21px;letter-spacing:.3em;text-transform:uppercase;color:var(--gold2);margin-top:{"40" if tall else "56"}px'>Wedding season edit</div>
  <div class='serif' style='font-size:{"84" if tall else "68"}px;line-height:1.02;font-weight:500;margin-top:14px'>The set your lehenga <i style='color:var(--gold2)'>has been waiting for.</i></div>
</div>
<div style='position:absolute;left:60px;bottom:{"250" if tall else "130"}px;color:var(--cream);{"background:rgba(42,29,20,.85);padding:24px 30px" if tall else ""}'>
  <div class='badge' style='background:var(--gold2);color:var(--ink);font-size:16px;padding:8px 14px'>★ Bestseller</div>
  <div class='serif' style='font-size:44px;font-weight:600;margin-top:14px'>Ganesh Heritage Set</div>
  <div style='font-size:20px;color:var(--sand);letter-spacing:.08em'>Necklace + earrings · oxidised brass</div>
  <div style='font-size:52px;margin-top:8px'><span class='price'>₹1,999</span>
    <span style='text-decoration:line-through;opacity:.55;font-size:30px;margin-left:8px'>₹2,500</span></div>
  <div style='font-size:21px;color:var(--gold2);margin-top:10px'>Add a pair of earrings → free gift on orders ₹2,499+</div>
</div>
<div class='strip' style='background:var(--gold2);color:var(--ink)'>Free delivery on this set · Anti-tarnish finish · Ships across India</div>""")

# ------------------------------------------------------------------ ad 5
def ad_cuff(w, h):
    tall = h > 1500
    return page(w, h, f"""
<div class='bg' style="background-image:url('{IMG('barsa-two-faced-sculptural-cuff_0.jpg')}');background-position:center 60%"></div>
<div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(244,236,225,0) 50%,rgba(244,236,225,.95) {"76" if tall else "80"}%)'></div>
<div style='position:absolute;top:{"140" if tall else "50"}px;left:0;right:0;text-align:center'><div class='logo'>BARSA<small>BY KCG</small></div></div>
<div style='position:absolute;bottom:{"250" if tall else "100"}px;left:0;right:0;text-align:center'>
  <div class='serif' style='font-size:{"100" if tall else "92"}px;line-height:1;font-weight:500'>One cuff.</div>
  <div class='serif' style='font-size:{"100" if tall else "92"}px;line-height:1;font-style:italic;color:var(--gold)'>Every outfit.</div>
  <div style='font-size:25px;color:var(--mute);margin-top:18px;letter-spacing:.06em'>Two-Faced Sculptural Cuff · hammered brass · free size</div>
  <div style='font-size:46px;margin-top:10px'><span class='price'>₹449</span> <span class='mrp' style='font-size:30px'>₹899</span> <span class='off' style='font-size:28px'>50% OFF</span></div>
</div>{STRIP}""")

# ------------------------------------------------------------------ ad 6
def ad_first_order(w, h):
    tall = h > 1500
    return page(w, h, f"""
<div style='display:flex;flex-direction:{"column" if tall else "row"};height:100%'>
 <div style="flex:{"0 0 1050px" if tall else "0 0 540px"};background:url('{IMG('barsa-meher-earrings_0.jpg')}') center/cover"></div>
 <div style='flex:1;display:flex;flex-direction:column;justify-content:center;padding:{"40px 70px 120px" if tall else "50px 54px 90px"}'>
  <div class='logo' style='font-size:26px;text-align:left'>BARSA</div>
  <div style='font-size:21px;letter-spacing:.28em;text-transform:uppercase;color:var(--gold);margin-top:{"30" if tall else "60"}px'>Welcome gift</div>
  <div class='serif' style='font-size:{"150" if tall else "136"}px;line-height:.9;font-weight:600;margin-top:10px'><span style="font-family:Jost;font-weight:500">10%</span> <span style='font-size:.45em;font-style:italic;font-weight:500'>off</span></div>
  <div class='serif' style='font-size:{"46" if tall else "40"}px;line-height:1.1;margin-top:8px'>your first Barsa piece</div>
  <div style='font-size:21px;color:var(--mute);margin-top:14px;line-height:1.5'>On first orders above ₹499.<br>Free delivery above ₹899.</div>
  <div style='margin-top:{"30" if tall else "36"}px'><span class='cta' style='font-size:21px;padding:18px 30px'>Shop now</span></div>
  <div style='font-size:19px;color:var(--mute);margin-top:22px'>Pictured: Meher Earrings · ₹369 · Bestseller</div>
 </div>
</div>""")


# ------------------------------------------------------------------ ad 7 (Modena Drops)
def ad_modena(w, h):
    tall = h > 1500
    return page(w, h, f"""
<div class='bg' style="background-image:url('{IMG('barsa-modena-drops_1.jpg')}');background-position:center 25%"></div>
<div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(42,29,20,0) 45%,rgba(42,29,20,.88) {"74" if tall else "78"}%)'></div>
<div style='position:absolute;top:{"140" if tall else "52"}px;left:60px'><div class='logo' style='font-size:28px;color:var(--cream);text-shadow:0 1px 8px rgba(0,0,0,.3)'>BARSA</div></div>
<div style="position:absolute;right:56px;top:{"150" if tall else "60"}px;width:{"300" if tall else "260"}px;height:{"300" if tall else "260"}px;border:8px solid var(--cream);background:url('{IMG('barsa-modena-drops_0.jpg')}') center/cover;box-shadow:0 10px 40px rgba(0,0,0,.25)"></div>
<div style='position:absolute;left:60px;right:60px;bottom:{"250" if tall else "110"}px;color:var(--cream)'>
  <div class='serif' style='font-size:{"96" if tall else "86"}px;line-height:1;font-weight:500'>Plain outfit.</div>
  <div class='serif' style='font-size:{"96" if tall else "86"}px;line-height:1.02;font-style:italic;color:var(--gold2)'>Main-character earrings.</div>
  <div style='display:flex;justify-content:space-between;align-items:flex-end;margin-top:26px'>
    <div><div style='font-size:22px;letter-spacing:.2em;text-transform:uppercase;color:var(--sand)'>Modena Drops · hammered brass</div>
    <div style='font-size:50px;margin-top:4px'><span class='price'>₹399</span> <span style='text-decoration:line-through;opacity:.55;font-size:30px'>₹599</span></div></div>
    <span class='cta' style='background:var(--cream);color:var(--ink);font-size:21px;padding:18px 30px'>Shop now</span>
  </div>
</div>{STRIP}""")

# ------------------------------------------------------------------ ad 8 (Greek Key Hoops)
def ad_greek_key(w, h):
    tall = h > 1500
    return page(w, h, f"""
<div style='text-align:center;padding-top:{"130" if tall else "50"}px'>
  <div class='logo' style='font-size:26px'>BARSA</div>
  <div class='serif' style='font-size:{"92" if tall else "80"}px;font-weight:500;line-height:1;margin-top:{"34" if tall else "20"}px'>Designer detail.</div>
  <div class='serif' style='font-size:{"92" if tall else "80"}px;font-style:italic;color:var(--gold);line-height:1.05'>Half the price.</div>
</div>
<div style='position:absolute;left:60px;right:60px;top:{"470" if tall else "300"}px;height:{"1240" if tall else "760"}px;display:grid;grid-template-columns:1.45fr 1fr;gap:18px'>
  <div style="background:url('{IMG('barsa-greek-key-hoops_0.jpg')}') center/cover"></div>
  <div style='display:grid;grid-template-rows:1.3fr 1fr;gap:18px'>
    <div style="background:url('{IMG('barsa-greek-key-hoops_1.jpg')}') center 40%/cover"></div>
    <div style='background:var(--ink);color:var(--cream);padding:24px;display:flex;flex-direction:column;justify-content:center'>
      <div style='font-size:19px;letter-spacing:.18em;text-transform:uppercase;color:var(--gold2)'>Greek Key Hoops</div>
      <div style='font-size:48px;margin-top:6px' class='price'>₹399</div>
      <div style='font-size:22px'><span style='text-decoration:line-through;opacity:.55'>₹799</span> <span style='color:var(--gold2);font-weight:600'>50% OFF</span></div>
    </div>
  </div>
</div>{STRIP}""")

# ------------------------------------------------------------------ ad 9 (8 Layer Chain)
def ad_8_layer(w, h):
    tall = h > 1500
    return page(w, h, f"""
<div style='display:flex;height:100%;flex-direction:{"column" if tall else "row"}'>
 <div style="flex:{"0 0 1060px" if tall else "0 0 600px"};background:url('{IMG('barsa-8-layer-chain_2.jpg')}') center 30%/cover"></div>
 <div style='flex:1;display:flex;flex-direction:column;justify-content:center;padding:{"30px 70px 110px" if tall else "40px 44px 90px"}'>
  <div class='logo' style='font-size:24px;text-align:left'>BARSA</div>
  <div class='serif' style='font-size:{"230" if tall else "190"}px;line-height:.85;font-weight:600;color:var(--gold);margin-top:{"20" if tall else "40"}px;font-family:Jost;font-weight:300'>8</div>
  <div class='serif' style='font-size:{"76" if tall else "52"}px;line-height:1.02;font-weight:500'>layers.<br><i style='color:var(--gold)'>One necklace.</i></div>
  <div style='font-size:{"28" if tall else "21"}px;color:var(--mute);margin-top:16px;line-height:1.5'>The full layered look without styling 8 chains. Gold-tone brass.</div>
  <div style='font-size:{"60" if tall else "46"}px;margin-top:16px'><span class='price'>₹799</span> <span class='mrp' style='font-size:{"36" if tall else "28"}px'>₹1,200</span></div>
  <div style='margin-top:20px'><span class='cta' style='font-size:{"24" if tall else "20"}px;padding:16px 28px'>Shop now</span></div>
 </div>
</div>
<div class='strip' style='{"" if tall else "left:600px;font-size:17px"}'>Anti-tarnish · Free delivery above ₹899</div>""")


ADS = {"01_bestseller-price": ad_price_hero, "02_no-pierce-cuff": ad_no_pierce,
       "03_under-399-grid": ad_under_399, "04_wedding-set": ad_wedding_set,
       "05_one-cuff": ad_cuff, "06_first-order-10off": ad_first_order,
       "07_modena-drops": ad_modena, "08_greek-key-hoops": ad_greek_key, "09_8-layer-chain": ad_8_layer}

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:  # e.g. python build_ads.py 07 08 09  -> render only those
        ADS = {k: v for k, v in ADS.items() if k[:2] in sys.argv[1:]}
    out = HERE / "png"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        import os
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        for name, fn in ADS.items():
            for label, (w, h) in {"feed": (1080, 1350), "story": (1080, 1920)}.items():
                html = HERE / f"_tmp_{name}_{label}.html"
                html.write_text(fn(w, h), encoding="utf-8")
                pg = b.new_page(viewport={"width": w, "height": h})
                pg.goto(html.as_uri())
                pg.wait_for_load_state("networkidle")
                pg.evaluate("document.fonts.ready")
                pg.screenshot(path=str(out / f"{name}_{label}.png"))
                pg.close()
                html.unlink()
                print("✓", name, label)
        b.close()
