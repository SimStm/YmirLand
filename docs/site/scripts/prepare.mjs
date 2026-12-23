// Turns the Markdown pages (English at the root, Brazilian Portuguese in pt-BR/) into Starlight content under the
// git-ignored src/content/docs/. Adapts headings with {#id}, ::: info / ::: warning callouts, relative links and
// tutorial videos (a poster that links to an .mp4), and points the Portuguese pages at the Portuguese screenshots
// (public/images/ui-pt/<name>.png) when one exists. The first paragraph becomes the description of the page and the
// numbered list under "TL;DR" its HowTo data for search engines. Also writes public/llms.txt.
import fs from 'node:fs';
import path from 'node:path';
import { groups, pages, generated } from './pages.mjs';

const site = 'https://forge.sims.dev.br';
const base = '/ymirland/docs/';
const output = 'src/content/docs';
const VIDEO = /\[!\[([^\]]*)\]\((\S+)\.jpg\)\]\((\S+)\/([\w-]+)-(en|pt)\.mp4\)/g;
const MADE = '2026-12-23';
const plain = (text) => text.replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*`]/g, '').replace(/\s+/g, ' ').trim();

/** Whole sentences of the first paragraph, at most 160 characters. */
function describe(body) {
  const first = plain(body.split('\n\n').find((p) => p.trim() && !/^[#![|:<-]/.test(p.trim())) ?? '');
  let out = '';
  for (const s of first.match(/.+?[.!?:](?=\s|$)|.+$/g) ?? []) {
    if ((out + s).length > 160) break;
    out += s;
  }
  return (out || first.slice(0, 157).replace(/\s\S*$/, '') + '…').trim().replace(/:$/, '.');
}
const ld = (data) => ({ tag: 'script', attrs: { type: 'application/ld+json' }, content: JSON.stringify({ '@context': 'https://schema.org', ...data }) });

fs.rmSync(output, { recursive: true, force: true });
const index = [];
for (const locale of ['', 'pt-BR']) {
  const lang = locale ? 'pt' : 'en';
  const prefix = locale ? 'pt-br/' : '';
  for (const id of pages) {
    const file = id + '.md';
    const source = fs.readFileSync(path.join(locale || '.', file), 'utf8').replaceAll('\r\n', '\n');
    const title = source.match(/^# (.+)$/m)?.[1];
    if (!title) throw Error('Missing page title in ' + file);
    const raw = source.replace(/^# .+\n/m, '');
    const description = describe(raw);
    const url = site + base + prefix + id.replace(/(^|\/)index$/, '$1').replace(/([^/])$/, '$1/');
    const head = [];
    const steps = raw.split(/^## TL;DR$/m)[1]?.split(/^## /m)[0].match(/^\d+\. .+$/gm);
    if (steps) head.push(ld({ '@type': 'HowTo', name: title, description, inLanguage: locale || 'en', step: steps.map((s, i) => ({ '@type': 'HowToStep', position: i + 1, text: plain(s.replace(/^\d+\. /, '')) })) }));
    const body = raw
      .replace(/^::: (info|warning)(?: (.+))?$/gm, (_, kind, label) =>
        ':::' + (kind === 'info' ? 'tip' : 'caution') + (label ? '[' + label + ']' : ''))
      .replace(/^(##+ .+?) \{#([^}]+)\}$/gm, (_, h, anchor) => '<a id="' + anchor + '"></a>\n\n' + h)
      .replace(VIDEO, (_, label, poster, folder, name, voice) => {
        const mp4 = folder + '/' + name + '-' + voice + '.mp4';
        const text = (l, ext) => base + 'videos/' + name + '-' + l + '.' + ext;
        head.push(ld({ '@type': 'VideoObject', name: title, description, thumbnailUrl: poster + '.jpg', contentUrl: mp4, uploadDate: MADE, inLanguage: locale || 'en' }));
        const track = (l, words) => '<track kind="captions" srclang="' + (l === 'pt' ? 'pt-BR' : 'en') + '" label="' + words + '" src="' + text(l, 'vtt') + '"' + (l === voice ? ' default' : '') + '>';
        return '<figure class="tutorial">\n<video controls playsinline preload="none" width="1920" height="1080" poster="' + poster + '.jpg" aria-label="' + title + '"><source src="' + mp4 + '" type="video/mp4">'
          + track(voice, voice === 'pt' ? 'Português' : 'English') + track(voice === 'pt' ? 'en' : 'pt', voice === 'pt' ? 'English' : 'Português') + '</video>\n<figcaption>'
          + (lang === 'pt' ? 'Baixar: ' : 'Download: ') + '<a href="' + mp4 + '">' + (lang === 'pt' ? 'vídeo' : 'video') + ' (MP4)</a> · <a download href="' + text('en', 'srt') + '">English (SRT)</a> · <a download href="' + text('pt', 'srt') + '">Português (SRT)</a></figcaption>\n</figure>';
      })
      .replace(/\]\(([^)\s]+)\)/g, (match, link) => {
        if (/^(?:#|[a-z]+:|\/\/)/i.test(link)) return match;
        if (link.startsWith('/images/') || link.startsWith('/videos/')) {
          let asset = link;
          const pt = link.replace('/images/ui/', '/images/ui-pt/');
          if (locale && pt !== link && fs.existsSync(path.join('public', pt))) asset = pt;
          return '](' + base + asset.slice(1) + ')';
        }
        const [target, hash] = link.split('#');
        const route = path.posix.resolve('/', path.posix.dirname(file), target)
          .replace(/\.md$/, '').replace(/\/index$/, '/').replace(/^\//, '').replace(/\/?$/, '/');
        return '](' + base + prefix + route + (hash ? '#' + hash : '') + ')';
      });
    const dest = path.join(output, prefix, file);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.writeFileSync(dest, '---\n' + JSON.stringify({ title, description, head }) + '\n---\n' + body);
    index.push({ id, lang, title, description, url });
  }
}
const list = (lang, ids) => ids.map((id) => index.find((p) => p.id === id && p.lang === lang)).map((p) => '- [' + p.title + '](' + p.url + '): ' + p.description).join('\n');
const intro = index.find((p) => p.id === 'index' && p.lang === 'en');
fs.writeFileSync('public/llms.txt', '# YmirLand\n\n> ' + intro.description + '\n\n'
  + groups.map((g) => '## ' + g.label + '\n\n' + list('en', g.pages)).join('\n\n')
  + '\n\n## Português (Brasil)\n\n' + list('pt', pages) + '\n');
console.log('prepare: ' + index.length + ' pages, ' + generated.length * 2 + ' of them generated');
