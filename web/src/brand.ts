// The app's identity on the page. `scripts/rename_app.py` rewrites `name` and `slug` together with ymirland/__init__.py;
// the rest (slogan, about text, links, default accent) is edited by hand for each app.
import type { Text } from "./types";

export const APP = {
  /** product name (title bar, About, document title) */
  name: "YmirLand",
  /** short id: localStorage prefix, file names of exported layouts */
  slug: "ymirland",
  slogan: { pt: "Modele o terreno. Forje seu mundo.", en: "Shape the land. Forge your world." } as Text,
  about: {
    pt: "Editor de terrenos procedurais e geográficos do SIMSDEV Forge. A busca envia o endereço ao Nominatim. A importação consulta AWS, EOX e opcionalmente o USGS 3DEP, o NAIP, o AHN (PDOK), o IGN (Géoplateforme), o Geobasis NRW (relevo e fotos aéreas), a Baviera (relevo DGM1 e fotos aéreas), a Prefeitura de São Paulo (GeoSampa, fotos aéreas), o Overpass, a API do OSM, os blocos e o GeoParquet do Overture Maps (o DuckDB baixa uma vez a sua extensão httpfs) e, na AWS, o Copernicus DEM e cenas do Sentinel-2 (índice Earth Search), usados também como reserva. Com chave salva por você, também MapTiler, OpenTopography ou OpenRouter. As fontes de mapa que você adicionar são consultadas quando escolhidas.",
    en: "Procedural and geographic terrain editor for SIMSDEV Forge. Search sends addresses to Nominatim. Imports contact AWS, EOX and optionally USGS 3DEP, NAIP, AHN (PDOK), IGN (Géoplateforme), Geobasis NRW (relief and aerial photos), Bavaria (DGM1 relief and aerial photos), the City of São Paulo (GeoSampa, aerial photos), Overpass, the OSM API, Overture Maps tiles and GeoParquet (DuckDB downloads its httpfs extension once) and, on AWS, the Copernicus DEM and Sentinel-2 scenes (Earth Search index), also used as fallbacks. With a key you saved, also MapTiler, OpenTopography or OpenRouter. Map sources you add are contacted when chosen.",
  } as Text,
  /** where the About dialog sends people (empty = hidden) */
  site: "https://forge.sims.dev.br/ymirland/",
  /** the highlight colour a fresh install starts with */
  accent: "blue" as "green" | "blue" | "amber" | "violet",
  /** title-bar icon (square) and About logo; replace the files in web/public/brand/ */
  icon: "/brand/app-icon.svg",
  logo: "/brand/app-icon.svg",
};

export const CREATOR = {
  name: "Lucas Sims",
  links: [
    { label: "sims.dev.br", href: "https://sims.dev.br" },
    { label: "github.com/simstm", href: "https://github.com/simstm" },
  ],
};
