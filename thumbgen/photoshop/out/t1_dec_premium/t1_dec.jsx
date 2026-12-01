#target photoshop
// 自動生成: t1_v5_gold_premium.json + t1_dec.json
var SPEC = {"name": "\u2460 \u304b\u3051\u6d41\u3057\u578b\u30fb\u91d1\u7b94\u30e1\u30bf\u30ea\u30c3\u30af\uff08\u8cea\u611f\u7248\uff09", "notes": "\u5b63\u7bc0\u306e\u98a8\u666f\uff0b\u4e0a\u306b\u5c0f\u3055\u306a\u6307\u793a\u6587\uff0b\u4e2d\u592e\u306b\u5de8\u5927\u306a\u6708\u540d/\u65e5\u4ed8\uff0b\u4e0b\u306b\u7d04\u675f\u306e\u4e00\u6587\u3002\u5b9f\u7e3e: \u5e73\u574713.6\u4e07\u518d\u751f\uff08Serene Healing, Stone Healing Garden\uff09", "slots": {"sub": "\u4e0a\u306e\u6307\u793a\u6587\uff0815\u5b57\u4ee5\u5185\uff09", "main": "\u4e2d\u592e\u306e\u6708\u540d\u30fb\u65e5\u4ed8\uff082\u301c4\u5b57\uff09", "promise": "\u4e0b\u306e\u7d04\u675f\uff0812\u5b57\u4ee5\u5185\uff09", "background": "\u5b63\u7bc0\u306e\u98a8\u666f\u753b\u50cf"}, "size": [1280, 720], "styles": {"white": {"font": "serif", "fill": ["#fffaf0", "#f3e3b8", "#d7b46a"], "strokes": [[3, "#5a3a08"], [7, ["#fff2c0", "#d8a840", "#8a5a10"]], [10, "#1c0f00"]], "stroke_bevel": {"depth": 2}, "bevel": {"depth": 3, "soften": 1, "hi_op": 0.6, "lo_op": 0.35}, "shadow": {"offset": [0, 5], "blur": 7, "color": "#000000c0"}}, "month": {"font": "serif", "fill": ["#fff6d6", "#f4cf6a", "#b9832a", "#f7dc8c", "#8f5c12"], "texture": "brushed", "bevel": {"depth": 9, "soften": 2, "altitude": 30, "hi_op": 0.95, "lo_op": 0.75, "shadow": "#4a2800"}, "strokes": [[4, "#4a2c05"], [11, ["#fff4c8", "#e2b14a", "#8a5a10"]], [15, "#160b00"]], "stroke_bevel": {"depth": 3}, "shadow": {"offset": [0, 12], "blur": 14, "color": "#000000d0"}, "glow": {"color": "#ffcf6a50", "radius": 34, "strength": 1.0, "spread": 6}}}, "layers": [{"type": "background", "brightness": 0.92}, {"type": "vignette", "strength": 0.55}, {"type": "text", "lines": "sub", "style": "white", "size": 62, "x": 640, "y": 22, "max_width": 1180}, {"type": "text", "lines": "main", "style": "month", "size": 290, "x": 640, "y": 120, "max_width": 1000}, {"type": "text", "lines": "promise", "style": "white", "size": 96, "x": 640, "y": 545, "max_width": 1200, "override": {"strokes": [[14, "#2b1838"]]}}]};
var CONTENT = {"sub": "\u5c0f\u3055\u306a\u97f3\u3067\u304b\u3051\u6d41\u3057\u3066\u304f\u3060\u3055\u3044", "main": "12\u6708", "promise": "\u3059\u3079\u3066\u304c\u52d5\u304d\u51fa\u3057\u307e\u3059", "background": "dec_frozen_lake.jpg"};
var OUTPUT_NAME = "t1_dec";

app.preferences.rulerUnits = Units.PIXELS;
app.preferences.typeUnits = TypeUnits.PIXELS;
app.displayDialogs = DialogModes.NO;

var HERE = File($.fileName).parent;

