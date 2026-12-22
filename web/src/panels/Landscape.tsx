// The 3D view of one result: relief at true scale, light, sky, display style and camera. It only draws; every number
// (heights, normals, sky visibility, colours) comes from the core. One renderer lives as long as the panel; a new result
// swaps the mesh, so the camera and the WebGL context stay.
import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { Sky } from "three/addons/objects/Sky.js";
import type { Result } from "../evaluate";
import { t } from "../i18n";
import { terrainLod } from "../terrainLod";
import type { Lang } from "../types";
import type { Frame } from "./Photo";
import { imageUrl, metresPerUnit, type Pose } from "../viewport";
import type { View } from "./TerrainPanels";

export interface Stage extends Frame {
  controls: OrbitControls;
  pose: () => Pose;
  setPose: (p: Pose) => void;
}
interface Rig extends Stage {
  sun: THREE.DirectionalLight;
  ambient: THREE.HemisphereLight;
  sky: Sky;
  pmrem: THREE.PMREMGenerator;
  environment?: THREE.WebGLRenderTarget;
  grid: THREE.GridHelper;
  sides: THREE.Mesh<THREE.BufferGeometry, THREE.MeshStandardMaterial>;
  contour: { value: number };
  cells: { value: number };
  /** the middle and radius of the relief, which the camera is relative to */
  center: THREE.Vector3;
  radius: number;
  lod?: ReturnType<typeof terrainLod>;
  updateMesh: (full?: boolean) => void;
}

const FAR_POSE: Pose = { offset: [1.41, 1.21, 1.82], pan: [0, 0, 0] };

/** Lines one pixel wide at any distance: contours every `contour` scene units of height, and a `cells` x `cells` mesh. */
function withLines(material: THREE.MeshStandardMaterial, contour: { value: number }, cells: { value: number }) {
  material.onBeforeCompile = (shader) => {
    shader.uniforms.contourStep = contour;
    shader.uniforms.meshCells = cells;
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying float reliefY;\nvarying vec2 reliefUv;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nreliefY = position.y;\nreliefUv = uv;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying float reliefY;\nvarying vec2 reliefUv;\nuniform float contourStep;\nuniform float meshCells;")
      .replace(
        "#include <map_fragment>",
        `#include <map_fragment>
        if (contourStep > 0.0) {
          float level = reliefY / contourStep;
          float line = abs(fract(level - 0.5) - 0.5) / max(fwidth(level), 1e-5);
          float fifth = abs(fract(level / 5.0 - 0.5) - 0.5) / max(fwidth(level / 5.0), 1e-5);
          float ink = max((1.0 - clamp(line, 0.0, 1.0)) * 0.55, 1.0 - clamp(fifth - 0.4, 0.0, 1.0));
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.03, 0.05, 0.07), ink * 0.8);
        }
        if (meshCells > 0.0) {
          vec2 cell = reliefUv * meshCells;
          vec2 wide = abs(fract(cell - 0.5) - 0.5) / max(fwidth(cell), vec2(1e-5));
          float wire = 1.0 - clamp(min(wide.x, wide.y), 0.0, 1.0);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.62, 0.85, 1.0), wire * 0.7);
        }`,
      );
  };
}

/** Walls from the terrain's edge down to a common floor, so it reads as a solid block. */
function blockSides(geometry: THREE.PlaneGeometry, n: number, floor: number) {
  const p = geometry.attributes.position;
  const rim: number[] = [];
  for (let i = 0; i < n; i++) rim.push(i);
  for (let i = 1; i < n; i++) rim.push(i * n + n - 1);
  for (let i = n - 2; i >= 0; i--) rim.push((n - 1) * n + i);
  for (let i = n - 2; i >= 0; i--) rim.push(i * n);
  const at: number[] = [];
  const index: number[] = [];
  rim.forEach((v, i) => {
    at.push(p.getX(v), p.getY(v), p.getZ(v), p.getX(v), floor, p.getZ(v));
    if (i) index.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i, 2 * i - 1, 2 * i + 1);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(at, 3));
  g.setIndex(index);
  g.computeVertexNormals();
  return g;
}

