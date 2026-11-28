// 新台解説：eシャングリラ・フロンティア のサムネイル（実機を中央に置く版）1280×720（2026-11-29）
// ユーザーが作った版（青背景・黄色グラデの「4500個」・振り分けの帯）の見た目に合わせ、実機を真ん中に大きく置く
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';

const JP = '"Noto Sans CJK JP", "Noto Sans JP", sans-serif';
const NAVY = '#0a1a3f';
const CYAN = '#3fd3ff';
const ORANGE = '#ff8a1f';
const YELLOW_GRAD = 'linear-gradient(180deg, #fff9a8 0%, #ffe23a 45%, #ffb300 100%)';

/** 縁取りの太字。grad を渡すとグラデの文字 */
const Big: React.FC<{text: string; size: number; color?: string; grad?: string; stroke?: number; style?: React.CSSProperties}> = ({
  text,
  size,
  color = '#fff',
  grad,
  stroke = 14,
  style,
}) => {
  const base: React.CSSProperties = {fontFamily: JP, fontWeight: 900, fontSize: size, lineHeight: 1, whiteSpace: 'nowrap', letterSpacing: -3, fontStyle: 'italic'};
  return (
    <div style={{position: 'absolute', transform: 'skewX(-8deg)', ...style}}>
      <div style={{...base, color: NAVY, WebkitTextStroke: `${stroke}px ${NAVY}`, filter: 'drop-shadow(0 7px 0 rgba(0,0,0,0.35))'}}>{text}</div>
      <div
        style={{
          ...base,
          position: 'absolute',
          left: 0,
          top: 0,
          ...(grad ? {backgroundImage: grad, WebkitBackgroundClip: 'text', color: 'transparent'} : {color}),
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** 「！」の集中線（黄色・オレンジの短い線） */
const Burst: React.FC<{x: number; y: number; flip?: boolean}> = ({x, y, flip}) => (
  <svg width={110} height={130} style={{position: 'absolute', left: x, top: y, transform: flip ? 'scaleX(-1)' : undefined}}>
    {[
      [10, 70, 60, 58],
      [20, 25, 64, 45],
      [52, 6, 74, 36],
    ].map(([x1, y1, x2, y2], i) => (
      <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={i === 1 ? ORANGE : '#ffd31a'} strokeWidth={13} strokeLinecap="round" />
    ))}
  </svg>
);

export const ShanfroThumbCenter: React.FC = () => (
  <AbsoluteFill style={{background: '#0b3a8f', overflow: 'hidden'}}>
    {/* 背景：研究所（青くして少しぼかす）＋中央の光 */}
    <Img
      src={staticFile('labui/shinkai_bg.png')}
      style={{position: 'absolute', inset: 0, width: 1280, height: 720, objectFit: 'cover', filter: 'blur(5px) brightness(0.7) saturate(1.2) hue-rotate(-8deg)'}}
    />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(10,60,170,0.55), rgba(8,40,120,0.7))'}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 34% 52% at 50% 52%, rgba(120,220,255,0.65), rgba(120,220,255,0) 70%)'}} />
    {/* 斜めのオレンジの帯（左上・右下） */}
    <div style={{position: 'absolute', left: 40, top: -60, width: 34, height: 300, background: ORANGE, rotate: '22deg'}} />
    <div style={{position: 'absolute', left: 92, top: -60, width: 34, height: 300, background: ORANGE, rotate: '22deg'}} />
    <div style={{position: 'absolute', right: 70, bottom: -80, width: 34, height: 300, background: ORANGE, rotate: '22deg', opacity: 0.9}} />

    {/* 中央：実機 */}
    <div
      style={{
        position: 'absolute',
        left: 640 - 160,
        top: 640,
        width: 320,
        height: 70,
        background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0.55), rgba(0,0,0,0) 70%)',
      }}
    />
    {/* アンテナは切って本体だけ大きく（本体＝元画像の 340〜1300 行） */}
    <div style={{position: 'absolute', left: 640 - (605 * 0.62) / 2, top: 92, width: 605 * 0.62, height: 960 * 0.62, overflow: 'hidden', filter: 'drop-shadow(0 0 26px rgba(120,220,255,0.75)) drop-shadow(0 20px 30px rgba(0,0,0,0.6))'}}>
      <Img src={staticFile('ep/shanfro2/img/cab.png')} style={{position: 'absolute', left: 0, top: -340 * 0.62, width: 605 * 0.62, height: 1300 * 0.62}} />
    </div>

    {/* 上：タイトル */}
    <Big text="シャングリラ・フロンティア" size={62} stroke={15} style={{left: 170, top: 14}} />
    <div
      style={{
        position: 'absolute',
        right: 18,
        top: 18,
        padding: '6px 16px 10px',
        background: '#fff',
        border: `6px solid #ffd31a`,
        boxShadow: `0 0 0 4px ${NAVY}`,
        fontFamily: JP,
        fontWeight: 900,
        fontSize: 40,
        color: NAVY,
        lineHeight: 1,
      }}
    >
      新台解説
    </div>

    {/* 左：RUSHの／半分が */}
    <div
      style={{
        position: 'absolute',
        left: 34,
        top: 176,
        padding: '10px 20px 14px',
        background: NAVY,
        border: `5px solid ${CYAN}`,
        transform: 'skewX(-8deg)',
      }}
    >
      <div style={{fontFamily: JP, fontWeight: 900, fontSize: 78, color: '#fff', lineHeight: 1, fontStyle: 'italic'}}>RUSHの</div>
    </div>
    <Big text="半分が" size={128} grad={YELLOW_GRAD} stroke={18} style={{left: 30, top: 300}} />

    {/* 右：4500／個 */}
    <Burst x={812} y={120} />
    <Big text="4500" size={158} grad={YELLOW_GRAD} stroke={18} style={{left: 842, top: 200}} />
    <Big text="個" size={150} grad={YELLOW_GRAD} stroke={20} style={{left: 930, top: 370}} />

    {/* 下：振り分けの帯 */}
    <div
      style={{
        position: 'absolute',
        left: 290,
        top: 588,
        width: 700,
        height: 112,
        display: 'flex',
        transform: 'skewX(-10deg)',
        border: `4px solid ${CYAN}`,
        boxShadow: '0 10px 24px rgba(0,0,0,0.45)',
      }}
    >
      <div style={{width: 190, background: NAVY, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: JP, fontWeight: 900, fontSize: 34, color: '#fff', lineHeight: 1.1, textAlign: 'center', transform: 'skewX(10deg)'}}>
          RUSHの
          <br />
          振り分け
        </div>
      </div>
      <div style={{flex: 1, background: 'linear-gradient(180deg, #ffb13b, #ff7a00)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: JP, fontWeight: 900, fontSize: 32, color: NAVY, lineHeight: 1, transform: 'skewX(10deg)'}}>4500個</div>
        <div style={{fontFamily: JP, fontWeight: 900, fontSize: 60, color: '#fff', lineHeight: 1, transform: 'skewX(10deg)', WebkitTextStroke: `2px ${NAVY}`}}>48%</div>
      </div>
      <div style={{flex: 1, background: 'linear-gradient(180deg, #c9d6ee, #8ea3c8)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{fontFamily: JP, fontWeight: 900, fontSize: 32, color: NAVY, lineHeight: 1, transform: 'skewX(10deg)'}}>1500個</div>
        <div style={{fontFamily: JP, fontWeight: 900, fontSize: 60, color: NAVY, lineHeight: 1, transform: 'skewX(10deg)'}}>50%</div>
      </div>
    </div>

    {/* 左下：ナギ／右下：バク */}
    <Img src={staticFile('kyu/nagi_smug.png')} style={{position: 'absolute', left: 30, bottom: -10, height: 290, filter: 'drop-shadow(0 8px 16px rgba(0,0,0,0.5))'}} />
    <Img src={staticFile('kyu/baku_excited.png')} style={{position: 'absolute', right: -16, bottom: -10, height: 260, filter: 'drop-shadow(0 8px 16px rgba(0,0,0,0.5))'}} />

    <div style={{position: 'absolute', left: 300, bottom: 2, fontFamily: JP, fontSize: 10, color: 'rgba(255,255,255,0.7)'}}>
      ©硬梨菜・不二涼介・講談社／「シャングリラ・フロンティア」製作委員会・MBS ©Sammy
    </div>
  </AbsoluteFill>
);
