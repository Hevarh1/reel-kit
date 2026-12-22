/** Product-story scenes: animated checkout, ripple-to-check-to-seat, seat sweep and sold-out burst. */
import React from 'react';
import {
  Canvas, PALETTE, TAU, box, circle, clamp, ease, fit, mix, out, seeded, smooth, span, spring, tick, type, underline,
} from './shared';
import {drawRoll, springLine} from './Type';

const pointer = (c: CanvasRenderingContext2D, x: number, y: number, z: number, a: number) => {
  c.save(); c.translate(x, y); c.rotate(a); c.scale(z, z);
  const p = new Path2D('M0 0 L7 98 Q8 103 13 99 L35 77 L57 119 L78 108 L54 66 L84 63 Q89 62 85 57 Z');
  c.shadowBlur = 21; c.shadowColor = '#1c171446'; c.shadowOffsetY = 9;
  c.strokeStyle = 'white'; c.lineWidth = 9; c.lineJoin = 'round'; c.stroke(p);
  c.shadowBlur = 0; c.fillStyle = '#090909'; c.fill(p); c.restore();
};

export type CheckoutProps = {
  brand?: string; title?: string; subtitle?: string; itemLabel?: string; totalLabel?: string; payLabel?: string;
  currency?: string; price?: number; accent?: string; background?: string;
};

/** Cursor adds a second item, the total and pay button roll, the button presses and becomes a circle. */
export const Checkout: React.FC<CheckoutProps> = ({
  brand = 'Northline', title = 'Afterhours', subtitle = 'London  ·  24 Aug', itemLabel = 'Tickets', totalLabel = 'Total',
  payLabel = 'Pay', currency = '£', price = 45, accent = PALETTE.accent, background = PALETTE.paper,
}) => {
  const money = (n: number) => currency + (n * price).toFixed(2);
  return <Canvas background={background} draw={(c, t) => {
    const open = spring(t, 0, 0.8);
    const zoom = 1 + 0.16 * ease(t, 0.55, 1.2) + 0.12 * ease(t, 1.45, 2.1);
    const add = smooth(t, 1.0, 1.13) - smooth(t, 1.13, 1.3);
    const paid = smooth(t, 1.95, 2.09) - smooth(t, 2.09, 2.28);
    const fly = ease(t, 2.1, 2.7);
    c.save(); c.translate(960, 540); c.scale(zoom, zoom); c.translate(-960, -540);
    c.save();
    c.globalAlpha = 1 - smooth(t, 2.3, 2.65);
    c.shadowColor = 'rgba(14,10,49,.14)'; c.shadowBlur = 90; c.shadowOffsetY = 36;
    const w = mix(380, 660, open);
    box(c, 960 - w / 2, 215, w, 650, 62, '#fff');
    c.shadowColor = 'transparent';
    c.globalAlpha *= smooth(t, 0.1, 0.45);
    type(c, brand, 690, 318, fit(c, brand, 56, 420, 750), {color: accent, weight: 750, align: 'left'});
    box(c, 1222, 292, 34, 28, 6, '#818998');
    type(c, title, 690, 415, fit(c, title, 74, 540), {align: 'left'});
    type(c, subtitle, 694, 466, 32, {color: '#677187', weight: 475, align: 'left'});
    c.strokeStyle = '#e5e8ef'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(694, 500); c.lineTo(1230, 500); c.stroke();
    type(c, itemLabel, 694, 562, 38, {weight: 530, align: 'left'});
    box(c, 970, 510, 262, 76, 38, '#f2f3f6');
    c.save(); c.translate(1186, 548); c.scale(1 - 0.18 * add, 1 - 0.18 * add);
    circle(c, 0, 0, 31, add > 0.2 ? PALETTE.ink : '#ffffff');
    c.strokeStyle = add > 0.2 ? '#fff' : PALETTE.ink; c.lineWidth = 4; c.lineCap = 'round';
    c.beginPath(); c.moveTo(-11, 0); c.lineTo(11, 0); c.moveTo(0, -11); c.lineTo(0, 11); c.stroke();
    c.restore();
    c.strokeStyle = '#676e80'; c.lineWidth = 4; c.beginPath(); c.moveTo(1002, 548); c.lineTo(1024, 548); c.stroke();
    drawRoll(c, '1', '2', 1092, 561, 38, t, 1.12, PALETTE.ink);
    type(c, totalLabel, 694, 640, 34, {weight: 540, align: 'left'});
    drawRoll(c, money(1), money(2), 1150, 640, 36, t, 1.12, PALETTE.ink, 625);
    const ring = out(t, 1.13, 1.58);
    if (ring > 0 && ring < 1) {
      c.save(); c.globalAlpha *= 1 - ring; c.strokeStyle = accent; c.lineWidth = 7; c.lineCap = 'round';
      for (let i = 0; i < 10; i++) {
        const a = i * Math.PI / 5, r = 39 * (0.75 + 0.84 * ring);
        c.beginPath(); c.moveTo(1186 + r * Math.cos(a), 548 + r * Math.sin(a));
        c.lineTo(1186 + (r + 18) * Math.cos(a), 548 + (r + 18) * Math.sin(a)); c.stroke();
      }
      c.restore();
    }
    c.restore();
    c.save();
    c.translate(960, mix(748, 540, fly));
    c.scale(1 - 0.086 * paid, 1 - 0.086 * paid);
    const bw = mix(544, 138, fly), bh = mix(116, 138, fly);
    c.globalAlpha = smooth(t, 0.25, 0.55);
    box(c, -bw / 2, -bh / 2, bw, bh, 26 + 43 * fly, accent);
    c.globalAlpha *= 1 - smooth(t, 2.1, 2.3);
    const pay = (n: number) => `${payLabel} ${money(n)}`;
    drawRoll(c, pay(1), pay(2), 0, 16, 46, t, 1.12, '#fff', 590);
    c.restore();
    const hover = out(t, 0.4, 1.0), move = ease(t, 1.22, 1.9), dis = 1 - smooth(t, 2.1, 2.3);
    if (hover > 0 && dis > 0) {
      c.save(); c.globalAlpha = dis;
      pointer(c, 1196 + 430 * (1 - hover) - 120 * move, 555 + 290 * (1 - hover) + 200 * move + 60 * Math.sin(Math.PI * move), (0.74 - 0.14 * (paid + add)) * dis, -0.05 - 0.15 * move);
      c.restore();
    }
    c.restore();
  }} />;
};