var FONT_CANDIDATES = {
    sans: ["SourceHanSansJP-Heavy", "NotoSansJP-Black", "NotoSansCJKjp-Black", "SourceHanSans-Heavy", "YuGothic-Bold", "Meiryo-Bold"],
    sans_bold: ["SourceHanSansJP-Bold", "NotoSansJP-Bold", "NotoSansCJKjp-Bold", "YuGothic-Bold", "Meiryo-Bold"],
    serif: ["SourceHanSerifJP-Heavy", "NotoSerifJP-Black", "NotoSerifCJKjp-Black", "SourceHanSerif-Heavy", "YuMincho-Demibold"],
    serif_bold: ["SourceHanSerifJP-Bold", "NotoSerifJP-Bold", "NotoSerifCJKjp-Bold", "YuMincho-Demibold"]
};
var _fontCache = {};
var _missingFonts = [];

function cTID(s) { return charIDToTypeID(s); }
function sTID(s) { return stringIDToTypeID(s); }

function pickFont(key) {
    if (_fontCache[key]) return _fontCache[key];
    var list = FONT_CANDIDATES[key] || FONT_CANDIDATES.sans;
    for (var i = 0; i < list.length; i++) {
        try { if (app.fonts.getByName(list[i])) { _fontCache[key] = list[i]; if (i > 0) _missingFonts.push(list[0]); return list[i]; } } catch (e) {}
    }
    _fontCache[key] = list[list.length - 1];
    return _fontCache[key];
}

function parseHex(h) {
    h = h.replace("#", "");
    if (h.length == 6) h += "ff";
    return { r: parseInt(h.substr(0, 2), 16), g: parseInt(h.substr(2, 2), 16), b: parseInt(h.substr(4, 2), 16), a: parseInt(h.substr(6, 2), 16) / 255 };
}
function solid(h) {
    var c = parseHex(h), s = new SolidColor();
    s.rgb.red = c.r; s.rgb.green = c.g; s.rgb.blue = c.b;
    return s;
}
function rgbDesc(h) {
    var c = parseHex(h), d = new ActionDescriptor();
    d.putDouble(cTID("Rd  "), c.r); d.putDouble(cTID("Grn "), c.g); d.putDouble(cTID("Bl  "), c.b);
    return d;
}
function isArray(x) { return x && typeof x == "object" && x.length !== undefined; }
function merge(a, b) {
    var o = {}, k;
    for (k in a) o[k] = a[k];
    if (b) for (k in b) o[k] = b[k];
    return o;
}

// ---------- レイヤースタイル ----------
function strokeDesc(w, color) {
    var s = new ActionDescriptor();
    s.putBoolean(sTID("enabled"), true);
    s.putBoolean(sTID("present"), true);
    s.putBoolean(sTID("showInDialog"), true);
    s.putEnumerated(cTID("Styl"), cTID("FStl"), cTID("OutF"));
    s.putEnumerated(cTID("PntT"), cTID("FrFl"), cTID("SClr"));
    s.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
    s.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100);
    s.putUnitDouble(cTID("Sz  "), cTID("#Pxl"), w);
    s.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(isArray(color) ? color[Math.floor(color.length / 2)] : color));
    return s;
}

function gradientDesc(stops) {
    var g = new ActionDescriptor();
    g.putBoolean(sTID("enabled"), true);
    g.putBoolean(sTID("present"), true);
    g.putBoolean(sTID("showInDialog"), true);
    g.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Nrml"));
    g.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100);
    var grad = new ActionDescriptor();
    grad.putString(cTID("Nm  "), "thumbgen");
    grad.putEnumerated(cTID("GrdF"), cTID("GrdF"), cTID("CstS"));
    grad.putDouble(cTID("Intr"), 4096);
    var clrs = new ActionList(), trns = new ActionList();
    // 角度90度はグラデーションの始点が下になるので、上→下の指定を逆順にする
    for (var i = 0; i < stops.length; i++) {
        var loc = Math.round(4096 * i / (stops.length - 1));
        var c = new ActionDescriptor();
        c.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(stops[stops.length - 1 - i]));
        c.putEnumerated(cTID("Type"), cTID("Clry"), cTID("UsrS"));
        c.putInteger(cTID("Lctn"), loc);
        c.putInteger(cTID("Mdpn"), 50);
        clrs.putObject(cTID("Clrt"), c);
        var t = new ActionDescriptor();
        t.putUnitDouble(cTID("Opct"), cTID("#Prc"), 100);
        t.putInteger(cTID("Lctn"), loc);
        t.putInteger(cTID("Mdpn"), 50);
        trns.putObject(cTID("TrnS"), t);
    }
    grad.putList(cTID("Clrs"), clrs);
    grad.putList(cTID("Trns"), trns);
    g.putObject(cTID("Grad"), cTID("Grdn"), grad);
    g.putUnitDouble(cTID("Angl"), cTID("#Ang"), 90);
    g.putEnumerated(cTID("Type"), cTID("GrdT"), cTID("Lnr "));
    g.putBoolean(cTID("Rvrs"), false);
    g.putBoolean(cTID("Algn"), true);
    g.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100);
    return g;
}

