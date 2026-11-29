import React from 'react';
import {Img, interpolate, spring, staticFile} from 'remotion';
import {C, EN, JP, OUT, clamp, Monitor} from './theme';

// ナギの45秒解析 #3 シャンフロ用のモニター（Monitor.tsx の PANELS に登録）
// f＝セリフ開始からのフレーム。m.at＝セリフ内の秒（声の切れ目に合わせて episode.json で指定）

type P = {m: Monitor; f: number; dur: number; fps: number; bigAt?: number};
const IMG = 'n45_003/img';
export const CREDIT = '©硬梨菜・不二涼介・講談社／「シャングリラ・フロンティア」製作委員会・MBS ©Sammy';
const GOLD = '#ffd25a';

const at = (m: Monitor, i: number, fps: number, fb: number) => Math.round((m.at?.[i] ?? fb) * fps);
const pop = (a: number, fps: number) => {
  const s = spring({frame: a, fps, config: {damping: 12, stiffness: 240}});
  return {opacity: interpolate(a, [0, 3], [0, 1], clamp), scale: `${interpolate(s, [0, 1], [0.6, 1])}`};
};
const Head: React.FC<{f: number; children: React.ReactNode; top?: number}> = ({f, children, top = 30}) => (
  <div style={{position: 'absolute', top, left: 0, right: 0, textAlign: 'center', fontFamily: JP, fontWeight: 800, fontSize: 40, color: C.paper,
    opacity: interpolate(f, [0, 6], [0, 1], clamp)}}>{children}</div>
);
const Credit: React.FC = () => (
  <div style={{position: 'absolute', left: 0, right: 0, bottom: 10, textAlign: 'center', fontFamily: JP, fontWeight: 500, fontSize: 15,
    color: 'rgba(230,245,255,0.75)'}}>{CREDIT}</div>
);

// ───────── 神ゲー ⇔ クソゲー のメーター（導入とオチ）
const Meter: React.FC<{f: number; w: number; mode: 'wobble' | 'unsure'}> = ({f, w, mode}) => {
  const v = mode === 'wobble' ? Math.sin(f / 9) * 0.55 + Math.sin(f / 4.3) * 0.15 : Math.sin(f / 5) * 0.85;
  const R = w * 0.42;
  const ang = v * 70;
  return (
    <div style={{position: 'relative', width: w, height: R + 70}}>
      <svg width={w} height={R + 30} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <path d={`M ${w / 2 - R} ${R + 10} A ${R} ${R} 0 0 1 ${w / 2} ${10}`} stroke={GOLD} strokeWidth={22} fill="none" />
        <path d={`M ${w / 2} ${10} A ${R} ${R} 0 0 1 ${w / 2 + R} ${R + 10}`} stroke="#8a95a8" strokeWidth={22} fill="none" />
        <g transform={`rotate(${ang} ${w / 2} ${R + 10})`}>
          <line x1={w / 2} y1={R + 10} x2={w / 2} y2={36} stroke="#fff" strokeWidth={9} strokeLinecap="round" />
        </g>
        <circle cx={w / 2} cy={R + 10} r={16} fill="#fff" />
      </svg>
      <div style={{position: 'absolute', left: 0, top: R + 26, fontFamily: JP, fontWeight: 900, fontSize: 38, color: GOLD}}>神ゲー</div>
      <div style={{position: 'absolute', right: 0, top: R + 26, fontFamily: JP, fontWeight: 900, fontSize: 38, color: '#c3cad6'}}>クソゲー</div>
    </div>
  );
};

