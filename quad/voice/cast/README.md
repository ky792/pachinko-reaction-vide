# QUAD（クアッド）キャラボイス（確定版）

ナギバクとは別管理。すべて Irodori-TTS v4.1-Small（MIT）で、各キャラの `ref.m4a`（参照音声）＋ `profile.json` の caption で生成する。

| キャラ | 確定日 | 元にした候補 |
|---|---|---|
| 神代レン（ren） | 2026-11-29 | かなり低め_s101 |
| 九条レイ（rei） | 2026-12-01 | 「かなり低いアルト」指定の掛け合い1本目を参照＋凛とした大人の女性の指定文（s301・速さ0.82） |
| 御影シオン（shion） | 2026-11-30 | 候補3の1本目を参照（s19） |
| 天城ミオ（mio） | 2026-11-30 | 候補2の2本目を参照（s713） |
| SOPHIA（sophia） | 2026-12-26 | 老執事の1本目を参照（s11・速さ0.88） |

## 生成のしかた
`quad/voice/request.json` の variants に、各キャラの `profile.json` の checkpoint・caption・ref（と extra）を入れて push すると、
GitHub Actions（quad-voice.yml）が `quad/voice/candidates/<キャラID>/` に結果を返す。
seed を変えても声は同じになることを確認済み（レン・レイは新しいセリフでも確認）。

## 注意
- 実在の声優・既存キャラの声を参照音声にしない（Irodori の利用規約で禁止）
- ナギバクの音声素材・設定は使わない・上書きしない
