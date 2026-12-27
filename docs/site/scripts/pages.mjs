// The pages of the documentation, in reading order: the sidebar, the llms.txt list and the checks all follow it.
import { readFileSync } from 'node:fs';

/** The node pages by group of the Library, written by scripts/docs_nodes.py. */
export const nodes = JSON.parse(readFileSync(new URL('./nodes.json', import.meta.url), 'utf8'));
export const groups = [
  { label: 'Getting started', pt: 'Primeiros passos', pages: ['guide/install', 'guide/first-project', 'guide/first-map', 'guide/interface', 'guide/app-folder', 'guide/file-format'] },
  { label: 'Video tutorials', pt: 'Tutoriais em vídeo', pages: ['tutorials/index', 'tutorials/mountains', 'tutorials/river', 'tutorials/forest', 'tutorials/canyon', 'tutorials/real-map', 'tutorials/map-to-unity'] },
  { label: 'Building terrain', pt: 'Criar terreno', pages: ['terrain/nodes', 'terrain/landscapes', 'terrain/erosion', 'terrain/rock', 'terrain/sand-rivers-plants', 'terrain/colour', 'terrain/roads-sculpt', 'terrain/import', 'terrain/large-terrains'] },
  { label: 'Node reference', pt: 'Referência dos nodes', pages: ['nodes/index', ...nodes.flatMap((g) => g.pages)], groups: nodes },
  { label: 'Looking at it', pt: 'Ver o terreno', pages: ['view/display', 'view/photo'] },
  { label: 'Real maps', pt: 'Mapas reais', pages: ['maps/sources', 'maps/world', 'maps/usa', 'maps/europe', 'maps/buildings', 'maps/fallbacks', 'maps/own-sources', 'maps/keys'] },
  { label: 'Export and engines', pt: 'Exportação e engines', pages: ['export/formats', 'export/unity-terrain', 'export/unity-city', 'export/unreal', 'export/houdini', 'export/queue', 'about/arcade-road-builder'] },
  { label: 'Projects', pt: 'Projetos', pages: ['projects/history', 'projects/organise', 'projects/library', 'projects/extensions', 'projects/notes'] },
  { label: 'Other Forge apps', pt: 'Outros apps do Forge', pages: ['apps/index'] },
  { label: 'MCP', pt: 'MCP', pages: ['mcp/index', 'mcp/tools'] },
  { label: 'Reference', pt: 'Referência', pages: ['reference/cli'] },
  { label: 'Help', pt: 'Ajuda', pages: ['help/troubleshooting', 'limitations'] },
];
export const pages = ['index', ...groups.flatMap((g) => g.pages)];
/** Written by scripts/docs_reference.py from the feature registry: no TL;DR. The node pages are written too, with one. */
export const generated = ['mcp/tools', 'reference/cli'];
