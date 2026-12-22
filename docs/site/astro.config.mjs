// The documentation site, served by the SIMSDEV Forge site under /<slug>/docs/ (built by its scripts/docs.mjs, or
// from the docs.tar.gz a release publishes). English at the root, Brazilian Portuguese under /pt-br/.
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

const group = (label, pt, directory) => ({
  label, translations: { 'pt-BR': pt }, items: [{ autogenerate: { directory } }],
});

export default defineConfig({
  site: 'https://forge.sims.dev.br',
  base: '/ymirland/docs/',
  trailingSlash: 'always',
  integrations: [starlight({
    title: 'YmirLand',
    favicon: '/brand/app-icon.svg',
    defaultLocale: 'root',
    locales: {
      root: { label: 'English', lang: 'en' },
      'pt-br': { label: 'Português (Brasil)', lang: 'pt-BR' },
    },
    sidebar: [
      { slug: '' },
      group('Getting started', 'Primeiros passos', 'guide'),
      group('Other Forge apps', 'Outros apps do Forge', 'apps'),
      group('MCP', 'MCP', 'mcp'),
      group('Reference', 'Referência', 'reference'),
      { slug: 'limitations' },
    ],
  })],
});