function shadowDesc(sh) {
    var c = parseHex(sh.color || "#000000b0");
    var off = sh.offset || [6, 6];
    var d = new ActionDescriptor();
    d.putBoolean(sTID("enabled"), true);
    d.putBoolean(sTID("present"), true);
    d.putBoolean(sTID("showInDialog"), true);
    d.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Mltp"));
    d.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(sh.color || "#000000"));
    d.putUnitDouble(cTID("Opct"), cTID("#Prc"), Math.round(c.a * 100));
    d.putBoolean(cTID("uglg"), false);
    d.putUnitDouble(cTID("lagl"), cTID("#Ang"), Math.round(Math.atan2(off[1], -off[0]) * 180 / Math.PI));
    d.putUnitDouble(cTID("Dstn"), cTID("#Pxl"), Math.round(Math.sqrt(off[0] * off[0] + off[1] * off[1])));
    d.putUnitDouble(cTID("Ckmt"), cTID("#Pxl"), 0);
    d.putUnitDouble(cTID("blur"), cTID("#Pxl"), sh.blur || 6);
    return d;
}

function glowDesc(g) {
    var c = parseHex(g.color || "#ffffff");
    var d = new ActionDescriptor();
    d.putBoolean(sTID("enabled"), true);
    d.putBoolean(sTID("present"), true);
    d.putBoolean(sTID("showInDialog"), true);
    d.putEnumerated(cTID("Md  "), cTID("BlnM"), cTID("Scrn"));
    d.putObject(cTID("Clr "), cTID("RGBC"), rgbDesc(g.color || "#ffffff"));
    d.putUnitDouble(cTID("Opct"), cTID("#Prc"), Math.min(100, Math.round(c.a * 100 * (g.strength || 1))));
    d.putEnumerated(cTID("GlwT"), cTID("BETE"), cTID("SfBL"));
    d.putUnitDouble(cTID("Ckmt"), cTID("#Prc"), Math.min(100, (g.spread || 4) * 2));
    d.putUnitDouble(cTID("blur"), cTID("#Pxl"), Math.round((g.radius || 16) * 2 + (g.spread || 4)));
    return d;
}

function bevelDesc(b) {
    var d = new ActionDescriptor();
    d.putBoolean(sTID("enabled"), true);
    d.putBoolean(sTID("present"), true);
    d.putBoolean(sTID("showInDialog"), true);
    d.putEnumerated(cTID("hglM"), cTID("BlnM"), cTID("Scrn"));
    d.putObject(cTID("hglC"), cTID("RGBC"), rgbDesc(b.highlight || "#ffffff"));
    d.putUnitDouble(cTID("hglO"), cTID("#Prc"), Math.round((b.hi_op || 0.85) * 100));
    d.putEnumerated(cTID("sdwM"), cTID("BlnM"), cTID("Mltp"));
    d.putObject(cTID("sdwC"), cTID("RGBC"), rgbDesc(b.shadow || "#3a2000"));
    d.putUnitDouble(cTID("sdwO"), cTID("#Prc"), Math.round((b.lo_op || 0.7) * 100));
    d.putEnumerated(cTID("bvlT"), cTID("bvlT"), cTID("SfBL"));
    d.putEnumerated(cTID("bvlS"), cTID("BESl"), cTID("InrB"));
    d.putBoolean(cTID("uglg"), false);
    d.putUnitDouble(cTID("lagl"), cTID("#Ang"), b.angle || 120);
    d.putUnitDouble(cTID("Lald"), cTID("#Ang"), b.altitude || 35);
    d.putUnitDouble(cTID("srgR"), cTID("#Prc"), 200);
    d.putUnitDouble(cTID("blur"), cTID("#Pxl"), b.depth || 6);
    d.putEnumerated(cTID("bvlD"), cTID("BESs"), cTID("In  "));
    d.putUnitDouble(sTID("softness"), cTID("#Pxl"), b.soften || 2);
    return d;
}

