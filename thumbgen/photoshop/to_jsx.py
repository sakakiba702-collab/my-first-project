"""テンプレートJSONと中身JSONから、Photoshopで実行する .jsx を作る。

  python thumbgen/photoshop/to_jsx.py thumbgen/templates/t5_symbol.json thumbgen/samples/t5.json -o thumbgen/photoshop/out/t5

出力フォルダには .jsx と背景画像が入る。Photoshop で
「ファイル」→「スクリプト」→「参照...」から .jsx を選ぶと、同じフォルダに PSD と PNG ができる。
"""
import argparse, json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("content")
    ap.add_argument("-o", "--out", required=True, help="出力フォルダ")
    a = ap.parse_args()
    tpl = json.load(open(a.template, encoding="utf-8"))
    content = json.load(open(a.content, encoding="utf-8"))
    os.makedirs(a.out, exist_ok=True)
    name = os.path.splitext(os.path.basename(a.content))[0]
    bg = content.get("background")
    if bg:
        src = bg if os.path.isabs(bg) else os.path.join(os.path.dirname(os.path.abspath(a.content)), bg)
        dst = os.path.basename(src)
        shutil.copy(src, os.path.join(a.out, dst))
        content = dict(content, background=dst)
    runtime = open(os.path.join(HERE, "runtime.jsx"), encoding="utf-8").read()
    head = runtime.split("\n#target photoshop", 1)
    body = "#target photoshop" + head[1] if len(head) == 2 else runtime
    js = ("// 自動生成: " + os.path.basename(a.template) + " + " + os.path.basename(a.content) + "\n"
          + "var SPEC = " + json.dumps(tpl, ensure_ascii=True) + ";\n"
          + "var CONTENT = " + json.dumps(content, ensure_ascii=True) + ";\n"
          + "var OUTPUT_NAME = " + json.dumps(name) + ";\n")
    out = os.path.join(a.out, name + ".jsx")
    # ExtendScript が日本語を正しく読むよう BOM 付き UTF-8 で保存
    with open(out, "w", encoding="utf-8-sig") as f:
        f.write(body.replace("#target photoshop", "#target photoshop\n" + js, 1))
    print(out)


if __name__ == "__main__":
    main()
