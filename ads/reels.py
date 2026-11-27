"""Short Reels (9:16, 8 s, 30 fps MP4) for Barsa products.

Scenes: 1) hook over the model shot (slow zoom-in, text slides up)
        2) product close-up (zoom-out reveal) + detail line + trust chips
        3) price end card (price pops in, Shop now pulses, offers)
Text stays inside Meta's Reels safe zone (clear of the top ~250 px and bottom ~560 px).

  CHROME_PATH=... python ads/reels.py            # all reels in REELS
  CHROME_PATH=... python ads/reels.py amara      # only keys containing "amara"
Output: ads/reels/<key>.mp4 (+ a poster frame <key>_cover.jpg)
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "reels"
FPS, DUR, W, H = 30, 8.0, 1080, 1920
IMG = lambda n: (HERE / "img" / n).as_uri()

REELS = {
    "amara-cascade-drops": dict(
        a="barsa-amara-cascade-drops_1.jpg", b="barsa-amara-cascade-drops_0.jpg",
        l1="Statement earrings.", l2="Not a statement price.",
        apos="70% 80%", ty=1230, fs=92,
        detail="Hammered brass · cascading drops", name="Amara Cascade Drops", price=349, mrp=699, badge="★ Bestseller"),
    "modena-drops": dict(
        a="barsa-modena-drops_1.jpg", b="barsa-modena-drops_0.jpg",
        l1="Plain outfit.", l2="Main-character earrings.",
        apos="70% 60%", ty=1290, fs=90,
        detail="Open hammered disc · warm golden sheen", name="Modena Drops", price=399, mrp=599, badge=None),
    "greek-key-hoops": dict(
        a="barsa-greek-key-hoops_1.jpg", b="barsa-greek-key-hoops_0.jpg",
        l1="Designer detail.", l2="Half the price.",
        apos="40% 40%", ty=360,
        detail="Greek-key edges · textured gold band", name="Greek Key Hoops", price=399, mrp=799, badge=None),
    "8-layer-chain": dict(
        a="barsa-8-layer-chain_2.jpg", b="barsa-8-layer-chain_1.jpg",
        l1="8 layers.", l2="One necklace.",
        apos="center 20%", ty=1120,
        detail="Cascading gold-tone chains, one piece", name="8 Layer Chain", price=799, mrp=1200, badge=None),
}


def html(r):
    off = round(100 - 100 * r["price"] / r["mrp"])
    badge = f"<div class='badge a' style='animation:up .5s ease-out 5.55s both'>{r['badge']}</div>" if r["badge"] else ""
    return f"""<!doctype html><html><head><meta charset='utf-8'><style>
@import url('{(HERE / 'fonts.css').as_uri()}');
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#2A1D14;font-family:'Jost',sans-serif;color:#F4ECE1}}
.serif{{font-family:'Cormorant Garamond',serif}}
.scene .serif{{text-shadow:0 2px 22px rgba(20,12,6,.6)}}
.scene{{position:absolute;inset:0;overflow:hidden}}
.ph{{position:absolute;inset:-2%;background-size:cover;background-position:center 30%}}
.logo{{font-family:'Cormorant Garamond',serif;font-weight:600;letter-spacing:.32em;font-size:34px}}
.chip{{display:inline-block;border:1.5px solid rgba(244,236,225,.8);padding:14px 24px;border-radius:40px;font-size:30px;margin:8px 6px;background:rgba(42,29,20,.7)}}
.badge{{display:inline-block;background:#2A1D14;color:#F4ECE1;letter-spacing:.18em;font-size:22px;padding:10px 18px;text-transform:uppercase}}
@keyframes zin{{from{{transform:scale(1)}}to{{transform:scale(1.14)}}}}
@keyframes zout{{from{{transform:scale(1.3)}}to{{transform:scale(1.02)}}}}
@keyframes up{{from{{opacity:0;transform:translateY(60px)}}to{{opacity:1;transform:none}}}}
@keyframes fin{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes fout{{from{{opacity:1}}to{{opacity:0}}}}
@keyframes slide{{from{{transform:translateY(100%)}}to{{transform:none}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.6)}}70%{{opacity:1;transform:scale(1.08)}}100%{{transform:scale(1)}}}}
@keyframes pulse{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.07)}}}}
@keyframes strike{{from{{width:0}}to{{width:100%}}}}
</style></head><body>

