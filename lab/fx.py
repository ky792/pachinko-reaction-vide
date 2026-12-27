"""実機の演出のオマージュ（再現演出）。台本の @dir fx=<種類> で、そのセリフから span 行ぶん出す。

  - 時刻はセリフの中の言葉の位置（文字数の割合）で決まる（marks）。尺・間は変えない
  - 絵はすべてその場で描くオリジナル（ロゴ・実機映像・キャラ絵は使わない）
  - キャラの上・字幕の下に重ねる（字幕は常に読める）

種類（FX）と、反応する言葉：
  bousou    ボタン→暗転→「まさか、」→「暴走！？」（鼓動3拍）
  flame     青い炎が立ちのぼり、ドクン／鼓動で脈打つ
  knife     ズバッ：画面が斜めに切れてずれる（白）
  yari      引き裂く：画面が赤く裂ける
  kourin    暗転して「まもなく／降臨」
  omedetou  おめでとう：光と紙吹雪、拍手
  lever     震える／ロング振動：画面が震える、風：風が抜ける
  rebabu    白・赤・虹：画面の縁が順に光る
  honeycomb ハニカム：金のハニカムが走る
  emergency EMERGENCY：赤い警報の帯と点滅
  spiral    スパイラル：渦とカウントダウン
  beat      鼓動：暗い中で赤く脈打つ
  （牙狼）garo_ken 牙狼剣／fog 顔の枠／konjiki 金色／inazuma 稲妻保留／door 1回転
  （牙狼v2）hane 羽根とメーター／battle 1stバトル／shingeki 震撃／nanairo 7色／yami 闇→光／tokei 長い変動
           byousoku 秒速／kasane 初代と重なる／vlight 光の枠／count3000 カウントアップ／kyokugen 1500vs7500／burst
  （ニュース第2回・図解のアニメ）lvmeter Lv.1〜Lv.4の札とメーター／flag 通常時が3つの部屋に分かれて玉が移る／hold4 保留4つ→やめどき→？
  （ニュース第6回・図解のアニメ）tesuryo 手数料の札2枚／kentei 検定3年→認定／nyukae 入替の流れ（承認のときの実地調査を一部省略）／keisan 20台で−1,500円
  （ニュース第7回・図解のアニメ）youbou3 要望3つの札と「貸玉の料金」は入っていない／kotowari 上限3万円の提案→「認められない」と理由2つ→遊技と賭博の線／haba 賞品の値段の目盛りと上限の線（10,560円）→上限が上がる（？）
  （ニュース第8回・図解のアニメ）kensu 是正勧告の件数（全体 626→404件・取材 57→98件）／kentou3 第4版で検討3つ／renmark 取材の告知とつながったサイトの毎日のマーク→是正勧告／soto 店の建物の中と外（外のデータは検討中・？）
  （ニュース第9回・図解のアニメ）kinshi 店の建物の外の3つの道に「禁止」・データの札・例外は本人の分だけ／deguchi 店から外へのデータの管を店の側で止める・第三者の媒体の関与の4本の糸→店の広告・文書で説明／hizuke 日付4つの時間の線（12/26・1/11・2/1・3/31）と「追加の制限？」
  （ニュース第3回・図解のアニメ）santen 三店方式で景品が一周する／jikagai 別会社の看板がはがれて中身が店とつながる／count19 2007→2026のカウントと「19年ぶり」
"""
import colorsys
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import ui
from ui import W, H, prog, ease_out, ease_in_out, ease_out_back, fade, paste

RED = (214, 28, 36)
BLUE = (60, 150, 255)
GOLD = (255, 200, 80)

# span＝何行ぶん続けるか、marks＝反応する言葉（同じ名前に複数の言葉を並べられる。出てきた順に全部拾う）
FX = {
    "bousou": {"span": 2, "marks": {"btn": ["ボタン"], "dark": ["暗転"], "text": ["まさか"]}, "bgm": "cut:dark"},
    "flame": {"span": 3, "marks": {"fire": ["青い炎"], "beat": ["ドクン", "鼓動"]}, "bgm": "duck:fire"},
    "knife": {"span": 2, "marks": {"cut": ["ズバッ"]}},
    "yari": {"span": 2, "marks": {"cut": ["引き裂く"]}},
    "kourin": {"span": 2, "marks": {"text": ["まもなく降臨"]}, "bgm": "cut:text"},
    "omedetou": {"span": 1, "marks": {"go": ["おめでとう"]}},
    "lever": {"span": 2, "marks": {"shake": ["震える"], "long": ["ロング振動"], "wind": ["風"]}},
    "rebabu": {"span": 1, "marks": {"c": ["白", "赤", "虹"]}},
    "honeycomb": {"span": 2, "marks": {"go": ["ハニカム"]}},
    "emergency": {"span": 2, "marks": {"go": ["EMERGENCY"]}},
    "spiral": {"span": 1, "marks": {"go": ["スパイラル"]}},
    "beat": {"span": 1, "marks": {"beat": ["鼓動"]}},
    # ---- 牙狼
    "garo_ken": {"span": 2, "marks": {"stab": ["牙狼剣", "斬馬剣"], "push": ["押し込む"]}},
    "fog": {"span": 2, "marks": {"go": ["F.O.G."], "pulse": ["顔や"]}},
    "konjiki": {"span": 1, "marks": {"go": ["金色"]}},
    "inazuma": {"span": 2, "marks": {"strike": ["稲妻"]}},
    "door": {"span": 2, "marks": {"go": ["1回転"]}},
    # 牙狼回 v2：台ごとに1つ
    "hane": {"span": 3, "marks": {"open": ["羽根"], "v": ["Vに"], "p50": ["50%"], "p82": ["82%"]}},
    "battle": {"span": 3, "marks": {"go": ["1stバトル"], "weak": ["弱"], "strong": ["強"]}},
    "shingeki": {"span": 2, "marks": {"go": ["震撃"], "don": ["ドン"]}},
    "nanairo": {"span": 2, "marks": {"go": ["L.F.O.G."], "color": ["7色"]}},
    "yami": {"span": 2, "marks": {"light": ["照らす"], "back": ["戻ってきた"]}},
    "tokei": {"span": 2, "marks": {"go": ["変動が長い"], "slow": ["なかなか"]}},
    "byousoku": {"span": 2, "marks": {"go": ["秒速"], "kore": ["これや"]}},
    "kasane": {"span": 3, "marks": {"now": ["81%"], "old": ["82%"]}},
    "vlight": {"span": 1, "marks": {"go": ["V-LIGHT"]}},
    "count3000": {"span": 2, "marks": {"go": ["3000"]}},
    "kyokugen": {"span": 3, "marks": {"go": ["極限"], "win": ["勝てば"], "lose": ["負けても"]}},
    "burst": {"span": 1, "marks": {"go": ["BURST"]}},
    # 牙狼回 v3（栄光・転落・復活）：章の切り替えの演出。実機の再現ではないので注釈は出さない（NO_NOTE）
    "tenraku": {"span": 2, "marks": {"go": ["転落"]}},
    "fukkatsu": {"span": 2, "marks": {"go": ["100万"]}},
    # ニュース第2回（日工組の4カテゴリ・通常時フラグ）：仕組みの図解アニメ。実機の画面ではない
    "lvmeter": {"span": 2, "marks": {"l1": ["Lv.1"], "l2": ["Lv.2"], "l3": ["Lv.3"], "l4": ["Lv.4"]}},
    "flag": {"span": 2, "marks": {"go": ["いくつかの状態"], "k": ["回転数", "チャンス目", "RUSHの終わり"], "move": ["状態が移る"]}},
    "hold4": {"span": 2, "marks": {"h": ["保留4つ"], "yame": ["やめられる"], "nai": ["無くなる"], "next": ["次の人"]}},
    # ニュース第3回（石巻の自家買い）：三店方式・自家買い・19年ぶり（図解のアニメ。実機の再現ではないので注釈は出さない）
    "santen": {"span": 3, "marks": {"hall": ["店は"], "kyaku": ["客は"], "kokan": ["交換所に"], "tonya": ["問屋に"], "back": ["店に卸す"], "loop": ["一周"]}},
    "jikagai": {"span": 2, "marks": {"name": ["別の会社"], "naka": ["中身"], "kanban": ["看板"], "okane": ["お金"]}},
    "count19": {"span": 2, "marks": {"y": ["2007年"], "go": ["19年ぶり"], "dai": ["何周"]}},
    # ニュース第4回：認証協の元代表理事の逮捕（お金の流れの図解。実機の再現ではないので注釈は出さない）
    "okane": {"span": 7, "marks": {"shop": ["店が払う"], "kyo": ["認証協を通って"], "maker": ["製造会社に"], "ikkai": ["一回通る"],
                                   "buhin": ["部品の業者から"], "takai": ["高い部品代"], "noru": ["上に乗っかって"], "harau": ["認証協が払う"],
                                   "sagaku": ["差額"], "consul": ["コンサル料"], "modoru": ["本人の側"], "loop": ["ぐるっと"]}},
    "wari": {"span": 3, "marks": {"total": ["1億7500万円"], "div": ["台数で割る"], "per": ["7100円"], "toke": ["溶かす"], "oku": ["億になる"]}},
    "busoku": {"span": 3, "marks": {"dai": ["スマート遊技機"], "unit": ["45万台"], "han": ["半分もなかった"], "shima": ["島に並べられへん"]}},
    # ニュース第5回：広告宣伝ガイドライン（おすすめは7日以上・分かる人には分かる広告・是正要望書の流れ。図解のアニメなので注釈は出さない）
    "nana": {"span": 3, "marks": {"go": ["以上続けて"], "hi": ["日替わり"], "nioi": ["匂わせ"]}},
    "wakaru": {"span": 3, "marks": {"go": ["分かる人だけ"], "kaeru": ["普通に打って"], "nai": ["何の情報もない"], "aiko": ["合言葉"]}},
    "youbou": {"span": 8, "marks": {"n611": ["611店舗"], "tori": ["撮って"], "kentou": ["検討会"], "sho": ["是正要望書"], "n29": ["29店舗"],
                                    "again": ["もう一回"], "bare": ["バレる"], "betto": ["別途の対応"], "mada": ["示されてない"]}},
    # ニュース第6回：入替の承認と認定の手数料（図解のアニメなので注釈は出さない）
    "tesuryo": {"span": 4, "marks": {"shounin": ["の承認"], "n3900": ["3900円"], "dai": ["ちゃんと値段"], "nintei": ["もう1つが"], "n3030": ["3030円"]}},
    "kentei": {"span": 4, "marks": {"k3": ["3年"], "kire": ["期限が切れる"], "nintei": ["認定を受ける"], "furui": ["島に残って"], "kigen": ["期限はある"]}},
    "nyukae": {"span": 9, "marks": {"shorui": ["証明の写し"], "hosho": ["保証書"], "onaji": ["同じだって"], "kuru": ["店に来て"], "jicchi": ["実地調査っていう"],
                                    "fusei": ["不正改造"], "habuku": ["一部省く"], "tameshi": ["試したら"], "heru": ["回数が減ったら"]}},
    "keisan": {"span": 3, "marks": {"dai20": ["20台"], "o6000": ["6000円"], "n4500": ["4500円"], "s1500": ["1500円安く"], "toke": ["溶ける"], "keiei": ["経営"]}},
    # ニュース第7回（賞品の上限の引き上げの要望）
    "youbou3": {"span": 4, "marks": {"c1": ["上限の引き上げ"], "c2": ["オンライン化"], "c3": ["デジタルの賞品"], "kashi": ["貸玉の話"], "shohin": ["出す賞品"]}},
    "kotowari": {"span": 7, "marks": {"ans": ["認められない"], "r1": ["射幸心を"], "kimochi": ["一発当てたろ"], "r2": ["賭博罪"], "yugi": ["あくまで遊技"], "sen": ["線なんや"]}},
    "haba": {"span": 4, "marks": {"now": ["1万560円"], "up": ["上限が上がれば"], "game": ["ゲーム機みたいな"], "kaeru": ["抱えて"], "iiwake": ["言い訳に使う"]}},
    # ニュース第8回（広告宣伝ガイドライン第4版：是正勧告の件数・検討3つ・取材とサイトのマーク・店の外のデータ）
    "kensu": {"span": 5, "marks": {"n404": ["404件"], "n626": ["626件"], "gen": ["35%"], "shuzai": ["第三者取材"], "n98": ["98件"], "bai": ["1.7倍"]}},
    "kentou3": {"span": 3, "marks": {"k1": ["判断の基準"], "k2": ["店の建物の外"], "k3": ["経営者"], "k12": ["取材とデータ"]}},
    "renmark": {"span": 5, "marks": {"poster": ["月ごとの取材"], "site": ["つながったサイト"], "mainichi": ["ほぼ毎日"], "jun": ["順に回して"], "nioi": ["匂わせ"]}},
    "soto": {"span": 4, "marks": {"soto": ["建物の外"], "naka": ["打ってる最中"], "sumaho": ["スマホ"], "kotae": ["答え合わせ"]}},
    # ニュース第9回（広告宣伝ガイドライン第4版の発出：店の外の表示の禁止・店の出口を止める作り・日付4つ）
    "kinshi": {"span": 8, "marks": {"tate": ["建物の外"], "kin": ["禁止"], "sns": ["SNS"], "shuzai": ["頼んだ取材"], "jigyo": ["事業者"], "michi": ["3つの道"],
                                    "d2": ["どのデータか"], "sadama": ["差玉"], "graph": ["スランプグラフ"], "rank": ["ランキング"], "shoritsu": ["勝率"],
                                    "zenbu": ["ほぼ全部"], "reigai": ["例外"], "jibun": ["自分で打った"]}},
    "deguchi": {"span": 6, "marks": {"moto": ["もとをたどると"], "mise": ["店から出た"], "tome": ["店の側で止めれば"], "soto": ["外も止まる"],
                                     "shibaru": ["縛れる"], "deru": ["出るところ"], "baitai": ["第三者の媒体"], "k1": ["頼んだり"], "k2": ["情報を渡したり"],
                                     "k3": ["お金を払ったり"], "k4": ["確かめたり"], "kokoku": ["店の広告"], "keiei": ["経営者"], "bunsho": ["文書で"]}},
    "hizuke": {"span": 8, "marks": {"d1": ["12月26日"], "d2": ["1月11日"], "d3": ["2月1日"], "saito": ["ひと月"], "d4": ["3月31日"], "nenmatsu": ["年末年始"],
                                    "kinshi": ["禁止も"], "nakunaru": ["無くなる"], "mada": ["決まってはいない"]}},
    # ニュース第10回（自己申告・家族申告プログラム：申し込みの流れ・7店に1店・まとめて申告の検討）
    "shinkoku": {"span": 6, "marks": {"mise": ["店に行って"], "shashin": ["写真と"], "mibun": ["身分証"], "goggle": ["ゴーグル"], "kigen": ["期限は1年"],
                                      "koe": ["声をかけて"], "taiten": ["退店"], "mimawari": ["見回り"], "camera": ["防犯カメラ"], "kao": ["顔認証"], "card": ["会員カード"]}},
    "nanaten": {"span": 4, "marks": {"kaito": ["5664店"], "ninzu": ["1393人"], "mise751": ["751店"], "nana": ["7店に1店"], "zero": ["0人"], "hoka": ["ほとんどの店"]}},
    "ikkatsu": {"span": 5, "marks": {"ima": ["店ごとに"], "kami": ["紙で"], "matome": ["まとめて届く"], "tonari": ["隣町"], "kento": ["検討を急いで"],
                                     "net": ["ネットで"], "sumaho": ["スマホ"], "mada": ["決まってはいない"], "keikaku": ["基本計画"]}},
    # ニュース第11回（貯玉補償：分かれ道・賞品と上限・変わった5つ・確かめる3つ）
    "wakaremichi": {"span": 5, "marks": {"harau": ["払う力があれば"], "seisan": ["清算"], "annai": ["案内"], "harigami": ["貼り紙"], "kikin": ["基金が出てくる"],
                                         "harae": ["払えなく"], "riji": ["理事会"], "kimeta": ["決めたとき"], "futsu": ["ふつうに閉める"], "ugokanai": ["動かない"], "miotosu": ["見落とさない"]}},
    "hosho100": {"span": 6, "marks": {"genkin": ["現金じゃなくて"], "shohin": ["賞品"], "catalog": ["カタログ"], "yuso": ["郵送"], "kinken": ["金券"], "hikide": ["引き出物"],
                                      "jogen": ["上限は"], "tama": ["25万個"], "medal": ["5万枚"], "man100": ["100万円"], "enq": ["2018年"], "p95": ["95%"], "tsuzuku": ["店が続く"]}},
    "kawatta5": {"span": 10, "marks": {"c1": ["1つ目"], "c2": ["2つ目"], "c3": ["3つ目"], "c4": ["4つ目"], "c5": ["5つ目"], "system": ["システム"], "hottara": ["ほったらかし"],
                                       "bunsho": ["文章に"], "hagaki": ["はがき"], "chigau": ["違う。"], "site": ["サイトには載る"], "yen1000": ["1000円"], "saigai": ["災害"],
                                       "yuzu": ["譲られて"], "hikitsugi": ["引き継がれなかったら"], "kanban": ["看板"]}},
    "check3": {"span": 4, "marks": {"k1": ["基金に入ってるか"], "search": ["加盟店を調べられる"], "n5420": ["5420店"], "k2": ["長く行ってない"], "zan": ["残り"],
                                    "k3": ["譲られる"], "hiki": ["引き継がれるか"]}},
}
NO_NOTE = {"tenraku", "fukkatsu", "lvmeter", "santen", "jikagai", "count19", "okane", "wari", "busoku", "nana", "wakaru", "youbou", "tesuryo", "kentei", "nyukae", "keisan", "youbou3", "kotowari", "haba", "kensu", "kentou3", "renmark", "soto", "kinshi", "deguchi", "hizuke", "shinkoku", "nanaten", "ikkatsu", "wakaremichi", "hosho100", "kawatta5", "check3"}


# ---------------------------------------------------------------- 台本 → 時刻
def find_marks(fx, text, t, dur):
    """このセリフの中で、反応する言葉が出てくる時刻を拾う"""
    n = max(len(text), 1)
    for name, words in FX[fx["kind"]]["marks"].items():
        hits = []
        for w in words:
            i = text.find(w)
            while i >= 0:
                hits.append(round(t + dur * i / n, 3))
                i = text.find(w, i + 1)
        fx["marks"].setdefault(name, []).extend(sorted(hits))


def _m(fx, name, k=0, default=None):
    ms = fx["marks"].get(name) or []
    return ms[k] if len(ms) > k else default


def finish(fx, end, scene):
    """演出の終わりが決まったら、効果音・BGM の出し入れを足して scene に入れる"""
    fx.pop("left", None)
    fx["end"] = end
    k, s0 = fx["kind"], fx["start"]
    se = scene["se"]

    def add(t, kind, gain):
        if t is not None:
            se.append({"t": round(t, 3), "kind": kind, "gain": gain})

    if k == "bousou":
        tx = _m(fx, "text", default=s0 + 2)
        add(_m(fx, "btn"), "pon", 0.22)
        add(_m(fx, "dark"), "shu", 0.12)
        for i in range(3):
            add(tx + 0.9 + 0.85 * i, "heartbeat", 0.55 - 0.12 * i)
    elif k == "flame":
        add(_m(fx, "fire"), "flame", 0.30)
        for b in fx["marks"].get("beat", []):
            add(b, "heartbeat", 0.5)
    elif k in ("knife", "yari"):
        c = _m(fx, "cut", default=s0 + 1)
        add(c - 0.08, "shu", 0.18)
        add(c, "impact", 0.30 if k == "yari" else 0.22)
    elif k == "kourin":
        add(_m(fx, "text"), "don", 0.25)
    elif k == "omedetou":
        add(_m(fx, "go"), "clap", 0.32)
    elif k == "lever":
        add(_m(fx, "shake"), "rumble", 0.35)
        add(_m(fx, "long"), "rumble_long", 0.38)
        add(_m(fx, "wind"), "shu", 0.20)
    elif k == "rebabu":
        for i, c in enumerate(fx["marks"].get("c", [])[:3]):
            add(c, "piko" if i == 2 else "pon", 0.16 + 0.05 * i)
    elif k == "honeycomb":
        add(_m(fx, "go"), "shu", 0.18)
    elif k == "emergency":
        add(_m(fx, "go"), "alarm", 0.26)
    elif k == "spiral":
        g = _m(fx, "go", default=s0)
        n = int(max(0, end - g - 0.3))
        for i in range(n + 1):
            add(g + 0.3 + i, "tick", 0.20)
    elif k == "beat":
        b = _m(fx, "beat", default=s0 + 1)
        add(b, "heartbeat", 0.5)
        add(b + 0.85, "heartbeat", 0.4)

    elif k == "garo_ken":
        st = _m(fx, "stab", default=s0 + 0.5)
        add(st - 0.65, "piko", 0.10); add(st - 0.22, "shu", 0.24); add(st, "impact", 0.34); add(st, "rumble", 0.22)
        st2 = fx["marks"].get("stab", [])[1:2]
        for x in st2:
            add(x, "flame", 0.22)
        add(_m(fx, "push"), "don", 0.3); add(_m(fx, "push"), "impact", 0.2)
    elif k == "fog":
        g = _m(fx, "go", default=s0)
        add(g - 0.6, "shu", 0.12); add(g, "rumble", 0.22)
        for i in range(6):
            add(g + 0.15 + 0.07 * i, "tick", 0.14)                      # 装甲がはまる音
        add(g + FOG_LOCK, "impact", 0.30)
        add(_m(fx, "pulse"), "don", 0.22)
    elif k == "konjiki":
        g = _m(fx, "go", default=s0); add(g, "shu", 0.15); add(g + 0.35, "piko", 0.14)
    elif k == "inazuma":
        for b in fx["marks"].get("strike", [])[:2]:
            add(b, "impact", 0.28)
    elif k == "door":
        g = _m(fx, "go", default=s0); add(g, "shu", 0.2); add(g + 0.35, "don", 0.3)
    elif k == "hane":
        for o in fx["marks"].get("open", [])[:2]:
            add(o, "piko", 0.12)
        v = _m(fx, "v"); add(v + 0.7 if v is not None else None, "pon", 0.2)
        add(_m(fx, "p50"), "shu", 0.12); add(_m(fx, "p82"), "piko", 0.18)
    elif k == "battle":
        add(_m(fx, "go"), "taiko", 0.25); add(_m(fx, "weak"), "pon", 0.15); add(_m(fx, "strong"), "impact", 0.26)
    elif k == "shingeki":
        for h in (fx["marks"].get("go", []) + fx["marks"].get("don", []))[:3]:
            add(h, "don", 0.34); add(h, "rumble", 0.3)
    elif k == "nanairo":
        g = _m(fx, "go", default=s0); add(g, "shu", 0.18); add(g + FOG_LOCK / 3.5, "impact", 0.26); add(_m(fx, "color"), "piko", 0.18)
    elif k == "yami":
        add(_m(fx, "light"), "shu", 0.16); add(_m(fx, "back"), "pon", 0.16)
    elif k == "tokei":
        g = _m(fx, "go", default=s0)
        for i in range(int(max(0, end - g))):
            add(g + i, "tick", 0.22)
    elif k == "byousoku":
        g = _m(fx, "go", default=s0); add(g, "shu", 0.22)
        st = _m(fx, "kore", default=end - 0.6)
        for i in range(3):
            add(st + 0.12 * i, "pon", 0.16)
    elif k == "kasane":
        add(_m(fx, "now"), "pon", 0.15); o = _m(fx, "old"); add(o, "pon", 0.15)
        add(o + 1.7 if o is not None else None, "impact", 0.22)
    elif k == "vlight":
        g = _m(fx, "go", default=s0); add(g, "shu", 0.2); add(g + 1.1, "piko", 0.16)
    elif k == "count3000":
        g = _m(fx, "go", default=s0)
        for i in range(10):
            add(g + 0.13 * i, "tick", 0.16)
        add(g + 1.3, "impact", 0.24)
    elif k == "kyokugen":
        add(_m(fx, "go"), "taiko", 0.25); add(_m(fx, "win"), "impact", 0.28)
    elif k == "burst":
        g = _m(fx, "go", default=s0); add(g - 0.3, "shu", 0.18); add(g, "impact", 0.32)
    elif k == "tenraku":
        g = _m(fx, "go", default=s0); add(g, "impact", 0.22); add(g + 0.1, "rumble", 0.2)
    elif k == "fukkatsu":
        g = _m(fx, "go", default=s0); add(g - 0.25, "shu", 0.18); add(g, "don", 0.32); add(g + 0.05, "impact", 0.24)
    elif k == "lvmeter":
        for i, nm in enumerate(("l1", "l2", "l3", "l4")):
            add(_m(fx, nm), "pon" if i < 3 else "impact", 0.16 + 0.04 * i)
    elif k == "flag":
        add(_m(fx, "go"), "shu", 0.18)
        for x in fx["marks"].get("k", [])[:3]:
            add(x, "piko", 0.15)
        add(_m(fx, "move"), "pon", 0.24)
    elif k == "hold4":
        h = _m(fx, "h", default=s0)
        for i in range(4):
            add(h + 0.15 * i, "tick", 0.16)
        add(_m(fx, "yame"), "pon", 0.18); add(_m(fx, "nai"), "shu", 0.18)
        nx = _m(fx, "next"); add(nx, "impact", 0.22)
    elif k == "santen":
        add(_m(fx, "hall"), "pon", 0.16)
        for nm in ("kyaku", "kokan", "tonya", "back"):
            add(_m(fx, nm), "shu", 0.14)
        add(_m(fx, "kokan") + 0.5 if _m(fx, "kokan") is not None else None, "piko", 0.14)   # お金が戻る
        lp = _m(fx, "loop"); add(lp, "piko", 0.18); add(lp + 0.25 if lp is not None else None, "pon", 0.2)
    elif k == "jikagai":
        add(_m(fx, "name"), "pon", 0.16)
        nk = _m(fx, "naka"); add(nk, "shu", 0.2); add(nk + 0.45 if nk is not None else None, "don", 0.26)
        add(_m(fx, "kanban"), "impact", 0.2)
    elif k == "count19":
        y = _m(fx, "y", default=s0 + 0.5); g = _m(fx, "go", default=y + 2.0)
        n = 10
        for i in range(n):
            add(y + 0.3 + (g - y - 0.3) * i / n, "tick", 0.14)
        add(g, "impact", 0.26); add(_m(fx, "dai"), "pon", 0.16)
    elif k == "okane":
        for nm in ("shop", "kyo", "maker", "buhin"):
            add(_m(fx, nm), "pon", 0.14)
        tk = _m(fx, "takai")
        for i in range(4):
            add(tk + 0.25 + 0.12 * i if tk is not None else None, "tick", 0.15)
        add(_m(fx, "noru"), "shu", 0.16); add(_m(fx, "harau"), "piko", 0.16)
        add(_m(fx, "sagaku"), "shu", 0.18); add(_m(fx, "consul"), "pon", 0.18); add(_m(fx, "modoru"), "don", 0.24)
        lp = _m(fx, "loop"); add(lp, "shu", 0.2); add(lp + 0.6 if lp is not None else None, "impact", 0.24)
    elif k == "wari":
        tt = _m(fx, "total", default=s0 + 0.3); add(tt, "don", 0.22)
        dv = _m(fx, "div", default=tt + 1.2); add(dv, "shu", 0.2)
        for i in range(12):
            add(dv + 0.25 + 0.06 * i, "tick", 0.12)
        add(_m(fx, "per"), "impact", 0.24); add(_m(fx, "oku"), "don", 0.24)
    elif k == "busoku":
        d0 = _m(fx, "dai", default=s0 + 1)
        for i in range(6):
            add(d0 + 0.1 * i, "tick", 0.13)
        u0 = _m(fx, "unit")
        for i in range(3):
            add(u0 + 0.1 * i if u0 is not None else None, "tick", 0.13)
        add(_m(fx, "han"), "impact", 0.22); add(_m(fx, "shima"), "pon", 0.16)
    elif k == "nana":
        g = _m(fx, "go", default=s0 + 0.4)
        for i in range(7):
            add(g + 0.12 * i, "tick", 0.13)
        add(g + 0.95, "piko", 0.16)
        h = _m(fx, "hi")
        for i in range(7):
            add(h + 0.15 * i if h is not None else None, "pon", 0.08)
        add(_m(fx, "nioi"), "impact", 0.22)
    elif k == "wakaru":
        add(_m(fx, "go"), "piko", 0.18)
        nt = _m(fx, "nai")
        for i in range(5):
            add(nt + 0.12 * i if nt is not None else None, "tick", 0.12)
        add(_m(fx, "aiko"), "impact", 0.26)
    elif k == "youbou":
        n6 = _m(fx, "n611", default=s0 + 0.3)
        for i in range(10):
            add(n6 + 0.08 * i, "tick", 0.12)
        add(_m(fx, "tori"), "shu", 0.16); add(_m(fx, "kentou"), "pon", 0.14)
        add(_m(fx, "sho"), "don", 0.26); add(_m(fx, "n29"), "impact", 0.22)
        add(_m(fx, "again"), "shu", 0.16); add(_m(fx, "bare"), "piko", 0.16); add(_m(fx, "betto"), "don", 0.2)
    elif k == "tesuryo":
        add(_m(fx, "shounin"), "pon", 0.15); add(_m(fx, "nintei"), "pon", 0.15)
        for nm in ("n3900", "n3030"):
            x = _m(fx, nm)
            if x is not None:
                add(x, "shu", 0.14)
                for i in range(6):
                    add(x + 0.12 * i, "tick", 0.11)
                add(x + 0.85, "don", 0.22)
        add(_m(fx, "dai"), "piko", 0.15)
    elif k == "kentei":
        g = _m(fx, "k3", default=s0 + 0.5)
        for i in range(3):
            add(g + 0.33 * (i + 1), "tick", 0.15)
        add(_m(fx, "kire"), "impact", 0.22); add(_m(fx, "nintei"), "shu", 0.18)
        add(_m(fx, "furui"), "pon", 0.15); add(_m(fx, "kigen"), "piko", 0.13)
    elif k == "nyukae":
        for nm in ("shorui", "hosho", "kuru"):
            add(_m(fx, nm), "pon", 0.14)
        add(_m(fx, "jicchi"), "shu", 0.15); add(_m(fx, "fusei"), "impact", 0.2)
        add(_m(fx, "habuku"), "don", 0.26); add(_m(fx, "tameshi"), "piko", 0.13); add(_m(fx, "heru"), "pon", 0.15)
    elif k == "youbou3":
        for nm in ("c1", "c2", "c3"):
            add(_m(fx, nm), "pon", 0.16)
        add(_m(fx, "kashi"), "impact", 0.18); add(_m(fx, "shohin"), "piko", 0.15)
    elif k == "kotowari":
        add(_m(fx, "ans"), "don", 0.27)
        add(_m(fx, "r1"), "shu", 0.15); add(_m(fx, "r2"), "shu", 0.15)
        add(_m(fx, "yugi"), "pon", 0.15); add(_m(fx, "sen"), "impact", 0.24)
    elif k == "haba":
        g = _m(fx, "now", default=s0 + 0.4)
        for i in range(5):
            add(g - 0.6 + 0.1 * i, "tick", 0.11)
        add(g, "impact", 0.2); add(_m(fx, "up"), "shu", 0.17); add(_m(fx, "game"), "piko", 0.16)
        add(_m(fx, "kaeru"), "pon", 0.14)
    elif k == "kensu":
        g = _m(fx, "n404", default=s0 + 0.6)
        for i in range(8):
            add(g - 0.9 + 0.1 * i, "tick", 0.1)
        add(_m(fx, "gen"), "don", 0.24); add(_m(fx, "shuzai"), "pon", 0.15)
        add(_m(fx, "n98"), "shu", 0.15); add(_m(fx, "bai"), "impact", 0.22)
    elif k == "kentou3":
        for nm in ("k1", "k2", "k3"):
            add(_m(fx, nm), "pon", 0.16)
        add(_m(fx, "k12"), "piko", 0.15)
    elif k == "renmark":
        add(_m(fx, "poster"), "pon", 0.15); add(_m(fx, "site"), "shu", 0.15)
        md = _m(fx, "mainichi")
        for i in range(7):
            add(md + 0.22 * i if md is not None else None, "tick", 0.12)
        add(_m(fx, "jun"), "piko", 0.15); add(_m(fx, "nioi"), "impact", 0.26)
    elif k == "soto":
        add(_m(fx, "soto"), "shu", 0.16); add(_m(fx, "naka"), "pon", 0.13)
        add(_m(fx, "sumaho"), "piko", 0.15); add(_m(fx, "kotae"), "shu", 0.12)
    elif k == "kinshi":
        add(_m(fx, "tate"), "shu", 0.15); add(_m(fx, "kin"), "don", 0.24)
        for nm in ("sns", "shuzai", "jigyo"):
            add(_m(fx, nm), "pon", 0.15)
        add(_m(fx, "michi"), "impact", 0.2)
        g = _m(fx, "d2")
        for i in range(10):
            add(g + 0.3 + 0.16 * i if g is not None else None, "tick", 0.11)
        add(_m(fx, "zenbu"), "impact", 0.24); add(_m(fx, "reigai"), "piko", 0.16); add(_m(fx, "jibun"), "pon", 0.15)
    elif k == "deguchi":
        add(_m(fx, "mise"), "shu", 0.14)
        tm = _m(fx, "tome")
        for i in range(3):
            add(tm + 0.15 * i if tm is not None else None, "don", 0.18)
        add(_m(fx, "soto"), "shu", 0.12); add(_m(fx, "shibaru"), "impact", 0.24)
        add(_m(fx, "baitai"), "pon", 0.14)
        for nm in ("k1", "k2", "k3", "k4"):
            add(_m(fx, nm), "tick", 0.15)
        add(_m(fx, "kokoku"), "don", 0.22); add(_m(fx, "bunsho"), "shu", 0.16)
    elif k == "hizuke":
        add(s0 + 0.1, "shu", 0.12)
        for nm in ("d1", "d2", "d3", "d4"):
            add(_m(fx, nm), "pon", 0.17)
        add(_m(fx, "saito"), "piko", 0.14); add(_m(fx, "kinshi"), "don", 0.22); add(_m(fx, "nakunaru"), "impact", 0.22); add(_m(fx, "mada"), "pon", 0.16)
    elif k == "shinkoku":
        add(_m(fx, "mise"), "pon", 0.15)
        for nm in ("shashin", "mibun"):
            add(_m(fx, nm), "pon", 0.15)
        add(_m(fx, "goggle"), "piko", 0.16); add(_m(fx, "kigen"), "shu", 0.14)
        add(_m(fx, "koe"), "pon", 0.14); add(_m(fx, "taiten"), "shu", 0.12)
        for nm in ("mimawari", "camera", "kao", "card"):
            add(_m(fx, nm), "tick", 0.15)
    elif k == "nanaten":
        for nm in ("kaito", "ninzu", "mise751"):
            add(_m(fx, nm), "pon", 0.16)
        add(_m(fx, "nana"), "impact", 0.2)
        z = _m(fx, "zero")
        for i in range(6):
            add(z + 0.06 * i if z is not None else None, "tick", 0.1)
    elif k == "ikkatsu":
        add(_m(fx, "ima"), "shu", 0.12); add(_m(fx, "matome"), "don", 0.2); add(_m(fx, "tonari"), "pon", 0.15)
        add(_m(fx, "net"), "piko", 0.15); add(_m(fx, "sumaho"), "impact", 0.2); add(_m(fx, "mada"), "pon", 0.16); add(_m(fx, "keikaku"), "shu", 0.12)
    elif k == "wakaremichi":
        add(_m(fx, "harau"), "shu", 0.13); add(_m(fx, "seisan"), "pon", 0.15); add(_m(fx, "annai"), "piko", 0.13)
        add(_m(fx, "kikin"), "shu", 0.13); add(_m(fx, "riji"), "pon", 0.14); add(_m(fx, "kimeta"), "don", 0.2)
        add(_m(fx, "futsu"), "piko", 0.14); add(_m(fx, "ugokanai"), "pon", 0.17); add(_m(fx, "miotosu"), "tick", 0.13)
    elif k == "hosho100":
        add(_m(fx, "genkin"), "tick", 0.14); add(_m(fx, "kinken"), "tick", 0.14); add(_m(fx, "shohin"), "pon", 0.15); add(_m(fx, "yuso"), "shu", 0.12)
        add(_m(fx, "tama"), "pon", 0.15); add(_m(fx, "medal"), "pon", 0.15); add(_m(fx, "man100"), "impact", 0.22)
        p = _m(fx, "p95")
        for i in range(0, 20, 4):
            add(p + 0.03 * i if p is not None else None, "tick", 0.09)
        add(_m(fx, "tsuzuku"), "piko", 0.14)
    elif k == "kawatta5":
        for i in range(1, 6):
            add(_m(fx, "c%d" % i), "pon", 0.16)
        add(_m(fx, "bunsho"), "piko", 0.13); add(_m(fx, "chigau"), "don", 0.18); add(_m(fx, "yen1000"), "impact", 0.18)
        add(_m(fx, "saigai"), "shu", 0.13); add(_m(fx, "hikitsugi"), "pon", 0.15)
    elif k == "check3":
        for nm in ("k1", "k2", "k3"):
            add(_m(fx, nm), "pon", 0.15)
        for nm in ("search", "zan", "hiki"):
            add(_m(fx, nm), "tick", 0.15)
        add(_m(fx, "n5420"), "impact", 0.18)
    elif k == "keisan":
        g = _m(fx, "dai20", default=s0 + 0.2)
        for i in range(10):
            add(g + 0.08 * i, "tick", 0.11)
        add(_m(fx, "o6000"), "pon", 0.15); add(_m(fx, "n4500"), "pon", 0.17)
        add(_m(fx, "s1500"), "impact", 0.24); add(_m(fx, "toke"), "shu", 0.14)

    bgm = FX[k].get("bgm")
    if bgm:
        mode, mark = bgm.split(":")
        at = _m(fx, mark, default=s0)
        scene["bgm_track"].append({"t": at, "level": 0.0 if mode == "cut" else 0.3, "dur": 0.15 if mode == "cut" else 0.4})
        scene["bgm_track"].append({"t": round(end + 0.2, 3), "level": 1.0, "dur": 0.9})
    scene["fx"].append(fx)


# ---------------------------------------------------------------- 効果音（その場で合成・著作権フリー）
LAB_SE = ("heartbeat", "clap", "alarm", "rumble", "rumble_long", "tick", "flame")


def lab_se(kind, SR):
    rng = np.random.default_rng(7)
    if kind == "heartbeat":   # ドクン：低い2打（ドッ・クン）
        n = int(0.7 * SR); t = np.arange(n) / SR

        def thump(t0, f0, amp):
            tt = np.clip(t - t0, 0, None)
            f = f0 * np.exp(-tt * 9) + 38
            e = np.where(t >= t0, np.clip(tt / 0.006, 0, 1) * np.exp(-tt / 0.11), 0)
            return np.sin(2 * np.pi * np.cumsum(f) / SR) * e * amp
        x = thump(0.0, 95, 1.0) + thump(0.21, 80, 0.75)
        return (np.tanh(x * 1.6) / np.tanh(1.6)).astype(np.float32)
    if kind == "clap":        # 拍手：短いノイズのはじけを、たくさんの人ぶん重ねる
        n = int(2.6 * SR); x = np.zeros(n, np.float32)
        for _ in range(260):
            a = int(rng.uniform(0, 2.2) * SR); m = int(0.025 * SR)
            burst = rng.standard_normal(m) * np.exp(-np.arange(m) / (0.006 * SR))
            x[a:a + m] += burst[: n - a] * rng.uniform(0.3, 1.0)
        b = np.convolve(x, np.ones(6) / 6, mode="same")   # 高すぎる音を少し丸める
        env = np.minimum(1, np.arange(n) / (0.25 * SR)) * np.clip((2.6 * SR - np.arange(n)) / (0.8 * SR), 0, 1)
        return (b * env * 0.18).astype(np.float32)
    if kind == "alarm":       # 警報：高低2音を4回
        n = int(2.0 * SR); t = np.arange(n) / SR
        f = np.where((t * 4).astype(int) % 2 == 0, 960, 720)
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.35
        x *= np.clip((2.0 - t) / 0.3, 0, 1) * np.minimum(1, t / 0.01)
        return x.astype(np.float32)
    if kind in ("rumble", "rumble_long"):   # レバーの振動：低いブーンの断続
        d = 2.0 if kind == "rumble_long" else 1.0
        n = int(d * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 52 * t) + 0.4 * np.sin(2 * np.pi * 104 * t)
        x *= (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 12 * t))) * np.clip((d - t) / 0.25, 0, 1) * np.minimum(1, t / 0.02)
        return (x * 0.6).astype(np.float32)
    if kind == "tick":        # タイマーのカチッ
        n = int(0.06 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.008) * 0.7).astype(np.float32)
    if kind == "flame":       # 炎がボッと立つ：ノイズを低めに
        n = int(1.2 * SR); t = np.arange(n) / SR
        x = rng.standard_normal(n)
        for _ in range(3):
            x = np.convolve(x, np.ones(12) / 12, mode="same")
        x *= np.minimum(1, t / 0.08) * np.exp(-t / 0.5) * 3.0
        return x.astype(np.float32)
    return None


# ---------------------------------------------------------------- 描画の部品
_C = {}


def _env(t, a, b, fin=0.25, fout=0.5):
    return max(0.0, min(ease_out(prog(t, a, fin)), 1 - ease_in_out(prog(t, b, fout))))


def _black(cv, a):
    if a > 0:
        cv.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * min(a, 1)))))


def _title(text, size, color=(255, 255, 255), glow=RED, squeeze=0.74):
    """白い明朝（横を詰めて縦長に見せる）＋にじみ。キャッシュする"""
    key = ("t", text, size, color, glow, squeeze)
    if key not in _C:
        f = ui.serif(size)
        w = int(ui.text_w(text, f)) + 80
        h = int(size * 1.5)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((w / 2, h / 2), text, font=f, fill=color + (255,), anchor="mm")
        im = im.resize((max(1, int(w * squeeze)), h), Image.LANCZOS)
        pad = 60
        t = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
        t.alpha_composite(im, (pad, pad))
        g = Image.new("RGBA", t.size, glow + (0,))
        g.putalpha(t.getchannel("A").filter(ImageFilter.GaussianBlur(16)))
        _C[key] = (t, g.filter(ImageFilter.GaussianBlur(8)))
    return _C[key]


def _put_title(cv, text, size, cy, a, scale=1.0, glow_a=0.6, color=(255, 255, 255), glow=RED):
    if a <= 0:
        return
    t, g = _title(text, size, color, glow)
    for im, al in ((g, glow_a * a), (t, a)):
        if abs(scale - 1) > 1e-3:
            im = im.resize((int(im.width * scale), int(im.height * scale)), Image.BICUBIC)
        paste(cv, im, (W / 2 - im.width / 2, cy - im.height / 2), al)


def _edge(color):
    """画面の縁だけ色づく幕"""
    key = ("e", color)
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.35
        a = np.clip((r - 0.45) / 0.55, 0, 1) ** 1.8
        g = np.zeros((H, W, 4), np.uint8)
        g[..., :3] = color
        g[..., 3] = (a * 210).astype(np.uint8)
        _C[key] = Image.fromarray(g, "RGBA")
    return _C[key]


def _pulse(t, beats, tau=0.22):
    return max((math.exp(-(t - b) / tau) for b in beats if t >= b), default=0.0)


def _flicker(tl):
    """2回瞬いてから点く"""
    return tl >= 0.22 or (0.0 <= tl < 0.05) or (0.10 <= tl < 0.16)


# ---------------------------------------------------------------- 各演出
def _bousou(cv, t, fx):
    end = fx["end"]
    dark = _m(fx, "dark", default=fx["start"] + 1.5)
    tx = _m(fx, "text", default=dark + 1)
    out = 1 - ease_in_out(prog(t, end, 0.6))
    _black(cv, ease_out(prog(t, dark, 0.18)) * out)
    tl = t - tx
    if tl < 0:
        return
    slam = tx + 0.9                          # 「暴走！？」は1拍目の鼓動と同時に
    beats = [slam + 0.85 * i for i in range(3)]
    p = _pulse(t, beats)
    if p > 0.02:
        cv.alpha_composite(fade(_edge(RED), 0.6 * p * out))
    grow = 1.0 + 0.03 * ease_out(prog(tl, 0.22, 3.0))
    if _flicker(tl):
        _put_title(cv, "まさか、", 112, 330, out, grow, 0.35)
    if t >= slam:
        s = (1.0 + 0.28 * (1 - ease_out(prog(t, slam, 0.14)))) * grow * (1 + 0.035 * p)
        _put_title(cv, "暴走！？", 210, 540, out * ease_out(prog(t, slam, 0.06)), s, 0.55 + 0.45 * p)
        if t < slam + 0.12:                  # 叩きつけた瞬間に白く光る
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - prog(t, slam, 0.12))))))
    k = ease_out(prog(tl, 0.25, 0.5)) * out
    if k > 0:
        d = ImageDraw.Draw(cv)
        half = 600 * k
        for y in (238, 668):
            d.rectangle((W / 2 - half, y, W / 2 + half, y + 2), fill=RED + (int(255 * k),))


def _flame_layer(t, boost):
    """青い炎（低解像度で描いて拡大）"""
    w, h = 480, 270
    x = np.arange(w, dtype=np.float32)[None, :]
    y = np.arange(h, dtype=np.float32)[:, None]
    hh = (0.34 + 0.10 * np.sin(x * 0.045 + t * 5.5) + 0.07 * np.sin(x * 0.13 - t * 8.7)
          + 0.04 * np.sin(x * 0.31 + t * 13.1) + 0.18 * boost) * h
    yb = (h - y)
    a = np.clip(1 - yb / np.maximum(hh, 1), 0, 1) ** 1.3
    core = np.clip(1 - yb / np.maximum(hh * 0.45, 1), 0, 1)
    rgb = np.zeros((h, w, 3), np.float32)
    rgb[..., 0] = 30 + 200 * core
    rgb[..., 1] = 110 + 140 * core
    rgb[..., 2] = 255
    im = Image.fromarray(np.dstack([rgb, a * 235]).astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(2.5))
    return im.resize((W, H), Image.BICUBIC)


def _flame(cv, t, fx):
    fire = _m(fx, "fire", default=fx["start"] + 1)
    a = _env(t, fire - 0.1, fx["end"], 0.35, 0.6)
    if a <= 0:
        return
    _black(cv, 0.55 * a)
    p = _pulse(t, fx["marks"].get("beat", []), 0.25)
    paste(cv, _flame_layer(t, p), (0, 0), a * min(1, prog(t, fire - 0.1, 0.5)))
    if p > 0.02:
        cv.alpha_composite(fade(_edge(BLUE), 0.7 * p * a))


def _split(cv, t, c, color, width, shift, hold):
    """斜めの線で画面を切り、左上と右下をずらす"""
    k = 1 - ease_in_out(prog(t, c + hold, 0.35))
    sweep = ease_out(prog(t, c - 0.1, 0.1))
    p0, p1 = (W * 0.78, -40), (W * 0.22, H + 40)
    px, py = p0[0] + (p1[0] - p0[0]) * sweep, p0[1] + (p1[1] - p0[1]) * sweep
    if t >= c:
        dx, dy = shift * k, shift * 0.45 * k
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([(0, 0), p0, p1, (0, H)], fill=255)
        base = cv.copy()
        a = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        a.paste(base, (int(-dx), int(-dy)))
        b = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        b.paste(base, (int(dx), int(dy)))
        b.paste(a, (0, 0), mask)
        cv.paste(b, (0, 0))
        fl = 1 - prog(t, c, 0.3)
        if fl > 0:
            cv.alpha_composite(Image.new("RGBA", (W, H), color + (int(120 * fl),)))
    la = min(1.0, k + 0.0) if t >= c else 1.0
    if sweep > 0 and la > 0:
        line = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(line).line((p0, (px, py)), fill=color + (255,), width=width)
        glow = line.filter(ImageFilter.GaussianBlur(width * 2))
        paste(cv, glow, (0, 0), la)
        paste(cv, line, (0, 0), la)


def _knife(cv, t, fx):
    c = _m(fx, "cut", default=fx["start"] + 1)
    if c - 0.12 <= t < c + 1.0:
        _split(cv, t, c, (255, 255, 255), 6, 16, 0.35)


def _yari(cv, t, fx):
    c = _m(fx, "cut", default=fx["start"] + 1)
    if c - 0.12 <= t < c + 1.6:
        _split(cv, t, c, RED, 12, 26, 0.9)
        p = math.exp(-max(0, t - c) / 0.35) if t >= c else 0
        if p > 0.02:
            cv.alpha_composite(fade(_edge(RED), 0.8 * p))


def _kourin(cv, t, fx):
    tx = _m(fx, "text", default=fx["start"] + 0.5)
    out = 1 - ease_in_out(prog(t, fx["end"], 0.6))
    _black(cv, ease_out(prog(t, tx - 0.15, 0.2)) * out)
    tl = t - tx
    if tl < 0 or not _flicker(tl):
        return
    grow = 1.0 + 0.04 * ease_out(prog(tl, 0.2, 3.0))
    _put_title(cv, "まもなく", 96, 360, out, grow, 0.3, glow=(255, 255, 255))
    _put_title(cv, "降臨", 230, 545, out, grow, 0.5, glow=(255, 255, 255))


def _confetti(t, t0):
    n = 150
    if "conf" not in _C:
        r = np.random.default_rng(3)
        _C["conf"] = dict(x=r.uniform(0, W, n), v=r.uniform(260, 520, n), s=r.uniform(8, 18, n),
                          ph=r.uniform(0, 6.28, n), d=r.uniform(-0.3, 0.6, n),
                          c=[colorsys.hsv_to_rgb(h, 0.55, 1.0) for h in r.uniform(0, 1, n)])
    c = _C["conf"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(n):
        tt = t - t0 - c["d"][i]
        if tt < 0:
            continue
        y = -30 + c["v"][i] * tt
        if y > H + 30:
            continue
        x = c["x"][i] + 40 * math.sin(c["ph"][i] + tt * 3)
        s = c["s"][i]
        w = s * abs(math.cos(c["ph"][i] + tt * 6))
        col = tuple(int(v * 255) for v in c["c"][i]) + (230,)
        d.rectangle((x - w / 2, y - s / 2, x + w / 2, y + s / 2), fill=col)
    return im


def _omedetou(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.05, fx["end"] + 0.6, 0.3, 0.7)
    if a <= 0:
        return
    if "bloom" not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.5)) ** 2 + ((yy - H * 0.35) / (H * 0.6)) ** 2)
        al = np.clip(1 - r, 0, 1) ** 1.5
        b = np.zeros((H, W, 4), np.uint8)
        b[..., 0], b[..., 1], b[..., 2] = 255, 236, 190
        b[..., 3] = (al * 150).astype(np.uint8)
        _C["bloom"] = Image.fromarray(b, "RGBA")
    _black(cv, 0.45 * a)                     # 文字が読めるよう、後ろの資料を少し沈める
    paste(cv, _C["bloom"], (0, 0), a)
    paste(cv, _confetti(t, g), (0, 0), a)
    _put_title(cv, "おめでとう", 150, 330, a * ease_out(prog(t, g, 0.4)), 1.0 + 0.03 * prog(t, g, 3),
               0.55, color=(255, 246, 220), glow=GOLD)


def shake(scene, t):
    """レバー振動：画面ごと震わせる量（px）"""
    dx = dy = 0.0
    for fx in scene.get("fx", []):
        names = {"garo_ken": (("stab", 0.4), ("push", 0.3)), "door": (("go", 0.25),), "shingeki": (("go", 0.6), ("don", 0.6)),
                 "battle": (("strong", 0.35),), "fog": (("go", 0.35),), "nanairo": (("go", 0.3),), "burst": (("go", 0.4),), "kyokugen": (("win", 0.3),)}.get(fx["kind"], ())
        for name, d0 in names:
            s = _m(fx, name)
            s = (s + 0.35) if (s is not None and fx["kind"] == "door") else s
            s = (s + FOG_LOCK) if (s is not None and fx["kind"] == "fog") else s
            s = (s + FOG_LOCK / 3.5) if (s is not None and fx["kind"] == "nanairo") else s
            if s is not None and s <= t < s + d0:
                k = 1 - (t - s) / d0
                dx += 12 * k * math.sin(t * 2 * math.pi * 27); dy += 8 * k * math.sin(t * 2 * math.pi * 33 + 1)
        if fx["kind"] != "lever":
            continue
        for name, d, amp in (("shake", 1.0, 9), ("long", 2.0, 11)):
            for s in fx["marks"].get(name, []):
                if s <= t < s + d:
                    k = (1 - (t - s) / d) ** 0.6
                    dx += amp * k * math.sin(t * 2 * math.pi * 23)
                    dy += amp * 0.6 * k * math.sin(t * 2 * math.pi * 31 + 1.3)
    return dx, dy


def _lever(cv, t, fx):
    for w in fx["marks"].get("wind", []):
        tl = t - w
        if not 0 <= tl < 1.0:
            continue
        a = min(ease_out(prog(tl, 0, 0.15)), 1 - prog(tl, 0.55, 0.45))
        if "streaks" not in _C:
            r = np.random.default_rng(5)
            _C["streaks"] = [(r.uniform(80, H - 220), r.uniform(200, 700), r.uniform(0, 1), r.uniform(2, 5)) for _ in range(34)]
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for y, ln, ph, wd in _C["streaks"]:
            x = W + 200 - ((tl * 2600 + ph * W * 1.5) % (W * 1.6))
            d.line((x, y, x + ln, y), fill=(230, 245, 255, 150), width=int(wd))
        paste(cv, im.filter(ImageFilter.GaussianBlur(1.2)), (0, 0), a)
    for name, d in (("shake", 1.0), ("long", 2.0)):
        for s in fx["marks"].get(name, []):
            if s <= t < s + d:                 # 震えている間、縁がうっすら光る
                cv.alpha_composite(fade(_edge((255, 255, 255)), 0.25 * (1 - (t - s) / d)))


def _border(color_fn, t):
    """縁の光（低解像度で作って拡大）。color_fn(角度0〜1) → RGB"""
    w, h = 320, 180
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy])
    a = np.clip(1 - dist / 14, 0, 1) ** 1.4
    ang = (np.arctan2(yy - h / 2, xx - w / 2) / (2 * np.pi) + 0.5)
    rgb = color_fn(ang, t)
    im = Image.fromarray(np.dstack([rgb, a * 240]).astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(1.5))
    return im.resize((W, H), Image.BICUBIC)


def _rebabu(cv, t, fx):
    cs = fx["marks"].get("c", [])
    if not cs or t < cs[0]:
        return
    a = 1 - ease_in_out(prog(t, fx["end"] + 0.3, 0.6))
    stage = sum(1 for c in cs if t >= c) - 1
    if stage <= 0:
        fn = lambda ang, tt: np.dstack([np.full(ang.shape, 255.0)] * 3)
    elif stage == 1:
        fn = lambda ang, tt: np.dstack([np.full(ang.shape, 235.0), np.full(ang.shape, 40.0), np.full(ang.shape, 48.0)])
    else:
        def fn(ang, tt):
            hue = (ang + tt * 0.6) % 1.0
            i = (hue * 6).astype(int) % 6
            f = hue * 6 - np.floor(hue * 6)
            q, p = 1 - f, f
            r = np.choose(i, [1, q, 0, 0, p, 1]); g = np.choose(i, [p, 1, 1, q, 0, 0]); b = np.choose(i, [0, 0, p, 1, 1, q])
            return np.dstack([r, g, b]) * 255
    pop = math.exp(-(t - cs[min(stage, len(cs) - 1)]) / 0.25)
    paste(cv, _border(fn, t), (0, 0), a * (0.75 + 0.25 * pop))
    if pop > 0.05:
        col = [(255, 255, 255), (235, 40, 48), (255, 255, 255)][min(stage, 2)]
        cv.alpha_composite(fade(_edge(col), 0.35 * pop * a))


def _hex_grid():
    if "hex" not in _C:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        r = 46
        dx, dy = r * 1.5, r * math.sqrt(3)
        for i in range(-1, int(W / dx) + 2):
            for j in range(-1, int(H / dy) + 2):
                cx = i * dx
                cy = j * dy + (dy / 2 if i % 2 else 0)
                pts = [(cx + r * math.cos(math.pi / 3 * k), cy + r * math.sin(math.pi / 3 * k)) for k in range(7)]
                d.line(pts, fill=GOLD + (230,), width=3)
        g = im.filter(ImageFilter.GaussianBlur(5))
        g.alpha_composite(im)
        _C["hex"] = g
    return _C["hex"]


def _honeycomb(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    if t < g:
        return
    a = 1 - ease_in_out(prog(t, fx["end"], 0.5))
    sweep = ease_out(prog(t, g, 0.55))
    mask = Image.new("L", (W, H), 0)
    x = -400 + (W + 800) * sweep
    ImageDraw.Draw(mask).polygon([(0, 0), (x + 300, 0), (x - 300, H), (0, H)], fill=255)
    tint = Image.new("RGBA", (W, H), (40, 24, 0, 110))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(tint)
    layer.alpha_composite(_hex_grid())
    shine = (t - g) * 900 % (W + 600) - 300            # 光の帯が走る
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).polygon([(shine, 0), (shine + 120, 0), (shine - 80, H), (shine - 200, H)], fill=120)
    glow = Image.new("RGBA", (W, H), (255, 240, 200, 0)); glow.putalpha(sh.filter(ImageFilter.GaussianBlur(30)))
    layer.alpha_composite(glow)
    m2 = Image.eval(mask, lambda v: int(v * a * 0.75))
    cv.paste(Image.alpha_composite(cv, layer), (0, 0), m2)


def _emergency(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g, fx["end"], 0.15, 0.5)
    if a <= 0:
        return
    blink = 0.5 + 0.5 * math.cos((t - g) * 2 * math.pi * 2.2)
    cv.alpha_composite(Image.new("RGBA", (W, H), RED + (int(70 * blink * a),)))
    cv.alpha_composite(fade(_edge(RED), (0.5 + 0.4 * blink) * a))
    if "band" not in _C:
        bh = 64
        band = Image.new("RGBA", (W * 2, bh), (20, 0, 0, 235))
        d = ImageDraw.Draw(band)
        for x in range(-bh, W * 2, 44):
            d.polygon([(x, bh), (x + 22, bh), (x + 22 + bh, 0), (x + bh, 0)], fill=RED + (255,))
        f = ui.font("black", 40)
        lab = Image.new("RGBA", (W * 2, bh), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lab)
        for x in range(0, W * 2, 520):
            ld.rectangle((x + 40, 8, x + 420, bh - 8), fill=(20, 0, 0, 255))
            ld.text((x + 230, bh / 2), "EMERGENCY", font=f, fill=(255, 235, 235, 255), anchor="mm")
        band.alpha_composite(lab)
        _C["band"] = band
    band = _C["band"]
    off = int((t - g) * 160) % 520
    for y, sgn in ((0, 1), (H - band.height, -1)):
        x = -off if sgn > 0 else off - 520
        paste(cv, band, (x, y), a * ease_out(prog(t, g, 0.2)))


def _spiral_img():
    if "spi" not in _C:
        s = 1500
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for arm in range(6):
            pts = []
            for k in range(0, 900):
                th = k * 0.02 + arm * math.pi / 3
                r = 6 + k * 0.85
                pts.append((s / 2 + r * math.cos(th), s / 2 + r * math.sin(th)))
            d.line(pts, fill=(170, 90, 255, 200), width=10)
        _C["spi"] = im.filter(ImageFilter.GaussianBlur(3))
    return _C["spi"]


def _spiral(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g, fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.55 * a)
    sp = _spiral_img().rotate(-(t - g) * 160, resample=Image.BICUBIC)
    paste(cv, sp, (W / 2 - sp.width / 2, H * 0.42 - sp.height / 2), 0.55 * a)
    left = max(0.0, fx["end"] - 0.3 - t)
    txt = f"{left:05.2f}"
    f = ui.font("black", 120)
    im = Image.new("RGBA", (560, 170), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((280, 85), txt, font=f, fill=(255, 255, 255, 255), anchor="mm")
    gl = Image.new("RGBA", im.size, (200, 120, 255, 0)); gl.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(10)))
    paste(cv, gl, (W / 2 - 280, 300), a)
    paste(cv, im, (W / 2 - 280, 300), a)


def _beat(cv, t, fx):
    b = _m(fx, "beat", default=fx["start"] + 1)
    a = _env(t, b - 0.25, fx["end"], 0.25, 0.5)
    if a <= 0:
        return
    _black(cv, 0.5 * a)
    p = _pulse(t, [b, b + 0.85], 0.25)
    if p > 0.02:
        cv.alpha_composite(fade(_edge(RED), 0.85 * p * a))


# ---------------------------------------------------------------- 牙狼の演出（オリジナルの絵）
GOLDC = (255, 205, 70)


def _sword():
    """牙狼剣のイメージ（オリジナル）：金の鍔と柄、銀の刀身。切っ先が下"""
    if "sword" not in _C:
        w, h = 200, 700
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        cx = w / 2
        d.ellipse((cx - 22, 6, cx + 22, 50), fill=GOLDC + (255,), outline=(120, 80, 10, 255), width=3)        # 柄頭
        d.rectangle((cx - 15, 46, cx + 15, 150), fill=(40, 30, 20, 255))                                      # 柄
        for y in range(54, 150, 14):
            d.line((cx - 15, y, cx + 15, y + 8), fill=(120, 90, 40, 255), width=3)
        d.polygon([(cx - 92, 150), (cx + 92, 150), (cx + 70, 180), (cx - 70, 180)], fill=GOLDC + (255,), outline=(120, 80, 10, 255))  # 鍔
        d.polygon([(cx - 26, 180), (cx + 26, 180), (cx + 22, h - 70), (cx, h - 8), (cx - 22, h - 70)], fill=(215, 222, 232, 255))    # 刀身
        d.polygon([(cx - 4, 190), (cx + 4, 190), (cx + 3, h - 80), (cx, h - 40), (cx - 3, h - 80)], fill=(255, 255, 255, 255))         # 樋の光
        d.line((cx - 26, 180, cx - 22, h - 70), fill=(140, 150, 165, 255), width=2)
        g = Image.new("RGBA", (w, h), (255, 230, 150, 0)); g.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(14)))
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.alpha_composite(g); out.alpha_composite(im)
        _C["sword"] = out
    return _C["sword"]


def _rays(cv, cx, cy, k, color=GOLDC, n=26, r0=60, r1=900):
    if k <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        a = i / n * 2 * math.pi
        w = 0.035
        d.polygon([(cx + r0 * math.cos(a - w), cy + r0 * math.sin(a - w)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                   (cx + r0 * math.cos(a + w), cy + r0 * math.sin(a + w))], fill=color + (int(150 * k),))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))


def _garo_ken(cv, t, fx):
    st = _m(fx, "stab", default=fx["start"] + 0.5)
    if t < st - 0.25:
        return
    out = 1 - ease_in_out(prog(t, fx["end"], 0.45))
    _black(cv, 0.4 * min(1, prog(t, st - 0.25, 0.25)) * out)
    sw = _sword()
    tip_y = 650
    fall = ease_in_out(prog(t, st - 0.22, 0.22)) ** 2
    y0, y1 = -sw.height - 40, tip_y - sw.height          # 画面の上から、切っ先が tip_y に刺さるまで
    y = y0 + (y1 - y0) * fall
    push = _m(fx, "push")
    if push and t >= push:
        y += 34 * ease_out(prog(t, push, 0.15))
    if t >= st:
        _rays(cv, W / 2, tip_y - 20, math.exp(-(t - st) / 0.35) * out)
        fl = 1 - prog(t, st, 0.16)
        if fl > 0:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 250, 230, int(150 * fl))))
        # 刺さった所の割れ目
        d = ImageDraw.Draw(cv)
        for i in range(7):
            a = math.pi * (0.1 + 0.8 * i / 6)
            d.line((W / 2, tip_y, W / 2 + 120 * math.cos(a) * (1 if i % 2 else -1), tip_y + 26 * math.sin(a)), fill=(255, 220, 140, int(200 * out)), width=3)
    paste(cv, sw, (W / 2 - sw.width / 2, y), out)
    if push and t >= push:
        p = math.exp(-(t - push) / 0.4)
        cv.alpha_composite(fade(_edge(GOLDC), 0.7 * p * out))
        _rays(cv, W / 2, 360, p * out, (255, 240, 180), 32, 40, 1000)


def _emblem():
    """金の紋章の枠（オリジナル。顔は描かない）：6つの部品"""
    if "emb" not in _C:
        parts = []
        cx, cy, R = 300, 300, 230
        for k in range(6):
            im = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            a0, a1 = math.pi / 3 * k - math.pi / 2, math.pi / 3 * (k + 1) - math.pi / 2
            pts = [(cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1)),
                   (cx + (R - 46) * math.cos(a1), cy + (R - 46) * math.sin(a1)), (cx + (R - 46) * math.cos(a0), cy + (R - 46) * math.sin(a0))]
            d.polygon(pts, fill=GOLDC + (255,), outline=(130, 80, 10, 255))
            am = (a0 + a1) / 2                                              # 外に伸びる飾り
            d.polygon([(cx + R * math.cos(am - 0.12), cy + R * math.sin(am - 0.12)), (cx + (R + 70) * math.cos(am), cy + (R + 70) * math.sin(am)),
                       (cx + R * math.cos(am + 0.12), cy + R * math.sin(am + 0.12))], fill=(255, 225, 120, 255), outline=(130, 80, 10, 255))
            parts.append((im, am))
        _C["emb"] = parts
    return _C["emb"]


def _fog(cv, t, fx):
    g = _m(fx, "go", default=fx["start"] + 0.3)
    if t < g - 0.05:
        return
    out = 1 - ease_in_out(prog(t, fx["end"], 0.5))
    _black(cv, 0.5 * min(1, prog(t, g - 0.05, 0.2)) * out)
    layer = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    inner = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); ImageDraw.Draw(inner).regular_polygon((300, 300, 184), 6, rotation=0, fill=(30, 20, 5, 170))
    layer.alpha_composite(inner)
    for i, (im, am) in enumerate(_emblem()):
        k = ease_out(prog(t, g + 0.06 * i, 0.4))
        dx, dy = (1 - k) * 420 * math.cos(am), (1 - k) * 420 * math.sin(am)
        tmp = Image.new("RGBA", (600, 600), (0, 0, 0, 0)); tmp.paste(im, (int(dx), int(dy)), im)
        layer.alpha_composite(ui.fade(tmp, k))
    done = g + 0.75
    p = _pulse(t, [done] + fx["marks"].get("pulse", []), 0.35)
    glow = Image.new("RGBA", layer.size, GOLDC + (0,)); glow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(18)))
    paste(cv, glow, (W / 2 - 300, 330 - 300), (0.5 + 0.5 * p) * out)
    paste(cv, layer, (W / 2 - 300, 330 - 300), out)
    if t >= done:
        _rays(cv, W / 2, 330, p * out, GOLDC, 24, 230, 900)


def _konjiki(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    if t < g:
        return
    a = 1 - ease_in_out(prog(t, fx["end"] + 0.4, 0.6))
    k = ease_out(prog(t, g, 0.55))
    if "gold" not in _C:
        yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = 255, (190 + 50 * (1 - yy)).astype(np.uint8), (40 + 80 * (1 - yy)).astype(np.uint8)
        arr[..., 3] = (110 + 60 * yy).astype(np.uint8)
        _C["gold"] = Image.fromarray(arr, "RGBA")
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((0, H - H * k, W, H), fill=int(255 * a))
    cv.paste(Image.alpha_composite(cv, _C["gold"]), (0, 0), m.filter(ImageFilter.GaussianBlur(30)))
    rng = np.random.default_rng(21)
    d = ImageDraw.Draw(cv)
    for i in range(70):                                   # 舞い上がる金の光
        x0 = rng.uniform(0, W); sp = rng.uniform(120, 320); ph = rng.uniform(0, 3)
        tt = (t - g + ph) % 3.0
        y = H + 20 - sp * tt
        if y < -20:
            continue
        r = rng.uniform(2, 5)
        d.ellipse((x0 - r, y - r, x0 + r, y + r), fill=(255, 245, 190, int(220 * a * k)))
    cv.alpha_composite(fade(_edge(GOLDC), 0.5 * a * k))


def _bolt(seed, x0, y0, x1, y1):
    rng = np.random.default_rng(seed); pts = [(x0, y0)]
    n = 9
    for i in range(1, n):
        f = i / n
        pts.append((x0 + (x1 - x0) * f + rng.uniform(-60, 60), y0 + (y1 - y0) * f + rng.uniform(-10, 10)))
    pts.append((x1, y1))
    return pts


def _inazuma(cv, t, fx):
    strikes = fx["marks"].get("strike", [])[:2]
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    hx = [540, 610, 680, 750]; hy = 818                   # 保留の玉（4つ）
    d = ImageDraw.Draw(cv)
    d.rounded_rectangle((500, hy - 34, 790, hy + 34), 34, fill=(0, 0, 0, int(150 * a)))
    hit = any(t >= s for s in strikes)
    for i, x in enumerate(hx):
        col = (220, 30, 40) if (hit and i == 3) else (90, 150, 255)
        d.ellipse((x - 22, hy - 22, x + 22, hy + 22), fill=col + (int(255 * a),), outline=(255, 255, 255, int(200 * a)), width=3)
    for k, s in enumerate(strikes):
        tl = t - s
        if not 0 <= tl < 0.45:
            continue
        v = 1 - prog(tl, 0.1, 0.35)
        pts = _bolt(5 + k, 640 + (k * 80 - 40), -20, hx[3], hy - 22)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.line(pts, fill=(255, 40, 40, 255), width=16, joint="curve"); ld.line(pts, fill=(255, 235, 235, 255), width=5, joint="curve")
        g = lay.filter(ImageFilter.GaussianBlur(10))
        paste(cv, g, (0, 0), v); paste(cv, lay, (0, 0), v)
        if tl < 0.12:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 60, 60, int(110 * (1 - tl / 0.12)))))
        cv.alpha_composite(fade(_edge((255, 30, 30)), 0.7 * v))


def _door(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    if t < g:
        return
    close = ease_in_out(prog(t, g, 0.35))
    opn = ease_in_out(prog(t, fx["end"] - 0.7, 0.6))
    k = close * (1 - opn)
    if k <= 0:
        return
    if "doorL" not in _C:
        dw = W // 2
        L = Image.new("RGBA", (dw, H), (18, 16, 22, 255)); d = ImageDraw.Draw(L)
        for y in range(40, H, 120):
            d.rectangle((30, y, dw - 30, y + 80), outline=(70, 64, 80, 255), width=3)
        d.rectangle((dw - 14, 0, dw, H), fill=GOLDC + (255,))
        d.line((dw - 20, 0, dw - 20, H), fill=(120, 80, 10, 255), width=3)
        _C["doorL"] = L; _C["doorR"] = L.transpose(Image.FLIP_LEFT_RIGHT)
    L, R = _C["doorL"], _C["doorR"]
    cv.alpha_composite(L, (int(-L.width + L.width * k), 0))
    cv.alpha_composite(R, (int(W - R.width * k), 0))
    shut = g + 0.35
    if t >= shut and opn <= 0:
        p = math.exp(-(t - shut) / 0.3)
        d = ImageDraw.Draw(cv)
        d.rectangle((W / 2 - 3, 0, W / 2 + 3, H), fill=(255, 245, 200, int(255 * min(1, 0.4 + p))))
        cv.alpha_composite(fade(_edge(GOLDC), 0.6 * p))
        glow = ease_out(prog(t, shut + 0.6, 0.5))
        if glow > 0:                                       # 最終ジャッジ：合わせ目から光が漏れる
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rectangle((W / 2 - 40 * glow, 0, W / 2 + 40 * glow, H), fill=(255, 235, 160, int(200 * glow)))
            cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(24)))


# ---------------------------------------------------------------- 牙狼回 v2：台ごとの演出（オリジナルの絵。実機の画面・顔・ロゴは描かない）
def _txt(text, size, color=(255, 255, 255), glow=GOLDC, weight="black"):
    """太字＋にじみ（キャッシュ）"""
    key = ("x", text, size, color, glow, weight)
    if key not in _C:
        f = ui.font(weight, size)
        w = int(ui.text_w(text, f)) + 120; h = int(size * 1.6)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((w / 2, h / 2), text, font=f, fill=color + (255,), anchor="mm",
                                stroke_width=max(2, size // 22), stroke_fill=(40, 24, 0, 255))
        g = Image.new("RGBA", (w, h), glow + (0,)); g.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(max(6, size // 9))))
        _C[key] = (im, g)
    return _C[key]


def _put(cv, text, size, cx, cy, a, scale=1.0, color=(255, 255, 255), glow=GOLDC, glow_a=0.7, weight="black"):
    if a <= 0:
        return
    im, g = _txt(text, size, color, glow, weight)
    for x, al in ((g, glow_a * a), (im, a)):
        if abs(scale - 1) > 1e-3:
            x = x.resize((max(1, int(x.width * scale)), max(1, int(x.height * scale))), Image.BICUBIC)
        paste(cv, x, (cx - x.width / 2, cy - x.height / 2), al)


def _flash(cv, t, s, dur=0.14, color=(255, 250, 230), amt=140):
    if s is not None and s <= t < s + dur:
        cv.alpha_composite(Image.new("RGBA", (W, H), color + (int(amt * (1 - (t - s) / dur)),)))


def _bar(cv, x, y, w, h, frac, color, a, label=None, val=None):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(10, 8, 6, int(200 * a)), outline=GOLDC + (int(220 * a),), width=3)
    if frac > 0.002:
        d.rounded_rectangle((x + 5, y + 5, x + 5 + (w - 10) * min(frac, 1), y + h - 5), (h - 10) // 2, fill=color + (int(255 * a),))
    cv.alpha_composite(lay)
    if label:
        _put(cv, label, 40, x - 120, y + h / 2, a, weight="bold", glow_a=0.4)
    if val:
        _put(cv, val, 54, x + w + 120, y + h / 2, a)


def _hane(cv, t, fx):
    """初代：羽根が開いて玉を拾い、Vへ → 魔戒チャンスのメーター 50%→82%"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.45 * a)
    opens = fx["marks"].get("open", [])
    cx, cy = W / 2, 330
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 260, cy - 190, cx + 260, cy + 190), 30, fill=(20, 16, 10, int(210 * a)), outline=GOLDC + (int(255 * a),), width=4)
    ang = 0.0
    for o in opens:                                       # 開く→閉じるを2回ずつ
        if o <= t < o + 1.2:
            ang = max(ang, abs(math.sin((t - o) / 1.2 * 2 * math.pi * 2)))
    for side in (-1, 1):                                  # 羽根（付け根を軸に回る板）
        px, py = cx + side * 46, cy - 10
        phi = math.radians(8 + 58 * ang)                  # 閉じ＝ほぼ真上、開き＝外へ倒れる
        L = 120
        tip = (px + side * L * math.sin(phi), py - L * math.cos(phi))
        nx, ny = math.cos(phi) * 14, side * math.sin(phi) * 14      # 板の太さ
        d.polygon([(px - nx, py - ny), (px + nx, py + ny), (tip[0] + nx * 0.5, tip[1] + ny * 0.5), (tip[0] - nx * 0.5, tip[1] - ny * 0.5)],
                  fill=GOLDC + (int(255 * a),), outline=(120, 80, 10, int(255 * a)))
        d.ellipse((px - 12, py - 12, px + 12, py + 12), fill=(140, 90, 20, int(255 * a)))
    d.polygon([(cx - 40, cy + 120), (cx + 40, cy + 120), (cx, cy + 165)], fill=(255, 230, 120, int(255 * a)))   # V入賞口
    v = _m(fx, "v")
    if v is not None and v <= t < v + 0.9:                # 玉がVに落ちる
        k = ease_in_out(prog(t, v, 0.7))
        by = cy - 150 + 270 * k
        d.ellipse((cx - 16, by - 16, cx + 16, by + 16), fill=(235, 238, 245, int(255 * a)), outline=(120, 120, 130, int(255 * a)), width=2)
    cv.alpha_composite(lay)
    _put(cv, "V", 44, cx, cy + 135, a, color=(40, 20, 0), glow=(255, 240, 180))
    if v is not None:
        _flash(cv, t, v + 0.7, 0.2, (255, 235, 150), 90)
    p50, p82 = _m(fx, "p50"), _m(fx, "p82")
    if p50 is not None and t >= p50 - 0.1:
        f = 0.5 * ease_out(prog(t, p50, 0.5))
        if p82 is not None and t >= p82:
            f = 0.5 + 0.32 * ease_out(prog(t, p82, 0.7))
        lab = "継続" if (p82 is not None and t >= p82) else "突入"
        val = f"{round(f * 100)}%"
        _bar(cv, cx - 380, 600, 760, 56, f, (255, 190, 50), a * ease_out(prog(t, p50 - 0.1, 0.3)), lab, val)


def _battle(cv, t, fx):
    """閃騎鋼：1stバトル。弱攻撃82%・強攻撃13%のゲージ"""
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.45 * a)
    _put(cv, "1st BATTLE", 96, W / 2, 230, a * ease_out(prog(t, g, 0.3)), 1 + 0.25 * (1 - ease_out(prog(t, g, 0.18))), glow=(255, 120, 40))
    _flash(cv, t, g, 0.12)
    wk, st = _m(fx, "weak"), _m(fx, "strong")
    if wk is not None and t >= wk - 0.05:
        _bar(cv, W / 2 - 330, 380, 660, 64, 0.82 * ease_out(prog(t, wk, 0.6)), (90, 210, 255), a, "弱", "82%")
    if st is not None and t >= st - 0.05:
        _bar(cv, W / 2 - 330, 500, 660, 64, 0.13 * ease_out(prog(t, st, 0.3)), (230, 40, 40), a, "強", "13%")
        _flash(cv, t, st, 0.18, (255, 60, 50), 120)
        if t < st + 0.6:
            cv.alpha_composite(fade(_edge((255, 30, 30)), 0.7 * (1 - prog(t, st, 0.6)) * a))


def _shingeki(cv, t, fx):
    """FINAL：震撃。左下から衝撃の輪が広がり、画面が揺れる"""
    hits = (fx["marks"].get("go", []) + fx["marks"].get("don", []))[:3]
    a = _env(t, fx["start"], fx["end"], 0.2, 0.4)
    if a <= 0 or not hits:
        return
    for s in hits:
        tl = t - s
        if not 0 <= tl < 1.1:
            continue
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for i in range(3):
            r = 120 + 1900 * ease_out(prog(tl, 0.08 * i, 0.9))
            al = int(220 * (1 - prog(tl, 0.08 * i, 1.0)) * a)
            ld.ellipse((60 - r, H - 60 - r, 60 + r, H - 60 + r), outline=(255, 200, 90, al), width=int(22 - 5 * i))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
        if tl < 0.1:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 200, int(120 * (1 - tl / 0.1)))))
        cv.alpha_composite(fade(_edge(GOLDC), 0.6 * (1 - prog(tl, 0, 1.0)) * a))
    g = hits[0]
    if t >= g:
        _put(cv, "震撃", 150, W / 2, 330, a * (1 - prog(t, g + 1.6, 0.5)), 1 + 0.3 * (1 - ease_out(prog(t, g, 0.15))), glow=(255, 120, 30))


def _emblem_color(color):
    key = ("embc", color)
    if key not in _C:
        lay = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
        for im, _ in _emblem():
            lay.alpha_composite(im)
        c = Image.new("RGBA", lay.size, color + (0,)); c.putalpha(lay.getchannel("A"))
        _C[key] = (lay, c)
    return _C[key]


def _nanairo(cv, t, fx):
    """魔戒ノ花：顔の枠が一瞬で組み上がり、7色に光る"""
    g = _m(fx, "go", default=fx["start"] + 0.3)
    if t < g - 0.05:
        return
    out = 1 - ease_in_out(prog(t, fx["end"], 0.5))
    _black(cv, 0.5 * min(1, prog(t, g - 0.05, 0.15)) * out)
    lay = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    ImageDraw.Draw(lay).regular_polygon((300, 300, 184), 6, fill=(30, 20, 5, 170))
    for i, (im, am) in enumerate(_emblem()):              # 最速：全部が0.15秒で集まる
        k = ease_out(prog(t, g + 0.02 * i, 0.15))
        tmp = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
        tmp.paste(im, (int((1 - k) * 380 * math.cos(am)), int((1 - k) * 380 * math.sin(am))), im)
        lay.alpha_composite(ui.fade(tmp, k))
    done = g + 0.25
    _flash(cv, t, done, 0.12)
    c0 = _m(fx, "color")
    glow_col = GOLDC
    if c0 is not None and t >= c0:
        h = ((t - c0) * 0.9) % 1.0
        glow_col = tuple(int(255 * v) for v in colorsys.hsv_to_rgb(h, 0.75, 1.0))
        q = int(h * 12) / 12                                # 色を少しずつ（キャッシュ用に12段）
        _, col = _emblem_color(tuple(int(255 * v) for v in colorsys.hsv_to_rgb(q, 0.55, 1.0)))
        lay.alpha_composite(ui.fade(col, 0.55))
    glow = Image.new("RGBA", lay.size, glow_col + (0,)); glow.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(20)))
    paste(cv, glow, (W / 2 - 300, 30), 0.9 * out)
    paste(cv, lay, (W / 2 - 300, 30), out)
    if t >= done:
        _rays(cv, W / 2, 330, (0.35 + 0.35 * math.sin(t * 6) ** 2) * out, glow_col, 28, 230, 900)


def _yami(cv, t, fx):
    """闇を照らす者：暗い画面に光が差して、台が浮かび上がる"""
    s = fx["start"]
    li, bk = _m(fx, "light", default=s + 1.5), _m(fx, "back")
    end = bk + 0.6 if bk is not None else fx["end"]
    if t > end + 0.8:
        return
    dark = min(1, prog(t, s - 0.15, 0.25)) * (1 - ease_in_out(prog(t, end, 0.8)))
    if dark <= 0:
        return
    r = 0 if t < li else 40 + 900 * ease_out(prog(t, li, 1.4))
    key = ("yami", int(r // 20))
    if key not in _C:
        lw, lh = 480, 270; sc = W / lw
        yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
        cx, cy = 520 / sc, 500 / sc                       # 台の写真のあたり
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) * sc
        rr = (r // 20) * 20
        al = np.clip((dist - rr) / 260 + 0.0, 0, 1) if rr > 0 else np.ones_like(dist)
        arr = np.zeros((lh, lw, 4), np.uint8); arr[..., 3] = (al * 245).astype(np.uint8)
        _C[key] = Image.fromarray(arr, "RGBA").resize((W, H), Image.BICUBIC)
    paste(cv, _C[key], (0, 0), dark)
    if t >= li:
        k = math.exp(-(t - li) / 0.8) * dark
        _rays(cv, 520, 500, 0.6 * k, (255, 240, 190), 20, 60, 700)


def _tokei(cv, t, fx):
    """冴島鋼牙XX：変動が長い。針がのろのろ回る時計"""
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    cx, cy, R = W / 2, 320, 170
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - R - 10, cy - R - 10, cx + R + 10, cy + R + 10), fill=(10, 10, 14, int(200 * a)))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(245, 240, 225, int(240 * a)), outline=GOLDC + (int(255 * a),), width=8)
    for i in range(12):
        an = i / 12 * 2 * math.pi
        r0 = R - (28 if i % 3 == 0 else 16)
        d.line((cx + r0 * math.sin(an), cy - r0 * math.cos(an), cx + (R - 6) * math.sin(an), cy - (R - 6) * math.cos(an)),
               fill=(40, 30, 20, int(255 * a)), width=6 if i % 3 == 0 else 3)
    el = max(0.0, t - g)
    step = math.floor(el / 1.0)                          # 1秒に1目盛り、カクッと進む
    frac = ease_out(min(1, (el - step) / 0.12))
    an = (step + frac) / 60 * 2 * math.pi
    d.line((cx, cy, cx + (R - 30) * math.sin(an), cy - (R - 30) * math.cos(an)), fill=(200, 30, 30, int(255 * a)), width=7)
    d.line((cx, cy, cx + (R - 80) * math.sin(an / 12), cy - (R - 80) * math.cos(an / 12)), fill=(30, 30, 30, int(255 * a)), width=10)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=GOLDC + (int(255 * a),))
    cv.alpha_composite(lay)
    dots = "・" * (1 + int(el * 1.5) % 3)
    _put(cv, "変動中" + dots, 52, cx, cy + R + 60, a, weight="bold", glow_a=0.3)


def _byousoku(cv, t, fx):
    """真・牙狼：秒速。集中線と、高速で回る数字"""
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.15, 0.5)
    if a <= 0:
        return
    rng = np.random.default_rng(int(t * 30))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i in range(70):                                   # 集中線（毎フレーム少しずつ変える）
        an = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(330, 520); w = rng.uniform(0.004, 0.012)
        ld.polygon([(W / 2 + r0 * math.cos(an - w), 420 + r0 * math.sin(an - w)), (W / 2 + 1400 * math.cos(an), 420 + 1400 * math.sin(an)),
                    (W / 2 + r0 * math.cos(an + w), 420 + r0 * math.sin(an + w))], fill=(255, 255, 255, 190))
    paste(cv, lay, (0, 0), a)
    k = _m(fx, "kore")
    stop = k if k is not None else fx["end"] - 0.6
    for i in range(3):
        x = W / 2 + (i - 1) * 190
        box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(box).rounded_rectangle((x - 80, 250, x + 80, 450), 18, fill=(15, 12, 8, int(225 * a)), outline=GOLDC + (int(255 * a),), width=4)
        cv.alpha_composite(box)
        st = stop + 0.12 * i
        if t < st:
            n = int(t * 40 + i * 3) % 10
            for dy, al in ((-40, 0.25), (0, 0.85), (40, 0.25)):     # 縦にぶれた数字（高速回転）
                _put(cv, str((n + (dy > 0) - (dy < 0)) % 10), 140, x, 350 + dy, a * al, 1.0, glow_a=0.15)
        else:
            _put(cv, "7", 150, x, 350, a, 1 + 0.25 * (1 - ease_out(prog(t, st, 0.15))), color=(255, 230, 120))
    _flash(cv, t, stop + 0.24, 0.15)
    _put(cv, "秒速", 92, W / 2, 560, a * ease_out(prog(t, g, 0.25)), 1 + 0.2 * (1 - ease_out(prog(t, g, 0.2))), glow=(255, 150, 40))


def _kasane(cv, t, fx):
    """月虹ノ旅人：今回の 50%・81% と、初代の 50%・82% が並んで重なる"""
    nw, old = _m(fx, "now", default=fx["start"]), _m(fx, "old")
    a = _env(t, nw - 0.1, fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.4 * a)
    meet = (old + 1.2) if old is not None else None
    m = ease_in_out(prog(t, meet, 0.5)) if meet is not None else 0

    def panel(x, year, spec, al, col):
        box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(box).rounded_rectangle((x - 250, 250, x + 250, 520), 24, fill=(12, 10, 6, int(220 * al)), outline=col + (int(255 * al),), width=5)
        cv.alpha_composite(box)
        _put(cv, year, 54, x, 310, al, weight="bold", glow_a=0.3)
        _put(cv, spec, 74, x, 430, al, color=(255, 236, 170))
    xr = W / 2 + 290 * (1 - m); xl = W / 2 - 290 * (1 - m)
    panel(xr, "2021 月虹ノ旅人", "50%・81%", a * ease_out(prog(t, nw, 0.3)) * (1 - m), (120, 200, 255))
    if old is not None and t >= old - 0.05:
        panel(xl, "2008 初代", "50%・82%", a * ease_out(prog(t, old, 0.3)), GOLDC)
    if meet is not None and t >= meet + 0.5:
        _flash(cv, t, meet + 0.5, 0.16)
        p = math.exp(-(t - meet - 0.5) / 0.6)
        _rays(cv, W / 2, 385, p * a, GOLDC, 26, 260, 900)
        _put(cv, "ほぼ同じ", 70, W / 2, 600, a * ease_out(prog(t, meet + 0.5, 0.25)), glow=(255, 150, 40))


def _vlight(cv, t, fx):
    """牙狼11：枠を光の線がなぞる"""
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g, fx["end"] + 0.4, 0.05, 0.6)
    if a <= 0:
        return
    k = ease_in_out(prog(t, g, 1.1))
    per = 2 * (W + H)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)

    def pt(s):                                             # 上の中央から時計回り
        s = (s + W / 2) % per
        if s < W: return (s, 8)
        s -= W
        if s < H: return (W - 8, s)
        s -= H
        if s < W: return (W - s, H - 8)
        return (8, H - (s - W))
    for side in (1, -1):                                   # 左右に分かれて走り、下で出会う
        pts = [pt(side * per / 2 * k * i / 40) for i in range(41)]
        ld.line(pts, fill=(255, 245, 210, 255), width=10, joint="curve")
        hx, hy = pts[-1]
        ld.ellipse((hx - 22, hy - 22, hx + 22, hy + 22), fill=(255, 255, 255, 255))
    g2 = lay.filter(ImageFilter.GaussianBlur(14))
    tint = Image.new("RGBA", (W, H), GOLDC + (0,)); tint.putalpha(g2.getchannel("A"))
    paste(cv, tint, (0, 0), a); paste(cv, lay, (0, 0), a)
    if k >= 1:
        cv.alpha_composite(fade(_edge(GOLDC), 0.5 * a * math.exp(-(t - g - 1.1) / 0.8)))


def _count3000(cv, t, fx):
    """3000LT：0→3000のカウントアップ"""
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.2, 0.5)
    if a <= 0:
        return
    _black(cv, 0.4 * a)
    k = ease_out(prog(t, g, 1.3))
    n = int(round(3000 * k / 10) * 10)
    done = g + 1.3
    s = 1 + 0.2 * math.exp(-(t - done) / 0.2) if t >= done else 1.0
    _put(cv, f"{n:,}", 210, W / 2, 360, a, s, color=(255, 236, 160))
    _put(cv, "個", 90, W / 2 + 390, 400, a * k, color=(255, 236, 160))
    if t >= done:
        _flash(cv, t, done, 0.14)
        _rays(cv, W / 2, 360, math.exp(-(t - done) / 0.6) * a, GOLDC, 30, 200, 1000)
        cv.alpha_composite(fade(_edge(GOLDC), 0.6 * math.exp(-(t - done) / 0.8) * a))


def _kyokugen(cv, t, fx):
    """牙狼12：極限7500バトル。1500と7500がせめぎ合って7500で止まる"""
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.25, 0.5)
    if a <= 0:
        return
    _black(cv, 0.5 * a)
    win, lose = _m(fx, "win"), _m(fx, "lose")
    stop = win if win is not None else g + 2.0
    _put(cv, "極限バトル", 84, W / 2, 200, a * ease_out(prog(t, g, 0.25)), glow=(255, 80, 40))
    if t < stop:
        sel = int((t - g) * (10 - 6 * prog(t, g, stop - g))) % 2     # だんだん遅くなる
    else:
        sel = 1
    for i, (txt, x) in enumerate((("1500", W / 2 - 300), ("7500", W / 2 + 300))):
        on = (sel == i)
        col = (255, 236, 160) if on else (150, 140, 120)
        sc = 1.0 + (0.12 if on else 0)
        if t >= stop and i == 1:
            sc = 1.25 + 0.2 * math.exp(-(t - stop) / 0.2)
        al = a * (1.0 if on or t < stop else 0.35)
        _put(cv, txt, 150, x, 400, al, sc, color=col, glow=(255, 160, 40) if on else (60, 60, 60), glow_a=0.8 if on else 0.2)
    _put(cv, "VS", 70, W / 2, 400, a * (1 if t < stop else 0.3), glow=(255, 60, 40))
    if t >= stop:
        _flash(cv, t, stop, 0.15)
        _rays(cv, W / 2 + 300, 400, math.exp(-(t - stop) / 0.6) * a, GOLDC, 26, 180, 900)
    if lose is not None and t >= lose:
        _put(cv, "勝てば7500 ／ 負けても1500　約50%", 52, W / 2, 600, a * ease_out(prog(t, lose, 0.3)), weight="bold", glow_a=0.3)


def _burst(cv, t, fx):
    """魔戒BURST：画面が中心から弾ける"""
    g = _m(fx, "go", default=fx["start"])
    if t < g - 0.3:
        return
    a = _env(t, g - 0.3, fx["end"], 0.3, 0.5)
    tl = t - g
    if tl < 0:                                             # 弾ける直前に光が集まる
        k = ease_in_out(prog(tl, -0.3, 0.3))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r = 160 * (1 - k) + 10
        ImageDraw.Draw(lay).ellipse((W / 2 - r, 380 - r, W / 2 + r, 380 + r), outline=(255, 240, 200, int(220 * k)), width=6)
        cv.alpha_composite(lay)
        return
    _flash(cv, t, g, 0.18, (255, 255, 255), 200)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    rng = np.random.default_rng(11)
    for i in range(48):                                    # 破片
        an = rng.uniform(0, 2 * math.pi); sp = rng.uniform(600, 1600); sz = rng.uniform(10, 34)
        r = sp * ease_out(min(1, tl / 1.2))
        x, y = W / 2 + r * math.cos(an), 380 + r * math.sin(an)
        col = (255, 60, 50) if i % 3 == 0 else GOLDC
        al = int(255 * a * (1 - prog(tl, 0.6, 0.8)))
        ld.polygon([(x + sz * math.cos(an + q), y + sz * math.sin(an + q)) for q in (0, 2.2, 4.0)], fill=col + (al,))
    for i in range(2):                                     # 衝撃の輪
        r = 60 + 1300 * ease_out(prog(tl, 0.1 * i, 0.8))
        ld.ellipse((W / 2 - r, 380 - r, W / 2 + r, 380 + r), outline=(255, 120, 60, int(230 * a * (1 - prog(tl, 0.1 * i, 0.8)))), width=18 - 6 * i)
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5)))
    _put(cv, "BURST", 170, W / 2, 380, a * (1 - prog(tl, 1.6, 0.5)), 1 + 0.35 * (1 - ease_out(prog(tl, 0, 0.18))), glow=(255, 70, 40))
    cv.alpha_composite(fade(_edge((255, 60, 40)), 0.6 * a * math.exp(-tl / 0.7)))


# ---------------------------------------------------------------- 顔の役物（F.O.G.）の組み上がり：作り込み版
# 顔そのものは描かない（キャラクターのデザインのため）。金属の部品が集まり、刃が開き、ギアが噛み合って光る「仕掛け」を見せる
FOG_S = 860                     # 部品を描く正方形の大きさ
FOG_LOCK = 1.25                 # go から何秒で噛み合うか（等速のとき）


def _metal(mask, base=(255, 200, 70), seed=0):
    """形（L）に金属の色をのせる：縦の帯のグラデ＋縁の明るい線と暗い影"""
    w, h = mask.size
    yy = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    xx = np.ones((h, 1)) * np.linspace(0, 1, w)[None, :]
    band = 0.55 + 0.45 * np.sin((yy * 5.0 + xx * 1.7 + seed * 0.37) * math.pi) ** 2
    rgb = np.dstack([np.clip(c * band * 1.08, 0, 255) for c in base])
    m = np.asarray(mask, np.float32) / 255
    hi = np.clip(m - np.roll(np.roll(m, 3, 0), 3, 1), 0, 1)          # 左上の縁＝光
    lo = np.clip(m - np.roll(np.roll(m, -3, 0), -3, 1), 0, 1)        # 右下の縁＝影
    rgb = rgb + hi[..., None] * 120 - lo[..., None] * 110
    out = np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _fog_parts():
    if "fog2" in _C:
        return _C["fog2"]
    S = FOG_S; c = S / 2
    P = {}
    # 刃（12枚）：外向きの細長い刃。付け根を (c, c) からの距離 r0 に置いた「上向き」1枚を作り、回して使う
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    r0, r1 = 250, 410
    d.polygon([(c - 26, c - r0), (c + 26, c - r0), (c + 10, c - r1 + 40), (c, c - r1), (c - 10, c - r1 + 40)], fill=255)
    d.polygon([(c - 26, c - r0), (c - 46, c - r0 - 60), (c - 18, c - r0 - 30)], fill=255)        # 返し
    d.polygon([(c + 26, c - r0), (c + 46, c - r0 - 60), (c + 18, c - r0 - 30)], fill=255)
    P["blade"] = _metal(m, (255, 214, 110), 1)
    # 装甲（6枚）：太い六角の帯を6つに割ったもの
    P["plates"] = []
    for k in range(6):
        m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
        a0, a1 = math.pi / 3 * k - math.pi / 2, math.pi / 3 * (k + 1) - math.pi / 2
        R, Ri = 255, 180
        pts = [(c + R * math.cos(a0), c + R * math.sin(a0)), (c + R * math.cos(a1), c + R * math.sin(a1)),
               (c + Ri * math.cos(a1), c + Ri * math.sin(a1)), (c + Ri * math.cos(a0), c + Ri * math.sin(a0))]
        d.polygon(pts, fill=255)
        am = (a0 + a1) / 2
        for q in (-0.3, 0.3):                                            # 鋲
            x, y = c + 212 * math.cos(am + q), c + 212 * math.sin(am + q)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=0)
        im = _metal(m, (255, 196, 60), k)
        dd = ImageDraw.Draw(im)
        for q in (-0.3, 0.3):
            x, y = c + 212 * math.cos(am + q), c + 212 * math.sin(am + q)
            dd.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 245, 200, 255), outline=(110, 70, 10, 255), width=2)
        P["plates"].append((im, am))
    # ギア（歯つきの輪）
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    d.ellipse((c - 150, c - 150, c + 150, c + 150), fill=255); d.ellipse((c - 106, c - 106, c + 106, c + 106), fill=0)
    for i in range(20):
        a = i / 20 * 2 * math.pi; w = 0.08
        d.polygon([(c + 146 * math.cos(a - w), c + 146 * math.sin(a - w)), (c + 170 * math.cos(a - w * 0.6), c + 170 * math.sin(a - w * 0.6)),
                   (c + 170 * math.cos(a + w * 0.6), c + 170 * math.sin(a + w * 0.6)), (c + 146 * math.cos(a + w), c + 146 * math.sin(a + w))], fill=255)
    for i in range(6):                                                   # 輪の中の窓（回っているのが分かる目印）
        a = i / 6 * 2 * math.pi
        d.ellipse((c + 128 * math.cos(a) - 10, c + 128 * math.sin(a) - 10, c + 128 * math.cos(a) + 10, c + 128 * math.sin(a) + 10), fill=0)
    P["gear"] = _metal(m, (230, 180, 70), 3)
    # 芯：暗い六角の台座＋赤い宝石
    core = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(core)
    d.regular_polygon((c, c, 100), 6, rotation=30, fill=(28, 18, 6, 255), outline=(150, 100, 20, 255))
    d.regular_polygon((c, c, 82), 6, rotation=30, outline=(90, 60, 15, 255))
    gem = Image.new("L", (S, S), 0); ImageDraw.Draw(gem).polygon([(c, c - 58), (c + 38, c), (c, c + 58), (c - 38, c)], fill=255)
    core.alpha_composite(_metal(gem, (255, 70, 50), 5))
    P["core"] = core
    # 狼の顔（オリジナルの紋章）：左右に割った2枚と、目
    def mir(pts):
        return pts + [(-x, y) for x, y in reversed(pts)]
    head = [(0, -125), (-58, -112), (-128, -205), (-152, -66), (-170, 6), (-200, 58), (-156, 66), (-176, 112), (-104, 134),
            (-120, 168), (-58, 160), (-30, 196), (0, 205)]
    m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
    d.polygon([(c + x, c + y) for x, y in mir(head)], fill=255)
    for sx in (-1, 1):                                                   # 彫り（暗い溝）
        d.polygon([(c + sx * x, c + y) for x, y in ((-112, -168), (-134, -78), (-74, -104))], fill=70)          # 耳の内側
        d.polygon([(c + sx * x, c + y) for x, y in ((-16, -70), (-120, -48), (-150, -20), (-108, -38))], fill=90)  # 眉
        d.polygon([(c + sx * x, c + y) for x, y in ((-118, -40), (-36, -4), (-44, 14), (-110, -16))], fill=40)    # 目の穴（吊り目）
        d.line([(c + sx * -30, c + 20), (c + sx * -22, c + 110)], fill=110, width=8)                             # 鼻すじ
        d.line([(c + sx * -150, c + 40), (c + sx * -70, c + 70), (c + sx * -40, c + 130)], fill=120, width=6)     # 頬の毛並み
    d.polygon([(c - 6, c - 110), (c + 6, c - 110), (c + 14, c - 60), (c, c - 40), (c - 14, c - 60)], fill=150)    # 額の印
    d.polygon([(c - 30, c + 116), (c + 30, c + 116), (c, c + 150)], fill=30)                                     # 鼻
    wolf = _metal(m, (255, 206, 80), 7)
    shade = np.asarray(m, np.float32) / 255                              # 溝の濃さを暗さに反映
    arr = np.asarray(wolf).astype(np.float32)
    arr[..., :3] *= np.clip(0.35 + 0.65 * shade, 0, 1)[..., None] ** 0.8
    arr[..., 3] = np.where(np.asarray(m) > 0, 255, 0)
    wolf = Image.fromarray(arr.astype(np.uint8), "RGBA")
    ImageDraw.Draw(wolf).line([(c + x, c + y) for x, y in mir(head)] + [(c + head[0][0], c + head[0][1])], fill=(60, 34, 4, 255), width=7, joint="curve")
    L = wolf.copy(); L.paste((0, 0, 0, 0), (int(c), 0, S, S))
    R = wolf.copy(); R.paste((0, 0, 0, 0), (0, 0, int(c), S))
    P["wolfL"], P["wolfR"] = L, R
    eye = Image.new("L", (S, S), 0); d = ImageDraw.Draw(eye)
    for sx in (-1, 1):
        d.polygon([(c + sx * x, c + y) for x, y in ((-112, -36), (-40, -2), (-48, 10), (-106, -16))], fill=255)
    P["eyes"] = eye
    # 光の帯（斜め）
    band = Image.new("L", (S, S), 0); ImageDraw.Draw(band).polygon([(0, 0), (90, 0), (90 + S, S), (S, S)], fill=255)
    P["band"] = band.filter(ImageFilter.GaussianBlur(22))
    _C["fog2"] = P
    return P


def _fog_draw(cv, t, g, cy, out, speed=1.0, tint=None, pulses=()):
    """g＝組み上がりの開始。speed＞1で速く組み上がる。tint(時刻)→RGB で色を重ねる（7色用）"""
    P = _fog_parts(); S = FOG_S; c = S / 2
    tl = (t - g) * speed
    lock = FOG_LOCK
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # 1) 芯：小さい光の点から開く
    k = ease_out(prog(tl, 0.0, 0.3))
    if k > 0:
        im = P["core"] if k >= 1 else P["core"].resize((max(1, int(S * k)), max(1, int(S * k))), Image.BICUBIC)
        lay.alpha_composite(im, (int(c - im.width / 2), int(c - im.height / 2)))
    # 3) 装甲：外から順に飛んできてはまる
    for i, (im, am) in enumerate(P["plates"]):
        k = ease_out(prog(tl, 0.15 + 0.07 * i, 0.4))
        if k <= 0:
            continue
        dist = (1 - k) * 520
        tmp = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        tmp.paste(im, (int(dist * math.cos(am)), int(dist * math.sin(am))), im)
        lay.alpha_composite(ui.fade(tmp, min(1, k * 1.5)))
    # 2) ギア：速く回って、噛み合う瞬間にピタッと止まる
    if tl >= 0.05:
        if tl < lock:
            ang = 720 * (1 - (1 - tl / lock) ** 2)                      # だんだん遅く
        else:
            ang = 720 + 4 * math.exp(-(tl - lock) / 0.08) * math.sin((tl - lock) * 60)   # 止まった反動
        gk = ease_out(prog(tl, 0.05, 0.25))
        lay.alpha_composite(ui.fade(P["gear"].rotate(-ang, Image.BICUBIC), gk))
    # 4) 刃：12枚が、畳まれた向きから外へ開く
    for i in range(12):
        k = ease_out(prog(tl, 0.55 + 0.035 * i, 0.4))
        if k <= 0:
            continue
        base = i * 30
        fold = (1 - k) * 80 * (1 if i % 2 else -1)
        bl = P["blade"]
        if k < 1:
            sc = 0.6 + 0.4 * k
            bl = bl.resize((int(S * sc), int(S * sc)), Image.BICUBIC)
            tmp = Image.new("RGBA", (S, S), (0, 0, 0, 0)); tmp.alpha_composite(bl, (int(c - bl.width / 2), int(c - bl.height / 2))); bl = tmp
        rb = bl.rotate(-(base + fold), Image.BICUBIC)
        lay.alpha_composite(ui.fade(rb, min(1, k * 1.6)), (0, 0))
    # 4.5) 狼の顔：左右から合わさって、噛み合う瞬間に完成
    k = ease_in_out(prog(tl, lock - 0.4, 0.4))
    if k > 0:
        dx = int((1 - k) * 420)
        lay.alpha_composite(ui.fade(P["wolfL"], min(1, k * 2)), (-dx, 0))
        lay.alpha_composite(ui.fade(P["wolfR"], min(1, k * 2)), (dx, 0))
    # 5) 色を重ねる（7色）
    if tint is not None:
        col = Image.new("RGBA", (S, S), tint + (0,)); col.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.5)))
        lay.alpha_composite(col)
    # 6) 光の帯：噛み合ってから、1.6秒ごとに斜めに走る
    if tl >= lock:
        ph = ((tl - lock) % 1.6) / 1.6
        sh = int(-S + ph * 2.2 * S)
        band = Image.new("L", (S, S), 0); band.paste(P["band"], (sh, 0))
        a = np.minimum(np.asarray(band, np.float32), np.asarray(lay.getchannel("A"), np.float32)) * 0.75
        hl = Image.new("RGBA", (S, S), (255, 252, 235, 0)); hl.putalpha(Image.fromarray(a.astype(np.uint8)))
        lay.alpha_composite(hl)
    # にじみ
    gcol = tint if tint is not None else GOLDC
    p = _pulse(t, [g + lock / speed] + list(pulses), 0.35)
    glow = Image.new("RGBA", (S, S), gcol + (0,)); glow.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(26)))
    x0, y0 = W / 2 - S / 2, cy - S / 2
    paste(cv, glow, (x0, y0), (0.45 + 0.55 * p) * out)
    paste(cv, lay, (x0, y0), out)
    if tl >= lock:                                                       # 目が光る（噛み合った瞬間に強く、そのあと脈打つ）
        ek = min(1, (tl - lock) / 0.12) * (0.75 + 0.25 * math.sin(t * 5) ** 2) + 0.6 * p
        ecol = (255, 60, 40)
        e = Image.new("RGBA", (S, S), ecol + (0,)); e.putalpha(P["eyes"].filter(ImageFilter.GaussianBlur(10)))
        core = Image.new("RGBA", (S, S), (255, 150, 110, 0)); core.putalpha(P["eyes"])
        paste(cv, e, (x0, y0), min(1, ek) * out); paste(cv, e, (x0, y0), min(1, ek) * out)
        paste(cv, core, (x0, y0), min(1, ek) * out)
        if tl - lock < 0.5:                                              # 目からの光の筋
            fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
            fa = int(220 * (1 - (tl - lock) / 0.5) * out)
            for sx in (-1, 1):
                ex, ey = W / 2 + sx * 72, cy - 6
                fd.line((ex - 260, ey, ex + 260, ey), fill=(255, 120, 90, fa), width=5)
            cv.alpha_composite(fl.filter(ImageFilter.GaussianBlur(2)))
    # 7) 噛み合った瞬間：白い光・衝撃の輪・火花
    tk = t - (g + lock / speed)
    if tk >= 0:
        if tk < 0.14:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 250, 225, int(170 * (1 - tk / 0.14) * out))))
        if tk < 0.9:
            ring = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
            r = 260 + 900 * ease_out(prog(tk, 0, 0.9))
            rd.ellipse((W / 2 - r, cy - r, W / 2 + r, cy + r), outline=gcol + (int(230 * (1 - tk / 0.9) * out),), width=14)
            cv.alpha_composite(ring.filter(ImageFilter.GaussianBlur(3)))
        if tk < 1.2:
            sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
            rng = np.random.default_rng(17)
            for i in range(60):
                an = rng.uniform(0, 2 * math.pi); v = rng.uniform(500, 1300); ln = rng.uniform(16, 40)
                r = 200 + v * tk; fall = 260 * tk * tk
                x, y = W / 2 + r * math.cos(an), cy + r * math.sin(an) + fall
                al = int(255 * (1 - tk / 1.2) * out)
                sd.line((x, y, x - ln * math.cos(an), y - ln * math.sin(an)), fill=(255, 235, 160, al), width=4)
            cv.alpha_composite(sp)
        _rays(cv, W / 2, cy, p * out, gcol, 28, 300, 1000)
        cv.alpha_composite(fade(_edge(gcol), 0.55 * p * out))


def _fog2(cv, t, fx):
    g = _m(fx, "go", default=fx["start"] + 0.3)
    pre = g - 0.6
    if t < pre:
        return
    out = 1 - ease_in_out(prog(t, fx["end"], 0.5))
    _black(cv, 0.62 * min(1, prog(t, pre, 0.35)) * out)
    if t < g + 0.2:                                                      # 組み上がる前：金の粒が中心へ集まる
        sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
        rng = np.random.default_rng(9)
        k = prog(t, pre, 0.8)
        for i in range(70):
            an = rng.uniform(0, 2 * math.pi); r = rng.uniform(300, 900) * (1 - ease_in_out(k))
            x, y = W / 2 + r * math.cos(an), 400 + r * math.sin(an)
            s = rng.uniform(2, 5)
            sd.ellipse((x - s, y - s, x + s, y + s), fill=(255, 225, 140, int(230 * min(1, k * 3))))
        cv.alpha_composite(sp)
    _fog_draw(cv, t, g, 400, out, 1.0, None, fx["marks"].get("pulse", []))


def _nanairo2(cv, t, fx):
    g = _m(fx, "go", default=fx["start"] + 0.3)
    if t < g - 0.05:
        return
    out = 1 - ease_in_out(prog(t, fx["end"], 0.5))
    _black(cv, 0.6 * min(1, prog(t, g - 0.05, 0.15)) * out)
    c0 = _m(fx, "color")
    tint = None
    if c0 is not None and t >= c0:
        q = int(((t - c0) * 0.9 % 1.0) * 12) / 12
        tint = tuple(int(255 * v) for v in colorsys.hsv_to_rgb(q, 0.8, 1.0))
    _fog_draw(cv, t, g, 400, out, 3.5, tint)                             # シリーズ最速：3.5倍の速さで組み上がる


# ---------------------------------------------------------------- 牙狼剣：作り込み版（オリジナルの剣。落下→刺さる→ひび→光→押し込み）
KEN_TIP = 720                    # 切っ先が刺さる高さ


def _sword2():
    if "sword2" in _C:
        return _C["sword2"]
    w, h = 300, 690; cx = w / 2
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # 刀身（銀）
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(cx - 30, 230), (cx + 30, 230), (cx + 26, h - 110), (cx, h - 6), (cx - 26, h - 110)], fill=255)
    blade = _metal(m, (205, 214, 228), 2)
    bd = ImageDraw.Draw(blade)
    bd.polygon([(cx - 5, 250), (cx + 5, 250), (cx + 4, h - 130), (cx, h - 70), (cx - 4, h - 130)], fill=(120, 130, 148, 255))   # 樋
    for i, y in enumerate(range(286, h - 160, 44)):                     # 彫り（オリジナルの紋様）
        a = 10 if i % 2 else 7
        bd.line((cx - a, y, cx, y + 14, cx + a, y), fill=(255, 210, 120, 255), width=3)
    bd.line((cx - 30, 230, cx - 26, h - 110), fill=(255, 255, 255, 230), width=2)   # 刃の光る縁
    out.alpha_composite(blade)
    # 鍔（金）：翼のように左右に張り出し、先がとがる
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(cx - 140, 196), (cx - 60, 176), (cx - 34, 206), (cx + 34, 206), (cx + 60, 176), (cx + 140, 196),
               (cx + 100, 214), (cx + 46, 238), (cx, 252), (cx - 46, 238), (cx - 100, 214)], fill=255)
    for sx in (-1, 1):
        d.polygon([(cx + sx * 140, 196), (cx + sx * 150, 160), (cx + sx * 116, 190)], fill=255)
    guard = _metal(m, (255, 204, 80), 4)
    gd = ImageDraw.Draw(guard)
    gd.regular_polygon((cx, 218, 26), 6, rotation=30, fill=(40, 24, 6, 255), outline=(120, 80, 10, 255))
    gm = Image.new("L", (w, h), 0); ImageDraw.Draw(gm).polygon([(cx, 200), (cx + 14, 218), (cx, 236), (cx - 14, 218)], fill=255)
    guard.alpha_composite(_metal(gm, (255, 60, 45), 6))                  # 赤い石
    out.alpha_composite(guard)
    # 柄：巻きの模様
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((cx - 17, 64, cx + 17, 180), 8, fill=255)
    grip = _metal(m, (90, 50, 20), 1)
    gd = ImageDraw.Draw(grip)
    for y in range(70, 180, 13):
        gd.line((cx - 17, y, cx + 17, y + 9), fill=(190, 140, 60, 255), width=4)
    out.alpha_composite(grip)
    # 柄頭
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(cx, 6), (cx + 30, 40), (cx, 74), (cx - 30, 40)], fill=255)
    pm = _metal(m, (255, 210, 90), 5)
    ImageDraw.Draw(pm).ellipse((cx - 9, 31, cx + 9, 49), fill=(255, 70, 50, 255), outline=(110, 30, 10, 255), width=2)
    out.alpha_composite(pm)
    glow = Image.new("RGBA", (w, h), (255, 225, 140, 0)); glow.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(16)))
    full = Image.new("RGBA", (w, h), (0, 0, 0, 0)); full.alpha_composite(glow); full.alpha_composite(out)
    band = Image.new("L", (w, h), 0); ImageDraw.Draw(band).polygon([(0, 0), (w, 0), (w, 70), (0, 130)], fill=255)
    _C["sword2"] = (full, out.getchannel("A"), band.filter(ImageFilter.GaussianBlur(14)))
    return _C["sword2"]


def _cracks(seed):
    """刺さった所から広がるひび（折れ線）。床の遠近感で横長に"""
    key = ("crk", seed)
    if key not in _C:
        rng = np.random.default_rng(seed); lines = []
        for i in range(11):
            an = math.pi * (i / 10) + rng.uniform(-0.12, 0.12)
            pts = [(0.0, 0.0)]; x = y = 0.0; L = rng.uniform(240, 520)
            for s in range(7):
                st = L / 7
                a2 = an + rng.uniform(-0.45, 0.45)
                x += st * math.cos(a2) * (1 if i < 5 else 1); y += st * math.sin(a2) * 0.28
                pts.append((x * (-1 if an > math.pi / 2 else 1) if False else x, y))
            lines.append(pts)
        _C[key] = lines
    return _C[key]


def _garo_ken2(cv, t, fx):
    st = _m(fx, "stab", default=fx["start"] + 0.5)
    st2 = (fx["marks"].get("stab") or [None, None])[1] if len(fx["marks"].get("stab") or []) > 1 else None
    push = _m(fx, "push")
    if t < st - 0.7:
        return
    out = 1 - ease_in_out(prog(t, fx["end"], 0.45))
    _black(cv, 0.55 * min(1, prog(t, st - 0.7, 0.35)) * out)
    sw, sw_a, band = _sword2()
    cx = W / 2
    y_hit = KEN_TIP - sw.height + 6
    # 落ちる前：上で光る星
    if t < st - 0.22:
        k = prog(t, st - 0.7, 0.4)
        r = 18 + 30 * math.sin(k * math.pi)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.polygon([(cx, 60 - r * 2), (cx + r * 0.35, 60), (cx, 60 + r * 2), (cx - r * 0.35, 60)], fill=(255, 245, 210, int(240 * k)))
        d.polygon([(cx - r * 2, 60), (cx, 60 - r * 0.35), (cx + r * 2, 60), (cx, 60 + r * 0.35)], fill=(255, 245, 210, int(240 * k)))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5)))
        return
    fall = ease_in_out(prog(t, st - 0.22, 0.22)) ** 2
    y0 = -sw.height - 40
    y = y0 + (y_hit - y0) * fall
    if push is not None and t >= push:
        y += 46 * ease_out(prog(t, push, 0.15))
    # 落ちている間：残像
    if t < st:
        for i in (3, 2, 1):
            yy = y - i * 70
            paste(cv, sw, (cx - sw.width / 2, yy), 0.18 * (4 - i) / 3 * out)
    # 刺さった：ひび・衝撃波・破片・光
    if t >= st:
        tk = t - st
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        grow = ease_out(prog(tk, 0, 0.35))
        for pts in _cracks(31):
            n = max(2, int(len(pts) * grow))
            p2 = [(cx + px, KEN_TIP + py) for px, py in pts[:n]]
            p2 += [(cx - px, KEN_TIP + py) for px, py in []]
            d.line(p2, fill=(255, 200, 90, int(255 * out)), width=5, joint="curve")
            d.line([(2 * cx - x, y2) for x, y2 in p2], fill=(255, 200, 90, int(255 * out)), width=5, joint="curve")
        gl = lay.filter(ImageFilter.GaussianBlur(8))
        pulse = 0.6 + 0.4 * math.sin(t * 5) ** 2
        paste(cv, gl, (0, 0), out * pulse); paste(cv, gl, (0, 0), out * 0.6)
        core = Image.new("RGBA", (W, H), (255, 250, 220, 0)); core.putalpha(lay.getchannel("A").point(lambda v: v // 2))
        cv.alpha_composite(core)
        if tk < 0.7:                                                     # 床を走る衝撃波（横長の輪）
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
            r = 80 + 900 * ease_out(prog(tk, 0, 0.7))
            sd.ellipse((cx - r, KEN_TIP - r * 0.18, cx + r, KEN_TIP + r * 0.18), outline=(255, 230, 160, int(230 * (1 - tk / 0.7) * out)), width=10)
            cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
        if tk < 1.0:                                                     # 破片
            de = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(de)
            rng = np.random.default_rng(13)
            for i in range(40):
                an = rng.uniform(math.pi * 1.05, math.pi * 1.95); v = rng.uniform(300, 900); s = rng.uniform(5, 14)
                x = cx + v * tk * math.cos(an); y2 = KEN_TIP + v * tk * math.sin(an) + 900 * tk * tk
                dd.rectangle((x - s / 2, y2 - s / 2, x + s / 2, y2 + s / 2), fill=(200, 170, 110, int(255 * (1 - tk) * out)))
            cv.alpha_composite(de)
        _rays(cv, cx, KEN_TIP - 20, math.exp(-tk / 0.35) * out)
        if tk < 0.16:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 250, 230, int(170 * (1 - tk / 0.16)))))
        # 立ちのぼる火の粉
        sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); spd = ImageDraw.Draw(sp)
        rng = np.random.default_rng(29)
        for i in range(36):
            x0 = cx + rng.uniform(-160, 160); sp_ = rng.uniform(80, 220); ph = rng.uniform(0, 2.5)
            tt = (tk + ph) % 2.5
            yy = KEN_TIP - sp_ * tt
            r = rng.uniform(2, 4)
            spd.ellipse((x0 - r, yy - r, x0 + r, yy + r), fill=(255, 210, 120, int(220 * (1 - tt / 2.5) * out * min(1, tk * 2))))
        cv.alpha_composite(sp)
    # 剣
    paste(cv, sw, (cx - sw.width / 2, y), out)
    if t >= st:                                                          # 刀身を走る光
        ph = ((t - st) % 1.4) / 1.4
        b = Image.new("L", sw.size, 0); b.paste(band, (0, int(-150 + ph * (sw.height + 300))))
        a = np.minimum(np.asarray(b, np.float32), np.asarray(sw_a, np.float32)) * 0.8
        hl = Image.new("RGBA", sw.size, (255, 255, 245, 0)); hl.putalpha(Image.fromarray(a.astype(np.uint8)))
        paste(cv, hl, (cx - sw.width / 2, y), out)
    if st2 is not None and t >= st2:                                     # 2回目（斬馬剣）：赤く燃える
        k = math.exp(-(t - st2) / 0.9)
        red = Image.new("RGBA", sw.size, (255, 60, 30, 0)); red.putalpha(sw_a.filter(ImageFilter.GaussianBlur(20)))
        paste(cv, red, (cx - sw.width / 2, y), k * out)
        if t - st2 < 0.12:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 80, 50, int(110 * (1 - (t - st2) / 0.12)))))
    # PUSH の表示（押し込むまで）
    if push is not None and st + 0.8 <= t < push + 0.1:
        a = ease_out(prog(t, st + 0.8, 0.3)) * out
        p = 0.5 + 0.5 * math.sin((t - st) * 7)
        ring = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
        hy = y + 110
        r = 70 + 14 * p
        rd.ellipse((cx - r, hy - r, cx + r, hy + r), outline=(255, 220, 120, int(230 * a)), width=6)
        cv.alpha_composite(ring.filter(ImageFilter.GaussianBlur(1)))
        _put(cv, "PUSH", 64, cx + 210, hy, a * (0.7 + 0.3 * p), 1 + 0.06 * p, glow=(255, 120, 40))
    if push is not None and t >= push:                                   # 押し込んだ：光の柱
        k = math.exp(-(t - push) / 0.5)
        col = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(col)
        wd = 60 + 260 * ease_out(prog(t, push, 0.3))
        cd.rectangle((cx - wd / 2, 0, cx + wd / 2, KEN_TIP), fill=(255, 235, 160, int(200 * k * out)))
        cv.alpha_composite(col.filter(ImageFilter.GaussianBlur(30)))
        cv.alpha_composite(fade(_edge(GOLDC), 0.8 * k * out))
        _rays(cv, cx, 360, k * out, (255, 240, 180), 32, 40, 1000)


# ================================================================ 作り込み版（牙狼回 v2 の残り14種）
# 絵はすべてオリジナル。実機の画面・キャラ・ロゴは描かない。F.O.G.・牙狼剣と同じ部品（金属・火花・衝撃波）で質感をそろえる
STEEL = (150, 156, 170)


def _mtext(text, size, base=GOLDC, weight="black"):
    """金属の文字（縁取り＋にじみ）。キャッシュする"""
    key = ("mt", text, size, base, weight)
    if key not in _C:
        f = ui.font(weight, size)
        w = int(ui.text_w(text, f)) + 90; h = int(size * 1.55)
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((w / 2, h / 2), text, font=f, fill=255, anchor="mm")
        body = _metal(m, base, len(text))
        o = Image.new("RGBA", (w, h), (45, 26, 4, 0)); o.putalpha(m.filter(ImageFilter.MaxFilter(9)))
        full = Image.new("RGBA", (w, h), (0, 0, 0, 0)); full.alpha_composite(o); full.alpha_composite(body)
        g = Image.new("RGBA", (w, h), base + (0,)); g.putalpha(m.filter(ImageFilter.GaussianBlur(max(6, size // 7))))
        _C[key] = (full, g)
    return _C[key]


def _mput(cv, text, size, cx, cy, a, scale=1.0, base=GOLDC, glow_a=0.7, weight="black"):
    if a <= 0:
        return
    im, g = _mtext(text, size, base, weight)
    for x, al in ((g, glow_a * a), (im, a)):
        if abs(scale - 1) > 1e-3:
            x = x.resize((max(1, int(x.width * scale)), max(1, int(x.height * scale))), Image.BICUBIC)
        paste(cv, x, (cx - x.width / 2, cy - x.height / 2), al)


def _mnum(cv, s, size, cx, cy, a, scale=1.0, base=GOLDC):
    """数字を1文字ずつの金属文字で並べる（カウントアップ用。文字ごとにキャッシュ）"""
    ims = [_mtext(ch, size, base)[0] for ch in s]
    adv = [int(size * (0.62 if ch.isdigit() else 0.34)) for ch in s]
    tw = sum(adv); x = cx - tw * scale / 2
    for ch, im, ad in zip(s, ims, adv):
        if abs(scale - 1) > 1e-3:
            im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
        paste(cv, im, (x + ad * scale / 2 - im.width / 2, cy - im.height / 2), a)
        x += ad * scale


def _sparks(cv, cx, cy, tk, a, n=50, seed=3, color=(255, 230, 150), speed=(400, 1200), grav=600, dur=1.1, spread=(0, 2 * math.pi)):
    if tk < 0 or tk > dur or a <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = np.random.default_rng(seed)
    for i in range(n):
        an = rng.uniform(*spread); v = rng.uniform(*speed); ln = rng.uniform(12, 34)
        x = cx + v * tk * math.cos(an); y = cy + v * tk * math.sin(an) + grav * tk * tk
        vx = v * math.cos(an); vy = v * math.sin(an) + 2 * grav * tk; sp = math.hypot(vx, vy) + 1e-6
        d.line((x, y, x - vx / sp * ln, y - vy / sp * ln), fill=color + (int(255 * a * (1 - tk / dur)),), width=3)
    cv.alpha_composite(lay)


def _ring(cv, cx, cy, r, width, color, al, squash=1.0, blur=2):
    if al <= 0 or r <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((cx - r, cy - r * squash, cx + r, cy + r * squash), outline=color + (int(255 * min(1, al)),), width=max(1, int(width)))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)) if blur else lay)


def _ball(r=22, tint=None):
    """パチンコ玉（銀の球。tint で色玉）"""
    key = ("ball", r, tint)
    if key not in _C:
        s = r * 2 + 4; yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        dx = (xx - s / 2) / r; dy = (yy - s / 2) / r; dd = dx * dx + dy * dy
        shade = np.clip(0.5 + 0.5 * (-dx * 0.45 - dy * 0.7), 0, 1)
        spec = np.exp(-(((dx + 0.35) ** 2 + (dy + 0.42) ** 2) / 0.025))
        rim = np.clip((dd - 0.75) / 0.25, 0, 1) * 0.35
        v = np.clip(shade * 190 + spec * 255 + rim * 120 + 30, 0, 255)
        arr = np.zeros((s, s, 4), np.float32)
        col = np.array(tint if tint else (235, 238, 248), np.float32) / 255
        for i in range(3):
            arr[..., i] = np.clip(v * (col[i] if tint else col[i]) + spec * 255 * (1 - col[i]), 0, 255)
        arr[..., 3] = np.clip((1 - dd) * 40, 0, 1) * 255
        _C[key] = Image.fromarray(arr.astype(np.uint8), "RGBA")
    return _C[key]


def _plate(w, h, border=GOLDC, seed=0, r=24, inner=(12, 10, 8, 230)):
    """金属の枠のパネル（中は暗い板・四隅に鋲）"""
    key = ("plate", w, h, border, seed, r, inner)
    if key not in _C:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
        im.alpha_composite(_metal(m, border, seed))
        mi = Image.new("L", (w, h), 0); ImageDraw.Draw(mi).rounded_rectangle((11, 11, w - 12, h - 12), max(4, r - 8), fill=255)
        yy = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
        arr = np.zeros((h, w, 4), np.uint8)
        for i in range(3):
            arr[..., i] = np.clip(inner[i] + 26 * (1 - yy), 0, 255)
        arr[..., 3] = inner[3]
        im.paste(Image.fromarray(arr, "RGBA"), (0, 0), mi)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((15, 15, w - 16, h - 16), max(4, r - 10), outline=(255, 220, 140, 80), width=2)
        for x, y in ((24, 24), (w - 24, 24), (24, h - 24), (w - 24, h - 24)):
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 236, 180, 255), outline=(100, 64, 10, 255), width=2)
        _C[key] = im
    return _C[key]


def _pput(cv, im, cx, cy, a, scale=1.0):
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    paste(cv, im, (cx - im.width / 2, cy - im.height / 2), a)


def _smoke(seed=1):
    """暗い煙のもと（低解像度のノイズをぼかしたもの・左右につながる）"""
    key = ("smoke", seed)
    if key not in _C:
        rng = np.random.default_rng(seed)
        a = rng.random((68, 240)).astype(np.float32)
        im = Image.fromarray((a * 255).astype(np.uint8), "L").resize((960, 270), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
        im2 = Image.fromarray((rng.random((34, 120)) * 255).astype(np.uint8), "L").resize((960, 270), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
        _C[key] = Image.blend(im, im2, 0.5)
    return _C[key]


# ---------------------------------------------------------------- 1) 初代：羽根役物（玉を拾ってVへ）＋メーター
def _wing():
    if "wing" not in _C:
        L = 190; s = L * 2 + 20
        m = Image.new("L", (s, s), 0); d = ImageDraw.Draw(m); c = s / 2
        d.polygon([(c, c - 16), (c + L * 0.55, c - 26), (c + L, c - 8), (c + L, c + 6), (c + L * 0.55, c + 14), (c, c + 16)], fill=255)
        d.ellipse((c - 22, c - 22, c + 22, c + 22), fill=255)
        im = _metal(m, (255, 210, 90), 2)
        ImageDraw.Draw(im).ellipse((c - 9, c - 9, c + 9, c + 9), fill=(110, 70, 15, 255))
        _C["wing"] = im
    return _C["wing"]


def _hane3(cv, t, fx):
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.5 * a)
    cx, cy = W / 2, 330
    _pput(cv, _plate(600, 430, GOLDC, 3), cx, cy, a)
    opens = fx["marks"].get("open", [])
    ang = 0.0
    for o in opens:
        if o <= t < o + 1.4:
            ang = max(ang, abs(math.sin((t - o) / 1.4 * 2 * math.pi)))
    wg = _wing(); c = wg.width / 2
    for side in (-1, 1):
        px, py = cx + side * 70, cy + 80
        deg = 90 - 62 * ang if side > 0 else 90 + 62 * ang
        im = wg.rotate(deg, Image.BICUBIC)
        paste(cv, im, (px - c, py - c), a)
    # V入賞口（光る）
    v = _m(fx, "v")
    vg = math.exp(-(t - v - 0.75) / 0.4) if (v is not None and t >= v + 0.75) else 0
    vm = Image.new("L", (160, 90), 0); ImageDraw.Draw(vm).polygon([(10, 4), (150, 4), (80, 86)], fill=255)
    vp = _metal(vm, (255, 230, 140) if vg < 0.2 else (255, 255, 220), 4)
    paste(cv, vp, (cx - 80, cy + 120), a)
    _mput(cv, "V", 54, cx, cy + 148, a, 1 + 0.25 * vg, base=(255, 90, 60), glow_a=0.4 + 0.6 * vg)
    if vg > 0:
        _rays(cv, cx, cy + 150, vg * a, (255, 240, 170), 22, 40, 500)
    # 玉：羽根が開くたびに上から落ちて拾われる
    for i, o in enumerate(opens[:2] + ([v] if v is not None else [])):
        if o is None:
            continue
        tl = t - (o + 0.2)
        if 0 <= tl < 0.75:
            k = ease_in_out(prog(tl, 0, 0.75))
            bx = cx + (1 - k) * (90 if i % 2 else -90) * math.sin(tl * 9)
            by = cy - 180 + 340 * k
            paste(cv, _ball(20), (bx - 22, by - 22), a)
    # メーター（半円のゲージ）
    p50, p82 = _m(fx, "p50"), _m(fx, "p82")
    if p50 is not None and t >= p50 - 0.1:
        ga = a * ease_out(prog(t, p50 - 0.1, 0.3))
        f = 0.5 * ease_out(prog(t, p50, 0.6))
        if p82 is not None and t >= p82:
            f = 0.5 + 0.32 * ease_out(prog(t, p82, 0.8))
        gx, gy, R = cx, 770, 230
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.pieslice((gx - R - 18, gy - R - 18, gx + R + 18, gy + R + 18), 180, 360, fill=(12, 10, 8, int(220 * ga)))
        d.arc((gx - R, gy - R, gx + R, gy + R), 180, 360, fill=(70, 55, 30, int(255 * ga)), width=34)
        d.arc((gx - R, gy - R, gx + R, gy + R), 180, 180 + 180 * f, fill=(255, 196, 60, int(255 * ga)), width=34)
        for q in range(11):
            an = math.pi + math.pi * q / 10
            d.line((gx + (R + 22) * math.cos(an), gy + (R + 22) * math.sin(an), gx + (R + 34) * math.cos(an), gy + (R + 34) * math.sin(an)), fill=(255, 225, 150, int(255 * ga)), width=3)
        an = math.pi + math.pi * f
        d.line((gx, gy, gx + (R - 30) * math.cos(an), gy + (R - 30) * math.sin(an)), fill=(255, 70, 50, int(255 * ga)), width=8)
        d.ellipse((gx - 14, gy - 14, gx + 14, gy + 14), fill=GOLDC + (int(255 * ga),))
        cv.alpha_composite(lay)
        lab = "継続" if (p82 is not None and t >= p82) else "突入"
        _mput(cv, lab, 40, gx, gy - 120, ga, weight="bold", glow_a=0.3)
        _mput(cv, f"{round(f * 100)}%", 74, gx, gy - 60, ga, base=(255, 236, 170))
        if p82 is not None and t >= p82 + 0.8:
            _sparks(cv, gx + (R - 30) * math.cos(an), gy + (R - 30) * math.sin(an), t - p82 - 0.8, ga, 30, 5, dur=0.8)


# ---------------------------------------------------------------- 2) 閃騎鋼：1stバトル（斬撃とゲージ）
def _slash(cv, t, s, color, x0, y0, x1, y1, width=26, dur=0.45):
    tl = t - s
    if not 0 <= tl < dur:
        return
    k = ease_out(prog(tl, 0, 0.12)); fadeo = 1 - prog(tl, 0.12, dur - 0.12)
    xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((x0, y0, xe, ye), fill=color + (int(255 * fadeo),), width=width)
    d.line((x0, y0, xe, ye), fill=(255, 255, 255, int(255 * fadeo)), width=max(3, width // 4))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6))); cv.alpha_composite(lay)


def _seg_gauge(cv, x, y, w, frac, color, a, blink=1.0):
    _pput(cv, _plate(w + 40, 84, (220, 225, 235), 2, 16), x + w / 2, y, a)
    n = 20; sw = (w - 20) / n
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        on = (i + 0.5) / n <= frac
        col = color if on else (40, 40, 46)
        al = int(255 * a * (blink if on else 0.8))
        d.rectangle((x + 10 + i * sw + 2, y - 22, x + 10 + (i + 1) * sw - 2, y + 22), fill=col + (al,))
    cv.alpha_composite(lay)


def _battle3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.55 * a)
    _mput(cv, "1st BATTLE", 110, W / 2, 200, a * ease_out(prog(t, g, 0.2)), 1 + 0.4 * (1 - ease_out(prog(t, g, 0.18))), base=(255, 200, 90))
    _flash(cv, t, g, 0.12)
    _sparks(cv, W / 2, 200, t - g, a, 40, 8, dur=0.8)
    wk, st = _m(fx, "weak"), _m(fx, "strong")
    if wk is not None and t >= wk - 0.05:
        _slash(cv, t, wk, (80, 190, 255), 300, 620, 1620, 300)
        _mput(cv, "弱攻撃", 44, 440, 400, a, weight="bold", base=(150, 210, 255), glow_a=0.3)
        _seg_gauge(cv, 560, 400, 760, 0.82 * ease_out(prog(t, wk + 0.1, 0.7)), (90, 200, 255), a)
        _mput(cv, "82%", 60, 1440, 400, a * ease_out(prog(t, wk + 0.6, 0.3)), base=(170, 225, 255))
    if st is not None and t >= st - 0.05:
        _slash(cv, t, st, (255, 40, 30), 320, 260, 1600, 700, 40)
        _slash(cv, t, st + 0.08, (255, 40, 30), 320, 700, 1600, 260, 40)
        blink = 0.55 + 0.45 * (math.sin((t - st) * 14) > 0)
        _mput(cv, "強攻撃", 44, 440, 540, a, weight="bold", base=(255, 140, 120), glow_a=0.3)
        _seg_gauge(cv, 560, 540, 760, 0.13 * ease_out(prog(t, st + 0.1, 0.3)), (255, 50, 40), a, blink)
        _mput(cv, "13%", 60, 1440, 540, a * ease_out(prog(t, st + 0.3, 0.3)), base=(255, 120, 100))
        _flash(cv, t, st, 0.2, (255, 60, 40), 140)
        _sparks(cv, W / 2, 480, t - st, a, 60, 9, (255, 140, 90), dur=1.0)
        if t < st + 0.8:
            cv.alpha_composite(fade(_edge((255, 30, 30)), 0.8 * (1 - prog(t, st, 0.8)) * a))


# ---------------------------------------------------------------- 3) FINAL：震撃（左下からの衝撃）
def _shingeki3(cv, t, fx):
    hits = (fx["marks"].get("go", []) + fx["marks"].get("don", []))[:3]
    a = _env(t, fx["start"], fx["end"], 0.2, 0.4)
    if a <= 0 or not hits:
        return
    _black(cv, 0.35 * a)
    ox, oy = 40, H - 40
    for j, s in enumerate(hits):
        tl = t - s
        if not 0 <= tl < 1.4:
            continue
        for i in range(3):
            r = 100 + 2000 * ease_out(prog(tl, 0.07 * i, 1.0))
            _ring(cv, ox, oy, r, 26 - 7 * i, (255, 200, 90), 0.9 * (1 - prog(tl, 0.07 * i, 1.1)) * a, 1.0, 4)
        if tl < 0.12:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 200, int(150 * (1 - tl / 0.12)))))
        _sparks(cv, ox + 60, oy - 60, tl, a, 70, 20 + j, (255, 210, 140), (600, 1700), 500, 1.3, (-math.pi / 2 - 0.1, 0.1))
        de = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(de); rng = np.random.default_rng(40 + j)
        for q in range(40):                                              # 吹き飛ぶ破片
            an = rng.uniform(-math.pi / 2, 0); v = rng.uniform(500, 1400); s2 = rng.uniform(8, 22)
            x = ox + v * tl * math.cos(an); y = oy + v * tl * math.sin(an) + 700 * tl * tl
            rot = tl * rng.uniform(4, 10)
            dd.polygon([(x + s2 * math.cos(rot + q2), y + s2 * math.sin(rot + q2)) for q2 in (0, 2.1, 4.0)], fill=(170, 140, 90, int(255 * (1 - tl / 1.4) * a)))
        cv.alpha_composite(de)
        cv.alpha_composite(fade(_edge(GOLDC), 0.7 * (1 - prog(tl, 0, 1.2)) * a))
    g = hits[0]
    if t >= g:
        k = 1 - ease_out(prog(t, g, 0.16))
        _mput(cv, "震撃", 190, W / 2 + 40 * k, 330 + 30 * k, a * (1 - prog(t, g + 2.2, 0.5)), 1 + 0.5 * k, base=(255, 196, 70))


# ---------------------------------------------------------------- 4) 金色になれ：画面が金色に満ちる
def _konjiki3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    if t < g:
        return
    a = 1 - ease_in_out(prog(t, fx["end"] + 0.4, 0.6))
    k = ease_in_out(prog(t, g, 0.9))
    if "gold3" not in _C:
        yy = np.linspace(0, 1, H // 2)[:, None] * np.ones((1, W // 2))
        arr = np.zeros((H // 2, W // 2, 4), np.uint8)
        arr[..., 0] = 255; arr[..., 1] = (180 + 60 * (1 - yy)).astype(np.uint8); arr[..., 2] = (30 + 90 * (1 - yy)).astype(np.uint8)
        arr[..., 3] = (120 + 70 * yy).astype(np.uint8)
        _C["gold3"] = Image.fromarray(arr, "RGBA").resize((W, H), Image.BICUBIC)
    # 波打つ水面のように下から満ちる
    lw, lh = W // 4, H // 4
    m = Image.new("L", (lw, lh), 0); d = ImageDraw.Draw(m)
    level = lh - lh * 1.15 * k
    pts = [(x, level + 6 * math.sin(x * 0.06 + t * 5) + 4 * math.sin(x * 0.13 - t * 7)) for x in range(0, lw + 4, 4)]
    d.polygon([(0, lh)] + pts + [(lw, lh)], fill=int(255 * a))
    m = m.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(4))
    cv.paste(Image.alpha_composite(cv, _C["gold3"]), (0, 0), m)
    surf = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(surf)       # 水面の光る線
    sd.line([(x * 4, y * 4) for x, y in pts], fill=(255, 250, 220, int(220 * a * (1 - k * 0.6))), width=6)
    cv.alpha_composite(surf.filter(ImageFilter.GaussianBlur(3)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(23)
    for i in range(7):                                                   # 立ちのぼる光の柱
        x = rng.uniform(100, W - 100); ph = rng.uniform(0, 2); wd = rng.uniform(30, 90)
        al = (0.5 + 0.5 * math.sin((t - g) * 2.5 + ph * 3)) * a * k
        d.rectangle((x - wd / 2, 0, x + wd / 2, H), fill=(255, 240, 180, int(70 * al)))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(20)))
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sp)
    for i in range(90):                                                  # 金の粒
        x0 = rng.uniform(0, W); v = rng.uniform(120, 340); ph = rng.uniform(0, 3)
        tt = (t - g + ph) % 3.0
        y = H + 20 - v * tt
        r = rng.uniform(2, 5)
        d.ellipse((x0 - r, y - r, x0 + r, y + r), fill=(255, 248, 200, int(230 * a * k)))
    for i in range(10):                                                  # きらめく星
        x = rng.uniform(150, W - 150); y = rng.uniform(120, 760); ph = rng.uniform(0, 1)
        tw = max(0, math.sin((t - g) * 3 + ph * 6)) ** 4 * a * k
        r = 30 * tw
        if r > 1:
            d.polygon([(x, y - r), (x + r * 0.18, y), (x, y + r), (x - r * 0.18, y)], fill=(255, 255, 240, int(255 * tw)))
            d.polygon([(x - r, y), (x, y - r * 0.18), (x + r, y), (x, y + r * 0.18)], fill=(255, 255, 240, int(255 * tw)))
    cv.alpha_composite(sp)
    cv.alpha_composite(fade(_edge(GOLDC), 0.55 * a * k))


# ---------------------------------------------------------------- 5) 闇を照らす者：闇の煙→光の筋が台を照らす
def _yami3(cv, t, fx):
    s = fx["start"]
    li, bk = _m(fx, "light", default=s + 1.5), _m(fx, "back")
    end = bk + 0.8 if bk is not None else fx["end"]
    if t > end + 0.9 or t < s - 0.2:
        return
    dark = min(1, prog(t, s - 0.15, 0.3)) * (1 - ease_in_out(prog(t, end, 0.9)))
    tx, ty = 520, 500                                                    # 台の写真のあたり
    r = 0 if t < li else 40 + 1000 * ease_out(prog(t, li, 1.6))
    key = ("yami3", int(r // 25))
    if key not in _C:
        lw, lh = 480, 270; sc = W / lw
        yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
        dist = np.sqrt((xx - tx / sc) ** 2 + (yy - ty / sc) ** 2) * sc
        rr = (r // 25) * 25
        al = np.clip((dist - rr) / 300, 0, 1) if rr > 0 else np.ones_like(dist)
        _C[key] = Image.fromarray((al * 255).astype(np.uint8), "L").resize((W, H), Image.BICUBIC)
    sm = _smoke(4)
    off = int((t * 40) % 960)
    smk = Image.new("L", (W, H)); strip = Image.new("L", (1920, 270)); strip.paste(sm, (-off, 0)); strip.paste(sm, (960 - off, 0))
    smk = strip.resize((W, H), Image.BICUBIC)
    alpha = np.asarray(_C[key], np.float32) / 255 * (0.82 + 0.18 * np.asarray(smk, np.float32) / 255) * dark
    blk = np.zeros((H, W, 4), np.uint8); blk[..., 0] = 6; blk[..., 1] = 4; blk[..., 2] = 12
    blk[..., 3] = np.clip(alpha * 250, 0, 255).astype(np.uint8)
    cv.alpha_composite(Image.fromarray(blk, "RGBA"))
    if t >= li:                                                          # 上から差しこむ光の筋と、舞うほこり
        k = min(1, prog(t, li, 0.4)) * dark
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.polygon([(tx - 60, -20), (tx + 60, -20), (tx + 260, ty + 260), (tx - 260, ty + 260)], fill=(255, 240, 190, int(110 * k)))
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))
        dust = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dust); rng = np.random.default_rng(61)
        for i in range(50):
            fy = rng.uniform(0, 1); x = tx + (rng.uniform(-1, 1) * (60 + 200 * fy)) + 20 * math.sin(t * 0.8 + i)
            y = (fy * (ty + 240) + (t - li) * rng.uniform(10, 30)) % (ty + 240)
            rr2 = rng.uniform(1.5, 3.5)
            dd.ellipse((x - rr2, y - rr2, x + rr2, y + rr2), fill=(255, 245, 210, int(200 * k)))
        cv.alpha_composite(dust)
        _rays(cv, tx, ty, 0.5 * math.exp(-(t - li) / 0.9) * dark, (255, 240, 190), 20, 60, 700)
    if bk is not None and bk <= t < bk + 0.15:
        _flash(cv, t, bk, 0.15, (255, 240, 200), 110)


# ---------------------------------------------------------------- 6) GOLDSTORM翔：赤い稲妻が保留に落ちる
def _bolt3(seed, x0, y0, x1, y1, n=10, jit=70):
    rng = np.random.default_rng(seed); pts = [(x0, y0)]
    for i in range(1, n):
        f = i / n
        pts.append((x0 + (x1 - x0) * f + rng.uniform(-jit, jit), y0 + (y1 - y0) * f + rng.uniform(-12, 12)))
    pts.append((x1, y1))
    return pts


def _inazuma3(cv, t, fx):
    strikes = fx["marks"].get("strike", [])[:2]
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    # 嵐の空（上から暗く、雲が流れる）
    if "storm" not in _C:
        yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
        arr = np.zeros((H, W, 4), np.uint8); arr[..., 0] = 20; arr[..., 1] = 10; arr[..., 2] = 24
        arr[..., 3] = (np.clip(1 - yy * 1.1, 0, 1) * 200).astype(np.uint8)
        _C["storm"] = Image.fromarray(arr, "RGBA")
    paste(cv, _C["storm"], (0, 0), a)
    sm = _smoke(9); off = int((t * 60) % 960)
    strip = Image.new("L", (1920, 270)); strip.paste(sm, (-off, 0)); strip.paste(sm, (960 - off, 0))
    cl = strip.resize((W, H), Image.BICUBIC).crop((0, 0, W, 320)).point(lambda v: max(0, v - 110) * 2)
    cloud = Image.new("RGBA", (W, 320), (60, 40, 70, 0)); cloud.putalpha(cl)
    paste(cv, cloud, (0, 0), a)
    hx = [520, 610, 700, 790]; hy = 818
    _pput(cv, _plate(390, 96, (220, 225, 235), 6, 30), 655, hy, a)
    hit = any(t >= s for s in strikes)
    for i, x in enumerate(hx):
        red = hit and i == 3
        b = _ball(26, (255, 70, 60) if red else (120, 170, 255))
        paste(cv, b, (x - b.width / 2, hy - b.height / 2), a)
    if hit:                                                              # 赤い保留のまわりを電気が走る
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for q in range(3):
            an = (t * 7 + q * 2.1) % (2 * math.pi)
            p = _bolt3(int(t * 30) + q, hx[3] + 30 * math.cos(an), hy + 30 * math.sin(an), hx[3] + 60 * math.cos(an + 0.8), hy + 60 * math.sin(an + 0.8), 4, 12)
            d.line(p, fill=(255, 120, 110, int(230 * a)), width=3)
        cv.alpha_composite(lay)
        gl = Image.new("RGBA", (200, 200), (255, 40, 30, 0)); ImageDraw.Draw(gl).ellipse((40, 40, 160, 160), fill=(255, 40, 30, 150))
        paste(cv, gl.filter(ImageFilter.GaussianBlur(20)), (hx[3] - 100, hy - 100), a * (0.7 + 0.3 * math.sin(t * 9)))
    for k, s in enumerate(strikes):
        tl = t - s
        if not -0.05 <= tl < 0.55:
            continue
        v = 1 - prog(tl, 0.12, 0.43)
        main = _bolt3(5 + k, 700 + (k * 160 - 80), -30, hx[3], hy - 26)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.line(main, fill=(255, 40, 40, 255), width=20, joint="curve"); ld.line(main, fill=(255, 240, 240, 255), width=6, joint="curve")
        for b in range(4):                                               # 枝分かれ
            j = 2 + b * 2
            if j < len(main) - 1:
                br = _bolt3(30 + b + k, main[j][0], main[j][1], main[j][0] + (160 if b % 2 else -160), main[j][1] + 180, 5, 30)
                ld.line(br, fill=(255, 80, 70, 220), width=7, joint="curve")
        paste(cv, lay.filter(ImageFilter.GaussianBlur(12)), (0, 0), v); paste(cv, lay, (0, 0), v)
        if 0 <= tl < 0.14:
            cv.alpha_composite(Image.new("RGBA", (W, H), (255, 70, 60, int(120 * (1 - tl / 0.14)))))
        _sparks(cv, hx[3], hy - 26, tl, a, 40, 70 + k, (255, 150, 120), (300, 900), 700, 0.8)
        cv.alpha_composite(fade(_edge((255, 30, 30)), 0.75 * v * a))


# ---------------------------------------------------------------- 7) 冴島鋼牙XX：長い変動（金の時計と歯車）
def _clock_face():
    if "clock" not in _C:
        S = 460; c = S / 2
        m = Image.new("L", (S, S), 0); d = ImageDraw.Draw(m)
        d.ellipse((4, 4, S - 4, S - 4), fill=255); d.ellipse((40, 40, S - 40, S - 40), fill=0)
        for i in range(12):                                              # 外周の飾りの突起
            an = i / 12 * 2 * math.pi
            d.polygon([(c + 200 * math.cos(an - 0.08), c + 200 * math.sin(an - 0.08)), (c + 228 * math.cos(an), c + 228 * math.sin(an)),
                       (c + 200 * math.cos(an + 0.08), c + 200 * math.sin(an + 0.08))], fill=255)
        im = _metal(m, (255, 205, 80), 3)
        face = Image.new("RGBA", (S, S), (0, 0, 0, 0)); fd = ImageDraw.Draw(face)
        fd.ellipse((40, 40, S - 40, S - 40), fill=(22, 18, 14, 245))
        fd.ellipse((60, 60, S - 60, S - 60), outline=(120, 90, 40, 255), width=2)
        for i in range(60):
            an = i / 60 * 2 * math.pi - math.pi / 2; r0 = 170 if i % 5 else 156
            fd.line((c + r0 * math.cos(an), c + r0 * math.sin(an), c + 182 * math.cos(an), c + 182 * math.sin(an)), fill=(230, 190, 110, 255), width=4 if i % 5 == 0 else 2)
        face.alpha_composite(im)
        f = ui.font("bold", 34)
        for i, num in enumerate(("XII", "III", "VI", "IX")):
            an = i * math.pi / 2 - math.pi / 2
            fd = ImageDraw.Draw(face); fd.text((c + 128 * math.cos(an), c + 128 * math.sin(an)), num, font=f, fill=(255, 220, 140, 255), anchor="mm")
        _C["clock"] = face
    return _C["clock"]


def _hand(length, width, color):
    key = ("hand", length, width, color)
    if key not in _C:
        s = length * 2 + 20; c = s / 2
        m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).polygon([(c - width, c + 20), (c + width, c + 20), (c + width * 0.4, c - length), (c, c - length - 14), (c - width * 0.4, c - length)], fill=255)
        _C[key] = _metal(m, color, 1)
    return _C[key]


def _tokei3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.45 * a)
    cx, cy = W / 2, 360
    gear = _fog_parts()["gear"]
    for (dx, dy, sc, sp) in ((-230, -120, 0.55, 8), (240, 90, 0.45, -11)):  # 後ろでゆっくり回る歯車
        gi = gear.resize((int(gear.width * sc), int(gear.height * sc)), Image.BICUBIC).rotate((t - g) * sp, Image.BICUBIC)
        paste(cv, gi, (cx + dx - gi.width / 2, cy + dy - gi.height / 2), 0.8 * a)
    face = _clock_face()
    paste(cv, face, (cx - face.width / 2, cy - face.height / 2), a)
    el = max(0.0, t - g)
    step = math.floor(el / 1.0); frac = ease_out(min(1, (el - step) / 0.1))
    sec = (step + frac) / 60 * 360
    for ln, wd, col, deg in ((110, 9, (60, 40, 20), 300 + sec / 60), (160, 6, (255, 210, 120), 40 + sec / 12), (178, 3, (255, 70, 50), sec)):
        h = _hand(ln, wd, col).rotate(-deg, Image.BICUBIC)
        paste(cv, h, (cx - h.width / 2, cy - h.height / 2), a)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=GOLDC + (int(255 * a),)); cv.alpha_composite(lay)
    dots = "・" * (1 + int(el * 1.5) % 3)
    _mput(cv, "変動中" + dots, 56, cx, cy + 290, a, weight="bold", glow_a=0.35)


# ---------------------------------------------------------------- 8) 真・牙狼：秒速（高速の図柄と集中線）
def _reel_strip():
    if "reel" not in _C:
        f = ui.font("black", 130); h = 170
        im = Image.new("RGBA", (150, h * 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i in range(10):
            d.text((75, h * i + h / 2), str(i), font=f, fill=(255, 236, 170, 255), anchor="mm", stroke_width=5, stroke_fill=(60, 30, 0, 255))
        blur = im.resize((150, h * 10 // 6), Image.BICUBIC).resize((150, h * 10), Image.BICUBIC).filter(ImageFilter.GaussianBlur(4))
        _C["reel"] = (im, blur, h)
    return _C["reel"]


def _byousoku3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.15, 0.5)
    if a <= 0:
        return
    _black(cv, 0.35 * a)
    rng = np.random.default_rng(int(t * 30))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i in range(90):                                                  # 集中線（白と金）
        an = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(360, 560); w = rng.uniform(0.004, 0.014)
        col = (255, 255, 255) if i % 3 else (255, 210, 110)
        ld.polygon([(W / 2 + r0 * math.cos(an - w), 380 + r0 * math.sin(an - w)), (W / 2 + 1500 * math.cos(an), 380 + 1500 * math.sin(an)),
                    (W / 2 + r0 * math.cos(an + w), 380 + r0 * math.sin(an + w))], fill=col + (200,))
    paste(cv, lay, (0, 0), a)
    k = _m(fx, "kore")
    stop = k if k is not None else fx["end"] - 0.6
    strip, blur, h = _reel_strip()
    for i in range(3):
        x = W / 2 + (i - 1) * 210
        _pput(cv, _plate(190, 240, GOLDC, i, 18), x, 360, a)
        st = stop + 0.15 * i
        win = Image.new("RGBA", (150, 190), (0, 0, 0, 0))
        if t < st:
            pos = ((t - g) * 4200 + i * 900) % (h * 10)
            src = blur
            yoff = int(-pos)
            win.paste(src.crop((0, max(0, -yoff), 150, min(h * 10, -yoff + 190))), (0, max(0, yoff)))
            if -yoff + 190 > h * 10:
                rest = -yoff + 190 - h * 10
                win.paste(src.crop((0, 0, 150, rest)), (0, 190 - rest))
            paste(cv, win, (x - 75, 265), a)
        else:
            bounce = 18 * math.exp(-(t - st) / 0.08) * math.cos((t - st) * 40)
            _mput(cv, "7", 150, x, 360 + bounce, a, base=(255, 90, 60))
            _sparks(cv, x, 360, t - st, a, 16, 80 + i, dur=0.5, speed=(200, 600))
    _flash(cv, t, stop + 0.3, 0.15)
    if t >= g:
        kk = ease_out(prog(t, g, 0.25))
        for j in range(4, 0, -1):                                        # 文字の残像
            _mput(cv, "秒速", 110, W / 2 - 60 * j * (1 - kk) - 20 * j, 600, a * 0.12 * (5 - j) * kk, base=(255, 196, 70), glow_a=0)
        _mput(cv, "秒速", 110, W / 2 - 200 * (1 - kk), 600, a * kk, base=(255, 196, 70))


# ---------------------------------------------------------------- 9) 月虹ノ旅人：初代の数字と重なる
def _kasane3(cv, t, fx):
    nw, old = _m(fx, "now", default=fx["start"]), _m(fx, "old")
    a = _env(t, nw - 0.1, fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.5 * a)
    meet = (old + 1.2) if old is not None else None
    m = ease_in_out(prog(t, meet, 0.55)) if meet is not None else 0

    def plaque(x, year, spec, al, border, seed):
        _pput(cv, _plate(540, 300, border, seed, 26), x, 380, al)
        _mput(cv, year, 48, x, 300, al, weight="bold", base=(235, 225, 210), glow_a=0.2)
        _mput(cv, spec, 92, x, 410, al, base=border)
    xr = W / 2 + 300 * (1 - m); xl = W / 2 - 300 * (1 - m)
    plaque(xr, "2021 月虹ノ旅人", "50%・81%", a * ease_out(prog(t, nw, 0.3)) * (1 - m), (150, 200, 255), 1)
    if old is not None and t >= old - 0.05:
        plaque(xl, "2008 初代", "50%・82%", a * ease_out(prog(t, old, 0.3)), GOLDC, 2)
    if meet is not None and t >= meet + 0.55:
        tk = t - meet - 0.55
        _flash(cv, t, meet + 0.55, 0.16)
        _ring(cv, W / 2, 380, 280 + 800 * ease_out(prog(tk, 0, 0.8)), 14, GOLDC, (1 - prog(tk, 0, 0.8)) * a)
        _sparks(cv, W / 2, 380, tk, a, 60, 33, dur=1.0)
        p = math.exp(-tk / 0.6)
        _rays(cv, W / 2, 380, p * a, GOLDC, 26, 280, 900)
        # 「ほぼ同じ」のはんこ（回りながら押される）
        sk = ease_out(prog(tk, 0.15, 0.25))
        if sk > 0:
            if "stamp" not in _C:
                st = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
                sd.ellipse((8, 8, 252, 252), outline=(220, 40, 30, 255), width=12); sd.ellipse((26, 26, 234, 234), outline=(220, 40, 30, 255), width=4)
                sd.text((130, 130), "ほぼ\n同じ", font=ui.font("black", 64), fill=(220, 40, 30, 255), anchor="mm", align="center", spacing=4)
                _C["stamp"] = st
            im = _C["stamp"].rotate(-14 - 40 * (1 - sk), Image.BICUBIC)
            _pput(cv, im, W / 2 + 330, 590, a * sk, 1 + 0.8 * (1 - sk))


# ---------------------------------------------------------------- 10) GOLD IMPACT：扉が閉まって1回転で決着
def _door_half():
    if "door3" not in _C:
        dw = W // 2
        m = Image.new("L", (dw, H), 255)
        steel = _metal(m, (70, 72, 84), 5)
        d = ImageDraw.Draw(steel)
        for y in range(70, H - 40, 160):                                 # 凹んだ板
            d.rectangle((50, y, dw - 70, y + 120), outline=(30, 30, 38, 255), width=4)
            d.rectangle((54, y + 4, dw - 74, y + 116), outline=(120, 124, 140, 255), width=2)
            for x in (66, dw - 86):
                for yy in (y + 14, y + 106):
                    d.ellipse((x - 6, yy - 6, x + 6, yy + 6), fill=(190, 194, 205, 255), outline=(40, 40, 48, 255))
        gm = Image.new("L", (dw, H), 0); ImageDraw.Draw(gm).rectangle((dw - 34, 0, dw, H), fill=255)
        steel.alpha_composite(_metal(gm, GOLDC, 2))                       # 合わせ目の金の縁
        lm = Image.new("L", (dw, H), 0); ImageDraw.Draw(lm).pieslice((dw - 150, H / 2 - 150, dw + 150, H / 2 + 150), 90, 270, fill=255)
        ImageDraw.Draw(lm).pieslice((dw - 96, H / 2 - 96, dw + 96, H / 2 + 96), 90, 270, fill=0)
        steel.alpha_composite(_metal(lm, GOLDC, 4))                       # 錠の半円
        _C["door3"] = (steel, steel.transpose(Image.FLIP_LEFT_RIGHT))
    return _C["door3"]


def _door3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    if t < g:
        return
    close = ease_in_out(prog(t, g, 0.35)) ** 1.5
    opn = ease_in_out(prog(t, fx["end"] - 0.7, 0.6))
    k = close * (1 - opn)
    if k <= 0:
        return
    L, R = _door_half()
    cv.alpha_composite(L, (int(-L.width + L.width * k), 0))
    cv.alpha_composite(R, (int(W - R.width * k), 0))
    shut = g + 0.35
    if t >= shut and opn <= 0:
        tk = t - shut
        p = math.exp(-tk / 0.3)
        _sparks(cv, W / 2, H - 60, tk, 1, 50, 44, (220, 200, 160), (200, 700), 500, 0.9, (math.pi * 1.05, math.pi * 1.95))   # 下で舞う火花
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rectangle((W / 2 - 3, 0, W / 2 + 3, H), fill=(255, 245, 200, int(255 * min(1, 0.4 + p))))
        cv.alpha_composite(lay)
        cv.alpha_composite(fade(_edge(GOLDC), 0.6 * p))
        lk = ease_out(prog(tk, 0.15, 0.3))                               # 錠の中心に光る玉がはまる
        if lk > 0:
            gm = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); ImageDraw.Draw(gm).ellipse((40, 40, 180, 180), fill=(255, 220, 120, 255))
            paste(cv, gm.filter(ImageFilter.GaussianBlur(18)), (W / 2 - 110, H / 2 - 110), lk)
            _mput(cv, "1", 120, W / 2, H / 2, lk, 1 + 0.5 * (1 - lk), base=(255, 236, 170))
        glow = ease_out(prog(tk, 0.6, 0.5))
        if glow > 0:                                                     # 合わせ目から光が漏れる
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rectangle((W / 2 - 50 * glow, 0, W / 2 + 50 * glow, H), fill=(255, 235, 160, int(210 * glow)))
            cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(26)))
            _rays(cv, W / 2, H / 2, 0.4 * glow, GOLDC, 24, 150, 900)


# ---------------------------------------------------------------- 11) 牙狼11：光の枠（V-LIGHT）
def _vlight3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g, fx["end"] + 0.6, 0.05, 0.6)
    if a <= 0:
        return
    k = ease_in_out(prog(t, g, 1.0))
    per = 2 * (W + H)

    def pt(s):
        s = (s + W / 2) % per
        if s < W: return (s, 26)
        s -= W
        if s < H: return (W - 26, s)
        s -= H
        if s < W: return (W - s, H - 26)
        return (26, H - (s - W))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    heads = []
    for side in (1, -1):
        pts = [pt(side * per / 2 * k * i / 60) for i in range(61)]
        ld.line(pts, fill=(255, 245, 210, 255), width=24, joint="curve")
        heads.append(pts[-1])
    g2 = lay.filter(ImageFilter.GaussianBlur(18))
    tint = Image.new("RGBA", (W, H), GOLDC + (0,)); tint.putalpha(g2.getchannel("A"))
    paste(cv, tint, (0, 0), a); paste(cv, tint, (0, 0), a * 0.6); paste(cv, lay, (0, 0), a)
    for j, (hx, hy) in enumerate(heads):                                 # 先頭の光の玉と、こぼれる粒
        if k < 1:
            gl = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((40, 40, 120, 120), fill=(255, 255, 240, 255))
            paste(cv, gl.filter(ImageFilter.GaussianBlur(14)), (hx - 80, hy - 80), a)
            _sparks(cv, hx, hy, (t - g) % 0.3, a, 10, int(t * 20) + j, dur=0.3, speed=(100, 400), grav=300)
    if k >= 1:                                                           # 一周したら：枠のLEDが順に走り、中央に V の紋章
        tk = t - g - 1.0
        cv.alpha_composite(fade(_edge(GOLDC), 0.6 * a * math.exp(-tk / 0.9)))
        led = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(led)
        n = 48
        for i in range(n):
            x, y = pt(per * i / n)
            on = ((i - tk * 30) % 8) < 2
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 250, 220, int((255 if on else 90) * a)))
        cv.alpha_composite(led)
        sk = ease_out(prog(tk, 0, 0.25))
        _mput(cv, "V", 230, W / 2, 380, a * sk * (1 - prog(tk, 2.0, 0.5)), 1 + 0.6 * (1 - sk), base=(255, 210, 100))
        _ring(cv, W / 2, 380, 150 + 600 * ease_out(prog(tk, 0, 0.7)), 12, GOLDC, (1 - prog(tk, 0, 0.7)) * a)
        _flash(cv, t, g + 1.0, 0.12)


# ---------------------------------------------------------------- 12) 3000LT：カウントアップと玉の雨
def _count3000_3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.2, 0.5)
    if a <= 0:
        return
    _black(cv, 0.5 * a)
    dur = 1.6
    k = ease_out(prog(t, g, dur))
    rng = np.random.default_rng(12)
    for i in range(70):                                                  # 玉の雨
        x = rng.uniform(80, W - 80); v = rng.uniform(700, 1300); ph = rng.uniform(0, 1.2); r = int(rng.uniform(12, 20))
        tt = (t - g + ph) % 1.2
        y = -40 + v * tt
        if y < H:
            b = _ball(r)
            paste(cv, b, (x - b.width / 2, y - b.height / 2), a * min(1, (t - g + 0.3) * 3) * (0.85 if t < g + dur else 0.5))
    n = int(round(3000 * k / 10) * 10)
    done = g + dur
    s = 1.0 + (0.22 * math.exp(-(t - done) / 0.2) if t >= done else 0)
    _pput(cv, _plate(900, 280, GOLDC, 7, 30), W / 2, 370, a)
    _mnum(cv, f"{n:,}", 190, W / 2 - 40, 370, a, s, base=(255, 230, 150))
    _mput(cv, "個", 90, W / 2 + 330, 400, a * k, base=(255, 230, 150))
    if t >= done:
        tk = t - done
        _flash(cv, t, done, 0.15)
        _ring(cv, W / 2, 370, 300 + 900 * ease_out(prog(tk, 0, 0.8)), 16, GOLDC, (1 - prog(tk, 0, 0.8)) * a)
        _sparks(cv, W / 2, 370, tk, a, 80, 14, dur=1.2)
        _rays(cv, W / 2, 370, math.exp(-tk / 0.6) * a, GOLDC, 30, 300, 1000)
        cv.alpha_composite(fade(_edge(GOLDC), 0.6 * math.exp(-tk / 0.8) * a))


# ---------------------------------------------------------------- 13) 牙狼12：極限バトル 1500 vs 7500
def _kyokugen3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    a = _env(t, g - 0.1, fx["end"], 0.25, 0.5)
    if a <= 0:
        return
    _black(cv, 0.6 * a)
    win, lose = _m(fx, "win"), _m(fx, "lose")
    stop = win if win is not None else g + 2.0
    _mput(cv, "極限バトル", 96, W / 2, 170, a * ease_out(prog(t, g, 0.25)), 1 + 0.3 * (1 - ease_out(prog(t, g, 0.2))), base=(255, 120, 70))
    if t < stop:
        sel = int((t - g) * (11 - 7 * prog(t, g, max(0.1, stop - g)))) % 2
    else:
        sel = 1
    xs = (W / 2 - 330, W / 2 + 330)
    for i, (txt, x) in enumerate((("1500", xs[0]), ("7500", xs[1]))):
        on = sel == i
        if t >= stop and i == 0:                                         # 負けた側は割れて落ちる
            tk = t - stop
            if tk > 1.2:
                continue
            for q, (dx, dy, rot) in enumerate(((-1, -1, -20), (1, -1, 15), (-1, 1, 25), (1, 1, -10))):
                part = _plate(440, 260, (150, 150, 160), 2, 24).crop((0 if dx < 0 else 220, 0 if dy < 0 else 130, 220 if dx < 0 else 440, 130 if dy < 0 else 260)).rotate(rot * tk * 3, Image.BICUBIC, expand=True)
                paste(cv, part, (x + dx * (110 + 200 * tk) - part.width / 2, 400 + dy * 65 + 900 * tk * tk - part.height / 2), a * (1 - tk / 1.2))
            continue
        sc = 1.0
        if t >= stop and i == 1:
            sc = 1.18 + 0.2 * math.exp(-(t - stop) / 0.2)
        border = (255, 210, 90) if on else (130, 130, 140)
        _pput(cv, _plate(440, 260, border, 1 + i, 24), x, 400, a * (1 if on or t < stop else 0.5), sc)
        _mput(cv, txt, 140, x, 400, a * (1 if on else 0.45), sc, base=(255, 230, 150) if on else (170, 170, 180), glow_a=0.8 if on else 0.1)
    if t < stop:                                                         # 2枚の間を走る電撃
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for q in range(2):
            p = _bolt3(int(t * 24) + q * 7, xs[0] + 220, 400 + q * 20 - 10, xs[1] - 220, 400 - q * 20 + 10, 8, 26)
            d.line(p, fill=(255, 120, 80, int(230 * a)), width=5)
        cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2))); cv.alpha_composite(lay)
        _mput(cv, "VS", 90, W / 2, 400, a, base=(255, 90, 60))
    else:
        tk = t - stop
        _flash(cv, t, stop, 0.15)
        _sparks(cv, xs[1], 400, tk, a, 70, 52, dur=1.1)
        _rays(cv, xs[1], 400, math.exp(-tk / 0.6) * a, GOLDC, 28, 240, 1000)
        _ring(cv, xs[1], 400, 260 + 700 * ease_out(prog(tk, 0, 0.7)), 14, GOLDC, (1 - prog(tk, 0, 0.7)) * a)
    if lose is not None and t >= lose:
        _mput(cv, "勝てば7500 ／ 負けても1500　約50%", 52, W / 2, 640, a * ease_out(prog(t, lose, 0.3)), weight="bold", base=(240, 230, 210), glow_a=0.2)


# ---------------------------------------------------------------- 14) 魔戒BURST：力が集まって弾ける
def _shards():
    if "shards" not in _C:
        out = []; rng = np.random.default_rng(77)
        for i in range(8):
            s = 70; m = Image.new("L", (s, s), 0)
            pts = [(rng.uniform(0, s), rng.uniform(0, s * 0.3)), (rng.uniform(s * 0.6, s), rng.uniform(s * 0.4, s)), (rng.uniform(0, s * 0.4), rng.uniform(s * 0.6, s))]
            ImageDraw.Draw(m).polygon(pts, fill=255)
            out.append(_metal(m, (255, 80, 50) if i % 3 == 0 else GOLDC, i))
        _C["shards"] = out
    return _C["shards"]


def _burst3(cv, t, fx):
    g = _m(fx, "go", default=fx["start"])
    if t < g - 0.8:
        return
    a = _env(t, g - 0.8, fx["end"], 0.3, 0.5)
    cy = 380
    tl = t - g
    _black(cv, 0.45 * a)
    if tl < 0:                                                           # 弾ける前：粒が集まり、輪が縮む
        k = ease_in_out(prog(tl, -0.8, 0.8))
        sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sp); rng = np.random.default_rng(5)
        for i in range(80):
            an = rng.uniform(0, 2 * math.pi); r = rng.uniform(250, 900) * (1 - k)
            x, y = W / 2 + r * math.cos(an), cy + r * math.sin(an); s = rng.uniform(2, 5)
            d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 150, 90, int(240 * k)))
        cv.alpha_composite(sp)
        _ring(cv, W / 2, cy, 380 * (1 - k) + 20, 8, (255, 200, 150), k * a)
        gl = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((90, 90, 210, 210), fill=(255, 210, 160, 255))
        paste(cv, gl.filter(ImageFilter.GaussianBlur(30)), (W / 2 - 150, cy - 150), k * a)
        return
    _flash(cv, t, g, 0.2, (255, 255, 255), 220)
    if "burstlay" not in _C:                                             # 放射状の爆発の模様
        lw, lh = 480, 270; yy, xx = np.mgrid[0:lh, 0:lw].astype(np.float32)
        ang = np.arctan2(yy - lh * cy / H, xx - lw / 2); dist = np.sqrt((xx - lw / 2) ** 2 + (yy - lh * cy / H) ** 2) / 200
        rays = 0.5 + 0.5 * np.sin(ang * 23) * np.sin(ang * 7 + 1)
        al = np.clip((1 - dist) * (0.6 + 0.6 * rays), 0, 1)
        arr = np.zeros((lh, lw, 4), np.uint8); arr[..., 0] = 255; arr[..., 1] = (120 + 120 * (1 - dist)).clip(60, 240).astype(np.uint8); arr[..., 2] = 60
        arr[..., 3] = (al * 255).astype(np.uint8)
        _C["burstlay"] = Image.fromarray(arr, "RGBA").resize((W, H), Image.BICUBIC)
    sc = 0.3 + 1.4 * ease_out(prog(tl, 0, 0.5))
    bl = _C["burstlay"]
    im = bl.resize((int(W * sc), int(H * sc)), Image.BICUBIC)
    paste(cv, im, (W / 2 - im.width / 2, cy - im.height * cy / H), a * (1 - prog(tl, 0.3, 0.9)))
    for i in range(3):
        _ring(cv, W / 2, cy, 80 + 1500 * ease_out(prog(tl, 0.08 * i, 0.9)), 22 - 6 * i, (255, 120, 60) if i % 2 else (255, 220, 150), (1 - prog(tl, 0.08 * i, 0.9)) * a, 1.0, 3)
    rng = np.random.default_rng(11)
    for i, sh in enumerate(_shards() * 4):                               # 金属の破片
        an = rng.uniform(0, 2 * math.pi); v = rng.uniform(500, 1500)
        r = v * ease_out(min(1, tl / 1.3))
        x, y = W / 2 + r * math.cos(an), cy + r * math.sin(an) + 200 * tl * tl
        im2 = sh.rotate(tl * rng.uniform(200, 700), Image.BICUBIC, expand=True)
        paste(cv, im2, (x - im2.width / 2, y - im2.height / 2), a * (1 - prog(tl, 0.7, 0.8)))
    _sparks(cv, W / 2, cy, tl, a, 90, 19, (255, 190, 120), (700, 1800), 300, 1.2)
    k = 1 - ease_out(prog(tl, 0, 0.18))
    _mput(cv, "BURST", 200, W / 2, cy, a * (1 - prog(tl, 1.8, 0.5)), 1 + 0.5 * k, base=(255, 110, 70))
    cv.alpha_composite(fade(_edge((255, 60, 40)), 0.7 * a * math.exp(-tl / 0.7)))


# ---------------------------------------------------------------- 牙狼回 v3：章の切り替え
COLD = (120, 160, 220)


def _tenraku(cv, t, fx):
    """転落：金の縁が消え、金の破片が下へ落ちる。冷たい青の幕と「転落」の鋼の文字が沈む"""
    g = _m(fx, "go", default=fx["start"])
    if t < g - 0.1:
        return
    tl = t - g
    a = 1 - ease_in_out(prog(t, fx["end"] + 0.2, 0.7))
    cv.alpha_composite(fade(_edge(GOLDC), 0.6 * a * math.exp(-tl / 0.25)))          # 一瞬だけ金→すぐ消える
    cv.alpha_composite(fade(_edge((20, 40, 80)), 0.85 * a * ease_out(prog(tl, 0.1, 0.8))))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = np.random.default_rng(41)
    for i in range(46):                                                   # 金の破片が落ちて、色が抜けていく
        x = rng.uniform(80, W - 80); y0 = rng.uniform(-200, 380); v = rng.uniform(260, 620); sz = rng.uniform(8, 24)
        y = y0 + v * tl + 420 * tl * tl
        if y > H + 40:
            continue
        cool = min(1, tl / 1.4)
        col = tuple(int(GOLDC[j] * (1 - cool) + (150, 160, 175)[j] * cool) for j in range(3))
        an = rng.uniform(0, math.pi) + tl * rng.uniform(2, 6)
        pts = [(x + sz * math.cos(an + q), y + sz * 0.6 * math.sin(an + q)) for q in (0, 2.1, 4.0)]
        d.polygon(pts, fill=col + (int(230 * a * (1 - prog(tl, 1.6, 0.8))),))
    cv.alpha_composite(lay)
    sink = 40 * ease_in_out(prog(tl, 0.2, 1.6))
    _mput(cv, "転落", 210, W / 2, 360 + sink, a * ease_out(prog(tl, 0, 0.3)) * (1 - prog(tl, 2.2, 0.6)), 1.12 - 0.12 * ease_out(prog(tl, 0, 0.3)), base=COLD, glow_a=0.5)


def _fukkatsu(cv, t, fx):
    """復活：下から金と赤の光が立ちのぼり、「復活」の金の文字が赤くにじんで現れる"""
    g = _m(fx, "go", default=fx["start"])
    if t < g - 0.3:
        return
    tl = t - g
    a = 1 - ease_in_out(prog(t, fx["end"] + 0.3, 0.7))
    k = ease_out(prog(tl, -0.3, 0.5))
    _rays(cv, W / 2, H + 60, k * a * (0.6 + 0.4 * math.exp(-max(tl, 0) / 1.2)), GOLDC, 28, 120, 1300)
    _rays(cv, W / 2, H + 60, 0.5 * k * a, (230, 50, 40), 14, 160, 1100)
    _sparks(cv, W / 2, 380, tl, a, 80, 29, (255, 210, 120), (500, 1500), 380, 1.3)
    _sparks(cv, W / 2, 380, tl, a, 40, 31, (255, 90, 60), (400, 1200), 380, 1.2)
    sc = 1 + 0.35 * (1 - ease_out(prog(tl, 0, 0.22)))
    _mput(cv, "復活", 220, W / 2, 360, a * ease_out(prog(tl, 0, 0.18)) * (1 - prog(tl, 2.4, 0.6)), sc, glow_a=0.8)
    cv.alpha_composite(fade(_edge((230, 60, 40)), 0.55 * a * k))
    cv.alpha_composite(fade(_edge(GOLDC), 0.35 * a * math.exp(-max(tl, 0) / 0.8)))


# ---------------------------------------------------------------- ニュース第2回：4カテゴリ・通常時フラグ・保留4つ（図解のアニメ）
LV_COL = [(90, 190, 255), (90, 220, 150), (255, 190, 70), (240, 80, 70)]
LV_NAME = ["スーパーライト", "ライト", "ミドル", "ハイ"]


def _lv_bars(n, col, size=120):
    """電波の強さのような4本の棒（n 本だけ点く）。公式ロゴとは別のオリジナル"""
    key = ("lvb", n, col, size)
    if key not in _C:
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        bw = size / 4 - 8
        for i in range(4):
            h = size * (0.3 + 0.7 * (i + 1) / 4)
            x = i * (bw + 8) + 4
            on = i < n
            d.rounded_rectangle((x, size - h, x + bw, size - 2), 5, fill=col + (255,) if on else (255, 255, 255, 40))
        _C[key] = im
    return _C[key]


def _lvmeter(cv, t, fx):
    """Lv.1〜Lv.4：言葉に合わせて4枚の札が左から立ち上がり、下のメーターが伸びる"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.55 * a)
    marks = [_m(fx, f"l{i + 1}", default=fx["start"] + 0.6 * i) for i in range(4)]
    cy = 400
    gx0, gx1, gy = 300, W - 300, 700
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((gx0, gy - 10, gx1, gy + 10), 10, fill=(255, 255, 255, 50))
    lit = sum(1 for m in marks if t >= m)
    if lit:
        tl = t - marks[lit - 1]
        frac = (lit - 1 + ease_out(prog(tl, 0, 0.35))) / 4
        col = LV_COL[lit - 1]
        d.rounded_rectangle((gx0, gy - 10, gx0 + (gx1 - gx0) * frac, gy + 10), 10, fill=col + (255,))
    cv.alpha_composite(fade(lay, a))
    for i, m in enumerate(marks):
        tl = t - m
        if tl < -0.05:
            continue
        k = ease_out(prog(tl, 0, 0.35))
        cx = W * (0.2 + 0.2 * i)
        col = LV_COL[i]
        cur = lit - 1 == i
        _pput(cv, _plate(330, 380, border=col, seed=i + 5), cx, cy + 50 * (1 - k), a * k)
        _mput(cv, f"Lv.{i + 1}", 92, cx, cy - 105 + 50 * (1 - k), a * k, base=col, glow_a=0.8 if cur else 0.3)
        _pput(cv, _lv_bars(i + 1, col), cx, cy + 25 + 50 * (1 - k), a * k)
        f = ui.font("black", 40 if len(LV_NAME[i]) > 4 else 50)
        tw = int(ui.text_w(LV_NAME[i], f)) + 20
        tim = Image.new("RGBA", (tw, 70), (0, 0, 0, 0))
        ImageDraw.Draw(tim).text((tw / 2, 35), LV_NAME[i], font=f, fill=(255, 255, 255, 255), anchor="mm")
        _pput(cv, tim, cx, cy + 135 + 50 * (1 - k), a * k)
        if cur:
            _ring(cv, cx, cy + 20, 180 + 140 * ease_out(prog(tl, 0, 0.6)), 6, col, a * (1 - prog(tl, 0, 0.6)), 1.15)
    l4 = marks[3]
    if t >= l4:
        _sparks(cv, W * 0.8, cy - 60, t - l4, a, 60, 41, (255, 150, 110), (400, 1100), 500, 1.1)
        cv.alpha_composite(fade(_edge(LV_COL[3]), 0.45 * a * math.exp(-(t - l4) / 0.8)))


def _flag_icon(col, size=90):
    key = ("flag", col, size)
    if key not in _C:
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle((size * 0.18, size * 0.08, size * 0.24, size * 0.95), fill=(235, 235, 240, 255))
        d.polygon([(size * 0.24, size * 0.1), (size * 0.92, size * 0.28), (size * 0.24, size * 0.5)], fill=col + (255,))
        _C[key] = im
    return _C[key]


def _flag(cv, t, fx):
    """通常時フラグ：1つだった「通常時」の箱が3つの部屋に分かれ、きっかけで旗が立ち、玉が隣の部屋へ移る"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.55 * a)
    go = _m(fx, "go", default=fx["start"] + 0.5)
    ks = fx["marks"].get("k", [])[:3]
    mv = _m(fx, "move", default=fx["end"] - 1.0)
    sp = ease_in_out(prog(t, go, 0.7))           # 0＝1つの箱、1＝3部屋
    cy, bw, bh = 400, 420, 300
    names = ["通常A", "通常B", "チャンス"]
    cols = [(150, 170, 200), (150, 170, 200), (255, 190, 70)]
    xs = [W / 2 + (i - 1) * (bw + 60) * sp for i in range(3)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if sp < 0.02:
        d.rounded_rectangle((W / 2 - bw / 2 - 60, cy - bh / 2, W / 2 + bw / 2 + 60, cy + bh / 2), 26, fill=(20, 26, 36, 235), outline=(150, 170, 200, 255), width=4)
        d.text((W / 2, cy), "通常時", font=ui.font("black", 80), fill=(255, 255, 255, 255), anchor="mm")
    else:
        for i in range(3):
            x = xs[i]
            hot = i == 2 and t >= mv
            d.rounded_rectangle((x - bw / 2, cy - bh / 2, x + bw / 2, cy + bh / 2), 26, fill=(20, 26, 36, 235),
                                outline=cols[i] + (255,), width=6 if hot else 4)
            d.text((x, cy - 70), names[i], font=ui.font("black", 64), fill=cols[i] + (int(255 * sp),), anchor="mm")
        for i in range(2):
            ax = (xs[i] + xs[i + 1]) / 2
            d.polygon([(ax - 16, cy - 20), (ax + 16, cy), (ax - 16, cy + 20)], fill=(255, 255, 255, int(200 * sp)))
    cv.alpha_composite(fade(lay, a))
    # 玉（今いる状態）：通常A → きっかけで通常B → 「状態が移る」でチャンスへ
    room, tb = 0, None
    if ks and t >= ks[0] + 0.3:
        room, tb = 1, ks[0] + 0.3
    if t >= mv:
        room, tb = 2, mv
    prev = max(0, room - 1)
    kk = ease_in_out(prog(t, tb, 0.45)) if tb is not None else 1
    bx = xs[prev] + (xs[room] - xs[prev]) * kk
    by = cy + 50 - 90 * math.sin(math.pi * kk) * (1 if tb is not None and kk < 1 else 0)
    _pput(cv, _ball(30, (255, 220, 120) if room == 2 else None), bx, by, a)
    for j, kt in enumerate(ks):
        tl = t - kt
        if tl < 0:
            continue
        kf = ease_out_back(min(1, tl / 0.35)) if tl < 0.35 else 1
        fxp = W / 2 + (j - 1) * 260
        _pput(cv, _flag_icon((255, 190, 70)), fxp, 680 + 30 * (1 - kf), a * min(1, tl / 0.2))
        lab = ["回転数", "チャンス目", "RUSH終了"][j]
        f = ui.font("bold", 34); tw = int(ui.text_w(lab, f)) + 20
        tim = Image.new("RGBA", (tw, 50), (0, 0, 0, 0)); ImageDraw.Draw(tim).text((tw / 2, 25), lab, font=f, fill=(255, 255, 255, 255), anchor="mm")
        _pput(cv, tim, fxp, 760, a * min(1, tl / 0.2))
    if t >= mv:
        tl = t - mv
        _ring(cv, xs[2], cy, 230 + 160 * ease_out(prog(tl, 0, 0.6)), 6, (255, 190, 70), a * (1 - prog(tl, 0, 0.6)), 0.75)
        cv.alpha_composite(fade(_edge((255, 190, 70)), 0.35 * a * math.exp(-tl / 0.8)))


def _hold4(cv, t, fx):
    """保留4つ：4つの保留ランプが点いて1つずつ消える →「やめどき」の札 → 札に「？」がかかる → 次の人が当てる"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.5 * a)
    h = _m(fx, "h", default=fx["start"] + 0.4)
    ym = _m(fx, "yame", default=h + 1.4)
    na = _m(fx, "nai", default=ym + 1.2)
    nx = _m(fx, "next")
    cy = 330
    gap = 150
    # 保留：h で4つ点灯 → ym の手前までに右から1つずつ消化
    span = max(0.6, ym - h - 0.5)
    for i in range(4):
        x = W / 2 + (i - 1.5) * gap
        on_k = ease_out(prog(t, h + 0.15 * i, 0.2))
        off_t = h + 0.6 + span * i / 4
        off_k = ease_in_out(prog(t, off_t, 0.25))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse((x - 52, cy - 52, x + 52, cy + 52), outline=(255, 255, 255, 110), width=4)
        cv.alpha_composite(fade(lay, a))
        lit = on_k * (1 - off_k)
        if lit > 0:
            _pput(cv, _ball(44, (120, 200, 255)), x, cy, a * lit, 1 + 0.15 * (1 - on_k))
    # 「やめどき」の札
    if t >= ym - 0.1:
        tl = t - ym
        k = ease_out_back(min(1, max(0, tl) / 0.4))
        _pput(cv, _plate(560, 150, border=(110, 220, 150), seed=12), W / 2, 560, a * min(1, max(0, tl + 0.1) / 0.2), 0.8 + 0.2 * k)
        _mput(cv, "ここでやめどき", 66, W / 2, 560, a * min(1, max(0, tl + 0.1) / 0.2), 0.8 + 0.2 * k, base=(140, 240, 170), glow_a=0.4)
    # 「？」がかかる（やめどきが見えにくくなる）
    if t >= na:
        tl = t - na
        kq = ease_out(prog(tl, 0, 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((W / 2 - 300, 470, W / 2 + 300, 650), 24, fill=(30, 30, 40, int(200 * kq)))
        cv.alpha_composite(fade(lay.filter(ImageFilter.GaussianBlur(6)), a))
        _mput(cv, "？", 190, W / 2, 560 - 20 * (1 - kq), a * kq, 1.3 - 0.3 * kq, base=(255, 255, 255), glow_a=0.6)
    # 次の人が当てる
    if nx is not None and t >= nx:
        tl = t - nx
        k = ease_out_back(min(1, tl / 0.3))
        _sparks(cv, W / 2, cy, tl, a, 60, 47, (255, 220, 120), (500, 1300), 500, 1.1)
        _mput(cv, "次の人が当たり", 96, W / 2, cy, a * min(1, tl / 0.15), 0.7 + 0.3 * k, glow_a=0.8)
        cv.alpha_composite(fade(_edge(GOLDC), 0.4 * a * math.exp(-tl / 0.7)))


# ---------------------------------------------------------------- ニュース第3回：三店方式・自家買い・19年ぶり（図解のアニメ）
HALL_C = (90, 170, 255)
KOKAN_C = (255, 190, 70)
TONYA_C = (120, 220, 160)
KYAKU_C = (235, 235, 245)


def _node(label, sub, col, w=300, h=150):
    """図の箱（名前＋小さい説明）。会社ごとに色を分ける"""
    key = ("node", label, sub, col, w, h)
    if key not in _C:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 26, fill=(18, 22, 32, 238), outline=col + (255,), width=5)
        d.text((w / 2, h / 2 - (18 if sub else 0)), label, font=ui.font("black", 58), fill=col + (255,), anchor="mm")
        if sub:
            d.text((w / 2, h / 2 + 40), sub, font=ui.font("bold", 26), fill=(220, 225, 235, 255), anchor="mm")
        _C[key] = im
    return _C[key]


def _keihin(size=64, col=(250, 214, 110)):
    """特殊景品のアイコン（小さいケース。実在の景品の絵柄は描かない）"""
    key = ("keihin", size, col)
    if key not in _C:
        im = Image.new("RGBA", (size, int(size * 0.72)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        w, h = im.size
        d.rounded_rectangle((2, 2, w - 3, h - 3), 8, fill=col + (255,), outline=(120, 80, 10, 255), width=3)
        d.rectangle((w * 0.38, 4, w * 0.62, h - 5), fill=(255, 245, 210, 200))
        _C[key] = im
    return _C[key]


def _coin(size=54):
    key = ("coin", size)
    if key not in _C:
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((2, 2, size - 3, size - 3), fill=(255, 225, 120, 255), outline=(150, 100, 20, 255), width=3)
        d.text((size / 2, size / 2 + 1), "円", font=ui.font("black", int(size * 0.5)), fill=(120, 70, 0, 255), anchor="mm")
        _C[key] = im
    return _C[key]


def _arrow(d, p0, p1, col, al, width=6, frac=1.0, dash=False):
    x0, y0 = p0; x1, y1 = p1
    xe, ye = x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac
    if dash:
        n = 14
        for i in range(n):
            f0, f1 = i / n, (i + 0.55) / n
            if f0 > frac:
                break
            f1 = min(f1, frac)
            d.line((x0 + (x1 - x0) * f0, y0 + (y1 - y0) * f0, x0 + (x1 - x0) * f1, y0 + (y1 - y0) * f1), fill=col + (int(255 * al),), width=width)
    else:
        d.line((x0, y0, xe, ye), fill=col + (int(255 * al),), width=width)
    if frac > 0.95:
        an = math.atan2(y1 - y0, x1 - x0)
        pts = [(xe, ye), (xe - 26 * math.cos(an - 0.45), ye - 26 * math.sin(an - 0.45)), (xe - 26 * math.cos(an + 0.45), ye - 26 * math.sin(an + 0.45))]
        d.polygon(pts, fill=col + (int(255 * al),))


def _santen(cv, t, fx):
    """三店方式：ホール→客→交換所→問屋→ホール。景品が言葉に合わせて一周し、交換所から客へお金が渡る。会社ごとに枠の色を分ける"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.6 * a)
    s0 = fx["start"]
    m_hall = _m(fx, "hall", default=s0 + 0.2)
    m_kyaku = _m(fx, "kyaku", default=m_hall + 1.2)
    m_kokan = _m(fx, "kokan", default=m_kyaku + 1.0)
    m_tonya = _m(fx, "tonya", default=m_kokan + 1.5)
    m_back = _m(fx, "back", default=m_tonya + 1.2)
    m_loop = _m(fx, "loop")
    cy = 450
    P = {"hall": (W / 2 - 520, cy), "kyaku": (W / 2, cy - 215), "kokan": (W / 2 + 520, cy), "tonya": (W / 2, cy + 205)}
    order = [("hall", "ホール", "パチンコ店", HALL_C, m_hall - 0.1), ("kyaku", "客", "", KYAKU_C, m_hall + 0.3),
             ("kokan", "交換所", "別の会社", KOKAN_C, m_kokan - 0.3), ("tonya", "問屋", "別の会社", TONYA_C, m_tonya - 0.3)]
    # 矢印（景品の道）
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    legs = [("hall", "kyaku", m_hall), ("kyaku", "kokan", m_kokan), ("kokan", "tonya", m_tonya), ("tonya", "hall", m_back)]
    def edge_pts(p, q, cut=135):
        (x0, y0), (x1, y1) = P[p], P[q]; L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        return (x0 + ux * cut, y0 + uy * cut * 0.75), (x1 - ux * cut, y1 - uy * cut * 0.75)
    lp = 0 if m_loop is None else ease_out(prog(t, m_loop, 0.5))
    for p, q, mt in legs:
        k = ease_out(prog(t, mt, 0.45))
        if k > 0:
            p0, p1 = edge_pts(p, q)
            col = tuple(int(c * (1 - lp) + KOKAN_C[i] * lp) for i, c in enumerate((200, 205, 220)))
            _arrow(d, p0, p1, col, 0.9, int(6 + 3 * lp), k)
    cv.alpha_composite(fade(lay, a))
    for key, lab, sub, col, mt in order:
        k = ease_out_back(min(1, max(0, (t - mt) / 0.4)))
        if t < mt:
            continue
        x, y = P[key]
        _pput(cv, _node(lab, sub, col, 300 if key != "kyaku" else 220, 150 if sub else 120), x, y + 20 * (1 - k), a * min(1, (t - mt) / 0.25), 0.85 + 0.15 * k)
    # 景品がたどる（今の区間）
    for i, (p, q, mt) in enumerate(legs):
        nxt = legs[i + 1][2] if i + 1 < len(legs) else (m_loop if m_loop else fx["end"])
        if mt <= t < nxt + 0.4:
            kk = ease_in_out(prog(t, mt, 0.7))
            (x0, y0), (x1, y1) = P[p], P[q]
            bx, by = x0 + (x1 - x0) * kk, y0 + (y1 - y0) * kk - 60 * math.sin(math.pi * kk) - 105   # 箱の上に乗せて名前を隠さない
            _pput(cv, _keihin(70), bx, by, a)
            break
    # 交換所 → 客：お金（ここで換金される）
    if t >= m_kokan + 0.5:
        kk = ease_in_out(prog(t, m_kokan + 0.5, 0.7))
        (x0, y0), (x1, y1) = P["kokan"], P["kyaku"]
        bx, by = x0 + (x1 - x0) * kk + 40, y0 + (y1 - y0) * kk + 50 * math.sin(math.pi * kk) + 95
        fa = 1 - prog(t, m_kokan + 1.6, 0.4)
        _pput(cv, _coin(58), bx, by, a * fa)
    # ぐるっと一周：中央に「別々の会社が3つ」
    if m_loop is not None and t >= m_loop:
        tl = t - m_loop
        _ring(cv, W / 2, cy, 300 + 60 * ease_out(prog(tl, 0, 0.6)), 6, KOKAN_C, a * (1 - prog(tl, 0, 0.8)), 0.62)
        _mput(cv, "一周", 110, W / 2, cy, a * ease_out(prog(tl, 0, 0.3)), 1.2 - 0.2 * ease_out(prog(tl, 0, 0.3)), base=KOKAN_C, glow_a=0.6)


def _jikagai(cv, t, fx):
    """自家買い：左にホール、右に「別会社」の看板の交換所。間に壁（点線）。「中身」で看板の板がはがれて、中が店と同じ色になり、壁を越えてつながる"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.6 * a)
    s0 = fx["start"]
    m_name = _m(fx, "name", default=s0 + 0.3)
    m_naka = _m(fx, "naka", default=m_name + 1.2)
    m_kan = _m(fx, "kanban")
    m_okane = _m(fx, "okane")
    cy = 420
    hx, kx = W / 2 - 380, W / 2 + 380
    reveal = ease_in_out(prog(t, m_naka, 0.6))
    # 建物
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, col, wd in ((hx, HALL_C, 420), (kx, KOKAN_C, 300)):
        top = cy - 170
        d.rounded_rectangle((x - wd / 2, top, x + wd / 2, cy + 180), 20, fill=(20, 26, 38, 240), outline=col + (255,), width=5)
    # 交換所の中身：店の色がにじみ出る
    if reveal > 0:
        d.rounded_rectangle((kx - 130, cy - 100, kx + 130, cy + 160), 14, fill=HALL_C + (int(150 * reveal),))
    # 間の壁（別会社の線）→ 中身が見えたら、店と交換所をつなぐ太い帯
    wall_a = 1 - reveal
    for i in range(10):
        y0 = cy - 180 + i * 38
        d.line((W / 2, y0, W / 2, y0 + 22), fill=(230, 230, 240, int(220 * wall_a)), width=6)
    if reveal > 0:
        d.rounded_rectangle((hx + 200, cy + 40, hx + 200 + (kx - 140 - hx - 200) * reveal, cy + 90), 20, fill=HALL_C + (230,))
    cv.alpha_composite(fade(lay, a))
    _mput(cv, "ホール", 76, hx, cy - 110, a, base=HALL_C, glow_a=0.4)
    d2 = ImageDraw.Draw(cv)
    # 看板「別会社」（中身が見えると傾いて落ちる）
    if t >= m_name - 0.2:
        k = ease_out_back(min(1, max(0, (t - m_name + 0.2) / 0.4)))
        fall = prog(t, m_kan, 0.6) ** 2 if m_kan is not None else 0
        sign = Image.new("RGBA", (300, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(sign)
        sd.rounded_rectangle((2, 2, 297, 117), 16, fill=(250, 240, 220, 255), outline=(150, 100, 30, 255), width=5)
        sd.text((150, 60), "別会社", font=ui.font("black", 64), fill=(90, 50, 10, 255), anchor="mm")
        sign = sign.rotate(-28 * fall, expand=True, resample=Image.BICUBIC)
        _pput(cv, sign, kx + 40 * fall, cy - 230 + 380 * fall * fall, a * min(1, (t - m_name + 0.2) / 0.2) * (1 - prog(t, (m_kan or 99) + 0.4, 0.3)), 0.8 + 0.2 * k)
    _mput(cv, "交換所", 64, kx, cy - 130 if reveal < 0.5 else cy - 130, a * (1 - 0.0 * reveal), base=KOKAN_C, glow_a=0.4)
    if reveal > 0:
        tl = t - m_naka
        _mput(cv, "中身は店の側", 74, W / 2, cy + 250, a * ease_out(prog(tl, 0.2, 0.3)), 1.15 - 0.15 * ease_out(prog(tl, 0.2, 0.3)), base=HALL_C, glow_a=0.6)
        _ring(cv, kx, cy + 30, 160 + 140 * ease_out(prog(tl, 0.3, 0.6)), 5, HALL_C, a * (1 - prog(tl, 0.3, 0.6)), 1.0)
    # お金の出どころは一緒：交換所のお金が店から来る
    if m_okane is not None and t >= m_okane:
        for j in range(3):
            kk = ease_in_out(prog(t, m_okane + 0.18 * j, 0.7))
            if 0 < kk < 1:
                bx = hx + 120 + (kx - hx - 200) * kk; by = cy + 65 - 50 * math.sin(math.pi * kk)
                _pput(cv, _coin(52), bx, by, a)


def _count19(cv, t, fx):
    """19年ぶり：2007 から 2026 まで年がめくれ、「19年ぶり」の判が押される。下に年の目盛りが伸びる"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.62 * a)
    y = _m(fx, "y", default=fx["start"] + 0.4)
    g = _m(fx, "go", default=y + 2.2)
    dai = _m(fx, "dai")
    k = ease_in_out(prog(t, y + 0.3, max(0.4, g - y - 0.4)))
    yr = 2007 + int(round(19 * k)) if t >= y else 2007
    ap = ease_out(prog(t, y - 0.15, 0.3))
    _mnum(cv, f"{yr}", 190, W / 2 - 40, 300, a * ap, base=(235, 240, 255) if t < g else GOLDC)
    _mput(cv, "年", 90, W / 2 + 230, 330, a * ap, base=(235, 240, 255) if t < g else GOLDC, glow_a=0.3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, x1, gy = 330, W - 330, 500
    d.rounded_rectangle((x0, gy - 8, x1, gy + 8), 8, fill=(255, 255, 255, 50))
    d.rounded_rectangle((x0, gy - 8, x0 + (x1 - x0) * k, gy + 8), 8, fill=GOLDC + (255,))
    for i in range(20):
        xx = x0 + (x1 - x0) * i / 19
        on = i <= 19 * k
        d.line((xx, gy - (22 if i % 5 == 4 or i in (0, 19) else 12), xx, gy + (22 if i % 5 == 4 or i in (0, 19) else 12)), fill=(255, 255, 255, 220 if on else 70), width=3)
    f = ui.font("bold", 34)
    d.text((x0, gy + 50), "2007年", font=f, fill=(255, 255, 255, int(230 * ap)), anchor="mm")
    d.text((x1, gy + 50), "2026年", font=f, fill=(255, 255, 255, int(230 * min(1, k * 2))), anchor="mm")
    d.text((W / 2, gy + 50), "宮城県の店での同じ種類の摘発", font=ui.font("medium", 30), fill=(220, 225, 235, int(220 * ap)), anchor="mm")
    cv.alpha_composite(fade(lay, a))
    if t >= g:
        tl = t - g
        kk = ease_out(prog(tl, 0, 0.18))
        st = Image.new("RGBA", (560, 170), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((4, 4, 555, 165), 22, outline=(230, 60, 50, 255), width=10)
        sd.text((280, 86), "19年ぶり", font=ui.font("black", 104), fill=(230, 60, 50, 255), anchor="mm")
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
        _pput(cv, st, W / 2 + 420, 170, a * kk, 1.5 - 0.5 * kk)
        cv.alpha_composite(fade(_edge((230, 60, 50)), 0.3 * a * math.exp(-tl / 0.6)))
    if dai is not None and t >= dai:
        # 台が何周も入れ替わる：小さな台の列が右へ流れる
        tl = t - dai
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        fa = ease_out(prog(tl, 0, 0.3))
        for i in range(14):
            xx = (i * 150 + tl * 520) % (W + 150) - 150
            col = LV_COL[i % 4]
            d.rounded_rectangle((xx, 600, xx + 100, 700), 12, fill=(24, 28, 40, int(230 * fa)), outline=col + (int(255 * fa),), width=4)
            d.ellipse((xx + 27, 625, xx + 73, 671), outline=col + (int(200 * fa),), width=4)
        cv.alpha_composite(fade(lay, a))


# ---------------------------------------------------------------- ニュース第4回：認証協・スマートユニットの代金（図解のアニメ）
KYO_C = (255, 190, 70)       # 認証協
MAKER_C = (120, 220, 160)    # 製造会社
BUHIN_C = (200, 160, 255)    # 部品の業者
RED_C = (240, 80, 70)


def _bill(w, frac, extra, col, a):
    """請求書（白い紙に金額の棒）。extra は赤い上乗せ分（棒の長さの割合）"""
    h = 92
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, w - 3, h - 3), 12, fill=(246, 244, 238, 250), outline=(150, 150, 160, 255), width=3)
    d.text((16, 22), "請求", font=ui.font("bold", 24), fill=(80, 80, 90, 255), anchor="lm")
    bx0, bx1, by = 16, w - 16, 60
    full = bx1 - bx0
    base = full * 0.62 * frac
    d.rounded_rectangle((bx0, by - 12, bx0 + base, by + 12), 6, fill=col + (255,))
    if extra > 0:
        d.rounded_rectangle((bx0 + base - 6, by - 12, bx0 + base + full * 0.34 * extra, by + 12), 6, fill=RED_C + (255,))
    return im


def _okane(cv, t, fx):
    """スマートユニットの代金の流れ：店→認証協→製造会社→部品の業者。部品代の上乗せ（赤）が上へ伝わり、認証協が払う。
    差額は「コンサル料（名目）」の箱を通って「元代表理事の側」へ。最後は認証協から出たお金がぐるっと戻る線が光る"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.62 * a)
    s0 = fx["start"]
    m_shop = _m(fx, "shop", default=s0 + 0.2)
    m_kyo = _m(fx, "kyo", default=m_shop + 1.0)
    m_maker = _m(fx, "maker", default=m_kyo + 1.0)
    m_buhin = _m(fx, "buhin", default=m_maker + 3.0)
    m_takai = _m(fx, "takai", default=m_buhin + 2.0)
    m_noru = _m(fx, "noru", default=m_takai + 2.0)
    m_harau = _m(fx, "harau", default=m_noru + 1.0)
    m_sagaku = _m(fx, "sagaku", default=m_harau + 2.0)
    m_consul = _m(fx, "consul", default=m_sagaku + 0.8)
    m_modoru = _m(fx, "modoru", default=m_consul + 0.8)
    m_loop = _m(fx, "loop")
    cy = 400
    xs = [W / 2 - 660, W / 2 - 220, W / 2 + 220, W / 2 + 660]
    nodes = [("店", "代金を払う", HALL_C, m_shop - 0.1), ("認証協", "団体", KYO_C, m_kyo - 0.1),
             ("製造会社", "ユニットを作る", MAKER_C, m_maker - 0.1), ("部品の業者", "部品を納める", BUHIN_C, m_buhin - 0.1)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # 代金の矢印（左→右）
    for i, mt in enumerate((m_kyo, m_maker, m_buhin)):
        k = ease_out(prog(t, mt, 0.45))
        if k > 0:
            hot = ease_out(prog(t, m_noru + 0.35 * (2 - i), 0.4)) if i >= 1 else 0
            col = tuple(int(c * (1 - hot) + RED_C[j] * hot) for j, c in enumerate((210, 215, 230)))
            _arrow(d, (xs[i] + 160, cy), (xs[i + 1] - 160, cy), col, 0.9, 6 + int(4 * hot), k)
    # ぐるっと：元代表理事の側 → 認証協へ戻る線
    pcx, pcy = W / 2 + 160, cy + 290          # 元代表理事の側の箱
    ccx, ccy = W / 2 + 660, cy + 290          # コンサル料（名目）の箱
    if t >= m_consul:
        k = ease_out(prog(t, m_consul, 0.45))
        _arrow(d, (xs[3], cy + 85), (ccx, ccy - 70), RED_C, 0.9, 6, k, dash=True)
    if t >= m_modoru:
        k = ease_out(prog(t, m_modoru, 0.45))
        _arrow(d, (ccx - 170, ccy), (pcx + 235, pcy), RED_C, 0.9, 6, k, dash=True)
    if m_loop is not None and t >= m_loop:
        k = ease_in_out(prog(t, m_loop, 0.6))
        _arrow(d, (pcx - 235, pcy - 20), (xs[1] + 40, cy + 95), RED_C, 1.0, 9, k)
    cv.alpha_composite(fade(lay, a))
    for i, (lab, sub, col, mt) in enumerate(nodes):
        if t < mt:
            continue
        k = ease_out_back(min(1, max(0, (t - mt) / 0.4)))
        _pput(cv, _node(lab, sub, col, 320 if i == 3 else 290, 150), xs[i], cy + 20 * (1 - k), a * min(1, (t - mt) / 0.25), 0.85 + 0.15 * k)
    # 「一回通る」：認証協の箱に輪
    m_ik = _m(fx, "ikkai")
    if m_ik is not None and t >= m_ik:
        tl = t - m_ik
        _ring(cv, xs[1], cy, 150 + 120 * ease_out(prog(tl, 0, 0.6)), 5, KYO_C, a * (1 - prog(tl, 0, 0.7)), 0.62)
    # お金が流れる（店→認証協→製造会社）
    for i, mt in enumerate((m_kyo, m_maker)):
        if mt <= t < mt + 1.2:
            kk = ease_in_out(prog(t, mt, 0.8))
            bx = xs[i] + 150 + (xs[i + 1] - xs[i] - 300) * kk
            _pput(cv, _coin(54), bx, cy - 50 * math.sin(math.pi * kk) - 20, a)
    # 請求書：部品の業者 → 製造会社 → 認証協（上乗せの赤が左へ伝わる）
    if t >= m_buhin + 0.3:
        bw = 250
        for i, (x, col, mt) in enumerate(((xs[3], BUHIN_C, m_buhin + 0.3), (xs[2], MAKER_C, m_buhin + 0.6), (xs[1], KYO_C, m_buhin + 0.9))):
            k = ease_out(prog(t, mt, 0.35))
            if k <= 0:
                continue
            ex = ease_out(prog(t, m_takai + 0.2, 0.6)) if i == 0 else ease_out(prog(t, m_noru + 0.35 * i, 0.5))
            if i == 2:
                ex = max(ex, ease_out(prog(t, m_harau, 0.4)))
            _pput(cv, _bill(bw, 1.0, ex, col, a), x, cy - 165 - 12 * (1 - k), a * k)
        if t >= m_takai + 0.2:
            tl = t - m_takai - 0.2
            _mput(cv, "上乗せ", 46, xs[3] + 60, cy - 245, a * ease_out(prog(tl, 0, 0.3)) * (1 - prog(t, m_sagaku, 0.4)), base=RED_C, glow_a=0.5)
        if t >= m_harau:
            tl = t - m_harau
            _mput(cv, "多めに払う", 46, xs[1], cy - 245, a * ease_out(prog(tl, 0, 0.3)), base=RED_C, glow_a=0.5)
    # 差額：部品の業者から赤い硬貨が下へ。コンサル料（名目）→ 元代表理事の側
    if t >= m_consul - 0.1:
        k = ease_out_back(min(1, max(0, (t - m_consul + 0.1) / 0.4)))
        _pput(cv, _node("コンサル料", "という名目（報道）", RED_C, 330, 140), ccx, ccy, a * min(1, (t - m_consul + 0.1) / 0.25), 0.85 + 0.15 * k)
    if t >= m_modoru - 0.1:
        k = ease_out_back(min(1, max(0, (t - m_modoru + 0.1) / 0.4)))
        _pput(cv, _node("元代表理事の側", "戻ったとみられる", RED_C, 460, 140), pcx, pcy, a * min(1, (t - m_modoru + 0.1) / 0.25), 0.85 + 0.15 * k)
    if t >= m_sagaku:
        for j in range(4):
            st = m_sagaku + 0.2 * j
            # 区間ごとに：業者→コンサル料→本人の側
            if t < st:
                continue
            tl = t - st
            if tl < 0.9:
                kk = ease_in_out(tl / 0.9); x0, y0, x1, y1 = xs[3], cy + 90, ccx, ccy - 40
            elif tl < 1.9 and t >= m_modoru:
                kk = ease_in_out((tl - 0.9) / 1.0); x0, y0, x1, y1 = ccx, ccy, pcx, pcy - 30
            else:
                continue
            _pput(cv, _coin(46), x0 + (x1 - x0) * kk, y0 + (y1 - y0) * kk - 40 * math.sin(math.pi * kk), a * 0.95)
        _mput(cv, "差額", 56, xs[3] + 190, cy + 190, a * ease_out(prog(t, m_sagaku, 0.3)), base=RED_C, glow_a=0.5)
    if m_loop is not None and t >= m_loop:
        tl = t - m_loop
        _ring(cv, xs[1], cy, 150 + 120 * ease_out(prog(tl - 0.6, 0, 0.6)), 6, RED_C, a * (1 - prog(tl - 0.6, 0, 0.8)) * (tl > 0.6), 0.62)
        _mput(cv, "ぐるっと戻る", 72, W / 2 - 420, cy + 250, a * ease_out(prog(tl, 0.3, 0.3)), 1.15 - 0.15 * ease_out(prog(tl, 0.3, 0.3)), base=RED_C, glow_a=0.6)
        cv.alpha_composite(fade(_edge(RED_C), 0.25 * a * math.exp(-max(0, tl - 0.6) / 0.6) * (tl > 0.6)))


def _money_s(v):
    """円の額を「1億7500万」のように"""
    oku, man = int(v // 100000000), int(round((v % 100000000) / 10000))
    if man >= 10000:
        oku += 1; man -= 10000
    return (f"{oku}億" if oku else "") + (f"{man}万" if man else "")


def _wari(cv, t, fx):
    """1億7500万円 ÷ 2万4500台：大きな札束の塊が、小さな台の格子に割れて、1台あたりの額が数え下がる。「億になる」で逆にまとまる"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.62 * a)
    s0 = fx["start"]
    m_tot = _m(fx, "total", default=s0 + 0.2)
    m_div = _m(fx, "div", default=m_tot + 1.4)
    m_per = _m(fx, "per", default=m_div + 1.2)
    m_oku = _m(fx, "oku")
    split = ease_in_out(prog(t, m_div, 0.9))
    merge = ease_in_out(prog(t, m_oku, 0.8)) if m_oku is not None else 0
    sp = split * (1 - merge)
    # 上：割り算の式
    ap = ease_out(prog(t, m_tot - 0.1, 0.35))
    _mput(cv, "1億7500万円", 96, W / 2 - 330, 220, a * ap, 1.0 + 0.08 * (1 - ap))
    if t >= m_div - 0.1:
        k = ease_out(prog(t, m_div - 0.1, 0.3))
        _mput(cv, "÷", 90, W / 2 + 40, 220, a * k, base=(235, 240, 255), glow_a=0.3)
        _mput(cv, "2万4500台", 80, W / 2 + 330, 220, a * k, base=(235, 240, 255), glow_a=0.3)
    # 真ん中：台の格子（14×5=70個で2万4500台を表す絵）
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cols, rows = 14, 5
    gw, gh = 74, 62
    gx0 = W / 2 - cols * gw / 2 + gw / 2
    gy0 = 330
    for r in range(rows):
        for c in range(cols):
            tx, ty = gx0 + c * gw, gy0 + r * gh
            cx0, cy0 = W / 2, gy0 + rows * gh / 2 - gh / 2
            x = cx0 + (tx - cx0) * sp; y = cy0 + (ty - cy0) * sp
            delay = ((c * 7 + r * 3) % 10) / 10
            kk = min(1, max(0, (sp - 0.4 * delay) / 0.6)) if sp > 0 else 0
            if t < m_tot:
                continue
            col = LV_COL[(c + r) % 4]
            sz = 22 + 6 * kk
            d.rounded_rectangle((x - sz, y - sz * 0.8, x + sz, y + sz * 0.8), 8, fill=(24, 28, 40, 230), outline=col + (int(120 + 135 * kk),), width=3)
            d.ellipse((x - sz * 0.45, y - sz * 0.45, x + sz * 0.45, y + sz * 0.45), outline=col + (int(100 + 120 * kk),), width=3)
    cv.alpha_composite(fade(lay, a * ease_out(prog(t, m_tot, 0.4))))
    # 束（割る前の大きな塊）
    if sp < 0.6 and t >= m_tot:
        k = 1 - sp / 0.6
        _pput(cv, _coin(150), W / 2, gy0 + rows * gh / 2 - gh / 2, a * k * ease_out(prog(t, m_tot, 0.3)), 1.0 + 0.1 * math.sin(6 * (t - m_tot)) * (t < m_div))
    # 下：1台あたりの額（数え下がって 7143 → 約7100）
    if t >= m_div + 0.2:
        k = ease_in_out(prog(t, m_div + 0.2, max(0.4, m_per - m_div - 0.2)))
        v = 175000000 * (1 - k) + 7143 * k
        if t < m_per:
            s = f"{int(v):,}"
            _mnum(cv, s, 84, W / 2 - 40, 720, a * (1 - merge), base=(235, 240, 255))
            _mput(cv, "円", 70, W / 2 + 20 + len(s) * 84 * 0.27, 724, a * (1 - merge), base=(235, 240, 255), glow_a=0.3)
        else:
            tl = t - m_per
            kk = ease_out_back(min(1, tl / 0.35))
            _mput(cv, "1台あたり 約7100円", 92, W / 2, 720, a * (1 - merge), 0.8 + 0.2 * kk, base=GOLDC, glow_a=0.7)
            _ring(cv, W / 2, 720, 260 + 160 * ease_out(prog(tl, 0, 0.6)), 5, GOLDC, a * (1 - prog(tl, 0, 0.7)) * (1 - merge), 0.4)
    if m_oku is not None and t >= m_oku:
        tl = t - m_oku
        kk = ease_out_back(min(1, max(0, (tl - 0.6) / 0.35)))
        _mput(cv, "2万台を超えると 億単位", 96, W / 2, 720, a * min(1, max(0, (tl - 0.5) / 0.2)), 0.8 + 0.2 * kk, base=RED_C, glow_a=0.7)


def _busoku(cv, t, fx):
    """2023年3月の業界紙の見込み（2023年9月まで）：スマート遊技機 96万台 と 専用ユニット 45万台 の棒。足りない分が赤く点滅し、
    「島に並べられへん」でユニットの無い台が暗くなる"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.62 * a)
    s0 = fx["start"]
    m_dai = _m(fx, "dai", default=s0 + 2.0)
    m_unit = _m(fx, "unit", default=m_dai + 2.0)
    m_han = _m(fx, "han", default=m_unit + 1.0)
    m_shima = _m(fx, "shima")
    hd = ease_out(prog(t, s0, 0.4))
    f = ui.font("bold", 30)
    d = ImageDraw.Draw(cv)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W / 2, 170), "2023年9月までの見込み（2023年3月の業界紙）", font=f, fill=(220, 225, 235, int(230 * hd)), anchor="mm")
    x0, x1 = 520, W - 260
    full = x1 - x0
    rows = [("スマート遊技機", 96.1415, HALL_C, m_dai, 290), ("専用ユニット", 45.4609, KYO_C, m_unit, 450)]
    for lab, v, col, mt, y in rows:
        k = ease_out(prog(t, mt - 0.1, 0.9))
        al = hd                                   # 名前と空の棒は最初から出しておき、言葉に合わせて伸ばす
        d.text((x0 - 30, y), lab, font=ui.font("black", 48), fill=col + (int(255 * al),), anchor="rm")
        d.rounded_rectangle((x0, y - 42, x0 + full, y + 42), 16, fill=(255, 255, 255, int(28 * al)))
        d.rounded_rectangle((x0, y - 42, x0 + full * (v / 100) * k, y + 42), 16, fill=col + (int(240 * al),))
    # 足りない分（赤い枠が点滅）
    if t >= m_han - 0.2:
        tl = t - m_han + 0.2
        bl = 0.55 + 0.45 * math.cos(tl * 7) if tl < 2.5 else 0.8
        xa, xb, y = x0 + full * 0.454609, x0 + full * 0.961415, 450
        d.rounded_rectangle((xa, y - 42, xb, y + 42), 16, outline=RED_C + (int(255 * bl * min(1, tl / 0.2)),), width=6)
    cv.alpha_composite(fade(lay, a))
    for lab, v, col, mt, y in rows:
        if t >= mt + 0.3:
            k = ease_out(prog(t, mt + 0.3, 0.3))
            _mput(cv, f"{int(round(v))}万台", 70, x0 + full * (v / 100) - 110, y, a * k, base=(255, 255, 255), glow_a=0.4)
    if t >= m_han - 0.2:
        tl = t - m_han + 0.2
        k = ease_out_back(min(1, tl / 0.35))
        _mput(cv, "半分もない", 84, x0 + full * 0.71, 560, a * min(1, tl / 0.2), 0.8 + 0.2 * k, base=RED_C, glow_a=0.7)
    # 島：台の列。ユニットのある台（約半分）だけ明るい
    if m_shima is not None and t >= m_shima - 0.2:
        tl = t - m_shima + 0.2
        fa = ease_out(prog(tl, 0, 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        n = 16
        for i in range(n):
            x = W / 2 - (n - 1) * 92 / 2 + i * 92
            on = (i % 2 == 0)
            dark = ease_out(prog(tl, 0.4 + 0.04 * i, 0.3))
            col = LV_COL[i % 4] if on else tuple(int(c * (1 - 0.7 * dark)) for c in LV_COL[i % 4])
            d.rounded_rectangle((x - 34, 640, x + 34, 730), 10, fill=(24, 28, 40, int(235 * fa)), outline=col + (int(255 * fa),), width=4)
            d.ellipse((x - 18, 660, x + 18, 696), outline=col + (int(220 * fa),), width=3)
            # ユニット（台の横の小さい箱）
            if on:
                d.rounded_rectangle((x + 36, 655, x + 50, 715), 4, fill=KYO_C + (int(230 * fa),))
        cv.alpha_composite(fade(lay, a))


# ---------------------------------------------------------------- ニュース第5回：広告宣伝ガイドライン（図解のアニメ。実在の店・広告・機種は描かない）
OK_C = (110, 220, 150)
POSTER_C = (255, 150, 200)
DAYS = "月火水木金土日"


def _dai(w=58, col=(90, 190, 255), lit=1.0):
    """台のアイコン（四角い枠と丸い盤面だけ。実機の絵柄は描かない）"""
    key = ("dai", w, col, round(lit, 2))
    if key not in _C:
        h = int(w * 1.25)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        c = tuple(int(v * lit) for v in col)
        d.rounded_rectangle((2, 2, w - 3, h - 3), 9, fill=(24, 28, 40, 235), outline=c + (255,), width=4)
        d.ellipse((w * 0.2, h * 0.14, w * 0.8, h * 0.62), outline=c + (230,), width=3)
        d.rectangle((w * 0.3, h * 0.74, w * 0.7, h * 0.84), fill=c + (200,))
        _C[key] = im
    return _C[key]


def _ribbon(w, text, col, a=1.0):
    key = ("ribbon", w, text, col)
    if key not in _C:
        im = Image.new("RGBA", (w, 46), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 45), 12, fill=col + (245,))
        d.text((w / 2, 23), text, font=ui.font("black", 28), fill=(30, 20, 10, 255), anchor="mm")
        _C[key] = im
    return _C[key]


def _stamp(text, col=RED_C, size=120):
    """はんこ（四角い枠＋太い文字）"""
    key = ("stamp", text, col, size)
    if key not in _C:
        f = ui.font("black", size)
        w = int(ui.text_w(text, f)) + 70; h = int(size * 1.5)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((6, 6, w - 7, h - 7), 18, outline=col + (255,), width=10)
        d.text((w / 2, h / 2), text, font=f, fill=col + (255,), anchor="mm")
        _C[key] = im
    return _C[key]


def _nana(cv, t, fx):
    """おすすめは7日以上：上の段は同じ台に7日続けて帯が伸びる（OK）。下の段は毎日違う台に帯が跳ぶ（日替わり）→「匂わせ」で ？ が付き、赤い ✕"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.62 * a)
    s0 = fx["start"]
    m_go = _m(fx, "go", default=s0 + 0.5)
    m_hi = _m(fx, "hi")
    m_ni = _m(fx, "nioi")
    hd = ease_out(prog(t, s0, 0.4))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, step = W / 2 - 540, 180
    f = ui.font("bold", 30)
    d.text((W / 2, 128), "「おすすめ」の出し方（広告宣伝ガイドライン 第3版）", font=f, fill=(225, 230, 240, int(235 * hd)), anchor="mm")
    for i, ch in enumerate(DAYS):
        d.text((x0 + i * step, 186), ch, font=ui.font("black", 40), fill=(225, 230, 240, int(235 * hd)), anchor="mm")
    cv.alpha_composite(fade(lay, a))
    # 上の段：同じ台（3台のうち真ん中）
    yA = 330
    _put(cv, "OK", 54, x0 - 190, yA, a * hd, color=OK_C, glow=OK_C, glow_a=0.4)
    for i in range(7):
        x = x0 + i * step
        for j in range(3):
            lit = 1.0 if j == 1 else 0.55
            _pput(cv, _dai(46, LV_COL[j], lit), x - 50 + 50 * j, yA, a * hd)
    if t >= m_go:
        k = ease_in_out(prog(t, m_go, 0.9))
        bw = int((6 * step + 120) * k)
        if bw > 20:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((x0 - 60, yA + 48, x0 - 60 + bw, yA + 86), 12, fill=GOLDC + (240,))
            cv.alpha_composite(fade(lay, a))
        tl = t - m_go - 0.9
        if tl > 0:
            kk = ease_out_back(min(1, tl / 0.35))
            _mput(cv, "同じ台を 7日以上 続けて", 60, W / 2, yA + 140, a * min(1, tl / 0.2), 0.8 + 0.2 * kk)
    # 下の段：日替わり（毎日違う台に帯）
    if m_hi is None or t < m_hi - 0.1:
        return
    yB = 660
    hb = ease_out(prog(t, m_hi - 0.1, 0.3))
    _put(cv, "日替わり", 40, x0 - 215, yB, a * hb, color=(255, 255, 255), glow=RED_C, glow_a=0.3)
    pick = [0, 2, 1, 2, 0, 1, 2]
    for i in range(7):
        x = x0 + i * step
        ti = m_hi + 0.15 * i
        on = t >= ti
        for j in range(3):
            lit = 1.0 if (on and j == pick[i]) else 0.5
            _pput(cv, _dai(46, LV_COL[j], lit), x - 50 + 50 * j, yB, a * hb)
        if on:
            k = ease_out_back(min(1, (t - ti) / 0.25))
            _pput(cv, _ribbon(70, "推", GOLDC), x - 50 + 50 * pick[i], yB - 66, a * min(1, (t - ti) / 0.15), 0.6 + 0.4 * k)
            if m_ni is not None and t >= m_ni + 0.08 * i:
                tq = t - m_ni - 0.08 * i
                _put(cv, "？", 50, x - 50 + 50 * pick[i] + 34, yB - 112 - 10 * math.sin(tq * 6), a * min(1, tq / 0.2), color=(255, 255, 255), glow=RED_C, glow_a=0.6)
    if m_ni is not None and t >= m_ni + 0.5:
        tl = t - m_ni - 0.5
        k = ease_out(min(1, tl / 0.25))
        sc = 1.6 - 0.6 * k
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        cx, cy, r = W / 2 + 40, yB, 120 * sc
        d.line((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=RED_C + (int(235 * k),), width=22)
        d.line((cx - r, cy + r * 0.7, cx + r, cy - r * 0.7), fill=RED_C + (int(235 * k),), width=22)
        cv.alpha_composite(fade(lay, a))
        _mput(cv, "今日はこの台？ と匂わせ → NG", 54, W / 2, yB + 150, a * k, base=RED_C, glow_a=0.6)
        cv.alpha_composite(fade(_edge(RED_C), 0.22 * a * math.exp(-tl / 0.5)))


def _person(col, lit=1.0, w=56):
    key = ("person", col, round(lit, 2), w)
    if key not in _C:
        h = int(w * 1.5)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        c = tuple(int(v * lit) for v in col)
        d.ellipse((w * 0.27, 2, w * 0.73, w * 0.48), fill=c + (255,))
        d.rounded_rectangle((w * 0.08, w * 0.55, w * 0.92, h - 2), int(w * 0.3), fill=c + (255,))
        _C[key] = im
    return _C[key]


def _poster(w=560, h=300):
    """店の告知のイメージ（文字の代わりに形と色の帯だけ。実在の告知・隠語は描かない）"""
    key = ("poster", w, h)
    if key not in _C:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 22, fill=(32, 26, 44, 245), outline=POSTER_C + (255,), width=5)
        rng = np.random.default_rng(11)
        cols = [(255, 120, 120), (255, 210, 90), (120, 220, 160), (110, 170, 255), (220, 140, 255)]
        for r in range(4):
            y = 50 + r * 62
            x = 34
            while x < w - 60:
                ln = int(rng.uniform(40, 120))
                c = cols[int(rng.integers(0, len(cols)))]
                if rng.uniform() < 0.3:
                    d.ellipse((x, y - 18, x + 36, y + 18), fill=c + (230,)); ln = 36
                elif rng.uniform() < 0.2:
                    d.regular_polygon((x + 18, y, 20), 5, fill=c + (230,)); ln = 36
                else:
                    d.rounded_rectangle((x, y - 10, x + ln, y + 10), 8, fill=c + (200,))
                x += ln + 16
        _C[key] = im
    return _C[key]


def _wakaru(cv, t, fx):
    """分かる人には分かる広告：告知（形と色だけのイメージ）を見て、ひと握りの人だけ「！」で光る。ほかの人には「？」。
    「合言葉」で告知に鍵がかかり、赤いはんこ"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.62 * a)
    s0 = fx["start"]
    m_go = _m(fx, "go", default=s0 + 0.6)
    m_kaeru = _m(fx, "kaeru")
    m_nai = _m(fx, "nai")
    m_ai = _m(fx, "aiko")
    hd = ease_out(prog(t, s0, 0.4))
    pcx, pcy = W / 2, 250
    _put(cv, "店の告知（イメージ）", 30, pcx, pcy - 185, a * hd, color=(230, 235, 245), glow=POSTER_C, glow_a=0.2, weight="bold")
    _pput(cv, _poster(), pcx, pcy, a * hd)
    know = {3, 10, 17}
    n = 21
    pos = []
    for i in range(n):
        r = i // 11; c = i % 11
        x = W / 2 - 5 * 120 + c * 120 + (60 if r else 0)
        y = 610 + r * 150
        if r and c >= 10:
            continue
        pos.append((i, x, y))
    # 光の線（告知 → 分かる人）
    if t >= m_go:
        k = ease_out(prog(t, m_go, 0.5))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i, x, y in pos:
            if i in know:
                _arrow(d, (pcx, pcy + 150), (x, y - 70), GOLDC, 0.85, 5, k, dash=True)
        cv.alpha_composite(fade(lay, a))
    for i, x, y in pos:
        sel = i in know
        lit = 1.0
        if t >= m_go and not sel:
            lit = 1 - 0.55 * ease_out(prog(t, m_go, 0.4))
        col = GOLDC if (sel and t >= m_go) else (200, 205, 220)
        dx = 0
        if m_kaeru is not None and not sel and t >= m_kaeru:
            dx = 0
        _pput(cv, _person(col, lit), x + dx, y, a * hd)
        if sel and t >= m_go:
            tl = t - m_go
            k = ease_out_back(min(1, tl / 0.3))
            _put(cv, "！", 56, x, y - 82, a * min(1, tl / 0.15), 0.7 + 0.3 * k, color=(255, 255, 255), glow=GOLDC, glow_a=0.7)
            _ring(cv, x, y, 50 + 40 * ease_out(prog(tl, 0, 0.5)), 4, GOLDC, a * (1 - prog(tl, 0, 0.6)), 1.0)
        if not sel and m_nai is not None and t >= m_nai + 0.03 * (i % 11):
            tq = t - m_nai - 0.03 * (i % 11)
            _put(cv, "？", 44, x, y - 80 - 6 * math.sin(tq * 5 + i), a * min(1, tq / 0.2) * 0.9, color=(210, 215, 230), glow=(120, 130, 160), glow_a=0.3)
    if t >= m_go + 0.6:
        k = ease_out(prog(t, m_go + 0.6, 0.3))
        _put(cv, "分かる人", 40, W / 2 + 470, pcy - 40, a * k, color=GOLDC, glow=GOLDC, glow_a=0.3)
        _put(cv, "ほんの一部", 30, W / 2 + 470, pcy + 10, a * k, color=(230, 235, 245), glow=GOLDC, glow_a=0.1, weight="bold")
    if m_nai is not None and t >= m_nai + 0.4:
        k = ease_out(prog(t, m_nai + 0.4, 0.3))
        _put(cv, "それ以外", 40, W / 2 - 470, pcy - 40, a * k, color=(210, 215, 230), glow=(120, 130, 160), glow_a=0.2)
        _put(cv, "何の情報もない", 30, W / 2 - 470, pcy + 10, a * k, color=(230, 235, 245), glow=(120, 130, 160), glow_a=0.1, weight="bold")
    if m_ai is not None and t >= m_ai:
        tl = t - m_ai
        # 鍵（告知の上に）
        k = ease_out_back(min(1, tl / 0.3))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        lx, ly, s = pcx, pcy + 10, 1.0 * k
        d.rounded_rectangle((lx - 70 * s, ly - 20 * s, lx + 70 * s, ly + 90 * s), int(16 * s) + 1, fill=(30, 30, 40, 240), outline=GOLDC + (255,), width=6)
        d.arc((lx - 48 * s, ly - 100 * s, lx + 48 * s, ly + 0 * s), 180, 360, fill=GOLDC + (255,), width=12)
        d.line((lx - 48 * s, ly - 50 * s, lx - 48 * s, ly - 20 * s), fill=GOLDC + (255,), width=12)
        d.line((lx + 48 * s, ly - 50 * s, lx + 48 * s, ly - 20 * s), fill=GOLDC + (255,), width=12)
        d.ellipse((lx - 12 * s, ly + 20 * s, lx + 12 * s, ly + 44 * s), fill=GOLDC + (255,))
        cv.alpha_composite(fade(lay, a * min(1, tl / 0.15)))
        if tl > 0.25:
            tk = tl - 0.25
            kk = ease_out(min(1, tk / 0.22))
            st = _stamp("合言葉", RED_C, 110).rotate(-8, resample=Image.BICUBIC, expand=True)
            _pput(cv, st, pcx + 230, pcy + 95, a * kk, 1.7 - 0.7 * kk)
            cv.alpha_composite(fade(_edge(RED_C), 0.3 * a * math.exp(-tk / 0.5)))


def _youbou(cv, t, fx):
    """推進機構の遵守確認の流れ：店（掲示物を撮る）→ 検討会 → 是正要望書（はんこ）→ 1年以内に再確認（店へ戻る線）→ 別途の対応（中身は未公表）。
    上に「611店舗で確認」「29店舗に送付」の数字"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.62 * a)
    s0 = fx["start"]
    m6 = _m(fx, "n611", default=s0 + 0.3)
    m_tori = _m(fx, "tori", default=m6 + 2.0)
    m_ken = _m(fx, "kentou", default=m_tori + 1.0)
    m_sho = _m(fx, "sho", default=m_ken + 1.5)
    m29 = _m(fx, "n29", default=m_sho + 2.0)
    m_ag = _m(fx, "again")
    m_bare = _m(fx, "bare")
    m_bt = _m(fx, "betto")
    m_mada = _m(fx, "mada")
    cy = 470
    xs = [W / 2 - 700, W / 2 - 350, W / 2, W / 2 + 350, W / 2 + 700]
    nodes = [("店", "掲示物を撮る", HALL_C, m_tori - 0.1), ("検討会", "業界が判断", KYO_C, m_ken - 0.1),
             ("要望書", "是正要望書が届く", RED_C, m_sho - 0.05), ("再確認", "1年以内に", OK_C, m_ag - 0.1 if m_ag else None),
             ("別途の対応", "中身は未公表", (230, 120, 255), m_bt - 0.1 if m_bt else None)]
    # 数字
    k6 = ease_in_out(prog(t, m6, 0.9))
    if t >= m6 - 0.1:
        _put(cv, "遵守確認（2026年4〜9月）", 30, W / 2 - 430, 140, a, color=(225, 230, 240), glow=HALL_C, glow_a=0.1, weight="bold")
        _mnum(cv, f"{int(round(611 * k6))}", 96, W / 2 - 470, 225, a, base=(235, 240, 255))
        _put(cv, "店舗", 48, W / 2 - 300, 232, a * ease_out(prog(t, m6, 0.3)), color=(235, 240, 255), glow=HALL_C, glow_a=0.2)
    if t >= m29 - 0.1:
        tl = t - m29 + 0.1
        k = ease_out_back(min(1, tl / 0.35))
        _put(cv, "是正要望書（8月23日までの分）", 30, W / 2 + 430, 140, a * min(1, tl / 0.2), color=(225, 230, 240), glow=RED_C, glow_a=0.1, weight="bold")
        _mput(cv, "29店舗", 96, W / 2 + 430, 228, a * min(1, tl / 0.2), 0.75 + 0.25 * k, base=RED_C, glow_a=0.7)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(4):
        mt = nodes[i + 1][3]
        if mt is None or t < mt - 0.2:
            continue
        k = ease_out(prog(t, mt - 0.2, 0.4))
        _arrow(d, (xs[i] + 150, cy), (xs[i + 1] - 150, cy), (210, 215, 230), 0.9, 6, k)
    # 1年以内にまた来る：再確認 → 店へ戻る線（下を回る）
    if m_ag is not None and t >= m_ag + 0.3:
        k = ease_in_out(prog(t, m_ag + 0.3, 0.9))
        pts = [(xs[3], cy + 80), (xs[3], cy + 190), (xs[0], cy + 190), (xs[0], cy + 80)]
        segs = [math.dist(pts[j], pts[j + 1]) for j in range(3)]
        L = sum(segs) * k
        for j in range(3):
            if L <= 0:
                break
            f = min(1, L / segs[j])
            _arrow(d, pts[j], pts[j + 1], OK_C, 0.9, 6, f if j < 2 else f, dash=True)
            L -= segs[j]
    cv.alpha_composite(fade(lay, a))
    if m_ag is not None and t >= m_ag + 0.9:
        k = ease_out(prog(t, m_ag + 0.9, 0.3))
        _put(cv, "1年以内に、もう一度", 40, (xs[0] + xs[3]) / 2, cy + 238, a * k, color=OK_C, glow=OK_C, glow_a=0.3)
    for i, (lab, sub, col, mt) in enumerate(nodes):
        if mt is None or t < mt:
            continue
        k = ease_out_back(min(1, max(0, (t - mt) / 0.4)))
        _pput(cv, _node(lab, sub, col, 300 if i != 4 else 330, 150), xs[i], cy + 20 * (1 - k), a * min(1, (t - mt) / 0.25), 0.85 + 0.15 * k)
    # 撮る：店の箱にフラッシュ
    if t >= m_tori:
        tl = t - m_tori
        _ring(cv, xs[0], cy, 160 + 120 * ease_out(prog(tl, 0, 0.5)), 6, (255, 255, 255), a * (1 - prog(tl, 0, 0.6)), 0.6)
        _flash(cv, t, m_tori, 0.12, amt=70)
    # はんこ
    if t >= m_sho:
        tl = t - m_sho
        kk = ease_out(min(1, tl / 0.2))
        st = _stamp("是正要望", RED_C, 70).rotate(-10, resample=Image.BICUBIC, expand=True)
        _pput(cv, st, xs[2] + 20, cy - 150, a * kk, 1.8 - 0.8 * kk)
        if tl > 0.2:
            cv.alpha_composite(fade(_edge(RED_C), 0.25 * a * math.exp(-(tl - 0.2) / 0.45)))
    if m_bare is not None and t >= m_bare:
        tl = t - m_bare
        _ring(cv, xs[3], cy, 150 + 140 * ease_out(prog(tl, 0, 0.6)), 6, OK_C, a * (1 - prog(tl, 0, 0.7)), 0.62)
        _ring(cv, xs[0], cy, 150 + 140 * ease_out(prog(tl - 0.2, 0, 0.6)), 6, OK_C, a * (1 - prog(tl - 0.2, 0, 0.7)) * (tl > 0.2), 0.62)
    if m_bt is not None and t >= m_bt:
        tl = t - m_bt
        _put(cv, "？", 70, xs[4] + 130, cy - 100 - 8 * math.sin(tl * 4), a * min(1, tl / 0.25), color=(255, 255, 255), glow=(230, 120, 255), glow_a=0.6)
    if m_mada is not None and t >= m_mada:
        k = ease_out(prog(t, m_mada, 0.3))
        _put(cv, "どんな対応かは、まだ示されていない", 32, xs[4] - 120, cy + 120, a * k, color=(235, 220, 250), glow=(230, 120, 255), glow_a=0.2, weight="bold")


# ---------------------------------------------------------------- ニュース第6回：入替の承認と認定の手数料・検定と認定・実地調査（図解のアニメ）
SHOUNIN_C = (110, 190, 255)   # 入替の承認
NINTEI_C = (255, 190, 70)     # 認定
POLICE_C = (150, 160, 255)    # 実地調査（警察）


def _yen(cv, v, size, cx, cy, a, base=(235, 240, 255), scale=1.0):
    """金額（数字は1文字ずつの金属文字、「円」は普通の太字）"""
    if a <= 0:
        return
    s = f"{int(v):,}"
    adv = sum(int(size * (0.62 if ch.isdigit() else 0.34)) for ch in s) * scale
    ys = size * 0.62 * scale
    x0 = cx - (adv + ys) / 2
    _mnum(cv, s, size, x0 + adv / 2, cy, a, scale, base=base)
    _put(cv, "円", int(size * 0.55), x0 + adv + ys * 0.55, cy + size * 0.12 * scale, a, scale, color=base, glow=base, glow_a=0.25)


def _strike(cv, x0, y0, x1, y1, k, a, col=RED_C, width=12):
    if k <= 0 or a <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k), fill=col + (235,), width=width)
    cv.alpha_composite(fade(lay, a))


def _panel(w, h, col, title):
    key = ("panel06", w, h, col, title)
    if key not in _C:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 30, fill=(16, 20, 30, 236), outline=col + (255,), width=5)
        d.rounded_rectangle((3, 3, w - 4, 96), 30, fill=col + (60,))
        d.text((w / 2, 52), title, font=ui.font("black", 44), fill=col + (255,), anchor="mm")
        _C[key] = im
    return _C[key]


def _badge(text, col):
    key = ("badge06", text, col)
    if key not in _C:
        f = ui.font("black", 46)
        w = int(ui.text_w(text, f)) + 50
        im = Image.new("RGBA", (w, 76), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 75), 38, fill=col + (250,))
        d.text((w / 2, 39), text, font=f, fill=(255, 255, 255, 255), anchor="mm")
        _C[key] = im.rotate(8, resample=Image.BICUBIC, expand=True)
    return _C[key]


def _price_side(cv, t, a, cx, col, title, t_show, old, new, per_old, per_new, t_new, cut, t_per=None):
    """手数料の札1枚：今の額 → 赤い線で消して、案の額へ数え下がる"""
    if t_show is None or t < t_show - 0.1:
        return
    k = ease_out_back(min(1, max(0, (t - t_show + 0.1) / 0.45)))
    al = a * min(1, (t - t_show + 0.1) / 0.25)
    _pput(cv, _panel(780, 640, col, title), cx, 500 + 30 * (1 - k), al)
    _put(cv, "今", 34, cx - 300, 330, al, color=(200, 205, 220), glow=col, glow_a=0.1, weight="bold")
    on = t_new is not None and t >= t_new
    dim = 0.55 if on else 1.0
    _yen(cv, old, 104, cx, 330, al * dim)
    if per_old:
        _put(cv, f"＋1台ごとに {per_old}円", 40, cx, 420, al * dim, color=(225, 230, 240), glow=col, glow_a=0.15, weight="bold")
    if t_per is not None and t >= t_per:
        tp = t - t_per
        _ring(cv, cx, 420, 200 + 80 * ease_out(prog(tp, 0, 0.5)), 4, col, al * (1 - prog(tp, 0, 0.6)), 0.3)
        for i in range(6):
            ti = t_per + 0.08 * i
            if t >= ti:
                kk = ease_out_back(min(1, (t - ti) / 0.25))
                _pput(cv, _dai(36, col), cx - 125 + 50 * i, 485, al * min(1, (t - ti) / 0.15), 0.6 + 0.4 * kk)
    if not on:
        return
    tl = t - t_new
    _strike(cv, cx - 230, 348, cx + 250, 312, ease_out(min(1, tl / 0.25)), al)
    if per_old:
        _strike(cv, cx - 200, 428, cx + 210, 412, ease_out(min(1, max(0, tl - 0.1) / 0.25)), al, width=8)
    kd = ease_in_out(min(1, tl / 0.8))
    v = round(old - (old - new) * kd, -1)
    ka = min(1, tl / 0.2)
    _put(cv, "案", 34, cx - 300, 620, al * ka, color=col, glow=col, glow_a=0.3, weight="bold")
    _yen(cv, v, 112, cx, 620, al * ka, base=col, scale=0.9 + 0.1 * ease_out_back(min(1, tl / 0.35)))
    if per_new:
        _put(cv, f"＋1台ごとに {per_new}円", 42, cx, 720, al * min(1, max(0, tl - 0.4) / 0.25), color=col, glow=col, glow_a=0.3)
    if tl > 0.85:
        tb = tl - 0.85
        kb = ease_out_back(min(1, tb / 0.3))
        _pput(cv, _badge(cut, RED_C), cx + 290, 550, al * min(1, tb / 0.15), 1.5 - 0.5 * kb)
        if tb < 0.6:
            cv.alpha_composite(fade(_edge(col), 0.22 * a * math.exp(-tb / 0.4)))


def _tesuryo(cv, t, fx):
    """手数料の札2枚：左＝入替の承認（5,200円＋1台40円 → 3,900円＋1台30円）、右＝認定（4,340円 → 3,030円）"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.64 * a)
    s0 = fx["start"]
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "手数料の標準額（風営法施行令の改正案）", 32, W / 2, 138, a * hd, color=(225, 230, 240), glow=GOLDC, glow_a=0.1, weight="bold")
    _price_side(cv, t, a, W / 2 - 430, SHOUNIN_C, "入替の承認（1回）", _m(fx, "shounin", default=s0 + 0.2),
                5200, 3900, 40, 30, _m(fx, "n3900"), "−25%", _m(fx, "dai"))
    _price_side(cv, t, a, W / 2 + 430, NINTEI_C, "認定（1件）", _m(fx, "nintei"),
                4340, 3030, 40, 30, _m(fx, "n3030"), "約−30%")


def _kentei(cv, t, fx):
    """検定の期限は3年（金の帯）→ 期限切れの旗 → 店が認定を受けると青い帯が伸びて、同じ台が島に残る"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.64 * a)
    s0 = fx["start"]
    m3 = _m(fx, "k3", default=s0 + 0.5)
    m_kire = max(_m(fx, "kire", default=m3 + 1.0), m3 + 1.0)
    m_nin = _m(fx, "nintei")
    m_furui = _m(fx, "furui")
    m_kigen = _m(fx, "kigen")
    hd = ease_out(prog(t, s0, 0.4))
    x0, x1, x2, y = 330, 960, 1590, 470
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((x0 - 30, y + 70, x2 + 60, y + 70), fill=(200, 205, 220, int(200 * hd)), width=4)
    d.text((x0, y + 108), "検定の日", font=ui.font("bold", 30), fill=(220, 225, 235, int(235 * hd)), anchor="mm")
    cv.alpha_composite(fade(lay, a))
    # 検定の帯（0〜3年）
    kb = ease_in_out(prog(t, m3, 1.0))
    if kb > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x0, y - 34, x0 + (x1 - x0) * kb, y + 34), 16, fill=GOLDC + (235,))
        for i in range(1, 4):
            xi = x0 + (x1 - x0) * i / 3
            if xi <= x0 + (x1 - x0) * kb + 1:
                d.line((xi, y + 58, xi, y + 82), fill=(230, 235, 245, 230), width=4)
                d.text((xi, y + 108), f"{i}年", font=ui.font("black", 32), fill=(235, 240, 250, 240), anchor="mm")
        cv.alpha_composite(fade(lay, a))
        _put(cv, "検定（型式ごと）", 40, (x0 + x1) / 2, y - 80, a * min(1, kb * 2), color=GOLDC, glow=GOLDC, glow_a=0.3)
    # 台が帯の上を進む
    if t >= m3:
        if m_nin is None or t < m_nin:
            px = x0 + (x1 - x0) * min(1, kb) - 70 * min(1, kb)
            lit = 0.45 if t >= m_kire + 0.2 else 1.0
        else:
            kn = ease_in_out(prog(t, m_nin + 0.2, 1.4))
            px = x1 + (x2 - x1) * 0.82 * kn
            lit = 1.0
        _pput(cv, _dai(64, (235, 240, 250), lit), px, y - 150, a)
    # 期限切れの旗
    if t >= m_kire:
        tl = t - m_kire
        k = ease_out_back(min(1, tl / 0.3))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        top = y - 60 - 120 * k
        d.line((x1, y + 40, x1, top), fill=RED_C + (255,), width=6)
        d.polygon([(x1, top), (x1 + 120, top + 26), (x1, top + 52)], fill=RED_C + (245,))
        cv.alpha_composite(fade(lay, a * min(1, tl / 0.15)))
        _put(cv, "期限切れ", 40, x1 + 40, y + 160, a * min(1, tl / 0.2), color=RED_C, glow=RED_C, glow_a=0.3)
        if tl < 0.6:
            cv.alpha_composite(fade(_edge(RED_C), 0.25 * a * math.exp(-tl / 0.4)))
    # 認定の帯
    if m_nin is not None and t >= m_nin:
        tl = t - m_nin
        kn = ease_in_out(min(1, tl / 1.2))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        xe = x1 + (x2 - x1) * kn
        if xe > x1 + 40:
            d.rounded_rectangle((x1 + 6, y - 34, xe, y + 34), 16, fill=SHOUNIN_C + (235,))
        if kn > 0.9:   # 先は「…」（年数は言わない）
            for i in range(3):
                d.ellipse((x2 + 20 + 26 * i, y - 7, x2 + 34 + 26 * i, y + 7), fill=SHOUNIN_C + (220,))
        cv.alpha_composite(fade(lay, a))
        _put(cv, "認定（店が公安委員会に）", 40, (x1 + x2) / 2 + 20, y - 80, a * min(1, tl / 0.3), color=SHOUNIN_C, glow=SHOUNIN_C, glow_a=0.3)
    if m_furui is not None and t >= m_furui:
        tl = t - m_furui
        k = ease_out(min(1, tl / 0.3))
        _put(cv, "同じ台が、島に残る", 50, (x1 + x2) / 2 + 20, y + 230, a * k, color=(240, 245, 255), glow=SHOUNIN_C, glow_a=0.4)
        px = x1 + (x2 - x1) * 0.82
        _ring(cv, px, y - 150, 70 + 60 * ease_out(prog(tl, 0, 0.5)), 5, SHOUNIN_C, a * (1 - prog(tl, 0, 0.6)), 1.0)
    if m_kigen is not None and t >= m_kigen:
        tl = t - m_kigen
        k = ease_out_back(min(1, tl / 0.3))
        _put(cv, "？", 70, x2 + 70, y - 90 - 6 * math.sin(tl * 4), a * min(1, tl / 0.2), 0.7 + 0.3 * k, color=(255, 255, 255), glow=SHOUNIN_C, glow_a=0.5)
        _put(cv, "認定にも期限", 32, x2 + 40, y + 160, a * min(1, tl / 0.25), color=(225, 235, 250), glow=SHOUNIN_C, glow_a=0.2, weight="bold")


def _doc(col, w=70):
    key = ("doc06", col, w)
    if key not in _C:
        h = int(w * 1.3)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(2, 2), (w - 22, 2), (w - 3, 21), (w - 3, h - 3), (2, h - 3)], fill=(245, 245, 250, 250), outline=col + (255,))
        d.polygon([(w - 22, 2), (w - 22, 21), (w - 3, 21)], fill=col + (200,))
        for i in range(4):
            d.line((12, 32 + i * 14, w - 14, 32 + i * 14), fill=(150, 160, 180, 230), width=4)
        _C[key] = im
    return _C[key]


def _lens(cv, cx, cy, r, a, col):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (255,), width=10, fill=col + (40,))
    d.line((cx + r * 0.7, cy + r * 0.7, cx + r * 1.5, cy + r * 1.5), fill=col + (255,), width=18)
    cv.alpha_composite(fade(lay, a))


def _nyukae(cv, t, fx):
    """入替の流れ：新台 → 書類（検定の写し・保証書）→ 承認（公安委員会）→ 営業。承認のときに、下の「実地調査（警察が店に来る）」とつながる。
    「一部省く」で実地調査の箱が薄くなり「一部省略」のはんこ。省いた中身は描かない（都道府県警察の判断で、公表されていない）"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.64 * a)
    s0 = fx["start"]
    m_sho = _m(fx, "shorui", default=s0 + 0.5)
    m_hos = _m(fx, "hosho", default=m_sho + 1.0)
    m_ona = _m(fx, "onaji")
    m_kuru = _m(fx, "kuru")
    m_jic = _m(fx, "jicchi")
    m_fus = _m(fx, "fusei")
    m_hab = _m(fx, "habuku")
    m_tam = _m(fx, "tameshi")
    m_heru = _m(fx, "heru")
    cy = 360
    xs = [W / 2 - 660, W / 2 - 220, W / 2 + 220, W / 2 + 660]
    jx, jy = xs[2], cy + 250
    t_app = [s0 + 0.1, m_sho - 0.1, (m_ona + 0.8) if m_ona else None, (m_ona + 1.4) if m_ona else None]
    t_jic = (m_kuru - 0.1) if m_kuru else None
    nodes = [("新台", "店に届く", (235, 240, 250)), ("書類", "検定の写し・保証書", GOLDC), ("承認", "公安委員会", SHOUNIN_C),
             ("営業", "打てるように", OK_C)]
    hab_k = ease_out(prog(t, m_hab, 0.5)) if m_hab is not None else 0.0
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(3):
        ta = t_app[i + 1]
        if ta is None or t < ta - 0.2:
            continue
        k = ease_out(prog(t, ta - 0.2, 0.4))
        _arrow(d, (xs[i] + 150, cy), (xs[i + 1] - 150, cy), (210, 215, 230), 0.9, 6, k)
    if t_jic is not None and t >= t_jic:   # 承認 ⇔ 実地調査（承認のときに）
        k = ease_out(prog(t, t_jic, 0.4))
        al = 0.9 * (1 - 0.6 * hab_k)
        _arrow(d, (jx - 40, cy + 85), (jx - 40, jy - 85), POLICE_C, al, 6, k, dash=True)
        _arrow(d, (jx + 40, jy - 85), (jx + 40, cy + 85), POLICE_C, al, 6, k, dash=True)
    cv.alpha_composite(fade(lay, a))
    if t_jic is not None and t >= t_jic + 0.3:
        _put(cv, "承認のときに", 30, jx + 170, (cy + jy) / 2, a * ease_out(prog(t, t_jic + 0.3, 0.3)) * (1 - 0.6 * hab_k),
             color=POLICE_C, glow=POLICE_C, glow_a=0.2, weight="bold")
    for i, (lab, sub, col) in enumerate(nodes):
        ta = t_app[i]
        if ta is None or t < ta:
            continue
        k = ease_out_back(min(1, (t - ta) / 0.4))
        al = a * min(1, (t - ta) / 0.25)
        w = 300 if i != 1 else 330
        _pput(cv, _node(lab, sub, col, w, 150), xs[i], cy + 20 * (1 - k), al, 0.85 + 0.15 * k)
        if i == 0:
            _pput(cv, _dai(54, (235, 240, 250)), xs[0], cy - 150, al)
    if t_jic is not None and t >= t_jic:
        k = ease_out_back(min(1, (t - t_jic) / 0.4))
        al = a * min(1, (t - t_jic) / 0.25) * (1 - 0.55 * hab_k)
        _pput(cv, _node("実地調査", "警察が店に来る", POLICE_C, 320, 150), jx, jy + 20 * (1 - k), al, 0.85 + 0.15 * k)
    # 書類と保証書が箱へ飛ぶ
    for j, (tt, lab) in enumerate(((m_sho, "検定の写し"), (m_hos, "保証書"))):
        if tt is None or t < tt:
            continue
        tl = t - tt
        k = ease_in_out(min(1, tl / 0.6))
        sx, sy = xs[0] + 40, cy - 125
        ex, ey = xs[1] - 80 + 160 * j, cy - 125
        x = sx + (ex - sx) * k; yy = sy + (ey - sy) * k - 90 * math.sin(math.pi * k)
        _pput(cv, _doc(GOLDC if j == 0 else (255, 150, 120)), x, yy, a)
        if k >= 1:
            _put(cv, lab, 28, ex, ey - 72, a * min(1, (tl - 0.6) / 0.2), color=(240, 240, 250), glow=GOLDC, glow_a=0.2, weight="bold")
    if m_ona is not None and t >= m_ona:
        k = ease_out(prog(t, m_ona, 0.3))
        _put(cv, "中身＝検定に通った型式", 34, xs[1], cy + 130, a * k, color=GOLDC, glow=GOLDC, glow_a=0.2, weight="bold")
    # 実地調査：虫めがね
    if m_jic is not None and t >= m_jic and hab_k < 1:
        tl = t - m_jic
        k = ease_out_back(min(1, tl / 0.35))
        ox = 22 * math.sin(tl * 2.2)
        _lens(cv, jx + 230 + ox, jy - 20, 44 * k, a * min(1, tl / 0.2) * (1 - hab_k), POLICE_C)
    if m_fus is not None and t >= m_fus:
        tl = t - m_fus
        k = ease_out(min(1, tl / 0.3))
        _put(cv, "不正改造を防ぐ", 40, jx - 400, jy, a * k * (1 - 0.6 * hab_k), color=(255, 255, 255), glow=RED_C, glow_a=0.4)
        if tl < 0.6:
            _ring(cv, jx, jy, 170 + 100 * ease_out(prog(tl, 0, 0.5)), 6, RED_C, a * (1 - prog(tl, 0, 0.6)), 0.6)
    if m_hab is not None and t >= m_hab:
        tl = t - m_hab
        kk = ease_out(min(1, tl / 0.22))
        st = _stamp("一部省略", GOLDC, 64).rotate(-9, resample=Image.BICUBIC, expand=True)
        _pput(cv, st, jx, jy - 10, a * kk, 1.7 - 0.7 * kk)
        if tl > 0.2:
            cv.alpha_composite(fade(_edge(GOLDC), 0.25 * a * math.exp(-(tl - 0.2) / 0.45)))
    if m_tam is not None and t >= m_tam:
        k = ease_out(prog(t, m_tam, 0.3))
        _put(cv, "一部の県で試した", 34, xs[3] + 20, jy - 30, a * k, color=(225, 235, 245), glow=OK_C, glow_a=0.2, weight="bold")
        _put(cv, "→ 特に支障なし（報道）", 34, xs[3] + 20, jy + 20, a * k, color=(225, 235, 245), glow=OK_C, glow_a=0.2, weight="bold")
    if m_heru is not None and t >= m_heru:
        tl = t - m_heru
        k = ease_out_back(min(1, tl / 0.3))
        _put(cv, "警察の手間 ↓", 52, jx - 420, jy + 70, a * min(1, tl / 0.2), 0.8 + 0.2 * k, color=POLICE_C, glow=POLICE_C, glow_a=0.5)


def _keisan(cv, t, fx):
    """20台の入替で：5,200＋40×20＝6,000円 → 3,900＋30×20＝4,500円。差は「−1,500円」。「溶ける」で硬貨が落ちて消える"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.64 * a)
    s0 = fx["start"]
    m20 = _m(fx, "dai20", default=s0 + 0.2)
    m_o = _m(fx, "o6000", default=m20 + 1.0)
    m_n = _m(fx, "n4500", default=m_o + 0.8)
    m_s = _m(fx, "s1500", default=m_n + 1.0)
    m_t = _m(fx, "toke")
    m_k = _m(fx, "keiei")
    # 20台
    for i in range(20):
        ti = m20 + 0.04 * i
        r, c = divmod(i, 10)
        x = W / 2 - 4.5 * 82 + c * 82; y = 165 + r * 95
        lit = 1.0 if t >= ti else 0.35
        k = ease_out_back(min(1, max(0, (t - ti) / 0.25)))
        _pput(cv, _dai(54, SHOUNIN_C, lit), x, y, a * ease_out(prog(t, s0, 0.4)), 0.85 + 0.15 * k if t >= ti else 0.85)
    if t >= m20 + 0.8:
        _put(cv, "20台を入れ替える承認", 34, W / 2, 352, a * ease_out(prog(t, m20 + 0.8, 0.3)), color=SHOUNIN_C, glow=SHOUNIN_C, glow_a=0.2, weight="bold")
    rows = [("今", "5,200 ＋ 40 × 20 ＝", 6000, (230, 235, 245), m_o, 440), ("案", "3,900 ＋ 30 × 20 ＝", 4500, SHOUNIN_C, m_n, 560)]
    for lab, fml, v, col, tt, y in rows:
        if t < tt - 0.5:
            continue
        k = ease_out(prog(t, tt - 0.5, 0.35))
        dim = 0.6 if (lab == "今" and t >= m_n) else 1.0
        _put(cv, lab, 40, W / 2 - 640, y, a * k * dim, color=col, glow=col, glow_a=0.2)
        _put(cv, fml, 54, W / 2 - 240, y, a * k * dim, color=col, glow=col, glow_a=0.15, weight="bold")
        if t >= tt:
            kk = ease_out_back(min(1, (t - tt) / 0.35))
            _yen(cv, v, 96, W / 2 + 330, y, a * min(1, (t - tt) / 0.2) * dim, base=col, scale=0.8 + 0.2 * kk)
    if t >= m_n:
        _strike(cv, W / 2 + 180, 458, W / 2 + 490, 422, ease_out(min(1, (t - m_n) / 0.25)), a, width=10)
    if t >= m_s:
        tl = t - m_s
        k = ease_out_back(min(1, tl / 0.35))
        _put(cv, "1回で", 40, W / 2 - 330, 700, a * min(1, tl / 0.2), color=(230, 235, 245), glow=RED_C, glow_a=0.2)
        _mput(cv, "−1,500円", 108, W / 2 + 60, 700, a * min(1, tl / 0.2), 0.7 + 0.3 * k, base=RED_C, glow_a=0.6)
        if tl < 0.6:
            cv.alpha_composite(fade(_edge(RED_C), 0.25 * a * math.exp(-tl / 0.4)))
    if m_t is not None and t >= m_t:
        tl = t - m_t
        for i in range(6):
            ti = 0.1 * i
            if tl < ti:
                continue
            u = tl - ti
            x = W / 2 + 470 + (i - 2.5) * 40
            y = 640 + 260 * u * u
            _pput(cv, _coin(52), x, y, a * max(0, 1 - u / 1.1))
    if m_k is not None and t >= m_k:
        k = ease_out(prog(t, m_k, 0.3))
        _put(cv, "店の経営が楽になる額ではない", 36, W / 2, 805, a * k, color=(225, 230, 240), glow=GOLDC, glow_a=0.1, weight="bold")


# ---------------------------------------------------------------- ニュース第7回：賞品の上限（図解のアニメ）
PRIZE_C = (255, 196, 90)     # 賞品
LINE_C = (240, 80, 70)       # 上限の線
OKC = (110, 220, 160)


def _yicon(kind, size, col):
    """要望の札のアイコン（その場で描く簡単な図形）：tag 値札＋上向き矢印／net 端末と回線／code デジタルのコード券"""
    key = ("yicon07", kind, size, col)
    if key not in _C:
        s = size
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        c = col + (255,)
        if kind == "tag":
            d.polygon([(s * 0.12, s * 0.42), (s * 0.42, s * 0.12), (s * 0.78, s * 0.12), (s * 0.78, s * 0.48), (s * 0.48, s * 0.78)], outline=c, width=max(3, s // 18))
            d.ellipse((s * 0.6, s * 0.22, s * 0.7, s * 0.32), fill=c)
            d.line((s * 0.86, s * 0.9, s * 0.86, s * 0.5), fill=c, width=max(4, s // 14))
            d.polygon([(s * 0.86, s * 0.38), (s * 0.76, s * 0.54), (s * 0.96, s * 0.54)], fill=c)
        elif kind == "net":
            d.rounded_rectangle((s * 0.3, s * 0.1, s * 0.7, s * 0.9), s * 0.07, outline=c, width=max(3, s // 18))
            d.line((s * 0.42, s * 0.8, s * 0.58, s * 0.8), fill=c, width=max(3, s // 20))
            for r in (0.16, 0.26):
                d.arc((s * (0.5 - r), s * (0.42 - r), s * (0.5 + r), s * (0.42 + r)), 220, 320, fill=c, width=max(3, s // 22))
            d.ellipse((s * 0.47, s * 0.39, s * 0.53, s * 0.45), fill=c)
        else:
            d.rounded_rectangle((s * 0.08, s * 0.24, s * 0.92, s * 0.76), s * 0.08, outline=c, width=max(3, s // 18))
            for i in range(9):
                x = s * (0.18 + 0.075 * i); w = s * (0.02 if i % 3 else 0.035)
                d.rectangle((x, s * 0.36, x + w, s * 0.6), fill=c)
            d.line((s * 0.18, s * 0.67, s * 0.82, s * 0.67), fill=c, width=max(2, s // 30))
        _C[key] = im
    return _C[key]


def _ycard(n, title, sub, kind, col, dim=1.0):
    key = ("ycard07", n, title, sub, kind, col, round(dim, 2))
    if key not in _C:
        w, h = 470, 520
        c = tuple(int(v * dim) for v in col)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 30, fill=(16, 20, 30, 238), outline=c + (255,), width=5)
        d.ellipse((w / 2 - 44, 26, w / 2 + 44, 114), fill=c + (255,))
        d.text((w / 2, 71), str(n), font=ui.font("black", 60), fill=(20, 22, 30, 255), anchor="mm")
        im.alpha_composite(_yicon(kind, 170, c), (int(w / 2 - 85), 130))
        f = ui.font("black", 42)
        for i, ln in enumerate(title.split("\n")):
            d.text((w / 2, 350 + i * 54), ln, font=f, fill=(240, 242, 250, 255), anchor="mm")
        d.text((w / 2, 470), sub, font=ui.font("bold", 26), fill=c + (230,), anchor="mm")
        _C[key] = im
    return _C[key]


def _youbou3(cv, t, fx):
    """ホール4団体の要望3つの札が順に立つ。「貸玉の話」で4枚目の灰色の札「貸玉の料金の見直し」に「入っていない」。
    「出す賞品」で3枚をまとめる枠「どれも、出す賞品の話」"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.64 * a)
    s0 = fx["start"]
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "ホール4団体 → 警察庁　3つの要望（2026年10月26日）", 34, W / 2, 128, a * hd, color=(225, 230, 240), glow=PRIZE_C, glow_a=0.12, weight="bold")
    m1 = _m(fx, "c1", default=s0 + 0.8)
    m2 = _m(fx, "c2", default=m1 + 1.5)
    m3 = _m(fx, "c3", default=m2 + 1.2)
    mk = _m(fx, "kashi")
    ms = _m(fx, "shohin")
    cards = [(1, "賞品の値段の\n上限の引き上げ", "今は 9,600円＋税", "tag", PRIZE_C, m1),
             (2, "賞品の交換の\nオンライン化", "店のカウンターの外へ", "net", (110, 190, 255), m2),
             (3, "デジタルの\n賞品", "形のない賞品", "code", (200, 160, 255), m3)]
    shift, gap, base = 0.0, 520, 1.0
    if mk is not None and t >= mk:
        q = ease_in_out(min(1, (t - mk) / 0.5))
        shift, gap, base = -215 * q, 520 - 90 * q, 1.0 - 0.14 * q
    for i, (n, ti, su, kd, col, tt) in enumerate(cards):
        if t < tt - 0.1:
            continue
        k = ease_out_back(min(1, max(0, (t - tt + 0.1) / 0.45)))
        al = a * min(1, (t - tt + 0.1) / 0.25)
        x = W / 2 + (i - 1) * gap + shift
        _pput(cv, _ycard(n, ti, su, kd, col), x, 520 + 40 * (1 - k), al, (0.86 + 0.14 * k) * base)
        tl = t - tt
        if 0 < tl < 0.6:
            _ring(cv, x, 290, 60 + 120 * ease_out(tl / 0.6), 4, col, al * (1 - tl / 0.6), 0.5)
    if mk is not None and t >= mk:
        tl = t - mk
        k = ease_out_back(min(1, tl / 0.4))
        x = 1630 + 120 * (1 - k)
        al = a * min(1, tl / 0.25)
        _pput(cv, _ycard(4, "貸玉の料金の\n見直し", "7月には話に出た", "tag", (150, 155, 170), 0.6), x, 520, al * 0.85, 0.74)
        if tl > 0.45:
            kb = ease_out_back(min(1, (tl - 0.45) / 0.3))
            _pput(cv, _stamp("入っていない", RED_C, 52).rotate(-10, resample=Image.BICUBIC, expand=True), x, 655, al * min(1, (tl - 0.45) / 0.15), 1.5 - 0.5 * kb)
    if ms is not None and t >= ms:
        tl = t - ms
        k = ease_out(min(1, tl / 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0 = W / 2 - gap - 230 * base + shift; x1 = W / 2 + gap + 230 * base + shift
        d.rounded_rectangle((x0, 236, x1, 806), 40, outline=PRIZE_C + (int(255 * k),), width=6)
        cv.alpha_composite(fade(lay, a))
        _put(cv, "どれも「出す賞品」の話", 44, (x0 + x1) / 2, 206, a * k, color=PRIZE_C, glow=PRIZE_C, glow_a=0.35)


def _kotowari(cv, t, fx):
    """前の提案「賞品の上限を3万円に」→ 警察庁の回答「認められない」のはんこ → 理由の札2枚 → 「あくまで遊技」で上限の線が
    遊技（上・青）と賭博（下・赤）を分ける → 「線なんや」で線が光る。回答の文面は内閣府の資料（構造改革特区）の要約"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m_a = _m(fx, "ans", default=s0 + 1.0)
    m_r1 = _m(fx, "r1")
    m_k = _m(fx, "kimochi")
    m_r2 = _m(fx, "r2")
    m_y = _m(fx, "yugi")
    m_s = _m(fx, "sen")
    after_y = m_y is not None and t >= m_y
    # 左：提案の紙
    kd = ease_out(prog(t, s0, 0.45))
    if not after_y or t < m_y + 0.6:
        ay = a * (1 - (ease_in_out(min(1, (t - m_y) / 0.6)) if after_y else 0))
        _pput(cv, _panel(620, 560, PRIZE_C, "前に出された提案"), W / 2 - 520, 520 + 30 * (1 - kd), ay * kd)
        _put(cv, "賞品の上限を", 46, W / 2 - 520, 380, ay * kd, color=(235, 238, 248), glow=PRIZE_C, glow_a=0.1)
        _yen(cv, 30000, 110, W / 2 - 520, 490, ay * kd, base=PRIZE_C)
        _put(cv, "にしてほしい", 46, W / 2 - 520, 600, ay * kd, color=(235, 238, 248), glow=PRIZE_C, glow_a=0.1)
        _put(cv, "国の構造改革特区の制度への提案", 28, W / 2 - 520, 668 if t < m_a else -100, ay * kd, color=(200, 205, 220), glow=PRIZE_C, glow_a=0.05, weight="bold")
        if t >= m_a:
            tl = t - m_a
            kb = ease_out_back(min(1, tl / 0.3))
            _pput(cv, _stamp("認められない", RED_C, 58).rotate(8, resample=Image.BICUBIC, expand=True), W / 2 - 520, 680, ay * min(1, tl / 0.12), 1.6 - 0.6 * kb)
            _put(cv, "警察庁の回答", 28, W / 2 - 520, 768, ay * min(1, tl / 0.3), color=RED_C, glow=RED_C, glow_a=0.2, weight="bold")
            if tl < 0.5:
                cv.alpha_composite(fade(_edge(RED_C), 0.25 * a * math.exp(-tl / 0.35)))
        # 右：理由2つ
        for i, (mm, lab, l1, l2) in enumerate(((m_r1, "理由 1", "客の射幸心を", "著しくそそるおそれ"),
                                                (m_r2, "理由 2", "賭博罪に当たると", "評価されるおそれ"))):
            if mm is None or t < mm - 0.1:
                continue
            k = ease_out_back(min(1, max(0, (t - mm + 0.1) / 0.4)))
            al = ay * min(1, (t - mm + 0.1) / 0.2)
            y = 360 + i * 290
            x = W / 2 + 400 + 60 * (1 - k)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((x - 360, y - 115, x + 360, y + 115), 26, fill=(26, 16, 18, 238), outline=RED_C + (255,), width=5)
            cv.alpha_composite(fade(lay, al))
            _put(cv, lab, 30, x - 270, y - 72, al, color=RED_C, glow=RED_C, glow_a=0.2, weight="bold")
            _put(cv, l1, 46, x, y - 10, al, color=(240, 242, 250), glow=RED_C, glow_a=0.1)
            _put(cv, l2, 46, x, y + 54, al, color=(240, 242, 250), glow=RED_C, glow_a=0.1)
            if i == 0 and m_k is not None and t >= m_k:
                kk = ease_out(prog(t, m_k, 0.3))
                _put(cv, "＝ 偶然の利益をねらう気持ち", 28, x + 90, y - 72, al * kk, color=(255, 210, 200), glow=RED_C, glow_a=0.1, weight="bold")
    if not after_y:
        return
    # 上限の線：遊技と賭博を分ける
    tl = t - m_y
    k = ease_out(min(1, max(0, tl - 0.3) / 0.6))
    if k <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((160, 200, W - 160, 520), fill=(30, 70, 130, int(120 * k)))
    d.rectangle((160, 560, W - 160, 835), fill=(120, 30, 30, int(110 * k)))
    cv.alpha_composite(fade(lay, a))
    _put(cv, "遊技", 120, W / 2, 360, a * k, color=(150, 200, 255), glow=(60, 150, 255), glow_a=0.4)
    _put(cv, "賞品に上限がある遊び", 34, W / 2, 460, a * k, color=(210, 228, 255), glow=(60, 150, 255), glow_a=0.1, weight="bold")
    _put(cv, "賭博", 120, W / 2, 680, a * k * 0.8, color=(255, 170, 160), glow=RED_C, glow_a=0.3)
    _put(cv, "刑法の賭博罪", 34, W / 2, 785, a * k * 0.8, color=(255, 210, 200), glow=RED_C, glow_a=0.1, weight="bold")
    glow = 0.0
    if m_s is not None and t >= m_s:
        glow = math.exp(-(t - m_s) / 0.6)
    lw = int(12 + 14 * glow)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x1 = 160 + (W - 320) * k
    d.line((160, 540, x1, 540), fill=PRIZE_C + (255,), width=lw)
    cv.alpha_composite(fade(lay.filter(ImageFilter.GaussianBlur(2 + 6 * glow)), a))
    cv.alpha_composite(fade(lay, a))
    _put(cv, "賞品の上限", 36, 330, 500, a * k, color=PRIZE_C, glow=PRIZE_C, glow_a=0.3)
    if m_s is not None and t >= m_s:
        _sparks(cv, W / 2, 540, t - m_s, a, n=60, seed=7, color=(255, 225, 150), grav=300)
        if t - m_s < 0.5:
            cv.alpha_composite(fade(_edge(PRIZE_C), 0.3 * a * math.exp(-(t - m_s) / 0.35)))


def _gicon(kind, size, col, lit=1.0):
    """賞品のアイコン：snack お菓子の箱／soap 洗剤のボトル／game 携帯ゲーム機の形（実在の製品の形・ロゴは描かない）"""
    key = ("gicon07", kind, size, col, round(lit, 2))
    if key not in _C:
        s = size
        c = tuple(int(v * lit) for v in col) + (255,)
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        wd = max(3, s // 20)
        if kind == "snack":
            d.rounded_rectangle((s * 0.18, s * 0.3, s * 0.82, s * 0.86), s * 0.06, fill=(40, 30, 20, 230), outline=c, width=wd)
            d.polygon([(s * 0.18, s * 0.3), (s * 0.3, s * 0.16), (s * 0.7, s * 0.16), (s * 0.82, s * 0.3)], outline=c, width=wd)
            d.ellipse((s * 0.38, s * 0.46, s * 0.62, s * 0.7), outline=c, width=wd)
        elif kind == "soap":
            d.rounded_rectangle((s * 0.26, s * 0.3, s * 0.74, s * 0.9), s * 0.12, fill=(20, 34, 48, 230), outline=c, width=wd)
            d.rectangle((s * 0.4, s * 0.14, s * 0.6, s * 0.3), outline=c, width=wd)
            d.line((s * 0.6, s * 0.18, s * 0.74, s * 0.18), fill=c, width=wd)
            d.ellipse((s * 0.4, s * 0.52, s * 0.6, s * 0.72), outline=c, width=wd)
        else:
            d.rounded_rectangle((s * 0.06, s * 0.28, s * 0.94, s * 0.74), s * 0.14, fill=(24, 24, 36, 235), outline=c, width=wd)
            d.rounded_rectangle((s * 0.3, s * 0.34, s * 0.7, s * 0.68), s * 0.03, outline=c, width=max(2, wd - 1))
            d.line((s * 0.14, s * 0.51, s * 0.24, s * 0.51), fill=c, width=wd); d.line((s * 0.19, s * 0.45, s * 0.19, s * 0.57), fill=c, width=wd)
            d.ellipse((s * 0.78, s * 0.42, s * 0.86, s * 0.5), fill=c); d.ellipse((s * 0.74, s * 0.53, s * 0.82, s * 0.61), fill=c)
        _C[key] = im
    return _C[key]


def _haba(cv, t, fx):
    """賞品の値段の目盛り（左が安い→右が高い）。お菓子・洗剤は上限の線より下で並べられる。
    「1万560円」で赤い上限の線（9,600円＋税）が立ち、線の向こうのゲーム機は灰色＋「1個では出せない」。
    「上限が上がれば」で線が右へ動いて「？」（金額は示していない）、ゲーム機が明るく並ぶ側に入る。ゲーム機の値段の数字は出さない"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.64 * a)
    s0 = fx["start"]
    m_n = _m(fx, "now", default=s0 + 0.8)
    m_u = _m(fx, "up")
    m_g = _m(fx, "game")
    m_k = _m(fx, "kaeru")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "賞品1個の値段", 34, W / 2, 128, a * hd, color=(225, 230, 240), glow=PRIZE_C, glow_a=0.1, weight="bold")
    # 目盛りの矢印
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    xa, xb, yb = 180, W - 180, 760
    d.line((xa, yb, xa + (xb - xa) * hd, yb), fill=(200, 205, 220, 230), width=6)
    if hd > 0.95:
        d.polygon([(xb + 10, yb), (xb - 26, yb - 18), (xb - 26, yb + 18)], fill=(200, 205, 220, 230))
    cv.alpha_composite(fade(lay, a))
    _put(cv, "安い", 30, xa + 40, yb + 46, a * hd, color=(190, 195, 210), glow=GOLDC, glow_a=0.05, weight="bold")
    _put(cv, "高い", 30, xb - 40, yb + 46, a * hd, color=(190, 195, 210), glow=GOLDC, glow_a=0.05, weight="bold")
    # 上限の線（位置）
    x_now = 900
    x_new = 1560
    ku = 0.0
    if m_u is not None and t >= m_u:
        ku = ease_in_out(min(1, (t - m_u) / 0.9))
    xl = x_now + (x_new - x_now) * ku
    # 賞品（下に並ぶ）
    items = [("snack", 330, s0 + 0.3), ("soap", 560, s0 + 0.5)]
    for kd, x, tt in items:
        if t >= tt:
            k = ease_out_back(min(1, (t - tt) / 0.35))
            _pput(cv, _gicon(kd, 170, OKC), x, 600, a * min(1, (t - tt) / 0.2), 0.7 + 0.3 * k)
    gx = 1240
    game_ok = ku > 0.75
    tg = s0 + 0.7
    if t >= tg:
        k = ease_out_back(min(1, (t - tg) / 0.35))
        lit = 1.0 if game_ok else 0.45
        bounce = 0.0
        if m_k is not None and t >= m_k:
            bounce = -40 * abs(math.sin((t - m_k) * 7)) * math.exp(-(t - m_k) / 0.6)
        sc = (0.7 + 0.3 * k) * (1.0 + 0.12 * ease_out(min(1, max(0, (t - m_g) / 0.3))) if m_g is not None and t >= m_g else 0.7 + 0.3 * k)
        _pput(cv, _gicon("game", 220, OKC if game_ok else (170, 175, 190), lit), gx, 590 + bounce, a * min(1, (t - tg) / 0.2), sc)
        _put(cv, "ゲーム機", 32, gx, 730, a * min(1, (t - tg) / 0.3), color=(225, 230, 240), glow=GOLDC, glow_a=0.05, weight="bold")
    if t >= m_n - 0.2:
        kl = ease_out(min(1, max(0, (t - m_n + 0.2) / 0.4)))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rectangle((xl - 7, 760 - 560 * kl, xl + 7, 790), fill=LINE_C + (240,))
        if ku <= 0:
            d.rectangle((xl + 7, 220, xb, 750), fill=(120, 30, 30, int(55 * kl)))
        cv.alpha_composite(fade(lay, a))
        if ku < 0.5:
            al = a * kl * (1 - ku * 2)
            _put(cv, "上限 10,560円", 44, x_now, 240, al, color=LINE_C, glow=LINE_C, glow_a=0.3)
            _put(cv, "（9,600円＋消費税10%）", 28, x_now, 292, al, color=(255, 200, 195), glow=LINE_C, glow_a=0.1, weight="bold")
            if not game_ok and t >= m_n + 0.4:
                kb = ease_out_back(min(1, (t - m_n - 0.4) / 0.3))
                _pput(cv, _stamp("1個では出せない", RED_C, 40).rotate(-8, resample=Image.BICUBIC, expand=True), gx, 440, al * min(1, (t - m_n - 0.4) / 0.15), 1.4 - 0.4 * kb)
        if ku > 0:
            _put(cv, "上限 ？", 52, xl, 240, a * ku, color=LINE_C, glow=LINE_C, glow_a=0.35)
            _put(cv, "金額は示していない", 28, xl, 292, a * ku, color=(255, 200, 195), glow=LINE_C, glow_a=0.1, weight="bold")
        if game_ok:
            kk = ease_out(min(1, (ku - 0.75) / 0.25))
            _put(cv, "1個の賞品として出せる", 36, gx, 440, a * kk, color=OKC, glow=OKC, glow_a=0.3)
            if m_g is not None and 0 < t - m_g < 1.1:
                _sparks(cv, gx, 590, t - m_g, a, n=40, seed=11, color=(190, 255, 220), grav=200, dur=1.1)


# ---------------------------------------------------------------- ニュース第8回：広告宣伝ガイドライン第4版（図解のアニメ）
AD_C = (110, 190, 255)       # 広告（全体）
SHUZAI_C = (255, 150, 90)    # 取材
DATA_C = (120, 230, 200)     # データ


def _barv(cv, x, ybase, w, hmax, frac, col, a, glow=0.0):
    """縦の棒（下から伸びる）"""
    if a <= 0 or frac <= 0:
        return
    h = hmax * frac
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - w / 2, ybase - h, x + w / 2, ybase), min(12, h / 2), fill=col + (235,))
    if h > 30:
        d.rounded_rectangle((x - w / 2 + 8, ybase - h + 8, x - w / 2 + 22, ybase - 8), 6, fill=(255, 255, 255, 60))
    if glow > 0:
        cv.alpha_composite(fade(lay.filter(ImageFilter.GaussianBlur(12)), a * glow))
    cv.alpha_composite(fade(lay, a))


def _kensu(cv, t, fx):
    """是正勧告の件数：左は全体（626件 → 404件、−約35%）、右は第三者取材等（57件 → 98件、約1.7倍）。
    数字はカウントアップ。全体は縮み、取材は伸びる。数字は日遊協の報告（2026年12月4日の報道）"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m6 = _m(fx, "n626")
    m4 = _m(fx, "n404", default=s0 + 0.6)
    if m6 is None:
        m6 = m4 - 0.9
    m_g = _m(fx, "gen", default=m4 + 1.2)
    m_s = _m(fx, "shuzai")
    m_98 = _m(fx, "n98")
    m_b = _m(fx, "bai")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "広告宣伝ガイドラインの是正勧告の件数", 36, W / 2, 128, a * hd, color=(225, 230, 240), glow=AD_C, glow_a=0.12, weight="bold")
    yb, hmax = 760, 340
    scale = hmax / 626
    # 左：全体
    lx = [W / 2 - 560, W / 2 - 300]
    show_l = ease_out(prog(t, s0 + 0.2, 0.4))
    _put(cv, "全体", 44, W / 2 - 430, 190, a * show_l, color=AD_C, glow=AD_C, glow_a=0.3)
    for i, (lab, v, tt, col) in enumerate((("2025年\n下半期", 626, m6, (150, 165, 190)), ("2026年\n上半期", 404, m4, AD_C))):
        if t < tt - 0.3:
            continue
        k = ease_out(min(1, max(0, (t - tt + 0.3) / 0.7)))
        _barv(cv, lx[i], yb, 150, v * scale, k, col, a, glow=0.4 if i == 1 else 0)
        n = int(round(v * k))
        _mnum(cv, f"{n}", 64, lx[i], yb - v * scale * k - 48, a * min(1, (t - tt + 0.3) / 0.2), base=col if i else (210, 215, 230))
        for j, ln in enumerate(lab.split("\n")):
            _put(cv, ln, 28, lx[i], yb + 34 + j * 34, a, color=(210, 215, 230), glow=AD_C, glow_a=0.05, weight="bold")
    if t >= m_g:
        tl = t - m_g
        k = ease_out_back(min(1, tl / 0.35))
        _mput(cv, "約35%減", 64, W / 2 - 430, 280, a * min(1, tl / 0.2), 0.7 + 0.3 * k, base=AD_C, glow_a=0.6)
        # 下向き矢印
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, y0, x1, y1 = lx[0] + 80, yb - 626 * scale - 10, lx[1] - 80, yb - 404 * scale - 10
        kk = ease_out(min(1, tl / 0.4))
        d.line((x0, y0, x0 + (x1 - x0) * kk, y0 + (y1 - y0) * kk), fill=AD_C + (230,), width=8)
        cv.alpha_composite(fade(lay, a))
        if tl < 0.5:
            cv.alpha_composite(fade(_edge(AD_C), 0.2 * a * math.exp(-tl / 0.4)))
    # 右：第三者取材等
    if m_s is None or t < m_s - 0.2:
        return
    rx = [W / 2 + 300, W / 2 + 560]
    ks = ease_out(prog(t, m_s - 0.2, 0.4))
    _put(cv, "第三者取材など", 44, W / 2 + 430, 190, a * ks, color=SHUZAI_C, glow=SHUZAI_C, glow_a=0.3)
    m98 = m_98 if m_98 is not None else m_s + 1.0
    for i, (lab, v, tt, col) in enumerate((("2025年\n下半期", 57, m_s, (190, 170, 160)), ("2026年\n上半期", 98, m98, SHUZAI_C))):
        if t < tt - 0.2:
            continue
        k = ease_out(min(1, max(0, (t - tt + 0.2) / 0.6)))
        hh = v * scale * 2.8   # 取材は目盛りを2.6倍に（右の枠の中で見えるように）
        _barv(cv, rx[i], yb, 150, hh, k, col, a, glow=0.6 if i == 1 else 0)
        n = int(round(v * k))
        _mnum(cv, f"{n}", 64, rx[i], yb - hh * k - 48, a * min(1, (t - tt + 0.2) / 0.2), base=col if i else (225, 215, 205))
        for j, ln in enumerate(lab.split("\n")):
            _put(cv, ln, 28, rx[i], yb + 34 + j * 34, a, color=(210, 215, 230), glow=SHUZAI_C, glow_a=0.05, weight="bold")
    _put(cv, "※こちらの棒は目盛りを拡大", 22, W / 2 + 430, 232, a * ks * 0.9, color=(170, 175, 190), glow=SHUZAI_C, glow_a=0.0, weight="bold")
    if m_b is not None and t >= m_b:
        tl = t - m_b
        k = ease_out_back(min(1, tl / 0.35))
        _mput(cv, "約1.7倍", 64, W / 2 + 430, 280, a * min(1, tl / 0.2), 0.7 + 0.3 * k, base=SHUZAI_C, glow_a=0.6)
        if tl < 0.6:
            cv.alpha_composite(fade(_edge(SHUZAI_C), 0.25 * a * math.exp(-tl / 0.4)))
            _sparks(cv, rx[1], yb - 98 * scale * 2.8, tl, a, n=40, seed=21, color=(255, 200, 150), grav=500, dur=0.9)


def _k4icon(kind, size, col):
    """検討の札のアイコン：cam 取材（カメラの形）／web 店の外の画面（窓とグラフ）／desk 経営者（机と書類）"""
    key = ("k4icon", kind, size, col)
    if key not in _C:
        s = size
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        c = col + (255,); wd = max(3, s // 18)
        if kind == "cam":
            d.rounded_rectangle((s * 0.1, s * 0.3, s * 0.9, s * 0.82), s * 0.08, outline=c, width=wd)
            d.rectangle((s * 0.34, s * 0.18, s * 0.6, s * 0.3), outline=c, width=wd)
            d.ellipse((s * 0.34, s * 0.4, s * 0.66, s * 0.72), outline=c, width=wd)
            d.ellipse((s * 0.74, s * 0.38, s * 0.82, s * 0.46), fill=c)
        elif kind == "web":
            d.rounded_rectangle((s * 0.08, s * 0.16, s * 0.92, s * 0.84), s * 0.06, outline=c, width=wd)
            d.line((s * 0.08, s * 0.3, s * 0.92, s * 0.3), fill=c, width=wd)
            for i, hh in enumerate((0.2, 0.36, 0.28, 0.44)):
                x = s * (0.22 + 0.16 * i)
                d.rectangle((x, s * (0.76 - hh), x + s * 0.09, s * 0.76), fill=c)
        else:
            d.rectangle((s * 0.08, s * 0.6, s * 0.92, s * 0.68), fill=c)
            d.line((s * 0.18, s * 0.68, s * 0.18, s * 0.9), fill=c, width=wd); d.line((s * 0.82, s * 0.68, s * 0.82, s * 0.9), fill=c, width=wd)
            d.polygon([(s * 0.3, s * 0.58), (s * 0.36, s * 0.2), (s * 0.66, s * 0.2), (s * 0.6, s * 0.58)], outline=c, width=wd)
            for i in range(3):
                y = s * (0.3 + 0.08 * i)
                d.line((s * 0.42, y, s * 0.58, y), fill=c, width=max(2, wd - 1))
        _C[key] = im
    return _C[key]


def _kcard(n, title, sub, kind, col, dim=1.0):
    key = ("kcard08", n, title, sub, kind, col, round(dim, 2))
    if key not in _C:
        w, h = 470, 520
        c = tuple(int(v * dim) for v in col)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 30, fill=(16, 20, 30, 238), outline=c + (255,), width=5)
        d.ellipse((w / 2 - 44, 26, w / 2 + 44, 114), fill=c + (255,))
        d.text((w / 2, 71), str(n), font=ui.font("black", 60), fill=(20, 22, 30, 255), anchor="mm")
        im.alpha_composite(_k4icon(kind, 170, c), (int(w / 2 - 85), 130))
        f = ui.font("black", 40)
        for i, ln in enumerate(title.split("\n")):
            d.text((w / 2, 350 + i * 52), ln, font=f, fill=(240, 242, 250, 255), anchor="mm")
        d.text((w / 2, 470), sub, font=ui.font("bold", 26), fill=c + (230,), anchor="mm")
        _C[key] = im
    return _C[key]


def _kentou3(cv, t, fx):
    """第4版で検討していること3つの札が順に立つ。2枚目（店の外のデータ）は少し大きく、緑の光。
    「取材とデータ」で1枚目と2枚目を枠で囲む。上に「検討中」の帯"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.64 * a)
    s0 = fx["start"]
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "広告宣伝ガイドライン 第4版の改訂で検討していること", 34, W / 2, 128, a * hd, color=(225, 230, 240), glow=AD_C, glow_a=0.12, weight="bold")
    m1 = _m(fx, "k1", default=s0 + 0.8)
    m2 = _m(fx, "k2", default=m1 + 1.6)
    m3 = _m(fx, "k3", default=m2 + 1.4)
    m12 = _m(fx, "k12")
    cards = [(1, "特定の機種の\n第三者取材", "判断の基準をはっきり", "cam", SHUZAI_C, m1),
             (2, "遊技の結果のデータ\n店の建物の外", "公開の制限", "web", DATA_C, m2),
             (3, "経営者への\n説明の要請", "（報道の言葉どおり）", "desk", (190, 180, 255), m3)]
    for i, (n, ti, su, kd, col, tt) in enumerate(cards):
        if t < tt - 0.1:
            continue
        k = ease_out_back(min(1, max(0, (t - tt + 0.1) / 0.45)))
        al = a * min(1, (t - tt + 0.1) / 0.25)
        x = W / 2 + (i - 1) * 520
        big = 1.06 if i == 1 else 1.0
        if i == 1 and t >= m2 + 0.3:
            pulse = 0.5 + 0.5 * math.sin((t - m2) * 4)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((x - 250, 250, x + 250, 790), 36, fill=DATA_C + (int(60 + 50 * pulse),))
            cv.alpha_composite(fade(lay.filter(ImageFilter.GaussianBlur(24)), al))
        _pput(cv, _kcard(n, ti, su, kd, col), x, 520 + 40 * (1 - k), al, (0.86 + 0.14 * k) * big)
        tl = t - tt
        if 0 < tl < 0.6:
            _ring(cv, x, 290, 60 + 120 * ease_out(tl / 0.6), 4, col, al * (1 - tl / 0.6), 0.5)
    if t >= m1:
        tl = t - m1
        kb = ease_out_back(min(1, tl / 0.3))
        _pput(cv, _stamp("検討中", (255, 210, 90), 44).rotate(-6, resample=Image.BICUBIC, expand=True), W / 2 + 700, 210, a * min(1, tl / 0.15), 1.3 - 0.3 * kb)
    if m12 is not None and t >= m12:
        tl = t - m12
        k = ease_out(min(1, tl / 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0 = W / 2 - 520 - 250; x1 = W / 2 + 250
        d.rounded_rectangle((x0, 236, x1, 806), 40, outline=(255, 210, 90, int(255 * k)), width=6)
        cv.alpha_composite(fade(lay, a))
        _put(cv, "取材とデータ", 44, (x0 + x1) / 2, 206, a * k, color=(255, 210, 90), glow=(255, 210, 90), glow_a=0.35)


def _poster(w, h):
    """店の告知（ポスターの形。文字は一般的な「取材」だけ。実在の媒体名・ロゴは描かない）"""
    key = ("poster08", w, h)
    if key not in _C:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 22, fill=(250, 244, 230, 245), outline=SHUZAI_C + (255,), width=6)
        d.rectangle((20, 24, w - 20, 110), fill=SHUZAI_C + (255,))
        d.text((w / 2, 67), "店の告知", font=ui.font("black", 40), fill=(255, 255, 255, 255), anchor="mm")
        d.text((w / 2, 200), "月ごとの", font=ui.font("black", 46), fill=(60, 40, 30, 255), anchor="mm")
        d.text((w / 2, 280), "取材", font=ui.font("black", 96), fill=(200, 60, 40, 255), anchor="mm")
        d.text((w / 2, 370), "（どの台かは書いていない）", font=ui.font("bold", 24), fill=(90, 80, 70, 255), anchor="mm")
        _C[key] = im
    return _C[key]


def _renmark(cv, t, fx):
    """是正勧告の事例（第7集）の形を一般化した図：左に店の「月ごとの取材」の告知、右に取材とつながったサイトの表
    （台番号×日付）。「ほぼ毎日」で赤いマークが日ごとに違う台に付いていき、「順に回して」で点が線でつながる（日替わりに見える）。
    「匂わせ」で告知とサイトが線で結ばれ「是正勧告」のはんこ。台番号・機種・媒体の名前は出さない"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m_p = _m(fx, "poster", default=s0 + 0.5)
    m_site = _m(fx, "site")
    m_day = _m(fx, "mainichi")
    m_rot = _m(fx, "jun")
    m_nio = _m(fx, "nioi")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "是正勧告になった例（2026年11月16日の事例集から・形を簡単にした図）", 30, W / 2, 128, a * hd, color=(225, 230, 240), glow=SHUZAI_C, glow_a=0.1, weight="bold")
    # 左：店の告知
    px, py = 440, 520
    if t >= m_p - 0.2:
        k = ease_out_back(min(1, max(0, (t - m_p + 0.2) / 0.45)))
        _pput(cv, _poster(400, 420), px, py + 30 * (1 - k), a * min(1, (t - m_p + 0.2) / 0.25), 0.86 + 0.14 * k)
        _put(cv, "店の中・店のSNS", 30, px, 770, a * k, color=(230, 220, 210), glow=SHUZAI_C, glow_a=0.1, weight="bold")
    if m_site is None or t < m_site - 0.2:
        return
    # 右：サイトの表（台 8 × 日 7）
    gx0, gy0, cw, ch = 900, 300, 100, 52
    rows, cols = 8, 7
    ks = ease_out(prog(t, m_site - 0.2, 0.45))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((gx0 - 130, gy0 - 120, gx0 + cols * cw + 30, gy0 + rows * ch + 30), 26, fill=(16, 20, 30, 238), outline=DATA_C + (255,), width=5)
    d.rectangle((gx0 - 130, gy0 - 120, gx0 + cols * cw + 30, gy0 - 64), fill=DATA_C + (60,))
    for r in range(rows + 1):
        d.line((gx0, gy0 + r * ch, gx0 + cols * cw, gy0 + r * ch), fill=(90, 110, 130, 200), width=2)
    for c in range(cols + 1):
        d.line((gx0 + c * cw, gy0, gx0 + c * cw, gy0 + rows * ch), fill=(90, 110, 130, 200), width=2)
    cv.alpha_composite(fade(lay, a * ks))
    _put(cv, "取材とつながったサイト", 34, gx0 + cols * cw / 2 - 50, gy0 - 92, a * ks, color=DATA_C, glow=DATA_C, glow_a=0.3)
    for c in range(cols):
        _put(cv, f"{c + 1}日", 24, gx0 + c * cw + cw / 2, gy0 - 26, a * ks, color=(200, 210, 225), glow=DATA_C, glow_a=0.0, weight="bold")
    for r in range(rows):
        _put(cv, f"台 {chr(65 + r)}", 24, gx0 - 60, gy0 + r * ch + ch / 2, a * ks, color=(200, 210, 225), glow=DATA_C, glow_a=0.0, weight="bold")
    # 日ごとに違う台にマーク
    seq = [2, 5, 0, 6, 3, 7, 1]
    md = m_day if m_day is not None else m_site + 1.2
    pts = []
    for c, r in enumerate(seq):
        tt = md + 0.22 * c
        if t < tt:
            continue
        k = ease_out_back(min(1, (t - tt) / 0.25))
        cx = gx0 + c * cw + cw / 2; cy = gy0 + r * ch + ch / 2
        pts.append((cx, cy))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        rr = 17 * k
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(235, 60, 50, 255))
        cv.alpha_composite(fade(lay, a))
    if len(pts) == len(seq) and t >= md + 0.22 * 7:
        _put(cv, "マークが、ほぼ毎日", 30, gx0 + cols * cw / 2, gy0 + rows * ch + 70, a * ease_out(prog(t, md + 1.5, 0.3)), color=(255, 190, 180), glow=RED_C, glow_a=0.2, weight="bold")
    if m_rot is not None and t >= m_rot and len(pts) > 1:
        k = ease_out(min(1, (t - m_rot) / 0.9))
        n = 1 + (len(pts) - 1) * k
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i in range(int(n)):
            if i + 1 >= len(pts):
                break
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            f = min(1, n - i - 0.0) if i + 1 > n - 1 else 1
            d.line((x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f), fill=(255, 210, 90, 230), width=6)
        cv.alpha_composite(fade(lay, a))
        _put(cv, "→ 日替わりに見える", 40, gx0 + cols * cw / 2 + 60, gy0 + rows * ch + 125, a * k, color=(255, 210, 90), glow=(255, 210, 90), glow_a=0.35)
    if m_nio is not None and t >= m_nio:
        tl = t - m_nio
        k = ease_out(min(1, tl / 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, x1 = px + 200, px + 200 + (gx0 - 130 - px - 200) * k
        d.line((x0, py, x1, py), fill=RED_C + (255,), width=10)
        cv.alpha_composite(fade(lay.filter(ImageFilter.GaussianBlur(4)), a))
        cv.alpha_composite(fade(lay, a))
        if tl > 0.4:
            kb = ease_out_back(min(1, (tl - 0.4) / 0.3))
            _pput(cv, _stamp("是正勧告", RED_C, 76).rotate(-8, resample=Image.BICUBIC, expand=True), gx0 + cols * cw / 2 - 40, gy0 + rows * ch / 2, a * min(1, (tl - 0.4) / 0.15), 1.5 - 0.5 * kb)
            if tl < 0.9:
                cv.alpha_composite(fade(_edge(RED_C), 0.3 * a * math.exp(-(tl - 0.4) / 0.35)))


def _phone(w, h, col, lit=1.0):
    key = ("phone08", w, h, col, round(lit, 2))
    if key not in _C:
        c = tuple(int(v * lit) for v in col)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 26, fill=(18, 22, 32, 245), outline=c + (255,), width=6)
        d.rounded_rectangle((18, 40, w - 18, h - 50), 10, fill=(26, 34, 46, 255))
        for i, hh in enumerate((0.3, 0.55, 0.4, 0.7, 0.5)):
            x = 34 + i * (w - 68) / 5
            d.rectangle((x, (h - 70) - (h - 140) * hh, x + (w - 68) / 5 - 10, h - 70), fill=c + (230,))
        d.ellipse((w / 2 - 10, h - 38, w / 2 + 10, h - 18), outline=c + (255,), width=3)
        _C[key] = im
    return _C[key]


def _soto(cv, t, fx):
    """店の建物（左）の中に台とデータの表示、建物の外（右）にスマホの画面。報道の言葉は「営業所建物外での公開制限」。
    「建物の外」で建物の壁の線が光り、外側に「検討中」の帯。「打ってる最中」で店の中の表示が光る（対象は外、と読める）。
    「スマホ」で外のスマホに「？」。「答え合わせ」で電車の窓の帯が流れる。中身・範囲・時期は示されていない"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m_out = _m(fx, "soto", default=s0 + 0.6)
    m_in = _m(fx, "naka")
    m_ph = _m(fx, "sumaho")
    m_ans = _m(fx, "kotae")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "報道の言葉：遊技結果データの「営業所建物外」での公開制限（検討中）", 30, W / 2, 128, a * hd, color=(225, 230, 240), glow=DATA_C, glow_a=0.1, weight="bold")
    # 建物
    bx0, by0, bx1, by1 = 160, 260, 980, 820
    kb = ease_out(prog(t, s0 + 0.1, 0.5))
    glow = 0.0
    if t >= m_out:
        glow = 0.4 + 0.6 * math.exp(-(t - m_out) / 0.7)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(bx0 - 30, by0), ((bx0 + bx1) / 2, by0 - 90), (bx1 + 30, by0)], fill=(30, 40, 60, 235), outline=AD_C + (255,))
    d.rectangle((bx0, by0, bx1, by1), fill=(20, 26, 40, 230), outline=AD_C + (255,), width=int(6 + 6 * glow))
    cv.alpha_composite(fade(lay, a * kb))
    if glow > 0:
        cv.alpha_composite(fade(lay.filter(ImageFilter.GaussianBlur(10)), a * glow * 0.8))
    _put(cv, "店の建物の中", 36, (bx0 + bx1) / 2, by0 - 40, a * kb, color=AD_C, glow=AD_C, glow_a=0.3)
    # 台と、台の上のデータの表示
    lit_in = 1.0
    if m_in is not None and t >= m_in:
        lit_in = 1.0 + 0.6 * math.exp(-(t - m_in) / 0.8)
    for i in range(4):
        x = bx0 + 140 + i * 180
        _pput(cv, _dai(96, AD_C, 1.0), x, 600, a * kb)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x - 56, 400, x + 56, 470), 10, fill=(14, 40, 36, 240), outline=DATA_C + (int(min(255, 200 * lit_in)),), width=4)
        for j in range(3):
            hh = (0.4 + 0.25 * math.sin(i * 1.7 + j * 2.1)) * 40
            d.rectangle((x - 40 + j * 28, 462 - hh, x - 22 + j * 28, 462), fill=DATA_C + (int(min(255, 200 * lit_in)),))
        cv.alpha_composite(fade(lay, a * kb))
    _put(cv, "台の上のデータの表示", 30, (bx0 + bx1) / 2, 730, a * kb, color=DATA_C, glow=DATA_C, glow_a=0.2 * lit_in, weight="bold")
    if m_in is not None and t >= m_in:
        k = ease_out(prog(t, m_in, 0.3))
        _put(cv, "店の中のもの", 34, (bx0 + bx1) / 2, 785, a * k, color=(220, 240, 235), glow=DATA_C, glow_a=0.2, weight="bold")
    # 外
    if t < m_out - 0.1:
        return
    k = ease_out(prog(t, m_out - 0.1, 0.4))
    _pput(cv, _stamp("検討中", (255, 210, 90), 40).rotate(-6, resample=Image.BICUBIC, expand=True), 1560, 205, a * k, 1.2 - 0.2 * k)
    _put(cv, "建物の外", 44, 1290, 205, a * k, color=(255, 210, 90), glow=(255, 210, 90), glow_a=0.3)
    # 外へ向かう点線
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(10):
        x = bx1 + 20 + i * 28
        if x > bx1 + 20 + 280 * k:
            break
        d.ellipse((x - 5, 545, x + 5, 555), fill=DATA_C + (220,))
    cv.alpha_composite(fade(lay, a))
    if m_ph is None or t < m_ph - 0.2:
        return
    kp = ease_out_back(min(1, max(0, (t - m_ph + 0.2) / 0.45)))
    _pput(cv, _phone(200, 340, DATA_C, 0.7), 1380, 455, a * min(1, (t - m_ph + 0.2) / 0.25), 0.8 + 0.2 * kp)
    _put(cv, "スマホ・パソコンで見るデータ", 30, 1380, 660, a * kp, color=(220, 240, 235), glow=DATA_C, glow_a=0.1, weight="bold")
    if t >= m_ph + 0.4:
        tl = t - m_ph - 0.4
        kq = ease_out_back(min(1, tl / 0.35))
        _mput(cv, "？", 140, 1380, 455, a * min(1, tl / 0.2), 0.6 + 0.4 * kq, base=(255, 210, 90), glow_a=0.6)
        _put(cv, "中身・対象・時期は　まだ示されていない", 30, 1380, 708, a * min(1, tl / 0.3), color=(255, 225, 160), glow=(255, 210, 90), glow_a=0.1, weight="bold")
    if m_ans is not None and t >= m_ans:
        tl = t - m_ans
        k = ease_out(min(1, tl / 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i in range(6):
            x = 1130 + ((i * 160 - tl * 420) % 500)
            d.rounded_rectangle((x - 60, 755, x + 60, 805), 10, fill=(60, 80, 110, int(160 * k)))
        cv.alpha_composite(fade(lay, a))
        _put(cv, "帰ってからの答え合わせ", 30, 1380, 780, a * k, color=(230, 235, 245), glow=AD_C, glow_a=0.1, weight="bold")



# ---------------------------------------------------------------- ニュース第9回：広告宣伝ガイドライン第4版の発出（図解のアニメ）
NG_C = (240, 80, 70)
OUT_C = (255, 210, 90)


def _rbox(w, h, col, title, sub=None, icon=None, lit=1.0):
    """角丸の札（アイコン＋見出し＋小さい説明）。キャッシュ"""
    key = ("rbox09", w, h, col, title, sub, icon, round(lit, 2))
    if key not in _C:
        c = tuple(int(v * lit) for v in col)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 22, fill=(16, 20, 30, 240), outline=c + (255,), width=5)
        x0 = 20
        if icon:
            ic = _k4icon(icon, h - 46, c) if icon in ("cam", "web", "desk") else None
            if ic is not None:
                im.alpha_composite(ic, (18, 23))
                x0 = h - 10
        avail = w - x0 - 16
        f = ui.font("black", 34)
        for sz in (34, 30, 27, 24):
            f = ui.font("black", sz)
            if ui.text_w(title, f) <= avail:
                break
        if sub:
            d.text((x0 + (w - x0) / 2, h / 2 - 18), title, font=f, fill=(240, 242, 250, int(255 * lit)), anchor="mm")
            d.text((x0 + (w - x0) / 2, h / 2 + 24), sub, font=ui.font("bold", 22), fill=c + (230,), anchor="mm")
        else:
            d.text((x0 + (w - x0) / 2, h / 2), title, font=f, fill=(240, 242, 250, int(255 * lit)), anchor="mm")
        _C[key] = im
    return _C[key]


def _cross(cv, cx, cy, r, a, col=NG_C, width=12):
    if a <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((cx - r, cy - r, cx + r, cy + r), fill=col + (255,), width=width)
    d.line((cx - r, cy + r, cx + r, cy - r), fill=col + (255,), width=width)
    cv.alpha_composite(fade(lay, a))


def _house(cv, x0, y0, x1, y1, a, col=AD_C, glow=0.0, label="店の建物の中"):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(x0 - 26, y0), ((x0 + x1) / 2, y0 - 80), (x1 + 26, y0)], fill=(30, 40, 60, 235), outline=col + (255,))
    d.rectangle((x0, y0, x1, y1), fill=(20, 26, 40, 232), outline=col + (255,), width=int(6 + 6 * glow))
    cv.alpha_composite(fade(lay, a))
    if glow > 0:
        cv.alpha_composite(fade(lay.filter(ImageFilter.GaussianBlur(10)), a * glow * 0.8))
    if label:
        _put(cv, label, 30, (x0 + x1) / 2, y0 - 34, a, color=col, glow=col, glow_a=0.25)


def _kinshi(cv, t, fx):
    """店の建物（左）→ 外の3つの道（店のSNS・HP／店が頼んだ取材／データ公開事業者）。「建物の外」で壁が光り外側が赤く、
    「禁止」で外の3つの道に×。「どのデータか」で右にデータの札が10枚並び、「ほぼ全部」で「店の外ではNG」のはんこ。
    「例外」で下に緑の札（取材で来た人が自分で打った分だけ）。項目は報道（グリーンべると・PiDEA ほか）にあるものだけ"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.68 * a)
    s0 = fx["start"]
    m_t = _m(fx, "tate", default=s0 + 0.8)
    m_k = _m(fx, "kin", default=m_t + 0.8)
    m_d2 = _m(fx, "d2")
    m_z = _m(fx, "zenbu")
    m_r = _m(fx, "reigai")
    m_j = _m(fx, "jibun")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "広告宣伝ガイドライン 第4版（2026年12月11日）　遊技の結果の表示", 32, W / 2, 118, a * hd, color=(225, 230, 240), glow=AD_C, glow_a=0.1, weight="bold")
    # 建物
    bx0, by0, bx1, by1 = 110, 300, 520, 740
    kb = ease_out(prog(t, s0 + 0.1, 0.5))
    glow = 0.4 + 0.6 * math.exp(-(t - m_t) / 0.7) if t >= m_t else 0.0
    _house(cv, bx0, by0, bx1, by1, a * kb, AD_C, glow)
    for i in range(3):
        x = bx0 + 80 + i * 125
        _pput(cv, _dai(80, AD_C, 1.0), x, 620, a * kb)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x - 46, 470, x + 46, 530), 10, fill=(14, 40, 36, 240), outline=DATA_C + (220,), width=4)
        for j in range(3):
            hh = (0.4 + 0.25 * math.sin(i * 1.7 + j * 2.1)) * 34
            d.rectangle((x - 33 + j * 24, 522 - hh, x - 17 + j * 24, 522), fill=DATA_C + (220,))
        cv.alpha_composite(fade(lay, a * kb))
    _put(cv, "店の中の表示は　対象外", 26, (bx0 + bx1) / 2, 720, a * kb * (0.4 + 0.6 * (t >= m_t)), color=(200, 235, 225), glow=DATA_C, glow_a=0.1, weight="bold")
    # 外の帯
    if t >= m_t - 0.1:
        k = ease_out(prog(t, m_t - 0.1, 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        tint = NG_C if t >= m_k else OUT_C
        d.rounded_rectangle((570, 200, 1880, 850), 30, outline=tint + (200,), width=4, fill=tint + (18,))
        cv.alpha_composite(fade(lay, a * k))
        _put(cv, "建物の外", 38, 700, 240, a * k, color=tint, glow=tint, glow_a=0.3)
    if t >= m_k:
        tl = t - m_k
        kb2 = ease_out_back(min(1, tl / 0.3))
        _pput(cv, _stamp("表示は禁止", NG_C, 40).rotate(-5, resample=Image.BICUBIC, expand=True), 1640, 250, a * min(1, tl / 0.15), 1.3 - 0.3 * kb2)
        if tl < 0.6:
            cv.alpha_composite(fade(_edge(NG_C), 0.22 * a * math.exp(-tl / 0.35)))
    # 3つの道
    routes = [("sns", "店のSNS・HP", "店が自分で出す", "web", AD_C, 350),
              ("shuzai", "店が頼んだ取材", "取材の表示", "cam", SHUZAI_C, 505),
              ("jigyo", "データ公開事業者", "店がデータを渡す", "web", DATA_C, 660)]
    shrink = ease_in_out(prog(t, m_d2 - 0.2, 0.6)) if m_d2 is not None else 0.0
    rx = 850 - 100 * shrink
    for nm, ti, su, ic, col, y in routes:
        tt = _m(fx, nm)
        if tt is None or t < tt - 0.15:
            continue
        k = ease_out_back(min(1, (t - tt + 0.15) / 0.4))
        al = a * min(1, (t - tt + 0.15) / 0.25)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i in range(12):
            x = bx1 + 20 + i * 18
            if x > rx - 195:
                break
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=col + (220,))
        cv.alpha_composite(fade(lay, al))
        _pput(cv, _rbox(380, 120, col, ti, su, ic), rx, y, al, (0.85 + 0.15 * k) * (1 - 0.12 * shrink))
        if t >= m_k and t >= tt:
            kk = ease_out_back(min(1, (t - max(tt, m_k)) / 0.3))
            _cross(cv, rx + 175 * (1 - 0.12 * shrink), y - 45, 22 * kk, al)
    m_mi = _m(fx, "michi")
    if m_mi is not None and t >= m_mi and m_d2 is not None and t < m_d2:
        k = ease_out(prog(t, m_mi, 0.35))
        _put(cv, "3つの道が　全部対象", 34, rx, 800, a * k, color=OUT_C, glow=OUT_C, glow_a=0.3)
    # データの札
    if m_d2 is not None and t >= m_d2:
        items = ["差玉数", "差枚数", "スランプグラフ", "差玉・差枚ランキング", "最大差玉・差枚", "出玉率", "平均・総差玉", "勝率", "コンプリート発動", "など"]
        hot = {"差玉数": "sadama", "差枚数": "sadama", "スランプグラフ": "graph", "差玉・差枚ランキング": "rank", "勝率": "shoritsu"}
        for i, it in enumerate(items):
            tt = m_d2 + 0.3 + 0.16 * i
            if t < tt:
                continue
            k = ease_out_back(min(1, (t - tt) / 0.3))
            cx = 1240 + (i % 2) * 340; cy = 320 + (i // 2) * 84
            lit = 1.0
            mk = _m(fx, hot.get(it, "-"))
            col = (210, 215, 230)
            if mk is not None and t >= mk:
                lit = 1.0 + 0.5 * math.exp(-(t - mk) / 0.5); col = DATA_C
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((cx - 158, cy - 36, cx + 158, cy + 36), 16, fill=(18, 26, 36, 240), outline=col + (int(min(255, 200 * lit)),), width=4)
            cv.alpha_composite(fade(lay, a * min(1, (t - tt) / 0.2)))
            _put(cv, it, 28 if len(it) < 9 else 24, cx, cy, a * min(1, (t - tt) / 0.2), 0.8 + 0.2 * k, color=(240, 242, 250), glow=col, glow_a=0.15 * lit, weight="bold")
        if m_z is not None and t >= m_z:
            tl = t - m_z
            kb3 = ease_out_back(min(1, tl / 0.3))
            _pput(cv, _stamp("店の外ではNG", NG_C, 64).rotate(-9, resample=Image.BICUBIC, expand=True), 1410, 520, a * min(1, tl / 0.15), 1.45 - 0.45 * kb3)
            if tl < 0.6:
                cv.alpha_composite(fade(_edge(NG_C), 0.28 * a * math.exp(-tl / 0.35)))
    # 例外
    if m_r is not None and t >= m_r - 0.1:
        k = ease_out_back(min(1, max(0, (t - m_r + 0.1) / 0.4)))
        al = a * min(1, (t - m_r + 0.1) / 0.25)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((700, 760, 1720, 836), 24, fill=(14, 36, 26, 245), outline=OK_C + (255,), width=5)
        cv.alpha_composite(fade(lay, al))
        _put(cv, "例外は1つだけ", 34, 860, 798, al, 0.85 + 0.15 * k, color=OK_C, glow=OK_C, glow_a=0.3)
        if m_j is not None and t >= m_j:
            kj = ease_out(prog(t, m_j, 0.35))
            _put(cv, "取材で来た人が　自分で打った分", 34, 1300, 798, al * kj, color=(235, 250, 240), glow=OK_C, glow_a=0.2)
            if t - m_j < 0.7:
                _sparks(cv, 1300, 792, t - m_j, al, n=30, seed=41, color=(190, 255, 220), grav=150, dur=0.7)


def _deguchi(cv, t, fx):
    """「ルールが縛れるのは店」：左の店の建物を点線の輪（4団体の自主ルール）が囲む。店から外の3つの画面へ管がのび、データの粒が流れる。
    「店の側で止めれば」で、管の店の側の端に門が1本ずつ降りて粒が止まり、「外も止まる」で外の画面が暗くなる。
    「第三者の媒体」で4つ目の札が出て、「頼んだり／情報を渡したり／お金を払ったり／確かめたり」で店から糸が1本ずつのび、
    「店の広告」で札が店の色に変わる。「文書で」で書類が経営者の机へ飛ぶ"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.68 * a)
    s0 = fx["start"]
    m_mise = _m(fx, "mise", default=s0 + 0.8)
    m_tome = _m(fx, "tome", default=m_mise + 1.2)
    m_soto = _m(fx, "soto", default=m_tome + 1.0)
    m_sb = _m(fx, "shibaru")
    m_bt = _m(fx, "baitai")
    m_ko = _m(fx, "kokoku")
    m_bun = _m(fx, "bunsho")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "ガイドラインはホール関係4団体の自主ルール　→　縛れるのは店", 32, W / 2, 118, a * hd, color=(225, 230, 240), glow=AD_C, glow_a=0.1, weight="bold")
    bx0, by0, bx1, by1 = 180, 300, 540, 640
    kb = ease_out(prog(t, s0 + 0.1, 0.5))
    _house(cv, bx0, by0, bx1, by1, a * kb, AD_C, 0.0, "店")
    # 経営者の机
    _pput(cv, _k4icon("desk", 110, (190, 180, 255)), 360, 390, a * kb)
    _put(cv, "経営者", 26, 360, 460, a * kb, color=(210, 205, 255), glow=(190, 180, 255), glow_a=0.15, weight="bold")
    for i in range(3):
        _pput(cv, _dai(56, AD_C, 1.0), 260 + i * 100, 570, a * kb)
    # ルールの輪
    pulse = 0.0
    if m_sb is not None and t >= m_sb:
        pulse = math.exp(-(t - m_sb) / 0.6)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy, rx_, ry_ = (bx0 + bx1) / 2, (by0 + by1) / 2 - 20, 250 + 16 * pulse, 250 + 16 * pulse
    n = 48
    for i in range(n):
        if i % 2:
            continue
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        d.line((cx + rx_ * math.cos(a0), cy + ry_ * math.sin(a0), cx + rx_ * math.cos(a1), cy + ry_ * math.sin(a1)), fill=OUT_C + (int(180 + 75 * pulse),), width=int(5 + 5 * pulse))
    cv.alpha_composite(fade(lay, a * kb))
    if pulse > 0.01:
        cv.alpha_composite(fade(lay.filter(ImageFilter.GaussianBlur(10)), a * pulse))
    _put(cv, "ルールが届くのは　ここまで", 28, cx, cy + ry_ + 28, a * kb, color=OUT_C, glow=OUT_C, glow_a=0.2 + 0.4 * pulse, weight="bold")
    if m_sb is not None and 0 <= t - m_sb < 0.6:
        cv.alpha_composite(fade(_edge(OUT_C), 0.25 * a * math.exp(-(t - m_sb) / 0.35)))
    # 外の3つ（媒体が出たら上に詰める）
    up = ease_in_out(prog(t, m_bt - 0.3, 0.6)) if m_bt is not None else 0.0
    outs = [("店のSNS・HP", "web", AD_C), ("取材の表示", "cam", SHUZAI_C), ("データのサイト", "web", DATA_C)]
    ys = [260 - 20 * up, 420 - 50 * up, 580 - 80 * up]
    ox = 1500
    gate_t = [m_tome + 0.15 * i for i in range(3)]
    for i, ((ti, ic, col), y) in enumerate(zip(outs, ys)):
        dim = 1.0
        if t >= m_soto:
            dim = 1.0 - 0.55 * ease_out(prog(t, m_soto + 0.1 * i, 0.5))
        # 管
        x0 = bx1 + 10; x1 = ox - 180
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        yy0 = 420 + (i - 1) * 80
        d.line((x0, yy0, x0 + 120, yy0, x1 - 60, y, x1, y), fill=col + (int(160 * dim),), width=14, joint="curve")
        cv.alpha_composite(fade(lay, a * kb))
        # 粒（門が降りたら、門の手前の粒はその場で止まり、門より先の粒は流れきって消える）
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        stop = gate_t[i]
        G = 0.12
        for j in range(7):
            ph = ((t - s0) * 0.55 + j / 7) % 1.0
            if t >= stop:
                p0 = ((stop - s0) * 0.55 + j / 7) % 1.0
                if p0 < G:
                    ph = min(p0, G * 0.9)
                else:
                    ph = p0 + (t - stop) * 0.55
                    if ph > 1.0:
                        continue
            if ph < G:
                px, py = x0 + 120 * (ph / G), yy0
            elif ph < 0.85:
                q = (ph - G) / (0.85 - G)
                px, py = x0 + 120 + (x1 - 60 - x0 - 120) * q, yy0 + (y - yy0) * q
            else:
                q = (ph - 0.85) / 0.15
                px, py = x1 - 60 + 60 * q, y
            d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(240, 255, 250, int(230 * dim)))
        hi = 1.0 + (0.6 * math.exp(-(t - m_mise) / 0.8) if t >= m_mise else 0.0)
        cv.alpha_composite(fade(lay, min(1.0, a * kb * hi)))
        # 門
        if t >= stop:
            kg = ease_out_back(min(1, (t - stop) / 0.3))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            gx = x0 + 60
            d.rounded_rectangle((gx - 12, yy0 - 46 * kg, gx + 12, yy0 + 46 * kg), 6, fill=NG_C + (255,))
            cv.alpha_composite(fade(lay, a))
        _pput(cv, _rbox(360, 110, col, ti, None, ic, dim), ox, y, a * kb)
        if t >= m_soto + 0.1 * i:
            _put(cv, "止まる", 30, ox + 230, y, a * ease_out(prog(t, m_soto + 0.1 * i, 0.3)), color=NG_C, glow=NG_C, glow_a=0.2)
    if t >= m_tome:
        _put(cv, "店の側で止める", 32, bx1 + 90, 250, a * ease_out(prog(t, m_tome, 0.3)), color=NG_C, glow=NG_C, glow_a=0.25)
    # 第三者の媒体
    if m_bt is None or t < m_bt:
        return
    kb2 = ease_out_back(min(1, (t - m_bt) / 0.4))
    by = 730
    is_ad = m_ko is not None and t >= m_ko
    col = AD_C if is_ad else (200, 200, 210)
    _pput(cv, _rbox(380, 120, col, "第三者の媒体", "店の広告として扱う" if is_ad else "店とは別の人・会社", None), ox, by, a * min(1, (t - m_bt) / 0.25), 0.85 + 0.15 * kb2)
    labels = [("k1", "頼む"), ("k2", "情報"), ("k3", "お金"), ("k4", "確認")]
    for i, (nm, lb) in enumerate(labels):
        tt = _m(fx, nm)
        if tt is None or t < tt:
            continue
        k = ease_out(min(1, (t - tt) / 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, y0 = bx1 + 10, 560 + i * 22
        x1, y1 = ox - 200, by - 36 + i * 22
        xm, ym = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        d.line((x0, y0, xm, ym), fill=OUT_C + (230,), width=5)
        cv.alpha_composite(fade(lay, a))
        fr = 0.22 + i * 0.18
        _put(cv, lb, 26, x0 + (x1 - x0) * fr, y0 + (y1 - y0) * fr - 24, a * k, color=OUT_C, glow=OUT_C, glow_a=0.2, weight="bold")
    if is_ad and t - m_ko < 0.6:
        cv.alpha_composite(fade(_edge(AD_C), 0.25 * a * math.exp(-(t - m_ko) / 0.35)))
        _sparks(cv, ox, by, t - m_ko, a, n=36, seed=51, color=(190, 220, 255), grav=200, dur=0.8)
    # 文書で説明
    if m_bun is not None and t >= m_bun:
        tl = t - m_bun
        k = ease_in_out(min(1, tl / 0.9))
        x = ox - 200 + (360 - ox + 200) * k; y = by - 40 + (390 - by + 40) * k - 160 * math.sin(math.pi * k)
        _pput(cv, _doc((190, 180, 255), 70), x, y, a)
        if tl > 0.9:
            _put(cv, "文書で説明を求める", 30, 360, 330, a * ease_out(prog(t, m_bun + 0.9, 0.3)), color=(220, 215, 255), glow=(190, 180, 255), glow_a=0.3)


def _hizuke(cv, t, fx):
    """時間の線（2026年12月11日の発出 → 2027年4月）。日付は日数で比例配置（コードで計算）。
    「12月26日」「1月11日」「2月1日」「3月31日」で点が光り、札が立つ。「年末年始」で12/29〜1/3 の帯、
    「ひと月」で 12/26〜2/1 の括弧（37日）。「禁止も」で 3/31 の先に「追加の制限？（第三者取材等の禁止も）」、
    「無くなる」で「まだ決まっていない」のはんこ"""
    import datetime as _dt
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.68 * a)
    s0 = fx["start"]
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "広告宣伝ガイドライン 第4版　適用の日付", 36, W / 2, 118, a * hd, color=(225, 230, 240), glow=AD_C, glow_a=0.12, weight="bold")
    base = _dt.date(2026, 12, 11)
    def X(y, m, d):
        return 150 + (_dt.date(y, m, d) - base).days * (1620 / 122)
    ly = 560
    kl = ease_out(prog(t, s0 + 0.1, 0.7))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((150, ly, 150 + 1620 * kl, ly), fill=(170, 180, 200, 230), width=6)
    # 月の目盛り
    for (yy, mm, lb) in ((2027, 1, "2027年1月"), (2027, 2, "2月"), (2027, 3, "3月"), (2027, 4, "4月")):
        x = X(yy, mm, 1)
        if x <= 150 + 1620 * kl:
            d.line((x, ly - 12, x, ly + 12), fill=(170, 180, 200, 200), width=3)
    cv.alpha_composite(fade(lay, a))
    for (yy, mm, lb) in ((2027, 1, "2027年1月"), (2027, 2, "2月"), (2027, 3, "3月"), (2027, 4, "4月")):
        x = X(yy, mm, 1)
        if x <= 150 + 1620 * kl:
            _put(cv, lb, 22, x, ly + 34, a, color=(170, 180, 200), glow=AD_C, glow_a=0.0, weight="bold")
    _put(cv, "12月11日 発出", 22, 150, ly + 34, a * kl, color=(170, 180, 200), glow=AD_C, glow_a=0.0, weight="bold")
    # 年末年始の帯
    m_n = _m(fx, "nenmatsu")
    if m_n is not None and t >= m_n:
        k = ease_out(prog(t, m_n, 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rectangle((X(2026, 12, 29), ly - 26, X(2027, 1, 3), ly + 26), fill=OUT_C + (int(110 * k),))
        cv.alpha_composite(fade(lay, a))
        _put(cv, "年末年始", 22, (X(2026, 12, 29) + X(2027, 1, 3)) / 2, ly + 66, a * k, color=OUT_C, glow=OUT_C, glow_a=0.1, weight="bold")
    pts = [("d1", (2026, 12, 26), "2026年12月26日", "店・取材の表示が\n新しい基準の対象に", AD_C, -1),
           ("d2", (2027, 1, 11), "2027年1月11日", "この日からの違反は\n原則 是正勧告", NG_C, 1),
           ("d3", (2027, 2, 1), "2027年2月1日", "データ公開事業者を\n通した表示も対象", DATA_C, -1),
           ("d4", (2027, 3, 31), "2027年3月31日", "やり方と効果を\n確かめる区切り", OUT_C, 1)]
    for nm, ymd, lab, body, col, side in pts:
        tt = _m(fx, nm)
        if tt is None or t < tt - 0.1:
            continue
        x = X(*ymd)
        k = ease_out_back(min(1, (t - tt + 0.1) / 0.4))
        al = a * min(1, (t - tt + 0.1) / 0.2)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        r = 16 * k
        d.ellipse((x - r, ly - r, x + r, ly + r), fill=col + (255,))
        cy = ly + side * 190
        d.line((x, ly + side * 20, x, cy - side * 80), fill=col + (220,), width=4)
        cv.alpha_composite(fade(lay, al))
        if 0 <= t - tt < 0.6:
            _ring(cv, x, ly, 20 + 80 * ease_out((t - tt) / 0.6), 4, col, al * (1 - (t - tt) / 0.6))
        cx = min(max(x, 230), W - 230)
        bw, bh = 400, 150
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 20, fill=(16, 20, 30, 242), outline=col + (255,), width=5)
        cv.alpha_composite(fade(lay, al))
        _put(cv, lab, 32, cx, cy - 40, al, 0.85 + 0.15 * k, color=col, glow=col, glow_a=0.3)
        for j, ln in enumerate(body.split("\n")):
            _put(cv, ln, 26, cx, cy + 6 + j * 34, al, color=(235, 238, 248), glow=col, glow_a=0.05, weight="bold")
    # ひと月
    m_s = _m(fx, "saito")
    if m_s is not None and t >= m_s:
        k = ease_out(prog(t, m_s, 0.5))
        x0, x1 = X(2026, 12, 26), X(2027, 2, 1)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        yb = ly - 62
        d.line((x0, yb + 14, x0, yb, x0 + (x1 - x0) * k, yb), fill=DATA_C + (230,), width=5)
        if k >= 1:
            d.line((x1, yb, x1, yb + 14), fill=DATA_C + (230,), width=5)
        cv.alpha_composite(fade(lay, a))
        _put(cv, "37日", 30, (x0 + x1) / 2, yb - 22, a * k, color=DATA_C, glow=DATA_C, glow_a=0.2)
    # 3/31 の先
    m_k = _m(fx, "kinshi")
    if m_k is not None and t >= m_k:
        tl = t - m_k
        k = ease_out(min(1, tl / 0.5))
        x = X(2027, 3, 31)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i in range(8):
            yy = ly - 30 - i * 22
            if i / 8 > k:
                break
            d.line((x, yy, x, yy - 10), fill=OUT_C + (230,), width=5)
        cv.alpha_composite(fade(lay, a))
        cx, cy = min(x, W - 300), 270
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((cx - 280, cy - 70, cx + 270, cy + 70), 22, fill=(40, 30, 10, 240), outline=OUT_C + (255,), width=5)
        cv.alpha_composite(fade(lay, a * k))
        _put(cv, "直りきっていなければ　追加の制限？", 28, cx - 5, cy - 22, a * k, color=OUT_C, glow=OUT_C, glow_a=0.2)
        _put(cv, "回数のさらなる制限・第三者取材等の禁止も", 24, cx - 5, cy + 24, a * k, color=(245, 235, 210), glow=OUT_C, glow_a=0.05, weight="bold")
    m_na = _m(fx, "nakunaru")
    if m_na is not None and t >= m_na and t - m_na < 0.6:
        cv.alpha_composite(fade(_edge(NG_C), 0.3 * a * math.exp(-(t - m_na) / 0.35)))
    m_na = _m(fx, "mada")
    if m_na is not None and t >= m_na:
        tl = t - m_na
        kb = ease_out_back(min(1, tl / 0.3))
        x = X(2027, 3, 31)
        _pput(cv, _stamp("まだ決まっていない", (255, 210, 90), 40).rotate(-7, resample=Image.BICUBIC, expand=True), min(x, W - 300) - 330, 180, a * min(1, tl / 0.15), 1.35 - 0.35 * kb)
        if tl < 0.6:
            cv.alpha_composite(fade(_edge(OUT_C), 0.25 * a * math.exp(-tl / 0.35)))


# ---------------------------------------------------------------- ニュース第10回：自己申告・家族申告プログラム（図解のアニメ）
CARE_C = (150, 200, 255)     # 申告プログラム（落ち着いた青）
WARM_C = (255, 200, 120)     # 人・家族
GRAY_C = (120, 128, 145)


def _mini_shop(w, col, lit=1.0, label=None):
    """小さい店のアイコン（屋根と入口だけ。実在の店・看板は描かない）"""
    key = ("minishop10", w, col, round(lit, 2), label)
    if key not in _C:
        h = int(w * 0.95)
        c = tuple(int(v * lit) for v in col)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(4, h * 0.36), (w / 2, 4), (w - 5, h * 0.36)], fill=(28, 34, 50, 240), outline=c + (255,))
        d.rectangle((w * 0.12, h * 0.36, w * 0.88, h - 4), fill=(20, 24, 36, 240), outline=c + (255,), width=max(3, w // 30))
        d.rectangle((w * 0.38, h * 0.6, w * 0.62, h - 4), fill=c + (150,))
        for i in range(2):
            x = w * (0.18 + 0.48 * i)
            d.rectangle((x, h * 0.46, x + w * 0.16, h * 0.56), fill=c + (110,))
        if label:
            d.text((w / 2, h * 0.24), label, font=ui.font("black", max(14, w // 6)), fill=c + (255,), anchor="mm")
        _C[key] = im
    return _C[key]


def _step(n, title, sub, kind, col, lit=1.0, goggle=0.0):
    """手続きの札（番号＋絵＋見出し）。kind: shop 店に行く／photo 写真／id 身分証／form 申込書"""
    key = ("step10", n, title, sub, kind, col, round(lit, 2), round(goggle, 2))
    if key not in _C:
        w, h = 330, 380
        c = tuple(int(v * lit) for v in col)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 26, fill=(16, 20, 30, 240), outline=c + (255,), width=5)
        d.ellipse((22, 18, 82, 78), fill=c + (255,))
        d.text((52, 48), str(n), font=ui.font("black", 40), fill=(20, 22, 30, 255), anchor="mm")
        cx, cy = w / 2, 160
        if kind == "shop":
            im.alpha_composite(_mini_shop(150, c), (int(cx - 75), int(cy - 70)))
        elif kind == "photo":
            d.rounded_rectangle((cx - 62, cy - 78, cx + 62, cy + 78), 8, fill=(235, 238, 246, 255), outline=c + (255,), width=5)
            d.ellipse((cx - 28, cy - 52, cx + 28, cy + 4), fill=(120, 130, 150, 255))
            d.rounded_rectangle((cx - 46, cy + 10, cx + 46, cy + 76), 24, fill=(120, 130, 150, 255))
            if goggle > 0:
                ga = int(255 * goggle)
                d.rounded_rectangle((cx - 34, cy - 36, cx + 34, cy - 14), 10, fill=(255, 160, 70, ga), outline=(60, 40, 20, ga), width=3)
                d.ellipse((cx - 28, cy - 33, cx - 6, cy - 17), fill=(140, 220, 255, ga))
                d.ellipse((cx + 6, cy - 33, cx + 28, cy - 17), fill=(140, 220, 255, ga))
        elif kind == "id":
            d.rounded_rectangle((cx - 100, cy - 62, cx + 100, cy + 62), 14, fill=(235, 238, 246, 255), outline=c + (255,), width=5)
            d.rectangle((cx - 84, cy - 42, cx - 24, cy + 38), fill=(150, 160, 180, 255))
            d.ellipse((cx - 68, cy - 34, cx - 40, cy - 6), fill=(235, 238, 246, 255))
            for i in range(4):
                d.line((cx - 8, cy - 32 + i * 22, cx + 82, cy - 32 + i * 22), fill=(150, 160, 180, 255), width=6)
        else:
            im.alpha_composite(_doc(c, 120), (int(cx - 60), int(cy - 80)))
            d.line((cx - 40, cy + 60, cx + 10, cy + 48, cx + 40, cy + 64), fill=(60, 70, 100, 255), width=4)
        f = ui.font("black", 38)
        d.text((w / 2, 288), title, font=f, fill=(240, 242, 250, int(255 * min(1, lit))), anchor="mm")
        d.text((w / 2, 338), sub, font=ui.font("bold", 25), fill=c + (235,), anchor="mm")
        _C[key] = im
    return _C[key]


def _shinkoku(cv, t, fx):
    """申し込みの流れ：①店に行く ②写真（3か月以内）③身分証（顔写真付き）④申込書（本人が署名）を左から順に。
    「ゴーグル」で写真の札にゴーグルの落書き。「期限は1年」で輪のメーターが一周（受付から1年）。
    「声をかけて」で入口の場面（人→スタッフの吹き出し）、「退店」で人が入口から外へ戻る矢印。
    「見回り・防犯カメラ・顔認証・会員カード」で確かめ方の札が1つずつ光る。中身は公式の申込書の説明にあるものだけ"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "自己申告・家族申告プログラム　申し込みの流れ（公式の申込書の説明から）", 32, W / 2, 150, a * hd, color=(225, 230, 240), glow=CARE_C, glow_a=0.1, weight="bold")
    m_mi = _m(fx, "mise", default=s0 + 0.3)
    m_sh = _m(fx, "shashin")
    m_id = _m(fx, "mibun")
    m_go = _m(fx, "goggle")
    m_ki = _m(fx, "kigen")
    m_ko = _m(fx, "koe")
    m_ta = _m(fx, "taiten")
    phase2 = m_ki is not None and t >= m_ki - 0.2
    p2 = ease_in_out(prog(t, m_ki - 0.2, 0.6)) if m_ki is not None else 0.0
    # 手続きの札（第2段階で上に小さく寄る）
    steps = [(1, "店に行く", "その店の受付へ", "shop", m_mi),
             (2, "写真", "3か月以内", "photo", m_sh),
             (3, "身分証", "顔写真付き", "id", m_id),
             (4, "申込書", "名前は本人が書く", "form", m_id + 0.9 if m_id is not None else None)]
    for i, (n, ti, su, kd, tt) in enumerate(steps):
        if tt is None or t < tt - 0.15:
            continue
        k = ease_out_back(min(1, (t - tt + 0.15) / 0.4))
        al = a * min(1, (t - tt + 0.15) / 0.25)
        gg = 0.0
        if kd == "photo" and m_go is not None and t >= m_go:
            gg = min(1, (t - m_go) / 0.3)
        sc = (0.8 + 0.2 * k) * (1 - 0.42 * p2)
        x = 300 + i * 440 - p2 * (i * 440 - i * 250 + 120)
        y = 470 - p2 * 190
        _pput(cv, _step(n, ti, su, kd, CARE_C, 1.0, gg), x, y, al, sc)
        if i < 3 and t >= tt + 0.3 and p2 < 0.5:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            ax = x + 190
            d.polygon([(ax, y - 22), (ax + 40, y), (ax, y + 22)], fill=CARE_C + (220,))
            cv.alpha_composite(fade(lay, al * (1 - 2 * p2)))
        if kd == "photo" and m_go is not None and 0 <= t - m_go < 0.7:
            _sparks(cv, x, y - 60 * sc, t - m_go, al, n=24, seed=101, color=(255, 200, 120), grav=200, dur=0.7)
    # 期限 1年 の輪
    if phase2:
        k = ease_out(prog(t, m_ki, 0.4))
        cx, cy, r = 1640, 285, 92
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(50, 60, 80, 255), width=16)
        sweep = 360 * ease_in_out(prog(t, m_ki + 0.1, 1.4))
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + sweep, fill=OUT_C + (255,), width=16)
        cv.alpha_composite(fade(lay, a * k))
        _put(cv, "1年", 56, cx, cy - 8, a * k, color=(250, 250, 255), glow=OUT_C, glow_a=0.35)
        _put(cv, "受付から", 24, cx, cy + 38, a * k, color=OUT_C, glow=OUT_C, glow_a=0.1, weight="bold")
    # 入口の場面
    if m_ko is not None and t >= m_ko - 0.2:
        k = ease_out(prog(t, m_ko - 0.2, 0.45))
        al = a * k
        ex0, ey0, ex1, ey1 = 260, 470, 1120, 850
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((ex0, ey0, ex1, ey1), 26, fill=(14, 18, 28, 235), outline=CARE_C + (180,), width=4)
        d.rectangle((640, 560, 760, 830), fill=(30, 40, 60, 255), outline=CARE_C + (255,), width=5)
        d.line((700, 560, 700, 830), fill=CARE_C + (200,), width=3)
        cv.alpha_composite(fade(lay, al))
        _put(cv, "入口", 28, 700, 528, al, color=CARE_C, glow=CARE_C, glow_a=0.2, weight="bold")
        # 申し込んだ人（左から入口へ → 退店で戻る）
        px = 380 + 180 * ease_out(prog(t, m_ko - 0.2, 0.8))
        if m_ta is not None and t >= m_ta:
            px -= 160 * ease_in_out(prog(t, m_ta + 0.2, 0.9))
        _pput(cv, _person(WARM_C, 1.0, 84), px, 740, al)
        # スタッフと吹き出し
        _pput(cv, _person((150, 220, 200), 1.0, 84), 860, 740, al)
        _put(cv, "スタッフ", 24, 860, 815, al, color=(180, 235, 220), glow=OK_C, glow_a=0.1, weight="bold")
        bk = ease_out_back(min(1, max(0, (t - m_ko) / 0.35)))
        if t >= m_ko:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((800, 600, 1100, 680), 22, fill=(240, 244, 252, 245))
            d.polygon([(850, 678), (880, 678), (862, 708)], fill=(240, 244, 252, 245))
            msg = "申し込みが出ています" if (m_ta is None or t < m_ta) else "ご退店をお願いします"
            d.text((950, 640), msg, font=ui.font("black", 26), fill=(30, 36, 50, 255), anchor="mm")
            cv.alpha_composite(fade(lay, al * min(1, (t - m_ko) / 0.2) * (0.85 + 0.15 * bk)))
        if m_ta is not None and t >= m_ta:
            k2 = ease_out(prog(t, m_ta, 0.4))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.line((600, 640, 360, 640), fill=OUT_C + (255,), width=10)
            d.polygon([(360, 620), (320, 640), (360, 660)], fill=OUT_C + (255,))
            cv.alpha_composite(fade(lay, al * k2))
            _put(cv, "退店をお願い", 30, 470, 600, al * k2, color=OUT_C, glow=OUT_C, glow_a=0.2)
    # 確かめ方の札
    checks = [("mimawari", "スタッフの見回り"), ("camera", "防犯カメラ"), ("kao", "顔認証（ある店だけ）"), ("card", "会員カードを止める")]
    for i, (nm, lb) in enumerate(checks):
        tt = _m(fx, nm)
        if tt is None or t < tt - 0.1:
            continue
        k = ease_out_back(min(1, (t - tt + 0.1) / 0.35))
        al = a * min(1, (t - tt + 0.1) / 0.2)
        y = 500 + i * 90
        lit = 1.0 + 0.6 * math.exp(-(t - tt) / 0.5) if t >= tt else 1.0
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((1200, y - 38, 1760, y + 38), 18, fill=(16, 24, 36, 240), outline=tuple(min(255, int(v * lit)) for v in OK_C) + (255,), width=4)
        d.ellipse((1222, y - 16, 1254, y + 16), fill=OK_C + (255,))
        cv.alpha_composite(fade(lay, al))
        _put(cv, lb, 32, 1500, y, al, 0.85 + 0.15 * k, color=(235, 245, 240), glow=OK_C, glow_a=0.15 * lit, weight="bold")


def _nanaten(cv, t, fx):
    """2024年の調査：答えた店 5,664店 → 自己申告の入店制限の申し込み 1,393人 → 申し込みがあった店 751店。
    店のアイコン7つのうち1つだけが光り（751÷5,327＝約14%）、残り6つに「0人」。棒で 14% を見せる。数字は報道（グリーンべると）のとおり"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m_ka = _m(fx, "kaito", default=s0 + 0.5)
    m_ni = _m(fx, "ninzu")
    m_75 = _m(fx, "mise751")
    m_na = _m(fx, "nana")
    m_ze = _m(fx, "zero")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "2024年の依存対策実施状況調査（全日遊連）　自己申告プログラムの「入店制限」", 32, W / 2, 150, a * hd, color=(225, 230, 240), glow=CARE_C, glow_a=0.1, weight="bold")
    # 上の数字の札
    nums = [(m_ka, "答えた店", 5664, "店", CARE_C, 360), (m_ni, "入店制限の申し込み", 1393, "人", WARM_C, 960), (m_75, "申し込みがあった店", 751, "店", OK_C, 1560)]
    for tt, lb, v, unit, col, x in nums:
        if tt is None or t < tt - 0.15:
            continue
        k = ease_out_back(min(1, (t - tt + 0.15) / 0.4))
        al = a * min(1, (t - tt + 0.15) / 0.25)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x - 260, 200, x + 260, 380), 26, fill=(16, 20, 30, 240), outline=col + (255,), width=5)
        cv.alpha_composite(fade(lay, al))
        _put(cv, lb, 30, x, 242, al, color=col, glow=col, glow_a=0.15, weight="bold")
        cnt = int(round(v * ease_out(prog(t, tt, 0.9))))
        _put(cv, f"{cnt:,}{unit}", 80, x, 320, al, 0.85 + 0.15 * k, color=(250, 250, 255), glow=col, glow_a=0.35)
    # 店7つ
    if m_75 is not None and t >= m_75 - 0.3:
        k0 = ease_out(prog(t, m_75 - 0.3, 0.5))
        lit_t = m_na if m_na is not None else m_75 + 1.5
        for i in range(7):
            x = 300 + i * 220
            appear = m_75 - 0.3 + 0.08 * i
            if t < appear:
                continue
            kk = ease_out_back(min(1, (t - appear) / 0.35))
            al = a * min(1, (t - appear) / 0.2)
            on = (i == 3)
            if t >= lit_t:
                dim = 1.0 if on else max(0.45, 1 - 0.55 * ease_out(prog(t, lit_t, 0.5)))
            else:
                dim = 1.0
            col = OK_C if (on and t >= lit_t) else (CARE_C if t < lit_t else GRAY_C)
            _pput(cv, _mini_shop(150, col, dim), x, 520, al, (0.8 + 0.2 * kk) * (1.12 if on and t >= lit_t else 1.0))
            if on and t >= lit_t and t - lit_t < 0.8:
                _sparks(cv, x, 480, t - lit_t, al, n=26, seed=77, color=(190, 255, 220), grav=150, dur=0.8)
            if not on and m_ze is not None and t >= m_ze + 0.06 * i:
                kz = ease_out(prog(t, m_ze + 0.06 * i, 0.3))
                _put(cv, "0人", 34, x, 630, al * kz, color=(200, 205, 220), glow=GRAY_C, glow_a=0.15)
        if t >= lit_t:
            kl = ease_out(prog(t, lit_t, 0.45))
            _put(cv, "7店に1店ぐらい", 48, 960, 700, a * kl, color=OK_C, glow=OK_C, glow_a=0.35)
            # 14% の棒
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            bx0, bx1, by = 460, 1460, 775
            d.rounded_rectangle((bx0, by - 20, bx1, by + 20), 20, fill=(40, 46, 60, 255))
            fr = 751 / 5327 * ease_out(prog(t, lit_t + 0.2, 0.8))
            d.rounded_rectangle((bx0, by - 20, bx0 + (bx1 - bx0) * max(fr, 0.02), by + 20), 20, fill=OK_C + (255,))
            cv.alpha_composite(fade(lay, a * kl))
            _put(cv, "751店 ÷ 導入5,327店 ＝ 約14%", 28, 960, 830, a * kl, color=(220, 230, 240), glow=OK_C, glow_a=0.1, weight="bold")
        _ = k0


def _ikkatsu(cv, t, fx):
    """今：人が紙を1枚ずつ、店ごとに持っていく（3つの店へ別々の矢印）。
    「まとめて届く」で紙が1枚にまとまり、真ん中の「まとめて申告（検討）」の箱から6つの店へ同時に線がのびて光る。「隣町」で遠くの店が足される。
    「ネットで」で左の家のスマホが光り、紙の代わりにスマホから箱へ。「決まってはいない」で「まだ決まっていない」のはんこ、下に「目安：約1年半後 国の基本計画の変更」"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m_im = _m(fx, "ima", default=s0 + 0.3)
    m_ma = _m(fx, "matome")
    m_to = _m(fx, "tonari")
    m_ne = _m(fx, "net")
    m_sm = _m(fx, "sumaho")
    m_da = _m(fx, "mada")
    m_kk = _m(fx, "keikaku")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "警察庁が検討を求めたこと：まとめて申告・デジタルの本人確認", 32, W / 2, 150, a * hd, color=(225, 230, 240), glow=CARE_C, glow_a=0.1, weight="bold")
    pm = ease_in_out(prog(t, m_ma, 0.7)) if m_ma is not None else 0.0
    # 左：申し込む人（家）
    _pput(cv, _person(WARM_C, 1.0, 96), 240, 520, a * ease_out(prog(t, s0, 0.4)))
    _put(cv, "申し込む人", 28, 240, 620, a * hd, color=WARM_C, glow=WARM_C, glow_a=0.15, weight="bold")
    # ラベル（今／検討）
    tag = "今：店ごとに、紙で" if pm < 0.5 else "検討：1回で、まとめて届く"
    tagc = (220, 225, 235) if pm < 0.5 else OUT_C
    _put(cv, tag, 40, 1100, 200, a * hd, color=tagc, glow=tagc, glow_a=0.25)
    shops = [(1180, 330), (1300, 540), (1180, 750)]
    extra = [(1560, 300), (1700, 520), (1560, 740)]
    hub = (760, 545)
    # 店
    for i, (x, y) in enumerate(shops):
        k = ease_out_back(min(1, max(0, (t - m_im - 0.1 * i) / 0.35)))
        lit = 1.0
        col = CARE_C
        if pm > 0:
            col = OK_C
        _pput(cv, _mini_shop(140, col, lit), x, y, a * min(1, max(0, (t - m_im - 0.1 * i) / 0.2)), 0.8 + 0.2 * k)
    if m_to is not None:
        for i, (x, y) in enumerate(extra):
            tt = m_to + 0.12 * i
            if t < tt:
                continue
            k = ease_out_back(min(1, (t - tt) / 0.35))
            _pput(cv, _mini_shop(120, OK_C, 1.0), x, y, a * min(1, (t - tt) / 0.2), 0.8 + 0.2 * k)
        if t >= m_to:
            _put(cv, "隣町の店も", 30, 1690, 640, a * ease_out(prog(t, m_to, 0.4)), color=OK_C, glow=OK_C, glow_a=0.2, weight="bold")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # 今：3本の別々の道（紙が1枚ずつ動く）
    if pm < 1:
        for i, (x, y) in enumerate(shops):
            d.line((300, 520, x - 80, y), fill=(200, 205, 220, int(200 * (1 - pm))), width=4)
        cv.alpha_composite(fade(lay, a))
        for i, (x, y) in enumerate(shops):
            ph = ((t - m_im) * 0.5 + i / 3) % 1.0
            if t < m_im:
                break
            px = 300 + (x - 80 - 300) * ph; py = 520 + (y - 520) * ph
            _pput(cv, _doc((200, 205, 220), 46), px, py, a * (1 - pm) * min(1, ph * 6, (1 - ph) * 6))
    # 検討：箱から全部の店へ
    if pm > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        targets = list(shops) + (extra if (m_to is not None and t >= m_to) else [])
        for (x, y) in targets:
            d.line((hub[0] + 120, hub[1], x - 70, y), fill=OK_C + (220,), width=5)
        d.line((300, 520, hub[0] - 130, hub[1]), fill=OUT_C + (230,), width=7)
        cv.alpha_composite(fade(lay, a * pm))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((hub[0] - 130, hub[1] - 70, hub[0] + 130, hub[1] + 70), 24, fill=(36, 30, 18, 245), outline=OUT_C + (255,), width=5)
        cv.alpha_composite(fade(lay, a * pm))
        _put(cv, "まとめて申告", 34, hub[0], hub[1] - 16, a * pm, color=(255, 240, 210), glow=OUT_C, glow_a=0.3)
        _put(cv, "（検討）", 26, hub[0], hub[1] + 30, a * pm, color=OUT_C, glow=OUT_C, glow_a=0.1, weight="bold")
        # 光の粒
        for j, (x, y) in enumerate(targets):
            ph = ((t - m_ma) * 0.8 + j * 0.13) % 1.0
            px = hub[0] + 120 + (x - 70 - hub[0] - 120) * ph; py = hub[1] + (y - hub[1]) * ph
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(220, 255, 235, 255))
            cv.alpha_composite(fade(lay, a * pm))
    # ネット・スマホ
    if m_ne is not None and t >= m_ne - 0.1:
        k = ease_out_back(min(1, (t - m_ne + 0.1) / 0.4))
        lit = 1.0 + (0.7 * math.exp(-(t - m_sm) / 0.6) if (m_sm is not None and t >= m_sm) else 0.0)
        _pput(cv, _phone(120, 200, OUT_C, min(1.0, lit)), 240, 740, a * min(1, (t - m_ne + 0.1) / 0.25), 0.8 + 0.2 * k)
        _put(cv, "ネットで申し込み？（1年前の講話で検討に）", 26, 640, 800, a * min(1, (t - m_ne) / 0.3) if t >= m_ne else 0, color=OUT_C, glow=OUT_C, glow_a=0.15, weight="bold")
        if m_sm is not None and t >= m_sm and t - m_sm < 0.8:
            _sparks(cv, 240, 710, t - m_sm, a, n=30, seed=55, color=(255, 220, 150), grav=150, dur=0.8)
    # まだ決まっていない
    if m_da is not None and t >= m_da:
        tl = t - m_da
        kb = ease_out_back(min(1, tl / 0.3))
        _pput(cv, _stamp("まだ決まっていない", (255, 210, 90), 52).rotate(-7, resample=Image.BICUBIC, expand=True), 760, 330, a * min(1, tl / 0.15), 1.35 - 0.35 * kb)
        if tl < 0.6:
            cv.alpha_composite(fade(_edge(OUT_C), 0.22 * a * math.exp(-tl / 0.35)))
    if m_kk is not None and t >= m_kk:
        k = ease_out(prog(t, m_kk, 0.4))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((380, 620, 1140, 680), 20, fill=(20, 26, 40, 240), outline=CARE_C + (255,), width=4)
        cv.alpha_composite(fade(lay, a * k))
        _put(cv, "目安：約1年半後　国の基本計画の変更", 30, 760, 650, a * k, color=(230, 238, 250), glow=CARE_C, glow_a=0.15, weight="bold")


# ---------------------------------------------------------------- ニュース第11回：貯玉補償（分かれ道・賞品と上限・変わった5つ・確かめる3つ。図解のアニメ。実在の店・カード・カタログは描かない）
TAMA_C = (120, 200, 255)     # 貯玉・カード（青）
KIKIN_C = (255, 190, 90)     # 補償基金（橙）
SHOP_C = (130, 225, 170)     # 店が清算（緑）


def _ccard(w, col, lit=1.0, label="会員カード"):
    """会員カードのアイコン（角丸の板＋玉の模様だけ。実在のカードの絵柄は描かない）"""
    key = ("ccard11", w, col, round(lit, 2), label)
    if key not in _C:
        h = int(w * 0.62)
        c = tuple(int(v * lit) for v in col)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), int(h * 0.14), fill=(22, 30, 48, 245), outline=c + (255,), width=max(3, w // 40))
        d.rectangle((w * 0.1, h * 0.22, w * 0.34, h * 0.42), fill=(230, 200, 110, 255))
        for i in range(5):
            r = h * 0.07
            x = w * (0.18 + 0.14 * i); y = h * 0.7
            d.ellipse((x - r, y - r, x + r, y + r), fill=(215, 225, 240, 255), outline=c + (255,), width=2)
        if label:
            d.text((w * 0.66, h * 0.32), label, font=ui.font("bold", max(14, w // 10)), fill=c + (255,), anchor="mm")
        _C[key] = im
    return _C[key]


def _box11(w, h, col, title, sub=None, lit=1.0, fill=(16, 20, 30, 242), tsize=34, ssize=24):
    key = ("box11", w, h, col, title, sub, round(lit, 2), fill, tsize, ssize)
    if key not in _C:
        c = tuple(min(255, int(v * lit)) for v in col)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w - 4, h - 4), 22, fill=fill, outline=c + (255,), width=5)
        tc = (30, 34, 44, 255) if sum(fill[:3]) > 500 else (245, 245, 250, 255)
        if sub:
            d.text((w / 2, h * 0.38), title, font=ui.font("black", tsize), fill=tc, anchor="mm")
            d.text((w / 2, h * 0.72), sub, font=ui.font("bold", ssize), fill=c + (255,), anchor="mm")
        else:
            d.text((w / 2, h / 2), title, font=ui.font("black", tsize), fill=tc, anchor="mm")
        _C[key] = im
    return _C[key]


def _notice(w=260, lit=1.0):
    """閉店の貼り紙のイメージ（見出しの帯と線だけ。実在の告知は描かない）"""
    key = ("notice11", w, round(lit, 2))
    if key not in _C:
        h = int(w * 1.25)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle((4, 4, w - 5, h - 5), fill=(246, 244, 236, 255), outline=(200, 190, 170, 255), width=3)
        d.rectangle((18, 18, w - 19, 70), fill=(60, 70, 96, 255))
        d.text((w / 2, 44), "閉店のお知らせ", font=ui.font("black", int(w * 0.11)), fill=(250, 250, 255, 255), anchor="mm")
        for i in range(3):
            d.line((26, 96 + i * 26, w - 26, 96 + i * 26), fill=(150, 150, 160, 255), width=5)
        c = tuple(min(255, int(v * lit)) for v in (220, 120, 40))
        d.rounded_rectangle((18, h - 120, w - 19, h - 36), 10, outline=c + (255,), width=5)
        d.text((w / 2, h - 96), "貯玉の交換", font=ui.font("black", int(w * 0.1)), fill=(40, 40, 50, 255), anchor="mm")
        d.text((w / 2, h - 58), "この日まで", font=ui.font("black", int(w * 0.1)), fill=c + (255,), anchor="mm")
        # 留めテープ
        d.rectangle((w / 2 - 34, 0, w / 2 + 34, 14), fill=(255, 230, 160, 200))
        _C[key] = im
    return _C[key]


def _catalog(w=170, col=KIKIN_C):
    key = ("catalog11", w, col)
    if key not in _C:
        h = int(w * 1.3)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((8, 4, w - 4, h - 4), 10, fill=(250, 246, 236, 255), outline=col + (255,), width=5)
        d.rectangle((4, 4, 22, h - 4), fill=col + (255,))
        d.text((w / 2 + 8, 34), "CATALOG", font=ui.font("black", int(w * 0.13)), fill=(80, 70, 60, 255), anchor="mm")
        for i, (x, y) in enumerate([(0.35, 0.42), (0.7, 0.42), (0.35, 0.72), (0.7, 0.72)]):
            cx, cy = w * x + 6, h * y
            r = w * 0.12
            shape = [(cx - r, cy - r, cx + r, cy + r)]
            if i % 2 == 0:
                d.ellipse(shape[0], fill=(170, 200, 230, 255))
            else:
                d.rounded_rectangle(shape[0], 6, fill=(240, 190, 150, 255))
        _C[key] = im
    return _C[key]


def _parcel(w=150, col=KIKIN_C):
    key = ("parcel11", w, col)
    if key not in _C:
        h = int(w * 0.8)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle((4, h * 0.2, w - 5, h - 5), fill=(200, 160, 110, 255), outline=(120, 90, 60, 255), width=4)
        d.polygon([(4, h * 0.2), (w * 0.2, 4), (w * 0.8, 4), (w - 5, h * 0.2)], fill=(220, 180, 130, 255), outline=(120, 90, 60, 255))
        d.rectangle((w * 0.44, h * 0.2, w * 0.56, h - 5), fill=col + (255,))
        d.rectangle((w * 0.12, h * 0.5, w * 0.38, h * 0.72), fill=(250, 250, 250, 255))
        _C[key] = im
    return _C[key]


def _cash(w=170):
    key = ("cash11", w)
    if key not in _C:
        h = int(w * 0.5)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for k in range(3):
            o = k * 8
            d.rounded_rectangle((4 + o, 4 + o, w - 30 + o, h - 22 + o), 8, fill=(200, 226, 196, 255), outline=(90, 130, 90, 255), width=3)
        d.ellipse((w / 2 - 14, h / 2 - 12, w / 2 + 14, h / 2 + 16), outline=(90, 130, 90, 255), width=3)
        _C[key] = im
    return _C[key]


def _wakaremichi(cv, t, fx):
    """店が潰れたら：左に会員カード（預けた玉）→「店に払う力は？」の分かれ道。
    上の道（緑）＝払える → 店が清算（交換・引き継ぎの案内、閉店の貼り紙）。下の道（橙）＝払えない → 基金の理事会が判断 → 補償。
    「ふつうに閉める」で上の道が光って下が暗くなり、「動かない」で下の道に「基金は動かない」。「見落とさない」で貼り紙が脈打つ。中身は基金の説明にあるものだけ"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m_ha = _m(fx, "harau", default=s0 + 0.2)
    m_se = _m(fx, "seisan")
    m_an = _m(fx, "annai")
    m_hg = _m(fx, "harigami")
    m_ki = _m(fx, "kikin")
    m_hr = _m(fx, "harae")
    m_rj = _m(fx, "riji")
    m_km = _m(fx, "kimeta")
    m_fu = _m(fx, "futsu")
    m_ug = _m(fx, "ugokanai")
    m_mi = _m(fx, "miotosu")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "店が閉まるとき、預けた玉は？（貯玉補償基金の説明から）", 32, W / 2, 150, a * hd, color=(225, 230, 240), glow=TAMA_C, glow_a=0.1, weight="bold")
    # 左：カード → 分かれ目
    _pput(cv, _ccard(250, TAMA_C), 250, 450, a * hd, 0.9 + 0.1 * hd)
    _put(cv, "預けた玉", 30, 250, 560, a * hd, color=TAMA_C, glow=TAMA_C, glow_a=0.15, weight="bold")
    fork = (560, 450)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((380, 450, fork[0] - 120, 450), fill=(200, 210, 230, 230), width=8)
    cv.alpha_composite(fade(lay, a * hd))
    _pput(cv, _box11(250, 130, (220, 225, 240), "店に", "払う力は？", 1.0, tsize=34, ssize=32), fork[0], fork[1], a * hd)
    dim_low = 1.0
    if m_fu is not None and t >= m_fu:
        dim_low = 1 - 0.55 * ease_out(prog(t, m_fu, 0.5))
    lit_up = 1.0 + (0.5 * math.exp(-(t - m_fu) / 0.8) if (m_fu is not None and t >= m_fu) else 0.0)
    # 上の道：払える
    if t >= m_ha - 0.1:
        k = ease_out(prog(t, m_ha - 0.1, 0.6))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, y0, x1, y1 = fork[0] + 125, fork[1] - 30, 880, 290
        d.line((x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k), fill=tuple(min(255, int(v * lit_up)) for v in SHOP_C) + (255,), width=9)
        cv.alpha_composite(fade(lay, a))
        _put(cv, "払える", 30, 690, 330, a * k, color=SHOP_C, glow=SHOP_C, glow_a=0.2)
        if m_se is not None and t >= m_se - 0.1:
            kb = ease_out_back(min(1, (t - m_se + 0.1) / 0.4))
            _pput(cv, _box11(420, 130, SHOP_C, "店が清算する", "交換・引き継ぎの案内", lit_up), 1100, 290, a * min(1, (t - m_se + 0.1) / 0.25), 0.85 + 0.15 * kb)
        if m_fu is not None and t >= m_fu:
            kf = ease_out(prog(t, m_fu, 0.4))
            _put(cv, "ふつうの閉店は、こっち", 30, 1100, 200, a * kf, color=SHOP_C, glow=SHOP_C, glow_a=0.3)
    # 貼り紙
    tn = m_an if m_an is not None else m_hg
    if tn is not None and t >= tn - 0.1:
        k = ease_out_back(min(1, (t - tn + 0.1) / 0.45))
        pulse = 1.0
        if m_mi is not None and t >= m_mi:
            pulse = 1.0 + 0.06 * math.sin((t - m_mi) * 7) * math.exp(-(t - m_mi) / 1.5)
        lit = 1.0 + (0.4 if (m_hg is not None and t >= m_hg) else 0.0)
        _pput(cv, _notice(230, min(1.4, lit)).rotate(4, resample=Image.BICUBIC, expand=True), 1560, 330, a * min(1, (t - tn + 0.1) / 0.25), (0.7 + 0.15 * k) * pulse)
        if m_mi is not None and t >= m_mi:
            km = ease_out(prog(t, m_mi, 0.4))
            _put(cv, "見落とさない", 34, 1560, 520, a * km, color=(255, 200, 120), glow=(255, 160, 60), glow_a=0.35)
    # 下の道：払えない
    tk = m_ki if m_ki is not None else m_hr
    if tk is not None and t >= tk - 0.1:
        k = ease_out(prog(t, tk - 0.1, 0.6))
        col = tuple(int(v * dim_low) for v in KIKIN_C)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, y0, x1, y1 = fork[0] + 125, fork[1] + 30, 880, 630
        d.line((x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k), fill=col + (255,), width=9)
        cv.alpha_composite(fade(lay, a))
        th = m_hr if m_hr is not None else tk
        if t >= th:
            _put(cv, "払えない", 30, 690, 590, a * ease_out(prog(t, th, 0.4)), color=col, glow=col, glow_a=0.2)
        # 理事会
        if m_rj is not None and t >= m_rj - 0.1:
            kr = ease_out_back(min(1, (t - m_rj + 0.1) / 0.4))
            al = a * min(1, (t - m_rj + 0.1) / 0.25) * dim_low
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((900, 560, 1260, 710), 22, fill=(30, 26, 18, 240), outline=col + (255,), width=5)
            d.ellipse((990, 630, 1170, 680), fill=(70, 60, 40, 255))
            cv.alpha_composite(fade(lay, al))
            for i, x in enumerate((980, 1040, 1120, 1180)):
                _pput(cv, _person(col, 1.0, 40), x, 620 - (8 if i in (1, 2) else 0), al, 0.9 + 0.1 * kr)
            _put(cv, "基金の理事会", 28, 1080, 585, al, color=col, glow=col, glow_a=0.2, weight="bold")
        if m_km is not None and t >= m_km - 0.1:
            kb = ease_out_back(min(1, (t - m_km + 0.1) / 0.4))
            al = a * min(1, (t - m_km + 0.1) / 0.25) * dim_low
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.line((1270, 635, 1330, 635), fill=col + (255,), width=8)
            d.polygon([(1330, 615), (1362, 635), (1330, 655)], fill=col + (255,))
            cv.alpha_composite(fade(lay, al))
            _pput(cv, _box11(400, 130, KIKIN_C, "基金が補償", "「自分では返せない」と決めたら", dim_low, ssize=22), 1570, 635, al, 0.85 + 0.15 * kb)
            if t - m_km < 0.6:
                _sparks(cv, 1570, 610, t - m_km, al, n=22, seed=111, color=(255, 220, 150), grav=200, dur=0.6)
        if m_ug is not None and t >= m_ug:
            ku = ease_out(prog(t, m_ug, 0.35))
            _pput(cv, _stamp("ふつうの閉店では動かない", (255, 150, 90), 40).rotate(-5, resample=Image.BICUBIC, expand=True), 1330, 640, a * ku, 1.25 - 0.25 * ease_out_back(min(1, (t - m_ug) / 0.3)))


def _hosho100(cv, t, fx):
    """補償の中身：現金・商品券・金券に ✕、カタログと小包（郵送）。
    上限の目盛り：貯玉25万個×4円、貯メダル5万枚×20円 ＝ どちらも100万円。「95%」で、100人のうち95人ぶんの人型が「10万円以下」の低いところに集まる（2018年のアンケート、報道）"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m_ge = _m(fx, "genkin", default=s0 + 0.2)
    m_sh = _m(fx, "shohin")
    m_ca = _m(fx, "catalog")
    m_yu = _m(fx, "yuso")
    m_kk = _m(fx, "kinken")
    m_hk = _m(fx, "hikide")
    m_jo = _m(fx, "jogen")
    m_ta = _m(fx, "tama")
    m_me = _m(fx, "medal")
    m_10 = _m(fx, "man100")
    m_en = _m(fx, "enq")
    m_95 = _m(fx, "p95")
    m_ts = _m(fx, "tsuzuku")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "基金の補償：何で、いくらまで？", 32, W / 2, 150, a * hd, color=(225, 230, 240), glow=KIKIN_C, glow_a=0.1, weight="bold")
    p2 = ease_in_out(prog(t, m_jo - 0.3, 0.6)) if m_jo is not None else 0.0
    # 第1段：何で（上限の話になったら左上に縮む）
    a1 = a * (1 - 0.55 * p2)
    sc1 = 1 - 0.4 * p2
    ox = -330 * p2; oy = -205 * p2
    if t >= m_ge - 0.1:
        k = ease_out_back(min(1, (t - m_ge + 0.1) / 0.4))
        for i, (lb, x) in enumerate((("現金", 420), ("商品券", 640), ("金券", 860))):
            tt = m_ge if i == 0 else (m_kk if m_kk is not None else m_ge + 0.4)
            if t < tt - 0.1:
                continue
            al = a1 * min(1, (t - tt + 0.1) / 0.25)
            px = 960 + (x - 960) * sc1 + ox; py = 430 * sc1 + 540 * (1 - sc1) + oy
            if i == 0:
                _pput(cv, _cash(170), px, py, al, sc1 * (0.85 + 0.15 * k))
            else:
                _pput(cv, _box11(170, 90, (210, 215, 225), lb, None, 1.0, fill=(236, 238, 244, 255), tsize=30), px, py, al, sc1)
            _put(cv, lb, 28, px, py + 75 * sc1, al, sc1, color=(220, 225, 235), glow=GRAY_C, glow_a=0.1, weight="bold")
            _cross(cv, px, py, int(56 * sc1), al * ease_out(prog(t, tt + 0.15, 0.25)))
    if m_sh is not None and t >= m_sh - 0.1:
        k = ease_out_back(min(1, (t - m_sh + 0.1) / 0.4))
        al = a1 * min(1, (t - m_sh + 0.1) / 0.25)
        px = 960 + (1240 - 960) * sc1 + ox; py = 430 * sc1 + 540 * (1 - sc1) + oy
        _put(cv, "賞品で", 44, px, py - 150 * sc1, al, sc1 * (0.85 + 0.15 * k), color=KIKIN_C, glow=KIKIN_C, glow_a=0.35)
        tc = m_ca if m_ca is not None else m_sh + 0.3
        if t >= tc - 0.1:
            _pput(cv, _catalog(150), px, py, a1 * min(1, (t - tc + 0.1) / 0.25), sc1 * ease_out_back(min(1, (t - tc + 0.1) / 0.4)))
        if m_yu is not None and t >= m_yu - 0.1:
            kp = ease_in_out(prog(t, m_yu, 0.9))
            qx = px + (220 + 120 * kp) * sc1
            _pput(cv, _parcel(140), qx, py + 20 * sc1, a1 * min(1, (t - m_yu + 0.1) / 0.25), sc1)
            _put(cv, "郵送で届く", 28, px + 300 * sc1, py + 110 * sc1, a1 * min(1, (t - m_yu) / 0.3) if t >= m_yu else 0, sc1, color=KIKIN_C, glow=KIKIN_C, glow_a=0.15, weight="bold")
    if m_hk is not None and t >= m_hk and p2 < 0.5:
        kh = ease_out(prog(t, m_hk, 0.3))
        _put(cv, "（引き出物ではありません）", 26, 1240, 660, a * kh * (1 - 2 * p2), color=(200, 205, 220), glow=GRAY_C, glow_a=0.1, weight="bold")
    # 第2段：上限
    if p2 > 0:
        bx, by0, by1 = 960, 700, 290   # 目盛り（下＝0、上＝100万円）
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((bx - 40, by1 - 10, bx + 40, by0 + 10), 30, fill=(30, 34, 46, 245), outline=(120, 130, 150, 255), width=3)
        for j in range(11):
            y = by0 - (by0 - by1) * j / 10
            d.line((bx + 44, y, bx + (70 if j % 5 == 0 else 58), y), fill=(150, 160, 180, 255), width=3)
        cv.alpha_composite(fade(lay, a * p2))
        _put(cv, "0円", 24, bx + 120, by0, a * p2, color=(190, 195, 210), glow=GRAY_C, glow_a=0.1, weight="bold")
        _put(cv, "50万", 24, bx + 125, (by0 + by1) / 2, a * p2, color=(190, 195, 210), glow=GRAY_C, glow_a=0.1, weight="bold")
        fill = 0.0
        if m_10 is not None and t >= m_10 - 0.2:
            fill = ease_out(prog(t, m_10 - 0.2, 0.9))
        elif m_ta is not None and t >= m_ta:
            fill = 0.35 * ease_out(prog(t, m_ta, 0.8))
        if fill > 0:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            yt = by0 - (by0 - by1) * fill
            d.rounded_rectangle((bx - 30, yt, bx + 30, by0), 26, fill=KIKIN_C + (255,))
            cv.alpha_composite(fade(lay, a * p2))
        if m_10 is not None and t >= m_10:
            k = ease_out_back(min(1, (t - m_10) / 0.4))
            _yen(cv, 1000000, 64, bx + 270, by1 + 30, a * min(1, (t - m_10) / 0.25), base=(255, 236, 200), scale=0.85 + 0.15 * k)
            _put(cv, "上限（4円で換算）", 26, bx + 270, by1 + 88, a * min(1, (t - m_10) / 0.3), color=KIKIN_C, glow=KIKIN_C, glow_a=0.15, weight="bold")
            if t - m_10 < 0.7:
                _sparks(cv, bx, by1, t - m_10, a, n=30, seed=121, color=(255, 230, 160), grav=250, dur=0.7)
        # 式（左）
        rows = [(m_ta, "貯玉", "25万個 × 4円"), (m_me, "貯メダル", "5万枚 × 20円")]
        for i, (tt, lb, ex) in enumerate(rows):
            if tt is None or t < tt - 0.1:
                continue
            k = ease_out_back(min(1, (t - tt + 0.1) / 0.4))
            al = a * min(1, (t - tt + 0.1) / 0.25)
            y = 400 + i * 175
            _pput(cv, _box11(560, 120, TAMA_C, ex, lb + "（1人・1店ごと）", 1.0, tsize=40, ssize=24), 480, y, al, 0.85 + 0.15 * k)
            if m_10 is not None and t >= m_10:
                _put(cv, "＝ 100万円", 34, 480, y + 88, a * ease_out(prog(t, m_10 + 0.1 * i, 0.3)), color=(255, 236, 200), glow=KIKIN_C, glow_a=0.25)
        # 95%（右）
        if m_95 is not None and t >= m_95 - 0.2:
            k95 = ease_out(prog(t, m_95 - 0.2, 0.6))
            y10 = by0 - (by0 - by1) * 0.1
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.line((bx - 60, y10, 1800, y10), fill=(140, 230, 180, 230), width=4)
            cv.alpha_composite(fade(lay, a * k95))
            _put(cv, "10万円", 24, bx - 120, y10, a * k95, color=(160, 235, 190), glow=SHOP_C, glow_a=0.15, weight="bold")
            for j in range(20):
                row, col_ = divmod(j, 10)
                on = j < 19
                tt = m_95 + 0.03 * j
                if t < tt:
                    continue
                x = 1300 + col_ * 50
                ytarget = y10 - 40 - row * 60 if on else by1 + 100
                yy = ytarget - 60 * (1 - ease_out(prog(t, tt, 0.4)))
                _pput(cv, _person(SHOP_C if on else (200, 205, 220), 1.0, 34), x, yy, a * min(1, (t - tt) / 0.2))
            _put(cv, "95%以上が10万円以下", 38, 1525, 450, a * k95, color=(170, 240, 200), glow=SHOP_C, glow_a=0.3)
            tl = m_en if m_en is not None else m_95
            _put(cv, "2018年のアンケート（報道）", 24, 1525, 497, a * k95, color=(190, 200, 215), glow=GRAY_C, glow_a=0.1, weight="bold")
            _ = tl
        if m_ts is not None and t >= m_ts:
            kt = ease_out(prog(t, m_ts, 0.4))
            _put(cv, "まず、店が続くかどうか", 40, 1250, 765, a * kt, color=(255, 220, 150), glow=(255, 170, 60), glow_a=0.3)


def _cal5(cv, t, t0, a, cx, cy):
    """5年の物差し：右端が最後の営業日、左へ5年。中のカード（使った）は緑、外のカードは灰色"""
    k = ease_out(prog(t, t0, 0.6))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, x1 = cx - 380, cx + 380
    d.line((x0 - 80, cy, x1, cy), fill=(150, 160, 180, 255), width=6)
    for i in range(6):
        x = x1 - (x1 - x0) * i / 5
        d.line((x, cy - 16, x, cy + 16), fill=(180, 190, 210, 255), width=4)
    xs = x1 - (x1 - x0) * k
    d.rounded_rectangle((xs, cy - 34, x1, cy + 34), 12, fill=SHOP_C + (70,), outline=SHOP_C + (255,), width=3)
    d.line((x1, cy - 70, x1, cy + 50), fill=(255, 140, 110, 255), width=6)
    cv.alpha_composite(fade(lay, a))
    _put(cv, "最後の営業日", 24, x1, cy - 92, a, color=(255, 170, 140), glow=(255, 120, 90), glow_a=0.15, weight="bold")
    _put(cv, "5年以内に使ったカード", 28, cx, cy + 70, a * k, color=SHOP_C, glow=SHOP_C, glow_a=0.2, weight="bold")
    for i, (fr, ok) in enumerate(((0.25, True), (0.7, True), (1.18, False))):
        x = x1 - (x1 - x0) * fr
        al = a * ease_out(prog(t, t0 + 0.4 + 0.2 * i, 0.3))
        _pput(cv, _ccard(110, SHOP_C if ok else GRAY_C, 1.0 if ok else 0.8, None), x, cy - 80 + (0 if ok else 10), al)
        if not ok:
            _put(cv, "対象外", 24, x, cy - 20, al, color=(200, 205, 215), glow=GRAY_C, glow_a=0.1, weight="bold")


def _kawatta5(cv, t, fx):
    """2026年11月から変わった5つ：左に番号の札が1つずつ並び、今の番号だけ光る。右に絵で中身。
    1 基金に加盟した貯玉システム（カード→システムの箱にチェック）／2 5年の物差し／3 はがき（250個・50枚以上）とサイトの掲載、250個×4円＝1,000円／
    4 上限の目盛りに点線「変えることがある（大きな災害など）」／5 店の譲渡：会社Aから会社Bへ看板はそのまま、会員が引き継がれないと「補償の対象外」"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    cs = [_m(fx, "c%d" % i) for i in range(1, 6)]
    if cs[0] is None:
        cs[0] = s0 + 0.3
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "2026年11月から　補償のルールで変わった5つ（貯玉補償基金）", 32, W / 2, 150, a * hd, color=(225, 230, 240), glow=KIKIN_C, glow_a=0.1, weight="bold")
    labels = ["加盟した貯玉システム", "5年以内に使ったカード", "はがきは250個・50枚以上", "災害なら上限が変わることも", "譲渡で引き継がれないと対象外"]
    cur = -1
    for i, tt in enumerate(cs):
        if tt is not None and t >= tt - 0.1:
            cur = i
    for i, tt in enumerate(cs):
        if tt is None or t < tt - 0.1:
            continue
        k = ease_out_back(min(1, (t - tt + 0.1) / 0.4))
        al = a * min(1, (t - tt + 0.1) / 0.25)
        on = (i == cur)
        y = 262 + i * 104
        col = KIKIN_C if on else (150, 156, 172)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((90, y - 44, 640, y + 44), 20, fill=(36, 30, 20, 245) if on else (18, 22, 32, 235), outline=col + (255,), width=5 if on else 3)
        d.ellipse((110, y - 30, 170, y + 30), fill=col + (255,))
        cv.alpha_composite(fade(lay, al))
        _put(cv, str(i + 1), 40, 140, y, al, color=(20, 20, 30), glow=col, glow_a=0.0)
        _put(cv, labels[i], 30, 405, y, al, (0.9 + 0.1 * k) * (1.0 if on else 0.96), color=(250, 245, 235) if on else (200, 205, 220), glow=col, glow_a=0.2 if on else 0.0, weight="black" if on else "bold")
    if cur < 0:
        return
    tt = cs[cur]
    ka = a * min(1, (t - tt + 0.1) / 0.3)
    cx, cy = 1260, 560
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((720, 220, 1820, 770), 30, fill=(14, 18, 28, 235), outline=KIKIN_C + (150,), width=4)
    cv.alpha_composite(fade(lay, ka))
    if cur == 0:
        m_sy = _m(fx, "system", default=tt + 0.8)
        _pput(cv, _ccard(220, TAMA_C), 930, 480, ka)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.line((1050, 480, 1260, 480), fill=TAMA_C + (230,), width=7)
        d.polygon([(1260, 460), (1292, 480), (1260, 500)], fill=TAMA_C + (230,))
        cv.alpha_composite(fade(lay, ka))
        ks = ease_out_back(min(1, max(0, (t - m_sy) / 0.4)))
        _pput(cv, _box11(400, 220, KIKIN_C, "貯玉のシステム", "基金に加盟", 1.0, tsize=36, ssize=28), 1520, 480, ka * min(1, max(0, (t - m_sy + 0.2) / 0.3)), 0.85 + 0.15 * ks)
        if t >= m_sy + 0.3:
            kc = ease_out(prog(t, m_sy + 0.3, 0.3))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.line((1620, 360, 1650, 390, 1710, 320), fill=SHOP_C + (255,), width=12)
            cv.alpha_composite(fade(lay, ka * kc))
        _put(cv, "補償の相手は「システム」ごと", 32, 1270, 690, ka, color=(235, 230, 220), glow=KIKIN_C, glow_a=0.15, weight="bold")
    elif cur == 1:
        _cal5(cv, t, tt + 0.2, ka, 1270, 500)
        m_ho = _m(fx, "hottara")
        m_bu = _m(fx, "bunsho")
        if m_ho is not None and t >= m_ho:
            kh = ease_out_back(min(1, (t - m_ho) / 0.4))
            _put(cv, "財布の奥のカード？", 30, 1000, 300, ka * min(1, (t - m_ho) / 0.3), 0.9 + 0.1 * kh, color=(210, 215, 225), glow=GRAY_C, glow_a=0.1, weight="bold")
        if m_bu is not None and t >= m_bu:
            kb = ease_out_back(min(1, (t - m_bu) / 0.3))
            _pput(cv, _stamp("前からの運用を文章に", (140, 220, 255), 36).rotate(-4, resample=Image.BICUBIC, expand=True), 1500, 690, ka * min(1, (t - m_bu) / 0.15), 1.2 - 0.2 * kb)
    elif cur == 2:
        m_hg = _m(fx, "hagaki", default=tt + 0.5)
        m_ch = _m(fx, "chigau")
        m_si = _m(fx, "site")
        m_ye = _m(fx, "yen1000")
        kh = ease_out_back(min(1, max(0, (t - m_hg) / 0.4)))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        px, py = 1000, 400
        d.rounded_rectangle((px - 150, py - 100, px + 150, py + 100), 10, fill=(250, 248, 240, 255), outline=(180, 170, 150, 255), width=3)
        d.rectangle((px + 90, py - 85, px + 135, py - 35), outline=(220, 90, 80, 255), width=4)
        for i in range(3):
            d.line((px - 120, py - 30 + i * 34, px + 60, py - 30 + i * 34), fill=(160, 160, 170, 255), width=5)
        cv.alpha_composite(fade(lay, ka * min(1, max(0, (t - m_hg + 0.2) / 0.3))))
        _put(cv, "はがきで案内", 30, px, py + 135, ka * kh, color=KIKIN_C, glow=KIKIN_C, glow_a=0.15, weight="bold")
        _put(cv, "貯玉250個以上", 38, 1480, 360, ka * kh, color=(250, 240, 220), glow=KIKIN_C, glow_a=0.2)
        _put(cv, "貯メダル50枚以上", 38, 1480, 420, ka * kh, color=(250, 240, 220), glow=KIKIN_C, glow_a=0.2)
        if m_ch is not None and t >= m_ch:
            kc = ease_out(prog(t, m_ch, 0.4))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((830, 580, 1710, 660), 20, fill=(18, 30, 24, 245), outline=SHOP_C + (255,), width=4)
            cv.alpha_composite(fade(lay, ka * kc))
            _put(cv, "それより少なくても、補償の対象（基金のサイトに載る）", 30, 1270, 620, ka * kc, color=(200, 245, 215), glow=SHOP_C, glow_a=0.2, weight="bold")
            if m_si is not None and t >= m_si and t - m_si < 0.6:
                _sparks(cv, 1270, 600, t - m_si, ka, n=24, seed=131, color=(190, 255, 220), grav=150, dur=0.6)
        if m_ye is not None and t >= m_ye:
            ky = ease_out_back(min(1, (t - m_ye) / 0.4))
            _put(cv, "250個 × 4円 ＝ 1,000円ぶん", 40, 1270, 715, ka * min(1, (t - m_ye) / 0.25), 0.85 + 0.15 * ky, color=(255, 236, 200), glow=KIKIN_C, glow_a=0.3)
    elif cur == 3:
        m_sa = _m(fx, "saigai", default=tt + 0.5)
        bx, by0, by1 = 1000, 730, 320
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((bx - 40, by1 - 10, bx + 40, by0 + 10), 30, fill=(30, 34, 46, 245), outline=(120, 130, 150, 255), width=3)
        d.rounded_rectangle((bx - 30, by1 + 20, bx + 30, by0), 26, fill=KIKIN_C + (230,))
        cv.alpha_composite(fade(lay, ka))
        _put(cv, "上限 100万円ぶん", 32, bx, by1 - 40, ka, color=(255, 236, 200), glow=KIKIN_C, glow_a=0.2)
        if t >= m_sa:
            ks = ease_out(prog(t, m_sa, 0.5))
            yy = by1 + 20 + 180 * ks
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            for x in range(int(bx - 80), int(bx + 520), 34):
                d.line((x, yy, x + 18, yy), fill=(255, 140, 110, 255), width=6)
            cv.alpha_composite(fade(lay, ka * ks))
            _put(cv, "変えることがある", 40, 1400, 470, ka * ks, color=(255, 190, 160), glow=(255, 120, 90), glow_a=0.3)
            _put(cv, "大きな災害などで、基金のお金が足りなくなりそうなとき", 26, 1400, 540, ka * ks, color=(220, 210, 205), glow=GRAY_C, glow_a=0.1, weight="bold")
    elif cur == 4:
        m_yz = _m(fx, "yuzu", default=tt + 0.4)
        m_hk = _m(fx, "hikitsugi")
        m_kb = _m(fx, "kanban")
        ky = ease_in_out(prog(t, m_yz, 0.9))
        _pput(cv, _mini_shop(220, SHOP_C, 1.0, "店"), 1270, 390, ka)
        _pput(cv, _box11(260, 90, (200, 205, 220), "A社", None, 1.0, tsize=36), 920, 580, ka * (1 - 0.5 * ky))
        _pput(cv, _box11(260, 90, KIKIN_C, "B社", None, 1.0, tsize=36), 1620, 580, ka * min(1, max(0, (t - m_yz) / 0.3)))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.line((1060, 580, 1060 + 400 * ky, 580), fill=KIKIN_C + (255,), width=8)
        if ky > 0.95:
            d.polygon([(1460, 560), (1490, 580), (1460, 600)], fill=KIKIN_C + (255,))
        cv.alpha_composite(fade(lay, ka))
        _put(cv, "店を譲る", 28, 1270, 540, ka * ky, color=KIKIN_C, glow=KIKIN_C, glow_a=0.15, weight="bold")
        # 会員（引き継がれない）
        if m_hk is not None and t >= m_hk:
            kh = ease_out(prog(t, m_hk, 0.5))
            for i in range(4):
                _pput(cv, _person(TAMA_C, 1.0 - 0.4 * kh, 46), 830 + i * 60, 670, ka)
            _cross(cv, 1150, 670, 34, ka * kh)
            _put(cv, "会員が引き継がれない → 補償の対象外", 32, 1270, 735, ka * kh, color=(255, 180, 160), glow=(255, 100, 80), glow_a=0.25)
        if m_kb is not None and t >= m_kb:
            kk = ease_out(prog(t, m_kb, 0.4))
            _put(cv, "看板はそのまま", 30, 1270, 262, ka * kk, color=(210, 245, 225), glow=SHOP_C, glow_a=0.2, weight="bold")


def _check3(cv, t, fx):
    """打つ側が確かめる3つ：チェックの欄が3つ。1つ目で虫めがねが店のリストをなぞり、「5420店」がカウントアップ（2026年1月末、J-NET通信）。
    2つ目でカードに「？」、3つ目で店の譲渡の矢印。言った順にチェックが入る"""
    a = _env(t, fx["start"], fx["end"], 0.3, 0.5)
    if a <= 0:
        return
    _black(cv, 0.66 * a)
    s0 = fx["start"]
    m_k1 = _m(fx, "k1", default=s0 + 0.5)
    m_se = _m(fx, "search")
    m_54 = _m(fx, "n5420")
    m_k2 = _m(fx, "k2")
    m_za = _m(fx, "zan")
    m_k3 = _m(fx, "k3")
    m_hi = _m(fx, "hiki")
    hd = ease_out(prog(t, s0, 0.4))
    _put(cv, "打つ側が確かめるのは3つ", 40, W / 2, 160, a * hd, color=(250, 245, 235), glow=KIKIN_C, glow_a=0.3)
    items = [(m_k1, "通っている店は、基金に入っている？", "基金のサイトで加盟店を調べられる", m_se),
             (m_k2, "長く行っていない店のカードの残りは？", "残りがどうなっているか、店で確かめる", m_za),
             (m_k3, "店が譲られるときは？", "会員が引き継がれるかを見る", m_hi)]
    for i, (tt, ti, su, tc) in enumerate(items):
        if tt is None or t < tt - 0.15:
            continue
        k = ease_out_back(min(1, (t - tt + 0.15) / 0.4))
        al = a * min(1, (t - tt + 0.15) / 0.25)
        y = 330 + i * 190
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((140, y - 75, 1140, y + 75), 24, fill=(16, 20, 30, 242), outline=KIKIN_C + (220,), width=4)
        d.rounded_rectangle((170, y - 40, 250, y + 40), 12, outline=(230, 235, 245, 255), width=6)
        cv.alpha_composite(fade(lay, al))
        _put(cv, ti, 34, 690, y - 22, al, 0.9 + 0.1 * k, color=(250, 248, 240), glow=KIKIN_C, glow_a=0.15)
        _put(cv, su, 26, 690, y + 30, al, color=KIKIN_C, glow=KIKIN_C, glow_a=0.1, weight="bold")
        tch = tc if tc is not None else tt + 1.2
        if t >= tch:
            kc = ease_out(prog(t, tch, 0.3))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            pts = [(184, y), (184 + 22 * min(1, kc * 2), y + 22 * min(1, kc * 2))]
            if kc > 0.5:
                f2 = (kc - 0.5) * 2
                pts.append((206 + 44 * f2, y + 22 - 66 * f2))
            d.line(pts, fill=SHOP_C + (255,), width=12)
            cv.alpha_composite(fade(lay, al))
            if t - tch < 0.5:
                _sparks(cv, 210, y, t - tch, al, n=16, seed=140 + i, color=(190, 255, 220), grav=150, dur=0.5)
    # 右の絵（今の項目）
    cur = -1
    for i, (tt, _, _, _) in enumerate(items):
        if tt is not None and t >= tt - 0.1:
            cur = i
    if cur < 0:
        return
    tt = items[cur][0]
    ka = a * min(1, (t - tt + 0.1) / 0.3)
    if cur == 0:
        for j in range(4):
            y = 300 + j * 86
            _pput(cv, _box11(420, 70, SHOP_C if j != 2 else (150, 156, 172), "加盟店" if j != 2 else "―", None, 1.0, tsize=28), 1500, y, ka * ease_out(prog(t, tt + 0.1 * j, 0.3)))
        if m_se is not None and t >= m_se - 0.2:
            ph = ease_in_out(prog(t, m_se - 0.2, 1.6))
            ly = 300 + 258 * ph
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.ellipse((1640 - 50, ly - 50, 1640 + 50, ly + 50), outline=(250, 250, 255, 255), width=8, fill=(255, 255, 255, 40))
            d.line((1675, ly + 35, 1730, ly + 90), fill=(250, 250, 255, 255), width=12)
            cv.alpha_composite(fade(lay, ka))
        if m_54 is not None and t >= m_54 - 0.1:
            k5 = ease_out(prog(t, m_54 - 0.1, 0.9))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.rounded_rectangle((1240, 630, 1760, 760), 22, fill=(36, 30, 18, 245), outline=KIKIN_C + (255,), width=4)
            cv.alpha_composite(fade(lay, ka * min(1, k5 * 3)))
            _put(cv, f"加盟店 {int(5420 * k5):,}店", 46, 1500, 678, ka * min(1, k5 * 3), color=(255, 240, 210), glow=KIKIN_C, glow_a=0.3)
            _put(cv, "2026年1月末（J-NET通信）", 22, 1500, 733, ka * min(1, k5 * 3), color=KIKIN_C, glow=KIKIN_C, glow_a=0.1, weight="bold")
    elif cur == 1:
        _pput(cv, _ccard(320, GRAY_C, 0.9, None), 1500, 480, ka)
        tz = m_za if m_za is not None else tt + 0.8
        if t >= tz:
            kz = ease_out_back(min(1, (t - tz) / 0.4))
            _put(cv, "？", 150, 1500, 480, ka * min(1, (t - tz) / 0.2), 0.7 + 0.3 * kz, color=(255, 236, 200), glow=KIKIN_C, glow_a=0.4)
    elif cur == 2:
        ky = ease_in_out(prog(t, tt + 0.3, 0.9))
        _pput(cv, _mini_shop(200, SHOP_C, 1.0, "店"), 1500, 370, ka)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.line((1320, 530, 1320 + 360 * ky, 530), fill=KIKIN_C + (255,), width=8)
        cv.alpha_composite(fade(lay, ka))
        _put(cv, "A社 → B社", 36, 1500, 575, ka * ky, color=KIKIN_C, glow=KIKIN_C, glow_a=0.2)
        if m_hi is not None and t >= m_hi:
            kh = ease_out(prog(t, m_hi, 0.5))
            for i in range(4):
                x = 1360 + i * 90 + 0 * kh
                _pput(cv, _person(TAMA_C, 1.0, 48), x, 670, ka * kh)
            _put(cv, "会員は引き継がれる？", 30, 1500, 740, ka * kh, color=(200, 230, 255), glow=TAMA_C, glow_a=0.2, weight="bold")


DRAW = {"garo_ken": _garo_ken2, "fog": _fog2, "konjiki": _konjiki3, "inazuma": _inazuma3, "door": _door3,
        "bousou": _bousou, "flame": _flame, "knife": _knife, "yari": _yari, "kourin": _kourin, "omedetou": _omedetou,
        "lever": _lever, "rebabu": _rebabu, "honeycomb": _honeycomb, "emergency": _emergency, "spiral": _spiral,
        "beat": _beat, "hane": _hane3, "battle": _battle3, "shingeki": _shingeki3, "nanairo": _nanairo2, "yami": _yami3,
        "tokei": _tokei3, "byousoku": _byousoku3, "kasane": _kasane3, "vlight": _vlight3, "count3000": _count3000_3,
        "kyokugen": _kyokugen3, "burst": _burst3, "tenraku": _tenraku, "fukkatsu": _fukkatsu,
        "lvmeter": _lvmeter, "flag": _flag, "hold4": _hold4,
        "santen": _santen, "jikagai": _jikagai, "count19": _count19,
        "okane": _okane, "wari": _wari, "busoku": _busoku,
        "nana": _nana, "wakaru": _wakaru, "youbou": _youbou,
        "tesuryo": _tesuryo, "kentei": _kentei, "nyukae": _nyukae, "keisan": _keisan,
        "youbou3": _youbou3, "kotowari": _kotowari, "haba": _haba,
        "kensu": _kensu, "kentou3": _kentou3, "renmark": _renmark, "soto": _soto,
        "kinshi": _kinshi, "deguchi": _deguchi, "hizuke": _hizuke,
        "shinkoku": _shinkoku, "nanaten": _nanaten, "ikkatsu": _ikkatsu,
        "wakaremichi": _wakaremichi, "hosho100": _hosho100, "kawatta5": _kawatta5, "check3": _check3}


NOTE = "※演出はイメージです。実機の演出ではありません"


def _note(cv, a):
    """注釈：演出が出ている間だけ、右上に小さく"""
    if "note" not in _C:
        f = ui.font("medium", 24)
        w = int(ui.text_w(NOTE, f)) + 36
        im = Image.new("RGBA", (w, 42), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 41), 8, fill=(0, 0, 0, 150))
        d.text((w / 2, 21), NOTE, font=f, fill=(255, 255, 255, 235), anchor="mm")
        _C["note"] = im
    im = _C["note"]
    paste(cv, im, (W - im.width - 36, 84), a)


def draw(cv, scene, t):
    """今出ている再現演出をすべて描く（キャラの上・字幕の下）。出ている間は注釈も出す"""
    na = 0.0
    for fx in scene.get("fx", []):
        if fx["start"] - 0.2 <= t < fx["end"] + 1.0:
            DRAW[fx["kind"]](cv, t, fx)
            if fx["kind"] in NO_NOTE:
                continue
            first = min([v for ms in fx["marks"].values() for v in ms] or [fx["start"]])
            na = max(na, _env(t, first - 0.3, fx["end"] + 0.3, 0.3, 0.4))
    if na > 0:
        _note(cv, na)
