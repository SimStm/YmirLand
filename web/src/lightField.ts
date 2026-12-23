// Light that the terrain sends to itself, and the height the sun reaches over every point. Both are small pictures drawn
// on the graphics card from the heights, only when the sun, the colours or the relief change.
import * as THREE from "three";
import { coarser, type Relief } from "./relief";
import { heightTexture } from "./denseMesh";

const SIDE = 512;
const vertex = "varying vec2 at; void main() { at = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }";
const common = `
varying vec2 at;
uniform highp sampler2D heights;
uniform vec3 grid; // samples on a side, scene units per side, scene units per metre
uniform float base;
uniform vec3 sun;
float read(vec2 p) {
  vec2 q = clamp(vec2(p.x, 1.0 - p.y), 0.0, 1.0) * (grid.x - 1.0);
  ivec2 a = ivec2(min(floor(q), vec2(grid.x - 2.0)));
  vec2 f = q - vec2(a);
  float h = mix(mix(texelFetch(heights, a, 0).r, texelFetch(heights, a + ivec2(1, 0), 0).r, f.x),
                mix(texelFetch(heights, a + ivec2(0, 1), 0).r, texelFetch(heights, a + ivec2(1, 1), 0).r, f.x), f.y);
  return (h - base) * grid.z;
}
vec3 normalAt(vec2 p) {
  float d = 1.5 / grid.x;
  return normalize(vec3(read(p - vec2(d, 0.0)) - read(p + vec2(d, 0.0)), 2.0 * d * grid.y, read(p + vec2(0.0, d)) - read(p - vec2(0.0, d))));
}
`;
// Lowest height over each point that still sees the sun.
const reachShader = `
${common}
void main() {
  vec2 way = vec2(sun.x, -sun.z);
  float flat_ = max(length(way), 1e-4);
  way /= flat_;
  float climb = sun.y / flat_;
  float top = read(at);
  for (int i = 1; i <= 160; i++) {
    float s = float(i) * float(i) / 25600.0 * 1.45;
    vec2 p = at + way * s;
    if (p.x < 0.0 || p.y < 0.0 || p.x > 1.0 || p.y > 1.0) break;
    top = max(top, read(p) - s * grid.y * climb);
  }
  gl_FragColor = vec4(top, 0.0, 0.0, 1.0);
}`;
// What each point sends out: its colour under sun and sky, plus what it received before.
const sendShader = `
${common}
uniform sampler2D colours;
uniform float coloured;
uniform sampler2D reach;
uniform sampler2D received;
uniform float again;
uniform vec3 sunLight;
uniform vec3 skyLight;
void main() {
  vec3 n = normalAt(at);
  float lit = 1.0 - smoothstep(0.0, 0.004, texture2D(reach, at).r - read(at));
  vec3 c = coloured > 0.5 ? texture2D(colours, at).rgb : vec3(0.4);
  vec3 light = sunLight * max(dot(n, sun), 0.0) * lit + skyLight * (0.5 + 0.5 * n.y);
  gl_FragColor = vec4(c * (light + again * texture2D(received, at).rgb), 1.0);
}`;
// Light that arrives from the visible slopes around: 16 directions, each following its horizon.
const gatherShader = `
${common}
uniform sampler2D sent;
float turn(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
void main() {
  float here = read(at);
  vec3 n = normalAt(at);
  vec3 sum = vec3(0.0);
  float start = turn(gl_FragCoord.xy);
  for (int k = 0; k < 16; k++) {
    float a = (float(k) + start) * 0.39269908;
    vec2 way = vec2(cos(a), sin(a));
    float across = n.x * way.x - n.z * way.y;
    // The point's own slope is the first horizon.
    float high = atan(-across, max(n.y, 1e-3));
    for (int i = 1; i <= 22; i++) {
      float s = 0.0022 * pow(1.29, float(i)) * (0.85 + 0.3 * start);
      vec2 p = at + way * s;
      if (p.x < 0.0 || p.y < 0.0 || p.x > 1.0 || p.y > 1.0) break;
      float up = atan(read(p) - here, s * grid.y);
      if (up > high) {
        float part = across * 0.5 * (up - high + 0.5 * (sin(2.0 * up) - sin(2.0 * high))) + n.y * 0.5 * (sin(up) * sin(up) - sin(high) * sin(high));
        sum += texture2D(sent, p).rgb * max(part, 0.0);
        high = up;
      }
    }
  }
  gl_FragColor = vec4(sum * 0.125, 1.0);
}`;

