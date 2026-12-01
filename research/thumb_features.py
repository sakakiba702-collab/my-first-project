"""サムネ画像から特徴量を取り、1日あたり再生数との関係を調べる。

  python research/thumb_features.py research/data/2026-12-01 research/thumbnails/hq
出力: <data_dir>/thumb_features.csv
"""
import csv, json, os, re, subprocess, sys, datetime as dt
import concurrent.futures as cf
import numpy as np
import cv2

cv2.setNumThreads(1)
os.environ.setdefault("OMP_THREAD_LIMIT", "1")

FACE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
JP = re.compile(r"[぀-ヿ一-鿿0-9０-９]")


def load(path):
    img = cv2.imread(path)
    if img is None:
        return None
    h, w = img.shape[:2]
    if (w, h) == (480, 360):  # 16:9 の上下黒帯を除く
        img = img[45:315]
    return img


def ocr(img):
    big = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    ok, buf = cv2.imencode(".png", big)
    out = subprocess.run(["tesseract", "stdin", "stdout", "-l", "jpn", "--psm", "11", "tsv"],
                         input=buf.tobytes(), capture_output=True).stdout.decode("utf-8", "ignore")
    chars, area = 0, 0
    H, W = big.shape[:2]
    for line in out.splitlines()[1:]:
        f = line.split("\t")
        if len(f) < 12 or not f[11].strip():
            continue
        try:
            conf = float(f[10])
        except ValueError:
            continue
        if conf < 55:
            continue
        n = len(JP.findall(f[11]))
        if n:
            chars += n
            area += int(f[8]) * int(f[9])
    return chars, area / (W * H)


def features(path):
    img = load(path)
    if img is None:
        return None
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(float)
    H = hsv[:, :, 0] * 2  # 0-360
    S = hsv[:, :, 1] / 255
    V = hsv[:, :, 2] / 255
    L = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[:, :, 0] / 255
    share = lambda m: float(m.mean())
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = FACE.detectMultiScale(gray, 1.1, 6, minSize=(36, 36))
    chars, text_area = ocr(img)
    return {
        "brightness": round(float(V.mean()), 3),
        "saturation": round(float(S.mean()), 3),
        "contrast": round(float(L.std()), 3),
        "gold": round(share((H >= 35) & (H <= 65) & (S > 0.45) & (V > 0.45)), 3),
        "red": round(share(((H < 15) | (H > 345)) & (S > 0.5) & (V > 0.35)), 3),
        "pink_purple": round(share((H >= 270) & (H <= 345) & (S > 0.35) & (V > 0.3)), 3),
        "blue": round(share((H >= 190) & (H < 270) & (S > 0.3) & (V > 0.3)), 3),
        "green": round(share((H >= 70) & (H < 170) & (S > 0.3) & (V > 0.3)), 3),
        "dark": round(share(V < 0.18), 3),
        "white": round(share((S < 0.12) & (V > 0.85)), 3),
        "faces": int(len(faces)),
        "ocr_chars": chars,
        "text_area": round(text_area, 3),
    }


def main():
    data_dir, thumb_dir = sys.argv[1], sys.argv[2]
    videos = json.load(open(os.path.join(data_dir, "videos.json")))
    meta = json.load(open(os.path.join(data_dir, "meta.json")))
    fetched = dt.datetime.strptime(meta["fetchedAt"][:16], "%Y-%m-%d %H:%M") - dt.timedelta(hours=9)
    paths = [os.path.join(thumb_dir, v["videoId"] + ".jpg") for v in videos]
    feats = [None] * len(paths)
    with cf.ThreadPoolExecutor(4) as ex:  # 重い処理は tesseract の子プロセス側なのでスレッドで十分
        futs = {ex.submit(features, p): i for i, p in enumerate(paths)}
        for n, fu in enumerate(cf.as_completed(futs), 1):
            feats[futs[fu]] = fu.result()
            if n % 50 == 0:
                print(f"{n}/{len(paths)}", flush=True)
    rows = []
    for v, f in zip(videos, feats):
        if not f:
            continue
        pub = dt.datetime.fromisoformat(v["publishedAt"].replace("Z", ""))
        days = max(1.0, (fetched - pub).total_seconds() / 86400)
        short = v["durationSec"] <= 60 or "#short" in v["title"].lower()
        rows.append({"videoId": v["videoId"], "channelId": v["channelId"], "views": v["views"],
                     "days": round(days, 2), "views_per_day": round(v["views"] / days, 1),
                     "durationSec": v["durationSec"], "short": int(short), **f})
    out = os.path.join(data_dir, "thumb_features.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(out, len(rows))


if __name__ == "__main__":
    main()
