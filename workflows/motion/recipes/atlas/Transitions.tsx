/** Full-frame handoffs between any two live scenes: colour-band wipe, ripple discs and capsule burst. */
import React from 'react';
import {AbsoluteFill, Sequence, useVideoConfig} from 'remotion';
import {PALETTE, ease, useSeconds} from './shared';

export type HandoffProps = {
  from: React.ReactNode; to: React.ReactNode; at?: number; colors?: string[];
};

/** `from` holds until `at` seconds; `to` keeps its own clock from that moment, through the cover and after it. */
const Layers: React.FC<HandoffProps & {cover: (t: number, width: number, height: number) => React.ReactNode; reveal: (t: number, width: number, height: number) => string}> = ({
  from, to, at = 0.6, cover, reveal,
}) => {
  const {fps, width, height} = useVideoConfig();
  const t = useSeconds() - at;
  return <AbsoluteFill>
    <AbsoluteFill>{from}</AbsoluteFill>
    <svg width={width} height={height} style={{position: 'absolute'}}>{t > 0 ? cover(t, width, height) : null}</svg>
    <Sequence from={Math.round(at * fps)}>
      <AbsoluteFill style={{clipPath: reveal(Math.max(0, t), width, height)}}>{to}</AbsoluteFill>
    </Sequence>
  </AbsoluteFill>;
};

const bandY = (t: number, lead: number, height: number, width: number) =>
  height + width * 0.29 - (height + width * 0.6) * ease(t, lead, lead + 0.95);
const below = (y: number, width: number, height: number) =>
  `polygon(0px ${y}px, ${width}px ${y - width * 0.29}px, ${width}px ${y + height * 2.3}px, 0px ${y + height * 2.3}px)`;

/** Four diagonal bands sweep up the frame and the next scene rides in behind the last one. */
export const BandWipe: React.FC<HandoffProps> = ({colors = [PALETTE.accent, '#a99aff', '#53e9d1', PALETTE.lime], ...props}) => <Layers
  {...props}
  cover={(t, width, height) => [3, 2, 1, 0].map((i) => {
    const y = bandY(t, 0.19 - i * 0.063, height, width);
    return <polygon key={i} fill={colors[i % colors.length]} points={`0,${y} ${width},${y - width * 0.29} ${width},${y + height * 2.3} 0,${y + height * 2.3}`} />;
  })}
  reveal={(t, width, height) => below(bandY(t, 0.34, height, width), width, height)}
/>;

/** Three discs grow from a point, then the next scene opens inside the final disc. */
export const RippleHandoff: React.FC<HandoffProps & {origin?: [number, number]}> = ({
  colors = ['#ddd9ff', '#968dff', PALETTE.accent], origin = [0.5, 0.5], ...props
}) => <Layers
  {...props}
  cover={(t, width, height) => colors.map((color, i) => <circle key={i} fill={color}
    cx={origin[0] * width} cy={origin[1] * height} r={Math.max(0, (1.2 - i * 0.08) * Math.hypot(width, height) * ease(t, i * 0.05, 0.6 + i * 0.04))} />)}
  reveal={(t, width, height) => `circle(${Math.hypot(width, height) * 1.05 * ease(t, 0.42, 1.05)}px at ${origin[0] * 100}% ${origin[1] * 100}%)`}
/>;

/** Nested capsules open from the centre; the next scene fills the innermost capsule. */
export const CapsuleBurst: React.FC<HandoffProps> = ({colors = [PALETTE.mint, PALETTE.lime, PALETTE.accent], ...props}) => <Layers
  {...props}
  cover={(t, width, height) => colors.map((color, i) => {
    const r = ease(t, i * 0.035, 0.55 + i * 0.05), w = width * 1.3 * r, h = height * 1.35 * r;
    return <rect key={i} fill={color} x={(width - w) / 2} y={(height - h) / 2} width={w} height={h} rx={h / 2}
      transform={`rotate(${-5 * (1 - r)} ${width / 2} ${height / 2})`} />;
  })}
  reveal={(t, width, height) => {
    const r = ease(t, 0.3, 0.95), x = width / 2 - width * 0.65 * r, y = height / 2 - height * 0.675 * r;
    return `inset(${y}px ${x}px round ${Math.max(0, height * 0.675 * r * (1 - ease(t, 0.75, 1)))}px)`;
  }}
/>;
