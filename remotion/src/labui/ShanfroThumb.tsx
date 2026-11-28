// 新台解説：eシャングリラ・フロンティア のサムネイル 1280×720（2026-11-29）
// 左：実機の筐体／右：「RUSHの半分が 4500個」＋振り分けの横棒（研究所UI）／右下：バク
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';

const JP = '"Noto Sans CJK JP", "Noto Sans JP", sans-serif';
const MONO = '"JetBrains Mono", "DejaVu Sans Mono", monospace';
const NAVY = '#061127';
const CYAN = '#35D6FF';
const ORANGE = '#FF8A1F';
const WHITE = '#FFFFFF';

const Outline: React.FC<{text: React.ReactNode; size: number; color: string; stroke?: number; strokeColor?: string; style?: React.CSSProperties}> = ({
  text,
  size,
  color,
  stroke = 16,
  strokeColor = NAVY,
  style,
}) => {
  const base: React.CSSProperties = {fontFamily: JP, fontWeight: 900, fontSize: size, lineHeight: 1, whiteSpace: 'nowrap', letterSpacing: -2};
  return (
    <div style={{position: 'relative', ...style}}>
      <div style={{...base, color: strokeColor, WebkitTextStroke: `${stroke}px ${strokeColor}`, filter: 'drop-shadow(0 8px 0 rgba(0,0,0,0.4))'}}>{text}</div>
      <div style={{...base, color, position: 'absolute', left: 0, top: 0}}>{text}</div>
    </div>
  );
};

const SLICES = [
  {label: '1500個', pct: 50, color: '#5f7aa6', text: WHITE, glow: false},
  {label: '4500個', pct: 48, color: ORANGE, text: ORANGE, glow: true},
  {label: '4500個+BOOST', pct: 2, color: CYAN, text: CYAN, glow: true},
];

/** 円グラフ（中にも文字）：中心＝「RUSH中」、大きい2つの扇の中に個数と％ */
const Donut: React.FC = () => {
  const cx = 140;
  const cy = 156;
  const R = 116;
  const r = 50;
  let a0 = -90;
  const pt = (rad: number, deg: number) => [cx + rad * Math.cos((deg * Math.PI) / 180), cy + rad * Math.sin((deg * Math.PI) / 180)];
  return (
    <svg width={290} height={286} style={{position: 'absolute', left: 0, top: 0}}>
      {SLICES.map((sl) => {
        const a1 = a0 + (sl.pct / 100) * 360;
        const large = a1 - a0 > 180 ? 1 : 0;
        const [x0, y0] = pt(R, a0);
        const [x1, y1] = pt(R, a1);
        const [x2, y2] = pt(r, a1);
        const [x3, y3] = pt(r, a0);
        const d = `M${x0} ${y0} A${R} ${R} 0 ${large} 1 ${x1} ${y1} L${x2} ${y2} A${r} ${r} 0 ${large} 0 ${x3} ${y3} Z`;
        const mid = (a0 + a1) / 2;
        const [tx, ty] = pt((R + r) / 2, mid);
        const big = sl.pct >= 20;
        a0 = a1;
        return (
          <g key={sl.label}>
            <path d={d} fill={sl.color} stroke="#081836" strokeWidth={4} />
            {big && (
              <>
                <text x={tx} y={ty - 6} textAnchor="middle" style={{fontFamily: JP, fontWeight: 900, fontSize: 22, fill: sl.color === ORANGE ? NAVY : WHITE}}>
                  {sl.label}
                </text>
                <text x={tx} y={ty + 22} textAnchor="middle" style={{fontFamily: JP, fontWeight: 900, fontSize: 28, fill: sl.color === ORANGE ? NAVY : WHITE}}>
                  {sl.pct}%
                </text>
              </>
            )}
          </g>
        );
      })}
      <text x={cx} y={cy - 2} textAnchor="middle" style={{fontFamily: JP, fontWeight: 900, fontSize: 20, fill: CYAN}}>RUSH</text>
      <text x={cx} y={cy + 20} textAnchor="middle" style={{fontFamily: JP, fontWeight: 800, fontSize: 15, fill: WHITE}}>振り分け</text>
    </svg>
  );
};

