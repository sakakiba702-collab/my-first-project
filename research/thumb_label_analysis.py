"""目視ラベル（構図・文言パターン・文字量）と1日あたり再生数の関係を集計する。

  python research/thumb_label_analysis.py research/data/2026-12-01
"""
import csv, json, os, sys
import numpy as np

LAYOUT = {"A": "かけ流し型（幻想風景＋小さな指示＋中央の約束）", "B": "縦長パネル／縦動画", "C": "期限警告型",
          "D": "シンボル参加型（○○と目が合ったら）", "E": "人物＋文字", "F": "写真＋大文字", "G": "落ち着いたBGM型",
          "H": "イラスト＋文字", "I": "神仏＋文字", "J": "単色地のベタ文字煽り", "X": "その他"}
FLAG = {"d": "日付・期限", "w": "視聴指示（見て・再生して）", "m": "お金・宝くじ", "o": "〜だけで",
        "s": "睡眠・癒し・浄化", "k": "神仏・龍神・縁起物", "h": "選ばれた人・限定", "n": "数字", "q": "煽り（実話・削除・緊急）"}
TEXT = {"0": "文字なし", "1": "少（〜8字）", "2": "中（9〜20字）", "3": "多（21字〜）"}


def main():
    d = sys.argv[1]
    order = json.load(open(os.path.join(d, "thumb_labels_order.json")))
    feats = {r["videoId"]: r for r in csv.DictReader(open(os.path.join(d, "thumb_features.csv"), encoding="utf-8"))}
    rows = []
    for line in open(os.path.join(d, "thumb_labels_raw.txt"), encoding="utf-8"):
        idx, lay, flags, txt = line.strip().split(":")
        f = feats[order[int(idx) - 1]]
        rows.append({"videoId": f["videoId"], "channelId": f["channelId"], "layout": lay, "flags": flags, "text": txt,
                     "vpd": float(f["views_per_day"]), "dur": int(f["durationSec"])})
    out = {}
    for name, sub in (("all", rows), ("long", [r for r in rows if r["dur"] > 180])):
        y = np.log10(np.array([r["vpd"] + 1 for r in sub]))
        ch = {}
        for i, r in enumerate(sub):
            ch.setdefault(r["channelId"], []).append(i)
        resid = np.full(len(sub), np.nan)
        for ids in ch.values():
            if len(ids) >= 3:
                resid[ids] = y[ids] - y[ids].mean()

        def summ(mask):
            m = np.array(mask)
            if m.sum() == 0:
                return None
            rr = resid[m]
            rr = rr[~np.isnan(rr)]
            return {"n": int(m.sum()), "channels": len({sub[i]["channelId"] for i in np.where(m)[0]}),
                    "median_vpd": round(float(np.median(10 ** y[m] - 1))),
                    "within_x": round(float(10 ** rr.mean()), 2) if len(rr) >= 5 else None, "n_within": int(len(rr))}
        res = {"n": len(sub), "layout": {}, "flag": {}, "text": {}}
        for k, lab in LAYOUT.items():
            s = summ([r["layout"] == k for r in sub])
            if s: res["layout"][lab] = s
        for k, lab in FLAG.items():
            res["flag"][lab] = {"あり": summ([k in r["flags"] for r in sub]), "なし": summ([k not in r["flags"] for r in sub])}
        for k, lab in TEXT.items():
            s = summ([r["text"] == k for r in sub])
            if s: res["text"][lab] = s
        out[name] = res
    json.dump(out, open(os.path.join(d, "thumb_label_analysis.json"), "w"), ensure_ascii=False, indent=1)
    for name, res in out.items():
        print(f"\n===== {name} (n={res['n']}) 中央値/1日 | チャンネル内倍率(n) =====")
        for sec in ("layout", "text"):
            for lab, s in sorted(res[sec].items(), key=lambda kv: -(kv[1]["within_x"] or 0)):
                print(f"  {lab:<32} n{s['n']:>3} ch{s['channels']:>3}  中央値{s['median_vpd']:>6}  内{s['within_x']}({s['n_within']})")
            print("  --")
        for lab, s in sorted(res["flag"].items(), key=lambda kv: -((kv[1]['あり'] or {}).get('within_x') or 0)):
            a, b = s["あり"], s["なし"]
            print(f"  {lab:<20} あり n{a['n']:>3} 中央値{a['median_vpd']:>6} 内{a['within_x']}  | なし 中央値{b['median_vpd']:>6} 内{b['within_x']}")


if __name__ == "__main__":
    main()
