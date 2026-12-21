"""縦のショート（1080×1920）：本編の区間をつなぎ、上に見出し・下に注記の板を重ねる
python short_vertical.py <本編.mp4> <出力.mp4> <開始-終了,開始-終了,...> [見出し.json]
見出し.json：{"top1": 上の見出し1行目, "top2": 2行目, "top3": 小さい説明, "bottom": 本編への誘導}（省くと news09 の文言）"""
import sys, subprocess, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lab'))
import ui
from PIL import Image, ImageDraw
src, out, segs = sys.argv[1], sys.argv[2], [tuple(map(float, s.split('-'))) for s in sys.argv[3].split(',')]
W, H = 1080, 1920
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.rectangle((0, 0, W, 640), fill=(10, 14, 24, 255)); d.rectangle((0, 1248, W, H), fill=(10, 14, 24, 255))
T = {"top1": "パチ屋の外のデータ", "top2": "いつから禁止？", "top3": "広告宣伝ガイドライン 第4版（2026年12月11日）",
     "bottom": "日付4つと「なぜサイトまで止まる？」は本編で"}
if len(sys.argv) > 4:
    T.update(json.load(open(sys.argv[4], encoding="utf-8")))
d.text((W / 2, 250), T["top1"], font=ui.font("black", 96), fill=(255, 210, 90, 255), anchor="mm")
d.text((W / 2, 380), T["top2"], font=ui.font("black", 110), fill=(255, 255, 255, 255), anchor="mm")
d.text((W / 2, 520), T["top3"], font=ui.font("bold", 40), fill=(170, 200, 255, 255), anchor="mm")
d.text((W / 2, 1400), T["bottom"], font=ui.font("bold", 42), fill=(235, 238, 248, 255), anchor="mm")
d.text((W / 2, 1480), "ナギとバクのパチンコニュース", font=ui.font("black", 48), fill=(255, 210, 90, 255), anchor="mm")
d.text((W / 2, 1800), "音声は合成音声です　演出はイメージです", font=ui.font("medium", 34), fill=(190, 195, 210, 255), anchor="mm")
ovp = out + '.ov.png'; ov.save(ovp)
parts = []
for i, (a, b) in enumerate(segs):
    parts.append(f"[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={b - a - 0.25:.2f}:d=0.25[a{i}]")
n = len(segs)
fc = ";".join(parts) + ";" + "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca];" \
     f"[cv]scale=1080:-2,pad=1080:1920:0:640:color=0x0a0e18[pv];[pv][{n}:v]overlay=0:0[ov]"
ins = []
for a, b in segs:
    ins += ["-ss", str(a), "-t", str(b - a), "-i", src]
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", ovp, "-filter_complex", fc, "-map", "[ov]", "-map", "[ca]",
                "-c:v", "libx264", "-preset", "faster", "-crf", "21", "-tune", "animation", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
print(out)
