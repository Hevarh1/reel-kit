// Gallery-only compositions for Reel Kit's own pieces. build.py copies this into a temporary render project.
import React from 'react';
import {AbsoluteFill, Composition, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {
  BandWipe, CapsuleBurst, Checkout, FoilKnot, KineticWords, Odometer, PaperStubs, PriceRoll, RippleCheck, RippleHandoff,
  RiseWordmark, SeatSweep, SoldOutBurst, TicketDrop, TicketFan,
} from '../reel-kit/atlas';
import {SankeyFlow, ShaderOrb, type OrbCue} from '../reel-kit/signals';
import {ActiveScene, type ActiveSceneKind} from '../reel-kit/ActiveScene';
import {SceneFrame} from '../reel-kit/SceneFrame';
import {CinematicSequence} from '../reel-kit/CinematicSequence';
import {CinematicWorld} from '../reel-kit/CinematicWorld';
import {useMorphSurface} from '../reel-kit/MorphSurface';
import {ReelText} from '../reel-kit/ReelText';
import treatments from './treatments.json';

const FPS = 30;
const sans = "'Inter Variable', Inter, sans-serif";

const Card: React.FC<{text: string; background: string; color?: string}> = ({text, background, color = '#fff'}) => <AbsoluteFill
  style={{background, color, alignItems: 'center', justifyContent: 'center', font: `700 190px ${sans}`, letterSpacing: -8}}>{text}</AbsoluteFill>;
const before = <Card text="Before." background="#f7f7f5" color="#0a1024" />;
const after = <Card text="After." background="#100e37" />;

const TextMotion: React.FC<{motion: 'rise' | 'focus' | 'reveal' | 'scale'}> = ({motion}) => <AbsoluteFill
  style={{background: '#faf9f6', justifyContent: 'center', gap: 70, padding: 140}}>
  <ReelText text="Make ideas move" motion={motion} at={6} duration={24} size={150} weight={700} />
  <ReelText text="بیرۆکەکان بجووڵێنە" language="ckb" motion={motion} at={22} duration={24} size={140} weight={700} color="#315cce" />
</AbsoluteFill>;

const MorphDemo: React.FC = () => {
  const frame = useCurrentFrame();
  const t = (1 - Math.cos((frame / 90) * Math.PI)) / 2;
  const geometry = useMorphSurface((u, v) => {
    const a = u * Math.PI * 2, b = v * Math.PI;
    const ball = [Math.cos(a) * Math.sin(b), Math.cos(b), Math.sin(a) * Math.sin(b)];
    const ripple = 1 + 0.28 * Math.sin(a * 5 + frame * 0.08) * Math.sin(b * 4);
    const vase = [Math.cos(a) * (0.55 + 0.35 * Math.sin(b * 2.4)) * ripple, (0.5 - v) * 2.4, Math.sin(a) * (0.55 + 0.35 * Math.sin(b * 2.4)) * ripple];
    return [0, 1, 2].map(i => (ball[i] * (1 - t) + vase[i] * t) * 1.5) as [number, number, number];
  }, [frame], 96, 64);
  const {width, height} = useVideoConfig();
  return <AbsoluteFill style={{background: '#0b1220'}}>
    <ThreeCanvas width={width} height={height} camera={{position: [0, 0.6, 6], fov: 40}}>
      <ambientLight intensity={0.5} />
      <directionalLight position={[3, 4, 5]} intensity={2.4} />
      <directionalLight position={[-4, -1, 2]} intensity={1.6} color="#a995f4" />
      <mesh geometry={geometry} rotation={[0.25, frame * 0.025, 0]}>
        <meshStandardMaterial color="#a4ffe0" roughness={0.35} metalness={0.25} side={2} />
      </mesh>
    </ThreeCanvas>
  </AbsoluteFill>;
};

const Shot = (kind: ActiveSceneKind, title: string): React.FC => () => <AbsoluteFill>
  <ActiveScene kind={kind} />
  <AbsoluteFill style={{justifyContent: 'flex-end', padding: 110, color: '#f1f6f5', font: `700 130px ${sans}`, letterSpacing: -5}}>{title}</AbsoluteFill>
</AbsoluteFill>;
const SHOTS = [
  {id: 'one', start: 0, scene: Shot('assembly', 'Iris.')},
  {id: 'two', start: 45, scene: Shot('network', 'Face dive.'), enter: {kind: 'iris' as const}},
  {id: 'three', start: 105, scene: Shot('flow', 'Whip.'), enter: {kind: 'whip' as const}},
];

const Framed: React.FC = () => {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{background: '#10131d'}}>
    {(['assembly', 'network', 'flow'] as const).map((kind, i) => {
      const lift = spring({frame: frame - i * 8, fps: FPS, config: {damping: 16}});
      return <div key={kind} style={{position: 'absolute', left: 90 + i * 610, top: 200 + (1 - lift) * 500, width: 520, height: 680,
        borderRadius: 40, overflow: 'hidden', border: '3px solid #ffffff30'}}>
        <SceneFrame width={520} height={680} sceneWidth={1080} sceneHeight={1412} fit="cover"><ActiveScene kind={kind} /></SceneFrame>
      </div>;
    })}
  </AbsoluteFill>;
};