export const ShanfroThumb: React.FC = () => (
  <AbsoluteFill style={{background: NAVY, overflow: 'hidden'}}>
    {/* 背景：新台解説の研究所（暗く・少しぼかす） */}
    <Img
      src={staticFile('labui/shinkai_bg.png')}
      style={{position: 'absolute', inset: 0, width: 1280, height: 720, objectFit: 'cover', filter: 'brightness(0.42) saturate(0.9) blur(2px)'}}
    />
    <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(6,17,39,0.2) 0%, rgba(6,17,39,0.75) 40%, rgba(6,17,39,0.6) 100%)'}} />
    {/* 方眼 */}
    <AbsoluteFill
      style={{
        opacity: 0.35,
        backgroundImage: 'linear-gradient(rgba(53,214,255,0.18) 1px, transparent 1px), linear-gradient(90deg, rgba(53,214,255,0.18) 1px, transparent 1px)',
        backgroundSize: '48px 48px',
      }}
    />
    {/* 斜めのオレンジの帯 */}
    <div style={{position: 'absolute', left: 300, top: -80, width: 70, height: 900, background: ORANGE, rotate: '14deg', opacity: 0.9}} />
    <div style={{position: 'absolute', left: 390, top: -80, width: 16, height: 900, background: CYAN, rotate: '14deg', opacity: 0.8}} />

    {/* 左：筐体＋足元の光 */}
    <div
      style={{
        position: 'absolute',
        left: -40,
        top: 470,
        width: 480,
        height: 300,
        background: 'radial-gradient(ellipse at 50% 50%, rgba(53,214,255,0.55), rgba(53,214,255,0) 65%)',
      }}
    />
    <Img
      src={staticFile('ep/shanfro2/img/cab.png')}
      style={{position: 'absolute', left: 30, top: 16, height: 700, filter: 'drop-shadow(0 18px 30px rgba(0,0,0,0.7))'}}
    />

    {/* 右上：新台解説ロゴ */}
    <Img src={staticFile('ep/shanfro/newmachine.png')} style={{position: 'absolute', right: 26, top: 14, width: 270}} />

    {/* 見出し */}
    <Outline text="RUSHの半分が" size={86} color={WHITE} style={{position: 'absolute', left: 420, top: 100}} />
    <Outline text="4500個" size={200} color={ORANGE} stroke={20} style={{position: 'absolute', left: 410, top: 196}} />

    {/* 振り分けの円グラフ（研究所UIのパネル） */}
    <div
      style={{
        position: 'absolute',
        left: 500,
        top: 420,
        width: 470,
        height: 286,
        background: 'rgba(8,24,54,0.92)',
        border: `3px solid ${CYAN}`,
        clipPath: 'polygon(18px 0, 100% 0, 100% calc(100% - 18px), calc(100% - 18px) 100%, 0 100%, 0 18px)',
        boxSizing: 'border-box',
      }}
    >
      <div style={{position: 'absolute', left: 20, top: 10, fontFamily: MONO, fontWeight: 700, fontSize: 17, letterSpacing: 3, color: CYAN}}>RUSH中の当たり ▸ 振り分け</div>
      <Donut />
      <div style={{position: 'absolute', left: 278, top: 66, display: 'flex', flexDirection: 'column', gap: 14}}>
        {SLICES.map((sl) => (
          <div key={sl.label} style={{display: 'flex', alignItems: 'center', gap: 10}}>
            <div style={{width: 18, height: 18, background: sl.color, boxShadow: sl.glow ? `0 0 10px ${sl.color}` : 'none'}} />
            <div style={{display: 'flex', flexDirection: 'column'}}>
              <span style={{fontFamily: JP, fontWeight: 900, fontSize: 26, color: WHITE, lineHeight: 1.05, whiteSpace: 'nowrap'}}>{sl.label}</span>
              <span style={{fontFamily: JP, fontWeight: 900, fontSize: 30, color: sl.text, lineHeight: 1.05}}>{sl.pct}%</span>
            </div>
          </div>
        ))}
      </div>
    </div>

    {/* 左下：ナギ */}
    <Img src={staticFile('kyu/nagi_smug.png')} style={{position: 'absolute', left: 262, bottom: -12, height: 300, filter: 'drop-shadow(0 10px 20px rgba(0,0,0,0.6))'}} />

    {/* 右下：バク */}
    <Img src={staticFile('kyu/baku_excited.png')} style={{position: 'absolute', right: -24, bottom: -14, height: 330, filter: 'drop-shadow(0 10px 20px rgba(0,0,0,0.6))'}} />

    {/* コピーライト */}
    <div style={{position: 'absolute', left: 18, bottom: 6, fontFamily: JP, fontSize: 11, color: 'rgba(255,255,255,0.65)'}}>
      ©硬梨菜・不二涼介・講談社／「シャングリラ・フロンティア」製作委員会・MBS ©Sammy
    </div>
  </AbsoluteFill>
);
