"""thumb_features.csv を集計して、伸びるサムネの条件を出す。

  python research/thumb_analysis.py research/data/2026-12-01
出力: <data_dir>/thumb_analysis.json（シート転記用の集計表）
"""
import csv, json, math, os, re, sys
import numpy as np

FEATURES = {
    "brightness": "明るさ", "saturation": "彩度", "contrast": "コントラスト",
    "gold": "金・黄色の割合", "red": "赤の割合", "pink_purple": "ピンク・紫の割合",
    "blue": "青の割合", "green": "緑の割合", "dark": "暗部の割合", "white": "白の割合",
    "faces": "顔の数", "ocr_chars": "読み取れた文字数", "text_area": "文字の面積",
}


def rank(a):
    order = np.argsort(a, kind="mergesort")
    r = np.empty(len(a))
    r[order] = np.arange(len(a))
    # 同順位は平均順位
    vals = np.asarray(a)
    for v in np.unique(vals):
        idx = vals == v
        r[idx] = r[idx].mean()
    return r


def spearman(x, y):
    return float(np.corrcoef(rank(x), rank(y))[0, 1])


def main():
    d = sys.argv[1]
    chans = {c["channelId"]: c for c in json.load(open(os.path.join(d, "channels.json")))}
    jp = re.compile(r"[぀-ヿ]")
    rows = [r for r in csv.DictReader(open(os.path.join(d, "thumb_features.csv"), encoding="utf-8"))
            if r["channelId"] in chans and jp.search(chans[r["channelId"]]["title"] + chans[r["channelId"]]["description"])
            and r["short"] == "0"]
    y = np.log10(np.array([float(r["views_per_day"]) + 1 for r in rows]))
    # チャンネルの強さを除いた値（同じチャンネル内で伸びた/伸びなかった）
    by_ch = {}
    for i, r in enumerate(rows):
        by_ch.setdefault(r["channelId"], []).append(i)
    y_within = np.full(len(rows), np.nan)
    for ids in by_ch.values():
        if len(ids) >= 3:
            y_within[ids] = y[ids] - y[ids].mean()
    m = ~np.isnan(y_within)

    result = {"n": len(rows), "n_within": int(m.sum()), "features": []}
    for key, label in FEATURES.items():
        x = np.array([float(r[key]) for r in rows])
        if key == "faces":
            groups = [("顔なし", x == 0), ("顔あり", x > 0)]
        else:
            q1, q2 = np.quantile(x, [1 / 3, 2 / 3])
            if q1 == q2:
                groups = [("0", x <= q1), ("0より大", x > q1)]
            else:
                groups = [("低", x <= q1), ("中", (x > q1) & (x <= q2)), ("高", x > q2)]
        bins = []
        for name, g in groups:
            vpd = 10 ** y[g] - 1
            bins.append({"bin": name, "n": int(g.sum()), "median_vpd": round(float(np.median(vpd)), 0) if g.sum() else 0,
                         "range": [round(float(x[g].min()), 3), round(float(x[g].max()), 3)] if g.sum() else None})
        result["features"].append({
            "key": key, "label": label,
            "spearman_all": round(spearman(x, y), 3),
            "spearman_within": round(spearman(x[m], y_within[m]), 3) if m.sum() > 20 else None,
            "bins": bins,
        })
    result["features"].sort(key=lambda f: -abs(f["spearman_within"] or 0))
    out = os.path.join(d, "thumb_analysis.json")
    json.dump(result, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"n={result['n']} (チャンネル内比較 {result['n_within']})")
    for f in result["features"]:
        b = " / ".join(f"{x['bin']}:{x['median_vpd']:.0f}(n{x['n']})" for x in f["bins"])
        print(f"{f['label']:<12} 全体 {f['spearman_all']:+.2f}  チャンネル内 {f['spearman_within'] if f['spearman_within'] is None else format(f['spearman_within'], '+.2f')}  | {b}")


if __name__ == "__main__":
    main()
