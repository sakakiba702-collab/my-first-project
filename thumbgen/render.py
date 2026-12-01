"""サムネイル生成エンジン。

型（templates/*.json）に中身（content JSON）を流し込んで 1280x720 の PNG を作る。

  python thumbgen/render.py thumbgen/templates/t1_month.json thumbgen/samples/t1.json -o out.png

テキストのマークアップ: "指で{red:この字}を" のように {スタイル名:文字} で一部だけ装飾を変える。
スタイル名はテンプレートの "styles" で定義する。
"""
import argparse, json, math, os, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {
    "sans": ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 0),
    "sans_bold": ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
    "serif": ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc", 0),
    "serif_bold": ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
}
_font_cache = {}


def font(name, size):
    key = (name, int(size))
    if key not in _font_cache:
        path, idx = FONTS[name]
        _font_cache[key] = ImageFont.truetype(path, int(size), index=idx)
    return _font_cache[key]


def rgba(c):
    c = c.lstrip("#")
    if len(c) == 6:
        c += "ff"
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4, 6))


def vgradient(w, h, stops):
    """縦グラデーション。stops は色のリスト（等間隔）。"""
    cols = [rgba(s) for s in stops]
    g = Image.new("RGBA", (1, max(h, 1)))
    px = g.load()
    for y in range(h):
        t = y / max(h - 1, 1) * (len(cols) - 1)
        i = min(int(t), len(cols) - 2)
        f = t - i
        px[0, y] = tuple(int(cols[i][k] + (cols[i + 1][k] - cols[i][k]) * f) for k in range(4))
    return g.resize((max(w, 1), h))


def paint(fill, w, h):
    if isinstance(fill, list):
        return vgradient(w, h, fill)
    return Image.new("RGBA", (w, h), rgba(fill))


# ---------- テキスト ----------
SPAN_RE = re.compile(r"\{(\w+):([^}]*)\}")


def parse_spans(text):
    out, pos = [], 0
    for m in SPAN_RE.finditer(text):
        if m.start() > pos:
            out.append((None, text[pos:m.start()]))
        out.append((m.group(1), m.group(2)))
        pos = m.end()
    if pos < len(text):
        out.append((None, text[pos:]))
    return out


def merge(base, over):
    d = dict(base)
    d.update(over or {})
    return d