// ───────── machine：機械の写真＋機種名（0フレーム目から出す）。meter で神ゲー/クソゲーのメーター
const Machine: React.FC<P> = ({m, f, fps}) => {
  const a = m.cont ? 99 : f;
  const s = spring({frame: a, fps, config: {damping: 14, stiffness: 160}});
  const float = Math.sin(f / 22) * 4;
  return (
    <>
      <div style={{position: 'absolute', left: 46, top: 24, width: 330, height: 520, overflow: 'hidden', translate: `0 ${float}px`,
        opacity: m.cont ? 1 : interpolate(a, [0, 4], [0.4, 1], clamp), scale: `${interpolate(s, [0, 1], [1.08, 1])}`}}>
        {/* 上のアンテナ部分は切って本体だけ見せる */}
        <Img src={staticFile(`${IMG}/cab.png`)} style={{position: 'absolute', left: 0, top: -170, width: 330, filter: 'drop-shadow(0 0 14px rgba(95,212,255,0.5))'}} />
      </div>
      <div style={{position: 'absolute', left: 410, right: 30, top: 54}}>
        <div style={{display: 'inline-block', padding: '4px 16px', borderRadius: 6, background: C.orange, fontFamily: EN, fontWeight: 900, fontSize: 24,
          color: '#fff', letterSpacing: 4}}>NEW MACHINE</div>
        <div style={{marginTop: 14, fontFamily: JP, fontWeight: 900, fontSize: 60, lineHeight: 1.18, color: '#fff', WebkitTextStroke: `8px ${C.navy}`,
          paintOrder: 'stroke fill'}}>eシャングリラ・<br />フロンティア</div>
        <div style={{marginTop: 8, fontFamily: EN, fontWeight: 800, fontSize: 30, color: C.cyan, letterSpacing: 3}}>Sammy</div>
      </div>
      {m.meter && (
        <div style={{position: 'absolute', left: 430, top: 290, ...pop(f - 4, fps)}}>
          <Meter f={f} w={480} mode="wobble" />
        </div>
      )}
      <Credit />
    </>
  );
};

