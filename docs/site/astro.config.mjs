// The documentation site, served by the SIMSDEV Forge site under /<slug>/docs/ (built by its scripts/docs.mjs, or
// from the docs.tar.gz a release publishes). English at the root, Brazilian Portuguese under /pt-br/.
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

import { groups } from './scripts/pages.mjs';

const slug = (id) => id.replace(/(^|\/)index$/, '');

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
    customCss: ['./src/styles/docs.css'],
    sidebar: [
      { slug: '' },
      ...groups.map((g) => ({ label: g.label, translations: { 'pt-BR': g.pt }, items: g.pages.map((id) => ({ slug: slug(id) })) })),
    ],
  })],
});
