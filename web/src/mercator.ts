// Web Mercator helpers of the map area. World coordinates run 0..1 from the west and north edges. Pure, tested.
export interface Bounds {
  south: number;
  west: number;
  north: number;
  east: number;
}
export const MAX_LAT = 85.051128;

export const worldX = (lon: number) => (lon + 180) / 360;
export const worldY = (lat: number) => 0.5 - Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360)) / (2 * Math.PI);
export const lonAt = (x: number) => x * 360 - 180;
export const latAt = (y: number) => (Math.atan(Math.sinh(Math.PI * (1 - 2 * y))) * 180) / Math.PI;

/** Grows the shorter side so the box is square in Web Mercator, hence square in metres: exports are square grids. */
export function squareArea<T extends Bounds>(a: T): T {
  const w = worldX(a.east) - worldX(a.west);
  const n = worldY(a.north);
  const s = worldY(a.south);
  const h = s - n;
  if (Math.abs(w - h) <= 1e-12 * Math.max(w, h)) return a;
  if (w < h) {
    const c = (a.east + a.west) / 2;
    return { ...a, west: c - h * 180, east: c + h * 180 };
  }
  const c = (n + s) / 2;
  return { ...a, north: latAt(c - w / 2), south: latAt(c + w / 2) };
}

/** A square box around a point, `side` metres wide, kept inside the map. */
export function boxAround(lat: number, lon: number, side: number): Bounds {
  const half = side / 2 / (40075016.686 * Math.cos((lat * Math.PI) / 180));
  const x = Math.max(half, Math.min(1 - half, worldX(lon)));
  const y = Math.max(worldY(MAX_LAT) + half, Math.min(1 - half, worldY(lat)));
  return { south: latAt(y + half), north: latAt(y - half), west: lonAt(x - half), east: lonAt(x + half) };
}

export const sideMetres = (b: Bounds) =>
  (worldX(b.east) - worldX(b.west)) * 40075016.686 * Math.cos((((b.south + b.north) / 2) * Math.PI) / 180);

/** Square kilometres, in the numbers of the language. */
export const areaOf = (km2: number, lang: "pt" | "en") =>
  `${km2.toLocaleString(lang === "pt" ? "pt-BR" : "en", { maximumFractionDigits: km2 < 1 ? 3 : km2 < 100 ? 1 : 0 })} km²`;

/** How large a square map is, side and area together: the side alone reads as an area ("68 km" is 4,653 km²). */
export function sizeOf(side: number, lang: "pt" | "en") {
  const number = (n: number, digits: number) => n.toLocaleString(lang === "pt" ? "pt-BR" : "en", { minimumFractionDigits: digits, maximumFractionDigits: digits });
  const km = side / 1000;
  const length = number(km, km < 100 ? 2 : 1);
  return { sides: `${length} × ${length} km`, area: areaOf(km * km, lang) };
}

/** Tiles touched at a zoom: the server takes up to 16. */
export function tilesAt(b: Bounds, zoom: number): number {
  const k = 2 ** zoom;
  const across = Math.ceil(worldX(b.east) * k) - Math.floor(worldX(b.west) * k);
  const down = Math.ceil(worldY(b.south) * k) - Math.floor(worldY(b.north) * k);
  return across * down;
}
export const MAX_TILES = 16;
/** The finest zoom the area allows, up to what the source has. */
export function bestZoom(b: Bounds, max: number): number {
  for (let z = max; z > 1; z--) if (tilesAt(b, z) <= MAX_TILES) return z;
  return 1;
}
