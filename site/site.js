// Everything here is a comfort. Without it every page still has all its words, links and commands.
const id = name => document.getElementById('x-' + name);
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const make = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const base = document.documentElement.dataset.base;
const wide = matchMedia('(min-width: 900px)');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const DROP = '<svg class="drop" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3H11V21H6Z"/></svg>';
const CROSS = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 1l8 8M9 1 1 9"/></svg>';

// Small letters without accents, one for one, so that "muoi" finds "Muỗi" and the marks land on the right letters.
const fold = s => [...s].map(c => c.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[đĐ]/, 'd').toLowerCase()[0] ?? c).join('');
const split = s => fold(s).split(/\s+/).filter(Boolean);
/** Where a word of `text` starts with `w`, or -1. */
const starts = (text, w) => {
  for (let i = text.indexOf(w); i >= 0; i = text.indexOf(w, i + 1)) if (!i || /[^a-z0-9]/.test(text[i - 1])) return i;
  return -1;
};
const tell = text => { id('told').textContent = text; };

// ---- Dialogs. The browser keeps the focus inside and gives it back.
const shut = () => $$('dialog[open]').forEach(d => d.close());
/** Shows a part of the page in a dialog, and puts it back when the dialog closes. */
function lend(dialog, part, before = null) {
  const home = part.parentNode;
  dialog.insertBefore(part, before);
  dialog.showModal();
  dialog.addEventListener('close', () => home.append(part), { once: true });
}
document.addEventListener('click', e => { if (e.target.matches('dialog') || e.target.closest('[data-close]')) shut(); });

// ---- The mosquito
function play(box, frames, duration) {
  const img = box.lastElementChild;
  if (calm.matches || img.getAnimations().length) return;
  img.animate(frames.map(([offset, angle]) => ({ offset, transform: `rotate(${angle}deg)` })), duration);
}
const glance = box => play(box, [[0, 0], [.18, 0], [.32, -9], [.5, -9], [.64, 8], [.9, 8], [1, 0]], 1970);

// ---- Docs
const pages = id('pages');
if (pages) {
  const here = $('[aria-current]', pages);
  const filter = $('input', pages);
  const groups = $$('details', pages);
  filter.hidden = false;
  filter.oninput = () => {
    const query = fold(filter.value.trim());
    for (const group of groups) {
      const summary = $('summary', group);
      if (query && !summary.hidden) group.dataset.open = String(group.open);
      if (!query && summary.hidden) group.open = group.dataset.open === 'true';
      summary.hidden = Boolean(query);
      for (const row of $$('li', group)) {
        const link = $('a', row);
        row.hidden = !fold([link.lastChild.textContent, row.dataset.asks, link.pathname].join(' ')).includes(query);
      }
      group.hidden = !$('li:not([hidden])', group);
      if (query) group.open = !group.hidden;
    }
    id('asleep').hidden = Boolean(query);
    $('[role=status]', pages).textContent = groups.every(g => g.hidden) ? 'No guides found.' : '';
  };
  filter.onkeydown = e => {
    if (e.key === 'Enter' && !e.isComposing && filter.value.trim()) $('li:not([hidden]) a', pages)?.click();
  };
  const centre = () => {
    const a = here.getBoundingClientRect(), b = pages.getBoundingClientRect();
    if (a.top < b.top + 50 || a.bottom > b.bottom - 30) pages.scrollTop += a.top - b.top - b.height / 3;
  };
  if (wide.matches) centre();

  const drawer = make('dialog', { id: 'x-drawer', ariaLabel: 'All pages' });
  drawer.innerHTML = '<div class="dh"><b>All pages</b><button type="button" data-close>close</button></div>';
  document.body.append(drawer);
  const menu = id('menu');
  menu.setAttribute('role', 'button');
  menu.setAttribute('aria-haspopup', 'dialog');
  menu.onclick = e => {
    e.preventDefault();
    lend(drawer, pages);
    if (!filter.value) centre();
  };
  menu.onkeydown = e => { if (e.key === ' ') { e.preventDefault(); menu.click(); } };
  wide.addEventListener('change', () => drawer.close());

  const asleep = id('asleep');
  new IntersectionObserver(([e], me) => {
    if (!e.isIntersecting) return;
    me.disconnect();
    play(asleep, [[0, 0], [.38, 0], [.45, -8], [.92, -8], [1, 0]], 1800);
  }, { threshold: .9 }).observe(asleep);
}

