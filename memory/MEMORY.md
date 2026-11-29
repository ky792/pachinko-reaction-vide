# ナギバク共有記憶（正本：memory/store.json）

ナギバク制作に関わるAI（Claude・Claude Code・Codex・ChatGPT）はこの内容に従う。
ここにない設定は推測で決めず、ここと矛盾する指示が来たら確認する。追加・変更の手順は memory/README.md。

最終更新：2026-11-29T11:18:58+09:00　件数：43　未解決の矛盾：2

## キャラ設定

- 継続率解析ロボの正式名は「RNC-01」。バクは正式名称で呼び、ナギは「レン」と呼ぶ（2026-10-27・claude-chat・`ren.name`）
- ナギとバクの表情集（各8表情のステッカー風シート）を画像生成の基準にする（2026-11-21・claude-chat・`character.design_ref`）
- ナギを中立の説明機械にしない。バクに無理な逆張りをさせない。説明の都合で不自然な発言や分かったふりをさせない（2026-11-05・claude-chat・`character.policy`）
- サムネ案（文章）は不要だが、頼まれたらサムネ画像そのものは作る。#03 は remotion/src/NewsThumb03.tsx（1280×720・見出し＋登場VTuberの公式画像＋左下にナギとバク）（2026-11-29・claude・`thumbnail`）
- ナギの喋り方は、語尾を少し伸ばすふわふわ系のJKっぽい感じ（イントネーションのメリハリは欲しい）（2026-10-20・claude-chat・`nagi.speech`）
- ナギ＝白うさぎ。片耳折れ、背中の培養液タンクの脳が本体、紺のハーネス＋青いタブレット。冷静・知的・標準語（2026-10-25・claude-chat・`nagi.base`）
- ナギの肉体は常に眠り目で、目を開けさせない（2026-10-25・claude-chat・`nagi.eyes`）
- バクの一人称は「ウチ」（俺・オレは使わない）（2026-10-26・claude-chat・`baku.first_person`）
- バクの先輩らしさは「経験から言い切る」。打ち手の実感で断言し、濁さない。数字・仕様の断言はナギの役（2026-11-07・docs/NAGIBAKU_LESSONS.md（feat/kyu001-voice）・`baku.senpai`）
- バク＝橙の猫。頭にゴーグル、白×橙の作業服。研究施設のメカニック。明るく少し生意気、自然な関西弁。パチンコ経験豊富なプレイヤー目線（無知キャラにしない）（2026-10-25・claude-chat・`baku.base`）
- バクは女の子（2026-10-26・claude-chat・`baku.gender`）
- 舞台は「ナギバク研究所」（2人が住んでスペック・歴史・業界ニュースを研究）。研究費の足りない貧乏研究所で、バクは実戦で負けることがある（2026-10-29・claude-chat・`world.lab`）

## 演出・見た目の好み

- BGMは控えめすぎず大きめが好み（オチで無音になるのが分かるように）（2026-10-20・claude-chat・`bgm.volume`）
- スペック・振り分けはカードではなく、円グラフ（中に文字あり）か読みやすい表で見せる（2026-10-24・claude-chat・`spec.charts`）
- 休憩室回は資料をホワイトボード風カードで出し、スロットの流れはフロー図アニメ、就活のたとえはドット絵のレトロゲーム風で見せる（2026-11-21・claude-chat・`kyu.visuals`）
- 研究所動画のUIはペルソナ5Rの思想だけ取り入れた独自UI（濃紺ベース・シアン主・オレンジ副・赤は警告。派手な演出は重要場面だけ）（2026-11-06・claude-chat・`lab.ui`）
- ナギバクの声は少し早口（1.1倍）（2026-10-24・claude-chat・`voice.speed`）

## 制作方針

- 企業案件も狙うので、台本でメーカー等をあまり下げず敵を作らない（2026-10-26・claude-chat・`script.no_enemies`）
- 昔の台は今の基準と照らし合わせて語る（今は1/399が普通なので初代の1/397を「重い」と言わない）（2026-10-21・CLAUDE.md（feat/kyu001-voice）・`script.history_context`）
- 公開時期で古くなる言い回し（初日取れるかな・導入予定・今の新台など）は使わない（2026-10-21・CLAUDE.md（feat/kyu001-voice）・`script.no_timely_phrases`）
- 1本に時間をかけすぎず、やりながら改善する本数重視（2026-10-29・claude-chat・`workflow.volume`）
- キャラの表情素材など過去に渡した素材を、再度用意するよう頼まない（2026-11-21・claude-chat・`assets.no_reask`）
- 台本の書き直し・声の作り直し・演出・書き出しは承認を待たずに最後まで進め、できたものを見せる（公開・削除などはしない）（2026-10-22・CLAUDE.md（feat/kyu001-voice）・`workflow.less_confirm`）
- キャラの声は台本どおりのTTS音声だけを使い、台本にない声（叫び・笑い・相づち等）は入れない。書き出し前に全行を文字起こしで照合し、合格した声だけを使う（2026-11-22・claude-chat・`voice.hallucination`）

## 修正指示（過去の指摘）

