// Plays one diagram. Time is a parameter: film.seek(ms) puts the whole page at that moment, so each frame is exact.
// diagrams.py writes the moves and photographs the page. Opened by hand, the page plays once.
const stage = document.querySelector('.film');
const all = (s) => [...stage.querySelectorAll(s)];
const IN = 'cubic-bezier(.2,.8,.2,1)', MOVE = 'cubic-bezier(.6,0,.2,1)';

function box(el) {
  const a = stage.getBoundingClientRect(), b = el.getBoundingClientRect();
  return { x: b.left - a.left, y: b.top - a.top, w: b.width, h: b.height };
}

// A path with data-from="sel side" and data-to="sel side" runs between the middles of two sides.
function wire(path) {
  const half = (n) => Math.round(n * 2) / 2;
  if (path.dataset.under) {  // a bracket below a part
    const b = box(stage.querySelector(path.dataset.under)), y = half(b.y + b.h + 5), x = half(b.x);
    path.setAttribute('d', `M${x} ${y}V${y + 8}H${half(b.x + b.w)}V${y}`);
    return;
  }
  const end = (text) => {
    const [, s, side, gap] = text.match(/^(.+) ([lrtb])(?: (\d+))?$/), b = box(stage.querySelector(s)), g = +(gap || 0);
    return { l: [b.x - g, b.y + b.h / 2, -1, 0], r: [b.x + b.w + g, b.y + b.h / 2, 1, 0], t: [b.x + b.w / 2, b.y - g, 0, -1], b: [b.x + b.w / 2, b.y + b.h + g, 0, 1] }[side];
  };
  const a = end(path.dataset.from), b = end(path.dataset.to);
  if (path.dataset.bend === '0') {
    if (a[2]) b[1] = a[1]; else b[0] = a[0];
    path.setAttribute('d', `M${half(a[0])} ${half(a[1])}L${half(b[0])} ${half(b[1])}`);
    return;
  }
  const far = Math.max(Math.abs(a[2] ? b[0] - a[0] : b[1] - a[1]) * .5, 12);
  path.setAttribute('d', `M${half(a[0])} ${half(a[1])}C${half(a[0] + a[2] * far)} ${half(a[1] + a[3] * far)} ${half(b[0] + b[2] * far)} ${half(b[1] + b[3] * far)} ${half(b[0])} ${half(b[1])}`);
}

const moves = [], counts = [], used = new WeakMap();
function add(el, frames, at, ms, easing) {
  const names = Object.keys(Array.isArray(frames) ? frames[0] : frames).filter((n) => n !== 'offset');
  const seen = used.get(el) || new Set();
  // The first move of a property also holds before it starts. A later one must not reach back over it.
  const fill = names.some((n) => seen.has(n)) ? 'forwards' : 'both';
  names.forEach((n) => seen.add(n));
  used.set(el, seen);
  const move = el.animate(frames, { delay: at, duration: Math.max(ms, 1), easing, fill });
  move.pause();
  moves.push(move);
}

const verbs = {
  show(el, at, ms, o) { add(el, { opacity: [0, 1] }, at, ms * .7, 'linear'); add(el, { translate: [`${o.dx || 0}px ${o.dy ?? 8}px`, '0px 0px'] }, at, ms, IN); },
  hide(el, at, ms) { add(el, { opacity: [1, 0] }, at, ms, 'linear'); },
  pop(el, at, ms) { add(el, { opacity: [0, 1] }, at, ms * .4, 'linear'); add(el, { scale: [.6, 1] }, at, ms, IN); },
  press(el, at, ms) { add(el, { scale: [1, .86, 1] }, at, ms, 'ease-in-out'); },
  to(el, at, ms, o) { add(el, o.css, at, ms, o.ease || MOVE); },
  line(el, at, ms) {
    el.setAttribute('pathLength', 1);
    el.style.strokeDasharray = '1 2';
    add(el, { opacity: [0, 1] }, at, 1, 'linear');
    add(el, { strokeDashoffset: [1, 0] }, at, ms, MOVE);
  },
  run(el, at, ms, o) {  // along a path
    el.style.offsetPath = `path("${stage.querySelector(o.on).getAttribute('d')}")`;
    el.style.offsetRotate = '0deg';
    add(el, { opacity: [0, 1] }, at, 80, 'linear');
    add(el, { offsetDistance: ['0%', '100%'] }, at, ms, MOVE);
    add(el, { opacity: [1, 0] }, at + ms - 60, 60, 'linear');
  },
  fly(el, at, ms, o) {  // a copy of `from` travels to `el`, which takes its place
    const from = stage.querySelector(o.from), a = box(from), b = box(el), copy = from.cloneNode(true);
    copy.className = 'copy';
    copy.style.cssText = `left:${a.x}px;top:${a.y + (a.h - b.h) / 2}px;height:${b.h}px;line-height:${b.h}px;`;
    stage.append(copy);
    add(copy, { opacity: [0, 1] }, at, 1, 'linear');
    add(copy, { translate: ['0px 0px', `${b.x - a.x}px ${b.y - a.y - (a.h - b.h) / 2}px`] }, at, ms, MOVE);
    add(copy, { opacity: [1, 0] }, at + ms, 1, 'linear');
    add(el, { opacity: [0, 1] }, at + ms, 1, 'linear');
  },
  type(el, at, ms) {
    const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), texts = [];
    while (walk.nextNode()) texts.push(walk.currentNode);
    const letters = texts.flatMap((t) => {
      const spans = [...t.data].map((c) => Object.assign(document.createElement('span'), { textContent: c }));
      t.replaceWith(...spans);
      return spans;
    });
    letters.forEach((l, k) => add(l, { opacity: [0, 1] }, at + Math.round(ms * k / letters.length), 1, 'linear'));
  },
  count(el, at, ms, o) { counts.push({ el, at, ms, ...o }); },
};

window.film = {
  async ready() {
    await document.fonts.ready;
    await Promise.all([...document.images].map((i) => i.decode()));
    all('path[data-from], path[data-under]').forEach(wire);
    for (const [verb, sel, at, ms, more] of MOVES) {
      const found = all(sel);
      if (!found.length) throw new Error('nothing is called ' + sel);
      found.forEach((el) => verbs[verb](el, at, ms, more));
    }
    this.seek(0);
    return LENGTH;
  },
  // What comes back is the same text for two moments that look the same.
  seek(ms) {
    for (const c of counts) {
      const part = Math.min(Math.max((ms - c.at) / c.ms, 0), 1), n = c.from + (c.to - c.from) * part;
      const text = n.toLocaleString('en', { minimumFractionDigits: c.digits || 0, maximumFractionDigits: c.digits || 0 });
      if (c.el.textContent !== text) c.el.textContent = text;
    }
    return moves.map((m) => { m.currentTime = ms; return m.effect.getComputedTiming().progress ?? '-'; }).join() + counts.map((c) => c.el.textContent).join();
  },
};
if (!navigator.webdriver && location.hash === '#play') {
  film.ready().then(() => { const t0 = performance.now(); (function next() { film.seek(Math.min(performance.now() - t0, LENGTH)); requestAnimationFrame(next); })(); });
}
