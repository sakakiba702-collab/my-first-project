"""背景画像＋キラキラ素材＋BGMから、Premiere Pro で開けるプロジェクト一式と確認用MP4を作る。

  python video/build.py --image media/images/forest_stream.jpg \
      --overlay media/video_src/forest_stream.mp4 --audio media/audio/morning_at_the_shrine.mp3 \
      --name forest_shrine_01 -o video/out

出力: video/out/<name>/
  <name>.xml     Premiere で「ファイル > 読み込み」する（Final Cut Pro XML 形式）
  media/         背景（4K）、キラキラ素材、BGM
  <name>_preview.mp4（--render を付けたとき）
"""
import argparse, os, shutil, subprocess, urllib.parse
from xml.sax.saxutils import escape
from PIL import Image

FPS = 30
W, H = 1920, 1080


def probe_seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def pathurl(path):
    return "file://localhost" + urllib.parse.quote(os.path.abspath(path))


def file_el(fid, path, frames, kind, width=None, height=None, first=True):
    if not first:
        return f'<file id="{fid}"/>'
    name = escape(os.path.basename(path))
    media = ""
    if kind in ("video", "still"):
        media += (f"<video><samplecharacteristics><rate><timebase>{FPS}</timebase></rate>"
                  f"<width>{width}</width><height>{height}</height></samplecharacteristics></video>")
    if kind == "audio" or kind == "video_audio":
        media += "<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio>"
    return (f'<file id="{fid}"><name>{name}</name><pathurl>{pathurl(path)}</pathurl>'
            f"<rate><timebase>{FPS}</timebase></rate><duration>{frames}</duration><media>{media}</media></file>")


def motion(scale_from, scale_to, length):
    return ("<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory>"
            "<effecttype>motion</effecttype><mediatype>video</mediatype>"
            "<parameter><parameterid>scale</parameterid><name>Scale</name><valuemin>0</valuemin><valuemax>1000</valuemax>"
            f"<keyframe><when>0</when><value>{scale_from}</value></keyframe>"
            f"<keyframe><when>{length}</when><value>{scale_to}</value></keyframe></parameter></effect></filter>")


def opacity(pct):
    return ("<filter><effect><name>Opacity</name><effectid>opacity</effectid><effectcategory>motion</effectcategory>"
            "<effecttype>motion</effecttype><mediatype>video</mediatype>"
            f"<parameter><parameterid>opacity</parameterid><name>Opacity</name><valuemin>0</valuemin><valuemax>100</valuemax><value>{pct}</value></parameter>"
            "</effect></filter>")


def clip(cid, name, fileel, start, end, in_, out, extra="", mediatype="video"):
    return (f'<clipitem id="{cid}"><name>{escape(name)}</name><enabled>TRUE</enabled>'
            f"<rate><timebase>{FPS}</timebase></rate><start>{start}</start><end>{end}</end><in>{in_}</in><out>{out}</out>"
            f"{fileel}{extra}</clipitem>")


def build(a):
    pkg = os.path.join(a.out, a.name)
    media = os.path.join(pkg, "media")
    os.makedirs(media, exist_ok=True)
    # 背景は4Kに拡大して保存（Premiereで50%表示＝フルHDぴったり、ズームしても粗くならない）
    bg = os.path.join(media, "background_4k.jpg")
    Image.open(a.image).convert("RGB").resize((3840, 2160), Image.LANCZOS).save(bg, quality=94)
    ov = os.path.join(media, "sparkle_" + os.path.basename(a.overlay))
    au = os.path.join(media, "bgm_" + os.path.basename(a.audio))
    shutil.copy(a.overlay, ov)
    shutil.copy(a.audio, au)

    total = int(round(probe_seconds(au) * FPS))
    ov_len = int(round(probe_seconds(ov) * FPS))

    v1 = clip("bg", "背景", file_el("f_bg", bg, total, "still", 3840, 2160), 0, total, 0, total,
              motion(50, 50 * a.zoom, total))
    v2, t, i = [], 0, 0
    while t < total:
        n = min(ov_len, total - t)
        v2.append(clip(f"ov{i}", "キラキラ", file_el("f_ov", ov, ov_len, "video", W, H, first=(i == 0)), t, t + n, 0, n,
                       f"<compositemode>screen</compositemode>{opacity(a.sparkle_opacity)}"))
        t += n
        i += 1
    a1 = clip("bgm", "BGM", file_el("f_au", au, total, "audio"), 0, total, 0, total, mediatype="audio")

    xml = ('<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE xmeml><xmeml version="4"><sequence id="seq">'
           f"<name>{escape(a.name)}</name><duration>{total}</duration><rate><timebase>{FPS}</timebase></rate>"
           "<media><video><format><samplecharacteristics>"
           f"<rate><timebase>{FPS}</timebase></rate><width>{W}</width><height>{H}</height><pixelaspectratio>square</pixelaspectratio>"
           "</samplecharacteristics></format>"
           f"<track>{v1}</track><track>{''.join(v2)}</track></video>"
           f"<audio><track>{a1}</track></audio></media></sequence></xmeml>")
    xml_path = os.path.join(pkg, a.name + ".xml")
    open(xml_path, "w", encoding="utf-8").write(xml)

    if a.render:
        dur = total / FPS
        z = (a.zoom - 1) / total
        out = os.path.join(pkg, a.name + "_preview.mp4")
        fc = (f"[0:v]scale=3840:2160,zoompan=z='1+{z:.8f}*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},format=gbrp[bg];"
              f"[1:v]scale={W}:{H},format=gbrp,colorchannelmixer=aa={a.sparkle_opacity/100}[fx];"
              f"[bg][fx]blend=all_mode=screen:all_opacity={a.sparkle_opacity/100},format=yuv420p,"
              f"fade=t=in:st=0:d=2,fade=t=out:st={dur-3:.2f}:d=3[v];"
              f"[2:a]afade=t=out:st={dur-3:.2f}:d=3[a]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", bg,
                        "-stream_loop", "-1", "-i", ov, "-i", au, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                        "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", out], check=True)
    print(pkg)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--overlay", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--zoom", type=float, default=1.12, help="最後に何倍までズームするか")
    ap.add_argument("--sparkle-opacity", type=int, default=90)
    ap.add_argument("--render", action="store_true", help="確認用MP4も書き出す")
    ap.add_argument("-o", "--out", default="video/out")
    build(ap.parse_args())