if ($('.page')) {
  const toc = $('details.toc');
  if (toc) {
    const summary = $('summary', toc), links = $$('a', toc);
    const progress = $('progress', toc);
    const heads = links.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1))));
    let active = -1;
    const spy = () => {
      const edge = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) + parseFloat(getComputedStyle(heads[0]).scrollMarginTop) + 4;
      const range = document.documentElement.scrollHeight - innerHeight;
      progress.value = scrollY / Math.max(1, range);
      let on = Math.max(0, heads.findLastIndex(h => h.getBoundingClientRect().top <= edge));
      if (range > 0 && scrollY >= range - 4) on = links.length - 1;
      if (active === on) return;
      if (active >= 0) links[active].removeAttribute('aria-current');
      active = on;
      links[on].setAttribute('aria-current', 'location');
      $('.number', summary).textContent = links[on].firstElementChild.textContent;
      $('.title', summary).textContent = links[on].lastElementChild.textContent;
    };
    addEventListener('scroll', spy, { passive: true });
    addEventListener('resize', spy);
    document.fonts.ready.then(spy);
    toc.addEventListener('toggle', () => {
      if (!toc.open) return;
      const list = $('ul', toc), link = links[active];
      list.scrollTop = link ? link.offsetTop - (list.clientHeight - link.offsetHeight) / 2 : 0;
    });
    toc.addEventListener('click', e => {
      const link = e.target.closest('a');
      if (!link || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      toc.open = false;
      const head = heads[links.indexOf(link)];
      head.tabIndex = -1;
      head.focus({ preventScroll: true });
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && toc.open) { toc.open = false; summary.focus({ preventScroll: true }); }
    });
    const outside = e => { if (!toc.contains(e.target)) toc.open = false; };
    document.addEventListener('pointerdown', outside);
    // WebKit can focus <main> between pressing a link and clicking it.
    document.addEventListener('focusin', e => { if (!e.target.contains(toc)) outside(e); });
  }

}

const article = $('article.page, article.item');
if (article) {
  for (const caption of $$('figcaption, .pf > span:last-child', article)) {
    for (const node of [...caption.childNodes]) {
      if (node.nodeType !== Node.TEXT_NODE) continue;
      const parts = node.data.split(/(\b(?:Return|Esc|esc|Tab)\b|[⌘⌥⇧⌃]+[A-Z0-9↵]|↵)/gu);
      if (parts.length > 1) node.replaceWith(...parts.map((text, i) => i % 2 ? make('kbd', { textContent: text }) : text));
    }
  }
  const shortcuts = $$('kbd', article);
  if (shortcuts.length) {
    const names = { '⌘': 'Command', '⌥': 'Option', '⇧': 'Shift', '⌃': 'Control', '↵': 'Return', '⇥': 'Tab', '⌫': 'Delete',
      '←': 'Left', '→': 'Right', '↑': 'Up', '↓': 'Down', '.': 'Period', ',': 'Comma', esc: 'Escape', Esc: 'Escape' };
    for (const key of shortcuts) {
      const chord = make('span', { className: 'chord' });
      const label = key.textContent.replace(/^Return$/, '↵').replace(/^(esc|Escape)$/, 'Esc');
      for (const symbol of label.match(/[⌘⌥⇧⌃]|[^⌘⌥⇧⌃]+/gu) || []) {
        const title = Object.hasOwn(names, symbol) ? names[symbol] : symbol;
        const cap = make('kbd', { title, textContent: symbol });
        cap.dataset.symbol = symbol;
        chord.append(cap);
      }
      key.replaceWith(chord);
    }
    const button = make('button', { type: 'button', className: 'key-names', textContent: 'Key names' });
    button.setAttribute('aria-pressed', 'false');
    button.onclick = () => {
      const show = button.getAttribute('aria-pressed') !== 'true';
      button.setAttribute('aria-pressed', String(show));
      button.textContent = show ? '⌘ Symbols' : 'Key names';
      $$('.chord kbd', article).forEach(k => { k.textContent = show ? k.title : k.dataset.symbol; });
      fit();
    };
    const copy = $('.top .md', article);
    if (copy) copy.before(button);
    else $('.path', article).append(button);
  }

}

// ---- Clips: one plays once when it is in view, without sound. It loads then, and stops when it is out of view.
const clips = new IntersectionObserver(seen => {
  for (const { target: v, isIntersecting } of seen) {
    if (!isIntersecting) { if (!v.paused) { v.pause(); v.waits = true; } }
    else if (v.waits && !calm.matches && !navigator.connection?.saveData) { v.waits = false; v.play().catch(() => {}); }
  }
}, { threshold: .6 });
for (const v of $$('.clip video')) {
  if (v.closest('.item')) storeClip(v);
  else { v.waits = true; clips.observe(v); }
}

