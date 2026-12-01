"""スピリチュアル/ヒーリングBGM系の競合チャンネルと動画を YouTube Data API v3 で収集する。

APIキーは環境のネットワークシークレット(X-Goog-Api-Key)としてプロキシが付与する前提。
使い方: python research/collect.py --days 30 --out data/
"""
import argparse, json, os, re, sys, time, datetime as dt
import urllib.request, urllib.parse

API = "https://www.googleapis.com/youtube/v3/"
KEYWORDS = [
    "開運 BGM", "金運 周波数", "見るだけで 運気", "聴き流すだけ 金運", "浄化 BGM 528Hz",
    "引き寄せ 周波数", "宇宙銀行", "龍神 金運", "毘沙門天 金運", "恋愛成就 周波数",
    "邪気払い BGM", "一粒万倍日", "天赦日", "波動 高める 音楽", "ソルフェジオ周波数",
]
quota = 0

def call(endpoint, cost, **params):
    global quota
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"X-Goog-Api-Key": os.environ.get("YOUTUBE_API_KEY", "proxy")})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                quota += cost
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode()
            if e.code >= 500 and attempt < 2:
                time.sleep(2 ** attempt); continue
            sys.exit(f"API error {e.code}: {body[:300]}")

def chunks(xs, n=50):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]

def iso_dur(s):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    d, h, mi, se = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + se

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--out", default="data")
    ap.add_argument("--keywords", nargs="*", default=KEYWORDS)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%SZ")

    found = {}  # videoId -> set(keywords)
    for kw in a.keywords:
        r = call("search", 100, part="id", q=kw, type="video", order="viewCount", maxResults=50,
                 publishedAfter=after, regionCode="JP", relevanceLanguage="ja")
        for it in r.get("items", []):
            found.setdefault(it["id"]["videoId"], set()).add(kw)

    videos = []
    for ids in chunks(list(found)):
        r = call("videos", 1, part="snippet,statistics,contentDetails", id=",".join(ids), maxResults=50)
        for v in r.get("items", []):
            s, st = v["snippet"], v.get("statistics", {})
            videos.append({
                "videoId": v["id"], "title": s["title"], "channelId": s["channelId"],
                "channelTitle": s["channelTitle"], "publishedAt": s["publishedAt"],
                "durationSec": iso_dur(v["contentDetails"].get("duration")),
                "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)),
                "comments": int(st.get("commentCount", 0)), "tags": s.get("tags", []),
                "description": s.get("description", ""),
                "thumb": (s.get("thumbnails", {}).get("maxres") or s.get("thumbnails", {}).get("high") or {}).get("url", ""),
                "keywords": sorted(found[v["id"]]),
            })

    chan_ids = sorted({v["channelId"] for v in videos})
    channels = []
    for ids in chunks(chan_ids):
        r = call("channels", 1, part="snippet,statistics", id=",".join(ids), maxResults=50)
        for c in r.get("items", []):
            s, st = c["snippet"], c["statistics"]
            channels.append({
                "channelId": c["id"], "title": s["title"], "handle": s.get("customUrl", ""),
                "publishedAt": s["publishedAt"], "subscribers": int(st.get("subscriberCount", 0)),
                "views": int(st.get("viewCount", 0)), "videoCount": int(st.get("videoCount", 0)),
                "description": s.get("description", ""), "country": s.get("country", ""),
            })

    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M JST")
    meta = {"fetchedAt": stamp, "days": a.days, "keywords": a.keywords, "quotaUsed": quota,
            "videos": len(videos), "channels": len(channels)}
    for name, obj in (("videos.json", videos), ("channels.json", channels), ("meta.json", meta)):
        with open(os.path.join(a.out, name), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))

if __name__ == "__main__":
    main()
