#!/usr/bin/env python3
"""request.json の scene の順にキャラごとの音声をつなぎ、掛け合いの1本にする

  python quad/voice/assemble_scene.py quad/voice/request.json <変種名> <出力.m4a> [キャラID=変種名 ...]
  （後ろの指定で、そのキャラだけ別の変種の音声に差し替える）

各キャラの音声は quad/voice/candidates/<キャラID>/<変種名>/<NN>.m4a（そのキャラのセリフ順の番号）。
生成音声の頭と尻に付く無音（約0.2秒＋0.4秒）は削り、セリフ間の無音は scene の pause_after_ms どおりにする。
"""
import json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SR = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
TRIM = f"{SR},areverse,{SR},areverse"


def main():
    rq = json.load(open(sys.argv[1], encoding="utf-8"))
    variant, out = sys.argv[2], Path(sys.argv[3])
    override = dict(a.split("=", 1) for a in sys.argv[4:])
    count, parts = {}, []
    tmp = Path(tempfile.mkdtemp())
    for i, s in enumerate(rq["scene"]):
        c = s["char"]
        count[c] = count.get(c, 0) + 1
        src = ROOT / "quad" / "voice" / "candidates" / c / override.get(c, variant) / f"{count[c]:02d}.m4a"
        w = tmp / f"{i:03d}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", "44100", "-af", TRIM, str(w)], check=True)
        parts.append(w)
        ms = s.get("pause_after_ms", 0)
        if ms:
            g = tmp / f"{i:03d}_gap.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", str(ms / 1000),
                            "-i", "anullsrc=r=44100:cl=mono", str(g)], check=True)
            parts.append(g)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c:a", "aac", "-b:a", "160k", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    main()