const ORB_CUES: OrbCue[] = [{at: 0, state: 'listening'}, {at: 1.5, state: 'thinking'}, {at: 3, state: 'searching'}, {at: 4.4, state: 'speaking'}];
const OrbDemo: React.FC = () => <AbsoluteFill style={{background: '#0a0711', alignItems: 'center', justifyContent: 'center'}}>
  <ShaderOrb cues={ORB_CUES} size={980} />
</AbsoluteFill>;

const FLOW_NODES = [{id: 'ads', label: 'Ads'}, {id: 'search', label: 'Search'}, {id: 'site', label: 'Site'}, {id: 'app', label: 'App'},
  {id: 'buy', label: 'Buy'}, {id: 'later', label: 'Later'}];
const FLOW_LINKS = [{source: 'ads', target: 'site', value: 34}, {source: 'ads', target: 'app', value: 18}, {source: 'search', target: 'site', value: 14},
  {source: 'search', target: 'app', value: 26}, {source: 'site', target: 'buy', value: 30}, {source: 'site', target: 'later', value: 18},
  {source: 'app', target: 'buy', value: 32}, {source: 'app', target: 'later', value: 12}];
const FlowDemo: React.FC = () => <AbsoluteFill style={{background: '#f7f7f5', alignItems: 'center', justifyContent: 'center'}}>
  <SankeyFlow nodes={FLOW_NODES} links={FLOW_LINKS} height={900} gutter={300} fontSize={76} nodeWidth={34} nodePadding={110} />
</AbsoluteFill>;

type Treatment = {key: string; name: string; palette: string[]};
const Poster: React.FC<{treatment: Treatment}> = ({treatment}) => {
  const frame = useCurrentFrame();
  const {key, name, palette} = treatment;
  const [background, ink, accent] = key === 'cinematic' ? [palette[0], palette[2], palette[1]] : palette;
  const enter = (delay: number) => spring({frame: frame - delay, fps: FPS, config: {damping: 14}});
  const orbit = frame / 30;
  const motif: Record<string, React.ReactNode> = {
    cinematic: <CinematicWorld accent={accent} background={background} />,
    editorial: <>{[0, 1, 2].map(i => <div key={i} style={{position: 'absolute', left: 140, right: 140, top: 190 + i * 320, height: 4,
      background: i === 1 ? accent : ink, transformOrigin: 'left', transform: `scaleX(${enter(i * 6)})`}} />)}</>,
    ink: <>{[0, 1].map(i => <div key={i} style={{position: 'absolute', width: 620, height: 620, borderRadius: '46% 54% 58% 42%',
      background: i ? accent : ink, mixBlendMode: 'multiply', left: 1000 + i * 210 + Math.sin(orbit + i) * 50, top: 150 + i * 240,
      transform: `scale(${enter(i * 9)}) rotate(${frame * (i ? -0.7 : 0.6)}deg)`}} />)}</>,
    product: <div style={{position: 'absolute', right: 130, top: 180, width: 660, height: 720, borderRadius: 44, background: '#fff',
      boxShadow: '0 50px 120px #17203422', transform: `translateY(${(1 - enter(5)) * 300}px)`}}>
      {[0, 1, 2, 3].map(i => <div key={i} style={{margin: '60px 55px 0', height: 92, borderRadius: 24, background: '#eef1f6', position: 'relative'}}>
        <div style={{position: 'absolute', inset: 0, borderRadius: 24, background: accent, width: `${enter(18 + i * 10) * (90 - i * 17)}%`}} />
      </div>)}
    </div>,
    playful: <>{[0, 1, 2, 3, 4].map(i => {
      const hop = Math.abs(Math.sin(orbit * 2.4 + i * 0.7));
      return <div key={i} style={{position: 'absolute', left: 900 + i * 180, top: 740 - hop * (220 + i * 60), width: 140, height: 140,
        borderRadius: i % 2 ? 36 : 999, background: i % 2 ? ink : accent, transform: `rotate(${i % 2 ? frame * 3 : 0}deg) scale(${1.1 - hop * 0.15}, ${0.9 + hop * 0.15})`}} />;
    })}</>,
    atmospheric: <>{[0, 1, 2].map(i => <div key={i} style={{position: 'absolute', width: 700 - i * 150, height: 700 - i * 150, borderRadius: 999,
      background: `radial-gradient(circle, ${accent}cc, transparent 68%)`, left: 850 + Math.sin(orbit * 0.5 + i * 2) * 250,
      top: 160 + Math.cos(orbit * 0.4 + i) * 180, filter: `blur(${18 + i * 14}px)`}} />)}</>,
    explainer: <div style={{position: 'absolute', right: 150, bottom: 190, display: 'flex', alignItems: 'flex-end', gap: 44, height: 640}}>
      {[0.3, 0.45, 0.62, 1].map((h, i) => <div key={i} style={{width: 130, height: 640 * h * enter(8 + i * 9), borderRadius: 18,
        background: i === 3 ? accent : ink}} />)}
    </div>,
  };
  return <AbsoluteFill style={{background, color: ink, overflow: 'hidden'}}>
    {motif[key]}
    <div style={{position: 'absolute', left: 140, top: 390, font: `700 170px ${sans}`, letterSpacing: -7,
      opacity: interpolate(frame, [8, 24], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), transform: `translateY(${(1 - enter(8)) * 60}px)`}}>{name}</div>
    <div style={{position: 'absolute', left: 148, top: 610, display: 'flex', gap: 22}}>
      {palette.map((color, i) => <div key={color} style={{width: 92, height: 92, borderRadius: 24, background: color, border: `3px solid ${ink}44`,
        transform: `scale(${enter(18 + i * 4)})`}} />)}
    </div>
  </AbsoluteFill>;
};

