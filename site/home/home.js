// Home only, after site.js. Without it the page has all its words, links and pictures, and nothing moves.
{
  const home = $('.home'), speaker = $('#sound');

  // ---- Sound: the app's own, and only after the visitor did something. They load then, each one once.
  const on = () => speaker.getAttribute('aria-pressed') === 'true';
  const voices = new Set(), waves = {};
  let ctx, moved = -1e9, sounded = -1e9, take = 0;
  const wave = name => waves[name] ??= fetch(`${base}assets/sounds/${name}.wav`)
    .then(r => r.ok ? r.arrayBuffer() : Promise.reject(r.status)).catch(e => { delete waves[name]; throw e; });
  const ready = {};
  const decoded = name => ready[name] ??= wave(name).then(b => ctx.decodeAudioData(b)).catch(e => { delete ready[name]; throw e; });
  function wake() {
    ctx ??= new AudioContext({ latencyHint: 'interactive' });
    return ctx.state === 'running' ? null : ctx.resume();
  }
  function voice(buffer, when = 0) {
    const v = ctx.createBufferSource();
    v.buffer = buffer;
    v.connect(ctx.destination);
    v.onended = () => voices.delete(v);
    voices.add(v);
    v.start(when);
  }
  const hush = () => { voices.forEach(v => v.stop()); voices.clear(); };
  function cue(name) {
    if (!on()) return;
    const now = performance.now();
    if (name === 'move') {  // a held key gets a softer sound, and not one for every step
      const held = now - moved < 140;
      moved = now;
      if (held && now - sounded < 90) return;
      sounded = now;
      name = held ? 'held' : 'move' + ((take = (take + 1) % 3) + 1);
    }
    wake();
    // A sound that comes long after the key is worse than none.
    decoded(name).then(b => { if (on() && performance.now() - now < 300) voice(b); }, () => {});
  }
  function setSound(yes) {
    speaker.setAttribute('aria-pressed', String(yes));
    speaker.title = yes ? 'Sound on' : 'Sound off';
    if (!yes) hush();
  }
  try { setSound(localStorage.getItem('sound') !== 'off'); } catch { setSound(true); }
  speaker.onclick = () => {
    setSound(!on());
    cue('show');
    try { if (on()) localStorage.removeItem('sound'); else localStorage.setItem('sound', 'off'); } catch {}
  };
  const first = ['pointerdown', 'keydown'];
  const fetchAll = () => {
    first.forEach(e => removeEventListener(e, fetchAll, true));
    if (on()) ['move1', 'move2', 'move3', 'held', 'show', 'open', 'turn', 'done', 'no'].forEach(n => wave(n).catch(() => {}));
  };
  first.forEach(e => addEventListener(e, fetchAll, true));

  // ---- The launcher in its three looks
  const looks = $$('.looks button'), shots = $$('.capture img'), capture = $('.capture');
  looks.forEach((b, i) => {
    b.onclick = () => {
      endFilm();
      looks.forEach((l, k) => { l.setAttribute('aria-pressed', String(k === i)); shots[k].hidden = k !== i; });
      cue('turn');
    };
  });
  addEventListener('load', () => shots.forEach(s => { s.loading = 'eager'; }));
  // Arrow keys scroll the picture where it is wider than the page.
  new ResizeObserver(() => {
    if (capture.scrollWidth > capture.clientWidth + 1) capture.tabIndex = 0;
    else capture.removeAttribute('tabindex');
  }).observe(capture);

  // ---- The opening, in the app's own times
  const film = $('.film'), set = $('.set'), strap = $('.strap path'), field = $('.field'), found = $('.found');
  const letters = [...$('.letters').children], iris = $('.iris'), lid = $('.lid'), play = $('.play');
  const END = 3140;
  let run = 0, rest = 0, turn = 0;
  const fitFilm = () => {
    const w = film.clientWidth, k = w / (w < 600 ? 720 : 900);
    set.style.transform = `translateX(${(w - 900 * k) / 2}px) scale(${k}) translateY(-50%)`;
  };
  new ResizeObserver(fitFilm).observe(film);
  const unit = x => Math.max(0, Math.min(1, x)), out = x => 1 - (1 - x) ** 3;
  function pose(ms) {
    const at = (from, long) => unit((ms - from) / long);
    const open = out(at(180, 510)), s = at(720, 720), flat = s * s * (3 - 2 * s), grow = out(at(1440, 430)), rise = out(at(2820, 320));
    const px = t => 360 + (t - 9) * 180 / 82, py = t => 30 + (t - 9) * 180 / 82, mid = (a, b) => Math.round(a + (b - a) * flat);
    iris.setAttribute('transform', `translate(0 ${47 * (1 - open)}) scale(1 ${open})`);
    lid.setAttribute('stroke-width', (1 - open) * 1.7);
    strap.setAttribute('d', `M${mid(px(14), 110)} ${mid(py(48), 271)} Q${mid(px(50), 450)} ${mid(py(39), 271)} ${mid(px(86), 790)} ${mid(py(34), 271)}`);
    strap.style.stroke = s < .88 ? 'var(--sub)' : `color-mix(in srgb, var(--sub) ${Math.round((1 - s) * 100 / .12)}%, var(--card))`;
    strap.style.opacity = ms < 720 || ms >= 1440 ? 0 : Math.min(1, s * 6);
    field.style.opacity = ms < 1440 ? 0 : 1;
    field.style.clipPath = `inset(${38 - 2 * Math.round(19 * grow)}px 0 round ${Math.round(3 + 13 * grow)}px)`;
    let typed = 0;
    [1950, 2145, 2340].forEach((from, i) => {
      const v = at(from, 85);
      letters[i].style.opacity = v;
      typed += v * letters[i].offsetWidth;
    });
    letters[3].style.opacity = at(2570, 190);
    letters[4].style.opacity = ms < 1870 ? 0 : 1;
    letters[4].style.transform = `translateX(${Math.round(typed)}px)`;
    found.style.opacity = rise;
    found.style.transform = `translateY(${Math.round((1 - rise) * 10)}px)`;
  }
  function endFilm() {
    turn++;
    cancelAnimationFrame(run);
    clearTimeout(rest);
    hush();
    film.hidden = true;
  }
  play.onpointerenter = play.onfocus = () => { if (on()) wave('intro').catch(() => {}); };
  play.onclick = async () => {
    endFilm();
    const mine = turn, done = () => { rest = setTimeout(endFilm, 1800); };
    film.hidden = false;
    fitFilm();
    if (calm.matches) { pose(END); return done(); }
    pose(0);
    // Picture and sound start together. Without an answer in a second it plays without sound.
    let sound = null;
    if (on()) {
      const woken = wake();
      sound = await Promise.race([Promise.all([decoded('intro'), woken]).then(([b]) => b, () => null), new Promise(r => setTimeout(r, 1000, null))]);
    }
    if (mine !== turn) return;
    let clock;
    if (sound && on() && ctx.state === 'running') {
      const begin = ctx.currentTime + .06;
      voice(sound, begin);
      clock = () => (ctx.currentTime - begin - (ctx.outputLatency || ctx.baseLatency || 0)) * 1000;
    } else {
      const begin = performance.now();
      clock = () => performance.now() - begin;
    }
    const tick = () => {
      const ms = clock();
      pose(Math.max(0, ms));
      if (ms < END) run = requestAnimationFrame(tick);
      else done();
    };
    run = requestAnimationFrame(tick);
  };

  // ---- Try a search
  const query = $('.query input'), pane = $('.pane'), rows = $$('.results button'), answers = $$('.answers article');
  function choose(row) {
    rows.forEach((r, i) => {
      const yes = r === row;
      r.setAttribute('aria-pressed', String(yes));
      answers[i].hidden = !yes;
      answers[i].classList.toggle('chosen', yes);
    });
  }
  rows.forEach(r => { r.onclick = () => { choose(r); cue('move'); }; });
  query.oninput = () => {
    const words = query.value.toLowerCase().replaceAll('-', '').split(/\s+/).filter(Boolean);
    rows.forEach(r => { r.hidden = !words.every(w => `${r.dataset.terms} ${r.textContent.toLowerCase()}`.includes(w)); });
    const row = rows.find(r => !r.hidden);
    $('.empty').hidden = Boolean(row);
    pane.hidden = !row;
    choose(row);
    $('.results').scrollTop = 0;
  };
  $('.hero .go').onclick = e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();  // going to #try takes the focus away again
    $('#try').scrollIntoView();
    query.focus({ preventScroll: true });
  };
  $('.finder').onkeydown = e => {
    const seen = rows.filter(r => !r.hidden), step = { ArrowDown: 1, ArrowUp: seen.length - 1 }[e.key];
    if (!seen.length || e.isComposing) return;
    if (step !== undefined) {
      e.preventDefault();
      const next = seen[(seen.findIndex(r => r.getAttribute('aria-pressed') === 'true') + step) % seen.length];
      choose(next);
      cue('move');
      next.scrollIntoView({ block: 'nearest' });
      if (e.target !== query) next.focus();
    }
    if (e.key === 'Enter' && e.target === query) {
      e.preventDefault();
      $('.answers article:not([hidden]) a').focus();
    }
  };
  $('.answers').addEventListener('click', e => { if (e.target.closest('a')) cue('open'); });

  // ---- The six pages: a click or ← → brings one to the front
  const strip = $('.screens'), pages = [...strip.children];
  const slide = (i, name) => {
    strip.scrollTo({ left: pages[i].offsetLeft - pages[0].offsetLeft, behavior: calm.matches ? 'auto' : 'smooth' });
    cue(name);
  };
  pages.forEach((p, i) => { p.onclick = () => slide(i, p.dataset.cue); });
  strip.onkeydown = e => {
    const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!d || e.metaKey || e.altKey) return;
    e.preventDefault();
    if (d > 0 && strip.scrollLeft > strip.scrollWidth - strip.clientWidth - 2 || d < 0 && strip.scrollLeft < 2) return;
    const near = Math.round(strip.scrollLeft / (pages[1].offsetLeft - pages[0].offsetLeft));
    slide(Math.max(0, Math.min(pages.length - 1, near + d)), 'turn');
  };
  // Each picture comes to rest once, when it is first seen.
  const look = new IntersectionObserver(seen => {
    for (const { target, isIntersecting } of seen) {
      if (!isIntersecting) continue;
      look.unobserve(target);
      target.classList.replace('wait', 'settle');
    }
  }, { threshold: .6 });
  if (!calm.matches) pages.forEach(p => { const s = $('svg', p); s.classList.add('wait'); look.observe(s); });

  // ---- The newest version, from GitHub. Without an answer the page keeps the one it was built with.
  const release = $('[data-release]', home);
  const newest = () => fetch(release.dataset.release, { credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-cache', signal: AbortSignal.timeout(5000) })
    .then(r => r.ok ? r.json() : Promise.reject(r.status)).then(({ tag_name: tag, draft, prerelease }) => {
      if (draft !== false || prerelease !== false || !/^v\d+\.\d+\.\d+$/.test(tag)) return;
      release.href = release.href.replace(/\/releases\/.*/, `/releases/tag/${tag}`);
      release.textContent = `Version ${tag.slice(1)}`;
    }).catch(() => {});
  newest();
  addEventListener('pageshow', e => { if (e.persisted) newest(); });
}
