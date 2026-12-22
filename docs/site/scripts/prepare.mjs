// Turns the Markdown pages (English at the root, Brazilian Portuguese in pt-BR/) into Starlight content under the
// git-ignored src/content/docs/. Adapts headings with {#id}, ::: info / ::: warning callouts and relative links, and
// points the Portuguese pages at the Portuguese screenshots (public/images/ui-pt/<name>.png) when one exists.
import fs from 'node:fs';
import path from 'node:path';

const base = '/ymirland/docs/';
const output = 'src/content/docs';
const sections = ['guide', 'apps', 'mcp', 'reference'];
// Sidebar order inside a section (the rest follows, alphabetically): the guide reads as a path.
const order = ['guide/install.md', 'guide/first-project.md', 'guide/nodes.md', 'guide/interface.md', 'guide/app-folder.md',
  'guide/file-format.md', 'mcp/index.md', 'mcp/tools.md'];
fs.rmSync(output, { recursive: true, force: true });
for (const locale of ['', 'pt-BR']) {
  const prefix = locale ? 'pt-br/' : '';
  const files = ['index.md', 'limitations.md'];
  for (const section of sections) {
    for (const file of fs.readdirSync(path.join(locale || '.', section))) {
      if (file.endsWith('.md')) files.push(section + '/' + file);
    }
  }
  for (const file of files) {
    const source = fs.readFileSync(path.join(locale || '.', file), 'utf8').replaceAll('\r\n', '\n');
    const title = source.match(/^# (.+)$/m)?.[1];
    if (!title) throw Error('Missing page title in ' + file);
    const body = source.replace(/^# .+\n/m, '')
      .replace(/^::: (info|warning)(?: (.+))?$/gm, (_, kind, label) =>
        ':::' + (kind === 'info' ? 'note' : 'caution') + (label ? '[' + label + ']' : ''))
      .replace(/^(##+ .+?) \{#([^}]+)\}$/gm, (_, h, id) => '<a id="' + id + '"></a>\n\n' + h)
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
      })
      .replace(/<video src="\/videos\//g, '<video src="' + base + 'videos/');
    const dest = path.join(output, prefix, file);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    const rank = order.indexOf(file);
    const sidebar = rank < 0 ? '' : 'sidebar:\n  order: ' + (rank + 1) + '\n';
    fs.writeFileSync(dest, '---\ntitle: ' + JSON.stringify(title) + '\n' + sidebar + '---\n' + body);
  }
}
