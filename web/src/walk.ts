// A camera at eye height: WASD or the arrows walk, dragging looks around, Shift runs, Esc leaves.
import * as THREE from "three";
import type { OrbitControls } from "three/addons/controls/OrbitControls.js";

export interface Walk {
  camera: THREE.PerspectiveCamera;
  controls: OrbitControls;
  canvas: HTMLCanvasElement;
  draw: () => void;
  /** metres in one scene unit */
  perUnit: number;
  half: [number, number];
  /** metres above the ground */
  eye: number;
  /** scene height of the ground */
  ground: (x: number, z: number) => number;
  end: () => void;
}

const KEYS: Record<string, [number, number]> = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };

export function startWalk(w: Walk): () => void {
  const { camera, controls, canvas } = w;
  const before = { near: camera.near, position: camera.position.clone(), target: controls.target.clone() };
  const way = controls.target.clone().sub(camera.position);
  let turn = Math.atan2(way.x, -way.z);
  let tilt = -0.05;
  const held = new Set<string>();
  let fast = false;
  let id = 0;
  let last = 0;
  const inside = (v: number, half: number) => Math.max(-half * 0.995, Math.min(half * 0.995, v));
  const place = () => {
    const p = camera.position;
    p.x = inside(p.x, w.half[0]);
    p.z = inside(p.z, w.half[1]);
    p.y = w.ground(p.x, p.z) + w.eye / w.perUnit;
    camera.lookAt(p.x + Math.sin(turn) * Math.cos(tilt), p.y + Math.sin(tilt), p.z - Math.cos(turn) * Math.cos(tilt));
    w.draw();
  };
  const tick = (now: number) => {
    const time = Math.min(0.08, (now - last) / 1000);
    last = now;
    let side = 0;
    let ahead = 0;
    for (const k of held) {
      side += KEYS[k][0];
      ahead += KEYS[k][1];
    }
    const long = Math.hypot(side, ahead);
    if (long) {
      // A brisk hike; running covers a valley in seconds.
      const pace = ((fast ? 160 : 25) / w.perUnit) * time / long;
      camera.position.x += (Math.sin(turn) * ahead + Math.cos(turn) * side) * pace;
      camera.position.z += (-Math.cos(turn) * ahead + Math.sin(turn) * side) * pace;
      place();
    }
    id = held.size ? requestAnimationFrame(tick) : 0;
  };
  const down = (e: KeyboardEvent) => {
    if (e.target instanceof HTMLElement && e.target.closest("input, select, textarea, [contenteditable]")) return;
    if (e.key === "Escape") return w.end();
    fast = e.shiftKey;
    if (!(e.code in KEYS) || e.ctrlKey || e.metaKey || e.altKey) return;
    e.preventDefault();
    e.stopPropagation();
    held.add(e.code);
    if (!id) {
      last = performance.now();
      id = requestAnimationFrame(tick);
    }
  };
  const up = (e: KeyboardEvent) => {
    fast = e.shiftKey;
    held.delete(e.code);
  };
  const stop = () => held.clear();
  const grab = (e: PointerEvent) => canvas.setPointerCapture(e.pointerId);
  const look = (e: PointerEvent) => {
    if (!e.buttons) return;
    turn += e.movementX * 0.004;
    tilt = Math.max(-1.4, Math.min(1.4, tilt - e.movementY * 0.004));
    place();
  };
  controls.enabled = false;
  camera.near = Math.max(0.00005, 0.4 / w.perUnit);
  camera.updateProjectionMatrix();
  // Start where the camera was looking.
  camera.position.x = controls.target.x;
  camera.position.z = controls.target.z;
  window.addEventListener("keydown", down, true);
  window.addEventListener("keyup", up, true);
  window.addEventListener("blur", stop);
  canvas.addEventListener("pointerdown", grab);
  canvas.addEventListener("pointermove", look);
  place();
  return () => {
    cancelAnimationFrame(id);
    window.removeEventListener("keydown", down, true);
    window.removeEventListener("keyup", up, true);
    window.removeEventListener("blur", stop);
    canvas.removeEventListener("pointerdown", grab);
    canvas.removeEventListener("pointermove", look);
    camera.near = before.near;
    camera.updateProjectionMatrix();
    camera.position.copy(before.position);
    controls.target.copy(before.target);
    controls.enabled = true;
    controls.update();
    w.draw();
  };
}
