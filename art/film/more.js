// MORE README CLIPS: notes, ask, whats-new, search. Each one is a joke with the mosquito of the film, then the real window from a recording.
if (take && ['notes', 'ask', 'whats-new', 'search'].includes(ONE)) {
  const { rings, win, keys, many } = KIT, { face, skin, pleased, flap, spring, bump } = CLOSE, ink = SHOTS.ink, F = [], RED = '#e8324c', BONE = '#f2efe8';
  for (let i = 0; i < take.n; i++) { F[i] = shot_(`${ONE}/${String(i).padStart(4, '0')}.png`); } CLIP_LOADS.push(...F.map(i => i.decode()));
  const at = i => F[clamp(Math.round(i), 0, take.n - 1)], pressed = (k, n = 0) => take.keys.filter(x => x[1] === k)[n][0], tap = (t, a) => Math.sin(Math.PI * seg(t, a, a + .24));
  const front = q => { q.fillStyle = '#000'; q.fillRect(0, 0, 2048, 840); q.fillStyle = q.strokeStyle = '#fff'; };
  // The dark comes and goes at both ends, so the loop has no flash.
  const edge = (t, len) => { const a = Math.max(1 - sm(seg(t, 0, .20)), sm(seg(t, len - .28, len - .03))); if (a > 0) { g.fillStyle = `rgba(0,0,0,${a})`; g.fillRect(0, 0, 1728, 1080); } };
  // Q 6: the part of the block's front, from the left, that is written in blood. Q 10: asleep, the lid all the way down and one curved line. Q 11: the head turns.
  const bite = (name, len, o) => SHOT(name, { ...ink, len, still: false, glsl: many(face(ENGRAVED.glsl), [['p.xz=rot(HY)*p.xz;', 'p.xz=rot(HY+Q[11])*p.xz;']]), core: many(skin(ENGRAVED.core), [['c*=1.-smoothstep(.010,.005,abs(e)); }', 'c*=1.-smoothstep(.010,.005,abs(e)); if(Q[10]>.5){ float v=q.y+.055-q.x*q.x*5.0; c=max(INK*(.50+.45*sat(w*1.2)),INK*rim*.8)*(1.-.97*smoothstep(.0215,.0150,abs(v))*smoothstep(.118,.104,abs(q.x))); } }'], ['INK*.95*x', 'mix(INK*.95,RED*1.3,step(face(p).x,Q[6]))*x']]), ...o,
    state(t) { const s = ink.state(o.tau(t)), P = s.P, Q = [0]; for (let i = 28; i < 32; i++) P[i] = 0; P[7] = 0; Object.assign(s, { cam: [-.24, .80, 5.75], ta: [-.06, .56, 0], focus: 5.4, lit: 1, Q }); Q[6] = Q[7] = Q[9] = Q[10] = Q[11] = 0; o.pose(P, Q, t, s); return s; } });
  const page = (im, x, y, k, up) => { g.drawImage(rings(864, 540), 0, 0); if (up > 0) win(im, x, y + 70 * (1 - up), k, up); const f = g.createLinearGradient(0, 860, 0, 1080); f.addColorStop(0, '#07070700'); f.addColorStop(1, '#070707e8'); g.fillStyle = f; g.fillRect(0, 860, 1728, 220); };

  // Seconds of the clip, and the picture of the recording that shows then: waiting goes faster than doing.
  const playing = list => e => { const i = Math.max(1, list.findIndex(p => e < p[0])), [x, a] = list[i - 1], [y, b] = list[i]; return lerp(a, b, seg(e, x, y)); };

  // NOTES. A task is done, and the box is ticked with what came out of it. Then the note itself floats, moves and grows.
  if (ONE === 'notes') {
    const HIT = 1.95, SHOW = 3.05, LEN = 7.0, k = 1.45, TASK = 'swat the mosquito';
    bite('notes', LEN, {
      tau: t => t < 1.05 ? .30 + t * 1.0 : t < HIT ? lerp(2.62, 3.9, seg(t, 1.05, HIT)) : 3.9 + (t - HIT) * .95,
      pose(P, Q, t) { pleased(P, Q); P[0] = .12 + .55 * (P[0] - .12); if (t > HIT + .10) Q[6] = .165; },
      paint(q, t) { front(q); const a = t - HIT - .10; q.font = mono(122, 700); q.fillText(TASK, 400, 250);
        if (a < 0) { q.lineWidth = 15; q.beginPath(); q.roundRect(196, 150, 112, 112, 24); q.stroke(); return; }
        const s = 1 + .30 * Math.exp(-7 * a) * Math.cos(18 * a); q.save(); q.translate(252, 214); q.scale(s, s); q.beginPath(); q.moveTo(0, -86); q.bezierCurveTo(22, -40, 50, -14, 50, 18); q.arc(0, 18, 50, 0, Math.PI); q.bezierCurveTo(-50, -14, -22, -40, 0, -86); q.fill(); q.restore();
        q.fillRect(392, 204, 1262 * out(seg(a, .10, .42)), 13); },
      words(t) {
        if (t + 1 / 120 >= SHOW) { const e = t - SHOW, up = out(seg(e, .02, .34)), mv = sm(seg(e, .66, 1.24)), gr = seg(e, 1.50, 2.55), im = at(21 + 37 * gr), w = im.width * k, h = im.height * k, x = lerp(700, 168, mv), y = lerp(400, 40, mv);
          g.drawImage(rings(864, 540), 0, 0); g.save(); g.globalAlpha = up; g.translate(0, 60 * (1 - up)); g.shadowColor = '#000'; g.shadowBlur = 70; g.imageSmoothingQuality = 'high'; g.drawImage(im, x, y, w, h); g.restore();
          keys(['⌘', '↵'], 344, 880, sm(seg(e, .02, .2)) * (1 - sm(seg(e, .55, .7))), tap(e, .14));
          // The pointer takes the bar at the top, then the corner.
          const go = sm(seg(e, .30, .62)), over = sm(seg(e, 1.26, 1.47)), left = sm(seg(e, 2.65, 3.0)), bar = [x + 420, y + 56], cor = [x + w - 20, y + h - 20]; let p = [lerp(1500, bar[0], go), lerp(150, bar[1], go)]; p = [lerp(p[0], cor[0], over) + 90 * left, lerp(p[1], cor[1], over) - 60 * left];
          g.save(); g.globalAlpha = sm(seg(e, .30, .42)); g.translate(...p); g.scale(2.5, 2.5); g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 17); g.lineTo(4, 13.4); g.lineTo(6.6, 19.4); g.lineTo(9.6, 18.1); g.lineTo(7, 12.3); g.lineTo(12.2, 12.3); g.closePath(); g.fillStyle = '#000'; g.strokeStyle = BONE; g.lineWidth = 1.5; g.lineJoin = 'round'; g.fill(); g.stroke(); g.restore(); }
        edge(t, LEN); }
    });
  }

  // ASK. It drinks, it is asked, and it looks as if it did nothing. The window tells.
  if (ONE === 'ask') {
    const STOP = 1.35, GO = 2.75, SHOW = 3.25, LEN = 6.9, k = 1.46, j = pressed('⌘J'), play = playing([[0, j - 11], [.36, j], [1.20, j + 42], [3.65, j + 132], [9, j + 300]]);
    bite('ask', LEN, {
      tau: t => t < STOP ? .30 + t * 1.05 : 2.72,
      pose(P, Q, t) { pleased(P, Q); const a = t - STOP, L = sm(seg(a, .18, .30)) * (1 - sm(seg(a, .62, .74))), R = sm(seg(a, .62, .74)) * (1 - sm(seg(a, 1.08, 1.18))), f = t - GO; P[0] = .12 + .75 * (P[0] - .12);
        if (a > 0) { Q[8] = 0; P[8] = 1 - .92 * bump(a, 1.12, 1.28); P[9] = 1 + .20 * spring(a, 14, 7); P[10] = -.48 * L + .48 * R; P[11] = .15 * (L + R); Q[11] = .62 * L - .38 * R; /* a highlight that leaves the eye looks like a bite in it */ P[12] = .4 * sm(seg(a, 0, .12)); P[13] = -1; P[3] = .24 * sm(seg(a, 0, .16)); P[14] = -.09 * Math.exp(-7 * a) * Math.sin(16 * a); P[16] = .22 * spring(a, 14, 7); P[15] = 0; }
        if (f > 0) { P[15] = flap(t); P[29] = 3.6 * f * f * 2 + .25 * f; P[28] = -2.6 * f * f * 2; P[30] = .5 * sm(seg(f, 0, .3)); } },
      paint(q) { front(q); q.font = mono(168, 700); q.fillText('why am i itchy?', 262, 262); },
      words(t) { if (t + 1 / 120 >= SHOW) { const e = t - SHOW; page(at(play(e)), 47, 40, k, out(seg(e, 0, .30))); keys(['⌘', 'J'], 1660, 880, sm(seg(e, .02, .2)), tap(e, .30)); } edge(t, LEN); }
    });
  }

  // SEARCH. It looks for a vein the way it looks for a word: nothing, nothing, there. Then one word finds a thing of every kind.
  if (ONE === 'search') {
    const PECK = [.38, 1.06, 1.80], HOP = [.72, 1.44], AT = [.72, -.42, 0], FOUND = PECK[2] + .10, SHOW = 3.15, LEN = 7.2, k = 1.46, key = pressed('n'), dn = take.keys.filter(x => x[1] === 'down').map(x => x[0]), END = pressed('s');
    const play = playing([[0, key - 6], [.36, key], [1.02, END], [1.42, dn[0]], [1.90, dn[1]], [2.32, dn[2]], [2.38, dn[3]], [2.80, dn[4]], [2.86, dn[5]], [3.7, dn[5] + 26], [9, dn[5] + 34]]), KIND = [[1.10, 'an app'], [1.46, 'a feature'], [1.94, 'a setting'], [2.40, 'a note'], [2.90, 'a file']];
    bite('search', LEN, {
      tau: t => t < FOUND ? .05 : .38 + (t - FOUND) * 1.0,
      pose(P, Q, t) { pleased(P, Q); const a = t - FOUND, hop = HOP.map(h => seg(t, h, h + .24)), air = hop.reduce((s, h) => s + Math.sin(Math.PI * h), 0), down = PECK.map((p, i) => sm(seg(t, p, p + .10)) * (i < 2 ? 1 - sm(seg(t, p + .20, p + .32)) : 1)), dip = down.reduce((s, x) => s + x, 0);
        P[28] = lerp(lerp(AT[0], AT[1], sm(hop[0])), AT[2], sm(hop[1])); P[29] = .26 * air; P[15] = air > .01 ? flap(t) : 0; P[30] = -.10 * Math.sin(2 * Math.PI * hop[0]) - .08 * Math.sin(2 * Math.PI * hop[1]); P[3] = .22 * (1 - dip); P[14] = -.05 * dip * Math.exp(-6 * Math.max(0, t - PECK.findLast(p => t >= p)));
        if (a < 0) { P[24] = -.12; P[8] = 1; Q[8] = 0; P[9] = 1; P[10] = .3 * (sm(hop[0]) - sm(hop[1])); P[12] = .35 * (1 - dip); P[13] = -1; } else { P[24] = Math.max(-.12, P[24] * sm(seg(a, 0, .30)) - .12 * (1 - sm(seg(a, 0, .30)))); P[0] = .12 + 1.5 * (P[0] - .12); } },
      paint(q, t) { front(q); q.font = mono(195, 700); q.fillText('matches', 420, 262); const r = sm(seg(t, FOUND + .12, FOUND + .50)), n = t < PECK[2] ? 1 + .10 * PECK.slice(0, 2).reduce((s, p) => s + bump(t, p + .08, p + .24), 0) : 1; q.save(); q.beginPath(); q.rect(170, 84, 130, 200); q.clip(); q.translate(238, 192); q.scale(n, n); q.translate(-238, -192); q.fillText('0', 180, 262 - 215 * r); if (r > 0) q.fillText('8', 180, 477 - 215 * r); q.restore(); },
      words(t) { if (t + 1 / 120 >= SHOW) { const e = t - SHOW; page(at(play(e)), 47, 40, k, out(seg(e, 0, .30))); const got = KIND.findLast(([a]) => e >= a);
          if (!got) { const n = take.keys.filter(x => x[1] !== 'down' && play(e) >= x[0] - 1).map(x => x[1]); if (n.length) { const s = [.36, .52, .68, .84, .99][n.length - 1]; keys(n, 1660, 880, 1, tap(e, s - .06)); } }
          else { const s = got[1], w = s.length * 43 + 72, u = out(seg(e, got[0], got[0] + .16)), x = 1660 - w, y = 884 + 18 * (1 - u); g.save(); g.globalAlpha = got === KIND[0] ? u : 1; g.shadowColor = '#0a0a0a'; g.shadowBlur = 50; g.beginPath(); g.roundRect(x, y, w, 124, 28); g.fillStyle = '#4a121d'; g.fill(); g.shadowBlur = 0; g.lineWidth = 5; g.strokeStyle = RED; g.stroke(); g.fillStyle = BONE; g.font = mono(72, 700); g.fillText(s, x + 36, y + 86); g.restore(); } }
        edge(t, LEN); }
    });
  }

  // WHAT'S NEW. The update comes while it sleeps: it wakes up as 1.0 and looks at itself.
  if (ONE === 'whats-new') {
    const UP = .85, WAKE = 1.95, SHOW = 3.1, LEN = 7.2, k = 1.46, a0 = pressed('↑'), a1 = pressed('↵'), a2 = pressed('↓');
    const play = playing([[0, a0 - 10], [.42, a0], [.98, a1], [2.05, a2], [3.80, a2 + 98], [9, a2 + 200]]);
    bite('whats-new', LEN, {
      tau: () => .05,
      pose(P, Q, t) { const s = t - UP, a = t - WAKE; Q[8] = Q[10] = a < 0 ? 1 : 0; P[8] = 1; P[10] = 0; P[11] = 0; P[13] = -1; P[24] = -.12; P[0] = lerp(.12, 1, [0, .30, .60].reduce((v, d) => v + spring(s - d, 13, 7) / 3, 0)); P[3] = -.05 + .03 * Math.sin(t * 3.2); P[14] = .035 * Math.sin(t * 3.2); P[16] = -.10;
        if (a > 0) { P[9] = 1 + .24 * spring(a, 14, 6); P[12] = sm(seg(a, 0, .1)); P[16] = .24 * spring(a, 14, 6); P[14] = -.12 * Math.exp(-6 * a) * Math.sin(17 * a); P[29] = .34 * bump(a, .02, .30); P[15] = a < .32 ? flap(t) : 0; P[3] = .16 * sm(seg(a, .0, .15)); const b = sm(seg(a, .46, .66)); P[10] = -.45 * b; P[11] = -.7 * b; Q[11] = 1.0 * b; } },
      paint(q, t) { front(q); q.font = mono(195, 700); q.fillText('Muỗi', 180, 262); const roll = i => sm(seg(t, UP + .10 + i * .16, UP + .62 + i * .16)); [['0', '1'], ['.', '.'], ['9', '0']].forEach(([a, b], i) => { const x = 765 + i * 117, r = a === b ? 0 : roll(i); q.save(); q.beginPath(); q.rect(x - 2, 84, 121, 200); q.clip(); q.fillText(a, x, 262 - 215 * r); if (r > 0) q.fillText(b, x, 477 - 215 * r); q.restore(); }); },
      words(t) { if (t + 1 / 120 < WAKE) for (let i = 0; i < 4; i++) { const u = (t + .55 - i * .62) / 1.5; if (u <= 0 || u >= 1) continue; g.globalAlpha = Math.sin(Math.PI * u) * (1 - sm(seg(t, WAKE - .12, WAKE - .02))); g.fillStyle = BONE; g.font = mono(44 + 40 * u, 700); g.fillText('z', 1155 + 150 * u + 22 * Math.sin(u * 6), 330 - 210 * u); g.globalAlpha = 1; }
        if (t + 1 / 120 >= SHOW) { const e = t - SHOW; page(at(play(e)), 47, 40, k, out(seg(e, 0, .30))); const up = .36, en = .92, dn = 1.99; if (e < en - .20) keys(['↑'], 1660, 880, sm(seg(e, .02, .2)), tap(e, up)); else if (e < dn - .5) keys(['↵'], 1660, 880, 1, tap(e, en)); else keys(['↓'], 1660, 880, 1, tap(e, dn)); } edge(t, LEN); }
    });
  }
}
