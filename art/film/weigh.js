// WEIGHS NOTHING. The theme film with the engraved mosquito. The block is a scale and the mosquito hardly moves it.
// The fist comes down, and the mosquito is on the fist, drinking from the hand that hit it. Three shots: weigh, hand, name.
{
  const ink = SHOTS.ink, swap = (s, list) => list.reduce((s, [a, b]) => { if (!s.includes(a)) throw new Error('weigh.js: the drawing has changed near ' + a.slice(0, 50)); return s.replaceAll(a, b); }, s);
  const spring = (x, f = 13, d = 5.5) => x <= 0 ? 0 : 1 - Math.exp(-d * x) * Math.cos(f * x), bump = (t, a, b) => Math.sin(Math.PI * seg(t, a, b)), flap = t => .42 * Math.sin(2 * Math.PI * 120 * t), WHITE = '#f2efe8';
  const scale = (q, s) => { q.fillStyle = '#000'; q.fillRect(0, 0, 2048, 840); q.fillStyle = '#fff'; q.font = mono(195, 700); q.fillText(s, 180, 262); };

  // The face for a close look. Q 8 is a heavy, slanted lid drawn with the lines of the head: a pleased eye, not a closed one. Q 9 makes the beak thinner and gives it a groove.
  const face = s => { const p = s.includes('float pv(int i)') ? 'pv(13)' : 'P[13]'; return swap(s, [['SR,.060,.032)', 'SR,.060,.020)'], ['st=bk.x-(.0070+.0165*bk.y);', 'st=bk.x-mix(.0070+.0165*bk.y,.0055+.0100*bk.y,Q[9]);'], [`if(${p}>=0.) st=smin(st,ell(h-beakAt(${p}),vec3(.044,.058,.044)),.05);`, `if(${p}>.16&&${p}<1.) st=smin(st,ell(h-beakAt(${p}),vec3(.040,.054,.040)*mix(1.,.8,Q[9])*smoothstep(.16,.34,${p})*smoothstep(1.02,.80,${p})),.03);`]]); };
  const HEAD = 'max(line(acos(clamp(dot(u,normalize(vec3(0,-.27,1.))),-1.,1.))*13.5,w*1.08),rim)';
  const skin = s => swap(s, [
    ['c=INK*' + HEAD + '; }', 'c=INK*' + HEAD + '; float cr=length(H-SR); c=mix(c,INK*(.62+.36*sat(w*1.3)),smoothstep(.056,.046,cr)); }'], // white where the beak grows out, so no line breaks up there
    ['*smoothstep(.35,.7,pv(8)),rim*.9); }', '*smoothstep(.35,.7,pv(8)),rim*.9); if(Q[8]>0.){ float e=q.y-.156*pv(9)*(1.-.86*Q[8])+q.x*.08; lod(13.5/.38,t,ndv); vec3 u=normalize(H-HC-vec3(0,-.06,0)); vec3 lid=INK*' + HEAD + '; c=mix(c,lid,smoothstep(-.002,.004,e)); c*=1.-smoothstep(.010,.005,abs(e)); } }'],
    ['if(pv(13)>=0.) c=mix(c,RED*1.1,smoothstep(.11,.07,length(H-beakAt(pv(13)))));', 'c*=1.-.9*Q[9]*smoothstep(.16,.06,abs(n.x-.22))*step(.03,length(H-SR)); if(pv(13)>.16&&pv(13)<1.) c=mix(c,vec3(.80,.016,.045)*(1.55*sat((dot(n,KD)+.4)/1.4)+.26*a)+env(reflect(rd,n))*(.06+.70*pow(1.-ndv,4.)),smoothstep(.085,.060,length(H-beakAt(pv(13))))*smoothstep(1.,.90,pv(13)));'],
    ['y=sat(textureLod(uTex,u,5.5).r*5.);', 'y=sat(textureLod(uTex,u,5.5).r*5.)*smoothstep(.48,.60,p.z); x*=smoothstep(.485,.52,p.z);'], // no hard edge above the number
    ['c=max(c,INK*rim*.14); }', 'c=max(c,INK*rim*.14)*mix(.30,1.,smoothstep(.05,.95,a)); }'] // a soft shadow where something stands
  ]);
  // The old state closes the eye for joy. Here the lid comes down instead, and it looks at what it drinks.
  const pleased = (P, Q, blink = 0) => { const joy = clamp((1 - P[8]) / .88); Q[8] = joy; P[11] = lerp(P[11], -.75, joy); P[8] = 1 - .92 * blink; };

  window.CLOSE = { face, skin, pleased, flap, spring, bump }; // more.js draws the same mosquito

  // SHOT 1. It lands, the scale says 0.002 g. Close: it drinks. Wide again: the shadow, the fist, and a scale that gives up.
  const LAND = .95, NEAR = 2.9, BACK = 5.0, LOOK = 6.35, HIT = 7.45, L1 = 8.4;
  SHOT('weigh', {
    ...ink, len: L1, still: false, core: skin(ENGRAVED.core), glsl: face(ENGRAVED.glsl), rich: t => t >= NEAR && t < BACK ? 1.5 : 1,
    state(t) {
      const Tc = t + 1 / 120, close = Tc >= NEAR && Tc < BACK, a = t - HIT;
      const tau = t < NEAR ? 0 : t < BACK ? lerp(.15, 2.25, seg(t, NEAR, BACK)) : t < LOOK ? lerp(2.25, 2.72, seg(t, BACK, LOOK)) : a < 0 ? lerp(2.72, 3.9, seg(t, LOOK, HIT)) : 3.9 + Math.min(a, .42), s = ink.state(tau), P = s.P;
      for (let i = 28; i < 32; i++) P[i] = 0; P[7] = 0; P[0] = .12 + .55 * (P[0] - .12);
      const fly = 1 - sm(seg(t, 0, LAND)), up = t < LAND ? 1 : 0; P[28] = -2.6 * fly; P[29] = 1.5 * fly + .10 * Math.sin(t * 9) * fly; P[15] = up ? flap(t) : .10 * Math.exp(-9 * (t - LAND)); P[30] = .22 * fly;
      const b = t - LAND; if (b > 0) { P[14] = -.15 * Math.exp(-7 * b) * Math.sin(16 * b); P[31] = -.025 * Math.exp(-6 * b) * Math.sin(18 * b); P[29] = P[31]; }
      if (t < NEAR) { P[8] = 1; P[3] = .10 * (1 - sm(seg(t, 2.2, 2.7))) + .12 * fly; P[24] = -.12; }
      if (a >= 0) { P[2] = 1; P[5] = 0; P[17] = 2; P[25] = 1; P[23] = 0; P[31] = -.13 * Math.exp(-5 * a) * Math.cos(20 * a); P[1] = -.02 + P[31]; P[24] = .65; }
      const Q = [0]; pleased(P, Q, bump(t, 3.98, 4.16)); Q[9] = close ? 1 : 0;
      return close ? { cam: [.02, .66, 3.05], ta: [.34, .40, .15], fov: .5, lens: .012, focus: 2.78, lit: 1, P, Q } : { cam: [-.24, .80, 5.75], ta: [-.06, .56, 0], fov: .5, lens: .035, focus: 5.4, lit: 1, P, Q };
    },
    paint(q, t) { scale(q, [[LAND, '0.000 g'], [LAND + .07, '0.001 g'], [BACK + .35, '0.002 g'], [BACK + .75, '0.003 g'], [HIT, '0.004 g'], [HIT + .14, '8.888 g']].find(([at]) => t < at)?.[1] ?? 'ERR'); },
    words() {}
  });

  // SHOT 2. Q 1 and 2 where the hand is.
  const MSZ = .60, TIP = [.30, 1.27, .24], L2 = 3.1, PAIN = 2.05, AWAY = 2.45;
  const sized = swap(MANY, [['return p-vec3(.06,P[1],-.28);', 'return (p-FO)/FS-vec3(.06,P[1],-.28);'], ['d=smax(d,-w.y,.05);', 'd=smax(d,-p.y-P[1],.05);'], ['vec3 fl(', 'vec3 FO=vec3(0); float FS=1.; vec3 fl('], ['vec3(1.5,1.4,-.5))-3.4;', 'vec3(1.5,1.4,-.5))-7.0;']]);
  const block = swap(ink.glsl.slice(ink.glsl.indexOf('#define HAS_LIQ')), [['p-vec3(0,-.42,-.50)', 'p-vec3(0,-.42+P[31],-.50)']]);
  // The hand that was bitten: Q 7 is how far the red has run through its lines. The last shot shows the same hand again.
  const HB = `#define HB vec3(${TIP})\n`, bitten = core => swap(core, [['c=INK*.92*max(mix(line(b.w*21.,w)', 'float hs=smoothstep(.05,-.05,length((p-FO)/FS-HB)-Q[7]); c=mix(INK,RED*1.25,hs)*.92*max(mix(line(b.w*21.,mix(w,max(w,.42),hs))']]);
  SHOT('hand', {
    ...ink, len: L2, still: true,
    core: swap(bitten(skin(ENGRAVED.core).replace('p-vec3(0,P[31],0)', 'p')), [['s=smoothstep(.12,-.10,r-P[24])', 's=smoothstep(.12,-.10,length(p-vec3(.62,0,.325))-P[24])']]), // the block keeps the stain of the first bite
    glsl: `#define BT vec3(${TIP})\n${HB}#define HAS_BELLY\n` + face(sized) + swap(block, [
      ['if(P[2]<.5) d=U(d,toy(p));', 'pose(); { vec2 b=toy(p); d=U(d,vec2(b.x*MS,b.y)); }'], ['return P[2]<.5?toyWing(p):1e3;', 'pose(); return toyWing(p)*MS;'], ['if(P[2]<.5) return toyBelly(p); float d=splat(p);', 'pose(); return toyBelly(p)*MS; float d=1e3;'],
      ['float slab(vec3 p)', `void pose(){ MS=${MSZ}; FO=vec3(Q[1],Q[2],0); MO=vec3(${TIP[0] - .62 * MSZ},${TIP[1]},${TIP[2] - .325 * MSZ})+vec3(P[28],P[29],0); }\nbool bellyAt(vec3 p){ return true; }\nfloat slab(vec3 p)`]]),
    state(t) {
      const s = ink.state(lerp(.2, 2.5, seg(t, 0, PAIN))), P = s.P, a = t - AWAY, jump = Math.max(0, a), pain = seg(t, PAIN, PAIN + .1) * (1 - sm(seg(t, AWAY - .12, AWAY)));
      for (let i = 24; i < 32; i++) P[i] = 0; P[1] = -.02; P[2] = 0; P[7] = 0; P[5] = 0; P[18] = .02; P[24] = .65; P[0] = .55 + .45 * seg(P[0], .12, 1);
      if (t > PAIN) { const o = sm(seg(t, PAIN, PAIN + .12)); P[8] = lerp(P[8], 1, o); P[9] = 1 + .10 * o; P[10] = .5 * o; P[13] = -1; }
      const Q = [0, .030 * pain * Math.sin((t - PAIN) * 50), 0]; pleased(P, Q, 0); Q[7] = .08 + .52 * sm(seg(t, .2, PAIN)); if (a > 0) { Q[1] = 9 * a * a * 2; Q[2] = 5 * a * a * 2; P[15] = flap(t); P[29] = .10 * sm(seg(a, 0, .3)); P[3] = .25 * sm(seg(a, .04, .22)); }
      return { cam: [-.20, 1.25, 6.9], ta: [.10, .84, 0], fov: .5, lens: .035, focus: 6.65, lit: 1, P, Q };
    },
    paint(q) { scale(q, 'ERR'); }, words() {}
  });

  // SHOT 3. The name fills with what it drank. Then the hand is back, red mark and all, and at the blow it cuts to black. Q 5 the height of the hand.
  const L3 = 6.3, end = SHOTS.end, SEE = 4.55, BLOW = 5.45, TAG = 2.35;
  // The feet stand closer together here, because the top of a letter is narrow.
  const narrow = s => swap(s, [['vec3(.53,.085,.28)', 'vec3(.53,.085,.18)'], ['vec3(.60,.028,.42)', 'vec3(.60,.028,.32)'], ['vec3(.59,.085,-.36)', 'vec3(.57,.085,-.29)'], ['vec3(.69,.028,-.28)', 'vec3(.65,.028,-.21)']]);
  const softer = d => { const K = [1, .88, .61, .32, .14, .04], sum = K.reduce((s, k, i) => s + k * (i ? 2 : 1), 0), data = d.data.slice(); for (const a of [1, d.w]) { const src = data.slice(); for (let i = 0; i < data.length; i++) { let s = src[i]; for (let j = 1; j < K.length; j++) s += K[j] * ((src[i + j * a] ?? src[i]) + (src[i - j * a] ?? src[i])); data[i] = s / sum; } } return { ...d, data }; };
  SHOT('name', {
    ...end, len: L3,
    core: bitten(skin(end.core)),
    sdf: () => softer(end.sdf()), // smooth edges, so that the light runs along them without steps
    get glsl() { return HB + swap(end.glsl, [[MANY, narrow(face(sized))], ['void bug(){', 'void bug(){ FS=.80; FO=vec3(-1.56,Q[5],.12);'], ['return U(d,vec2(b.x*MS,b.y)); }', 'd=U(d,vec2(b.x*MS,b.y)); if(Q[5]<3.){ vec2 f=fist(p); d=U(d,vec2(f.x*FS,f.y)); } return d; }']]); },
    state(t) {
      const s = end.state(.1), a = t - 1.45, drink = sm(seg(t, .15, .35)) * (1 - sm(seg(t, 1.25, 1.45))), see = sm(seg(t, SEE, SEE + .25));
      s.Q = [sm(seg(t, .30, 1.40)), 0, 0, Math.max(0, a) * 7.5, a < 0 ? 0 : Math.exp(-3.2 * a)];
      s.Q[5] = 3.4 - 1.80 * sm(seg(t, SEE + .05, SEE + .60)) + .12 * sm(seg(t, BLOW - .30, BLOW - .10)) - 1.6 * Math.pow(seg(t, BLOW - .10, BLOW), 2); s.Q[7] = .60;
      const P = [.95 - .62 * s.Q[0], 0, 0, .16 * sm(seg(t, 1.4, 1.7)) + .49 * see, 0, 0, t, 0, lerp(1, .12, drink), 1 + .14 * see, .4 * sm(seg(t, 1.4, 1.7)) + .5 * see, .1 + .9 * see, .3 * drink + see, -1, 0, .2 * see, .12 * see]; P[24] = -1;
      pleased(P, s.Q, bump(t, 2.5, 2.68)); return { ...s, P, cam: [0, .54, 8.3], ta: [0, .38, 0], focus: 8.05, lit: t + 1 / 120 < BLOW ? 1 : 0 };
    },
    words(t) { if (t + 1 / 120 >= BLOW) { g.fillStyle = '#000'; g.fillRect(0, 0, 1920, 1080); return; } const s = 'a small launcher that bites'; g.font = mono(54, 700); rise(s, 960 - g.measureText(s).width / 2, 950, 54, 700, WHITE, t, TAG, 1e9, g, .03); }
  });
  // THE POSTER is shot 2 at 1.8 s with the name on the block, since a still that says ERR looks like a broken picture.
  SHOT('poster', { ...SHOTS.hand, paint(q) { scale(q, 'Muỗi'); } });
  FILM.push(['weigh', L1], ['hand', L2], ['name', L3]);
}
