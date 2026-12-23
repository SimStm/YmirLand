// Fog that lies in the low ground, thins out with height and shows the sun's rays. The terrain's own shader follows the
// view ray through it; a box drawn behind the terrain does the same for the sky.
import * as THREE from "three";
import type { LightField } from "./lightField";

export interface FogUniforms {
  [name: string]: THREE.IUniform;
  fogReach: { value: THREE.Texture | null };
  /** density per scene unit, top and thinning height in scene units, strength of the rays */
  fogShape: { value: THREE.Vector4 };
  /** half width, half depth, floor and ceiling of the fog's box */
  fogBox: { value: THREE.Vector4 };
  fogSun: { value: THREE.Vector3 };
  fogSunColour: { value: THREE.Color };
  fogSkyColour: { value: THREE.Color };
  /** vertical exaggeration of the view */
  fogTall: { value: number };
}
export const fogUniforms = (light: LightField): FogUniforms => ({
  fogReach: light.reach,
  fogShape: { value: new THREE.Vector4() },
  fogBox: { value: new THREE.Vector4(1, 1, 0, 1) },
  fogSun: { value: new THREE.Vector3(0, 1, 0) },
  fogSunColour: { value: new THREE.Color() },
  fogSkyColour: { value: new THREE.Color() },
  fogTall: { value: 1 },
});

const MARCH = `
uniform sampler2D fogReach;
uniform vec4 fogShape;
uniform vec4 fogBox;
uniform vec3 fogSun;
uniform vec3 fogSunColour;
uniform vec3 fogSkyColour;
uniform float fogTall;
float fogHash(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float fogNoise(vec3 p) {
  vec3 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(fogHash(i), fogHash(i + vec3(1, 0, 0)), f.x), mix(fogHash(i + vec3(0, 1, 0)), fogHash(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(fogHash(i + vec3(0, 0, 1)), fogHash(i + vec3(1, 0, 1)), f.x), mix(fogHash(i + vec3(0, 1, 1)), fogHash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
/** rgb: light the fog adds; a: how much of what is behind it still shows */
vec4 fogAlong(vec3 eye, vec3 to) {
  vec3 way = to - eye;
  float far = length(way);
  way /= max(far, 1e-6);
  vec3 low = vec3(-fogBox.x, fogBox.z, -fogBox.y), high = vec3(fogBox.x, fogBox.w, fogBox.y);
  vec3 safe = mix(vec3(1e-6), way, step(vec3(1e-6), abs(way)));
  vec3 a = (low - eye) / safe, b = (high - eye) / safe;
  vec3 near3 = min(a, b), far3 = max(a, b);
  float start = max(max(near3.x, near3.y), max(near3.z, 0.0));
  float end = min(min(far3.x, far3.y), min(far3.z, far));
  if (end <= start || fogShape.x <= 0.0) return vec4(0.0, 0.0, 0.0, 1.0);
  const int STEPS = 40;
  float size = (end - start) / float(STEPS);
  float shift = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  float g = 0.6, along = dot(way, fogSun);
  float phase = mix(1.0, (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * along, 1.5), 0.55);
  vec3 light = vec3(0.0);
  float clear = 1.0;
  for (int i = 0; i < STEPS; i++) {
    vec3 p = eye + way * (start + (float(i) + shift) * size);
    float up = p.y / fogTall;
    float wisps = fogNoise(p * vec3(7.0, 16.0, 7.0)) * 0.65 + fogNoise(p * vec3(19.0, 40.0, 19.0)) * 0.35;
    float thick = exp(-max(up - fogShape.y * (0.55 + 0.9 * wisps), 0.0) / fogShape.z) * (0.45 + 1.1 * wisps);
    // The fog ends softly at the terrain's border.
    vec2 rim = fogBox.xy - abs(p.xz);
    thick *= smoothstep(0.0, 0.12, min(rim.x, rim.y));
    if (thick < 0.003) continue;
    float reach = texture2D(fogReach, vec2(p.x / fogBox.x, -p.z / fogBox.y) * 0.5 + 0.5).r;
    float lit = mix(1.0, smoothstep(-0.006, 0.006, up - reach), fogShape.w);
    float pass = exp(-fogShape.x * thick * size);
    light += clear * (1.0 - pass) * (fogSkyColour + fogSunColour * phase * lit);
    clear *= pass;
    if (clear < 0.01) break;
  }
  return vec4(light, clear);
}
`;

/** Adds the fog to a built-in material, before its colours are mapped to the screen. */
export function patchFog(shader: { vertexShader: string; fragmentShader: string; uniforms: Record<string, THREE.IUniform> }, uniforms: FogUniforms) {
  Object.assign(shader.uniforms, uniforms);
  shader.vertexShader = shader.vertexShader
    .replace("#include <common>", "#include <common>\nvarying vec3 fogPlace;")
    .replace("#include <project_vertex>", "#include <project_vertex>\nfogPlace = (modelMatrix * vec4(transformed, 1.0)).xyz;");
  shader.fragmentShader = shader.fragmentShader
    .replace("#include <common>", `#include <common>\nvarying vec3 fogPlace;\n${MARCH}`)
    .replace("#include <tonemapping_fragment>", "vec4 valley = fogAlong(cameraPosition, fogPlace);\ngl_FragColor.rgb = gl_FragColor.rgb * valley.a + valley.rgb;\n#include <tonemapping_fragment>");
}

export function fogVolume(uniforms: FogUniforms) {
  const mesh = new THREE.Mesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.ShaderMaterial({
      uniforms,
      side: THREE.BackSide,
      transparent: true,
      depthWrite: false,
      blending: THREE.CustomBlending,
      blendSrc: THREE.OneFactor,
      blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: "varying vec3 fogPlace; void main() { fogPlace = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(fogPlace, 1.0); }",
      fragmentShader: `varying vec3 fogPlace;\n${MARCH}\nvoid main() {\n  vec4 valley = fogAlong(cameraPosition, fogPlace);\n  float cover = 1.0 - valley.a;\n  gl_FragColor = vec4(valley.rgb / max(cover, 1e-4), 1.0);\n  #include <tonemapping_fragment>\n  #include <colorspace_fragment>\n  gl_FragColor *= cover;\n}`,
    }),
  );
  mesh.renderOrder = 5;
  mesh.visible = false;
  return mesh;
}

/** Puts the box around the fog: `half` is half the terrain's width and depth. */
export function placeFog(mesh: THREE.Mesh, u: FogUniforms, half: [number, number], low: number, high: number) {
  u.fogBox.value.set(half[0], half[1], low, high);
  mesh.position.set(0, (low + high) / 2, 0);
  mesh.scale.set(half[0] * 2, high - low, half[1] * 2);
}
