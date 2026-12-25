// node sound.mjs <out.wav>   The music and effects of the film, 17.8 seconds. Everything is computed here, no samples. Cue times are the ones in weigh.js.
import { writeFileSync } from 'node:fs';
const out = process.argv[2]; if (!out) { console.error('usage: node sound.mjs <out.wav>'); process.exit(1); }
const SR = 48000, LEN = 17.8, N = Math.round(SR * LEN), TAU = Math.PI * 2;
const c = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => c((t - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k, sm = x => x * x * (3 - 2 * x);
const bus = () => [new Float32Array(N), new Float32Array(N)], fx = bus(), mus = bus(), wet = bus(); let seed = 11; const noise = () => (seed = seed * 16807 % 2147483647) / 1073741823.5 - 1;
function add(at, len, f, { pan = 0, send = 0, to = fx } = {}) { const a = Math.round(at * SR), p = typeof pan === 'function' ? pan : () => pan; for (let i = 0, n = len * SR; i < n; i++) { const j = a + i; if (j < 0) continue; if (j >= N) break; const t = i / SR, v = f(t), q = (c(p(t), -1, 1) + 1) * Math.PI / 4, l = v * Math.cos(q), r = v * Math.sin(q); to[0][j] += l; to[1][j] += r; if (send) { wet[0][j] += l * send; wet[1][j] += r * send; } } }
const lp = f => { let y = 0; const k = 1 - Math.exp(-TAU * f / SR); return x => y += k * (x - y); };
const bp = (f0, q) => { let a = 0, b = 0; return (x, f = f0) => { const g = 2 * Math.sin(Math.PI * Math.min(f, 9000) / SR); a += g * b; const h = x - a - b / q; b += g * h; return b; }; };
const osc = () => { let p = 0; return f => { p += f / SR; return p; }; }, sin = p => Math.sin(TAU * p);

// Voices
const wingbeat = (p) => { let s = 0; for (let h = 1; h < 9; h++) s += Math.sin(TAU * p * h) / (h % 2 ? h : Math.pow(h, 1.35)); return s; };
function whine(at, len, freq, gain, pan = 0, send = .1) { const o = osc(); add(at, len, t => wingbeat(o(freq(t))) * gain(t) * c(t / .03) * c((len - t) / .03), { pan, send }); }
const key = (at, g = 1, pan = 0) => { const b = bp(1900 + 500 * noise(), 3); add(at, .05, t => (noise() * Math.exp(-t * 420) * .2 + b(noise()) * Math.exp(-t * 130) * .35) * g, { pan }); add(at + .004, .05, t => sin(170 * t) * Math.exp(-t * 90) * .13 * g, { pan }); };
const enter = at => { key(at, 1.5); add(at, .18, t => sin(95 * t) * Math.exp(-t * 28) * .4); };
const drip = (at, f = 760, g = .4, pan = 0, send = .5) => add(at, .3, t => sin(f * t + f * .02 * (1 - Math.exp(-t * 40)) + 14 * t * t * 9) * Math.exp(-t * 20) * g * c(t / .002), { pan, send });
function slap(at, g = 1) { const a = lp(5200), b = lp(900); add(at, .5, t => { const n = noise(); return (a(n) * 1.5 * Math.exp(-t * 40) + n * .6 * Math.exp(-t * 200) + b(n) * 1.6 * Math.exp(-t * 14)) * g; }, { send: .22 }); add(at, 1, t => sin(40 * t + 6 * (1 - Math.exp(-t * 17))) * .95 * g * Math.exp(-t * 5)); const w = bp(700, 2); add(at + .04, .7, t => w(noise(), 500 + 700 * Math.abs(Math.sin(t * 31)) * Math.exp(-t * 3)) * .5 * g * Math.exp(-t * 6)); }
function pour(at, len, g = .5, f0 = 260, f1 = 900) { const a = bp(300, 1.1), l = lp(420); add(at, len, t => { const x = t / len, e = Math.sin(Math.PI * Math.pow(x, .7)), n = noise(); return (a(n, lerp(f0, f1, x) * (1 + .3 * Math.sin(t * 37 + 3 * Math.sin(t * 11)))) * .55 + l(n) * 1.5) * e * g; }, { pan: t => .3 * Math.sin(t * 5), send: .15 }); for (let i = 0; i < len * 9; i++) { const f = 240 + 420 * Math.abs(noise()); add(at + len * (.1 + .8 * Math.abs(noise())), .07, t => sin(f * t * (1 + t * 7)) * Math.exp(-t * 45) * .13 * g, { pan: noise() * .6 }); } }
const whoosh = (at, len, g = .3, lo = 300, hi = 2400, p0 = 0, p1 = 0) => { const b = bp(500, 1.6); add(at, len, t => { const e = Math.sin(Math.PI * t / len); return b(noise(), lerp(lo, hi, e)) * e * e * g; }, { pan: t => lerp(p0, p1, t / len), send: .15 }); };
const suck = (at, len, g = .4, base = 220) => { const b = bp(400, 5), o = osc(); add(at, len, t => { const x = t / len; return (b(noise(), lerp(320, 2300, x * x)) * .8 + sin(o(lerp(base, base * 3.2, x * x))) * .28) * Math.pow(Math.sin(Math.PI * Math.pow(x, .75)), 1.2) * g * (1 + .25 * Math.sin(t * 150)); }); };
const relay = (at, g = .12, pan = 0) => { const b = bp(3000, 4); add(at, .03, t => b(noise()) * Math.exp(-t * 230) * g * 4, { pan, send: .25 }); };
const heart = (at, g) => { for (const [d, k] of [[0, 1], [.17, .7]]) add(at + d, .3, t => sin(48 * t + 1.6 * (1 - Math.exp(-t * 30))) * Math.exp(-t * 15) * g * k); };

const pluck = (at, f, g = .12, pan = 0) => add(at, .9, t => (sin(f * t) + .35 * sin(2.01 * f * t) * Math.exp(-t * 9)) * Math.exp(-t * 6) * g * c(t / .003), { pan, send: .35 });
const glup = (at, f, g) => add(at, .16, t => sin(f * t - f * 2.1 * t * t) * Math.sin(Math.PI * Math.pow(t / .16, .5)) * g, { send: .12 });
const slurp = (at, len, g) => { const a = bp(900, 4), b = bp(2300, 5); add(at, len, t => { const x = t / len, n = noise(), r = .6 + .4 * Math.sin(TAU * (24 + 18 * x) * t); return (a(n, lerp(600, 1300, x)) + .4 * b(n, lerp(1800, 3000, x))) * r * Math.sin(Math.PI * Math.pow(x, .8)) * g; }, { pan: .25, send: .08 }); };
// A ring runs out through the grooves: a low string that is let go, and travels from the bite to the far side.
const groove = (at, f, g, len = 1.4) => add(at, len, t => (sin(f * t) + .5 * sin(2 * f * t) * Math.exp(-t * 3) + .22 * sin(3.01 * f * t) * Math.exp(-t * 6)) * Math.exp(-t * 2.6) * g * c(t / .012), { pan: t => lerp(.3, -.5, t / len), send: .4 });
// A drum you feel: a low note that falls. A choir: three detuned voices. A hiss of many wings.
const boom = (at, g = 1, f = 38, len = 1.6) => add(at, len, t => Math.tanh(1.6 * sin(f * t + 7 * (1 - Math.exp(-t * 16)))) * g * Math.exp(-t * 3.4) * c(t / .002) * c((len - t) / .1), { send: .12 });
const choir = (at, len, notes, g, up = .3) => notes.forEach((f, i) => add(at, len, t => (sin(f * t) + .7 * sin(f * 1.004 * t) + .35 * sin(2 * f * .998 * t)) * g * c(t / (len * up)) * c((len - t) / (len * .25)), { pan: i / Math.max(1, notes.length - 1) - .5, send: .5, to: mus }));
const rise = (at, len, g, a = 60, b = 420) => { const o = osc(), n = bp(500, 3); add(at, len, t => { const x = t / len; return (sin(o(lerp(a, b, x * x))) * .5 + n(noise(), lerp(300, 3600, x * x)) * .8) * g * Math.pow(x, 2.2) * c((len - t) / .015); }, { send: .2 }); };

// Weigh: one wing, four feet, a scale that ticks. Close: two gulps, and the grooves ring.
choir(0, 7.2, [36.7, 55, 73.4], .040, .3); whine(0, .97, t => 610 - 80 * sm(seg(t, 0, .9)) + 26 * Math.sin(t * 7.7) + 10 * Math.sin(t * 41), t => .12 * lerp(.3, 1, sm(seg(t, 0, .8))), t => lerp(-.9, -.1, t / .97)); [.93, .95, .97, 1.0].forEach((t, i) => key(t, .28, .1 * i - .3)); key(1.02, .55, -.3);
[3.15, 4.20].forEach((t, n) => { slurp(t, .60, .32); glup(t + .58, 165 - 20 * n, .42); groove(t + .60, [73.4, 98][n], .30, 1.6); pluck(t + .66, [293.7, 392][n], .06, .2); heart(t + .6, .22); }); [5.35, 5.75].forEach(t => key(t, .55, -.3));
// The shadow, the blow, and a scale that gives up. Then it is quiet, and somebody is still drinking.
pluck(6.40, 622.3, .10); pluck(6.40, 659.3, .07); add(6.35, 1.08, t => sin(38 * t) * .28 * Math.pow(t / 1.08, 2)); heart(6.60, .3); heart(6.98, .42); whoosh(7.31, .15, .7, 300, 2600, .4, 0);
slap(7.45, .95); boom(7.45, .9, 34, 1.3); add(7.45, .3, t => sin(118 * t) * Math.exp(-t * 19) * .5, { send: .2 }); groove(7.46, 36.7, .55, 1.6); for (let i = 0; i < 5; i++) key(7.47 + i * .024, .4, -.3); [7.70, 7.86].forEach(t => add(t, .10, x => (sin(392 * x) + .3 * sin(1176 * x)) * .11 * c(x / .004) * c((.10 - x) / .01), { pan: -.3, send: .1 }));
[8.55, 9.48].forEach((t, n) => { slurp(t, .55, .34); glup(t + .54, 180 - 20 * n, .42); groove(t + .56, [73.4, 98][n], .24, 1.2); });
add(10.45, .42, t => sin(47 * t) * (.7 + .3 * sin(95 * t / 6.283)) * .30 * c(t / .05) * c((.42 - t) / .03)); rise(10.42, .44, .40, 60, 300); whoosh(10.85, .50, .75, 400, 2800, 0, .9); whine(10.88, .66, t => 540 + 50 * Math.sin(t * 9), t => .09 * c(t / .05), t => lerp(-.2, -.4, t / .66));
// Name: the letters fill, the line is typed, the shadow is back. Black, and it still flies.
pour(11.8, 1.15, .50, 220, 680); suck(11.78, 1.0, .18, 80); boom(12.90, .8, 36.7, 1.8); [146.8, 220, 293.7, 440].forEach((f, i) => pluck(12.92 + i * .03, f, .14, i * .3 - .45)); choir(12.8, 3.3, [73.4, 146.8, 220, 293.7], .045, .06); for (let i = 0; i < 24; i++) key(13.85 + i * .030, .16, .1 * noise());
pluck(16.08, 622.3, .10); pluck(16.08, 659.3, .07); add(16.05, .88, t => sin(38 * t) * .28 * Math.pow(t / .88, 2)); heart(16.25, .34); heart(16.60, .44); whoosh(16.81, .15, .7, 300, 2600, .4, 0); slap(16.95, .95); boom(16.95, .9, 34, .8); whine(17.36, .40, t => 560 + 90 * t + 20 * Math.sin(t * 30), t => .06 * Math.sin(Math.PI * t / .40), t => lerp(-.3, .8, t / .40));

// Room: four combs and an allpass per side. Impacts push the music down for a moment.
const room = (x, off) => { const y = new Float32Array(N); for (const d of [1557, 1617, 1491, 1422]) { const b = new Float32Array(d + off); let k = 0, l = 0; for (let i = 0; i < N; i++) { const o = b[k]; l = o * .7 + l * .3; b[k] = x[i] + l * .78; k = (k + 1) % b.length; y[i] += o * .2; } } const b = new Float32Array(225 + off); let k = 0; for (let i = 0; i < N; i++) { const o = b[k], v = y[i] + o * .5; b[k] = v; y[i] = o - v * .5; k = (k + 1) % b.length; } return y; };
const wl = room(wet[0], 0), wr = room(wet[1], 23), hits = [7.45, 16.95], L = new Float32Array(N), Rr = new Float32Array(N);
for (let i = 0; i < N; i++) { const t = i / SR; let d = 1; for (const h of hits) if (t >= h) d *= 1 - .8 * Math.exp(-(t - h) * 3); L[i] = Math.tanh((fx[0][i] + wl[i] * .55 + mus[0][i] * d) * 1.15); Rr[i] = Math.tanh((fx[1][i] + wr[i] * .55 + mus[1][i] * d) * 1.15); }
const o = Buffer.alloc(44 + N * 4); o.write('RIFF'); o.writeUInt32LE(36 + N * 4, 4); o.write('WAVEfmt ', 8); o.writeUInt32LE(16, 16); o.writeUInt16LE(1, 20); o.writeUInt16LE(2, 22); o.writeUInt32LE(SR, 24); o.writeUInt32LE(SR * 4, 28); o.writeUInt16LE(4, 32); o.writeUInt16LE(16, 34); o.write('data', 36); o.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { o.writeInt16LE(L[i] * 25000 | 0, 44 + i * 4); o.writeInt16LE(Rr[i] * 25000 | 0, 46 + i * 4); } writeFileSync(out, o);
