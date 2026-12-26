/** A glowing assistant orb whose state and voice level follow the film's clock.
 * Shader and state motion adapted from OrbUI's Orb Nebula (MIT, see LICENSES.txt).
 * Upstream integrates on browser time. Here every frame replays the same fixed steps
 * from zero, so frames can be rendered in any order and at any frame rate.
 */
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import {cancelRender, useCurrentFrame, useVideoConfig} from 'remotion';
import {NEBULA_FRAGMENT} from './nebulaShader';

export type OrbState = 'idle' | 'listening' | 'thinking' | 'searching' | 'creating' | 'speaking';
/** Seconds on the orb's own clock. */
export type OrbCue = {at: number; state: OrbState};
/** A deep base, then the three bright hues the orb runs through. Hex colours. */
export type OrbColors = readonly [string, string, string, string];

export type ShaderOrbProps = {
  /** State changes in time order. They blend, never cut. */
  cues?: readonly OrbCue[];
  /** Voice level 0-1. Pass a pure function of seconds to follow a recording; omit to simulate speech. */
  level?: number | ((seconds: number) => number);
  /** Diameter of the square canvas in composition pixels. The ball fills 90% of it. */
  size?: number;
  colors?: OrbColors;
  /** Speed of the ambient motion; 1 is real time. */
  tempo?: number;
  style?: React.CSSProperties;
};

export const ORB_COLORS: {dark: OrbColors; light: OrbColors} = {
  dark: ['#12051f', '#b44dff', '#ff5fa2', '#5f7bff'],
  light: ['#1c0a30', '#8f2ee0', '#e03a80', '#3a55e0'],
};

const STATES: readonly OrbState[] = ['idle', 'listening', 'thinking', 'searching', 'creating', 'speaking'];
const SPEED: Record<OrbState, number> = {idle: 0.5, listening: 0.7, thinking: 1.15, searching: 1.4, creating: 0.8, speaking: 1};
const BUILD_CYCLE = 4.2;
const STEP = 1 / 240;
// Upstream's voice spring: 0.2 s visual duration, bounce 0.1.
const OMEGA = 2 * Math.PI / (0.2 * 1.2);
const DAMPING = 2 * 0.9 * OMEGA;

const stateAt = (cues: readonly OrbCue[], t: number): OrbState => {
  let state: OrbState = cues[0]?.state ?? 'idle';
  for (const cue of cues) if (cue.at <= t + 1e-9) state = cue.state;
  return state;
};

/** Every shader input at `seconds`, as a pure function of the props. */
export const orbUniforms = (seconds: number, cues: readonly OrbCue[], level: ShaderOrbProps['level'], tempo: number) => {
  const first = stateAt(cues, 0);
  const w = Object.fromEntries(STATES.map((s) => [s, Number(s === first)])) as Record<OrbState, number>;
  let clock = 0, time = 6.1, wave = 0.4, speed = SPEED[first], build = 0, spin = 0, lvl = 0, velocity = 0;
  const steps = Math.max(0, Math.round(seconds / STEP));
  const dt = STEP * tempo, ease = 1 - Math.exp(-dt * 2.5);
  for (let i = 0; i < steps; i++) {
    const now = i * STEP, state = stateAt(cues, now);
    clock += dt;
    speed += (SPEED[state] - speed) * ease;
    // Creating starts its build from nothing when it comes in from another state.
    if (state === 'creating' && w.creating < 0.02) build = 0;
    for (const s of STATES) w[s] += (Number(s === state) - w[s]) * ease;
    if (state === 'creating') build += dt / BUILD_CYCLE;
    spin += w.thinking * dt;
    time += speed * dt;
    const heard = Math.max(0, lvl);
    wave += (w.speaking * (0.25 + 0.5 * heard) - w.listening * (0.15 + 0.5 * heard) + w.idle * 0.04) * dt;
    const ms = clock * 1000;
    const wobble = Math.abs(Math.sin(ms / 140) * Math.sin(ms / 53 + 1));
    const target = typeof level === 'function' ? level(now) : level
      ?? (state === 'speaking' ? 0.2 + 0.8 * wobble : state === 'listening' ? 0.1 + 0.35 * wobble : 0.08 * (0.5 + 0.5 * Math.sin(ms / 900)));
    velocity += (OMEGA * OMEGA * (target - lvl) - DAMPING * velocity) * STEP;
    lvl += velocity * STEP;
  }
  return {
    uTime: clock, uT: time, uWave: wave, uLevel: Math.max(0, lvl), uBuild: build, uSpin: spin,
    uIdle: w.idle, uListen: w.listening, uThink: w.thinking, uSpeak: w.speaking, uSearch: w.searching, uCreate: w.creating,
  };
};

const rgb = (hex: string): [number, number, number] => {
  const m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(hex);
  if (!m) throw new Error(`ShaderOrb colors must be six-digit hex values, got "${hex}".`);
  return [parseInt(m[1], 16) / 255, parseInt(m[2], 16) / 255, parseInt(m[3], 16) / 255];
};

const VERTEX = 'attribute vec2 aPos; void main() { gl_Position = vec4(aPos, 0.0, 1.0); }';

const compile = (gl: WebGLRenderingContext) => {
  const program = gl.createProgram()!;
  for (const [kind, source] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, NEBULA_FRAGMENT]] as const) {
    const shader = gl.createShader(kind)!;
    gl.shaderSource(shader, source); gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error('ShaderOrb: ' + gl.getShaderInfoLog(shader));
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error('ShaderOrb: ' + gl.getProgramInfoLog(program));
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const at = gl.getAttribLocation(program, 'aPos');
  gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
  return program;
};

const IDLE: readonly OrbCue[] = [{at: 0, state: 'idle'}];

export const ShaderOrb: React.FC<ShaderOrbProps> = ({
  cues = IDLE, level, size = 560, colors = ORB_COLORS.dark, tempo = 0.7, style,
}) => {
  const canvas = useRef<HTMLCanvasElement>(null);
  const stage = useRef<{gl: WebGLRenderingContext; program: WebGLProgram} | null>(null);
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const palette = useMemo(() => colors.map(rgb), [colors]);
  const pixels = Math.round(size * Math.max(1, typeof window === 'undefined' ? 1 : window.devicePixelRatio));

  useLayoutEffect(() => {
    try {
      if (!stage.current) {
        // The buffer is kept because the renderer captures the page after this draw.
        const gl = canvas.current!.getContext('webgl', {alpha: true, premultipliedAlpha: true, antialias: false, preserveDrawingBuffer: true});
        if (!gl) throw new Error('ShaderOrb needs WebGL. Render with --gl=angle.');
        stage.current = {gl, program: compile(gl)};
      }
      const {gl, program} = stage.current;
      const at = (name: string) => gl.getUniformLocation(program, name);
      gl.viewport(0, 0, pixels, pixels);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform2f(at('uResolution'), pixels, pixels);
      palette.forEach((c, i) => gl.uniform3f(at('uC' + i), ...c));
      for (const [name, value] of Object.entries(orbUniforms(frame / fps, cues, level, tempo))) gl.uniform1f(at(name), value);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.finish();
    } catch (error) {
      cancelRender(error);
    }
  });

  return <canvas ref={canvas} width={pixels} height={pixels} style={{width: size, height: size, display: 'block', ...style}} />;
};
