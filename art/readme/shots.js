// The pictures of the README, drawn with the engine and the mosquito of ../film.
// hero: Muỗi stands on its name and looks up at the fist. narrow: the same for a phone. social: it drinks the one app that eats the processor. The dividers are in divider.py.
{
  const end = SHOTS.end, WHITE = '#f2efe8', DIM = '#a8a49c';
  const swap = (s, list) => list.reduce((s, [a, b]) => { if (!s.includes(a)) throw new Error('shots.js: the film has changed near ' + a.slice(0, 60)); return s.replaceAll(a, () => b); }, s);
  const write = (s, x, y, px, w, col) => { g.textAlign = 'left'; g.font = mono(px, w); g.fillStyle = col; g.fillText(s, x, y); };

  // HERO. A loop of five seconds. She drinks her own name empty until only its lines are left, rests, and the red runs back.
  const LEN = 5, level = t => 1 - sm(seg(t, .5, 2.1)) + sm(seg(t, 3.0, 4.6));
  const hero = (name, cam, ta) => SHOT(name, {
    ...SHOTS.name, len: LEN, rich: () => 1, get glsl() { return SHOTS.name.glsl; }, words() {},
    state(t) {
      const s = end.state(.1), k = level(t), P = Array(32).fill(0), Q = Array(32).fill(0), drunk = sm(seg(t, .5, .8)) * (1 - sm(seg(t, 2.9, 3.2)));
      P[0] = .95 - .62 * k; P[1] = 9; P[8] = 1; P[9] = 1; P[10] = .3 * (1 - drunk); P[11] = lerp(.1, -.75, drunk); P[12] = .3 * drunk; P[13] = -1; P[24] = -1; Q[0] = k; Q[5] = 9; Q[8] = drunk;
      return { ...s, P, Q, cam, ta, focus: cam[2] - .2, lens: .02, lit: 1 };
    }
  });
  hero('hero', [-.10, .76, 6.3], [-.10, .60, 0]); hero('narrow', [-.16, .80, 7.85], [-.16, .56, 0]);

  // A scene without letters. top is where it stands, solids and blood are what it stands on.
  const scene = (at, size, solids, blood) => swap(SHOTS.name.glsl, [
    [/#define BT vec3\([^)]*\)/.exec(SHOTS.name.glsl)[0], `#define BT vec3(${at.map(v => v.toFixed(3))})`],
    [/void bug\(\)\{[^}]*\}/.exec(SHOTS.name.glsl)[0], `void bug(){ MS=${size}; MX=1.; MO=vec3(${(at[0] - .62 * size).toFixed(4)},${(at[1] - .02).toFixed(4)},${(-.325 * size).toFixed(4)})+vec3(Q[10],Q[11],0.); }`],
    [/bool bellyAt\(vec3 p\)\{[^}]*\}/.exec(SHOTS.name.glsl)[0], 'bool bellyAt(vec3 p){ return toyBelly(p)*MS<.02; }'],
    ['if(Q[0]<1.) d=U(d,vec2(max(solid(p,flat2(p)+.012,TH-.02,.02),top(p)-p.y-.03)*.9,22.));', solids],
    ['if(Q[0]>0.) d=smax(solid(p,flat2(p),TH,.075),(p.y-top(p))*.8,.03)*.85;', blood],
    ['if(m==22.){', 'if(m==24.){ lod(11.,t,ndv); return INKC*max(line((p.y+.62)*11.,.10+.62*w),rim*.75)*(.35+.65*a); } if(m==22.){']
  ]);

  window.README = { scene }; // ../app-icon/icon.js draws the app icon with it

  // SOCIAL. Seven apps as columns. One is full of blood, and Muỗi is on it.
  const BX = 1.86, BY = .92, H = [.20, .34, .52, 0, .28, .16, 0], GAP = .70;
  const cols = H.map((h, i) => h && `d=U(d,vec2(box(p-vec3(${(BX + (i - 3) * GAP - (i < 3 ? .14 : -.14)).toFixed(3)},${(-.62 + h / 2).toFixed(3)},0.),vec3(.27,${(h / 2).toFixed(3)},.27),.05),24.));`).filter(Boolean).join(' ');
  const face = { fat: .62, lid: 0 };
  SHOT('social', {
    ...end, sdf: end.sdf, core: SHOTS.name.core, rich: () => 1,
    get glsl() { return scene([BX, BY, 0], .62, cols, `d=box(p-vec3(${BX},${((BY - .62) / 2).toFixed(3)},0.),vec3(.40,${((BY + .62) / 2).toFixed(3)},.30),.09);`); },
    state() { const s = end.state(.1), P = [face.fat, 9, 0, .02, 0, 0, 0, 0, 1, 1.02, .1, -.35, .10, .45, 0, 0, 0]; P[24] = -1; const Q = [1, 0, 0, 0, 0, 9]; return { ...s, P, Q, cam: [.22, .66, 8.1], ta: [.22, .52, 0], focus: 7.9, lens: .02, lit: 1 }; },
    words() { const f = g.createLinearGradient(0, 0, 1000, 0); f.addColorStop(0, '#070707f0'); f.addColorStop(.62, '#070707d8'); f.addColorStop(1, '#07070700'); g.fillStyle = f; g.fillRect(0, 0, 1000, 1080); write('Muỗi', 104, 372, 240, 700, WHITE); write('Opens your apps.', 110, 536, 68, 700, WHITE); write('Kills the one', 110, 628, 68, 700, WHITE); write('eating your CPU.', 110, 720, 68, 700, WHITE); write('An open-source launcher', 110, 868, 46, 500, DIM); write('for macOS', 110, 932, 46, 500, DIM); }
  });
}