/** Pay button becomes expanding discs, then rings, a drawn check, and settles into a single seat. */
export const RippleCheck: React.FC<{accent?: string; check?: string; background?: string}> = ({
  accent = PALETTE.accent, check = PALETTE.lime, background = PALETTE.paper,
}) => <Canvas background={background} draw={(c, t) => {
  const radius = ease(t, 0.1, 0.75);
  for (let i = 0; i < 3; i++) circle(c, 960, 540, (1490 - i * 152) * ease(t, 0.15 + i * 0.03, 0.75 + i * 0.02), ['#ddd9ff', '#968dff', accent][i]);
  // Same colour as the top disc: keeps the button dot visible until the discs outgrow it.
  if (radius < 1) circle(c, 960, 540, 69, accent);
  for (let i = 0; i < 3; i++) {
    const v = span(t, 0.56 + i * 0.084, 1.5 + i * 0.085);
    if (v <= 0 || v >= 1) continue;
    c.save(); c.globalAlpha = 0.68 * (1 - v); c.strokeStyle = '#fff'; c.lineWidth = 3.2;
    c.beginPath(); c.arc(960, 540, 150 + out(v, 0, 1) * (346 + 68 * i), 0, TAU); c.stroke(); c.restore();
  }
  const stamp = spring(t, 0.52, 1.15), shrink = ease(t, 1.5, 2.15);
  const r = mix(115 * stamp, 17, shrink);
  circle(c, 960, 540, r, check);
  tick(c, 960, 540, r, out(t, 0.62, 1.03), PALETTE.ink);
}} />;

const makeSeats = () => {
  const random = seeded(2749);
  const seats: {x: number; y: number; row: number; phase: number}[] = [];
  for (let j = 0; j < 7; j++) {
    const count = [52, 58, 65, 71, 78, 85, 91][j];
    const rad = 214 + 43 * j + (j > 3 ? 24 : 0);
    const l = TAU * rad + 1112;
    for (let i = 0; i < count; i++) {
      const k = i / count * l;
      const [x, y] = k < 278 ? [k, -rad]
        : k < 278 + Math.PI * rad ? [278 + rad * Math.sin((k - 278) / rad), -rad * Math.cos((k - 278) / rad)]
          : k < 834 + Math.PI * rad ? [556 + Math.PI * rad - k, rad]
            : k < 834 + TAU * rad ? [-278 - rad * Math.sin((k - 834) / rad - Math.PI), rad * Math.cos((k - 834) / rad - Math.PI)]
              : [k - l, -rad];
      const angle = Math.abs(Math.atan2(x, -y));
      seats.push({x, y, row: j, phase: angle + 0.117 * j + 0.043 * random() + 0.14 * Math.sin(angle * 3 + j * 0.32)});
    }
  }
  return seats.sort((a, b) => a.phase - b.phase);
};
const SEATS = makeSeats();