def text_mask(size, xy, s, fnt, stroke=0):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).text(xy, s, font=fnt, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
    return m


def bevel_layer(mask, depth=6, soften=2, angle=120, altitude=35, hi="#ffffff", lo="#3a2000", hi_op=0.85, lo_op=0.7):
    """マスク内に「ベベルとエンボス」相当の陰影を作る（光源は左上）。"""
    import numpy as np
    m = np.asarray(mask, dtype=np.float32) / 255.0
    h = np.asarray(mask.filter(ImageFilter.GaussianBlur(depth)), dtype=np.float32) / 255.0
    if soften:
        h = np.asarray(Image.fromarray((h * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(soften)), dtype=np.float32) / 255.0
    gy, gx = np.gradient(h)
    a = math.radians(angle)
    lx, ly = math.cos(a), -math.sin(a)
    k = 1.0 / math.tan(math.radians(altitude))
    shade = -(gx * lx + gy * ly) * depth * 6 * k
    hi_a = np.clip(shade, 0, 1) * m * hi_op
    lo_a = np.clip(-shade, 0, 1) * m * lo_op
    H_, W_ = m.shape
    out = Image.new("RGBA", (W_, H_))
    hc, lc = rgba(hi), rgba(lo)
    hi_img = Image.new("RGBA", (W_, H_), hc[:3] + (0,)); hi_img.putalpha(Image.fromarray((hi_a * 255).astype("uint8")))
    lo_img = Image.new("RGBA", (W_, H_), lc[:3] + (0,)); lo_img.putalpha(Image.fromarray((lo_a * 255).astype("uint8")))
    out.alpha_composite(lo_img); out.alpha_composite(hi_img)
    return out


def brushed(layer, strength=0.12, seed=1):
    """金属のヘアライン質感。横方向の細かな筋を明暗で入れる。"""
    import numpy as np
    rng = np.random.default_rng(seed)
    w, h = layer.size
    n = rng.random((h, 1)).repeat(w, 1) * 0.6 + rng.random((h, w)) * 0.4
    n = np.asarray(Image.fromarray((n * 255).astype("uint8")).filter(ImageFilter.GaussianBlur((6, 0.6))), dtype=np.float32) / 255.0
    arr = np.asarray(layer, dtype=np.float32)
    arr[:, :, :3] *= (1 - strength) + strength * 2 * n[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))


def draw_span(canvas, xy, s, fnt, st):
    W, H = canvas.size
    asc, desc = fnt.getmetrics()
    x, y = xy
    tw = int(fnt.getlength(s))
    top, bottom = int(y - asc), int(y + desc)
    # 外側から順に重ねる: glow -> shadow -> strokes(太い順) -> fill
    strokes = sorted(st.get("strokes", []), key=lambda s_: -s_[0])
    maxw = strokes[0][0] if strokes else 0
    if st.get("glow"):
        g = st["glow"]
        m = text_mask((W, H), xy, s, fnt, maxw + g.get("spread", 4)).filter(ImageFilter.GaussianBlur(g.get("radius", 16)))
        m = m.point(lambda v: min(255, int(v * g.get("strength", 1.0))))
        canvas.alpha_composite(Image.composite(paint(g["color"], W, H), Image.new("RGBA", (W, H)), m))
    if st.get("extrude"):  # 立体の厚み: 文字を斜め下に少しずつずらして重ねる
        ex = st["extrude"]
        dx, dy = ex.get("direction", [1, 1])
        for i in range(ex.get("depth", 10), 0, -1):
            m = text_mask((W, H), (x + dx * i, y + dy * i), s, fnt, maxw)
            col = ex["color"] if not isinstance(ex["color"], list) else ex["color"][min(len(ex["color"]) - 1, i * len(ex["color"]) // (ex.get("depth", 10) + 1))]
            canvas.alpha_composite(Image.composite(Image.new("RGBA", (W, H), rgba(col)), Image.new("RGBA", (W, H)), m))
    if st.get("shadow"):
        sh = st["shadow"]
        ox, oy = sh.get("offset", [6, 6])
        m = text_mask((W, H), (x + ox, y + oy), s, fnt, maxw).filter(ImageFilter.GaussianBlur(sh.get("blur", 6)))
        canvas.alpha_composite(Image.composite(paint(sh.get("color", "#000000b0"), W, H), Image.new("RGBA", (W, H)), m))
    for w, color in strokes:
        m = text_mask((W, H), xy, s, fnt, w)
        stroke_bevel = st.get("stroke_bevel") if isinstance(color, list) else None
        layer = Image.new("RGBA", (W, H))
        if isinstance(color, list):
            layer.paste(vgradient(tw + 2 * w, bottom - top + 2 * w, color), (int(x) - w, top - w))
        else:
            layer.paste(Image.new("RGBA", (W, H), rgba(color)))
        canvas.alpha_composite(Image.composite(layer, Image.new("RGBA", (W, H)), m))
        if stroke_bevel:
            canvas.alpha_composite(bevel_layer(m, stroke_bevel.get("depth", 3), 1, 120, 40, "#ffffff", "#2a1500", 0.9, 0.6))
    m = text_mask((W, H), xy, s, fnt, 0)
    layer = Image.new("RGBA", (W, H))
    fill = st.get("fill", "#ffffff")
    if isinstance(fill, list):
        layer.paste(vgradient(tw, bottom - top, fill), (int(x), top))
    else:
        layer.paste(Image.new("RGBA", (W, H), rgba(fill)))
    if st.get("texture") == "brushed":
        layer = brushed(layer)
    canvas.alpha_composite(Image.composite(layer, Image.new("RGBA", (W, H)), m))
    if st.get("bevel"):
        b = st["bevel"]
        canvas.alpha_composite(bevel_layer(m, b.get("depth", 6), b.get("soften", 2), b.get("angle", 120), b.get("altitude", 35),
                                           b.get("highlight", "#ffffff"), b.get("shadow", "#3a2000"), b.get("hi_op", 0.85), b.get("lo_op", 0.7)))


def layout_line(spans, base, styles):
    """各スパンのフォントと幅を求める。"""
    items = []
    for name, s in spans:
        st = merge(base, styles.get(name, {}) if name else {})
        fnt = font(st.get("font", "sans"), st["size"] * st.get("scale", 1.0))
        items.append((s, fnt, st, fnt.getlength(s) + st.get("tracking", 0) * len(s)))
    return items


def draw_text_layer(canvas, L, styles, content):
    lines = L["lines"]
    if isinstance(lines, str):
        lines = content.get(lines, "").split("\n")
    base = merge(styles.get(L.get("style", "base"), {}), L.get("override"))
    base.setdefault("size", L.get("size", 80))
    y = L["y"]
    gap = L.get("line_gap", 1.15)
    for raw in lines:
        raw = raw.format(**{k: v for k, v in content.items() if isinstance(v, str)}) if "{" in raw and "}" in raw and ":" not in raw else raw
        st_line = dict(base)
        items = layout_line(parse_spans(raw), st_line, styles)
        total = sum(i[3] for i in items)
        maxw = L.get("max_width", canvas.size[0] - 80)
        if total > maxw:  # 収まらなければ縮小
            st_line["size"] = base["size"] * maxw / total
            items = layout_line(parse_spans(raw), st_line, styles)
            total = sum(i[3] for i in items)
        line_h = max(i[1].getmetrics()[0] for i in items)
        y += line_h
        align = L.get("align", "center")
        x = L["x"] - total / 2 if align == "center" else (L["x"] - total if align == "right" else L["x"])
        for s, fnt, st, w in items:
            if st.get("tracking"):
                for ch in s:
                    draw_span(canvas, (x, y), ch, fnt, st)
                    x += fnt.getlength(ch) + st["tracking"]
            else:
                draw_span(canvas, (x, y), s, fnt, st)
                x += w
        y += line_h * (gap - 1)


def draw_vertical_layer(canvas, L, styles, content):
    """縦書き（1文字ずつ下へ）。"""
    text = content.get(L["lines"], L["lines"]) if isinstance(L["lines"], str) else "".join(L["lines"])
    st = merge(styles.get(L.get("style", "base"), {}), L.get("override"))
    st.setdefault("size", L.get("size", 80))
    x, y = L["x"], L["y"]
    for name, s in parse_spans(text):
        st2 = merge(st, styles.get(name, {}) if name else {})
        fnt = font(st2.get("font", "sans"), st2["size"])
        for ch in s:
            asc = fnt.getmetrics()[0]
            w = fnt.getlength(ch)
            draw_span(canvas, (x - w / 2, y + asc), ch, fnt, st2)
            y += asc * L.get("char_gap", 1.02)


# ---------- 図形・背景 ----------
def cover(img, w, h):
    r = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    l, t = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((l, t, l + w, t + h))


def draw_rect(canvas, L):
    x0, y0, x1, y1 = L["box"]
    w, h = x1 - x0, y1 - y0
    r = L.get("radius", 0)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=int(255 * L.get("opacity", 1)))
    if L.get("shadow"):
        sm = Image.new("L", canvas.size, 0)
        sm.paste(mask, (x0 + 8, y0 + 10))
        sm = sm.filter(ImageFilter.GaussianBlur(14))
        canvas.alpha_composite(Image.composite(Image.new("RGBA", canvas.size, (0, 0, 0, 200)), Image.new("RGBA", canvas.size), sm))
    layer = paint(L.get("fill", "#000000"), w, h)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    canvas.alpha_composite(layer, (x0, y0))
    if L.get("border"):
        bw, bc = L["border"]
        ImageDraw.Draw(canvas).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), r, outline=rgba(bc) if not isinstance(bc, list) else rgba(bc[0]), width=bw)