export interface LightField {
  /** light received from other slopes; multiply by the surface colour */
  bounce: { value: THREE.Texture | null };
  /** scene height the sun starts at, per point */
  reach: { value: THREE.Texture | null };
  relief: (r: Relief | null, unitsPerSide: number, unitsPerMetre: number, base: number) => void;
  update: (renderer: THREE.WebGLRenderer, sun: THREE.Vector3, sunLight: THREE.Color, skyLight: THREE.Color, colours: THREE.Texture | null) => void;
  dispose: () => void;
}

export function lightField(): LightField {
  const target = (type: THREE.TextureDataType, filter: THREE.MagnificationTextureFilter = THREE.LinearFilter) =>
    new THREE.WebGLRenderTarget(SIDE, SIDE, { type, minFilter: filter as THREE.MinificationTextureFilter, magFilter: filter, depthBuffer: false });
  const reach = target(THREE.HalfFloatType);
  const sent = target(THREE.HalfFloatType);
  const got = [target(THREE.HalfFloatType), target(THREE.HalfFloatType)];
  const shared = { heights: { value: null as THREE.DataTexture | null }, grid: { value: new THREE.Vector3(2, 2, 1) }, base: { value: 0 }, sun: { value: new THREE.Vector3(0, 1, 0) } };
  const material = (fragmentShader: string, uniforms: Record<string, THREE.IUniform> = {}) =>
    new THREE.ShaderMaterial({ vertexShader: vertex, fragmentShader, uniforms: { ...shared, ...uniforms }, depthTest: false, depthWrite: false, toneMapped: false });
  const passes = {
    reach: material(reachShader),
    send: material(sendShader, {
      colours: { value: null }, coloured: { value: 0 }, reach: { value: reach.texture }, received: { value: got[1].texture }, again: { value: 0 },
      sunLight: { value: new THREE.Color() }, skyLight: { value: new THREE.Color() },
    }),
    gather: material(gatherShader, { sent: { value: sent.texture } }),
  };
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), passes.reach);
  quad.frustumCulled = false;
  const scene = new THREE.Scene();
  scene.add(quad);
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const field: LightField = {
    bounce: { value: null },
    reach: { value: reach.texture },
    relief(r, unitsPerSide, unitsPerMetre, base) {
      shared.heights.value?.dispose();
      const small = r && coarser(r, SIDE + 1);
      shared.heights.value = small && heightTexture(small);
      shared.grid.value.set(small?.side ?? 2, unitsPerSide, unitsPerMetre);
      shared.base.value = base;
    },
    update(renderer, sun, sunLight, skyLight, colours) {
      if (!shared.heights.value) return;
      const before = { target: renderer.getRenderTarget(), tone: renderer.toneMapping, shadows: renderer.shadowMap.autoUpdate };
      renderer.toneMapping = THREE.NoToneMapping;
      renderer.shadowMap.autoUpdate = false;
      const draw = (m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget) => {
        quad.material = m;
        renderer.setRenderTarget(to);
        renderer.render(scene, camera);
      };
      shared.sun.value.copy(sun);
      const u = passes.send.uniforms;
      u.colours.value = colours?.image ? colours : null;
      u.coloured.value = colours?.image ? 1 : 0;
      u.sunLight.value.copy(sunLight);
      u.skyLight.value.copy(skyLight);
      draw(passes.reach, reach);
      // Two rounds: light that bounced once, then twice.
      u.again.value = 0;
      u.received.value = got[1].texture;
      draw(passes.send, sent);
      draw(passes.gather, got[0]);
      u.again.value = 1;
      u.received.value = got[0].texture;
      draw(passes.send, sent);
      draw(passes.gather, got[1]);
      field.bounce.value = got[1].texture;
      renderer.setRenderTarget(before.target);
      renderer.toneMapping = before.tone;
      renderer.shadowMap.autoUpdate = before.shadows;
    },
    dispose() {
      shared.heights.value?.dispose();
      [reach, sent, ...got].forEach((t) => t.dispose());
      Object.values(passes).forEach((m) => m.dispose());
      quad.geometry.dispose();
    },
  };
  return field;
}