// Store demos wait for a tap. Keep the screenshots usable even if neither file plays.
function storeClip(video) {
  const figure = video.closest('.clip');
  const sources = $$('source', video);
  const failed = new Set();
  // With an explicit src, network and decoding failures both reach the video.
  video.addEventListener('error', () => {
    if (video.error?.code === 1) return;
    const broken = video.currentSrc || video.src;
    if (failed.has(broken)) return;
    failed.add(broken);
    const backup = sources.find(s => !failed.has(s.src));
    if (backup) {
      video.src = backup.src;
      video.play().catch(() => {});
      return;
    }
    if (document.activeElement === video) $('.reel ul', figure.parentElement).focus();
    figure.hidden = true;
  });
  if (!sources.length) return;

  const phone = matchMedia(sources[0].media);
  const small = $('picture source', figure).srcset;
  const large = $('picture img', figure).src;
  function preferSize() {
    video.poster = phone.matches ? small : large;
    if (failed.size || !video.paused || video.currentTime) return;
    // load() can override preload="none" before the first user gesture.
    video.src = sources[phone.matches ? 0 : 1].src;
  }
  phone.addEventListener('change', preferSize);
  preferSize();
}

// ---- Code: copy, and wrap when a line is longer than the box
function fit() {
  for (const box of $$('.code')) {
    const pre = $('pre', box), over = pre.scrollWidth > pre.clientWidth + 1;
    $('.wrap', box).hidden = !over && !box.classList.contains('wraps');
    over ? pre.tabIndex = 0 : pre.removeAttribute('tabindex');
  }
}
fit();
document.fonts.ready.then(fit);
addEventListener('resize', fit);

async function copy(button, text) {
  button.dataset.word ??= button.textContent;
  let ok = true;
  try {
    // Safari wants the write inside the tap, so a text that still has to come is handed over as a promise.
    if (typeof text === 'string') await navigator.clipboard.writeText(text);
    else await navigator.clipboard.write([new ClipboardItem({ 'text/plain': text.then(t => new Blob([t], { type: 'text/plain' })) })]);
  } catch { ok = false; }
  button.style.minWidth = button.offsetWidth + 'px';
  button.textContent = ok ? 'copied' : 'not copied';
  tell(ok ? 'Copied' : 'Not copied');
  clearTimeout(button.timer);
  button.timer = setTimeout(() => { button.textContent = button.dataset.word; tell(''); }, 1800);
}
document.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.matches('.copy')) copy(b, b.dataset.line ?? $('pre', b.closest('.code')).textContent);
  if (b.matches('.md')) copy(b, fetch(b.dataset.from).then(r => r.ok ? r.text() : Promise.reject(r.status)));
  if (b.matches('.wrap')) { b.setAttribute('aria-pressed', b.closest('.code').classList.toggle('wraps')); fit(); }
});

