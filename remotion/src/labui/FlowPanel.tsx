// ゲームフローの図解（研究所UI）：通常時 → 図柄揃い → ログインチャレンジ → RUSH → 当たりの振り分け → 超神ゲーBOOST
// focus で光らせる区間を変える（hatsu＝初当たり、rush＝RUSH、boost＝BOOST）。他は暗く沈める
// 2026-11-29 ユーザー指示「ゲームフローの図解を入れて研究所っぽいUIね」
import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {C, JP, MONO, SNAP, Tag, clamp, ramp} from './tokens';
import {Frame} from './ImagePanels';

type Node = {id: string; x: number; y: number; w: number; h: number; title: string; sub?: string[]; group: string[]; accent?: boolean};
type Edge = {id: string; d: string; label?: string; lx?: number; ly?: number; group: string[]};

const NODES: Node[] = [
  {id: 'normal', x: 30, y: 80, w: 170, h: 80, title: '通常時', sub: ['図柄揃い 約1/399.9'], group: ['hatsu']},
  {id: 'zugara', x: 240, y: 80, w: 180, h: 80, title: '図柄揃い', sub: ['どれも1500個'], group: ['hatsu']},
  {id: 'login', x: 470, y: 80, w: 200, h: 80, title: 'ログイン', sub: ['チャレンジ'], group: ['hatsu']},
  {id: 'fail', x: 712, y: 80, w: 158, h: 80, title: '失敗', sub: ['通常時へ'], group: ['hatsu']},
  {id: 'energy', x: 30, y: 196, w: 170, h: 70, title: 'エナジーチャージ', sub: ['300個'], group: ['hatsu']},
  {id: 'rush', x: 240, y: 300, w: 270, h: 128, title: 'RUSH', sub: ['ST134回・1/98.5', '継続 約75%'], group: ['hatsu', 'rush'], accent: true},
  {id: 'end', x: 30, y: 332, w: 170, h: 66, title: 'RUSH終了', sub: ['通常時へ'], group: ['rush']},
  {id: 'h1500', x: 560, y: 290, w: 310, h: 50, title: '1500個', sub: ['約50%'], group: ['rush']},
  {id: 'h4500', x: 560, y: 350, w: 310, h: 50, title: '4500個', sub: ['約48%'], group: ['rush']},
  {id: 'hboost', x: 560, y: 410, w: 310, h: 50, title: '4500個＋BOOST', sub: ['約2%'], group: ['rush', 'boost'], accent: true},
  {
    id: 'boost',
    x: 240,
    y: 512,
    w: 630,
    h: 104,
    title: '超神ゲーBOOST（上乗せ）',
    sub: ['1500個 約50%／3000個 約34%／3000 or 4500個＋もう1回 約16%'],
    group: ['boost'],
    accent: true,
  },
];

const EDGES: Edge[] = [
  {id: 'e1', d: 'M200 120 L240 120', group: ['hatsu']},
  {id: 'e2', d: 'M420 120 L470 120', label: '7以外', lx: 445, ly: 108, group: ['hatsu']},
  {id: 'e3', d: 'M670 120 L712 120', label: '失敗', lx: 691, ly: 108, group: ['hatsu']},
  {id: 'e4', d: 'M330 160 L330 300', label: '7揃い', lx: 368, ly: 236, group: ['hatsu']},
  {id: 'e5', d: 'M570 160 L570 250 L460 250 L460 300', label: '成功', lx: 600, ly: 214, group: ['hatsu']},
  {id: 'e6', d: 'M200 231 L272 231 L272 300', label: '約1%', lx: 236, ly: 220, group: ['hatsu']},
  {id: 'e7', d: 'M240 365 L200 365', label: '終了', lx: 220, ly: 352, group: ['rush']},
  {id: 'e8', d: 'M510 330 L560 315', group: ['rush']},
  {id: 'e9', d: 'M510 364 L560 375', group: ['rush']},
  {id: 'e10', d: 'M510 398 L560 435', group: ['rush', 'boost']},
  {id: 'e11', d: 'M715 460 L715 512', group: ['boost']},
  {id: 'e12', d: 'M380 512 L380 428', label: 'RUSHへ', lx: 425, ly: 476, group: ['boost']},
];