function applyFx(layer, st) {
    var fx = new ActionDescriptor(), any = false;
    fx.putUnitDouble(cTID("Scl "), cTID("#Prc"), 100);
    var strokes = (st.strokes || []).slice(0);
    strokes.sort(function (a, b) { return a[0] - b[0]; }); // 細い順＝上に描く順
    if (strokes.length == 1) {
        fx.putObject(cTID("FrFX"), cTID("FrFX"), strokeDesc(strokes[0][0], strokes[0][1])); any = true;
    } else if (strokes.length > 1) {
        var list = new ActionList();
        for (var i = 0; i < strokes.length; i++) list.putObject(cTID("FrFX"), strokeDesc(strokes[i][0], strokes[i][1]));
        fx.putList(sTID("frameFXMulti"), list); any = true;
    }
    if (isArray(st.fill)) { fx.putObject(cTID("GrFl"), cTID("GrFl"), gradientDesc(st.fill)); any = true; }
    if (st.bevel) { fx.putObject(cTID("ebbl"), cTID("ebbl"), bevelDesc(st.bevel)); any = true; }
    if (st.shadow) { fx.putObject(cTID("DrSh"), cTID("DrSh"), shadowDesc(st.shadow)); any = true; }
    if (st.glow) { fx.putObject(cTID("OrGl"), cTID("OrGl"), glowDesc(st.glow)); any = true; }
    if (!any) return;
    app.activeDocument.activeLayer = layer;
    var d = new ActionDescriptor(), r = new ActionReference();
    r.putProperty(cTID("Prpr"), cTID("Lefx"));
    r.putEnumerated(cTID("Lyr "), cTID("Ordn"), cTID("Trgt"));
    d.putReference(cTID("null"), r);
    d.putObject(cTID("T   "), cTID("Lefx"), fx);
    executeAction(cTID("setd"), d, DialogModes.NO);
}

// ---------- テキスト ----------
function parseSpans(text) {
    var out = [], re = /\{(\w+):([^}]*)\}/g, pos = 0, m;
    while ((m = re.exec(text)) !== null) {
        if (m.index > pos) out.push([null, text.substring(pos, m.index)]);
        out.push([m[1], m[2]]);
        pos = m.index + m[0].length;
    }
    if (pos < text.length) out.push([null, text.substring(pos)]);
    return out;
}

function inkBounds(layer) {
    var b;
    try { b = layer.boundsNoEffects; } catch (e) { b = layer.bounds; }
    return [b[0].as("px"), b[1].as("px"), b[2].as("px"), b[3].as("px")];
}

function addText(group, s, st, x, baseline) {
    var doc = app.activeDocument;
    var l = group.artLayers.add();
    l.kind = LayerKind.TEXT;
    l.name = s;
    var t = l.textItem;
    t.kind = TextType.POINTTEXT;
    t.justification = Justification.LEFT;
    t.font = pickFont(st.font || "sans");
    t.size = new UnitValue(st.size * (st.scale || 1), "px");
    t.color = solid(isArray(st.fill) ? "#ffffff" : (st.fill || "#ffffff"));
    t.contents = s;
    t.position = [new UnitValue(x, "px"), new UnitValue(baseline, "px")];
    if (st.tracking) t.tracking = st.tracking * 10;
    applyFx(l, st);
    return l;
}

function buildLine(group, raw, base, styles, L, baseline) {
    var spans = parseSpans(raw), layers = [], x = 0, i;
    for (i = 0; i < spans.length; i++) {
        var st = merge(base, spans[i][0] ? styles[spans[i][0]] : null);
        var l = addText(group, spans[i][1], st, x, baseline);
        var b = inkBounds(l);
        var dx = x - b[0];
        if (i > 0 && dx !== 0) l.translate(dx, 0); // 前のスパンの右端にそろえる
        b = inkBounds(l);
        x = b[2] + st.size * 0.02;
        layers.push(l);
    }
    var left = inkBounds(layers[0])[0], right = inkBounds(layers[layers.length - 1])[2], width = right - left;
    return { layers: layers, left: left, width: width };
}