export function Landscape({
  data,
  colour,
  view,
  lang,
  widthM,
  zoom,
  grid,
  spin,
  onStage,
}: {
  data: Result;
  /** the picture on the terrain (base64 or a data URL); without it the relief shows in plain grey */
  colour?: string;
  view: View;
  lang: Lang;
  widthM: number;
  zoom: number;
  grid: boolean;
  spin: boolean;
  onStage: (stage: Stage | null) => void;
}) {
  const host = useRef<HTMLDivElement>(null);
  const label = useRef<HTMLOutputElement>(null);
  const rig = useRef<Rig | null>(null);
  const tolerance = useRef(0);
  const [failed, setFailed] = useState(false);
  const [ready, setReady] = useState(0);
  const stageRef = useRef(onStage);
  stageRef.current = onStage;

  // ---- renderer, camera, lights: once per panel ---------------------------------------------------------------------
  useEffect(() => {
    const box = host.current!;
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      setFailed(true);
      return;
    }
    renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.shadowMap.type = THREE.PCFShadowMap;
    box.append(renderer.domElement);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.01, 100);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.maxPolarAngle = Math.PI * 0.52;
    const contour = { value: 0 };
    const cells = { value: 0 };
    const material = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.95, metalness: 0 });
    withLines(material, contour, cells);
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), material);
    mesh.castShadow = mesh.receiveShadow = true;
    const sides = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ color: 0x4a4239, roughness: 1, side: THREE.DoubleSide }));
    sides.castShadow = true;
    const sun = new THREE.DirectionalLight(0xffffff, 3);
    sun.shadow.mapSize.set(2048, 2048);
    Object.assign(sun.shadow.camera, { left: -1.6, right: 1.6, bottom: -1.6, top: 1.6, near: 0.1, far: 10 });
    sun.shadow.normalBias = 0.004;
    sun.shadow.bias = -0.0003;
    const ambient = new THREE.HemisphereLight(0xcfe4ff, 0x6d675c, 1);
    const sky = new Sky();
    sky.scale.setScalar(60);
    // The sky model is several times brighter than our exposure expects.
    sky.material.fragmentShader = sky.material.fragmentShader.replace(/gl_FragColor\s*=\s*vec4\(\s*texColor/, "texColor = mix(texColor, vec3(1.1, 1.35, 1.6), smoothstep(0.02, -0.35, direction.y) * 0.85);\ngl_FragColor = vec4( texColor * 0.16");
    sky.visible = false;
    const floor = new THREE.GridHelper(12, 48, 0x5c6b7a, 0x3a4552);
    Object.assign(floor.material, { transparent: true, opacity: 0.5, depthWrite: false });
    scene.add(mesh, sides, sun, ambient, sky, floor);

    const updateMesh = (full = false) => {
      const r = rig.current;
      if (!r) return;
      const pixels = full ? 0 : tolerance.current;
      const geometry = r.mesh.geometry;
      const index = geometry.getIndex();
      if (!index || (!r.lod && !pixels)) return;
      const n = Math.sqrt(geometry.attributes.position.count);
      r.lod ??= terrainLod(n, geometry.attributes.position.array, index.array as Uint16Array | Uint32Array);
      const focal = renderer.domElement.height / (2 * Math.tan((camera.fov * Math.PI) / 360));
      const result = r.lod(camera.position, focal, mesh.scale.y, pixels);
      if (result.changed) {
        index.needsUpdate = true;
        geometry.setDrawRange(0, result.count);
      }
      const out = label.current;
      if (out && !full) {
        const count = result.count / 3;
        out.dataset.triangles = String(count);
        out.dataset.steps = result.finest + "-" + result.coarsest;
        out.textContent = "△ " + count.toLocaleString() + " · " + Math.round((100 * result.count) / index.count) + "%";
      }
    };
    const draw = () => {
      if (rig.current?.capturing) return;
      updateMesh();
      renderer.render(scene, camera);
    };
    const r: Rig = {
      mesh, scene, sun, ambient, sky, draw, controls, renderer, camera, sides, contour, cells, updateMesh,
      grid: floor,
      pmrem: new THREE.PMREMGenerator(renderer),
      center: new THREE.Vector3(),
      radius: Math.SQRT2,
      fullMesh: () => updateMesh(true),
      pose: () => ({
        offset: camera.position.clone().sub(controls.target).divideScalar(r.radius).toArray(),
        pan: controls.target.clone().sub(r.center).toArray(),
      }),
      setPose: (p) => {
        controls.target.copy(r.center).add(new THREE.Vector3(...p.pan));
        camera.position.copy(controls.target).addScaledVector(new THREE.Vector3(...p.offset), r.radius);
        controls.update();
        draw();
      },
    };
    rig.current = r;
    r.setPose(FAR_POSE);
    controls.addEventListener("change", draw);
    const resize = new ResizeObserver(() => {
      const { clientWidth: w, clientHeight: h } = box;
      if (!w || !h || rig.current?.capturing) return;
      renderer.setSize(w, h);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      draw();
    });
    resize.observe(box);
    stageRef.current(r);
    setReady((v) => v + 1);
    return () => {
      stageRef.current(null);
      rig.current = null;
      resize.disconnect();
      controls.dispose();
      for (const o of [mesh, sides]) {
        o.geometry.dispose();
        o.material.dispose();
      }
      floor.dispose();
      sky.geometry.dispose();
      sky.material.dispose();
      r.environment?.dispose();
      r.pmrem.dispose();
      sun.shadow.dispose();
      renderer.dispose();
      renderer.domElement.remove();
    };
  }, []);

  // ---- the relief: a new mesh per result ------------------------------------------------------------------------------
  useEffect(() => {
    const r = rig.current;
    if (!r) return;
    const pose = r.pose();
    // World cells keep absolute heights (Unity baseY = 0); other terrains start at their lowest point, as exported.
    const base = data.world_range ? 0 : data.min_m;
    const scale = 1 / metresPerUnit(data, widthM);
    const n = data.preview.length;
    const ratio = data.metadata ? data.metadata.width / data.metadata.height : 1;
    const geometry = new THREE.PlaneGeometry(2 * Math.min(1, ratio), 2 / Math.max(1, ratio), n - 1, n - 1);
    geometry.rotateX(-Math.PI / 2);
    const pos = geometry.attributes.position;
    let i = 0;
    for (const row of data.preview) for (const v of row) pos.setY(i++, (v - base) * scale);
    if (data.displacement) {
      const [east, south] = data.displacement.direction;
      data.displacement.shift.flat().forEach((s, k) => {
        pos.setX(k, pos.getX(k) + 2 * east * s);
        pos.setZ(k, pos.getZ(k) + 2 * south * s);
      });
    }
    geometry.computeVertexNormals();
    r.mesh.geometry.dispose();
    r.mesh.geometry = geometry;
    r.lod = undefined;
    const floor = Math.min(0, (data.min_m - base) * scale) - 0.045;
    r.sides.geometry.dispose();
    r.sides.geometry = blockSides(geometry, n, floor);
    r.grid.position.y = floor - 0.001;
    const top = ((data.max_m - base) * scale * view.vertical) / 100;
    r.center.set(0, top / 2, 0);
    r.radius = Math.hypot(Math.SQRT2, top / 2);
    // The camera is relative to the relief, so a tall or flat terrain stays framed after a new result.
    r.setPose(pose);
  }, [data, widthM, ready]);

  // ---- pictures ---------------------------------------------------------------------------------------------------------
  useEffect(() => {
    const r = rig.current;
    if (!r) return;
    const loader = new THREE.TextureLoader();
    const load = (src: string | undefined, srgb = false) => {
      if (!src) return null;
      const texture = loader.load(imageUrl(src), () => rig.current?.draw());
      if (srgb) texture.colorSpace = THREE.SRGBColorSpace;
      texture.anisotropy = 8;
      return texture;
    };
    const m = r.mesh.material;
    m.map = load(colour, true);
    m.normalMap = load(data.object_normal);
    m.normalMapType = THREE.ObjectSpaceNormalMap;
    m.aoMap = load(data.sky);
    m.needsUpdate = true;
    r.draw();
    const made = [m.map, m.normalMap, m.aoMap];
    return () => made.forEach((x) => x?.dispose());
  }, [data, colour, ready]);

  // ---- light, sky, style ------------------------------------------------------------------------------------------------
  useEffect(() => {
    const r = rig.current;
    if (!r) return;
    const { mesh, scene, sun, ambient, renderer, sky } = r;
    tolerance.current = view.cameraLod && !data.displacement && (data.preview.length - 1) % 16 === 0 && data.preview.length > 16 ? (view.lodPixels ?? 3) : 0;
    const clay = view.style === "clay";
    const raw = view.style === "data";
    const outdoors = view.sky === "day" && !raw;
    const azimuth = (view.light * Math.PI) / 180;
    const height = (view.angle * Math.PI) / 180;
    const to = new THREE.Vector3(Math.sin(azimuth) * Math.cos(height), Math.sin(height), -Math.cos(azimuth) * Math.cos(height));
    sun.position.copy(to).multiplyScalar(4);
    // Low sun is warmer and weaker, as through more air.
    const air = Math.exp(-0.16 / Math.max(0.05, Math.sin(height)));
    sun.color.setRGB(1, 0.62 + 0.36 * air, 0.32 + 0.62 * air);
    sun.intensity = raw ? 0 : (clay ? 1.5 : 4.1 * (0.35 + 0.75 * air)) * ((view.sunPower ?? 100) / 100);
    ambient.intensity = raw ? 0 : (clay ? 1.9 : outdoors ? 0.45 : 1.15) * ((view.ambient ?? 100) / 100);
    renderer.toneMapping = raw ? THREE.NoToneMapping : THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = (view.exposure ?? 100) / 100;
    renderer.shadowMap.enabled = view.shadows && !raw && !clay;
    sun.castShadow = renderer.shadowMap.enabled;
    sky.visible = outdoors;
    r.environment?.dispose();
    r.environment = undefined;
    scene.environment = null;
    if (outdoors) {
      const u = sky.material.uniforms;
      u.turbidity.value = 2 + (view.mist ?? 0) * 0.12;
      u.rayleigh.value = 1.1;
      u.mieCoefficient.value = 0.004;
      u.mieDirectionalG.value = 0.8;
      if (u.cloudCoverage) u.cloudCoverage.value = 0;
      u.sunPosition.value.copy(to);
      const backdrop = new THREE.Scene();
      if (u.showSunDisc) u.showSunDisc.value = false;
      backdrop.add(sky);
      r.environment = r.pmrem.fromScene(backdrop, 0, 0.1, 100);
      scene.add(sky);
      if (u.showSunDisc) u.showSunDisc.value = true;
      scene.environment = r.environment.texture;
      scene.environmentIntensity = 1.5 * ((view.ambient ?? 100) / 100);
    }
    const m = mesh.material;
    m.wireframe = view.wire;
    m.aoMapIntensity = clay ? 1 : (view.skyOcclusion ?? 75) / 100;
    if (clay || raw) {
      // Clay ignores the colours; data shows the picture as it is, without light.
      m.color.set(clay ? 0xb8b2a7 : 0x000000);
      m.emissive.set(raw ? 0xffffff : 0x000000);
      m.emissiveMap = raw ? m.map : null;
    } else {
      m.color.set(0xffffff);
      m.emissive.set(0x000000);
      m.emissiveMap = null;
    }
    mesh.scale.y = r.sides.scale.y = view.vertical / 100;
    r.cells.value = view.style === "mesh" && !view.wire ? 64 : 0;
    r.sides.visible = (view.block ?? true) && !data.displacement && !view.wire;
    r.grid.visible = grid && !outdoors;
    r.contour.value = view.contour ? view.contour / metresPerUnit(data, widthM) : 0;
    scene.fog = view.mist ? new THREE.FogExp2(outdoors ? 0xc3d3df : 0x8fa6b5, view.mist * 0.003) : null;
    m.needsUpdate = true;
    r.draw();
  }, [data, colour, view, grid, widthM, ready]);
  // Clay hides the picture without unloading it.
  useEffect(() => {
    const m = rig.current?.mesh.material;
    if (!m || view.style !== "clay") return;
    const map = m.map;
    m.map = null;
    m.needsUpdate = true;
    rig.current?.draw();
    return () => {
      if (!m.map) {
        m.map = map;
        m.needsUpdate = true;
      }
    };
  }, [view.style, data, colour, ready]);
  useEffect(() => {
    const r = rig.current;
    if (!r) return;
    r.camera.fov = view.fov ?? 38;
    r.camera.zoom = zoom / 100;
    r.camera.updateProjectionMatrix();
    r.draw();
  }, [view.fov, zoom, ready]);
  useEffect(() => {
    const controls = rig.current?.controls;
    if (!spin || !controls) return;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 3;
    let id = 0;
    let prev = performance.now();
    const tick = (now: number) => {
      controls.update(Math.min(0.08, (now - prev) / 1000));
      prev = now;
      id = requestAnimationFrame(tick);
    };
    id = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(id);
      controls.autoRotate = false;
    };
  }, [spin, ready]);

  if (failed) return <img className="yl-flat" src={imageUrl(colour ?? data.png)} alt="" />;
  return (
    <div className="landscape" ref={host}>
      {view.cameraLod && (
        <output className="yl-lod" ref={label} data-lod-count title={t(lang, "lodCountYL")}>
          {data.displacement || (data.preview.length - 1) % 16 !== 0 || data.preview.length <= 16 ? t(lang, "fixedMeshYL") : ""}
        </output>
      )}
    </div>
  );
}