export const FlowPanel: React.FC<{from: number; focus: string}> = ({from, focus}) => {
  const f = useCurrentFrame();
  const body = ramp(f, from + 14, from + 24);
  const on = (g: string[]) => g.includes(focus);
  return (
    <Frame from={from}>
      <div style={{position: 'absolute', left: 30, top: 22, right: 30, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', opacity: body}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 16}}>
          <Tag>GAME FLOW</Tag>
          <span style={{fontFamily: JP, fontWeight: 900, fontSize: 32, color: C.white}}>ゲームフロー</span>
        </div>
        <span style={{fontFamily: MONO, fontSize: 15, letterSpacing: 3, color: C.muted, fontWeight: 700}}>
          FOCUS ▸ {focus === 'hatsu' ? 'FIRST HIT' : focus === 'rush' ? 'RUSH' : 'BOOST'}
        </span>
      </div>
      {/* うっすら方眼 */}
      <div
        style={{
          position: 'absolute',
          inset: '70px 0 0 0',
          opacity: 0.35 * body,
          backgroundImage: 'linear-gradient(rgba(53,214,255,0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(53,214,255,0.12) 1px, transparent 1px)',
          backgroundSize: '30px 30px',
        }}
      />
      {/* 線（描かれたあと、光の粒が流れる） */}
      <svg width={900} height={660} style={{position: 'absolute', left: 0, top: 0}}>
        <defs>
          <marker id="arrC" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto">
            <path d="M0,0 L10,5 L0,10 z" fill={C.cyan} />
          </marker>
          <marker id="arrM" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto">
            <path d="M0,0 L10,5 L0,10 z" fill="#3b5a8c" />
          </marker>
        </defs>
        {EDGES.map((e, i) => {
          const lit = on(e.group);
          const draw = interpolate(f, [from + 22 + i * 2, from + 34 + i * 2], [0, 1], {...clamp, easing: SNAP});
          return (
            <g key={e.id} opacity={draw > 0 ? 1 : 0}>
              <path
                d={e.d}
                fill="none"
                stroke={lit ? C.cyan : '#3b5a8c'}
                strokeWidth={lit ? 3.5 : 2.5}
                pathLength={100}
                strokeDasharray={`${draw * 100} 100`}
                markerEnd={draw > 0.95 ? (lit ? 'url(#arrC)' : 'url(#arrM)') : undefined}
              />
              {lit && draw >= 1 && (
                <path d={e.d} fill="none" stroke={C.cyanSoft} strokeWidth={5} pathLength={100} strokeDasharray="3 22" strokeDashoffset={-((f - from) * 1.6) % 25} strokeLinecap="round" />
              )}
              {e.label && (
                <text
                  x={e.lx}
                  y={e.ly}
                  textAnchor="middle"
                  style={{fontFamily: JP, fontWeight: 800, fontSize: 20, fill: lit ? C.orange : '#5f7aa6', opacity: draw}}
                >
                  {e.label}
                </text>
              )}
            </g>
          );
        })}
      </svg>
      {/* 箱 */}
      {NODES.map((n, i) => {
        const lit = on(n.group);
        const o = ramp(f, from + 16 + i * 2, from + 26 + i * 2);
        const pulse = lit && n.accent ? 0.5 + 0.5 * Math.sin((f - from) / 9) : 0;
        const border = lit ? (n.accent ? C.orange : C.cyan) : '#2b4772';
        return (
          <div
            key={n.id}
            style={{
              position: 'absolute',
              left: n.x,
              top: n.y,
              width: n.w,
              height: n.h,
              opacity: o * (lit ? 1 : 0.38),
              scale: `${0.92 + 0.08 * o}`,
              background: lit ? 'rgba(9,30,66,0.95)' : 'rgba(9,24,52,0.85)',
              border: `2px solid ${border}`,
              boxShadow: lit ? `0 0 ${10 + 14 * pulse}px ${n.accent ? 'rgba(255,138,31,0.55)' : 'rgba(53,214,255,0.35)'}` : 'none',
              clipPath: 'polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px)',
              display: 'flex',
              flexDirection: n.h <= 50 ? 'row' : 'column',
              alignItems: 'center',
              justifyContent: n.h <= 50 ? 'space-between' : 'center',
              padding: n.h <= 50 ? '0 18px' : '0 8px',
              gap: n.h <= 50 ? 0 : 2,
            }}
          >
            <span
              style={{
                fontFamily: JP,
                fontWeight: 900,
                fontSize: n.id === 'rush' ? 40 : n.h <= 50 ? 26 : 24,
                color: lit ? (n.accent ? C.orange : C.white) : '#8ea3c4',
                whiteSpace: 'nowrap',
              }}
            >
              {n.title}
            </span>
            {n.sub?.map((s) => (
              <span
                key={s}
                style={{
                  fontFamily: JP,
                  fontWeight: 800,
                  fontSize: n.id === 'boost' ? 21 : n.h <= 50 ? 26 : 19,
                  color: lit ? C.cyanSoft : '#6f86ad',
                  whiteSpace: 'nowrap',
                }}
              >
                {s}
              </span>
            ))}
          </div>
        );
      })}
    </Frame>
  );
};
