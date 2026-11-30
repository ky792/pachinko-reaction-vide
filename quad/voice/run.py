#!/usr/bin/env python3
"""QUAD（クアッド）のキャラボイス候補を Irodori-TTS で作る（GitHub Actions 用・ナギバクとは別管理）

  python quad/voice/run.py quad/voice/request.json <キャラID> <Irodori-TTS のフォルダ>

request.json:
  {"characters": {"<id>": {"name": "...", "lines": ["..."],
                            "variants": [{"name": "...", "checkpoint": "...", "caption": "...",
                                          "ref": "（任意）参照音声", "extra": ["--seed", "1"]}]}}}
出力：quad/voice/candidates/<id>/<変種名>.wav（テストセリフを0.6秒あけてつないだもの）
      quad/voice/candidates/<id>/<変種名>/<番号>.wav（1行ずつ）と index.json（生成設定の控え）
"""
import json, subprocess, sys, time, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    rq = json.load(open(sys.argv[1], encoding="utf-8"))
    cid, repo = sys.argv[2], Path(sys.argv[3]).resolve()
    if cid not in rq["characters"]:
        print("この回は", cid, "なし"); return
    ch = rq["characters"][cid]
    out = ROOT / "quad" / "voice" / "candidates" / cid
    out.mkdir(parents=True, exist_ok=True)
    work = Path("/tmp/quad") / cid
    work.mkdir(parents=True, exist_ok=True)
    index = []
    for v in ch["variants"]:
        args = ["--hf-checkpoint", v["checkpoint"]]
        if v.get("ref"):
            ref = work / f"ref_{v['name']}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str((ROOT / v["ref"]).resolve()), "-ac", "1", str(ref)], check=True)
            args += ["--ref-wav", str(ref)]
        else:
            args += ["--no-ref"]
        if v.get("caption"):
            args += ["--caption", v["caption"]]
        args += [str(a) for a in v.get("extra", [])]
        od = out / v["name"]
        od.mkdir(exist_ok=True)
        pcm, sr, t0 = [], 44100, time.time()
        for i, line in enumerate(ch["lines"], 1):
            raw = work / f"{v['name']}_{i}.wav"
            subprocess.run(["uv", "run", "--no-sync", "python", "infer.py", *args, "--text", line, "--output-wav", str(raw)],
                           cwd=repo, check=True)
            one = od / f"{i:02d}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ac", "1", "-ar", str(sr), "-sample_fmt", "s16", str(one)],
                           check=True)
            w = wave.open(str(one))
            pcm.append(w.readframes(w.getnframes()))
            pcm.append(b"\0\0" * int(sr * 0.6))
            print(cid, v["name"], i, line, flush=True)
        with wave.open(str(out / f"{v['name']}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b"".join(pcm))
        # 変種ごとに設定の控えを残す（並行実行で index.json が衝突しないように）
        json.dump({"file": f"{v['name']}.wav", **v, "lines": ch["lines"], "sec": round(time.time() - t0)},
                  open(out / f"{v['name']}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