<!-- scene 1: hook -->
<div class='scene' style='animation:fout .4s linear 2.4s both'>
  <div class='ph' style="background-image:url('{IMG(r['a'])}');background-position:{r.get('apos','center 30%')};animation:zin 2.8s linear 0s both"></div>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(42,29,20,{.8 if r.get('ty',1110) < 800 else .55}) 0%,rgba(42,29,20,0) {38 if r.get('ty',1110) < 800 else 30}%,rgba(42,29,20,0) 45%,rgba(42,29,20,.85) 75%)'></div>
  <div class='logo' style='position:absolute;top:270px;left:0;right:0;text-align:center;animation:fin .6s 0s both'>BARSA</div>
  <div style='position:absolute;left:70px;right:70px;top:{r.get('ty',1110)}px'>
    <div class='serif' style='font-size:{r.get('fs',112)}px;line-height:1;font-weight:500;animation:up .6s ease-out .25s both'>{r['l1']}</div>
    <div class='serif' style='font-size:{r.get('fs',112)}px;line-height:1.05;font-style:italic;color:#C9A15A;animation:up .6s ease-out .85s both'>{r['l2']}</div>
  </div>
</div>

<!-- scene 2: detail -->
<div class='scene' style='animation:fin .4s linear 2.4s both, fout .4s linear 5.0s forwards'>
  <div class='ph' style="background-image:url('{IMG(r['b'])}');background-position:{r.get('bpos','center')};animation:zout 3s ease-out 2.4s both"></div>
  <div style='position:absolute;inset:0;background:linear-gradient(180deg,rgba(42,29,20,.6) 0%,rgba(42,29,20,0) 28%,rgba(42,29,20,0) 50%,rgba(42,29,20,.8) 72%)'></div>
  <div style='position:absolute;left:50px;right:50px;top:1060px;text-align:center'>
    <div style='display:inline-block;background:rgba(42,29,20,.82);padding:18px 30px;font-size:40px;font-weight:500;letter-spacing:.03em;animation:up .5s ease-out 2.8s both'>{r['detail']}</div>
    <div style='margin-top:26px'>
      <span class='chip' style='animation:up .4s ease-out 3.4s both'>✓ Anti-tarnish finish</span>
      <span class='chip' style='animation:up .4s ease-out 3.75s both'>✓ Premium brass</span>
      <span class='chip' style='animation:up .4s ease-out 4.1s both'>✓ Ships across India</span>
    </div>
  </div>
</div>

