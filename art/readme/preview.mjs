// node preview.mjs <folder>   Shows the README of the repository the way GitHub does, as light.html and dark.html in <folder>, and names pictures and links that lead nowhere.
// First: npm install --prefix <folder> marked github-markdown-css
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'; import { join, resolve } from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const folder = process.argv[2]; if (!folder) { console.error('usage: node preview.mjs <folder>'); process.exit(1); }
const root = fileURLToPath(new URL('../../', import.meta.url)), media = join(root, 'docs/media'), modules = resolve(folder, 'node_modules');
const { marked } = await import(pathToFileURL(join(modules, 'marked/lib/marked.esm.js'))), page = readFileSync(join(root, 'README.md'), 'utf8');
const used = [...new Set([...page.matchAll(/docs\/media\/([\w.-]+)/g)].map(m => m[1]))], there = readdirSync(media).filter(n => !n.startsWith('.'));
console.log('named but not there:', used.filter(n => !there.includes(n)).join(' ') || 'none'); console.log('there but not named:', there.filter(n => !used.includes(n)).join(' ') || 'none');
console.log('all media:', (there.reduce((s, n) => s + statSync(join(media, n)).size, 0) / 1e6).toFixed(2), 'MB');
const ids = new Set(), html = marked.parse(page, { gfm: true }).replace(/<(h[1-6])>([\s\S]*?)<\/\1>/g, (_, h, t) => { const id = t.replace(/<[^>]+>/g, '').toLowerCase().replace(/[^\p{L}\p{N} _-]/gu, '').replace(/ /g, '-'); ids.add(id); return `<${h} id="${id}">${t}</${h}>`; });
for (const [, to] of page.matchAll(/\]\(([^)\s]+)\)/g)) if (to.startsWith('#') ? !ids.has(to.slice(1)) : !/^[a-z]+:/.test(to) && !existsSync(join(root, to.split('#')[0]))) console.log('dead link:', to);
for (const theme of ['light', 'dark']) { const css = readFileSync(join(modules, `github-markdown-css/github-markdown-${theme}.css`), 'utf8'), [line, ground] = theme === 'dark' ? ['#3d444d', '#0d1117'] : ['#d1d9e0', '#fff'];
  writeFileSync(join(folder, `${theme}.html`), `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><base href="${pathToFileURL(root)}"><title>Muỗi README, ${theme}</title><style>${css}
body{margin:0;background:${ground};color-scheme:${theme}}.markdown-body{max-width:830px;margin:24px auto;padding:32px;border:1px solid ${line};border-radius:6px}.markdown-body table{display:block;width:max-content;max-width:100%;overflow:auto}@media(max-width:500px){.markdown-body{margin:0;border:0;padding:16px}}</style><article class="markdown-body">${html}</article></html>`); }