function drawTextLayer(L, styles) {
    var lines = L.lines;
    if (typeof lines == "string") {
        if (!CONTENT[lines]) return;
        lines = CONTENT[lines].split("\n");
    }
    var base = merge(styles[L.style || "base"] || {}, L.override);
    if (!base.size) base.size = L.size || 80;
    var group = app.activeDocument.layerSets.add();
    group.name = (typeof L.lines == "string" ? L.lines : "text");
    var y = L.y, gap = L.line_gap || 1.15, maxw = L.max_width || (SPEC.size[0] - 80);
    for (var i = 0; i < lines.length; i++) {
        var b = merge(base, null);
        var baseline = y + b.size * 0.88;
        var line = buildLine(group, lines[i], b, styles, L, baseline);
        if (line.width > maxw) { // 収まらなければ縮小して作り直す
            for (var k = 0; k < line.layers.length; k++) line.layers[k].remove();
            b.size = b.size * maxw / line.width;
            baseline = y + b.size * 0.88;
            line = buildLine(group, lines[i], b, styles, L, baseline);
        }
        var align = L.align || "center", target;
        if (align == "center") target = L.x - line.width / 2;
        else if (align == "right") target = L.x - line.width;
        else target = L.x;
        for (var j = 0; j < line.layers.length; j++) line.layers[j].translate(target - line.left, 0);
        y += b.size * gap;
    }
}

// ---------- 図形・背景 ----------
function openImageAsLayer(path, name) {
    var f = new File(path);
    if (!f.exists) f = new File(HERE + "/" + path);
    if (!f.exists) f = File.openDialog("背景画像を選んでください（" + path + "）");
    if (!f) return null;
    var target = app.activeDocument;
    var src = app.open(f);
    src.flatten();
    var l = src.activeLayer.duplicate(target, ElementPlacement.PLACEATBEGINNING);
    src.close(SaveOptions.DONOTSAVECHANGES);
    app.activeDocument = target;
    l.name = name || "画像";
    return l;
}

function coverInto(l, x0, y0, x1, y1) {
    var b = inkBounds(l), w = b[2] - b[0], h = b[3] - b[1];
    var r = Math.max((x1 - x0) / w, (y1 - y0) / h) * 100;
    l.resize(r, r, AnchorPosition.MIDDLECENTER);
    b = inkBounds(l);
    l.translate((x0 + x1) / 2 - (b[0] + b[2]) / 2, (y0 + y1) / 2 - (b[1] + b[3]) / 2);
}

function rectSel(x0, y0, x1, y1) {
    app.activeDocument.selection.select([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]);
}

function drawBackground(L) {
    if (!CONTENT.background) return;
    var doc = app.activeDocument;
    var l = openImageAsLayer(CONTENT.background, "背景");
    if (!l) return;
    coverInto(l, 0, 0, doc.width.as("px"), doc.height.as("px"));
    if (L.blur) l.applyGaussianBlur(L.blur);
    if (L.brightness !== undefined && L.brightness !== null) l.opacity = Math.round(L.brightness * 100); // 黒の下地に透かして暗くする
}

function drawImageSlot(L) {
    if (!CONTENT.background) return;
    var doc = app.activeDocument, bx = L.box;
    var l = openImageAsLayer(CONTENT.background, "写真枠");
    if (!l) return;
    coverInto(l, bx[0], bx[1], bx[2], bx[3]);
    rectSel(bx[0], bx[1], bx[2], bx[3]);
    doc.selection.invert();
    doc.activeLayer = l;
    doc.selection.clear();
    doc.selection.deselect();
    if (L.brightness) l.opacity = Math.round(L.brightness * 100);
}

function drawRect(L) {
    var doc = app.activeDocument, bx = L.box;
    var fill = L.fill || "#000000";
    var transparent = !isArray(fill) && parseHex(fill).a === 0;
    if (!transparent) {
        var l = doc.artLayers.add();
        l.name = "図形";
        rectSel(bx[0], bx[1], bx[2], bx[3]);
        doc.selection.fill(solid(isArray(fill) ? "#ffffff" : fill));
        doc.selection.deselect();
        if (!isArray(fill)) l.opacity = Math.round(parseHex(fill).a * 100 * (L.opacity || 1));
        var st = {};
        if (isArray(fill)) st.fill = fill;
        if (L.shadow) st.shadow = { offset: [8, 10], blur: 14, color: "#000000c8" };
        applyFx(l, st);
    }
    if (L.border) {
        var bl = doc.artLayers.add();
        bl.name = "枠線";
        rectSel(bx[0], bx[1], bx[2], bx[3]);
        doc.selection.stroke(solid(isArray(L.border[1]) ? L.border[1][0] : L.border[1]), L.border[0], StrokeLocation.INSIDE);
        doc.selection.deselect();
    }
}

