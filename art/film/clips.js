// README CLIPS. Silent loops that show one feature and its key: the real window, a joke with the engraved mosquito of ink.js, and what changed.
// The windows are recordings of the app in the folder CAPTURES, checked by take.sh. They are cut and scaled here, never redrawn.
const shot_ = src => { const i = new Image(); i.src = CAPTURES + src; return i; };
// Recordings have 30 frames a second. A clip plays pieces of one, as [first, last, speed], cut around the key presses.
const ONE = location.hash.slice(1), REEL = {}, take = typeof TAKES === 'undefined' ? null : TAKES[ONE], // the film itself runs without recordings
   APP = take && ['monitor', 'improve'].includes(ONE) ? { [ONE]: shot_(ONE + '.png') } : {},
   when = (key, i = 0) => take.keys.filter(k => k[1] === key)[i][0];
const PLAY = { monitor: () => { const k = when('⌘K'), r = when('↵'), q = when('↵', 1); return [[k - 1, r + 22, 1.25], [q - 3, q + 1, 1], [q + 14, q + 74, 1]]; }, open: () => [[6, 60, 1]], clipboard: () => [[4, 62, 1]], improve: () => [[0, 118, 1]] }[ONE]?.() || [];
for (const [a, b] of PLAY) for (let i = a; i <= Math.min(b, take.n - 1); i++) REEL[i] = shot_(`${ONE}/${String(i).padStart(4, '0')}.png`);
// The frame at a time.
const reel = (t, from = 0, to = PLAY.length) => { let f = 0; for (const [a, b, v] of PLAY.slice(from, to)) { const n = (b - a) / v / 30; if (t < n) return Math.min(take.n - 1, Math.round(a + t * v * 30)); t -= n; f = b; } return Math.min(take.n - 1, f); };
const CLIP_LOADS = [...Object.values(APP), ...Object.values(REEL)].map(i => i.decode());
{
  const BONE = '#f2efe8', RED = '#e8324c';
  // The dark behind a window: the film's dots, in rings round one point.
  const rings = (() => { let c; return (x, y) => { if (!c) { c = document.createElement('canvas'); c.width = 1728; c.height = 1080; const q = c.getContext('2d'); q.fillStyle = '#070707'; q.fillRect(0, 0, 1728, 1080); q.fillStyle = BONE; for (let r = 14; r < 1900; r += 14) for (let i = 0, n = Math.round(6.2832 * r / 14); i < n; i++) { const a = 6.2832 * i / n + r, X = x + r * Math.cos(a), Y = y + r * Math.sin(a); if (X < 0 || Y < 0 || X > 1728 || Y > 1080) continue; q.globalAlpha = .20; q.beginPath(); q.arc(X, Y, 1.2 + 1.3 * Math.max(0, Math.sin(r / 95)), 0, 6.2832); q.fill(); } } return c; }; })();
  const win = (im, x, y, k, a = 1) => { const w = im.width * k, h = im.height * k; g.save(); g.globalAlpha = a; g.shadowColor = '#000'; g.shadowBlur = 60; g.beginPath(); g.roundRect(x, y, w, h, 46 * k); g.fillStyle = '#0a0a0a'; g.fill(); g.shadowBlur = 0; g.clip(); g.imageSmoothingQuality = 'high'; g.drawImage(im, x, y, w, h); g.restore(); g.save(); g.globalAlpha = a; g.lineWidth = 3; g.strokeStyle = '#3a3a3e'; g.beginPath(); g.roundRect(x, y, w, h, 46 * k); g.stroke(); g.restore(); };
  // Keys as in the app's footer, big enough to read in a table. press: 0 up, 1 down.
  const keys = (list, right, y, a, press) => { if (a <= 0) return; const s = 128; g.save(); g.globalAlpha = a; g.textAlign = 'center'; let x = right; [...list].reverse().forEach((c, i) => { const hot = i === 0; x -= s; const d = 12 * press; g.beginPath(); g.roundRect(x, y + 12, s, s, 28); g.fillStyle = hot ? RED : '#3a3a3e'; g.fill(); g.beginPath(); g.roundRect(x, y + d, s, s, 28); g.fillStyle = hot ? '#4a121d' : '#1b1b1e'; g.fill(); g.lineWidth = 5; g.strokeStyle = hot ? RED : '#4a4a50'; g.stroke(); g.fillStyle = BONE; g.font = mono(c === '⌘' ? 88 : 66, 700); g.fillText(c, x + s / 2, y + d + (c === '⌘' ? 96 : 88)); x -= 20; }); g.restore(); };
  const swap = (s, a, b) => { if (s.split(a).length !== 2) throw new Error('clips.js: the film has changed near ' + a.slice(0, 50)); return s.replace(a, () => b); };

  // MONITOR. The app that eats the processor is the mosquito: it sits on its own row and gets fat. Force quit is the fist.
  // The mosquito, the fist and the blood are the engraved ones of ink.js. The row on the block is cut out of the capture.
  if (take && ONE === 'monitor') {
    const ink = SHOTS.ink, SIP = 1.7, ASK = 4.35, HIT = 5.75, END = 8.05, LEN = 9.7, k = 1.9, r1 = when('↵');
    SHOT('monitor', {
      ...ink, len: LEN, still: true, core: swap(ink.core, 'INK*.30*x', 'INK*.95*x'),
      state(t) { const Tc = t + 1 / 120, s = ink.state(Tc < ASK ? clamp(t - SIP, 0, 2.7) : lerp(2.72, 5.0, clamp((t - HIT) / (END - HIT)))); s.P[7] = 0; s.cam = [-.24, .80, 5.75]; s.ta = [-.06, .52, 0]; s.focus = 5.4; return s; },
      paint(q) { q.fillStyle = '#000'; q.fillRect(0, 0, 2048, 840); q.imageSmoothingQuality = 'high'; q.filter = 'grayscale(1) contrast(1.6) brightness(1.1)'; q.drawImage(APP.monitor, 66, 176, 396, 56, 190, 70, 1660, 235); q.filter = 'none'; },
      words(t) {
        const Tc = t + 1 / 120, tap = at => Math.sin(Math.PI * seg(t, at, at + .24)); if (Tc >= SIP && Tc < ASK) return;
        if (Tc >= HIT && Tc < END) { const at = HIT + (3.9 - 2.72) / 2.28 * (END - HIT) - .10; keys(['↵'], 200, 72, sm(seg(t, at - .30, at - .16)), tap(at)); return; }
        const ask = Tc >= ASK && Tc < HIT, [x, y] = ask ? [-520, -770] : [110, 96], up = t < SIP ? out(seg(t, .50, .95)) : 1 - sm(seg(t, LEN - .30, LEN - .05));
        g.drawImage(rings(110 + 410 * k, 96 + 206 * k), 0, 0); if (up > 0) win(ask ? REEL[Math.min(r1 + 22, r1 - 14 + Math.round((t - ASK) * 30))] : t < SIP ? APP.monitor : REEL[reel(t - END, 2)], x, y + 70 * (1 - up), k, up);
        if (!ask) { const f = g.createLinearGradient(0, 820, 0, 1080); f.addColorStop(0, '#07070700'); f.addColorStop(1, '#070707e0'); g.fillStyle = f; g.fillRect(0, 820, 1728, 260); }
        if (t < SIP) keys(['⌥', 'M'], 1640, 868, sm(seg(t, .02, .2)), tap(.36)); if (ask) keys(['↵'], 318, 868, 1, tap(ASK + 14 / 30 - .06));
      }
    });
  }

  // Three more jokes with the same engraved mosquito. P 28 and 29 move it, 30 turns it, 31 moves the block it sits on.
  const eng = SHOTS.ink, many = (s, list) => list.reduce((s, [a, b]) => swap(s, a, b), s);
  const GL = many(eng.glsl, [['p-=CP; p.xz', 'p-=CP+vec3(P[28],P[29],0.); p.y-=.8; p.xy=rot(P[30])*p.xy; p.y+=.8; p.xz'], ['vec3(0,-.42,-.50)', 'vec3(0,-.42+P[31],-.50)'], ['(p.y+.84)/.84', '(p.y+.84-P[31])/.84']]), CORE = many(eng.core, [['INK*.30*x', 'INK*.95*x'], ['c=rings(p,13.', 'c=rings(p-vec3(0,P[31],0),13.']]);
  window.ENGRAVED = { glsl: GL, core: CORE };
  window.KIT = { rings, win, keys, many };
  const fade = (t, len) => 1 - sm(seg(t, len - .30, len - .05)), tapAt = (t, at) => Math.sin(Math.PI * seg(t, at, at + .24)), scene = (name, o) => SHOT(name, { ...eng, core: CORE, glsl: GL, ...o, state(t) { const s = eng.state(clamp(o.tau(t), 0, 5)); s.P[7] = 0; for (let i = 28; i < 32; i++) s.P[i] = 0; s.cam = [-.24, .80, 5.75]; s.ta = [-.06, .52, 0]; s.focus = 5.4; s.lit = fade(t, o.len); o.pose?.(s.P, t, s); return s; } });
  const cutout = (q, im, [x, y, w, h], X, Y, W, light = 1.1) => { q.save(); q.imageSmoothingQuality = 'high'; q.filter = `grayscale(1) brightness(${light}) contrast(2.4)`; q.drawImage(im, x, y, w, h, X, Y, W, W * h / w); q.restore(); }, blank = q => { q.fillStyle = '#000'; q.fillRect(0, 0, 2048, 840); };
  const window_ = (im, x, y, k, up, foot = true) => { g.drawImage(rings(889, 487), 0, 0); if (up > 0) win(im, x, y + 70 * (1 - up), k, up); if (foot) { const f = g.createLinearGradient(0, 820, 0, 1080); f.addColorStop(0, '#07070700'); f.addColorStop(1, '#070707e0'); g.fillStyle = f; g.fillRect(0, 820, 1728, 260); } };

  // OPEN. It is a launcher: ↵ launches the mosquito that sits on the button.
  if (take && ONE === 'open') {
    const SIT = 2.15, HIT = 4.55, len = 6.9, last = take.n - 1;
    scene('open', {
      len, still: true, tau: t => t < HIT - .55 ? (t - SIT) * 1.0 : 2.72 + .5 * seg(t, HIT - .55, HIT - .1),
      pose(P, t) { const a = t - HIT; P[1] = 9; P[31] = a < 0 ? -.10 * sm(seg(a, -.12, 0)) : .55 * Math.exp(-5.5 * a) * Math.sin(17 * a + .1) - .10 * Math.exp(-30 * a); P[29] = P[31]; if (a > 0) { P[29] = Math.max(P[31], 9.5 * a); P[28] = .9 * a; P[30] = -6.5 * a; P[14] = .30 * Math.min(1, a / .06); P[9] = lerp(P[9], 1.3, seg(a, 0, .06)); P[3] = lerp(P[3], -.10, seg(a, 0, .08)); P[13] = -1; } if (a > .5) { P[2] = 1; P[5] = 0; P[17] = 2; P[25] = 1; P[23] = eng.state(5.45 + Math.max(0, a - .85)).P[23] * (a > .85 ? 1 : 0); if (a > 1.55) P[23] = 1; P[24] = -.1; } },
      paint(q) { blank(q); const im = REEL[6]; cutout(q, im, [118, 182, 150, 50], 250, 84, 660); cutout(q, im, [1000, 182, 74, 50], 1480, 84, 326, 2.1); },
      words(t) { const Tc = t + 1 / 120; if (Tc < SIT) { const f = clamp(6 + Math.round((t - .35) * 30), 6, 60); window_(REEL[f], 110, 96, 1.9, out(seg(t, .05, .40))); const n = take.keys.filter(([k, c]) => c !== '↵' && f >= k); if (n.length) keys(n.map(k => k[1]), 1640, 868, 1, tapAt(t, .35 + (n.at(-1)[0] - 6) / 30)); } else keys(['↵'], 200, 72, sm(seg(t, HIT - .62, HIT - .42)) * fade(t, len), tapAt(t, HIT - .12)); }
    });
  }

  // CLIPBOARD. ↵ pastes the picture. The mosquito is where it lands.
  if (take && ONE === 'clipboard') {
    const SIT = 2.75, HIT = 5.2, len = 7.6, PIC = [514, 126, 574, 358];
    scene('clipboard', {
      len, still: true, tau: t => t < 4.0 ? (t - SIT) * 1.0 : t < HIT ? 2.72 + (t - 4.0) / (HIT - 4.0) * 1.18 : Math.min(4.33, 3.9 + (t - HIT)),
      pose(P, t) { P[27] = 0; if (t > HIT) P[17] = t - HIT; },
      glsl: many(GL, [['if(P[1]<4.1) d=U(d,fist(p));', 'if(P[1]<4.1) d=U(d,vec2(photo(p),20.));'], ['vec2 map(vec3 p){', 'float photo(vec3 p){ vec3 q=p-vec3(-.02,P[1]+1.02,-.12); q.xy=rot(-.035)*q.xy; return box(q,vec3(1.56,1.0,.05),.05); }\nvec2 map(vec3 p){']]),
      core: `#define HAS_WORLD\nvec3 screen(vec3 p){ return vec3(0); }\nvec3 world(vec3 p,vec3 n,float m,float w,float k,float a,float rim,float t,float ndv);\n` + many(CORE, [['vec3 shade(vec3 ro,vec3 rd){', `// The pasted picture, engraved: its own light makes the lines thick, and it is a sunset, so it is red.\nvec3 world(vec3 p,vec3 n,float m,float w,float k,float a,float rim,float t,float ndv){ vec3 q=p-vec3(-.02,P[1]+1.02,-.12); q.xy=rot(-.035)*q.xy; if(n.z<.6) return INK*(.10+.5*sat(w)); vec2 u=q.xy/vec2(1.47,.91); if(max(abs(u.x),abs(u.y))>1.) return INK*(.62+.30*sat(w)); vec3 C=texture(uTex,vec2((u.x*.5+.5)*560./2048.,1.-(460.+(.5-u.y*.5)*350.)/840.)).rgb; float l=dot(C,vec3(.45,.45,.1)); lod(17.,t,ndv); return mix(RED*1.05,INK,.10)*line(q.y*17.,.10+1.35*l); }\nvec3 shade(vec3 ro,vec3 rd){`]]),
      paint(q) { blank(q); const im = REEL[60]; cutout(q, im, [806, 966, 230, 52], 420, 92, 1000); q.drawImage(im, ...PIC, 0, 460, 560, 350); },
      words(t) { const Tc = t + 1 / 120; if (Tc < SIT) { window_(REEL[clamp(4 + Math.round((t - .95) * 30), 4, 62)], 110, 96, 1.9, out(seg(t, .42, .80))); if (t < 1.25) keys(['⌥', 'V'], 1640, 868, sm(seg(t, .02, .2)), tapAt(t, .32)); else keys(['↓'], 1640, 868, 1, tapAt(t, 1.27) + tapAt(t, 1.64)); } else keys(['↵'], 200, 72, sm(seg(t, HIT - .75, HIT - .55)) * fade(t, len), tapAt(t, HIT - .22)); }
    });
  }

  // IMPROVE. It drinks the wrong words, and the hiccup that follows is the right one.
  if (take && ONE === 'improve') {
    const SIT = 1.7, HIC = 4.25, END = 5.35, len = 8.0;
    scene('improve', {
      len, still: false, tau: t => t < HIC ? (t - SIT) * 1.06 : 2.7,
      pose(P, t) { const a = t - HIC; P[1] = 9; if (a > -.45 && a < 0) { P[8] = 1; P[9] = 1 + .22 * sm(seg(a, -.45, -.1)); P[14] = -.10 * sm(seg(a, -.45, -.05)); P[12] = 1; } if (a >= 0) { const h = Math.exp(-6 * a) * Math.cos(16 * a); P[14] = .16 * h; P[29] = .30 * Math.sin(Math.PI * seg(a, 0, .26)); P[0] = 1 - .30 * sm(seg(a, 0, .2)); P[3] = .10 * h; P[8] = a < .5 ? 1 : .16; P[12] = .5; P[13] = -1; P[16] = .2 * h; } },
      paint(q, t) { blank(q); const a = t - HIC, X = 330, W = 1330, was = REEL[24], now = APP.improve; if (a < 0) { const cw = W / 12, eat = Math.ceil(12 - 10 * sm(seg(t, SIT + .75, HIC - .55))); q.save(); q.beginPath(); q.rect(0, 0, X + cw * eat, 420); q.clip(); cutout(q, was, [172, 42, 188, 34], X, 90, W, 2.6); q.restore(); } else { const k = 1 + .25 * Math.exp(-9 * a) * Math.cos(15 * a) * (a > 0 ? 1 : 0); q.save(); q.translate(X + W / 2, 205); q.scale(k, k); q.translate(-X - W / 2, -205); cutout(q, now, [170, 40, 160, 36], X + 60, 80, W * .85); q.restore(); } },
      words(t) { const Tc = t + 1 / 120, k = 1.62, x = (1728 - 920 * k) / 2, y = 150; if (Tc >= SIT && Tc < END) return; if (Tc < SIT) { window_(REEL[clamp(Math.round((t - .55) * 30), 0, 40)], x, y, k, out(seg(t, .42, .80)), false); keys(['⌥', 'I'], 1640, 868, sm(seg(t, .02, .2)), tapAt(t, .32)); } else { const e = t - END, gone = len - .42; if (t < gone) window_(REEL[clamp(78 + Math.round(e * 30), 78, 118)], x, y, k, 1, false); else g.drawImage(rings(889, 487), 0, 0); keys(['↵'], 1640, 868, sm(seg(e, 1.3, 1.5)), tapAt(t, gone - .12)); } }
    });
  }
}
