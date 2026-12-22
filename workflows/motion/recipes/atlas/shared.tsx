/** Shared timing and drawing helpers for the Atlas-derived motion pieces.
 * Every piece draws on a 1920x1080 design grid that is contained inside the composition.
 * Times are seconds on the piece's own clock, so wrap pieces in <Sequence> to schedule them.
 */
import React, {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {cancelRender, continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../kit/fonts';
import {loadReelFonts} from '../ReelText';

export const TAU = Math.PI * 2;
export const clamp = (x: number) => Math.min(1, Math.max(0, x));
export const span = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
export const smooth = (t: number, a: number, b: number) => {const v = span(t, a, b); return v * v * (3 - 2 * v);};
export const out = (t: number, a: number, b: number) => 1 - (1 - span(t, a, b)) ** 4;
export const ease = (t: number, a: number, b: number) => {const x = span(t, a, b); return x ** 2.65 / (x ** 2.65 + (1 - x) ** 2.65);};
export const spring = (t: number, a: number, b: number) => {const v = span(t, a, b); return 1 - (1 - v) ** 4 * Math.cos(6.7 * v);};
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;

export const seeded = (seed: number) => () => (seed = seed * 16807 % 2147483647) / 2147483647;

export const isJoined = (text: string) => /[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]/u.test(text);
export const family = (text: string) => isJoined(text) ? 'ReelVazirmatn, sans-serif' : "'Inter Variable', ReelInter, sans-serif";

export const PALETTE = {paper: '#f7f7f5', ink: '#0a1024', accent: '#635bff', lime: '#c2ff51', mint: '#6af2bb', coral: '#ff715b', night: '#100e37'};

export const useSeconds = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return frame / fps;
};

export const useGrid = () => {
  const {width, height} = useVideoConfig();
  const scale = Math.min(width / 1920, height / 1080);
  return {width, height, scale, x: (width - 1920 * scale) / 2, y: (height - 1080 * scale) / 2};
};

export const useFonts = () => {
  const [handle] = useState(() => delayRender('Load Atlas piece fonts'));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    Promise.all([loadReelFonts(), document.fonts.load("650 80px 'Inter Variable'")])
      .then(() => {setReady(true); continueRender(handle);})
      .catch((error) => cancelRender(error));
  }, [handle]);
  return ready;
};

export type Draw = (c: CanvasRenderingContext2D, t: number) => void;

export const Canvas: React.FC<{draw: Draw; background?: string; style?: React.CSSProperties}> = ({draw, background, style}) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const t = useSeconds();
  const grid = useGrid();
  const ready = useFonts();
  useLayoutEffect(() => {
    const c = ref.current?.getContext('2d');
    if (!c) return;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, grid.width, grid.height);
    if (background) {c.fillStyle = background; c.fillRect(0, 0, grid.width, grid.height);}
    c.setTransform(grid.scale, 0, 0, grid.scale, grid.x, grid.y);
    if (ready) draw(c, t);
  });
  return <canvas ref={ref} width={grid.width} height={grid.height} style={{position: 'absolute', inset: 0, ...style}} />;
};

export const type = (
  c: CanvasRenderingContext2D, text: string, x: number, y: number, size: number,
  {weight = 650, color = PALETTE.ink, align = 'center', tracking = -0.05}: {weight?: number; color?: string; align?: CanvasTextAlign; tracking?: number} = {},
) => {
  c.save();
  const joined = isJoined(text);
  c.direction = joined ? 'rtl' : 'ltr';
  c.fillStyle = color;
  c.textAlign = align;
  c.font = `${weight} ${size}px ${family(text)}`;
  c.letterSpacing = joined ? '0px' : `${tracking * size}px`;
  c.fillText(text, x, y);
  c.restore();
};

export const measure = (c: CanvasRenderingContext2D, text: string, size: number, weight = 650, tracking = -0.05) => {
  c.save();
  c.font = `${weight} ${size}px ${family(text)}`;
  c.letterSpacing = isJoined(text) ? '0px' : `${tracking * size}px`;
  const width = c.measureText(text).width;
  c.restore();
  return width;
};

export const fit = (c: CanvasRenderingContext2D, text: string, size: number, max: number, weight = 650) =>
  Math.min(size, size * max / Math.max(1, measure(c, text, size, weight)));

export const circle = (c: CanvasRenderingContext2D, x: number, y: number, r: number, color: string) => {
  c.fillStyle = color; c.beginPath(); c.arc(x, y, Math.max(0, r), 0, TAU); c.fill();
};

export const box = (c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number, color: string | CanvasGradient) => {
  c.fillStyle = color; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill();
};

export const tick = (c: CanvasRenderingContext2D, x: number, y: number, r: number, progress: number, color: string) => {
  const h = clamp(progress * 2.7), b = clamp((progress - 0.37) / 0.63);
  if (progress <= 0) return;
  c.save(); c.translate(x, y); c.scale(r, r);
  c.beginPath(); c.lineWidth = 0.196; c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = color;
  c.moveTo(-0.43, 0.018); c.lineTo(-0.43 + 0.294 * h, 0.018 + 0.304 * h);
  if (b > 0) c.lineTo(-0.136 + b * 0.61, 0.322 - 0.65 * b);
  c.stroke(); c.restore();
};

export const underline = (c: CanvasRenderingContext2D, t: number, at: number, color: string) => {
  const m = out(t, at, at + 0.62), n = out(t, at + 0.2, at + 0.82);
  if (m <= 0) return;
  c.save(); c.lineCap = 'round'; c.strokeStyle = color;
  c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(97, -14, 291, -18, 539, -4);
  c.lineWidth = 14; c.setLineDash([550 * m, 635]); c.stroke();
  c.beginPath(); c.moveTo(437, -2); c.quadraticCurveTo(224, 12, 153, 30);
  c.lineWidth = 8; c.setLineDash([310 * n, 355]); c.stroke();
  c.restore();
};
