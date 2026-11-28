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

const BARS = [
  {label: '1500個', pct: 50, color: '#7f93b8'},
  {label: '4500個', pct: 48, color: ORANGE},
  {label: '+BOOST', pct: 2, color: CYAN},
];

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

    {/* 振り分けの横棒（研究所UIのパネル） */}
    <div
      style={{
        position: 'absolute',
        left: 430,
        top: 428,
        width: 530,
        height: 272,
        background: 'rgba(8,24,54,0.92)',
        border: `3px solid ${CYAN}`,
        clipPath: 'polygon(18px 0, 100% 0, 100% calc(100% - 18px), calc(100% - 18px) 100%, 0 100%, 0 18px)',
        padding: '14px 22px',
        boxSizing: 'border-box',
      }}
    >
      <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 18, letterSpacing: 4, color: CYAN}}>RUSH中の当たり ▸ 振り分け</div>
      {BARS.map((b) => (
        <div key={b.label} style={{display: 'flex', alignItems: 'center', gap: 14, marginTop: 12}}>
          <div style={{width: 128, fontFamily: JP, fontWeight: 900, fontSize: 32, color: WHITE, textAlign: 'right', whiteSpace: 'nowrap'}}>{b.label}</div>
          <div style={{flex: 1, height: 34, background: 'rgba(142,163,196,0.18)', position: 'relative'}}>
            <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${Math.max(b.pct, 3) * 2}%`, background: b.color, boxShadow: b.color === ORANGE ? `0 0 16px ${ORANGE}` : 'none'}} />
          </div>
          <div style={{width: 84, fontFamily: JP, fontWeight: 900, fontSize: 38, color: b.color === '#7f93b8' ? WHITE : b.color}}>{b.pct}%</div>
        </div>
      ))}
    </div>

    {/* 右下：バク */}
    <Img src={staticFile('kyu/baku_excited.png')} style={{position: 'absolute', right: -24, bottom: -14, height: 330, filter: 'drop-shadow(0 10px 20px rgba(0,0,0,0.6))'}} />

    {/* コピーライト */}
    <div style={{position: 'absolute', left: 18, bottom: 6, fontFamily: JP, fontSize: 11, color: 'rgba(255,255,255,0.65)'}}>
      ©硬梨菜・不二涼介・講談社／「シャングリラ・フロンティア」製作委員会・MBS ©Sammy
    </div>
  </AbsoluteFill>
);
