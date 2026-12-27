// Fails when the English pages (site root) and the Brazilian Portuguese pages (pt-BR/) differ:
// the same files must exist in both, with the same number of headings per level, code blocks, steps and images. Also
// fails on a page missing from scripts/pages.mjs, a hand-written page without a TL;DR or related pages, sections out of
// order (TL;DR first, troubleshooting and related pages last), and a broken link or anchor.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { pages as listed, generated } from './pages.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SKIP = new Set(['src', '.astro', 'dist', 'node_modules', 'public', 'scripts', 'pt-BR']);

function pages(dir, rel = '') {
    const out = [];
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
        if (e.isDirectory()) {
            if (!rel && SKIP.has(e.name)) continue;
            out.push(...pages(path.join(dir, e.name), path.join(rel, e.name)));
        } else if (e.name.endsWith('.md') && !(rel === '' && e.name === 'README.md')) {
            out.push(path.join(rel, e.name).replaceAll('\\', '/'));
        }
    }
    return out.sort();
}

function shape(file) {
    const text = fs.readFileSync(file, 'utf8');
    let fence = false;
    const s = { h2: 0, h3: 0, code: 0, steps: 0, rows: 0, images: [] };
    for (const line of text.split('\n')) {
        if (/^\s*```/.test(line)) {
            if (!fence) s.code++;
            fence = !fence;
            continue;
        }
        if (fence) continue;
        if (/^## /.test(line)) s.h2++;
        if (/^### /.test(line)) s.h3++;
        if (/^\d+\. /.test(line)) s.steps++;
        if (/^\|/.test(line)) s.rows++;
        for (const m of line.matchAll(/!\[[^\]]*\]\(([^)\s]+)/g)) s.images.push(m[1].replace(/-(en|pt)\.jpg$/, '.jpg'));
    }
    return s;
}

const en = pages(root);
const ptDir = path.join(root, 'pt-BR');
const pt = fs.existsSync(ptDir) ? pages(ptDir) : [];
const problems = [];
for (const f of en) if (!pt.includes(f)) problems.push(`missing pt-BR/${f}`);
for (const f of pt) if (!en.includes(f)) problems.push(`pt-BR/${f} has no English page`);
for (const f of en.filter((x) => pt.includes(x))) {
    const a = shape(path.join(root, f));
    const b = shape(path.join(ptDir, f));
    for (const k of ['h2', 'h3', 'code', 'steps', 'rows']) if (a[k] !== b[k]) problems.push(`${f}: ${k} ${a[k]} (en) vs ${b[k]} (pt-BR)`);
    if (a.images.join('|') !== b.images.join('|')) problems.push(`${f}: images differ between en and pt-BR`);
}
for (const f of en) if (!listed.includes(f.slice(0, -3))) problems.push(`${f} is not in scripts/pages.mjs`);
for (const f of listed) if (!en.includes(f + '.md')) problems.push(`scripts/pages.mjs lists ${f}, which does not exist`);
for (const [dir, files] of [[root, en], [ptDir, pt]]) {
    const text = new Map(files.map((f) => [f, fs.readFileSync(path.join(dir, f), 'utf8')]));
    for (const [f, body] of text) {
        const where = path.relative(root, path.join(dir, f)).replaceAll('\\', '/');
        if (!generated.includes(f.slice(0, -3)) && !/^## TL;DR\r?$/m.test(body)) problems.push(`${where} has no "## TL;DR"`);
        const heads = [...body.matchAll(/^## (.+?)\r?$/gm)].map((m) => m[1].replace(/\s*\{#.*\}$/, ''));
        const last = heads.length - 1;
        const related = heads.findIndex((h) => h === 'Related' || h === 'Veja também');
        const trouble = heads.findIndex((h) => h === 'Troubleshooting' || h === 'Resolução de problemas');
        if (heads.includes('TL;DR') && heads[0] !== 'TL;DR') problems.push(`${where}: "TL;DR" must be the first section`);
        if (related >= 0 && related !== last) problems.push(`${where}: "${heads[related]}" must be the last section`);
        if (trouble >= 0 && trouble !== (related >= 0 ? last - 1 : last)) problems.push(`${where}: "${heads[trouble]}" must come right before the related pages`);
        if (related < 0 && f !== 'index.md' && !generated.includes(f.slice(0, -3))) problems.push(`${where} has no related pages at the end`);
        for (const m of body.matchAll(/\]\(([^)\s]+)\)/g)) {
            if (/^([a-z]+:|\/\/)/i.test(m[1])) continue;
            if (m[1].startsWith('/')) {
                if (!fs.existsSync(path.join(root, 'public', m[1]))) problems.push(`${where}: missing file ${m[1]}`);
                continue;
            }
            const [target, anchor] = m[1].split('#');
            const to = target ? path.posix.join(path.posix.dirname(f), target) : f;
            if (!text.has(to)) problems.push(`${where}: broken link ${m[1]}`);
            else if (anchor && !text.get(to).includes(`{#${anchor}}`)) problems.push(`${where}: no anchor ${m[1]}`);
        }
    }
}
if (problems.length) {
    console.error(`check-locales: ${problems.length} problem(s)\n  ` + problems.join('\n  '));
    process.exit(1);
}
console.log(`check-locales: ${en.length} pages in both locales, same structure`);
