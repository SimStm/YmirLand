// The documentation site, served by the SIMSDEV Forge site under /<slug>/docs/ (built by its scripts/docs.mjs, or
// from the docs.tar.gz a release publishes). English at the root, Brazilian Portuguese under /pt-br/.
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

import { groups } from './scripts/pages.mjs';

const slug = (id) => id.replace(/(^|\/)index$/, '');
const entry = (g) => ({ label: g.label, translations: { 'pt-BR': g.pt } });
const links = (ids) => ids.map((id) => ({ slug: slug(id) }));

export default defineConfig({
  site: 'https://forge.sims.dev.br',
  base: '/ymirland/docs/',
  trailingSlash: 'always',
  integrations: [starlight({
    title: 'YmirLand',
    favicon: '/brand/app-icon.svg',
    logo: { src: './public/brand/app-icon.svg', alt: '' },
    social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/SimStm/YmirLand' }, { icon: 'external', label: 'SIMSDEV Forge', href: 'https://forge.sims.dev.br/ymirland/' }],
    tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 3 },
    defaultLocale: 'root',
    locales: {
      root: { label: 'English', lang: 'en' },
      'pt-br': { label: 'Português (Brasil)', lang: 'pt-BR' },
    },
    customCss: ['./src/styles/docs.css'],
    sidebar: [
      { slug: '' },
      // The node pages are many: one closed group for each group of the Library.
      ...groups.map((g) => ({ ...entry(g), ...(g.groups && { collapsed: true }), items: g.groups
        ? [...links([g.pages[0]]), ...g.groups.map((n) => ({ ...entry(n), collapsed: true, items: links(n.pages) }))]
        : links(g.pages) })),
    ],
  })],
});
