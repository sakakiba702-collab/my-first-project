"""試作用の仮背景を生成する（本番は ChatGPT で作った画像に差し替える）。

  python thumbgen/placeholder_bg.py thumbgen/samples/bg
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1600, 900


def lerp(a, b, t):
    return a + (b - a) * t


def sky(colors, seed=1):
    rnd = np.random.default_rng(seed)
    y = np.linspace(0, 1, H)[:, None]
    c = np.zeros((H, W, 3))
    stops = np.array(colors, float)
    t = y * (len(stops) - 1)
    i = np.clip(t.astype(int), 0, len(stops) - 2)
    f = t - i
    c[:] = (stops[i] * (1 - f) + stops[i + 1] * f)[:, :, :] if False else 0
    for k in range(3):
        c[:, :, k] = (stops[i[:, 0], k] * (1 - f[:, 0]))[:, None] + (stops[i[:, 0] + 1, k] * f[:, 0])[:, None]
    # 太陽の光
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - W * 0.5) ** 2 + (yy - H * 0.62) ** 2)
    glow = np.exp(-(d / 260) ** 2)[:, :, None]
    c = c + glow * np.array([255, 235, 200]) * 0.9
    # 雲（ぼかしたノイズ）
    n = rnd.random((H // 16, W // 16))
    cloud = np.array(Image.fromarray((n * 255).astype("uint8")).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))) / 255
    band = np.clip(1 - np.abs(yy / H - 0.68) / 0.18, 0, 1)
    c = c + (np.clip(cloud - 0.45, 0, 1) * 2.2 * band)[:, :, None] * np.array([255, 250, 245]) * 0.8
    img = Image.fromarray(np.clip(c, 0, 255).astype("uint8"))
    # 山のシルエット
    d = ImageDraw.Draw(img)
    for layer, (base, amp, col) in enumerate([(0.80, 90, (70, 60, 90)), (0.88, 70, (40, 35, 55))]):
        pts = [(0, H)]
        for x in range(0, W + 40, 40):
            yv = H * base - amp * (0.6 * math.sin(x / 210 + layer) + 0.4 * math.sin(x / 77 + 2 * layer)) - random.Random(x + layer).random() * 25
            pts.append((x, yv))
        pts.append((W, H))
        d.polygon(pts, fill=col)
    return img.filter(ImageFilter.GaussianBlur(1.2))


def cosmos(seed=2):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), (6, 6, 14))
    yy, xx = np.mgrid[0:H, 0:W]
    neb = np.exp(-(((xx - W * 0.7) / 500) ** 2 + ((yy - H * 0.3) / 300) ** 2))[:, :, None] * np.array([60, 35, 10])
    img = Image.fromarray(np.clip(np.array(img) + neb, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(img)
    for _ in range(900):
        x, y = rnd.random() * W, rnd.random() * H
        b = rnd.randint(80, 255)
        r = rnd.choice([0.6, 0.8, 1, 1.4])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(b, int(b * 0.9), int(b * 0.7)))
    # 金の光の軌跡
    trail = Image.new("L", (W, H), 0)
    td = ImageDraw.Draw(trail)
    pts = [(W * 0.05 + t * W * 0.95, H * 0.55 - math.sin(t * math.pi * 0.9) * H * 0.42) for t in np.linspace(0, 1, 200)]
    td.line(pts, fill=255, width=5)
    glow = trail.filter(ImageFilter.GaussianBlur(18))
    base = np.array(img).astype(float)
    base += (np.array(glow)[:, :, None] / 255) * np.array([255, 190, 80]) * 1.4
    base += (np.array(trail.filter(ImageFilter.GaussianBlur(2)))[:, :, None] / 255) * np.array([255, 240, 200])
    img = Image.fromarray(np.clip(base, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(img)
    for _ in range(160):  # 軌跡に沿った光の粒
        t = rnd.random()
        x, y = pts[int(t * 199)]
        x += rnd.gauss(0, 40); y += rnd.gauss(0, 40)
        r = rnd.choice([1, 1.5, 2, 3])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 220, 140))
    return img


def gold_bokeh(seed=3):
    rnd = random.Random(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2) / (W * 0.6)
    base = np.clip(1 - d, 0, 1)[:, :, None] * np.array([120, 80, 20]) + np.array([15, 8, 2])
    img = Image.fromarray(np.clip(base, 0, 255).astype("uint8")).convert("RGBA")
    layer = Image.new("RGBA", (W, H))
    ld = ImageDraw.Draw(layer)
    for _ in range(70):
        x, y, r = rnd.random() * W, rnd.random() * H, rnd.uniform(10, 60)
        ld.ellipse((x - r, y - r, x + r, y + r), fill=(255, 200, 90, rnd.randint(30, 110)))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6)))
    return img.convert("RGB")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "bg"
    os.makedirs(out, exist_ok=True)
    sky([(40, 60, 120), (150, 110, 170), (250, 170, 140), (255, 210, 170)]).save(f"{out}/winter_dawn.jpg", quality=92)
    sky([(90, 140, 200), (170, 200, 230), (230, 235, 245), (250, 245, 235)], seed=5).save(f"{out}/cloud_sea.jpg", quality=92)
    cosmos().save(f"{out}/cosmos_gold.jpg", quality=92)
    gold_bokeh().save(f"{out}/gold_bokeh.jpg", quality=92)
    print("ok")
