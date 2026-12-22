/** Kinetic type: spring-in letters, drawn underline, rolling price, odometer and rising wordmark.
 * Joined scripts (Kurdish/Arabic) move by whole word so the letter shaping stays intact.
 */
import React from 'react';
import {Canvas, PALETTE, clamp, family, fit, isJoined, measure, out, smooth, spring, type, underline} from './shared';

/** Draws one centred line whose letters (or words) spring in one after another. */
export const springLine = (
  c: CanvasRenderingContext2D, text: string, x: number, y: number, size: number, t: number, at: number,
  color: string, step = 0.048, weight = 650,
) => {
  const joined = isJoined(text);
  const parts = joined ? text.split(/(\s+)/) : [...text];
  c.save();
  c.font = `${weight} ${size}px ${family(text)}`;
  c.letterSpacing = joined ? '0px' : `${-0.075 * size}px`;
  c.direction = joined ? 'rtl' : 'ltr';
  c.textAlign = joined ? 'right' : 'left';
  c.fillStyle = color;
  const width = c.measureText(text).width;
  parts.forEach((part, i) => {
    const start = at + step * (joined ? i * 2.5 : i);
    const m = 1 - spring(t, start, start + 0.725);
    if (m > 0.998 || !part.trim()) return;
    const before = c.measureText(parts.slice(0, i).join('')).width;
    c.save();
    c.globalAlpha *= clamp(1 - m);
    c.translate((joined ? x + width / 2 - before : x - width / 2 + before) + size * 0.2 * m, y + size * 0.77 * m);
    c.rotate(m * 0.275);
    c.fillText(part, 0, 0);
    c.restore();
  });
  c.restore();
};

export const KineticWords: React.FC<{
  lines?: string[]; size?: number; color?: string; accent?: string; background?: string;
}> = ({lines = ['On', 'sale.'], size = 300, color = PALETTE.ink, accent = PALETTE.accent, background = PALETTE.paper}) => (
  <Canvas background={background} draw={(c, t) => {
    const s = Math.min(...lines.map((line) => fit(c, line, size, 1700)), 900 / lines.length);
    const top = 540 - (lines.length - 1) * s * 0.46 + s * 0.28;
    lines.forEach((line, i) => springLine(c, line, 960, top + i * s * 0.92, s, t, 0.15 + i * 0.16, color));
    const last = lines[lines.length - 1];
    const w = measure(c, last, s);
    c.save();
    c.translate(960 - w / 2, top + (lines.length - 1) * s * 0.92 + s * 0.2);
    c.scale(w / 540, 1);
    underline(c, t, 0.75, accent);
    c.restore();
  }} />
);

/** Digits that roll vertically from one value to the next, per place. */
export const drawRoll = (
  c: CanvasRenderingContext2D, from: string, to: string, x: number, y: number, size: number, t: number, at: number, color: string, weight = 600,
) => {
  const length = Math.max(from.length, to.length);
  const a = from.padStart(length), b = to.padStart(length);
  c.save();
  c.font = `${weight} ${size}px ${family('0')}`;
  const widths = [...b].map((ch, i) => Math.max(c.measureText(ch).width, c.measureText(a[i]).width));
  let cx = x - widths.reduce((s, w) => s + w, 0) / 2;
  c.beginPath(); c.rect(cx - size, y - size * 0.95, widths.reduce((s, w) => s + w, 0) + size * 2, size * 1.2); c.clip();
  [...b].forEach((ch, i) => {
    const q = a[i] === ch ? 0 : out(t, at + 0.024 * i, at + 0.36 + 0.024 * i);
    const mid = cx + widths[i] / 2;
    type(c, a[i], mid, y - size * 1.4 * q, size, {weight, color, tracking: 0});
    if (a[i] !== ch) type(c, ch, mid, y + size * 1.4 * (1 - q), size, {weight, color, tracking: 0});
    cx += widths[i];
  });
  c.restore();
};

export const PriceRoll: React.FC<{
  from?: number; to?: number; currency?: string; label?: string; color?: string; background?: string;
}> = ({from = 45, to = 90, currency = '£', label = 'Total', color = PALETTE.ink, background = PALETTE.paper}) => (
  <Canvas background={background} draw={(c, t) => {
    type(c, label, 960, 390, 70, {color, weight: 520});
    drawRoll(c, currency + from.toFixed(2), currency + to.toFixed(2), 960, 650, 220, t, 0.55, color, 650);
  }} />
);

export const Odometer: React.FC<{
  value?: number; label?: string; color?: string; background?: string; seconds?: number;
}> = ({value = 500, label = 'Tickets sold', color = '#ffffff', background = PALETTE.night, seconds = 2.2}) => (
  <Canvas background={background} draw={(c, t) => {
    const count = String(Math.floor(value * smooth(t, 0.2, 0.2 + seconds))).padStart(String(value).length, '0');
    type(c, count, 960, 600, 320, {color, weight: 600, tracking: 0});
    type(c, label, 960, 730, 64, {color: '#cbccff', weight: 480});
  }} />
);

export const RiseWordmark: React.FC<{text?: string; color?: string; background?: string; at?: number}> = ({
  text = 'Reel Kit', color = '#ffffff', background = PALETTE.accent, at = 0.2,
}) => (
  <Canvas background={background} draw={(c, t) => {
    const joined = isJoined(text);
    const parts = joined ? [text] : [...text];
    const size = fit(c, text, 280, 1500, 715);
    c.font = `715 ${size}px ${family(text)}`;
    c.letterSpacing = joined ? '0px' : `${-0.06 * size}px`;
    c.textAlign = 'left';
    c.direction = joined ? 'rtl' : 'ltr';
    c.fillStyle = color;
    const width = c.measureText(text).width;
    parts.forEach((part, i) => {
      const a = out(t, at + i * 0.069, at + i * 0.069 + 0.61);
      c.save();
      c.globalAlpha = a;
      const x = joined ? 960 + width / 2 : 960 - width / 2 + c.measureText(text.slice(0, i)).width;
      c.fillText(part, x, 540 + size * 0.34 + size * 0.42 * (1 - a));
      c.restore();
    });
  }} />
);