// ---- Search over every page and heading. The list arrives when somebody asks for it.
const seek = id('search'), q = id('q'), hits = id('hits');
let entries, pick = 0, found = [];
async function load() {
  const index = await (await fetch(base + 'search.json')).json();
  // A browser may still keep a list from before `more` and `about` were in it.
  entries = index.flatMap(([at, title, asks, group, heads, more = '', about = '']) => [
    { to: at, title, sub: asks, group, T: fold(title), S: fold(asks + ' ' + group), W: fold(more), D: fold(about) },
    ...heads.map(([part, text]) => ({ to: `${at}#${part}`, title: text, sub: 'in ' + title, head: true, T: fold(text), S: fold(title), W: '', D: '' })),
  ]);
}
function look() {
  shut();
  q.value = '';
  seek.showModal();
  q.focus();
  if (entries) return find();
  load().then(find, () => { id('said').textContent = 'The search did not load'; });
}
function score(e, words) {
  let sum = e.head ? 0 : 1;
  for (const w of words) {
    const at = starts(e.T, w);
    if (at === 0) sum += 9;
    else if (at > 0) sum += 6;
    else if (starts(e.S, w) >= 0 && (!e.head || sum)) sum += e.head ? 1 : 2;
    else if (starts(e.W, w) >= 0) sum += 1;
    else if (starts(e.D, w) >= 0) sum += .5;
    else return 0;
  }
  return sum + (e.T === words.join(' ') ? 9 : 0);
}
function lit(text, words) {
  const folded = fold(text), on = Array(text.length).fill(false), out = make('b');
  for (const w of words) { const i = starts(folded, w); if (i >= 0) on.fill(true, i, i + w.length); }
  for (let i = 0, j; i < text.length; i = j) {
    for (j = i; j < text.length && on[j] === on[i]; j++);
    out.append(on[i] ? make('mark', { textContent: text.slice(i, j) }) : text.slice(i, j));
  }
  return out;
}
function find() {
  if (!entries) return;
  const words = split(q.value);
  found = words.length
    ? entries.map(e => ({ e, s: score(e, words) })).filter(x => x.s).sort((a, b) => b.s - a.s).slice(0, 24).map(x => x.e)
    : entries.filter(e => !e.head && e.group !== 'Store');
  hits.replaceChildren(...found.map((e, i) => {
    const li = make('li', { role: 'option', id: 'x-hit-' + i });
    li.innerHTML = DROP;
    li.append(lit(e.title, words), make('small', { textContent: e.sub }));
    return li;
  }));
  const none = !found.length, nohit = id('nohit');
  if (none && nohit.hidden) glance($('.fly', nohit));
  nohit.hidden = !none;
  hits.hidden = none;
  id('said').textContent = !words.length ? '' : none ? 'No matching pages' : found.length + (found.length === 1 ? ' result' : ' results');
  aim(0);
  hits.scrollTop = 0;
}
function aim(i) {
  pick = i;
  [...hits.children].forEach((li, k) => li.setAttribute('aria-selected', k === i));
  const li = hits.children[i];
  if (!li) return q.removeAttribute('aria-activedescendant');
  q.setAttribute('aria-activedescendant', li.id);
  li.scrollIntoView({ block: 'nearest' });
}
const open = i => { const to = base + found[i].to.slice(1); shut(); location.href = to; };
id('find').onclick = look;
q.oninput = find;
q.onkeydown = e => {
  const step = { ArrowDown: 1, ArrowUp: found.length - 1 }[e.key];
  if (step !== undefined) { e.preventDefault(); if (found.length) aim((pick + step) % found.length); }
  if (e.key === 'Enter' && found.length && !e.isComposing) { e.preventDefault(); open(pick); }
};
hits.onclick = e => { const li = e.target.closest('li'); if (li) open([...hits.children].indexOf(li)); };
document.addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); return seek.open ? seek.close() : look(); }
  if (e.key === '/' && !e.metaKey && !e.ctrlKey && !e.target.matches('input[type=search]') && !$('dialog[open]')) { e.preventDefault(); id('sq') ? id('sq').focus() : look(); }
});