// Text-free moving backdrop used to preview footage looks, captions, beats and overlay themes.
const SampleFootage: React.FC = () => {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{background: 'linear-gradient(180deg,#7fb4d6 0%,#f3c9a0 52%,#e99a72 68%,#2f5f57 68.1%,#173b3a 100%)', overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 560 - frame * 0.6, top: 640 + frame * 0.4, width: 300, height: 300, borderRadius: 999, background: '#ffe2a8', boxShadow: '0 0 140px 60px #ffd59a88'}} />
    <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, transform: `scale(${1 + frame * 0.0006})`}}>
      <path d="M-60 1330 L250 930 L470 1190 L720 860 L1140 1330 Z" fill="#5b6f7a" />
      <path d="M-60 1420 L180 1180 L420 1360 L690 1120 L1140 1440 L1140 1920 L-60 1920 Z" fill="#2e4b4a" />
      {Array.from({length: 9}, (_, i) => <path key={i} d={`M${-200 + ((frame * (3 + i % 3) + i * 170) % 1500)} ${1470 + i * 46} h${90 + i * 12}`} stroke="#f6d3ad" strokeWidth={7} strokeLinecap="round" opacity={0.55} />)}
      <g transform={`translate(${540 + Math.sin(frame / 25) * 26} ${1320 + Math.sin(frame / 9) * 7})`}>
        <circle cy={-150} r={74} fill="#c98a6b" /><path d="M-110 120 Q-100 -60 0 -64 Q100 -60 110 120 Z" fill="#c4473d" />
        <path d="M-190 120 Q0 190 190 120 L140 180 H-140 Z" fill="#57341f" />
      </g>
    </svg>
  </AbsoluteFill>;
};

export const previews = () => {
  const make = (id: string, seconds: number, node: React.ReactNode, width = 1920, height = 1080) =>
    <Composition key={id} id={id} component={() => <>{node}</>} durationInFrames={Math.round(seconds * FPS)} fps={FPS} width={width} height={height} />;
  return <>
    {make('pv-KineticWords', 2.2, <KineticWords />)}
    {make('pv-PriceRoll', 2, <PriceRoll />)}
    {make('pv-Odometer', 2.8, <Odometer />)}
    {make('pv-RiseWordmark', 2, <RiseWordmark />)}
    {make('pv-BandWipe', 2.2, <BandWipe from={before} to={after} />)}
    {make('pv-RippleHandoff', 2.2, <RippleHandoff from={before} to={after} />)}
    {make('pv-CapsuleBurst', 2.2, <CapsuleBurst from={before} to={after} />)}
    {make('pv-Checkout', 3, <Checkout />)}
    {make('pv-RippleCheck', 2.4, <RippleCheck />)}
    {make('pv-SeatSweep', 3.4, <SeatSweep />)}
    {make('pv-SoldOutBurst', 2.6, <SoldOutBurst />)}
    {make('pv-FoilKnot', 2.5, <FoilKnot />)}
    {make('pv-TicketFan', 2.6, <TicketFan />)}
    {make('pv-PaperStubs', 2.4, <PaperStubs background="#f7f7f5" />)}
    {make('pv-TicketDrop', 12.5, <TicketDrop />)}
    {make('pv-ShaderOrb', 6, <OrbDemo />)}
    {make('pv-SankeyFlow', 5, <FlowDemo />)}
    {(['rise', 'focus', 'reveal', 'scale'] as const).map(m => make('pv-text-' + m, 2.6, <TextMotion motion={m} />))}
    {(['assembly', 'flow', 'terrain', 'network'] as const).map(kind => make('pv-active-' + kind, 3, <ActiveScene kind={kind} />))}
    {make('pv-SceneFrame', 3, <Framed />)}
    {make('pv-MorphSurface', 3, <MorphDemo />)}
    {make('pv-CinematicSequence', 5.5, <CinematicSequence shots={SHOTS} />)}
    {make('pv-CinematicWorld', 3, <CinematicWorld />)}
    {(treatments as Treatment[]).map(t => make('pv-style-' + t.key, 2.8, <Poster treatment={t} />))}
    {make('pv-sample', 4, <SampleFootage />, 1080, 1920)}
  </>;
};