def draw_image_slot(canvas, L, bg):
    x0, y0, x1, y1 = L["box"]
    img = cover(bg, x1 - x0, y1 - y0)
    if L.get("brightness"):
        img = Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 255)), img, L["brightness"])
    canvas.alpha_composite(img, (x0, y0))


def draw_ghost(canvas, L, content):
    """背景に大きく薄く敷く文字（金パネル型の背景）。"""
    text = content.get(L["source"], "").replace("\n", "")
    text = SPAN_RE.sub(lambda m: m.group(2), text)
    fnt = font(L.get("font", "sans"), L.get("size", 230))
    layer = Image.new("RGBA", canvas.size)
    d = ImageDraw.Draw(layer)
    per_line = L.get("chars_per_line", 5)
    y = L.get("y", -40)
    for i in range(0, len(text), per_line):
        d.text((L.get("x", -20), y), text[i:i + per_line], font=fnt, fill=rgba(L.get("color", "#ffffff22")))
        y += fnt.getmetrics()[0] * 1.02
    if L.get("blur"):
        layer = layer.filter(ImageFilter.GaussianBlur(L["blur"]))
    canvas.alpha_composite(layer)


def draw_sparkles(canvas, L):
    """十字のきらめきを散らす。"""
    import random
    rnd = random.Random(L.get("seed", 7))
    x0, y0, x1, y1 = L["box"]
    layer = Image.new("RGBA", canvas.size)
    d = ImageDraw.Draw(layer)
    col = rgba(L.get("color", "#ffffff"))
    for _ in range(L.get("count", 12)):
        cx, cy = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.uniform(*L.get("size", [8, 26]))
        w = max(1, r / 7)
        d.polygon([(cx, cy - r), (cx + w, cy - w), (cx + r, cy), (cx + w, cy + w), (cx, cy + r), (cx - w, cy + w), (cx - r, cy), (cx - w, cy - w)], fill=col)
    glow = layer.filter(ImageFilter.GaussianBlur(6))
    canvas.alpha_composite(glow)
    canvas.alpha_composite(glow)
    canvas.alpha_composite(layer)


