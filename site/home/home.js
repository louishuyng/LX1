(() => {
  const home = document.querySelector('.home');
  const releases = home.querySelectorAll('a[data-release]');
  async function refreshRelease() {
    if (!releases.length) return;
    const latest = 'https://github.com/louishuyng/muoi/releases/latest';
    let label = 'Latest release',
      url = latest;
    try {
      const response = await fetch('https://api.github.com/repos/louishuyng/muoi/releases/latest', {
        credentials: 'omit',
        referrerPolicy: 'no-referrer',
        cache: 'no-cache',
        signal: AbortSignal.timeout(5000),
      });
      if (!response.ok) throw new Error('Release unavailable');
      const { tag_name: tag, draft, prerelease } = await response.json();
      if (
        draft === false &&
        prerelease === false &&
        typeof tag === 'string' &&
        /^v\d+\.\d+\.\d+$/.test(tag)
      ) {
        label = 'Version ' + tag.slice(1);
        url = 'https://github.com/louishuyng/muoi/releases/tag/' + tag;
      }
    } catch {
      // Keep the GitHub redirect usable offline or when the API rate limit is reached.
    }
    for (const link of releases) {
      link.textContent = label;
      link.href = url;
    }
  }
  refreshRelease();
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) refreshRelease();
  });

  const kept = (off) => {
    try {
      if (off === undefined) return localStorage.getItem('sound');
      if (off) localStorage.setItem('sound', 'off');
      else localStorage.removeItem('sound');
    } catch {}
  };

  const root = document.currentScript.src,
    local = (file) => new URL(file, root).href;
  const $ = (id) => document.getElementById(id),
    all = (q) => [...document.querySelectorAll(q)],
    f = $('q'),
    reduce = matchMedia('(prefers-reduced-motion: reduce)'),
    faces = [
      local('media/live/b46b4f8eec4c.svg'),
      local('media/live/6c9001c02f4a.svg'),
      local('media/live/2b2ff6cb65d4.svg'),
      local('media/live/629adc369d0d.svg'),
      local('media/live/a8653719583b.svg'),
    ],
    bodies = [
      local('media/live/46ce6d5f90fd.svg'),
      local('media/live/f75fa6f7e42d.svg'),
      local('media/live/f6ed1873f7b0.svg'),
      local('media/live/fa0f3782a289.svg'),
      local('media/live/c8167b3bc83f.svg'),
    ],
    colors = [
      ['Blood', 'CTRL FREAK', '100D11', 'FFEFE8', 'C9B5B9', 'FF455C', '571A2B', '563338', 'FFCE82'],
      ['Bone', 'BYTE ME', 'FFF6E5', '20131D', '634958', 'B10057', 'FFD2E2', 'C9A9AA', '7025A6'],
      ['Amber', 'KILL LAG', '1D100B', 'FFF5E3', 'D9BBA3', 'FF732C', '582A12', '67422A', 'FFDB44'],
      ['Swamp', 'NO SLEEP', '0A1711', 'F1FFE7', 'B0CFBA', '75F956', '163F28', '355743', 'FF8CCC'],
      ['Vein', 'ESC ARTIST', '0D1025', 'F1F4FF', 'BBC6E8', '48E6FF', '25366B', '394979', 'BD9AFF'],
    ],
    fx = [
      local('media/live/da2a38f542ed.wav'),
      local('media/live/6b4ec2813af2.wav'),
      local('media/live/55faef7cb556.wav'),
      local('media/live/76172c09a1f8.wav'),
      local('media/live/ad048a0be42b.wav'),
      local('media/live/af48b442aff7.wav'),
      local('media/live/5b99206eb08d.wav'),
      local('media/live/d5fed616fb47.wav'),
      local('media/live/39a6fbebb849.wav'),
      local('media/live/64dad8ce00a7.wav'),
      local('media/live/6ce196937f57.wav'),
      local('media/live/9cfcb0bf272c.wav'),
    ].map((x) => new Audio(x)),
    page = $('show');
  let unlocked = 0,
    at = 0,
    choice = 0,
    filtered = [],
    sound = kept() !== 'off',
    won = false,
    human = false,
    theme = 0,
    seq = 0;
  const beats = [
    [
      '20:57',
      'Stage entrance',
      'Get the band in.',
      'You copied the entry code earlier. Search for “door” and pick the right clip.',
      'door',
      'Search clipboard',
      ['Wi-Fi: BASS_42', 'Stage door · 4091', 'Pizza delivery · 8:30'],
      1,
      'Not the Wi-Fi code!',
      'Wrong clip. Try “door”.',
    ],
    [
      '20:58',
      'Backstage',
      'Find tonight’s setlist.',
      '4091 worked. Now the drummer needs tonight’s setlist. Search your notes.',
      'set',
      'Search notes',
      ['Setlist · rehearsal', 'Drum kit checklist', 'Setlist · tonight'],
      2,
      'No more rehearsals!',
      'Look for tonight’s list.',
    ],
    [
      '20:59',
      'Sound booth',
      'Cue the opener.',
      'Setlist found. The intro is ready on your Mac. Type “mus” and open Music.',
      'mus',
      'Find an app',
      ['Mail', 'Music', 'Photos'],
      1,
      'That’s my cue.',
      'Choose Music.',
    ],
  ];
  let lastStep = -100,
    walk = 0;
  function click(i) {
    if (!sound) return;
    if (i === 1) {
      let now = performance.now();
      if (now - lastStep < 68) return;
      lastStep = now;
      i = [1, 8, 9][walk++ % 3];
    }
    let a = fx[i];
    a.volume = 0.8;
    if (ac && volume && track >= 0 && [2, 3, 5].includes(i)) {
      let t = ac.currentTime;
      volume.gain.cancelScheduledValues(t);
      volume.gain.setTargetAtTime(i === 2 ? 0.382 : 0.304, t, 0.008);
      volume.gain.setTargetAtTime(0.54, t + 0.18, 0.16);
    }
    a.currentTime = 0;
    a.play().catch(() => {});
  }
  function bounce(el) {
    if (!reduce.matches)
      el.animate(
        [
          { transform: 'translateY(0)' },
          { transform: 'translateY(-22px) rotate(6deg)', offset: 0.37 },
          { transform: 'translateY(0)' },
        ],
        { duration: 470, easing: 'ease-out' },
      );
  }
  function tint(i) {
    theme = i;
    const c = colors[i];
    ['paper', 'ink', 'muted', 'accent', 'sel'].forEach((key, j) =>
      page.style.setProperty('--' + key, '#' + c[2 + j]),
    );
    page.style.setProperty('--sky', ['#ff5234', '#f597a5', '#fe8829', '#91ca59', '#937ce9'][i]);
    $('star').firstChild.src = bodies[i];
    $('face').src = faces[i];
    themeUi();
    all('.band button').forEach((b, n) => b.setAttribute('aria-pressed', n === i));
  }
  const cn = $('burst');
  let id, then, ctx;
  const sparks = [];
  function blast() {
    if (reduce.matches) return;
    const box = cn.getBoundingClientRect(),
      bug = $('star').getBoundingClientRect(),
      r = Math.min(devicePixelRatio, 2);
    cn.width = box.width * r;
    cn.height = box.height * r;
    ctx = cn.getContext('2d');
    ctx.scale(r, r);
    const x = bug.left + bug.width * 0.5 - box.left;
    const y = bug.top + bug.height * 0.45 - box.top;
    sparks.length = 0;
    for (let i = 0; i < 192; i++) {
      const angle = Math.random() * 2 * Math.PI,
        speed = 100 + Math.random() * 500;
      sparks.push({
        x,
        y,
        vx: speed * Math.cos(angle),
        vy: speed * Math.sin(angle) - 160,
        life: 0.4 + Math.random() * 0.8,
        width: 1 + 4 * Math.random(),
      });
    }
    then = 0;
    cancelAnimationFrame(id);
    id = requestAnimationFrame(tick);
  }
  function tick(t) {
    const dt = then ? Math.min(0.04, (t - then) / 1000) : 0.009;
    then = t;
    ctx.clearRect(0, 0, cn.width, cn.height);
    let active = false;
    for (const [i, s] of sparks.entries()) {
      s.life -= dt;
      if (s.life <= 0) continue;
      active = true;
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      s.vy += 620 * dt;
      const { x: a, y: b, vx: v, vy: w } = s;
      ctx.strokeStyle = ['#ffebbd', '#15131b', '#ff3258', '#ffdb54'][i % 4];
      ctx.lineWidth = s.width * Math.min(1, s.life * 3);
      ctx.beginPath();
      ctx.moveTo(a, b);
      ctx.lineTo(a + v * 0.05, b + w * 0.05);
      ctx.stroke();
    }
    if (active) id = requestAnimationFrame(tick);
  }
  function render() {
    const b = beats[at],
      q = f.value.trim().toLowerCase();
    filtered = b[6].filter((s) => s.toLowerCase().includes(q));
    choice = Math.min(choice, Math.max(0, filtered.length - 1));
    $('results').replaceChildren();
    filtered.forEach((s, n) => {
      const el = document.createElement('button'),
        label = document.createElement('span'),
        icon = at === 2 ? appArt[s] : stickers[['Clipboard', 'Notes'][at]],
        art = icon ? new Image() : glyph('Apps');
      el.className = 'result';
      el.setAttribute('aria-current', n === choice);
      el.onclick = () => pick(n);
      if (icon) {
        art.src = icon;
        art.alt = '';
      }
      label.textContent = s;
      art.classList.toggle('pulse', n === choice);
      el.append(art, label);
      if (n === choice) {
        const arrow = document.createElement('b');
        arrow.textContent = '↵';
        el.append(arrow);
      }
      $('results').append(el);
    });
    $('msg').textContent = filtered.length ? '↑ ↓   Choose ↵' : 'No matches';
  }
  function begin(n) {
    cancelAnimationFrame(id);
    if (ctx) ctx.clearRect(0, 0, cn.width, cn.height);
    seq++;
    at = n;
    unlocked = Math.max(unlocked, n);
    all('.set button').forEach((el, j) => (el.disabled = j > unlocked));
    choice = 0;
    won = false;
    page.classList.remove('win');
    f.disabled = false;
    f.value = '';
    $('clear').disabled = false;
    const b = beats[n];
    ['clock', 'where', 'title', 'brief'].forEach((k, i) => ($(k).textContent = b[i]));
    f.placeholder = b[5];
    $('hint').textContent = 'Type “' + b[4] + '”';
    $('bubble').textContent = b[8];
    all('.set button').forEach((e, i) => e.setAttribute('aria-pressed', i === n));
    tint([0, 1, 3][n]);
    render();
  }
  function pick(n) {
    human = true;
    const b = beats[at];
    if (!filtered[n]) return;
    if (filtered[n] !== b[6][b[7]]) {
      $('msg').textContent = b[9];
      $('bubble').textContent = b[9];
      click(3);
      bounce($('star').firstChild);
      return;
    }
    click(2);
    if (at < 2) {
      begin(at + 1);
      bounce($('star').firstChild);
      return;
    }
    won = true;
    page.classList.add('win');
    $('title').textContent = 'Right on time.';
    $('brief').textContent = 'The doors are open, the band has the setlist and the intro is rolling.';
    $('clock').textContent = '21:00';
    $('where').textContent = 'On stage';
    $('bubble').textContent = 'Encore?';
    f.value = 'Music';
    f.disabled = true;
    $('clear').disabled = true;
    $('results').replaceChildren();
    const band = document.createElement('div');
    band.className = 'band';
    for (const s of bodies) {
      let im = new Image();
      im.src = s;
      im.style.width = '20%';
      im.alt = '';
      band.append(im);
    }
    $('results').append(band);
    let more = el('button', 'Run the full gig ↓', 'nextLab');
    more.onclick = () => {
      $('lab').focus({ preventScroll: true });
      $('lab').scrollIntoView({ block: 'start' });
    };
    $('results').append(more);
    $('hint').textContent = 'Try again ↺';
    $('msg').textContent = '3 / 3 · Showtime';
    blast();
  }
  function hint() {
    human = true;
    if (won) {
      unlocked = 0;
      begin(0);
      return;
    }
    f.value = beats[at][4];
    choice = 0;
    render();
    click(0);
    f.focus({ preventScroll: true });
  }
  $('star').onclick = () => {
    hint();
    bounce($('star').firstChild);
  };
  $('hint').onclick = hint;
  $('clear').onclick = () => {
    human = true;
    f.value = '';
    render();
    f.focus({ preventScroll: true });
  };
  f.onfocus = () => {
    if (!human) {
      human = true;
      f.value = '';
      render();
    }
  };
  f.oninput = () => {
    human = true;
    choice = 0;
    render();
    click(0);
  };
  f.onkeydown = (e) => {
    if (e.key === '/') e.stopPropagation();
    if (e.isComposing) return;
    if (['ArrowDown', 'ArrowUp'].includes(e.key) && filtered.length) {
      e.preventDefault();
      choice = (choice + filtered.length + (e.key === 'ArrowDown' ? 1 : -1)) % filtered.length;
      render();
      click(1);
    }
    if (e.key === 'Enter') pick(choice);
    if (e.key === 'Escape') $('clear').click();
  };
  const songs = [
    ['Split Lip', 'Hardcore surf', 158],
    ['Porcelain Bite', 'Waltz punk', 108],
    ['Brake Dust', 'Fuzz funk', 118],
    ['Bog Signal', 'Breakcore dub', 172],
    ['False Exit', 'Cold wave', 132],
  ];
  let ac,
    volume,
    noise,
    clockId,
    beat = 0,
    next = 0,
    track = -1,
    events = [],
    frame = 0,
    mode = 0;
  const hz = (n) => 440 * 2 ** ((n - 69) / 12);
  let railBus,
    railVoices = new Set();
  function railReset() {
    const now = ac.currentTime;
    if (railBus) {
      railBus.gain.setTargetAtTime(0, now, 0.003);
      for (const src of railVoices) src.stop(now + 0.018);
      railVoices.clear();
    }
    railBus = ac.createGain();
    railBus.connect(volume);
  }
  function railTone(t, n, d, a, w = 'triangle', cut = 0, end = null, pan = 0, attack = 0.003) {
    const hiss = w === 'noise',
      o = hiss ? ac.createBufferSource() : ac.createOscillator();
    if (hiss) o.buffer = noise;
    else {
      o.type = w;
      o.frequency.setValueAtTime(hz(n), t);
      if (end !== null) o.frequency.exponentialRampToValueAtTime(hz(end), t + Math.min(0.095, d * 0.62));
    }
    let tail = o;
    if (cut) {
      const f = ac.createBiquadFilter();
      f.type = cut < 0 ? 'highpass' : 'lowpass';
      f.frequency.setValueAtTime(Math.abs(cut), t);
      if (!hiss) f.frequency.exponentialRampToValueAtTime(Math.max(240, cut * 0.45), t + d * 0.8);
      f.Q.value = 0.72;
      tail = tail.connect(f);
    }
    const g = ac.createGain(),
      p = g.gain;
    p.setValueAtTime(0, t);
    p.linearRampToValueAtTime(a, t + attack);
    p.exponentialRampToValueAtTime(a * 0.42, t + d * 0.44);
    p.exponentialRampToValueAtTime(0.0001, t + d);
    p.linearRampToValueAtTime(0, t + d + 0.004);
    tail.connect(g);
    if (pan && ac.createStereoPanner) {
      const side = ac.createStereoPanner();
      side.pan.value = pan;
      g.connect(side).connect(railBus);
    } else g.connect(railBus);
    railVoices.add(o);
    o.onended = () => railVoices.delete(o);
    if (hiss) o.start(t, ((beat * 37) % 600) / 1000);
    else o.start(t);
    o.stop(t + d + 0.006);
  }
  function score(t) {
    if (!beat) railReset();
    const step = 15 / songs[track][2],
      width = track === 1 ? 12 : 16;
    const s = beat % width,
      b = Math.floor(beat / width) % 16,
      j = b % 4;
    const lift = b >= 4 && b < 8,
      rest = b === 8 || b === 9,
      finale = b >= 12,
      fill = j === 3 && s >= width - 4;
    const at = (...x) => x.includes(s);
    const play = (n, len, a, w, cut, end, pan, lag = 0, attack) =>
      railTone(t + lag * step, n, len * step, a, w, cut, end, pan, attack);
    const chord = (notes, len, a, w, cut, lag = 0, attack = 0.005) =>
      notes.forEach((n, i) => play(n, len, a, w, cut, null, i % 2 ? 0.46 : -0.46, lag + i * 0.026, attack));
    const dust = (offset, d, a, f, pan) => railTone(t + offset, 0, d, a, 'noise', -f, null, pan, 0.001);
    let kick = false,
      snare = false,
      hat = 0;
    if (track === 0) {
      const r = [40, 41, 45, 43, 40, 47, 46, 45, 41, 41, 43, 47, 40, 43, 45, 41][b];
      kick = rest ? at(0) : at(0, 3, 8, 10) || (lift && at(6, 14));
      snare = rest ? at(8) : at(4, 12);
      hat = rest ? 0 : s % 2 === 0 ? 0.044 : finale ? 0.019 : 0;
      if (kick || (!rest && at(2, 6, 11, 14))) {
        play(r - 12, 2.5, 0.22, 'triangle', 760);
        chord([r, r + 7, r + 12], rest ? 7 : at(3, 10) ? 2.6 : 1.35, 0.071, 'sawtooth', finale ? 2850 : 1860);
      }
      const line = (
        j % 2
          ? { 1: 76, 4: 72, 6: 71, 9: 65, 10: 67, 14: 64 }
          : { 0: 64, 3: 71, 6: 70, 8: 71, 11: 76, 14: 77 }
      )[s];
      if (line && !rest) {
        play(line, 1.8, 0.093, 'square', 2240, line + (at(6) ? 1 : 0), 0.27);
        if (lift || finale) play(line - 12, 2, 0.057, 'sawtooth', 1850, null, -0.31, 0.11);
      }
      if (rest && at(4, 10)) play(76, 5, 0.115, 'sawtooth', 2100, 53, -0.4);
    } else if (track === 1) {
      const [r, ...keys] = [
        [33, 60, 64, 71],
        [29, 57, 64, 67],
        [38, 60, 65, 69],
        [32, 59, 62, 68],
        [36, 59, 64, 67],
        [35, 57, 62, 65],
        [29, 60, 64, 69],
        [28, 59, 65, 68],
      ][b % 8];
      kick = !rest && (at(0) || (finale && at(7)));
      snare = !rest && (at(8) || (lift && at(4)));
      hat = !rest && at(2, 6, 10) ? 0.032 : 0;
      if (!s) {
        play(r, 9, 0.24, 'sine');
        chord(keys, 10, 0.082, 'triangle', 1680, 0, 0.042);
      }
      if (!rest && at(4, 8)) chord(keys, 1.7, 0.045, 'sawtooth', 1190);
      const n = [
        { 0: 71, 3: 76, 5: 79, 8: 74 },
        { 2: 72, 4: 69, 10: 67 },
        { 0: 65, 4: 72, 6: 76, 9: 77 },
        { 0: 74, 7: 68, 10: 71 },
      ][j][s];
      if (n) {
        play(n, 4.8, 0.134, 'sine', 0, null, -0.22);
        play(n + 19, 1.7, 0.039, 'sine', 0, null, 0.38, 0.01);
        if (lift || rest || finale) play(n - 12, 3, 0.051, 'triangle', 0, null, 0.56, 2.5);
      }
    } else if (track === 2) {
      const r = [36, 36, 41, 39, 34, 38, 41, 43][b % 8],
        swing = s % 2 ? 0.16 : 0;
      kick = rest ? at(0, 7) : at(0, 3, 7, 10, 14);
      snare = !rest && at(4, 12);
      hat = rest ? 0 : at(2, 10) ? 0.046 : 0.021;
      const bass = (
        j === 3
          ? { 0: 0, 2: 7, 3: 10, 6: 12, 9: 7, 11: 6, 13: 5, 15: 3 }
          : { 0: 0, 3: 12, 5: 10, 7: 0, 10: 3, 11: 5, 14: 7 }
      )[s];
      if (bass != null) {
        play(r + bass, 1.65, 0.215, 'triangle', 1100, null, 0, swing);
        play(r + bass + 12, 1.2, 0.083, 'square', 1320, r + bass + 11, 0.12, swing);
      }
      if (!rest && at(2, 6, 9, 13)) chord([r + 16, r + 22, r + 26], 0.86, 0.072, 'sawtooth', 2490, swing);
      if (!rest && at(1, 8, 10, 15)) {
        const n = r + { 1: 31, 8: 27, 10: 28, 15: 22 }[s];
        play(n - 2, 1.55, 0.105, 'square', 2350, n, -0.36, swing);
        if (finale || lift) play(n - 7, 1.8, 0.072, 'sawtooth', 1980, null, 0.38, swing);
      }
    } else if (track === 3) {
      const r = [31, 31, 34, 30, 31, 38, 36, 32][b % 8];
      kick = !rest && (j % 2 ? at(0, 6, 9, 15) : at(0, 3, 10));
      snare = rest ? at(12) : j % 2 ? at(4, 11, 14) : at(4, 12);
      hat = rest ? 0 : s % 4 === 2 ? 0.051 : 0.023;
      if (at(0, 6, 11)) {
        play(r, 5, 0.246, 'sine', 0, s === 11 ? r + 5 : r);
        play(r + 12, 3.7, 0.082, 'sawtooth', 580, r + 5);
      }
      if (at(2, 9) || (finale && at(13))) {
        const n = r + (s === 2 ? 30 : 25);
        chord([n, n + 5], 1.8, 0.071, 'square', 1820);
        for (let i = 1; i <= 3; i++)
          play(n, 2, 0.089 * 0.58 ** i, 'triangle', 1300, null, i % 2 ? 0.68 : -0.68, 3 * i);
      }
      if (rest && !s) play(76, 11, 0.11, 'sine', 0, 55, 0.24);
      if (!rest && at(7, 13)) dust(0.012, 0.047, 0.061, 1100, -0.4);
    } else {
      const [r, ...keys] = [
        [35, 54, 62, 66],
        [31, 55, 59, 66],
        [38, 57, 61, 66],
        [33, 57, 62, 64],
        [28, 55, 59, 62],
        [31, 54, 59, 62],
        [35, 54, 61, 62],
        [30, 53, 58, 64],
      ][b % 8];
      kick = !rest && at(0, 4, 8, 12);
      snare = !rest && at(4, 12);
      hat = !rest && s % 4 === 2 ? 0.049 : 0;
      if (!s) chord(keys, 15, 0.064, 'sawtooth', 1280, 0, 0.115);
      if (!rest && s % 2 === 0) play(r + (s % 4 ? 12 : 0), 1.95, 0.192, 'triangle', 850, null, 0, 0.19);
      const n = (j % 2 ? { 0: 66, 4: 61, 7: 62, 11: 59 } : { 0: 59, 5: 66, 8: 69, 10: 71, 14: 73 })[s];
      if (n) {
        play(n, 4, 0.104, 'sawtooth', 2100, null, -0.28, 0, 0.021);
        play(n + 0.12, 4, 0.079, 'triangle', 0, null, 0.29, 0.07, 0.023);
      }
      if (lift || finale || rest)
        play(keys[[0, 2, 1, 2, 0, 1, 2, 1][s % 8]] + 12, 1.4, 0.071, 'sine', 0, null, s % 2 ? 0.52 : -0.52);
    }
    if (fill) {
      snare = s === width - 2 || s === width - 4;
      if (b === 15 && s === width - 1) kick = false;
      play([51, 48, 45, 40][s - width + 4], 1.55, 0.143, 'triangle', 0, 34);
      if (lift || finale) dust(step * 0.5, 0.039, 0.079, 1950, 0.33);
    }
    if (kick) {
      railTone(t, track === 3 ? 55 : 50, 0.207, 0.39, 'sine', 0, [30, 32, 33, 28, 29][track]);
      dust(0, 0.021, 0.072, 2600, 0);
    }
    if (snare) {
      railTone(t, [57, 63, 59, 61, 55][track], 0.131, 0.167, 'triangle', 0, 46);
      dust(0, track === 4 ? 0.22 : 0.119, 0.181, 1350, 0.09);
      if (track === 2 || track === 4) dust(0.018, 0.081, 0.108, 2050, -0.27);
    }
    if (hat)
      dust(track === 2 && s % 2 ? 0.017 : 0, s % 4 === 2 ? 0.094 : 0.036, hat, 6700, s % 2 ? 0.32 : -0.26);
    if (!s && j === 0 && !rest) dust(0, 0.36, 0.089, 4900, -0.38);
    events.push({ t, kick, snare, s });
    beat++;
    next += step;
  }

  function tickMusic() {
    if (!sound || document.hidden || !ac) return;
    if (next < ac.currentTime) next = ac.currentTime + 0.015;
    while (next < ac.currentTime + 0.095) score(next);
  }
  function follow() {
    if (!sound || document.hidden) return;
    while (events.length && events[0].t <= ac.currentTime) {
      let b = events.shift();
      if (reduce.matches) continue;
      if (b.kick) {
        for (let e of all('.cone'))
          e.animate(
            [
              { transform: 'scale(1)' },
              { transform: 'scale(1.13)', offset: 0.18 },
              { transform: 'scale(1)' },
            ],
            { duration: 192, easing: 'ease-out' },
          );
        for (let e of all('.pulse,#face,#crest'))
          e.animate(
            [
              { transform: 'translateY(0)' },
              { transform: 'translateY(-3px)', offset: 0.2 },
              { transform: 'translateY(0)' },
            ],
            { duration: 212 },
          );
      }
      if (b.s % 4 === 0 || b.snare) {
        for (let e of all('#star img,.band [aria-pressed=true] img'))
          e.animate(
            [
              { translate: '0 0' },
              { translate: b.snare ? '0 -9px' : '0 -5px', offset: 0.28 },
              { translate: '0 0' },
            ],
            { duration: 226 },
          );
      }
      all('.meter i').forEach((e, j) =>
        e.animate(
          [
            { transform: 'scaleY(' + (b.kick ? 1 : 0.35 + ((b.s + 5 * j) % 7) / 12) + ')' },
            { transform: 'scaleY(.18)' },
          ],
          { duration: 180, fill: 'forwards' },
        ),
      );
    }
    frame = requestAnimationFrame(follow);
  }
  function syncMusic() {
    let [title, genre, bpm] = songs[theme];
    $('stageName').textContent = colors[theme][0] + ' / ' + colors[theme][1];
    $('track').textContent = title + ' · ' + genre + ' / ' + bpm + ' BPM';
    $('member').textContent = colors[theme][0] + ' / ' + colors[theme][1] + '   ·   ' + title + ' / ' + genre;
    if (!ac || !sound || document.hidden || track === theme) return;
    track = theme;
    beat = 0;
    events = [];
    next = ac.currentTime + 0.075;
    volume.gain.cancelScheduledValues(ac.currentTime);
    volume.gain.setTargetAtTime(0.001, ac.currentTime, 0.013);
    volume.gain.setTargetAtTime(0.54, next, 0.034);
    tickMusic();
  }
  function stopMusic() {
    clearInterval(clockId);
    cancelAnimationFrame(frame);
    events = [];
    track = -1;
    if (ac) {
      volume.gain.cancelScheduledValues(ac.currentTime);
      volume.gain.setTargetAtTime(0.0001, ac.currentTime, 0.009);
      ac.suspend().catch(() => {});
    }
    all('.meter i').forEach((e) => e.getAnimations().forEach((a) => a.cancel()));
  }
  function unavailable() {
    sound = false;
    if (volume) stopMusic();
    for (const id of ['audio', 'soundDock']) {
      $(id).textContent = 'Audio unavailable';
      $(id).disabled = true;
      $(id).setAttribute('aria-pressed', 'false');
    }
  }
  function startMusic() {
    if (!sound || document.hidden) return;
    try {
      if (!ac) {
        ac = new (window.AudioContext || window.webkitAudioContext)();
        volume = ac.createGain();
        volume.gain.value = 0;
        volume.connect(ac.destination);
        noise = ac.createBuffer(1, ac.sampleRate, ac.sampleRate);
        let data = noise.getChannelData(0);
        for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      }
      if (ac.state !== 'running') ac.resume().catch(unavailable);
      if (track < 0) {
        syncMusic();
        clockId = setInterval(tickMusic, 28);
        follow();
      }
      $('audio').textContent = 'Mute sound';
      $('audio').setAttribute('aria-pressed', 'true');
      $('soundDock').textContent = 'Mute';
    } catch {
      unavailable();
    }
  }
  if (!sound) $('audio').textContent = 'Sound off';
  $('audio').onclick = () => {
    if (!ac) {
      sound = true;
      startMusic();
    } else {
      sound = !sound;
      if (sound) startMusic();
      else {
        stopMusic();
        fx.forEach((a) => a.pause());
        $('audio').textContent = 'Sound off';
        $('soundDock').textContent = 'Listen';
      }
    }
    if (!$('audio').disabled) kept(!sound);
    $('audio').setAttribute('aria-pressed', sound);
  };
  $('soundDock').onclick = () => $('audio').click();
  for (let ev of ['click', 'keydown'])
    page.addEventListener(
      ev,
      (e) => {
        if (e.target !== $('audio') && e.target !== $('soundDock') && (ev === 'click' || e.key !== 'Tab'))
          startMusic();
      },
      true,
    );
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) stopMusic();
    else if (ac && sound) startMusic();
  });

  all('.set button').forEach(
    (e, i) =>
      (e.onclick = () => {
        human = true;
        begin(i);
        click(7);
      }),
  );
  all('.band button').forEach(
    (e, i) =>
      (e.onclick = () => {
        human = true;
        tint(i);
        bounce(e.firstChild);
        click(7);
      }),
  );
  const book = [
    [
      'Music',
      'Apps',
      'list',
      'Cue the intro',
      'The lights go down. Type “mus” and open Music to bring up the intro.',
      'mus',
      ['Music', 'Mail', 'Photos'],
      'The intro is playing. The crowd starts clapping.',
      0,
    ],
    [
      'Clipboard',
      'Clipboard',
      'clipboard',
      'Find the door code',
      'The crew is still outside. Search “door” for the code you copied.',
      'door',
      ['Stage door · 4091', 'Wi-Fi · BASS_42', 'Load-in · Gate A'],
      '4091 unlocked the stage door. The crew is in.',
      0,
    ],
    [
      'Notes',
      'Notes',
      'notes',
      'Float the setlist',
      'The drummer needs tonight’s order in view. Find the setlist, then float it.',
      'set',
      ['Setlist · tonight', 'Setlist · rehearsal', 'Soundcheck checklist'],
      'Tonight’s setlist stays above the mix.',
      0,
    ],
    [
      'File Search',
      'Files',
      'files',
      'Find the right take',
      'The engineer needs the final mix, not the rehearsal. Find the master.',
      'master',
      ['Intro Master.wav', 'Intro rough.wav', 'Rider.pdf'],
      'The engineer has the final mix.',
      0,
    ],
    [
      'Quick Links',
      'Links',
      'quick-links',
      'Send the crew to the venue',
      'Open the saved stage entrance link to show the driver where to stop.',
      'stage',
      ['Stage entrance', 'Ticket desk', 'Home'],
      'Gate A · Load-in is on the left.',
      0,
    ],
    [
      'Calculator',
      'Calculator',
      'calculator',
      'Split the door money',
      'Four people sold 48 tickets at $25 each. Enter 48*25/4 to split the take.',
      '48*25/4',
      ['48*25/4'],
      'Each person gets $300.',
      0,
    ],
    [
      'Monitor',
      'Monitor',
      'monitor',
      'Find the noisy app',
      'The fan is louder than the opening act. Find which app is using the most CPU.',
      'saf',
      ['Safari · 42%', 'Notes · 8%', 'Music · 3%'],
      'Safari leads at 42% CPU. Music is barely working.',
      0,
    ],
    [
      'Translate',
      'Translate',
      'translate',
      'Welcome the crowd',
      'The band wants a greeting in Vietnamese. Translate “Hello” and copy the result.',
      'hello',
      ['Hello', 'Thank you', 'Good night'],
      'Xin chào! The greeting is ready.',
      0,
    ],
    [
      'Improve Text',
      'Improve',
      'improve',
      'Fix the announcement',
      'The sign has a typo. Choose the first draft to fix it.',
      'dor',
      ['Dors open at nine', 'Tickets sold out'],
      'Doors open at nine.',
      0,
    ],
    [
      'Ask',
      'Ask',
      'ask',
      'Get a crowd cue',
      'The singer needs a short call and response. Ask for a chant.',
      'chant',
      ['Suggest a chant', 'Write a thank-you note'],
      '“When I say Muỗi, you say Buzz!”',
      0,
    ],
    [
      'Snippets',
      'Snippets',
      'snippets',
      'Reply to the guest list',
      'A guest needs directions. Expand the saved venue snippet.',
      '!gate',
      ['!gate · Directions', '!wifi · Network'],
      'Use Gate A on the east side. Show your ticket at the door.',
      0,
    ],
    [
      'Emoji',
      'Focus',
      'emoji',
      'Send a little fire',
      'The crowd wants another song. Find the fire emoji for the group chat.',
      'fire',
      ['🔥 Fire', '⚡ Lightning', '🎤 Microphone'],
      '🔥 The band gets the message.',
      0,
    ],
    [
      'Extensions',
      'Extensions',
      'extensions',
      'Light up the encore',
      'Find Blood Rush in the extension store and preview its commands.',
      'blood',
      ['Blood Rush', 'Ports', 'Homebrew'],
      'Blood Rush is ready in the demo. Nothing was installed.',
      0,
    ],
    [
      'Functions',
      'Functions',
      'functions',
      'Run the cue sheet',
      'Your local function starts the final lighting cue. Find “encore” and run it.',
      'encore',
      ['Encore lights', 'Soundcheck lights'],
      'Cue 12 · House lights up.',
      0,
    ],
    [
      'Google',
      'Search',
      'google',
      'Find the last train',
      'The show is over. Prepare a search for “last train” before the station closes.',
      'last train',
      ['last train', 'venue hours'],
      'Search prepared. The demo keeps your query on this page.',
      0,
    ],
    [
      'System Commands',
      'Window',
      'system-commands',
      'Keep the mix awake',
      'The live recording is exporting. Find the command that keeps the Mac awake.',
      'awake',
      ['Keep awake', 'Sleep', 'Lock screen'],
      'The demo Mac stays awake during export.',
      0,
    ],
    [
      'Shortcuts',
      'Keyboard',
      'shortcuts',
      'Prepare the next show',
      'Open the shortcut list and pick Monitor to see its binding.',
      'mon',
      ['Monitor · ⌥M', 'Translate · ⌥T', 'Clipboard · ⌥V'],
      'Next time, press ⌥M to check the mix.',
      0,
    ],
    [
      'Settings',
      'Settings',
      'look-and-sound',
      'Choose the closing act',
      'Pick a theme. Each mascot brings its own track, palette and rhythm.',
      '',
      colors.map((c) => c[0]),
      'The stage now wears your colours.',
      0,
    ],
    [
      'Suggestions',
      'History',
      'list',
      'Bring Music back',
      'The stage manager opens Music every night. Pin Music with ⌘P or choose Pin from Actions.',
      'mus',
      ['Music', 'Mail', 'Photos'],
      'Music now comes first in your demo launcher.',
      0,
    ],
    [
      'Force Quit',
      'Close',
      'list',
      'Rescue the show',
      'The sample visualizer has frozen. Find Stage Light and confirm only that app.',
      'stage',
      ['Stage Light · not responding', 'Music', 'Notes'],
      'Stage Light has closed in the demo. The music keeps playing.',
      0,
    ],
    [
      'Uninstall Application',
      'Trash',
      'list',
      'Clear out the test rig',
      'Remove the demo app Fieldnote. Review its files and keep any you still need.',
      'field',
      ['Fieldnote'],
      'Fieldnote was removed from the demo list. No Mac files were touched.',
      0,
    ],
  ];
  const acts = [
      [1, 3, 4, 18, 2, 5, 0],
      [6, 19, 7, 8, 9, 10, 11],
      [12, 13, 14, 15, 20, 16, 17],
    ],
    order = acts.flat(),
    actOf = (n) => acts.findIndex((a) => a.includes(n));
  const cuts = {
      Search: 'M6 3H14L18 7V13L13 18H7L3 14V7ZM15 15L21 21',
      Monitor: 'M2 14H6L11 3V18L15 9V14H22',
      Clipboard: 'M8 5H4V21H16L20 17V5H16M9 3H15V7H9ZM8 12H16M8 16H12',
      Notes: 'M4 3H21V13L13 21H4ZM13 20V13H20M9 8H16',
      Translate: 'M2 5H13M8 2V5M11 6L3 16M5 9L11 15M12 21L18 9L21 21M15 17H20',
      Settings: 'M8 3H16L21 8V16L16 21H8L3 16V8ZM9 9H15V15H9ZM3 12H6M18 12H21',
      Actions: 'M13 2L3 13L11 14L8 22L21 8H12Z',
      Apps: 'M3 3H10V10H3ZM17 2L22 7L17 12L12 7ZM3 14H10V21H3ZM14 15H21V21H14Z',
      Extensions: 'M3 6H9V2H14V6H19V10H22V15H19V21H3V16H7V11H3Z',
      Functions: 'M3 5L10 12L3 19M12 17H21M14 7H21',
      Links: 'M10 7L14 3H21V10L16 15M7 9L3 13V21H10L14 17M9 15L15 9',
      Files: 'M3 5H10L13 8H21V12M3 5V20H18L22 12H7L3 20',
      Sound: 'M3 9H7L13 4V20L7 15H3ZM17 8L21 12L17 16',
      Theme: 'M12 2L20 14L15 21H9L4 14ZM10 16H14',
      Pin: 'M8 3H16L15 9L20 15H4L9 9ZM12 15V22',
      Trash: 'M3 5H21M10 2H14M5 9L8 21H16L19 9M12 10V16',
      Save: 'M4 4H16L21 9V20H4ZM9 4V10H15M9 20V15H16',
      Copy: 'M10 8H21V18L18 21H8V10ZM4 15V3H15',
      Open: 'M4 13V20H11M4 20L20 4M10 4H20V14',
      Close: 'M4 4L20 20M5 19L10 14M14 10L20 4',
      Check: 'M3 13L9 19L21 4',
      Error: 'M8 3H16L21 8V16L16 21H8L3 16V8ZM12 7V12M12 16V17',
      Keyboard: 'M2 6H22V16L19 19H2ZM6 10H7M11 10H12M16 10H17M8 15H16',
      Window: 'M3 4H21V16L17 20H3ZM3 10H21M9 10V20',
      Focus: 'M3 8V3H8M16 3H21V8M21 16V21H16M8 21H3V16M9 12L12 9L15 12L12 15Z',
      History: 'M3 11L9 4H16L21 9V16L16 21H8M3 5V11H9M12 9V14H16',
      Calculator: 'M3 4H21V20H3ZM3 10H21M12 10V20M7 15H8M16 15H17',
      Snippets: 'M7 6L2 12L7 18M17 6L22 12L17 18M10 20L14 4',
      Ask: 'M3 4H21V16H11L5 21V16H3ZM8 9H16',
      Improve: 'M12 2L15 9L22 12L15 15L12 22L9 15L2 12L9 9Z',
    },
    stickers = {
      Monitor: local('media/live/sticker-monitor.svg'),
      Clipboard: local('media/live/sticker-clipboard.svg'),
      Notes: local('media/live/sticker-notes.svg'),
      Translate: local('media/live/sticker-translate.svg'),
      Settings: local('media/live/sticker-settings.svg'),
      Extensions: local('media/live/sticker-extensions.svg'),
      Functions: local('media/live/sticker-functions.svg'),
      Links: local('media/live/sticker-links.svg'),
      Files: local('media/live/sticker-files.svg'),
      Trash: local('media/live/sticker-trash.svg'),
      Close: local('media/live/sticker-close.svg'),
      Keyboard: local('media/live/sticker-keyboard.svg'),
      Window: local('media/live/sticker-window.svg'),
      History: local('media/live/sticker-history.svg'),
      Calculator: local('media/live/sticker-calculator.svg'),
      Snippets: local('media/live/sticker-snippets.svg'),
      Ask: local('media/live/sticker-ask.svg'),
      Improve: local('media/live/sticker-improve.svg'),
      Focus: local('media/live/sticker-focus.svg'),
    },
    appArt = {
      Calendar: local('media/live/6337be76e7c9.png'),
      Mail: local('media/live/9db0e8fee4be.png'),
      Music: local('media/live/115951c8dc6c.png'),
      Notes: local('media/live/e8fa48782b0a.png'),
      Photos: local('media/live/3ae8a573258f.png'),
    },
    rail = $('rail'),
    query = $('query'),
    list = $('list'),
    byId = (i) => book[i],
    progress = new Set(),
    groups = ['Before doors', 'On stage', 'After the show'];
  let scene = 0,
    idx = 0,
    items = [],
    menu = false,
    active = -1,
    pinned = new Set(),
    openResult = false,
    stored = '',
    actionFilter = '',
    returnScene = -1;
  const el = (tag, text, cls) => {
    let e = document.createElement(tag);
    if (text !== undefined) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  };
  function glyph(name) {
    if (stickers[name]) {
      const art = new Image();
      art.src = stickers[name];
      art.alt = '';
      art.className = 'sticker';
      return art;
    }
    let v = document.createElementNS('http://www.w3.org/2000/svg', 'svg'),
      p = document.createElementNS(v.namespaceURI, 'path');
    v.setAttribute('viewBox', '0 0 24 24');
    v.setAttribute('aria-hidden', 'true');
    p.setAttribute('d', cuts[name] || cuts.Apps);
    v.append(p);
    return v;
  }
  function themeUi() {
    $('crest').src = faces[theme];
    $('mini').src = bodies[theme];
    document.querySelector('.word img').src = faces[theme];
    $('deckArt').src = bodies[theme];
    $('deckArt').alt = colors[theme][1];
    syncMusic();
  }
  function story(i, focus = false) {
    scene = i;
    active = -1;
    menu = false;
    openResult = false;
    idx = 0;
    query.value = '';
    stored = '';
    $('task').textContent = book[i][3] + '.';
    $('objective').textContent = book[i][4];
    $('guide').href = document.documentElement.dataset.base + 'docs/' + book[i][2] + '/';
    $('guide').textContent = book[i][0] + ' guide ↗';
    $('act').textContent = 'Act 0' + (1 + actOf(i)) + ' / ' + groups[actOf(i)];
    $('nudge').textContent = book[i][5] ? 'Type “' + book[i][5] + '” →' : 'Pick a theme →';
    $('progress').textContent = progress.size + ' / ' + book.length + ' cues';
    all('#chapters button').forEach((b, j) => b.setAttribute('aria-current', actOf(i) === j));
    $('missions').replaceChildren();
    for (let j of acts[actOf(i)]) {
      let b = el('button', (progress.has(j) ? '✓ ' : '') + book[j][0]);
      b.setAttribute('aria-pressed', j === i);
      b.onclick = () => (j === 0 ? story(0, true) : enterTask(j));
      $('missions').append(b);
    }
    $('next').hidden = !progress.has(i);
    draw();
    if (focus) query.focus({ preventScroll: true });
  }
  function calc(q) {
    let parts = q
      .replaceAll(' ', '')
      .replaceAll('×', '*')
      .replaceAll('÷', '/')
      .match(/^(\d+(?:\.\d+)?)([*/+-])(\d+(?:\.\d+)?)(?:([*/+-])(\d+(?:\.\d+)?))?$/);
    if (!parts) return null;
    const op = (a, k, b) => (k === '*' ? a * b : k === '/' ? a / b : k === '+' ? a + b : a - b);
    let v = op(+parts[1], parts[2], +parts[3]);
    if (parts[4]) v = op(v, parts[4], +parts[5]);
    return Number.isFinite(v) ? +v.toFixed(5) : null;
  }
  function draw() {
    let task = book[scene],
      q = query.value.trim().toLowerCase(),
      res = calc(q);
    query.placeholder = menu
      ? 'Filter actions'
      : active < 0
        ? 'Find anything, or / for features'
        : task[0] + ' · search';
    $('command').textContent = menu
      ? 'Run'
      : active < 0
        ? 'Open'
        : [
            'Open',
            'Paste',
            'Float',
            'Open',
            'Open',
            'Copy',
            'Inspect',
            'Translate',
            'Improve',
            'Ask',
            'Expand',
            'Copy',
            'Preview',
            'Run',
            'Search',
            'Run',
            'Show',
            'Apply',
            'Pin',
            'Review',
            'Review',
          ][scene];
    $('commands').hidden = menu || active >= 0;
    $('rail').classList.toggle('busy', active >= 0 || menu);
    $('menuKey').setAttribute('aria-pressed', menu);
    $('tip').hidden = true;
    list.replaceChildren();
    if (menu)
      items = [
        ['Open', 'Open', -1],
        [pinned.has(actionFilter) ? 'Unpin' : 'Pin', 'Pin', -2],
        ['Settings', 'Settings', -3],
      ].filter((x) => x[0].toLowerCase().includes(q));
    else if (active < 0) {
      items = book
        .map((b, i) => [b[0], b[1], i])
        .filter(
          (x) => x[0].toLowerCase().includes(q.replace(/^\//, '')) && (!q.startsWith('/') || x[2] !== 0),
        );
      if (!q) items.sort((x, y) => Number(pinned.has(y[0])) - Number(pinned.has(x[0])));
      if (res !== null) items.unshift([query.value + ' = ' + res, 'Calculator', 5]);
      if (q && !q.startsWith('/'))
        items.push(['Google  ' + query.value, 'Search', 14], ['Ask  ' + query.value, 'Ask', 9]);
    } else {
      items = task[6].map((s, j) => [s, task[1], j]);
      if (scene === 5 && res !== null)
        items = [[query.value + ' = ' + res, 'Calculator', res === 300 ? 0 : 1]];
      else items = items.filter((x) => x[0].toLowerCase().includes(q));
      if (q && [7, 8, 9, 14].includes(scene) && !items.length) items = [[query.value, task[1], -5]];
    }
    idx = Math.max(0, Math.min(idx, items.length - 1));
    if (!items.length) list.append(el('p', 'No matches. Try a shorter search.', 'empty'));
    items.forEach(([label, icon, id], i) => {
      let row = el('button', undefined, 'rr'),
        name = el('span');
      let pos = label.toLowerCase().indexOf(q);
      if (q && pos >= 0)
        name.append(
          label.slice(0, pos),
          el('mark', label.slice(pos, pos + q.length)),
          label.slice(pos + q.length),
        );
      else name.textContent = label;
      let g = glyph(icon);
      if (appArt[label]) {
        g = new Image();
        g.src = appArt[label];
        g.alt = '';
      }
      row.append(g, name);
      if (pinned.has(label)) row.append(glyph('Pin'));
      if (i === idx) {
        row.append(el('b', $('command').textContent));
        row.setAttribute('aria-current', 'true');
      }
      row.onclick = () => {
        idx = i;
        choose();
      };
      list.append(row);
    });
    let current = list.querySelector('[aria-current]');
    if (current) {
      if (
        current.offsetTop < list.scrollTop ||
        current.offsetTop + current.offsetHeight > list.scrollTop + list.clientHeight
      )
        list.scrollTop = current.offsetTop;
    }
    const count = items.length - (active < 0 && !menu && q && !q.startsWith('/') ? 2 : 0);
    $('count').textContent = count + ' ' + (count === 1 ? 'match' : 'matches');
    $('mini').hidden = count > 0;
  }
  function say(t) {
    if (!t.includes('inned:')) click(5);
    $('tip').hidden = false;
    $('tip').textContent = t;
  }
  function enterTask(n) {
    if (document.hasFocus() && ac) click(6);
    if (!n) {
      story(0, true);
      return;
    }
    story(n);
    active = n;
    query.value = '';
    idx = 0;
    draw();
    query.focus({ preventScroll: true });
  }
  function choose() {
    let item = items[idx];
    if (!item) return;
    let [label, icon, id] = item;
    if (menu) {
      closeActions();
      if (id === -3) return enterTask(17);
      if (id === -2) {
        if (scene === 18 && active === 18 && actionFilter === 'Music') {
          pinned.add('Music');
          return finish();
        }
        if (pinned.has(actionFilter)) pinned.delete(actionFilter);
        else pinned.add(actionFilter);
        draw();
        say((pinned.has(actionFilter) ? 'Pinned: ' : 'Unpinned: ') + actionFilter);
        return;
      }
      return choose();
    }
    if (active < 0) {
      let res = calc(query.value);
      enterTask(id);
      if (id === 0) return finish();
      if (id === 5 && res !== null) {
        query.value = label.split(' = ')[0];
        draw();
        return choose();
      }
      return;
    }
    if ([4, 6, 7, 9, 10, 11, 14, 15, 16].includes(scene) && id > 0) {
      say(book[scene][4]);
      return;
    }
    if (id === -5) {
      say('This offline demo uses sample text. Try “' + book[scene][5] + '”.');
      return;
    }
    if (scene === 18) {
      if (id !== 0) return say('Choose Music to pin it.');
      pinned.add('Music');
      return finish();
    }
    if (scene === 19 || scene === 20) {
      if (id !== 0) return say('Only Stage Light is frozen.');
      return reviewFiles();
    }
    if (scene === 17) {
      tint(id);
      return finish();
    }
    if (id !== 0) {
      say('Not quite. ' + book[scene][4]);
      return;
    }
    if (scene === 7) {
      items = [];
      $('mini').hidden = true;
      list.replaceChildren(
        el('div', 'English → Vietnamese', 'eyebrow'),
        el('strong', 'Hello → Xin chào', 'answer'),
      );
      let copy = el('button', 'Copy ↵', 'doit');
      copy.onclick = finish;
      list.append(copy);
      $('command').textContent = 'Copy';
      copy.focus({ preventScroll: true });
      openResult = true;
      return;
    }
    if (scene === 12) {
      items = [];
      $('mini').hidden = true;
      list.replaceChildren(
        el('strong', 'Blood Rush', 'answer'),
        el('p', 'Review the extension before installing.', 'empty'),
      );
      let b = el('button', 'Preview extension ↵', 'doit');
      list.append(b);
      b.onclick = finish;
      b.focus({ preventScroll: true });
      openResult = true;
      return;
    }
    finish();
  }
  function reviewFiles() {
    items = [];
    openResult = true;
    $('mini').hidden = true;
    list.replaceChildren();
    let box = el('div', undefined, 'payoff'),
      confirm = el('button', scene === 19 ? 'Force quit' : 'Review', 'doit'),
      cancel = el('button', 'Cancel', 'doit');
    box.append(el('strong', scene === 19 ? 'Force quit Stage Light?' : 'Fieldnote.app · 84 MB'));
    cancel.onclick = () => enterTask(scene);
    confirm.onclick = finish;
    if (scene === 19) box.append(el('p', 'Unsaved changes in this demo app will be lost.'));
    else {
      let total = el('p', '84 MB selected'),
        checks = [],
        paths = ['Application Support · 40 MB', 'Caches · 12 MB'],
        summary = el('small', 'Keep related files by leaving them unchecked.');
      const refresh = () => {
        checks[0].checked = checks[1].checked && checks[2].checked;
        total.textContent = 84 + 40 * checks[1].checked + 12 * checks[2].checked + ' MB selected';
      };
      for (let s of ['Select all', ...paths]) {
        let l = el('label'),
          c = el('input');
        c.type = 'checkbox';
        checks.push(c);
        l.append(c, s);
        box.append(l);
        c.onchange = () => {
          if (c === checks[0]) checks.slice(1).forEach((b) => (b.checked = c.checked));
          refresh();
        };
      }
      box.append(total, summary);
      confirm.onclick = () => {
        box.replaceChildren(
          el('strong', 'Move to Trash?'),
          el('p', 'Fieldnote.app'),
          ...paths.filter((x, i) => checks[i + 1].checked).map((x) => el('small', x)),
          total,
          confirm,
          cancel,
        );
        confirm.textContent = 'Move to Trash';
        confirm.onclick = finish;
        confirm.focus({ preventScroll: true });
      };
    }
    box.append(confirm, cancel);
    list.append(box);
    $('command').textContent = scene === 19 ? 'Confirm' : 'Review';
    cancel.focus({ preventScroll: true });
  }
  function finish() {
    let task = book[scene];
    progress.add(scene);
    click(scene === 20 ? 10 : 2);
    story(scene);
    active = scene;
    items = [];
    list.replaceChildren();
    const box = el('div', undefined, 'payoff');
    box.append(glyph(task[1]), el('strong', task[0]), el('p', task[7]));
    if (scene === 2) {
      let note = el('textarea');
      note.value = '01. Redline\n02. Paper Moon\n03. Night Shift';
      note.setAttribute('aria-label', 'Edit the floating setlist');
      box.append(note);
    }
    if (scene === 6) {
      let bars = el('div', undefined, 'graph');
      for (let v of [14, 8, 12, 35, 27, 32, 16, 26, 33, 40, 30, 32, 48, 36, 26, 42]) {
        let b = el('i');
        b.style.height = v * 2 + '%';
        bars.append(b);
      }
      box.append(bars, el('small', 'Safari 42%   •   Notes 8%   •   Music 3%'));
    }
    if ([1, 7, 8, 10, 11].includes(scene)) {
      let draft = el('textarea');
      draft.value = [
        '',
        '4091',
        '',
        '',
        '',
        '',
        '',
        'Xin chào',
        'Doors open at nine.',
        '',
        'Use Gate A on the east side. Show your ticket at the door.',
        '🔥',
      ][scene];
      draft.setAttribute('aria-label', 'Draft message · demo only');
      box.append(el('small', 'Crew chat / draft'), draft);
    }
    if (scene === 0) {
      let song = el('button', songs[theme][0] + ' / ' + (sound ? 'Pause' : 'Listen'), 'trackCtl');
      song.disabled = $('audio').disabled;
      song.onclick = () => {
        $('audio').click();
        song.textContent = songs[theme][0] + ' / ' + (sound ? 'Pause' : 'Listen');
      };
      box.append(song);
    }
    if (scene === 17) {
      box.append(el('p', colors[theme][0] + ' · ' + songs[theme][0]));
    }
    let more = el('button', progress.size === book.length ? 'Play again ↺' : 'Next cue →', 'doit');
    more.onclick = advance;
    box.append(more);
    list.append(box);
    $('count').textContent = '✓ done';
    $('command').textContent = 'Next';
    $('next').hidden = false;
    $('mini').hidden = true;
    openResult = true;
    $('objective').textContent = task[7];
    more.focus({ preventScroll: true });
  }
  function advance() {
    if (progress.size === book.length) {
      progress.clear();
      pinned.clear();
      return enterTask(1);
    }
    let n =
      order.find((v, i) => i > order.indexOf(scene) && !progress.has(v)) ??
      order.find((v) => !progress.has(v));
    story(n);
    if (n !== 0) enterTask(n);
  }
  function help() {
    if (scene === 0) {
      story(0);
      query.focus({ preventScroll: true });
    } else enterTask(scene);
    if (book[scene][5]) {
      query.value = book[scene][5];
      draw();
    }
  }
  function closeActions() {
    click(4);
    menu = false;
    query.value = stored;
    idx = returnScene;
    draw();
  }
  function actions() {
    if (menu) return closeActions();
    if (!items.length || openResult) return;
    click(11);
    stored = query.value;
    actionFilter = items[idx][0];
    returnScene = idx;
    menu = true;
    idx = 0;
    query.value = '';
    draw();
    query.focus({ preventScroll: true });
  }
  function back() {
    click(4);
    if (menu) return closeActions();
    if (query.value) {
      query.value = '';
      idx = 0;
      openResult = false;
      return draw();
    }
    story(scene);
  }
  query.oninput = () => {
    idx = 0;
    openResult = false;
    draw();
    click(0);
  };
  rail.onkeydown = (e) => {
    if (e.key === '/' || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) e.stopPropagation();
    if (e.isComposing || e.target.tagName === 'TEXTAREA') return;
    if (e.key === 'Escape') {
      e.preventDefault();
      back();
      query.focus({ preventScroll: true });
    }
    if (e.altKey && !e.metaKey && ['KeyM', 'KeyV', 'KeyI', 'KeyT', 'KeyN'].includes(e.code)) {
      e.preventDefault();
      enterTask({ KeyM: 6, KeyV: 1, KeyI: 8, KeyT: 7, KeyN: 2 }[e.code]);
      return;
    }
    if (e.ctrlKey && ['j', 'k'].includes(e.key)) {
      if (items.length) {
        e.preventDefault();
        idx = (idx + (e.key === 'j' ? 1 : -1) + items.length) % items.length;
        draw();
      }
      return;
    }
    if (e.metaKey || e.ctrlKey) {
      if (e.metaKey && /^[1-9]$/.test(e.key) && items[+e.key - 1]) {
        e.preventDefault();
        idx = +e.key - 1;
        choose();
        return;
      }
      if (e.key.toLowerCase() === 'p' && items[idx] && !menu) {
        e.preventDefault();
        actions();
        idx = 1;
        choose();
        return;
      }
      if (e.key.toLowerCase() === 'k') {
        e.preventDefault();
        actions();
      }
      if (e.key === ',') {
        e.preventDefault();
        enterTask(17);
      }
      if (['g', 'j'].includes(e.key.toLowerCase())) {
        e.preventDefault();
        enterTask(e.key.toLowerCase() === 'g' ? 14 : 9);
      }
      return;
    }

    if (e.target !== query) return;
    if (e.key === 'Tab' && query.value && !e.shiftKey && items[idx]?.[2] >= 0 &&
        items[idx][0].toLowerCase().startsWith(query.value.toLowerCase()) && query.value !== items[idx][0]) {
      e.preventDefault();
      query.value = items[idx][0];
      idx = 0;
      draw();
      return;
    }
    if (e.key === 'Enter') {
      e.preventDefault();
      if (openResult) list.querySelector('.doit')?.click();
      else choose();
    }
    if (['ArrowDown', 'ArrowUp'].includes(e.key) && items.length) {
      e.preventDefault();
      idx = (idx + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length;
      draw();
      click(1);
    }
  };
  $('railBack').onclick = back;
  $('menuKey').onclick = actions;
  $('prefs').onclick = () => enterTask(17);
  $('go').onclick = () => (openResult ? list.querySelector('.doit')?.click() : choose());
  $('next').onclick = advance;
  $('nudge').onclick = help;
  all('#chapters button').forEach(
    (btn, i) =>
      (btn.onclick = () => {
        enterTask(acts[i][0]);
        $('lab').scrollIntoView({ block: 'start' });
      }),
  );
  all('#commands button').forEach((btn, i) => (btn.onclick = () => enterTask(i ? 9 : 14)));
  $('free').onclick = () => {
    story(0);
    query.value = '/';
    draw();
    query.focus({ preventScroll: true });
    rail.scrollIntoView({ block: 'center' });
  };
  story(1);
  active = 1;
  draw();
  themeUi();
  begin(0);
  if (!reduce.matches) {
    bounce($('star').firstChild);
    ['d', 'do', 'doo', 'door'].forEach((s, i) =>
      setTimeout(
        () => {
          if (!human && !document.hidden) {
            f.value = s;
            render();
          }
        },
        1600 + i * 180,
      ),
    );
  }
})();
