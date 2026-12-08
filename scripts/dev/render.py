#!/usr/bin/env python3
"""Maintainer tool: rasterize assets/src/*.svg and capture README screenshots.

Needs Google Chrome/Chromium (headless). Pillow is optional. If present,
full-page screenshots are trimmed to the email's real height.

  python3 scripts/dev/render.py assets        # assets/src/*.svg -> assets/*.png at 2x
  python3 scripts/dev/render.py screenshots   # templates -> docs/screenshots/*.png
  python3 scripts/dev/render.py showcase      # docs/showcase.png banner (needs Pillow)

These are *browser* renders (Chromium ~ Apple Mail/Gmail web). They are not
Outlook captures. Use Litmus / Email on Acid for real client screenshots.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CANDIDATES = [
    os.environ.get("CHROME", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]


def chrome():
    for c in CANDIDATES:
        if c and os.path.exists(c):
            return c
    sys.exit("Chrome/Chromium not found; set CHROME=/path/to/chrome")


def shoot(url, out, width, height, scale=2, extra=(), transparent=False):
    args = [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            "--force-device-scale-factor=%s" % scale, "--window-size=%d,%d" % (width, height),
            "--screenshot=%s" % out]
    if transparent:
        args.append("--default-background-color=00000000")
    args += list(extra) + [url]
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def trim_bottom(path, pad=0, crop_width=None):
    try:
        from PIL import Image
    except ImportError:
        return
    im = Image.open(path).convert("RGB")
    if crop_width:
        im = im.crop((0, 0, crop_width, im.size[1]))
    w, h = im.size
    bg = im.getpixel((2, h - 2))
    px = im.load()
    y = h - 1
    while y > 0 and all(px[x, y] == bg for x in range(0, w, 3)):
        y -= 1
    im.crop((0, 0, w, min(h, y + 1 + pad))).save(path, optimize=True)


def render_assets():
    for svg in sorted(glob.glob(os.path.join(ROOT, "assets", "src", "*.svg"))):
        with open(svg) as f:
            head = f.read(400)
        w = int(float(re.search(r'width="([\d.]+)"', head).group(1)))
        h = int(float(re.search(r'height="([\d.]+)"', head).group(1)))
        name = os.path.splitext(os.path.basename(svg))[0]
        out = os.path.join(ROOT, "assets", name + ".png")
        with tempfile.TemporaryDirectory() as td:
            page = os.path.join(td, "p.html")
            with open(page, "w") as f:
                f.write('<html><body style="margin:0;background:transparent">'
                        '<img src="file://%s" width="%d" height="%d" style="display:block"></body></html>' % (svg, w, h))
            shoot("file://" + page, out, w, h, scale=2, transparent=True)
        print("asset", os.path.relpath(out, ROOT))


def render_screenshots():
    outdir = os.path.join(ROOT, "docs", "screenshots")
    os.makedirs(outdir, exist_ok=True)
    pages = [(os.path.splitext(os.path.basename(p))[0], p)
             for p in sorted(glob.glob(os.path.join(ROOT, "templates", "*.html")))]
    ex = os.path.join(ROOT, "examples", "product-launch", "email.html")
    if os.path.exists(ex):
        pages.append(("example-product-launch", ex))
    data_path = os.path.join(ROOT, "docs", "preview-data.json")
    data = json.load(open(data_path)) if os.path.exists(data_path) else {}
    for name, path in pages:
        # fill merge tags with obviously-sample preview values (screenshots only)
        with open(path, encoding="utf-8") as f:
            html = f.read()
        for k, v in data.items():
            html = html.replace("{{%s}}" % k, v)
        preview = os.path.join(os.path.dirname(path), ".preview-%s.html" % name)
        with open(preview, "w", encoding="utf-8") as f:
            f.write(html)
        url = "file://" + preview
        light = ("--blink-settings=preferredColorScheme=1",)   # Blink: 0 = dark, 1 = light
        variants = [("desktop", 680, 4000, light), ("mobile", 375, 6000, light)]
        if not name.startswith("example"):
            variants.append(("dark", 680, 4000, ("--force-dark-mode", "--blink-settings=preferredColorScheme=0")))
        if name in ("announcement", "newsletter", "welcome"):
            variants.append(("images-off", 680, 4000, ("--blink-settings=preferredColorScheme=1,imagesEnabled=false",)))
        for label, w, h, extra in variants:
            out = os.path.join(outdir, "%s-%s.png" % (name, label))
            if label == "mobile":
                # Chrome windows can't be narrower than ~500px, so frame the email in a 375px iframe
                with tempfile.TemporaryDirectory() as td:
                    page = os.path.join(td, "m.html")
                    with open(page, "w") as f:
                        f.write('<html><body style="margin:0"><iframe src="%s" width="%d" height="%d" '
                                'style="border:0;display:block"></iframe></body></html>' % (url, w, h))
                    shoot("file://" + page, out, 520, h, scale=2, extra=extra)
                trim_bottom(out, pad=48, crop_width=w * 2)
            else:
                shoot(url, out, w, h, scale=2, extra=extra)
                trim_bottom(out, pad=48)
            print("shot ", os.path.relpath(out, ROOT))
        os.remove(preview)


def render_showcase():
    """Compose docs/showcase.png (README banner) from desktop/dark screenshots. Needs Pillow."""
    from PIL import Image, ImageDraw, ImageFilter
    names = ["newsletter-desktop", "announcement-desktop", "welcome-dark", "digest-desktop"]
    W, H, colw, gap = 2400, 1300, 520, 40
    bg = Image.new("RGB", (W, H), "#EEF0FF")
    d = ImageDraw.Draw(bg)
    for r, c in [(700, "#E0E3FF"), (480, "#D5D9FF")]:
        d.ellipse((W - r - 100, -r // 2, W + r - 100, r * 1.5 - r // 2), fill=c)
    d.ellipse((-300, H - 500, 500, H + 300), fill="#E0E3FF")
    x0 = (W - (4 * colw + 3 * gap)) // 2
    for i, n in enumerate(names):
        im = Image.open(os.path.join(ROOT, "docs", "screenshots", n + ".png")).convert("RGB")
        im = im.resize((colw, int(im.size[1] * colw / im.size[0])))
        y = 80 + (40 if i % 2 else 0)
        im = im.crop((0, 0, colw, min(im.size[1], H - y)))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0], im.size[1] + 40), 24, fill=255)
        sh = Image.new("RGBA", (colw + 80, im.size[1] + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((40, 50, colw + 40, im.size[1] + 60), 24, fill=(49, 46, 129, 60))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        bg.paste(sh, (x0 + i * (colw + gap) - 40, y - 40), sh)
        bg.paste(im, (x0 + i * (colw + gap), y), mask)
    fade = Image.new("L", (W, 260))
    for yy in range(260):
        ImageDraw.Draw(fade).line((0, yy, W, yy), fill=int(255 * yy / 259))
    bg.paste(Image.new("RGB", (W, 260), "#EEF0FF"), (0, H - 260), fade)
    out = os.path.join(ROOT, "docs", "showcase.png")
    bg.save(out, optimize=True)
    print("banner", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("assets", "all"):
        render_assets()
    if what in ("screenshots", "all"):
        render_screenshots()
    if what in ("showcase", "all"):
        render_showcase()