def render(template, content, bg_path=None):
    W, H = template.get("size", [1280, 720])
    canvas = Image.new("RGBA", (W, H), rgba(template.get("base_color", "#000000")))
    bg = Image.open(bg_path).convert("RGBA") if bg_path else None
    styles = template.get("styles", {})
    for L in template["layers"]:
        t = L["type"]
        if t == "background" and bg is not None:
            img = cover(bg, W, H)
            if L.get("blur"):
                img = img.filter(ImageFilter.GaussianBlur(L["blur"]))
            if L.get("brightness") is not None:
                img = Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 255)), img, L["brightness"])
            canvas.alpha_composite(img)
        elif t == "vignette":
            v = Image.new("L", (W, H), 0)
            ImageDraw.Draw(v).ellipse((-W * 0.15, -H * 0.25, W * 1.15, H * 1.25), fill=255)
            v = ImageChops.invert(v.filter(ImageFilter.GaussianBlur(120))).point(lambda p: int(p * L.get("strength", 0.7)))
            canvas.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (0, 0, 0, 255)), Image.new("RGBA", (W, H)), v))
        elif t == "rect":
            draw_rect(canvas, L)
        elif t == "image_slot" and bg is not None:
            draw_image_slot(canvas, L, bg)
        elif t == "ghost_text":
            draw_ghost(canvas, L, content)
        elif t == "text":
            if isinstance(L["lines"], str) and not content.get(L["lines"]):
                continue
            draw_text_layer(canvas, L, styles, content)
        elif t == "sparkles":
            draw_sparkles(canvas, L)
        elif t == "vertical_text":
            draw_vertical_layer(canvas, L, styles, content)
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("content")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    tpl = json.load(open(a.template, encoding="utf-8"))
    content = json.load(open(a.content, encoding="utf-8"))
    bg = content.get("background")
    if bg and not os.path.isabs(bg):
        bg = os.path.join(os.path.dirname(os.path.abspath(a.content)), bg)
    render(tpl, content, bg).save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