// ---- Store. What is chosen stands in the address: /store/?category=fun&touches=network&sort=name&q=type
const SHELF = 'muoi-shelf', shelf = id('shelf');
try { if (id('back')) id('back').search = sessionStorage.getItem(SHELF) ?? ''; } catch {}
if (shelf) {
  const PART = 48;
  const LISTS = { category: ['developer', 'system', 'writing', 'web', 'fun', 'more'], touches: ['nothing', 'network', 'files', 'programs'], sort: ['newest', 'updated', 'name'] };
  const cards = id('cards'), yours = $('.yours', cards), sq = id('sq'), filter = id('filter'), sheet = id('sheet');
  const all = $$('li[data-title]', cards).map(li => {
    const { title, category, uses, words, author, added, updated } = li.dataset;
    return { li, title, category, uses: uses.split(' ').filter(Boolean), added, updated, text: fold([title, $('.line', li).textContent, author, category, words].join(' ')) };
  });
  const day = s => { const [y, m, d] = s.split('-'); return `${+d} ${'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')[m - 1]} ${y}`; };
  const fits = {
    category: (d, v) => d.category === v,
    touches: (d, v) => v === 'nothing' ? !d.uses.length : d.uses.includes(v),
  };
  let now, shown = history.state?.shown ?? PART, typed = 0;

  const read = () => {
    const p = new URLSearchParams(location.search), one = k => LISTS[k].includes(p.get(k)) ? p.get(k) : '';
    return { category: one('category'), touches: one('touches'), sort: one('sort') || 'newest', q: p.get('q') ?? '' };
  };
  const write = s => {
    const p = new URLSearchParams();
    for (const k of ['category', 'touches']) if (s[k]) p.set(k, s[k]);
    if (s.sort !== 'newest') p.set('sort', s.sort);
    if (s.q.trim()) p.set('q', s.q.trim());
    return p.size ?? [...p].length ? '?' + p : '';
  };

  for (const set of $$('fieldset', id('filters'))) {
    const k = set.dataset.of;
    set.append(...['', ...LISTS[k]].map(v => {
      const label = make('label');
      label.innerHTML = DROP;
      label.append(make('input', { type: 'radio', name: k, value: v }), make('span', { textContent: v || (k === 'category' ? 'all' : 'anything') }), make('b'));
      return label;
    }));
  }

  function draw() {
    now = read();
    const chosen = ['category', 'touches'].filter(k => now[k]), words = split(now.q);
    const list = skip => all.filter(d => ['category', 'touches'].every(k => k === skip || !now[k] || fits[k](d, now[k])) && words.every(w => starts(d.text, w) >= 0));
    const some = list().sort((a, b) => (now.sort === 'updated' ? b.updated.localeCompare(a.updated) : now.sort === 'newest' ? b.added.localeCompare(a.added) : 0)
      || a.title.localeCompare(b.title, 'en', { numeric: true }));

    for (const set of $$('fieldset', id('filters'))) {
      const k = set.dataset.of, rest = list(k);
      for (const label of $$('label', set)) {
        const input = $('input', label), v = input.value, n = v ? rest.filter(d => fits[k](d, v)).length : rest.length;
        input.checked = v === now[k];
        label.hidden = !!v && v !== now[k] && !all.some(d => fits[k](d, v));
        $('b', label).textContent = n;
      }
    }
    if (sq.value.trim() !== now.q) sq.value = now.q;
    $(`input[value=${now.sort}]`, id('sort')).checked = true;
    const badge = $('b', filter);
    badge.hidden = !chosen.length;
    badge.textContent = chosen.length;
    filter.ariaLabel = chosen.length ? `Filter, ${chosen.length} active` : 'Filter';
    const total = `${all.length} extension${all.length === 1 ? '' : 's'}`;
    id('count').textContent = chosen.length || words.length ? `${some.length} of ${total}` : total;
    id('done').textContent = `Show ${some.length} result${some.length === 1 ? '' : 's'}`;
    id('chips').replaceChildren(...chosen.map(k => {
      const text = (k === 'touches' ? 'touches ' : '') + now[k], b = make('button', { type: 'button', textContent: text, ariaLabel: `Remove ${text}` });
      b.insertAdjacentHTML('beforeend', CROSS);
      b.onclick = () => { change({ [k]: '' }); ($('button', id('chips')) ?? filter).focus(); };
      return b;
    }));

    const part = some.slice(0, shown), left = some.length - part.length, none = id('none');
    part.forEach(d => { $('.when', d.li).textContent = now.sort === 'updated' ? 'updated ' + day(d.updated) : 'added ' + day(d.added); });
    cards.replaceChildren(...part.map(d => d.li), ...(left ? [] : [yours]));
    cards.hidden = !some.length;
    id('more').hidden = !left;
    id('more').textContent = `Show ${Math.min(PART, left)} more (${left} remaining)`;
    if (!some.length && none.hidden) glance($('.fly', none));
    none.hidden = !!some.length;
    try { sessionStorage.setItem(SHELF, location.search); } catch {}
  }

  /** A choice is a step that Back undoes. Typing a word is one step, not one for each letter. */
  function change(what, typing) {
    const to = write({ ...now, q: sq.value, ...what });
    if (to === write(now)) return;
    const same = typing && Date.now() - typed < 1500;
    typed = typing ? Date.now() : 0;
    shown = PART;
    history[same ? 'replaceState' : 'pushState'](null, '', location.pathname + to);
    draw();
    const top = id('results').getBoundingClientRect().top;
    if (top < 0) scrollBy(0, top - $('.bar').offsetHeight - (wide.matches ? 70 : 124));
  }
  const wipe = () => { sq.value = ''; change({ category: '', touches: '', q: '' }); };

  id('filters').onchange = e => change({ [e.target.name]: e.target.value });
  id('filters').onsubmit = e => e.preventDefault();
  id('sort').onchange = e => change({ sort: e.target.value });
  sq.oninput = () => change({}, true);
  sq.onkeydown = e => {
    if (e.key === 'Escape' && sq.value) { e.preventDefault(); sq.value = ''; change({}, true); }
    if (e.key === 'Enter') sq.blur();
  };
  filter.onclick = () => lend(sheet, id('filters'), $('.df', sheet));
  wide.addEventListener('change', () => sheet.close());
  id('wipe').onclick = wipe;
  id('clear').onclick = () => { wipe(); sq.focus(); };
  id('more').onclick = () => {
    const first = shown;
    shown += PART;
    history.replaceState({ shown }, '');
    draw();
    $('a', cards.children[first]).focus({ preventScroll: true });
  };
  addEventListener('popstate', () => { typed = 0; shown = history.state?.shown ?? PART; draw(); });
  draw();
}
