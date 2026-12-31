// The pages of the documentation, in reading order: the sidebar, the llms.txt list and the checks all follow it.
// This is the only script of docs/site/scripts that is different in each Forge app: prepare.mjs and check-locales.mjs
// come from the forge-boilerplate.
import { readFileSync, writeFileSync } from 'node:fs';

export const app = { name: 'YmirLand', site: 'https://forge.sims.dev.br', base: '/ymirland/docs/' };

/** The node pages by group of the Library, written by scripts/docs_nodes.py. */
export const nodes = JSON.parse(readFileSync(new URL('./nodes.json', import.meta.url), 'utf8'));
export const groups = [
  { label: 'Getting started', pt: 'Primeiros passos', pages: ['guide/install', 'guide/first-project', 'guide/first-map', 'guide/interface', 'guide/app-folder', 'guide/file-format'] },
  { label: 'Video tutorials', pt: 'Tutoriais em vídeo', pages: ['tutorials/index', 'tutorials/mountains', 'tutorials/river', 'tutorials/forest', 'tutorials/canyon', 'tutorials/real-map', 'tutorials/map-to-unity'] },
  { label: 'Real place to Unity, step by step', pt: 'Lugar real na Unity, passo a passo', pages: ['real-place/index', 'real-place/export', 'real-place/import', 'real-place/arcade-roads', 'real-place/edit', 'real-place/play', 'real-place/automate'] },
  { label: 'Building terrain', pt: 'Criar terreno', pages: ['terrain/nodes', 'terrain/landscapes', 'terrain/erosion', 'terrain/rock', 'terrain/sand-rivers-plants', 'terrain/colour', 'terrain/roads-sculpt', 'terrain/import', 'terrain/large-terrains'] },
  { label: 'Node reference', pt: 'Referência dos nodes', pages: ['nodes/index', ...nodes.flatMap((g) => g.pages)], groups: nodes },
  { label: 'Looking at it', pt: 'Ver o terreno', pages: ['view/display', 'view/photo'] },
  { label: 'Real maps', pt: 'Mapas reais', pages: ['maps/sources', 'maps/sizes', 'maps/regions', 'maps/giant-maps', 'maps/land-classes', 'maps/world', 'maps/usa', 'maps/europe', 'maps/buildings', 'maps/fallbacks', 'maps/own-sources', 'maps/keys'] },
  { label: 'Export and engines', pt: 'Exportação e engines', pages: ['export/formats', 'export/unity-terrain', 'export/unity-builder', 'export/unity-city', 'export/unity-streaming', 'export/unity-edit-tiles', 'export/unity-surfaces', 'export/unity-blending', 'export/unreal', 'export/houdini', 'export/queue', 'about/arcade-road-builder'] },
  { label: 'Projects', pt: 'Projetos', pages: ['projects/history', 'projects/organise', 'projects/library', 'projects/extensions', 'projects/notes'] },
  { label: 'Other Forge apps', pt: 'Outros apps do Forge', pages: ['apps/index'] },
  { label: 'MCP', pt: 'MCP', pages: ['mcp/index', 'mcp/tools'] },
  { label: 'Reference', pt: 'Referência', pages: ['reference/cli'] },
  { label: 'Help', pt: 'Ajuda', pages: ['help/troubleshooting', 'limitations'] },
];
export const pages = ['index', ...groups.flatMap((g) => g.pages)];

// What a page does not need. Everything else is an error: see knowledge/product/docs.md.
export const exempt = {
  // Long lists written by scripts/docs_reference.py from the feature registry.
  generated: ['mcp/tools', 'reference/cli'],
  // One page per node: "How to use" instead of "Troubleshooting".
  reference: nodes.flatMap((g) => g.pages),
  // help/troubleshooting is the troubleshooting page itself; tutorials/index and nodes/index only list pages.
  noTroubleshooting: ['index', 'limitations', 'nodes/index', 'tutorials/index', 'help/troubleshooting'],
  noRelated: ['index'],
  // Pages to bring to the style. Remove each one from here when it is done.
  pending: [],
};

const VIDEO = /\[!\[([^\]]*)\]\((\S+)\.jpg\)\]\((\S+)\/([\w-]+)-(en|pt)\.mp4\)/g;
/** A silent clip: a poster that links to an .mp4 with no language in its name. */
const CLIP = /\[!\[([^\]]*)\]\((\S+)\.jpg\)\]\((\S+)\.mp4\)/g;
const MADE = '2026-12-23';

/** A poster that links to an .mp4 becomes a player with subtitles in both languages, and data for search engines. */
export function transform(markdown, { lang, title, description, head }) {
  return markdown.replace(VIDEO, (_, label, poster, folder, name, voice) => {
    const mp4 = folder + '/' + name + '-' + voice + '.mp4';
    const text = (l, ext) => app.base + 'videos/' + name + '-' + l + '.' + ext;
    head.push({ tag: 'script', attrs: { type: 'application/ld+json' }, content: JSON.stringify({ '@context': 'https://schema.org', '@type': 'VideoObject', name: title, description, thumbnailUrl: poster + '.jpg', contentUrl: mp4, uploadDate: MADE, inLanguage: lang === 'pt' ? 'pt-BR' : 'en' }) });
    const track = (l, words) => '<track kind="captions" srclang="' + (l === 'pt' ? 'pt-BR' : 'en') + '" label="' + words + '" src="' + text(l, 'vtt') + '"' + (l === voice ? ' default' : '') + '>';
    return '<figure class="tutorial">\n<video controls playsinline preload="none" width="1920" height="1080" poster="' + poster + '.jpg" aria-label="' + title + '"><source src="' + mp4 + '" type="video/mp4">'
      + track(voice, voice === 'pt' ? 'Português' : 'English') + track(voice === 'pt' ? 'en' : 'pt', voice === 'pt' ? 'English' : 'Português') + '</video>\n<figcaption>'
      + (lang === 'pt' ? 'Baixar: ' : 'Download: ') + '<a href="' + mp4 + '">' + (lang === 'pt' ? 'vídeo' : 'video') + ' (MP4)</a> · <a download href="' + text('en', 'srt') + '">English (SRT)</a> · <a download href="' + text('pt', 'srt') + '">Português (SRT)</a></figcaption>\n</figure>';
  }).replace(CLIP, (_, label, poster, file) => '<figure class="tutorial">\n<video controls muted loop playsinline preload="none" width="1920" height="1080" poster="' + poster + '.jpg" aria-label="' + label + '"><source src="' + file + '.mp4" type="video/mp4"></video>\n<figcaption>' + label + '</figcaption>\n</figure>');
}

/** Writes public/llms.txt, the list of every page for AI assistants. */
export function finish(index) {
  const list = (lang, ids) => ids.map((id) => index.find((p) => p.id === id && p.lang === lang)).map((p) => '- [' + p.title + '](' + p.url + '): ' + p.description).join('\n');
  const intro = index.find((p) => p.id === 'index' && p.lang === 'en');
  writeFileSync('public/llms.txt', '# ' + app.name + '\n\n> ' + intro.description + '\n\n'
    + groups.map((g) => '## ' + g.label + '\n\n' + list('en', g.pages)).join('\n\n')
    + '\n\n## Português (Brasil)\n\n' + list('pt', pages) + '\n');
}