// ───────── specs：図柄揃い・RUSH突入・継続を、言った順に1行ずつ
const Specs: React.FC<P> = ({m, f, fps}) => {
  const rows = [
    {k: '図柄揃い確率', v: '約1/399', bar: 0},
    {k: 'RUSH突入率', v: '約54％', bar: 54},
    {k: 'RUSH継続率', v: '約75％', bar: 75},
  ];
  return (
    <>
      <Head f={f}>eシャングリラ・フロンティア　基本スペック</Head>
      {rows.map((r, i) => {
        const a = f - at(m, i, fps, i * 2);
        if (a < 0) return null;
        const fill = interpolate(a, [4, 22], [0, r.bar / 100], {...clamp, easing: OUT});
        const lit = a < 20;
        return (
          <div key={i} style={{position: 'absolute', left: 60, right: 60, top: 118 + i * 140, height: 118, borderRadius: 16,
            background: lit ? 'rgba(95,212,255,0.2)' : 'rgba(255,255,255,0.07)', border: `3px solid ${lit ? C.cyan : 'rgba(155,233,255,0.45)'}`,
            ...pop(a, fps), overflow: 'hidden'}}>
            {r.bar > 0 && <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${fill * 100}%`, background: 'rgba(42,108,255,0.35)'}} />}
            <div style={{position: 'absolute', left: 30, top: 0, bottom: 0, display: 'flex', alignItems: 'center', fontFamily: JP, fontWeight: 800, fontSize: 42,
              color: C.paper}}>{r.k}</div>
            <div style={{position: 'absolute', right: 30, top: 0, bottom: 0, display: 'flex', alignItems: 'center', fontFamily: JP, fontWeight: 900, fontSize: 84,
              color: i === 0 ? '#fff' : C.orange, letterSpacing: -2}}>{r.v}</div>
          </div>
        );
      })}
    </>
  );
};

// ───────── split：RUSH中の大当たり 1500発 ／ 4500発以上 が約半分ずつ。「4500発以上」で大きく
const Split: React.FC<P> = ({m, f, fps, bigAt}) => {
  const b = f - (bigAt ?? 1e9);
  const grow = interpolate(f, [4, 20], [0, 1], {...clamp, easing: OUT});
  const hot = b >= 0;
  const glow = hot ? 0.6 + 0.4 * Math.sin(b / 5) : 0;
  return (
    <>
      <Head f={f}>RUSH中の大当たり</Head>
      {hot && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 96, textAlign: 'center', ...pop(b, fps)}}>
          <div style={{fontFamily: JP, fontWeight: 900, fontSize: 96, lineHeight: 1.05, color: '#fff', WebkitTextStroke: `10px ${C.navy}`, paintOrder: 'stroke fill'}}>
            <span style={{color: C.orange}}>約50％</span>が
          </div>
          <div style={{fontFamily: JP, fontWeight: 900, fontSize: 150, lineHeight: 1.05, color: C.orange, letterSpacing: -4, WebkitTextStroke: '10px #fff',
            paintOrder: 'stroke fill', filter: 'drop-shadow(0 8px 0 rgba(0,0,0,0.3))'}}>4500発以上</div>
        </div>
      )}
      {!hot && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 150, textAlign: 'center', fontFamily: JP, fontWeight: 900, fontSize: 64, color: '#fff',
          opacity: interpolate(f, [6, 12], [0, 1], clamp)}}>出玉は2種類</div>
      )}
      <div style={{position: 'absolute', left: 60, right: 60, top: 420, height: 110, display: 'flex', gap: 8}}>
        <div style={{width: `${50 * grow}%`, borderRadius: '16px 0 0 16px', background: hot ? 'rgba(160,175,200,0.45)' : 'rgba(95,140,220,0.6)', display: 'flex',
          flexDirection: 'column', alignItems: 'center', justifyContent: 'center', overflow: 'hidden', whiteSpace: 'nowrap'}}>
          <div style={{fontFamily: JP, fontWeight: 900, fontSize: 52, color: '#fff', lineHeight: 1}}>1500発</div>
          <div style={{fontFamily: JP, fontWeight: 800, fontSize: 28, color: C.paper, marginTop: 6}}>約50％</div>
        </div>
        <div style={{width: `${50 * grow}%`, borderRadius: '0 16px 16px 0', background: C.orange, display: 'flex', flexDirection: 'column', alignItems: 'center',
          justifyContent: 'center', overflow: 'hidden', whiteSpace: 'nowrap', boxShadow: `0 0 ${30 * glow}px rgba(255,170,60,${glow})`,
          scale: hot ? `${interpolate(b, [0, 6], [1.12, 1.04], clamp)}` : '1'}}>
          <div style={{fontFamily: JP, fontWeight: 900, fontSize: 52, color: '#fff', lineHeight: 1}}>4500発以上</div>
          <div style={{fontFamily: JP, fontWeight: 800, fontSize: 28, color: '#fff', marginTop: 6}}>約50％</div>
        </div>
      </div>
    </>
  );
};

// ───────── bias：同じ4回の当たりでも、1500に偏るか4500に偏るかで大違い
const Bias: React.FC<P> = ({m, f, fps}) => {
  const row = (label: string, v: number, i: number) => {
    const t0 = 6 + i * 26;
    const n = Math.max(0, Math.min(4, Math.floor((f - t0) / 5) + 1));
    const total = n * v;
    return (
      <div style={{position: 'absolute', left: 50, right: 50, top: 120 + i * 210, height: 190}}>
        <div style={{position: 'absolute', left: 0, top: 0, fontFamily: JP, fontWeight: 900, fontSize: 38, color: i ? C.orange : C.paper,
          opacity: interpolate(f - t0, [-4, 2], [0, 1], clamp)}}>{label}</div>
        <div style={{position: 'absolute', left: 0, bottom: 0, height: 140, display: 'flex', alignItems: 'flex-end', gap: 10}}>
          {Array.from({length: 4}, (_, k) => {
            const a = f - t0 - k * 5;
            const h = v === 4500 ? 130 : 44;
            return (
              <div key={k} style={{width: 112, height: h, borderRadius: 10, background: i ? C.orange : 'rgba(150,170,205,0.7)', display: 'flex',
                alignItems: 'center', justifyContent: 'center', fontFamily: EN, fontWeight: 900, fontSize: 32, color: '#fff',
                opacity: a < 0 ? 0 : 1, scale: a < 0 ? '0' : `${interpolate(spring({frame: a, fps, config: {damping: 11}}), [0, 1], [0.4, 1])}`,
                transformOrigin: '50% 100%'}}>{v}</div>
            );
          })}
        </div>
        <div style={{position: 'absolute', right: 0, bottom: 10, textAlign: 'right', fontFamily: JP, fontWeight: 900, fontSize: i ? 92 : 64,
          color: i ? C.orange : '#fff', opacity: n > 0 ? 1 : 0}}>
          {total.toLocaleString()}<span style={{fontSize: 36}}>発</span>
        </div>
      </div>
    );
  };
  return (
    <>
      <Head f={f}>RUSH中に4回当たったら</Head>
      {row('1500発に偏ると', 1500, 0)}
      {row('4500発に偏ると', 4500, 1)}
    </>
  );
};

// ───────── boostIn：RUSH中の大当たりの約2％ → 超神ゲーBOOST
const BoostIn: React.FC<P> = ({m, f, fps}) => {
  const a2 = m.cont ? 999 : f - at(m, 0, fps, 2.0);
  const aB = m.cont ? 999 : f - at(m, 1, fps, 3.2);
  return (
    <>
      <Head f={f}>RUSH中の大当たり</Head>
      <div style={{position: 'absolute', left: 60, top: 104, display: 'grid', gridTemplateColumns: 'repeat(20, 34px)', gap: 6,
        opacity: aB >= 0 ? interpolate(aB, [0, 8], [1, 0.25], clamp) : 1}}>
        {Array.from({length: 100}, (_, i) => {
          const lit = i >= 98 && a2 >= 0;
          return <div key={i} style={{width: 34, height: 34, borderRadius: 6, background: lit ? GOLD : 'rgba(95,212,255,0.22)',
            boxShadow: lit ? `0 0 ${10 + 6 * Math.sin(a2 / 3)}px ${GOLD}` : undefined, scale: lit ? `${interpolate(a2, [0, 6], [1.8, 1], clamp)}` : '1'}} />;
        })}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 340, textAlign: 'center', fontFamily: JP, fontWeight: 900, fontSize: 70, color: GOLD,
        opacity: a2 >= 0 && aB < 0 ? 1 : 0}}>約2％</div>
      {aB >= 0 && (() => {
        const s = spring({frame: aB, fps, config: {damping: 10, stiffness: 260}});
        const shine = ((m.cont ? f * 6 : aB * 6) % 900) - 200;
        return (
          <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{position: 'absolute', inset: 0, background: '#fff', opacity: m.cont ? 0 : interpolate(aB, [0, 1, 6], [0, 0.6, 0], clamp)}} />
            <div style={{position: 'relative', scale: `${interpolate(s, [0, 1], [2.2, 1]) * (1 + Math.sin(f / 6) * 0.015)}`, textAlign: 'center', overflow: 'hidden',
              padding: '10px 30px'}}>
              <div style={{fontFamily: JP, fontWeight: 900, fontSize: 132, lineHeight: 1.0, color: GOLD, WebkitTextStroke: '10px #5a2a00', paintOrder: 'stroke fill',
                letterSpacing: -4, filter: 'drop-shadow(0 8px 0 rgba(0,0,0,0.35))'}}>超神ゲー</div>
              <div style={{fontFamily: EN, fontWeight: 900, fontStyle: 'italic', fontSize: 120, lineHeight: 1.0, color: '#fff', WebkitTextStroke: '10px #b8410a',
                paintOrder: 'stroke fill', letterSpacing: 6}}>BOOST</div>
              <div style={{position: 'absolute', top: 0, bottom: 0, left: shine, width: 80, rotate: '20deg',
                background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.55), transparent)', mixBlendMode: 'screen'}} />
            </div>
            <div style={{marginTop: 18, padding: '6px 26px', borderRadius: 999, background: 'rgba(255,210,90,0.18)', border: `3px solid ${GOLD}`,
              fontFamily: JP, fontWeight: 900, fontSize: 40, color: GOLD}}>RUSH中の当たりの約2％</div>
          </div>
        );
      })()}
    </>
  );
};

// ───────── boostStack：4500発が土台＋上乗せ（1500／3000／4500）＋さらに続くことも。振り分けは出さない（本編へ）
const BoostStack: React.FC<P> = ({m, f, fps}) => {
  const vals = [1500, 3000, 4500];
  const t = vals.map((_, i) => at(m, i + 1, fps, 2 + i));
  const tBase = at(m, 0, fps, 0.2);
  const tLoop = at(m, 4, fps, 6);
  const cur = t.reduce((acc, ti, i) => (f >= ti ? i : acc), -1);
  const aBase = f - tBase;
  // 言い終わったあと（間）は上乗せ窓がゆっくり3つを巡回して「どれかが乗る」を見せる
  const cycling = f >= tLoop + 30;
  const shown = cycling ? Math.floor((f - tLoop) / 14) % 3 : cur;
  const flashA = cur >= 0 ? f - t[cur] : -1;
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: 26, textAlign: 'center', fontFamily: JP, fontWeight: 900, fontSize: 46, color: GOLD}}>
        超神ゲーBOOST
      </div>
      {/* 土台：4500発 */}
      <div style={{position: 'absolute', left: 60, top: 110, width: 330, height: 330, borderRadius: 20, background: 'linear-gradient(180deg, #ff9d3a, #e5620c)',
        display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: '0 0 22px rgba(255,150,40,0.6)', ...pop(aBase, fps)}}>
        <div style={{fontFamily: JP, fontWeight: 800, fontSize: 32, color: '#fff'}}>まず</div>
        <div style={{fontFamily: EN, fontWeight: 900, fontSize: 112, color: '#fff', lineHeight: 1, letterSpacing: -3}}>4500</div>
        <div style={{fontFamily: JP, fontWeight: 900, fontSize: 44, color: '#fff'}}>発</div>
      </div>
      <div style={{position: 'absolute', left: 400, top: 230, width: 90, textAlign: 'center', fontFamily: EN, fontWeight: 900, fontSize: 96, color: '#fff',
        opacity: cur >= 0 ? 1 : 0}}>＋</div>
      {/* 上乗せの窓 */}
      <div style={{position: 'absolute', left: 500, top: 110, width: 412, height: 330, borderRadius: 20, border: `5px solid ${GOLD}`,
        background: 'rgba(40,20,0,0.35)', overflow: 'hidden', opacity: cur >= 0 ? 1 : 0.35,
        boxShadow: flashA >= 0 && flashA < 10 ? `0 0 40px ${GOLD}` : `0 0 14px rgba(255,210,90,0.45)`}}>
        <div style={{position: 'absolute', top: 18, left: 0, right: 0, textAlign: 'center', fontFamily: JP, fontWeight: 900, fontSize: 38, color: GOLD}}>上乗せ</div>
        {shown >= 0 && (
          <div key={shown} style={{position: 'absolute', top: 92, left: 0, right: 0, textAlign: 'center',
            translate: `0 ${cycling ? interpolate((f - tLoop) % 14, [0, 5], [-40, 0], clamp) : interpolate(flashA, [0, 6], [-60, 0], {...clamp, easing: OUT})}px`}}>
            <span style={{fontFamily: EN, fontWeight: 900, fontSize: 116, color: '#fff', letterSpacing: -4, whiteSpace: 'nowrap'}}>+{vals[shown]}</span>
            <span style={{fontFamily: JP, fontWeight: 900, fontSize: 40, color: '#fff'}}>発</span>
          </div>
        )}
        {cur < 0 && (
          <div style={{position: 'absolute', top: 110, left: 0, right: 0, textAlign: 'center', fontFamily: EN, fontWeight: 900, fontSize: 120, color: GOLD}}>?</div>
        )}
      </div>
      {/* 上乗せの候補（言った順に点く） */}
      <div style={{position: 'absolute', left: 500, width: 412, top: 456, display: 'flex', justifyContent: 'space-between'}}>
        {vals.map((v, i) => (
          <div key={v} style={{width: 128, padding: '8px 0', borderRadius: 12, textAlign: 'center', fontFamily: EN, fontWeight: 900, fontSize: 36,
            color: shown === i ? '#3a1d00' : '#fff', background: shown === i ? GOLD : 'rgba(255,255,255,0.1)', border: `3px solid ${f >= t[i] ? GOLD : 'rgba(255,255,255,0.25)'}`,
            ...(f >= t[i] ? pop(f - t[i], fps) : {opacity: 0.25})}}>+{v}</div>
        ))}
      </div>
      {/* さらに続くことも */}
      {f >= tLoop && (
        <div style={{position: 'absolute', left: 50, width: 440, top: 462, display: 'flex', alignItems: 'center', gap: 10, whiteSpace: 'nowrap', ...pop(f - tLoop, fps)}}>
          <svg width={64} height={64} viewBox="0 0 64 64" style={{rotate: `${(f - tLoop) * 6}deg`}}>
            <path d="M 52 32 A 20 20 0 1 1 40 13" stroke={GOLD} strokeWidth={8} fill="none" strokeLinecap="round" />
            <path d="M 34 4 L 46 13 L 34 22 Z" fill={GOLD} />
          </svg>
          <div style={{fontFamily: JP, fontWeight: 900, fontSize: 36, color: GOLD}}>上乗せが続くことも</div>
        </div>
      )}
    </>
  );
};

// ───────── ichigeki：出玉の振り方（安定 ⇔ 一撃）の針が一撃側へ
const Ichigeki: React.FC<P> = ({m, f, fps}) => {
  const p = interpolate(f, [6, 30], [0.5, 0.9], {...clamp, easing: OUT}) + (f > 30 ? Math.sin(f / 5) * 0.012 : 0);
  return (
    <>
      <Head f={f}>出玉の振り方</Head>
      <div style={{position: 'absolute', left: 90, right: 90, top: 250, height: 40, borderRadius: 20,
        background: `linear-gradient(90deg, rgba(95,212,255,0.5), ${C.orange})`}} />
      <div style={{position: 'absolute', left: `calc(90px + ${p} * (100% - 180px))`, top: 200, translate: '-50% 0', width: 0, height: 0,
        borderLeft: '30px solid transparent', borderRight: '30px solid transparent', borderTop: '48px solid #fff', filter: 'drop-shadow(0 4px 0 rgba(0,0,0,0.3))'}} />
      <div style={{position: 'absolute', left: 90, top: 310, fontFamily: JP, fontWeight: 900, fontSize: 48, color: C.cyan}}>安定</div>
      <div style={{position: 'absolute', right: 90, top: 300, fontFamily: JP, fontWeight: 900, fontSize: 72, color: C.orange,
        scale: `${f > 26 ? 1 + 0.05 * Math.max(0, Math.sin(f / 4)) : 1}`}}>一撃</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 430, display: 'flex', justifyContent: 'center', gap: 18}}>
        {['1500発', '4500発', '超神ゲーBOOST'].map((s, i) => (
          <div key={s} style={{padding: '10px 22px', borderRadius: 12, fontFamily: JP, fontWeight: 900, fontSize: 34, color: '#fff',
            background: i === 2 ? 'rgba(255,210,90,0.25)' : i === 1 ? 'rgba(255,138,31,0.35)' : 'rgba(150,170,205,0.3)',
            border: `3px solid ${i === 2 ? GOLD : i === 1 ? C.orange : 'rgba(200,215,240,0.6)'}`, ...pop(f - 8 - i * 5, fps)}}>{s}</div>
        ))}
      </div>
    </>
  );
};

// ───────── recap：出玉の仕組み（3つ並べるだけ・割合は出さない）
const Recap: React.FC<P> = ({m, f, fps}) => {
  const cards = [
    {t: '1500発', s: 'RUSH中の当たり', c: 'rgba(200,215,240,0.7)'},
    {t: '4500発', s: 'RUSH中の当たり', c: C.orange},
    {t: '4500発＋上乗せ', s: '超神ゲーBOOST', c: GOLD},
  ];
  return (
    <>
      <Head f={f}>出玉の仕組み</Head>
      {cards.map((k, i) => (
        <div key={i} style={{position: 'absolute', left: 80, right: 80, top: 116 + i * 140, height: 118, borderRadius: 16, border: `4px solid ${k.c}`,
          background: 'rgba(255,255,255,0.06)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 34px',
          ...pop(f - 4 - i * 7, fps)}}>
          <div style={{fontFamily: JP, fontWeight: 800, fontSize: 36, color: C.paper}}>{k.s}</div>
          <div style={{fontFamily: JP, fontWeight: 900, fontSize: 62, color: k.c}}>{k.t}</div>
        </div>
      ))}
    </>
  );
};

// ───────── judge：結局、神ゲー？ クソゲー？（針が決まらない）
const Judge: React.FC<P> = ({m, f, fps}) => (
  <>
    <Head f={f}>判定</Head>
    <div style={{position: 'absolute', left: 0, right: 0, top: 120, display: 'flex', justifyContent: 'center'}}>
      <Meter f={f} w={560} mode="unsure" />
    </div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 400, textAlign: 'center', fontFamily: EN, fontWeight: 900, fontSize: 120, lineHeight: 1, color: '#fff',
      ...pop(f - 10, fps)}}>?</div>
  </>
);

// ───────── thumb：本編のサムネ
const Thumb: React.FC<P> = ({m, f, fps}) => {
  const a = m.cont ? 99 : f;
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: 28, textAlign: 'center', fontFamily: JP, fontWeight: 900, fontSize: 40, color: '#fff'}}>
        <span style={{padding: '2px 16px', borderRadius: 6, background: C.orange, marginRight: 14}}>本編</span>詳しいスペックと分析
      </div>
      <div style={{position: 'absolute', left: 126, top: 100, width: 720, height: 405, borderRadius: 14, overflow: 'hidden', boxShadow: `0 0 0 5px #fff, 0 0 30px ${C.cyan}`,
        ...pop(a, fps), translate: `0 ${Math.sin(f / 20) * 4}px`}}>
        <Img src={staticFile(m.src ?? `${IMG}/thumb_center.jpg`)} style={{width: 720, height: 405}} />
      </div>
    </>
  );
};

export const SHANFRO_PANELS: Record<string, React.FC<P>> = {
  machine: Machine, specs: Specs, split: Split, bias: Bias, boostIn: BoostIn, boostStack: BoostStack, ichigeki: Ichigeki, recap: Recap, judge: Judge, thumb: Thumb,
};

// パネルの効果音（声ではない）
export const shanfroSounds = (m: Monitor, dur: number, fps = 30): {at: number; src: string; vol: number}[] => {
  const A = (i: number, fb: number) => Math.round((m.at?.[i] ?? fb) * fps);
  if (m.type === 'machine' && !m.cont) return [{at: 0, src: 'whoosh', vol: 0.3}];
  if (m.type === 'specs') return [0, 1, 2].map((i) => ({at: A(i, i * 2), src: 'pop', vol: 0.32}));
  if (m.type === 'split') return [{at: 4, src: 'pop', vol: 0.25}];
  if (m.type === 'bias') return [...[0, 1, 2, 3].map((k) => ({at: 6 + k * 5, src: 'pop', vol: 0.16})), ...[0, 1, 2, 3].map((k) => ({at: 32 + k * 5, src: 'thump', vol: 0.3}))];
  if (m.type === 'boostIn' && !m.cont) return [{at: A(0, 2), src: 'kira', vol: 0.35}, {at: A(1, 3.2), src: 'boom', vol: 0.4}];
  if (m.type === 'boostStack') return [{at: A(0, 0.2), src: 'thump', vol: 0.4}, ...[1, 2, 3].map((i) => ({at: A(i, 1 + i), src: 'res', vol: 0.32})), {at: A(4, 6), src: 'kira', vol: 0.35}];
  if (m.type === 'ichigeki') return [{at: 8, src: 'whoosh', vol: 0.25}];
  if (m.type === 'recap') return [0, 1, 2].map((i) => ({at: 4 + i * 7, src: 'pop', vol: 0.25}));
  if (m.type === 'thumb' && !m.cont) return [{at: 0, src: 'pop', vol: 0.3}];
  return [];
};
