"""チャンネルのアイコン（800x800）とヘッダー（2560x1440）を作る。

  python thumbgen/brand.py --bg thumbgen/samples/bg/cosmos_gold.jpg -o thumbgen/brand
"""
import argparse, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import bevel_layer, brushed, cover, draw_text_layer, rgba, vgradient  # noqa: E402

BRIGHTNESS = 1.45
GOLD = ["#fff6d6", "#f4cf6a", "#b9832a", "#f7dc8c", "#8f5c12"]
STYLES = {
    "gold": {"font": "serif", "fill": GOLD, "texture": "brushed",
             "bevel": {"depth": 9, "soften": 2, "altitude": 30, "hi_op": 0.95, "lo_op": 0.75, "shadow": "#4a2800"},
             "strokes": [[4, "#4a2c05"], [10, ["#fff4c8", "#e2b14a", "#8a5a10"]], [14, "#160b00"]], "stroke_bevel": {"depth": 3},
             "shadow": {"offset": [0, 10], "blur": 14, "color": "#000000d0"}},
    "gold_small": {"font": "serif", "fill": ["#fffaf0", "#f3e3b8", "#d7b46a"],
                   "strokes": [[3, "#3a2400"], [6, "#120800"]], "bevel": {"depth": 3, "soften": 1, "hi_op": 0.6, "lo_op": 0.35},
                   "shadow": {"offset": [0, 4], "blur": 6, "color": "#000000c0"}},
    "white": {"font": "serif_bold", "fill": "#fbf3e0", "strokes": [[5, "#140a00"]], "shadow": {"offset": [0, 4], "blur": 6, "color": "#000000c0"}, "tracking": 6},
}


def radial(size, inner, outer, center=(0.5, 0.45), radius=0.75):
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx / w - center[0]) / radius) ** 2 + ((yy / h - center[1]) / radius) ** 2)
    t = np.clip(d, 0, 1)[:, :, None]
    a, b = np.array(rgba(inner)[:3], float), np.array(rgba(outer)[:3], float)
    return Image.fromarray((a * (1 - t) + b * t).astype("uint8")).convert("RGBA")


def gold_ring(canvas, box, width):
    """金の輪（ベベル付き）。"""
    W, H = canvas.size
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.ellipse(box, fill=255)
    x0, y0, x1, y1 = box
    d.ellipse((x0 + width, y0 + width, x1 - width, y1 - width), fill=0)
    sh = m.filter(ImageFilter.GaussianBlur(10))
    canvas.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 200)), Image.new("RGBA", (W, H)), sh))
    fill = brushed(vgradient(W, H, GOLD))
    canvas.alpha_composite(Image.composite(fill, Image.new("RGBA", (W, H)), m))
    canvas.alpha_composite(bevel_layer(m, 6, 2, 120, 30, "#ffffff", "#3a2000", 0.95, 0.7))


def icon(out):
    S = 800
    c = radial((S, S), "#2a1f3d", "#07050c")
    # 背景の淡い光の粒
    rnd = np.random.default_rng(4)
    dots = Image.new("RGBA", (S, S))
    dd = ImageDraw.Draw(dots)
    for _ in range(60):
        x, y, r = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(1, 3)
        dd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 215, 130, int(rnd.uniform(60, 160))))
    c.alpha_composite(dots.filter(ImageFilter.GaussianBlur(1)))
    gold_ring(c, (70, 70, 730, 730), 26)
    gold_ring(c, (118, 118, 682, 682), 6)
    draw_text_layer(c, {"lines": ["鈴"], "style": "gold", "size": 340, "x": 400, "y": 196, "max_width": 420}, STYLES, {})
    c.convert("RGB").save(os.path.join(out, "icon_800.png"))
    # YouTubeでの見え方（丸切り抜き・小サイズ）
    prev = Image.new("RGBA", (420, 140), (255, 255, 255, 255))
    for i, sz in enumerate([120, 88, 48]):
        im = c.resize((sz, sz), Image.LANCZOS)
        mask = Image.new("L", (sz, sz), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, sz - 1, sz - 1), fill=255)
        prev.paste(im, (10 + i * 140, (140 - sz) // 2), mask)
    prev.convert("RGB").save(os.path.join(out, "icon_preview.png"))


def banner(out, bg_path, TX=1280, bell_patch=None):
    W, H = 2560, 1440
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if bg_path:
        bg = cover(Image.open(bg_path).convert("RGB"), W, H)
        from PIL import ImageEnhance
        bg = ImageEnhance.Brightness(bg).enhance(BRIGHTNESS)
        bg = ImageEnhance.Color(bg).enhance(1.15)
        c.alpha_composite(bg.convert("RGBA"))
    # 文字と鈴の後ろに、暖かい紫と金の光を置いて全体を明るく見せる
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((TX - 650, 460, TX + 650, 980), fill=(170, 90, 200, 110))
    gd.ellipse((1500, 430, 2120, 990), fill=(255, 190, 90, 90))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(140)))
    if bell_patch:  # 鈴をスマホの表示範囲（x 507-2053, y 508-931）の右側に収める
        p = Image.open(bell_patch).convert("RGBA")
        from PIL import ImageEnhance
        a = p.getchannel("A")
        p = ImageEnhance.Brightness(p.convert("RGB")).enhance(BRIGHTNESS * 0.9).convert("RGBA")
        p.putalpha(a)
        h = 440
        p = p.resize((int(p.width * h / p.height), h), Image.LANCZOS)
        c.alpha_composite(p, (2040 - p.width, 500))
    # すべての端末で見える範囲は中央 1546x423（x 507-2053, y 508-931）
    draw_text_layer(c, {"lines": ["金鈴"], "style": "gold", "size": 180, "x": TX, "y": 488, "max_width": 1400}, STYLES, {})
    draw_text_layer(c, {"lines": ["― 開運ヒーリング ―"], "style": "gold_small", "size": 62, "x": TX, "y": 752, "max_width": 1400}, STYLES, {})
    draw_text_layer(c, {"lines": ["聴くだけで、幸せが巡る音を。"], "style": "white", "size": 50, "x": TX, "y": 842, "max_width": 1400}, STYLES, {})
    c.convert("RGB").save(os.path.join(out, "banner_2560x1440.jpg"), quality=92)
    # 端末ごとの表示範囲を重ねた確認用
    chk = c.copy()
    d = ImageDraw.Draw(chk)
    for (bx, col, lab) in [((507, 508, 2053, 931), "#00ff88", "スマホ"), ((0, 508, 2560, 931), "#33aaff", "PC")]:
        d.rectangle(bx, outline=col, width=6)
    chk.convert("RGB").resize((1280, 720)).save(os.path.join(out, "banner_safe_area_check.jpg"), quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bg", default=None)
    ap.add_argument("-o", "--out", default="brand")
    ap.add_argument("--bell", default=None, help="鈴の切り抜き画像（表示範囲の右側に配置）")
    ap.add_argument("--text-x", type=int, default=1280, help="文字の中心のx座標（鈴を避けるため左に寄せる）")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if not os.path.exists(os.path.join(a.out, "icon_800.png")):
        icon(a.out)
    banner(a.out, a.bg, a.text_x, a.bell)
    print("ok")


if __name__ == "__main__":
    main()