<!-- scene 3: price card -->
<div class='scene' style='background:#F4ECE1;color:#2A1D14;animation:slide .55s cubic-bezier(.2,.8,.2,1) 5.0s both'>
  <div class='logo' style='position:absolute;top:270px;left:0;right:0;text-align:center'>BARSA<div style='font-family:Jost;font-size:14px;letter-spacing:.4em;margin-top:2px'>BY KCG</div></div>
  <div style="position:absolute;left:280px;top:360px;width:520px;height:520px;border-radius:50%;background:url('{IMG(r['b'])}') center/cover;border:10px solid #fff;box-shadow:0 20px 50px rgba(42,29,20,.18);animation:pop .6s ease-out 5.3s both"></div>
  <div style='position:absolute;left:0;right:0;top:910px;text-align:center'>
    {badge}
    <div class='serif' style='font-size:62px;font-weight:600;margin-top:14px;animation:up .5s ease-out 5.5s both'>{r['name']}</div>
    <div style='margin-top:6px;animation:pop .55s ease-out 5.9s both'>
      <span style='font-size:96px;font-weight:600'>₹{r['price']:,}</span>
      <span style='position:relative;font-size:52px;color:#7A6656;margin-left:12px'>₹{r['mrp']:,}<span style='position:absolute;left:0;top:52%;height:4px;background:#A87A2F;animation:strike .4s ease-out 6.3s both'></span></span>
      <span style='font-size:44px;color:#A87A2F;font-weight:600;margin-left:12px'>{off}% OFF</span>
    </div>
    <div style='margin-top:26px;animation:fin .3s 6.5s both'>
      <span style='display:inline-block;background:#2A1D14;color:#F4ECE1;font-size:34px;letter-spacing:.2em;padding:24px 56px;animation:pulse 1s ease-in-out 6.8s 2'>SHOP NOW →</span>
    </div>
    <div style='font-size:27px;color:#7A6656;margin-top:22px;animation:fin .4s 6.9s both'>Free delivery above ₹899 · 10% off your first order above ₹499</div>
  </div>
</div>
</body></html>"""


def preview_frames(key, r, browser, times=(1.6, 4.6, 7.6)):
    """Fast check: 3 stills (hook, detail, end card) side by side -> reels/<key>_preview.jpg"""
    from PIL import Image
    OUT.mkdir(exist_ok=True)
    page_f = HERE / f"_tmp_reel_{key}.html"
    page_f.write_text(html(r), encoding="utf-8")
    pg = browser.new_page(viewport={"width": W, "height": H})
    pg.goto(page_f.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
    pg.evaluate("document.getAnimations().forEach(a => a.pause())")
    sheet = Image.new("RGB", (360 * len(times) + 10 * (len(times) - 1), 640), "white")
    for i, t in enumerate(times):
        pg.evaluate(f"document.getAnimations().forEach(a => a.currentTime = {t * 1000})")
        f = OUT / f"_p{i}.png"
        pg.screenshot(path=str(f))
        sheet.paste(Image.open(f).resize((360, 640)), (i * 370, 0)); f.unlink()
    pg.close(); page_f.unlink()
    out = OUT / f"{key}_preview.jpg"; sheet.save(out, quality=85)
    return out


def render(key, r, browser, ffmpeg):
    OUT.mkdir(exist_ok=True)
    page_f = HERE / f"_tmp_reel_{key}.html"
    page_f.write_text(html(r), encoding="utf-8")
    frames = Path(tempfile.mkdtemp(prefix=f"reel_{key}_"))
    pg = browser.new_page(viewport={"width": W, "height": H})
    pg.goto(page_f.as_uri())
    pg.wait_for_load_state("networkidle")
    pg.evaluate("document.fonts.ready")
    pg.evaluate("document.getAnimations().forEach(a => a.pause())")
    n = int(FPS * DUR)
    for i in range(n):
        t = i * 1000 / FPS
        pg.evaluate(f"document.getAnimations().forEach(a => a.currentTime = {t})")
        pg.screenshot(path=str(frames / f"{i:04d}.jpg"), type="jpeg", quality=92)
    pg.close()
    page_f.unlink()
    out = OUT / f"{key}.mp4"
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "%04d.jpg"),
                    # silent AAC track: some upload paths reject video-only files
                    "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100", "-shortest",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)], check=True)
    shutil.copy(frames / f"{int(FPS * 7.5):04d}.jpg", OUT / f"{key}_cover.jpg")
    shutil.rmtree(frames)
    return out


if __name__ == "__main__":
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    preview = "--preview" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--preview"]
    sel = {k: v for k, v in REELS.items() if not args or any(a in k for a in args)}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
        for k, r in sel.items():
            print("✓", preview_frames(k, r, b) if preview else render(k, r, b, ffmpeg))
        b.close()
