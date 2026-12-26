/** A Sankey diagram that fills: each band travels to its target, and the target's bar
 * and total grow only as the flow reaches it. Layout by beUI (MIT, see LICENSES.txt);
 * drawing and choreography are Reel Kit's. Every value is a pure function of the frame.
 */
import React, {useId, useMemo} from 'react';
import {useVideoConfig} from 'remotion';
import {clamp, family, isJoined, mix, out, smooth, span, useFonts, useSeconds} from '../atlas/shared';
import {cleanSankey, layoutSankey, type PlacedLink, type SankeyLink, type SankeyNode} from './sankeyModel';

export type {SankeyLink, SankeyNode} from './sankeyModel';

export type SankeyFlowProps = {
  /** List nodes top to bottom within each column; that order is kept. */
  nodes: readonly SankeyNode[];
  /** Loops and non-positive values cannot be drawn and raise an error. */
  links: readonly SankeyLink[];
  /** Box in composition pixels. Defaults to the composition with a margin. */
  width?: number;
  height?: number;
  /** Seconds on the piece's clock when the sources start to grow. */
  at?: number;
  /** Seconds a band takes to cross one column. */
  travel?: number;
  /** Space kept at each side for the outer labels. */
  gutter?: number;
  nodeWidth?: number;
  nodePadding?: number;
  /** Label size; long outer labels shrink to fit the gutter. */
  fontSize?: number;
  colors?: readonly string[];
  ink?: string;
  /** Formats a value. Return the numerals the film's language uses. */
  format?: (value: number) => string;
  /** Flow direction. 'auto' runs right to left when the labels are Kurdish or Arabic. */
  direction?: 'auto' | 'ltr' | 'rtl';
  style?: React.CSSProperties;
};

const PALETTE = ['#635bff', '#ff715b', '#12a594', '#e5a000', '#d6409f', '#2f9be8', '#7a9a1f', '#9a6b4f'] as const;
const GROW = 0.6, STAGGER = 0.09, COUNT = 0.45;

let probe: CanvasRenderingContext2D | null = null;
const textWidth = (text: string, size: number, weight: number) => {
  probe ??= document.createElement('canvas').getContext('2d')!;
  probe.font = `${weight} ${size}px ${family(text)}`;
  return probe.measureText(text).width;
};

/** The band as a filled shape of constant vertical thickness. A thick stroke folds over
 * itself when a wide band climbs steeply between close columns, as in portrait frames. */
const ribbon = ({x0, x1, y0, y1, width}: PlacedLink) => {
  const m = (x0 + x1) / 2, h = Math.max(1, width) / 2;
  return `M${x0} ${y0 - h}C${m} ${y0 - h} ${m} ${y1 - h} ${x1} ${y1 - h}V${y1 + h}C${m} ${y1 + h} ${m} ${y0 + h} ${x0} ${y0 + h}Z`;
};

