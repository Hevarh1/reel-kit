/** Three.js pieces: iridescent foil knot, printed ticket fan and bending paper stubs.
 * Uses @remotion/three, so every pose is a pure function of the frame.
 */
import React, {useEffect, useMemo} from 'react';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import * as THREE from 'three';
import {PALETTE, TAU, box, circle, ease, family, isJoined, mix, out, seeded, spring, type, useFonts, useSeconds} from './shared';

const VERTEX = `varying vec2 tx;varying vec3 n,eye,p;
void main(){tx=uv;vec4 a=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*a;n=normalMatrix*normal;eye=-a.xyz;p=position;}`;

const FOIL = `varying vec3 n,eye,p;varying vec2 tx;uniform float t;
void main(){
  vec3 N=normalize(n),V=normalize(eye),R=reflect(-V,N);
  float a=R.x*.75+R.y*.72+.18*sin(t*2.1+R.z*3.)+.38*R.z;
  vec3 spectral=.56+.44*cos(vec3(0.,2.,4.1)+R.z*3.3+2.*R.y+t*.95+2.4*p.y/140.);
  vec3 col=mix(vec3(.10,.048,.29),vec3(.6,.62,1.),smoothstep(-1.,1.,a));
  col+=spectral*.53;
  col*=.55+.46*cos(7.*a+.9*sin(R.z*4.));
  col+=vec3(.95,1.,1.)*(smoothstep(.49,.55,a)-smoothstep(.62,.82,a));
  col+=vec3(.67,.85,1.)*smoothstep(.25,.01,abs(a+.63));
  col+=vec3(.97,.72,.91)*smoothstep(.15,.00,abs(a+.04));
  col+=vec3(.77,.98,1.)*pow(1.-max(0.,dot(N,V)),3.);
  col*=.67+.38*smoothstep(-75.,74.,p.z);
  gl_FragColor=vec4(col,1.);
}`;