function drawVignette(L) {
    var doc = app.activeDocument, W = doc.width.as("px"), H = doc.height.as("px");
    var l = doc.artLayers.add();
    l.name = "周辺減光";
    doc.selection.selectAll();
    doc.selection.fill(solid("#000000"));
    var d = new ActionDescriptor(), r = new ActionReference(), e = new ActionDescriptor();
    r.putProperty(cTID("Chnl"), cTID("fsel"));
    d.putReference(cTID("null"), r);
    e.putUnitDouble(cTID("Top "), cTID("#Pxl"), -H * 0.25);
    e.putUnitDouble(cTID("Left"), cTID("#Pxl"), -W * 0.15);
    e.putUnitDouble(cTID("Btom"), cTID("#Pxl"), H * 1.25);
    e.putUnitDouble(cTID("Rght"), cTID("#Pxl"), W * 1.15);
    d.putObject(cTID("T   "), cTID("Elps"), e);
    executeAction(cTID("setd"), d, DialogModes.NO);
    doc.selection.feather(120);
    doc.selection.clear();
    doc.selection.deselect();
    l.opacity = Math.round((L.strength || 0.7) * 100);
}

function drawGhost(L) {
    var doc = app.activeDocument;
    var text = (CONTENT[L.source] || "").replace(/\n/g, "").replace(/\{\w+:([^}]*)\}/g, "$1");
    var per = L.chars_per_line || 5, lines = [];
    for (var i = 0; i < text.length; i += per) lines.push(text.substr(i, per));
    var l = doc.artLayers.add();
    l.kind = LayerKind.TEXT;
    l.name = "背景の透かし文字";
    var t = l.textItem;
    t.font = pickFont(L.font || "sans");
    t.size = new UnitValue(L.size || 230, "px");
    t.useAutoLeading = false;
    t.leading = new UnitValue((L.size || 230) * 1.02, "px");
    var c = parseHex(L.color || "#ffffff22");
    t.color = solid(L.color || "#ffffff");
    t.contents = lines.join("\r");
    t.position = [new UnitValue(L.x || -20, "px"), new UnitValue((L.y || -40) + (L.size || 230) * 0.88, "px")];
    l.opacity = Math.round(c.a * 100);
    if (L.blur) { l.rasterize(RasterizeType.TEXTCONTENTS); l.applyGaussianBlur(L.blur); }
}

// ---------- 本体 ----------
function main() {
    var W = SPEC.size ? SPEC.size[0] : 1280, H = SPEC.size ? SPEC.size[1] : 720;
    var doc = app.documents.add(W, H, 72, SPEC.name || "thumbnail", NewDocumentMode.RGB, DocumentFill.TRANSPARENT);
    var baseLayer = doc.artLayers.add();
    baseLayer.name = "下地";
    doc.selection.selectAll();
    doc.selection.fill(solid(SPEC.base_color || "#000000"));
    doc.selection.deselect();
    var styles = SPEC.styles || {};
    for (var i = 0; i < SPEC.layers.length; i++) {
        var L = SPEC.layers[i];
        if (L.type == "background") drawBackground(L);
        else if (L.type == "vignette") drawVignette(L);
        else if (L.type == "rect") drawRect(L);
        else if (L.type == "image_slot") drawImageSlot(L);
        else if (L.type == "ghost_text") drawGhost(L);
        else if (L.type == "text") drawTextLayer(L, styles);
    }
    // 不要な初期レイヤーを削除
    try { doc.artLayers[doc.artLayers.length - 1].remove(); } catch (e) {}

    var base = OUTPUT_NAME;
    doc.saveAs(new File(HERE + "/" + base + ".psd"), new PhotoshopSaveOptions(), true);
    var png = new ExportOptionsSaveForWeb();
    png.format = SaveDocumentType.PNG;
    png.PNG8 = false;
    doc.exportDocument(new File(HERE + "/" + base + ".png"), ExportType.SAVEFORWEB, png);
    var msg = "完成しました: " + base + ".psd / " + base + ".png";
    if (_missingFonts.length) msg += "\n\n推奨フォントが見つからず代替フォントを使いました。Adobe Fonts で「源ノ角ゴシック JP Heavy」「源ノ明朝 JP Heavy」を有効にすると設計どおりになります。";
    alert(msg);
}

main();
