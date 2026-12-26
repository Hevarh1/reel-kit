/** Nebula orb fragment shader from OrbUI (MIT, Copyright (c) 2026 OrbUI).
 * Unchanged GLSL from components/orbui/orb-nebula.tsx and lib/webgl.ts at 9a09acf,
 * https://github.com/designeraashish/orbui. Notice: LICENSES.txt.
 */
export const NEBULA_FRAGMENT = `precision highp float;
uniform vec3 uC0;
uniform vec3 uC1;
uniform vec3 uC2;
uniform vec3 uC3;
vec3 orbHue(float t) {
  t = fract(t) * 3.0;
  float f = fract(t);
  f = f * f * (3.0 - 2.0 * f);
  if (t < 1.0) return mix(uC1, uC2, f);
  if (t < 2.0) return mix(uC2, uC3, f);
  return mix(uC3, uC1, f);
}
vec3 orbRamp(float t) {
  t = clamp(t, 0.0, 1.0) * 3.0;
  if (t < 1.0) return mix(uC0, uC1, t);
  if (t < 2.0) return mix(uC1, uC2, t - 1.0);
  return mix(uC2, uC3, t - 2.0);
}
vec3 orbTone(vec3 c) { return 1.0 - exp(-max(c, 0.0)); }
// Richer colour: pushes light away from grey before it is tone mapped
vec3 orbVivid(vec3 c, float s) { return max(mix(vec3(dot(c, vec3(0.333))), c, s), 0.0); }
// Polished glass, added as light: a coloured fresnel rim, bounce light along the bottom, a thin
// bright edge, a curved key highlight with a soft sheen round it, and a crescent along the top.
// q is the point on the ball's face (1 at the rim), z its depth, edge one pixel in those units.
vec3 orbGloss(vec2 q, float z, float edge, float t) {
  float r = length(q);
  float a = atan(q.y, q.x) / 6.2831853;
  float fres = pow(1.0 - z, 3.0);
  vec3 g = orbHue(a + 0.15 + t * 0.03) * fres * 0.9;
  g += orbHue(0.6 + t * 0.02) * smoothstep(0.3, 1.0, -q.y) * fres * 1.2;
  g += mix(orbHue(a + 0.3), vec3(1.0), 0.4) * exp(-abs(r - 0.975) / max(edge * 1.4, 0.004)) * 0.45;
  float k = max(dot(vec3(q, z), normalize(vec3(-0.45, 0.6, 0.66))), 0.0);
  g += vec3(pow(k, 60.0) * 1.6 + pow(k, 8.0) * 0.12);
  g += vec3(smoothstep(0.84, 0.93, r) * smoothstep(0.985, 0.94, r) * smoothstep(0.1, 0.75, q.y - 0.3 * q.x) * 0.55);
  return g;
}
// The orb's colors for this pixel, set at the top of main()
vec3 cDark;
vec3 cMid;
vec3 cLight;
vec3 cInk;
uniform float uTime;
uniform vec2 uResolution;
uniform float uT;
uniform float uWave;
uniform float uLevel;
uniform float uIdle;
uniform float uListen;
uniform float uThink;
uniform float uSpeak;
uniform float uSearch;
uniform float uCreate;
// Build cycle: the fractional part runs 0 to 1 per build, hold and reset
uniform float uBuild;
// Turns of the slow thinking loop, only advancing while thinking
uniform float uSpin;

const float TAU = 6.2831853;

// A crisp anti-aliased line of half-width w, at distance d from its center
float line(float d, float w, float px) {
  return 1.0 - smoothstep(w, w + px * 1.5, d);
}


float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float fbm(vec2 p) {
  float a = 0.5;
  float s = 0.0;
  for (int i = 0; i < 4; i++) {
    s += a * noise(p);
    p = p * 2.03 + vec2(1.7, 9.2);
    a *= 0.5;
  }
  return s;
}

void main() {
  // Hue runs around the sphere and out from its middle, and drifts slowly
  vec2 hp = (gl_FragCoord.xy * 2.0 - uResolution) / min(uResolution.x, uResolution.y);
  float ht = atan(hp.y, hp.x) / 6.2831853 + length(hp) * 0.5 + uTime * 0.02;
  cDark = uC0;
  cMid = orbHue(ht);
  cLight = mix(orbHue(ht + 0.33), vec3(1.0), 0.3);
  cInk = orbHue(ht + 0.15);
  float res = min(uResolution.x, uResolution.y);
  vec2 p = (gl_FragCoord.xy * 2.0 - uResolution) / res;
  float px = 2.0 / res;
  float R = 0.9 * (1.0 + 0.04 * uLevel * uSpeak);
  vec2 q = p / R;
  float rr = length(q);
  float disc = 1.0 - smoothstep(1.0 - px / R, 1.0 + px / R, rr);
  float z = sqrt(max(0.0, 1.0 - rr * rr));

  // Creating: how far the bloom has spread, and the fade as it resets
  float ph = fract(uBuild);
  float progress = clamp(ph / 0.55, 0.0, 1.0);
  float fade = 1.0 - smoothstep(0.8, 0.97, ph);

  // Looking into a ball: the middle is magnified, the edge compressed
  vec2 uv = q / (0.55 + 0.45 * z);
  // Creating: the pattern starts fine and grows as it spreads
  uv /= mix(1.0, 0.55 + 0.45 * progress, uCreate);
  // Wind the field around the center; thinking winds and unwinds it in a slow loop
  float wind = (1.2 * uIdle + 1.6 * uListen + (2.4 + 1.8 * sin(uSpin * 0.7)) * uThink + 1.0 * uSearch + 1.4 * uCreate + 1.4 * uSpeak) * (1.0 - rr) + uT * 0.25;
  float c = cos(wind);
  float s = sin(wind);
  uv = vec2(uv.x * c - uv.y * s, uv.x * s + uv.y * c);
  // Flow in or out along the radius
  uv -= uv / (rr + 0.25) * uWave * 0.35;

  vec2 w = uv * 2.2 + 1.4 * vec2(fbm(uv * 1.8 + uT * 0.12), fbm(uv * 1.8 - uT * 0.1 + 4.0));
  float ridge = 1.0 - abs(2.0 * fbm(w) - 1.0);
  float filament = pow(ridge, 5.0 - 2.5 * uLevel);
  float core = exp(-rr * rr * (5.0 - 2.5 * uLevel * (uSpeak + 0.5 * uListen) + 4.0 * uSearch));
  float e = clamp(filament * (0.35 + 0.9 * core + 0.5 * uLevel) + core * (0.12 + 0.45 * uLevel), 0.0, 1.0);

  // Searching: one patch of light roaming the ball, the rest dimmed
  vec2 spot = 0.5 * vec2(sin(uT * 1.6), sin(uT * 2.1 + 1.3));
  float lit = exp(-dot(q - spot, q - spot) * 7.0);
  e = mix(e, clamp(filament * (0.15 + 1.4 * lit) + lit * 0.12, 0.0, 1.0), uSearch);

  // Creating: only the bloomed middle is lit, with its newest filaments brightest at the front
  float front = progress * 1.1;
  float grown = (1.0 - smoothstep(front - 0.15, front, rr)) * fade;
  float edge = exp(-pow((rr - front + 0.06) / 0.08, 2.0)) * fade;
  e = mix(e, clamp(e * grown + filament * edge * 0.6, 0.0, 1.0), uCreate);

  vec3 col = mix(cDark * 0.35, cMid, smoothstep(0.0, 0.5, e));
  col = mix(col, cLight, smoothstep(0.45, 1.0, e));
  // A thin lighter edge where the ball turns away
  col += orbGloss(q, z, px / R, uTime);

  gl_FragColor = vec4(clamp(col, 0.0, 1.0) * disc, disc);
}
`;