const knotGeometry = () => {
  const geometry = new THREE.BufferGeometry(), points: number[] = [], uv: number[] = [], index: number[] = [], L = 864, B = 74;
  for (let i = 0; i <= L; i++) for (let j = 0; j <= B; j++) {
    const a = TAU * i / L, b = TAU * j / B, q = 3 * a + 0.54;
    const r = 125 + 17 * Math.cos(q) + (0.98 + 0.065 * Math.cos(72 * a)) * Math.cos(b) * 56;
    const z = 42 * Math.sin(q) + (0.98 + 0.085 * Math.cos(72 * a)) * Math.sin(b) * 64;
    points.push(r * Math.cos(a), r * Math.sin(a), z); uv.push(i / L, j / B);
    const m = i * (B + 1) + j;
    if (i < L && j < B) index.push(m, m + B + 1, m + 1, m + 1, m + B + 1, m + B + 2);
  }
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(points, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geometry.setIndex(index); geometry.computeVertexNormals();
  return geometry;
};

const useKnot = () => {
  const geometry = useMemo(knotGeometry, []);
  const material = useMemo(() => new THREE.ShaderMaterial({vertexShader: VERTEX, fragmentShader: FOIL, uniforms: {t: {value: 0}}}), []);
  useEffect(() => () => {geometry.dispose(); material.dispose();}, [geometry, material]);
  return {geometry, material};
};

/** A full-frame WebGL layer on the 1920x1080 grid (one unit per design pixel at z=0). */
const Stage: React.FC<{children: React.ReactNode; background?: string}> = ({children, background}) => {
  const {width, height} = useVideoConfig();
  const aspect = width / height;
  const designHeight = aspect >= 16 / 9 ? 1080 : 1920 / aspect;
  const z = designHeight / 2 / Math.tan(Math.PI / 15);
  return <AbsoluteFill style={{background}}>
    <ThreeCanvas width={width} height={height} linear flat camera={{fov: 24, position: [0, 0, z], near: 1, far: 20000}} gl={{antialias: true}}>
      {children}
    </ThreeCanvas>
  </AbsoluteFill>;
};

export const FoilKnot: React.FC<{background?: string; scale?: number}> = ({background = PALETTE.night, scale = 2.2}) => {
  const t = useSeconds();
  const {geometry, material} = useKnot();
  material.uniforms.t.value = t;
  return <Stage background={background}>
    <mesh geometry={geometry} material={material} scale={scale * (0.94 + 0.05 * Math.sin(t * 5.2))}
      rotation={[0.48 * Math.sin(t * 3.1) + 0.22, 0.35 + 0.47 * Math.cos(3.4 * t), -0.42 * t]} />
  </Stage>;
};

export type TicketFanProps = {
  title?: string; city?: string; date?: string; time?: string; admission?: string; price?: string;
  colors?: string[]; background?: string;
};

const ticketTexture = (props: Required<Omit<TicketFanProps, 'colors' | 'background'>>, color: string, light: boolean) => {
  const canvas = document.createElement('canvas'); canvas.width = 1536; canvas.height = 2304;
  const c = canvas.getContext('2d')!;
  c.scale(3, 3);
  const fg = light ? PALETTE.ink : '#ffffff';
  box(c, 0, 0, 512, 768, 24, '#fff');
  c.save(); c.clip();
  box(c, 0, 0, 512, 585, 0, color);
  for (let i = 0; i < 24; i++) {
    c.strokeStyle = light ? '#00000020' : '#ffffff32'; c.lineWidth = 0.75;
    c.beginPath(); c.ellipse(265, 325, 112 + 11 * i, 88 + i * 6, -0.4, 0, TAU); c.stroke();
  }
  const rtl = isJoined(props.title);
  c.font = `675 90px ${family(props.title)}`;
  const size = Math.min(90, 90 * 450 / Math.max(1, c.measureText(props.title).width));
  type(c, props.title, rtl ? 486 : 22, 104, size, {color: fg, weight: 675, align: rtl ? 'right' : 'left', tracking: -0.07});
  type(c, props.city.toUpperCase(), 29, 146, 20, {color: fg, weight: 570, align: 'left', tracking: 0.02});
  type(c, props.date.toUpperCase(), 479, 146, 20, {color: fg, weight: 570, align: 'right', tracking: 0.02});
  type(c, props.admission, 27, 556, 31, {color: fg, weight: 570, align: 'left'});
  type(c, props.time, 482, 556, 30, {color: fg, weight: 530, align: 'right'});
  c.setLineDash([6, 6]); c.beginPath(); c.moveTo(0, 586); c.lineTo(512, 586); c.strokeStyle = '#26232f'; c.lineWidth = 1.15; c.stroke();
  const random = seeded(17);
  for (let x = 31; x < 326;) {
    const d = 1.15 + Math.floor(random() * 5) * 1.29;
    c.fillStyle = PALETTE.ink; c.fillRect(x, 620, d, 82);
    x += d + 2 + random() * 4.2;
  }
  type(c, props.price, 482, 696, 62, {align: 'right', weight: 655});
  c.restore();
  c.globalCompositeOperation = 'destination-out';
  for (const i of [0, 512]) circle(c, i, 585, 19, '#000');
  const texture = new THREE.CanvasTexture(canvas); texture.anisotropy = 8; texture.colorSpace = THREE.NoColorSpace;
  return texture;
};

const CARD = `varying vec2 tx;uniform sampler2D im;uniform float tm;
void main(){
  vec4 a=texture2D(im,tx);if(a.a<.45)discard;
  float flare=exp(-pow(abs(tx.x+tx.y*.62-1.65+.74*sin(tm*3.45)),2.)*54.);
  gl_FragColor=vec4(a.rgb+flare*.115,1.);
}`;

const SHADOW = `varying vec3 p;void main(){
  vec2 q=abs(p.xy)-vec2(226.,354.);
  float d=length(max(q,0.))+min(max(q.x,q.y),0.)-30.;
  gl_FragColor=vec4(.031,.022,.16,.25*exp(-max(0.,d)*.035)+.15*exp(-max(0.,d)*.14));
}`;

/** A foil macro that pulls back into three fanned event tickets with a light flare. */
export const TicketFan: React.FC<TicketFanProps> = ({
  title = 'Afterhours', city = 'London', date = '24 Aug', time = '22:00', admission = 'General admission', price = '£45',
  colors = [PALETTE.accent, '#b6f247', '#ff7049'], background = PALETTE.paper,
}) => {
  const t = useSeconds();
  const ready = useFonts();
  const {geometry, material} = useKnot();
  const key = [title, city, date, time, admission, price, ...colors].join('|');
  const cards = useMemo(() => !ready ? null : colors.map((color, i) => new THREE.ShaderMaterial({
    vertexShader: VERTEX, fragmentShader: CARD,
    uniforms: {tm: {value: 0}, im: {value: ticketTexture({title, city, date, time, admission, price}, color, i === 1)}},
  })), [ready, key]);
  const shadow = useMemo(() => new THREE.ShaderMaterial({vertexShader: VERTEX, fragmentShader: SHADOW, transparent: true, depthWrite: false}), []);
  material.uniforms.t.value = t;
  const enter = ease(t, -0.15, 1.06), fan = spring(t, 0.54, 1.62);
  const x = 0, y = mix(-75, -10, enter), scale = mix(4.24, 0.98, enter);
  return <Stage background={background}>
    {cards?.map((card, j) => {
      card.uniforms.tm.value = t + j;
      const side = [0, 1, -1][j];
      return <group key={j} visible={!j || fan > 0.002}
        position={[x + side * 330 * fan, y - 34 * fan * (j ? 1 : 0), j ? -115 - 56 * j : 0]}
        scale={scale * (j ? 0.85 : 1)}
        rotation={[0.1 * Math.sin(t * 2.6), 0.14 * Math.sin(2.8 * t + 0.7), 0.48 * (1 - enter) + 0.06 * Math.sin(2.4 * t) - side * 0.3 * fan]}>
        <mesh material={card}><planeGeometry args={[512, 768]} /></mesh>
        <mesh material={shadow} position={[-3, -17, -2.1]}><planeGeometry args={[784, 1030]} /></mesh>
        <group scale={[1, 1, 0.21]} position={[0, 49, 34]}>
          <mesh geometry={geometry} material={material} scale={0.937 + 0.055 * Math.sin(t * 5.2)}
            rotation={[0.48 * Math.sin(t * 3.1 + j) + 0.22, 0.35 + 0.47 * Math.cos(3.4 * t), -0.42 * t + j * 0.91]} />
        </group>
      </group>;
    })}
  </Stage>;
};

const BEND_VERTEX = `varying vec2 tx;varying float bright;uniform float tm;
void main(){
  vec3 p=position;
  float angle=sin(tm)*1.14*p.x/160.;
  float phase=p.x/137.*2.6+tm;
  p.z+=42.*cos(phase)+angle*p.y*.42;
  p.y+=17.*sin(.6*phase)+cos(tm)*p.x*.05;
  bright=.89+.114*cos(phase-.8)+.087*sin(tm+uv.y*1.44);
  tx=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
}`;
const BEND_FRAGMENT = `uniform sampler2D map;varying vec2 tx;varying float bright;
void main(){vec4 col=texture2D(map,tx);if(col.a<.48)discard;
  gl_FragColor=vec4(col.rgb*bright+vec3(.12,.15,.21)*smoothstep(.97,1.082,bright),1.);}`;

const STUBS: [number, number, number, number, number][] = [
  [218, 115, -0.48, 1.17, 1], [775, 2, 0.19, 0.85, 0], [1374, 156, 0.4, 1.03, 3], [1850, 343, 0.78, 1.5, 0],
  [1699, 865, -0.34, 1.08, 1], [1194, 1074, -0.48, 0.92, 2], [596, 973, 0.5, 1.11, 0], [87, 754, 0.72, 1.27, 2],
  [-20, 400, -0.57, 0.73, 5], [1572, -88, -0.26, 0.92, 4], [351, 1108, -0.48, 0.84, 3],
];

const stubTexture = (word: string, color: string, fg: string) => {
  const canvas = document.createElement('canvas'); canvas.width = 960; canvas.height = 456;
  const c = canvas.getContext('2d')!;
  c.scale(3, 3);
  box(c, 0, 0, 320, 152, 12, color);
  c.globalCompositeOperation = 'destination-out';
  for (const x of [0, 320]) for (let j = 0; j < 13; j++) circle(c, x, j * 12 + 4, 3.9, '#000');
  for (const y of [0, 152]) circle(c, 230, y, 12, '#000');
  c.globalCompositeOperation = 'source-over';
  const words = word.split(/\s+/);
  words.slice(0, 2).forEach((w, i) => type(c, w, isJoined(w) ? 200 : 18, 74 + i * 50, 50, {color: fg, weight: 810, align: isJoined(w) ? 'right' : 'left'}));
  c.setLineDash([3, 3]); c.strokeStyle = fg; c.lineWidth = 0.9; c.beginPath(); c.moveTo(230, 11); c.lineTo(230, 141); c.stroke();
  const random = seeded(word.length + color.length * 7);
  c.fillStyle = fg;
  for (let j = 13; j < 140; j += 2 + random() * 3.4) c.fillRect(247, j, 49, 1 + random() * 2);
  const texture = new THREE.CanvasTexture(canvas); texture.anisotropy = 8; texture.colorSpace = THREE.NoColorSpace;
  return texture;
};

/** Bending paper stubs that fly in from the edges and drift around a clear centre. */
export const PaperStubs: React.FC<{word?: string; colors?: string[]; background?: string}> = ({
  word = 'ADMIT ONE', background,
  colors = [PALETTE.accent, PALETTE.lime, PALETTE.coral, '#71f0d5', PALETTE.ink, '#ffbcfa'],
}) => {
  const t = useSeconds();
  const ready = useFonts();
  const materials = useMemo(() => !ready ? null : STUBS.map(([, , , , index]) => new THREE.ShaderMaterial({
    side: THREE.DoubleSide, vertexShader: BEND_VERTEX, fragmentShader: BEND_FRAGMENT,
    uniforms: {map: {value: stubTexture(word, colors[index], index === 0 || index === 4 ? '#ffffff' : PALETTE.ink)}, tm: {value: 0}},
  })), [ready, word, colors.join()]);
  return <Stage background={background}>
    {materials?.map((material, i) => {
      const [x, y, a, k] = STUBS[i];
      const j = t - 0.045 * (i % 4), r = out(j, 0, 0.886);
      material.uniforms.tm.value = t * 3.97 + 1.14 * i;
      return <mesh key={i} visible={j > 0} material={material}
        rotation={[(1 - r) * 2.31 + 0.42 * Math.cos(i + j * 2.9), 0.48 * Math.sin(i * 1.2 + 3.1 * j) + (1 - r) * 3.64, a + (0.25 * Math.sin(3 * j + i) - 0.08 * j) + (1 - r) * i * 0.46]}
        position={[(x - 960) * r + 40 * Math.sin(i + j * 3) * j, (540 - y) * r + j * 40 - 30 * j * j, (1 - r) * 431]}
        scale={Math.max(0.0001, k * (0.9 + 0.08 * Math.cos(j + i)) * r)}>
        <planeGeometry args={[320, 152, 63, 12]} />
      </mesh>;
    })}
  </Stage>;
};