/** A check dot becomes the first of 500 seats, which fill in a colour sweep while the counter climbs. */
export const SeatSweep: React.FC<{
  label?: string; total?: number; colors?: string[]; background?: string; zoomIn?: boolean; accent?: string; check?: string;
}> = ({
  label = 'Tickets sold', total = 500, zoomIn = true, background = PALETTE.night, accent = PALETTE.accent, check = PALETTE.lime,
  colors = ['#c7fb59', '#baf96a', '#a2ff92', '#7affbc', '#6df9cf', '#50efce', '#4ae4d0'],
}) => <Canvas background={background} draw={(c, t) => {
  const zoom = zoomIn ? ease(t, 0.05, 1.45) : 1, turn = 1 - zoom;
  const fill = smooth(t, 0.55, 2.9) * 0.73 + ease(t, 0.8, 2.7) * 0.27;
  const count = fill * SEATS.length;
  const rest = 1 - 0.127 * zoom - 0.026 * smooth(t, 2.0, 3.0);
  const k = (1 + turn ** 2.37 * 6) * rest;
  const intro = zoomIn ? 1 - smooth(t, 0.1, 0.8) : 0;
  if (intro > 0) {
    c.save(); c.globalAlpha = intro; c.fillStyle = accent; c.fillRect(0, 0, 1920, 1080); c.restore();
  }
  c.save();
  c.translate(960, 540);
  c.rotate(-1.4 * turn * zoom);
  c.scale(k, k);
  // Seat 0 sits at (0, -214); start the camera on it.
  c.translate(0, 214 * (1 - zoom ** 1.7));
  const visible = zoomIn ? smooth(t, 0.15, 0.7) : 1;
  SEATS.forEach((seat, a) => {
    const on = count - a, gain = clamp(on * 0.7);
    const r = 15.1 * (1 + 0.46 * Math.exp(-Math.abs(on - 2) * 0.093) * Math.sin(Math.PI * gain / 2));
    const tint = gain > 0.28 ? colors[seat.row % colors.length] : '#6257d1';
    if (a === 0 && zoom < 1) {
      const radius = mix(115 / k, r, zoom);
      circle(c, seat.x, seat.y, radius, check);
      c.save(); c.globalAlpha = 1 - smooth(t, 0.35, 0.8); tick(c, seat.x, seat.y, radius, 1, PALETTE.ink); c.restore();
      return;
    }
    if (gain > 0.02 && on < 8) {c.save(); c.globalAlpha = 0.3; circle(c, seat.x, seat.y, r * 2.2, colors[seat.row % colors.length]); c.restore();}
    if (visible > 0.01) circle(c, seat.x, seat.y, r * visible, tint);
  });
  c.translate(0, -214 * (1 - zoom ** 1.7));
  c.globalAlpha = smooth(t, 0.7, 1.2);
  type(c, String(Math.floor(fill * total)), 0, 45, 196, {color: '#fff', weight: 600, tracking: 0});
  type(c, label, 0, 125, 43, {color: '#cbccff', weight: 480});
  c.restore();
}} />;

/** Capsule shapes open into a headline with a confetti burst. Pair with PaperStubs for the full sellout. */
export const SoldOutBurst: React.FC<{
  headline?: string; colors?: string[]; accent?: string; background?: string;
}> = ({
  headline = 'Sold out.', accent = PALETTE.accent, background = PALETTE.paper,
  colors = [PALETTE.accent, PALETTE.lime, PALETTE.coral, '#71f0d5', PALETTE.ink, '#ffbcfa'],
}) => {
  const random = seeded(91);
  const bits = Array.from({length: 177}, (_, j) => {
    const a = j * 2.399;
    return [Math.cos(a) * (566 + random() * 813), Math.sin(a) * (383 + random() * 567), 8 + random() * 23, 4.6 + random() * 7, random(), random()];
  });
  return <Canvas background={PALETTE.night} draw={(c, t) => {
    c.save(); c.translate(960, 540); c.rotate(-0.086 * (1 - ease(t, 0, 0.5)));
    for (const j of [2, 1, 0]) {
      const r = ease(t, 0.008 - 0.014 * j, 0.56 - 0.036 * j);
      if (r > 0.001) box(c, -1221 * r, -731 * r, 2442 * r, 1462 * r, 730 * r, [background, PALETTE.lime, PALETTE.mint][j]);
    }
    c.restore();
    if (t < 0.2) return;
    const d = t - 0.2, push = 1 - out(t, 0.28, 1.09);
    const b = 1 + 0.345 * push + 0.06 * Math.sin(Math.PI * smooth(t, 0.5, 1.0));
    bits.forEach(([x, y, size, speed, z, dir], i) => {
      const r = out(d, z * 0.212, z * 0.212 + 0.74), travel = 1 + 0.16 * d * dir;
      if (!r) return;
      const X = 960 + x * r * travel + Math.sin(d * 3 + z * 10) * d * 58, Y = 540 + y * r * travel - 215 * d + 137 * d * d;
      if (Math.abs(X - 960) < 620 && Math.abs(Y - 540) < 190 && d > 0.58) return;
      const col = colors[i % colors.length];
      c.save(); c.translate(X, Y); c.rotate(d * speed + i); c.scale(r, r * Math.cos(d * speed + z * 6));
      if (i % 6 === 0) circle(c, 0, 0, size * 0.44, col);
      else box(c, -size * 0.5, -size * 0.21, size, size * 0.42, 1, col);
      c.restore();
    });
    c.save(); c.translate(960, 540); c.scale(b, b); c.rotate(-0.026 * push);
    const s = fit(c, headline, 268, 1500, 672);
    springLine(c, headline, 0, s * 0.34, s, t, 0.24, PALETTE.ink, 0.034, 672);
    c.translate(-270, s * 0.6);
    underline(c, t, 0.68, accent);
    c.restore();
  }} />;
};