- お金・決済・換金の言葉は正確に。章をキャラの教訓で締めない（2026-11-05・docs/NAGIBAKU_LESSONS.md（feat/kyu001-voice）・`script.money_words`）
- 「負けた」場面でバクを笑っているように見せない（号泣・笑いすぎの絵は使わず、あたふた・涙目）（2026-11-22・claude-chat・`kyu.ochi_face`）
- ホールの設備と打ち手の動きは、今のホールで実際にどうなっているかから書く。もっともらしい便利さ・不便さを想像で作らない（2026-11-05・docs/NAGIBAKU_LESSONS.md（feat/kyu001-voice）・`script.hall_reality`）
- 整理できる疑問と視聴者が知りたい疑問は別。打っている人が気にしているかで企画を選ぶ。タイトルは口に出して気持ちいい言葉にする（2026-11-05・docs/NAGIBAKU_LESSONS.md（feat/kyu001-voice）・`script.real_questions`）
- 打ち手らしい会話にする（俗っぽくてよい）。作り物っぽい台詞はNG（2026-10-23・claude-chat・`script.natural_talk`）
- OP曲などを短く切り出すときは、途中でフェードアウトさせず、曲のフレーズの切れ目（次のフレーズの頭の一発）で締める。#03のOPは8小節フレーズが一周して締まるよう16秒にした（2026-11-29・claude・`correction.b43cd784`）
- ナギは「他の」を「たの」と読む。《他の|ほかの》と書く（ニュース回#03 05_genjou-008・2026-11-27）（2026-11-29・claude・`correction.363d871c`）
- ナギ（AivisSpeech コハク）は「〜を行ってきた」の「行って」を「いって」と読む。台本で《行ってきた|おこなってきた》と書く（ニュース回#03 04_chigai-005・ユーザー指摘 2026-11-27）（2026-11-29・claude・`correction.3580c3c9`）

## 決定事項

- ニュース回は普通のニュース番組風（冒頭は寸劇なし、専用OPアニメとBGM、約10分、立ち絵で報道台の手前に立ち指し棒を使う）（2026-10-29・claude-chat・`series.news.look`）
- ニュース回#03からOP曲をユーザー提供の曲（Gemini「TOP OF THE HOUR」）に変更（2026-11-28）。15秒に切り出した remotion/public/news_open_v2.wav（原曲5.31〜20.31秒）で、OPアニメ remotion/src/NewsOpening03.tsx はこの曲のドロップ・BPM150に合わせてある。#02 の OP（news_open.wav）は元のまま（2026-11-29・claude・`decision.b45cb1b9`）
- ニュース回は指示書に「研究所」とあっても、前回のニュース回（News02・キャッシュレス回）と同じ画面で作る：スタジオ・報道台・白パネル・見出しバー・ティッカー・章アイキャッチ・15秒OP（2026-11-27）（2026-11-29・claude・`decision.1cfe180c`）
- バクの立ち絵は 2026-11-28 にユーザーが渡した新しい絵（上半身・片手を挙げた笑顔・両耳あり）に変更。今後の立ち絵はこれ。白背景を抜いた版を remotion/public/baku_stand.png に置いた（前の baku.png は耳が片方ない）（2026-11-29・claude・`decision.a27f2dfb`）
- 「ナギバクの休憩室」は研究所の休憩中に2人がパチンコ・パチスロの疑問や不満を自由に語る会話中心のシリーズ（ニュース読み上げや授業形式にしない）（2026-11-17・claude-chat・`series.kyukeishitsu`）
- EDは全シリーズ共通で、ユーザー指定の絵（ナギバク研究所の看板・チャンネル登録ボタン「よろしくね！」・椅子でくつろぐナギとバク）＋ユーザーがGeminiで作った曲にする（2026-11-28）。部品は ky792/pachinko-reaction-vide の remotion/src/common/NagibakuEnding.tsx（絵 remotion/public/common/ending.png、曲 remotion/public/common/ending_bgm.wav＝原曲の頭90秒、サビ20.68秒）。本編の後に10秒のエンドカード、曲は最後の台詞の下から流してカードでサビ（2026-11-29・claude・`decision.6efa2a5d`）
- YOUTOPYA回にハルルナ・YOUTOPYAの公式画像（キュインPORTAL・©HEIWA）を入れる。画面にクレジット表示（2026-11-27）（2026-11-29・claude・`decision.6ba80ac9`）
- 共通EDのエンドカードは1枚絵を固定（ズームしない）で、部分ごとに少しだけ動かす：ナギ・バクの呼吸（バクは笑って肩が揺れる）、チャンネル登録ボタンの脈打ち、吹き出し「よろしくね！」のぴょこっ、キラキラ線の点滅、ライト・ホログラムの光のゆらぎ、窓の星のまたたき、マグカップの湯気、看板ネオンのチカッ（2026-11-28）。remotion/src/common/NagibakuEnding.tsx（2026-11-29・claude・`decision.d72be40a`）
- 新台解説シリーズは歴史回と一目で違う見た目にする（号外風：紙地×黄×太い墨線）（2026-10-25・claude-chat・`series.shinsai.look`）
- ナギバクの動画はRemotionで作る（2026-11-05・claude-chat・`render.engine`）
- YouTubeの概要欄はナギバクとチャンネルの紹介だけ（スペック・目次は不要）。サムネ案も不要（2026-10-25・claude-chat・`description`）