export const SankeyFlow: React.FC<SankeyFlowProps> = ({
  nodes, links, width, height, at = 0.2, travel = 1.1, gutter, nodeWidth = 22, nodePadding = 64, fontSize = 34,
  colors = PALETTE, ink = '#0a1024', format = (v) => Math.round(v).toLocaleString('en-US'), direction = 'auto', style,
}) => {
  const id = useId().replace(/:/g, '');
  const video = useVideoConfig();
  const t = useSeconds() - at;
  const ready = useFonts();
  const W = width ?? video.width * 0.9, H = height ?? video.height * 0.7;
  const side = gutter ?? Math.min(320, W * 0.22);
  const rtl = direction === 'rtl' || direction === 'auto' && nodes.some((n) => isJoined(n.label));

  const plan = useMemo(() => {
    const data = cleanSankey(nodes, links);
    const lost = [...data.dropped.invalid, ...data.dropped.cycle];
    // A chart that silently omits money or people is worse than no chart.
    if (lost.length) throw new Error('SankeyFlow cannot draw these links (unknown node, loop or non-positive value): '
      + lost.map((l) => `${l.source} -> ${l.target}`).join(', '));
    const inner = {width: W - side * 2, height: H - fontSize * 2};
    const layout = layoutSankey(data, {...inner, nodeWidth, nodePadding, colors});
    // A band leaves once its source has filled, so timing follows the data's own dependencies.
    const full = new Map<string, number>();
    const start = new Map<string, number>();
    for (const node of layout.nodes) {
      const incoming = layout.links.filter((l) => l.target === node).map((l) => start.get(l.id)! + travel);
      const row = layout.nodes.filter((n) => n.depth === node.depth).indexOf(node);
      full.set(node.id, incoming.length ? Math.max(...incoming) : row * STAGGER + GROW);
      layout.links.filter((l) => l.source === node).sort((a, b) => a.y0 - b.y0)
        .forEach((l, i) => start.set(l.id, full.get(node.id)! + i * STAGGER));
    }
    return {...layout, start};
  }, [nodes, links, W, H, side, fontSize, nodeWidth, nodePadding, colors, travel]);

  if (!ready) return null;

  const last = plan.columns - 1;
  const flip = (x: number) => rtl ? W - x : x;
  // The front leaves the source, crosses the gap and runs on through the target's bar in one move,
  // so the bar can only fill after contact. It keeps some speed at the end instead of creeping in.
  const front = (link: PlacedLink) => {
    const from = plan.start.get(link.id)!, x = span(t, from, from + travel);
    return mix(link.x0, link.x1 + nodeWidth, mix(x, smooth(x, 0, 1), 0.6));
  };
  // The total counts up once the front has touched the bar.
  const counted = (link: PlacedLink) => {
    const landed = plan.start.get(link.id)! + travel;
    return out(t, landed - 0.06, landed + COUNT);
  };
  const outerSize = Math.min(fontSize, ...plan.nodes.filter((n) => n.depth === 0 || n.depth === last)
    .map((n) => fontSize * (side - 20) / textWidth(n.label, fontSize, 560)));

  return <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{overflow: 'visible', ...style}}>
    <g transform={rtl ? `translate(${W} 0) scale(-1 1)` : undefined}>
      <g transform={`translate(${side} ${fontSize * 2})`}>
        {plan.links.map((link, i) => {
          const reach = Math.min(link.x1, front(link));
          if (reach <= link.x0) return null;
          const key = `${id}-${i}`, shape = ribbon(link);
          // A soft light keeps moving along the band in the direction of flow.
          const sheen = ((t - plan.start.get(link.id)!) / (travel * 2.4)) % 1 * 1.5 - 0.25;
          return <g key={link.id}>
            <defs>
              <clipPath id={`c${key}`}><rect x={link.x0} y={-H} width={reach - link.x0} height={H * 3} /></clipPath>
              <linearGradient id={`g${key}`} gradientUnits="userSpaceOnUse" x1={link.x0} x2={link.x1} y1={0} y2={0}>
                <stop offset={0} stopColor={link.source.color} /><stop offset={1} stopColor={link.target.color} />
              </linearGradient>
              <linearGradient id={`s${key}`} gradientUnits="userSpaceOnUse" x1={link.x0} x2={link.x1} y1={0} y2={0}>
                {[-0.2, 0, 0.2].map((d, j) => <stop key={d} offset={clamp(sheen + d)} stopColor="#fff"
                  stopOpacity={j === 1 ? 0.2 * smooth(sheen, -0.2, 0.05) * (1 - smooth(sheen, 0.95, 1.2)) : 0} />)}
              </linearGradient>
            </defs>
            <g clipPath={`url(#c${key})`}>
              <path d={shape} fill={`url(#g${key})`} fillOpacity={0.45} />
              <path d={shape} fill={`url(#s${key})`} />
            </g>
          </g>;
        })}
        {plan.nodes.map((node, n) => {
          const incoming = plan.links.filter((l) => l.target === node);
          if (!incoming.length) {
            const row = plan.nodes.filter((n) => n.depth === node.depth).indexOf(node);
            const h = (node.y1 - node.y0) * smooth(t, row * STAGGER, row * STAGGER + GROW);
            return <rect key={node.id} x={node.x0} y={(node.y0 + node.y1 - h) / 2} width={nodeWidth} height={h} rx={Math.min(6, h / 2)} fill={node.color} />;
          }
          const fed = incoming.reduce((sum, l) => sum + l.width, 0), own = node.y1 - node.y0 - fed;
          const lastIn = incoming.reduce((a, b) => plan.start.get(a.id)! > plan.start.get(b.id)! ? a : b);
          // The bar is made of the bands that feed it; each section fills as its band runs in.
          return <g key={node.id}>
            <clipPath id={`n${id}-${n}`}><rect x={node.x0} y={node.y0} width={nodeWidth} height={node.y1 - node.y0} rx={6} /></clipPath>
            <g clipPath={`url(#n${id}-${n})`}>
              {incoming.map((l) => {
                const w = front(l) - node.x0;
                return w > 0 && <rect key={l.id} x={node.x0} y={l.y1 - l.width / 2} width={w} height={l.width + 0.5} fill={node.color} />;
              })}
              {/* A node that sends out more than it receives: the rest of its bar fills with the last arrival. */}
              {own > 0.5 && front(lastIn) > node.x0 && <rect x={node.x0} y={node.y0 + fed} width={front(lastIn) - node.x0} height={own} fill={node.color} />}
            </g>
          </g>;
        })}
      </g>
    </g>
    {plan.nodes.map((node) => {
      const incoming = plan.links.filter((l) => l.target === node);
      const row = plan.nodes.filter((n) => n.depth === node.depth).indexOf(node);
      const share = incoming.length
        ? incoming.reduce((sum, l) => sum + l.value * counted(l), 0) / node.inValue
        : smooth(t, row * STAGGER, row * STAGGER + GROW);
      if (share <= 0) return null;
      const outer = node.depth === 0 || node.depth === last;
      const before = node.depth === 0;
      const x = flip(side + (outer ? (before ? node.x0 - 20 : node.x1 + 20) : (node.x0 + node.x1) / 2));
      const y = fontSize * 2 + (outer ? (node.y0 + node.y1) / 2 : node.y0 - 16);
      const value = format(node.value * share);
      const size = outer ? outerSize : fontSize * 0.86;
      const joined = isJoined(node.label);
      // SVG anchors follow the text direction, so a joined label swaps start and end to stay on its side.
      const toLeft = outer && before !== rtl;
      const label = (at: number, y0: number, left: boolean) => <text x={at} y={y0} fontSize={size} fontWeight={560} fontFamily={family(node.label)}
        direction={joined ? 'rtl' : 'ltr'} textAnchor={left !== joined ? 'end' : 'start'}>{node.label}</text>;
      const total = (at: number, y0: number, left: boolean, s: number) => <text x={at} y={y0} fontSize={s} fontWeight={700} fontFamily={family(value)}
        direction="ltr" textAnchor={left ? 'end' : 'start'} style={{fontVariantNumeric: 'tabular-nums'}}>{value}</text>;
      if (outer) return <g key={node.id} fill={ink} opacity={clamp(share * 4)}>
        {label(x, y - fontSize * 0.14, toLeft)}{total(x, y + fontSize * (joined ? 1.2 : 1.02), toLeft, fontSize)}
      </g>;
      // Label and total share a line, spaced for the final total so nothing shifts while it counts.
      const gap = size * 0.4, a = textWidth(node.label, size, 560), b = textWidth(format(node.value), size, 700);
      const from = x - (a + gap + b) / 2;
      return <g key={node.id} fill={ink} opacity={clamp(share * 4)}>
        {label(rtl ? from + b + gap : from, y, false)}{total(rtl ? from + b : from + a + gap, y, rtl, size)}
      </g>;
    })}
  </svg>;
};
