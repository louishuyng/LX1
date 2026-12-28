// Everything here is a comfort. Without it the page still has all its words, links and commands.
// Three places are live skin. One mosquito flies over the whole page. It bites a word when that word is in view, and the scene of the word starts there.
(() => {
  const $ = (selector, root = document) => root.querySelector(selector),
    $$ = (selector, root = document) => [...root.querySelectorAll(selector)],
    byId = name => document.getElementById(name);
  const home = $('.home'),
    calm = matchMedia('(prefers-reduced-motion: reduce)'),
    here = document.documentElement.dataset.base + 'home/',
    clamp = (x, a, b) => Math.min(b, Math.max(a, x)),
    wait = ms => new Promise(r => setTimeout(r, ms));
  home.classList.add('js');
  const releases = $$('a[data-release]', home);
  async function refreshRelease() {
    if (!releases.length) return;
    const latest = 'https://github.com/louishuyng/muoi/releases/latest';
    let label = 'Latest release', url = latest;
    try {
      const response = await fetch('https://api.github.com/repos/louishuyng/muoi/releases/latest', {
        credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-cache',
        signal: AbortSignal.timeout(5000)
      });
      if (!response.ok) throw new Error('Release unavailable');
      const {tag_name: tag, draft, prerelease} = await response.json();
      if (draft === false && prerelease === false && typeof tag === 'string' && /^v\d+\.\d+\.\d+$/.test(tag)) {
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
  window.addEventListener('pageshow', event => { if (event.persisted) refreshRelease(); });

  const live = () => !calm.matches,
    now = () => performance.now() / 1000,
    off = e => {
      let x = 0,
        y = 0;
      for (let n = e; n && n !== home; n = n.offsetParent) {
        x += n.offsetLeft;
        y += n.offsetTop;
      }
      return [x, y];
    };
  // ---- Sound. It is on, but a browser allows none before the first tap or key. Only "off" is kept on this device.
  const kept = off => {
    try {
      if (off === undefined) return localStorage.getItem('sound');
      if (off) localStorage.setItem('sound', 'off');
      else localStorage.removeItem('sound');
    } catch {}
  };
  const snd = { on: kept() !== 'off', ctx: null, out: null, asked: 0 },
    swSound = byId('sound');
  swSound.setAttribute('aria-pressed', snd.on);
  swSound.hidden = false;
  function allow() {
    if (!snd.on || document.hidden || snd.ctx?.state === 'running' || navigator.userActivation?.hasBeenActive === false) return;
    try {
      snd.ctx ||= new AudioContext();
      snd.asked = now();
      snd.ctx.resume().catch(() => {});
    } catch {}
  }
  // What still rings is cut off with its way out, so nothing of it is heard later.
  function hush() {
    snd.out?.disconnect();
    snd.out = null;
  }
  for (const n of ['pointerup', 'keydown']) addEventListener(n, allow, true);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) return snd.ctx && allow();
    hush();
    snd.ctx?.suspend().catch(() => {});
  });
  swSound.onclick = () => {
    snd.on = !snd.on;
    kept(!snd.on);
    swSound.setAttribute('aria-pressed', snd.on);
    if (snd.on) {
      allow();
      tone('tick');
    } else hush();
    dispatchEvent(new Event('sound'));
  };
  function tone(kind) {
    const c = snd.ctx;
    // A context that sleeps would keep the sounds and play them all at once when it wakes.
    if (!snd.on || !c || document.hidden || (c.state !== 'running' && now() - snd.asked > 0.3)) return;
    if (!snd.out) {
      snd.out = c.createGain();
      snd.out.connect(c.destination);
    }
    const t = c.currentTime;
    const ping = (f, v, len, type = 'sine', to = f) => {
      const o = c.createOscillator(),
        g = c.createGain();
      o.type = type;
      o.frequency.setValueAtTime(f, t);
      o.frequency.exponentialRampToValueAtTime(to, t + len);
      g.gain.setValueAtTime(v, t);
      g.gain.exponentialRampToValueAtTime(0.0005, t + len);
      o.connect(g).connect(snd.out);
      o.start(t);
      o.stop(t + len);
    };
    if (kind === 'tick') ping(1400, 0.05, 0.05);
    if (kind === 'thud') ping(150, 0.5, 0.22, 'sine', 48);
    if (kind === 'click') {
      ping(900, 0.16, 0.03, 'square', 300);
      ping(120, 0.3, 0.12, 'sine', 60);
    }
  }
  // ---- The skin, drawn in WebGL2
  const VS = `#version 300 es
in vec2 a; void main() { gl_Position = vec4(a, 0., 1.); }`;
  const FS = `#version 300 es
precision highp float;
uniform vec2 R; uniform float D, T, S, W; uniform sampler2D X; uniform vec4 L; uniform vec3 Q; uniform vec4 B[6]; uniform vec4 K[8]; uniform vec3 P; uniform vec3 C[6];
out vec4 o;
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
void main() {
  vec2 p = vec2(gl_FragCoord.x, R.y * D - gl_FragCoord.y) / D;
  float edge = smoothstep(0., 120., p.y) * smoothstep(0., 130., R.y - p.y);
  float h = (noise(p * .0055 + vec2(T * .035, 0)) - .5) * 58. + (noise(p * .017 - vec2(0, T * .03)) - .5) * 9., in_ = 0., red = 0., accent = 0., gap = 0.;
  if (L.z > 0.) {
    vec2 uv = (p - L.xy) / L.zw;
    if (uv.x > 0. && uv.x < 1. && uv.y > 0. && uv.y < 1.) {
      vec3 q = texture(X, uv).rgb; float t = q.r; in_ = smoothstep(.02, .16, t) * W; h = mix(h, h * .25, in_) + t * W * L.w * .16;
      red = in_ * smoothstep(0., 16., Q.z - distance(p, Q.xy) + (noise(p * .045) - .5) * 50.); accent = smoothstep(.3, .6, q.g) * in_; gap = smoothstep(.02, .2, q.b) * (1. - in_) * W;
    }
  }
  for (int i = 0; i < 6; i++) { if (B[i].z < 1.) continue; vec2 v = p - B[i].xy; float a = atan(v.y, v.x), r = B[i].z * (1. + C[i].x * .1 * sin(a * 3. + T * 9.)), d = length(v) / r; if (d < 1.) { float dome = sqrt(1. - d * d), k = smoothstep(1., .97, d); h = mix(h, dome * r * .62 * (1. - C[i].y), k); in_ = max(in_, k); float level = B[i].y + r * (1. - 2. * B[i].w) + sin(p.x * .05 + T * 1.6) * 3.; red = max(red, k * smoothstep(0., 5., p.y - level)); } }
  h -= P.z * 30. * exp(-dot(p - P.xy, p - P.xy) / 5200.);
  for (int i = 0; i < 8; i++) { if (K[i].w <= 0.) continue; vec2 v = p - K[i].xy; float d = length(v), t = K[i].z, w = K[i].w;
    float front = smoothstep(0., 60., t * 330. - d); h += w * 11. * sin(d * .13 - t * 8.) * front * exp(-d / 150.) * exp(-t * 1.5);
    h += w * 19. * exp(-d * d / (900. * w)) * min(t * 5., 1.) * exp(-t * .45);
    float reach = w * 62. * (1. - exp(-t * 3.5)) * (t < 2.4 ? 1. : exp(-(t - 2.4) * .9)) * (.42 + .95 * noise(mat2(.8, .6, -.6, .8) * p * .021) + .34 * noise(mat2(.6, -.8, .8, .6) * p * .06));
    red = max(red, smoothstep(0., 5., reach - d)); }
  float phi = (p.y + h) / S, aa = fwidth(phi), g = abs(fract(phi) - .5);
  vec2 dh = vec2(dFdx(h), -dFdy(h)) * D; float l = clamp(dot(normalize(vec3(-dh * .9, 1.)), normalize(vec3(-.45, -.62, .64))), 0., 1.);
  float duty = mix(.13, .24 + .42 * l, in_); duty = mix(duty, .56 + .26 * l, red); duty = mix(duty, .86 + .1 * l, accent);
  float line = 1. - smoothstep(duty * .5 - aa * .6, duty * .5 + aa * .6, g); line = mix(line, duty, smoothstep(.45, .9, aa));
  vec3 bone = vec3(.95, .937, .91), blood = vec3(.918, .227, .325); vec3 c = mix(bone * (.62 + .45 * l), blood * (.6 + .5 * l), red);
  float al = line * mix(.27, 1., max(in_, red)) * edge * (1. - gap); float body = max(in_, red) * edge; c = mix(vec3(0), c, line); al = max(al, body);
  o = vec4(c * (body > 0. ? mix(al, edge, body) : al), al);
}`;
  // The name as a soft relief: how far each point lies inside the letter, turned into a round height. On a phone the two accents of the ỗ are lifted apart, and marked so that the skin draws them plain with black around them.
  function relief(small) {
    const w = 768,
      h = Math.round(w / 2.55),
      c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const x = c.getContext('2d', { willReadFrequently: true });
    let f = 300;
    x.textAlign = 'center';
    x.font = `${f}px Dela`;
    const m = x.measureText('Muỗi');
    f *= Math.min((w - 34) / (m.actualBoundingBoxLeft + m.actualBoundingBoxRight), (h - 24) / (m.actualBoundingBoxAscent + m.actualBoundingBoxDescent));
    x.font = `${f}px Dela`;
    const n = x.measureText('Muỗi');
    x.fillStyle = '#fff';
    x.fillText('Muỗi', w / 2 + (n.actualBoundingBoxLeft - n.actualBoundingBoxRight) / 2, h - 12 - n.actualBoundingBoxDescent);
    const mark = new Float32Array(w * h);
    if (small) accents(x, w, h, mark);
    const a = x.getImageData(0, 0, w, h).data,
      g = new Float32Array(w * h),
      INF = 1e9;
    for (let i = 0; i < w * h; i++) g[i] = a[i * 4 + 3] > 127 ? INF : 0;
    const pass = (n, get, set) => {
      const f = new Float32Array(n),
        v = new Int32Array(n),
        z = new Float32Array(n + 1);
      for (let i = 0; i < n; i++) f[i] = get(i);
      let k = 0;
      v[0] = 0;
      z[0] = -INF;
      z[1] = INF;
      for (let q = 1; q < n; q++) {
        let s;
        do {
          const r = v[k];
          s = (f[q] + q * q - f[r] - r * r) / (2 * q - 2 * r);
        } while (s <= z[k] && --k > -1);
        k++;
        v[k] = q;
        z[k] = s;
        z[k + 1] = INF;
      }
      k = 0;
      for (let q = 0; q < n; q++) {
        while (z[k + 1] < q) k++;
        set(q, (q - v[k]) ** 2 + f[v[k]]);
      }
    };
    for (let i = 0; i < w; i++)
      pass(
        h,
        j => g[j * w + i],
        (j, d) => (g[j * w + i] = d),
      );
    for (let j = 0; j < h; j++)
      pass(
        w,
        i => g[j * w + i],
        (i, d) => (g[j * w + i] = d),
      );
    for (let i = 0; i < w * h; i++) {
      const d = Math.min(1, Math.sqrt(g[i]) / 27);
      g[i] = Math.sqrt(1 - (1 - d) ** 2);
    }
    const soft = (g, R) => {
      const t = new Float32Array(w * h);
      for (let k = 0; k < 2; k++) {
        for (let j = 0; j < h; j++)
          for (let i = 0; i < w; i++) {
            let s = 0;
            for (let q = -R; q <= R; q++) s += g[j * w + clamp(i + q, 0, w - 1)];
            t[j * w + i] = s / (2 * R + 1);
          }
        for (let j = 0; j < h; j++)
          for (let i = 0; i < w; i++) {
            let s = 0;
            for (let q = -R; q <= R; q++) s += t[clamp(j + q, 0, h - 1) * w + i];
            g[j * w + i] = s / (2 * R + 1);
          }
      }
      return g;
    };
    soft(g, 3);
    const near = soft(mark.slice(), 9),
      at = soft(
        mark.map((m, i) => near[i] > 0.3 && m),
        2,
      ),
      out = new Float32Array(w * h * 4);
    for (let i = 0; i < w * h; i++) out.set([g[i], at[i], near[i], 1], i * 4);
    return { w, h, g: out };
  }
  // Finds the ~ (it holds the highest point) and the ^ under it, and draws them again: ^ a little up, ~ taller and further up.
  function accents(x, w, h, mark) {
    const im = x.getImageData(0, 0, w, h),
      on = i => im.data[i * 4 + 3] > 20,
      seen = new Uint8Array(w * h),
      parts = [];
    for (let i = 0; i < w * h && parts.length < 9; i++) {
      if (seen[i] || !on(i)) continue;
      const s = [i],
        px = [];
      seen[i] = 1;
      while (s.length) {
        const q = s.pop();
        px.push(q);
        for (const n of [q - 1, q + 1, q - w, q + w])
          if (n >= 0 && n < w * h && !seen[n] && on(n)) {
            seen[n] = 1;
            s.push(n);
          }
      }
      const X = px.map(q => q % w),
        Y = px.map(q => (q / w) | 0),
        lo = (l, f) => l.reduce((a, b) => f(a, b));
      parts.push({ px, x0: lo(X, Math.min), x1: lo(X, Math.max), y0: lo(Y, Math.min), y1: lo(Y, Math.max) });
    }
    const wave = parts[0],
      mid = (wave.x0 + wave.x1) / 2,
      hat = parts.find(p => p !== wave && p.x0 < mid && p.x1 > mid && p.y1 - p.y0 < h * 0.25);
    if (!hat) return;
    const lift = (p, up, tall) => {
      const c = document.createElement('canvas'),
        o = c.getContext('2d'),
        d = o.createImageData(w, h);
      c.width = w;
      c.height = h;
      p.px.forEach(q => {
        d.data.set([255, 255, 255, im.data[q * 4 + 3]], q * 4);
        im.data[q * 4 + 3] = 0;
      });
      o.putImageData(d, 0, 0);
      const H = p.y1 - p.y0 + 1;
      return () => x.drawImage(c, 0, p.y0, w, H, 0, p.y1 + 1 - up - H * tall, w, H * tall);
    };
    const free = wave.y0 - 8,
      H = wave.y1 - wave.y0 + 1,
      up = Math.min(8, free * 0.2),
      gap = Math.min(12, free * 0.3),
      tall = 1 + Math.min(0.4, (free - up - gap) / H),
      a = lift(hat, up, 1),
      b = lift(wave, up + gap, tall);
    x.putImageData(im, 0, 0);
    const was = im.data.slice();
    a();
    b();
    const d = x.getImageData(0, 0, w, h).data;
    for (let i = 0; i < w * h; i++) mark[i] = d[i * 4 + 3] > 127 && was[i * 4 + 3] < 128 ? 1 : 0;
  }
  let dpr = Math.min(devicePixelRatio || 1, 2);
  class Skin {
    constructor(el) {
      this.el = el;
      this.cv = $('.skin', el);
      this.k = [];
      this.p = [0, 0, 0];
      this.press = 0;
      this.word = [0, 0, 0, 0];
      this.front = [0, 0, -99];
      this.rise = 1;
      this.blobs = [];
      const gl = (this.gl = this.cv.getContext('webgl2', { antialias: false, premultipliedAlpha: true, powerPreference: 'low-power' }));
      if (!gl) throw 'no webgl';
      const sh = (t, s) => {
          const x = gl.createShader(t);
          gl.shaderSource(x, s);
          gl.compileShader(x);
          if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(x);
          return x;
        },
        pr = gl.createProgram();
      gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS));
      gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS));
      gl.linkProgram(pr);
      gl.useProgram(pr);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.bindAttribLocation(pr, 0, 'a');
      gl.vertexAttribPointer(gl.getAttribLocation(pr, 'a'), 2, gl.FLOAT, false, 0, 0);
      this.u = new Proxy({}, { get: (o, n) => (o[n] ??= gl.getUniformLocation(pr, n)) });
      this.near = false;
      new IntersectionObserver(([e]) => (this.near = e.isIntersecting)).observe(this.cv);
    }
    relief({ w, h, g }) {
      const gl = this.gl;
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.FLOAT, g);
      for (const [a, b] of [
        [gl.TEXTURE_MIN_FILTER, gl.LINEAR],
        [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
        [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
        [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
      ])
        gl.texParameteri(gl.TEXTURE_2D, a, b);
    }
    bite(x, y, w = 1) {
      this.k.unshift({ x, y, w, t: now() });
      this.k.length = Math.min(this.k.length, 8);
    }
    draw(t) {
      const gl = this.gl,
        u = this.u,
        w = this.cv.clientWidth,
        h = this.cv.clientHeight,
        W = Math.round(w * dpr),
        H = Math.round(h * dpr);
      if (!w) return;
      if (this.cv.width !== W || this.cv.height !== H) {
        this.cv.width = W;
        this.cv.height = H;
      }
      gl.viewport(0, 0, W, H);
      this.k = this.k.filter(k => t - k.t < 8);
      this.p[2] += (this.press - this.p[2]) * 0.14;
      const K = new Float32Array(32),
        B = new Float32Array(24),
        C = new Float32Array(18);
      this.k.forEach((k, i) => K.set([k.x, k.y, t - k.t, k.w], i * 4));
      this.blobs.slice(0, 6).forEach((b, i) => {
        B.set([b.x, b.y, b.r * b.size, b.fill], i * 4);
        C.set([b.hurt, b.flat, 0], i * 3);
      });
      gl.uniform2f(u.R, W / dpr, H / dpr);
      gl.uniform1f(u.D, dpr);
      gl.uniform1f(u.T, live() ? t % 1000 : 4);
      gl.uniform1f(u.S, w < 700 ? 7 : 9.5);
      gl.uniform1f(u.W, this.rise);
      gl.uniform4f(u.L, ...this.word);
      gl.uniform3f(u.Q, ...this.front);
      gl.uniform4fv(u['B[0]'], B);
      gl.uniform3fv(u['C[0]'], C);
      gl.uniform4fv(u['K[0]'], K);
      gl.uniform3f(u.P, ...this.p);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
  }
  // ---- Small springs and tweens, all stepped by the one loop
  const tweens = new Set(),
    ease = { out: k => 1 - (1 - k) ** 3, io: k => (k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2), pop: k => 1 - Math.exp(-5.5 * k) * Math.cos(9 * k) };
  const tween = (s, f, e = ease.out) =>
    live()
      ? new Promise(done => {
          const w = { t: now(), s, f, e, done };
          tweens.add(w);
        })
      : (f(1), Promise.resolve());
  // ---- The mosquito
  const FLY = byId('fly'),
    fx = FLY.getContext('2d'),
    pics = {},
    TIP = [350 / 480, 330 / 400];
  const bug = { x: 0, y: 0, dir: 1, mode: 'away', perch: null, at: 0, pose: 'sit', fill: 1, size: 170, tilt: 0, next: 0, act: null, k: 1 };
  // Every pose is a cell of mosquito.webp. Its belly is a picture of its own, drawn under it, and each row of belly.webp is a little fuller.
  const POSES = [
      'sit',
      'left',
      'right',
      'blink-1',
      'blink-2',
      'dip-1',
      'dip-2',
      'dip-3',
      'beat-1',
      'beat-2',
      'beat-3',
      'beat-4',
      'beat-5',
      'beat-6',
      'fly-1',
      'duck-1',
      'duck-2',
      'duck-3',
    ],
    BELLIES = ['sit', 'fly-1', 'fly-3', 'duck-1', 'duck-2', 'duck-3'];
  const loadPics = () =>
    Promise.all(
      [
        ['mosquito', 'media/mosquito.webp'],
        ['belly', 'media/belly.webp'],
      ].map(([name, file]) => {
        const i = new Image();
        i.src = here + file;
        return i.decode().then(() => {
          pics[name] = i;
        });
      }),
    );
  const bellyOf = n => BELLIES.indexOf(/^(duck-\d|fly-1)$/.test(n) ? n : /^beat/.test(n) ? 'fly-3' : 'sit');
  let shown = '';
  function paint() {
    const f = clamp(Math.round(bug.fill), 1, 5),
      key = bug.pose + f;
    if (key !== shown && pics.mosquito && pics.belly) {
      shown = key;
      const n = POSES.indexOf(bug.pose);
      fx.clearRect(0, 0, 480, 400);
      fx.drawImage(pics.belly, bellyOf(bug.pose) * 141, (f - 1) * 147, 141, 147, 84, 140, 141, 147);
      fx.drawImage(pics.mosquito, (n % 6) * 480, ((n / 6) | 0) * 400, 480, 400, 0, 0, 480, 400);
    }
    const s = bug.size,
      h = (s * 400) / 480,
      k = bug.k,
      ox = bug.dir > 0 ? TIP[0] : 1 - TIP[0];
    // It shrinks around its middle, so the tip of its beak has to be found again.
    const x = bug.x - s / 2 - (ox - 0.5) * s * k,
      y = bug.y - h / 2 - (TIP[1] - 0.5) * h * k;
    FLY.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) rotate(${bug.tilt.toFixed(1)}deg) scale(${(bug.dir * k).toFixed(3)}, ${k.toFixed(3)})`;
  }
  // Everything with words but the headings it bites, as boxes on the page. The mosquito rests on none of them. BODY is three boxes around the drawing in any pose it rests in, from the tip of its beak, in its own widths: wings, then head and back legs, then belly and beak. One box would hold so much air that it finds no room on Chess.
  const BODY = [
    [-0.53, -0.69, -0.1, -0.52],
    [-0.67, -0.52, 0.09, -0.27],
    [-0.4, -0.27, 0.1, 0.07],
  ];
  let words_ = [];
  function readable() {
    const o = home.getBoundingClientRect(),
      add = r => r.width > 1 && words_.push([r.left - o.left, r.top - o.top, r.right - o.left, r.bottom - o.top]);
    words_ = [];
    const w = document.createTreeWalker(home, NodeFilter.SHOW_TEXT),
      R = document.createRange();
    while (w.nextNode()) {
      const e = w.currentNode.parentElement;
      if (!w.currentNode.data.trim() || e.closest('h2')?.querySelector('.bit') || (!e.matches('.found') && e.closest('.sr, [aria-hidden="true"]'))) continue;
      R.selectNodeContents(w.currentNode);
      [...R.getClientRects()].forEach(add);
    }
    $$('a, .code, .win, button:not(.app, .play)', home).forEach(e => add(e.getBoundingClientRect()));
  }
  const say = (e, text) => {
    e.textContent = text;
    readable();
  };
  const cover = (x, y, dir, room = 0, k = 1) => {
    const s = bug.size * k;
    let n = 0;
    for (const B of BODY) {
      const l = x + (dir > 0 ? B[0] : -B[2]) * s - room,
        r = x + (dir > 0 ? B[2] : -B[0]) * s + room,
        t = y + B[1] * s - room,
        b = y + B[3] * s + room;
      for (const q of words_) {
        const w = Math.min(r, q[2]) - Math.max(l, q[0]),
          h = Math.min(b, q[3]) - Math.max(t, q[1]);
        if (w > 0 && h > 0) n += w * h;
      }
    }
    return n;
  };
  const facing = (x, y, k = 1) => {
    const s = bug.size * k,
      d = x < s * 0.62 ? -1 : 1,
      o = d > 0 ? x + s * 0.72 : x - s * 0.72;
    return cover(x, y, d, 0, k) && o > 0 && o < home.clientWidth && !cover(x, y, -d, 0, k) ? -d : d;
  };
  // It rises and sinks a little while it hovers.
  const HOVER = 12;
  // The clear place nearest to where it wants to go, or none.
  function clear(x, y) {
    const w = home.clientWidth,
      t = topOf(),
      s = bug.size;
    let best,
      low = Infinity;
    for (const dx of [0, -0.2, 0.2, -0.4, 0.4, -0.6, 0.6])
      for (const dy of [0, -80, 80, -160, 160, -240, 240]) {
        const X = clamp(x + dx * w, s * 0.2, w - 20),
          Y = clamp(y + dy, t + s * 0.95, t + innerHeight * 0.9),
          D = Math.abs(X - bug.x) > 30 ? Math.sign(X - bug.x) : bug.dir,
          c = Math.hypot(X - x, Y - y);
        if (c < low && !cover(X, Y, D, HOVER)) {
          low = c;
          best = { x: X, y: Y };
        }
      }
    return best;
  }
  // On an app it sits where the rim is clear of names, as near as it can to the place in the page.
  function rim(app, x, y) {
    const [X, Y] = off(app),
      r = Math.hypot(x - X, y - Y),
      a = Math.atan2(y - Y, x - X);
    for (let i = 0; i <= 40; i++) {
      const k = a + (i % 2 ? -1 : 1) * Math.ceil(i / 2) * 0.08,
        p = { x: X + r * Math.cos(k), y: Y + r * Math.sin(k) };
      if (!cover(p.x, p.y, facing(p.x, p.y))) return p;
    }
    return { x, y };
  }
  let perches = [];
  function measure() {
    bug.size = clamp(home.clientWidth * 0.43, 150, 285);
    FLY.style.setProperty('--fly', bug.size + 'px');
    readable();
    perches = $$('[data-perch]').map(e => {
      const [x, y] = off(e),
        b = e.matches('.bit'),
        app = e.closest('.app'),
        o = app ? app.offsetWidth / 2 : 0,
        k = 'small' in e.dataset && home.clientWidth < 1200 ? 0.62 : 1; // room for it above the name
      let at = { x: x + e.offsetWidth / 2 - o, y: y + (b ? e.offsetHeight * 0.2 : 0) - o };
      if (app) at = rim(app, at.x, at.y);
      return Object.assign(perches.find(p => p.e === e) || { e, name: e.dataset.perch, spare: 'spare' in e.dataset, done: false }, at, { k, free: !cover(at.x, at.y, facing(at.x, at.y, k), 0, k) });
    });
    for (const s of skins) {
      const w = $('.relief', s.el);
      if (w) s.word = [w.offsetLeft, w.offsetTop, w.offsetWidth, w.offsetHeight];
      const A = $('.apps', s.el);
      if (A)
        $$('.app', A).forEach((e, i) => {
          const b = (s.blobs[i] ||= { size: 1, fill: +e.dataset.fill, hurt: 0, flat: 0, e });
          b.x = A.offsetLeft + e.offsetLeft;
          b.y = A.offsetTop + e.offsetTop;
          b.r = e.offsetWidth / 2;
        });
    }
  }
  // A spare perch is for windows that show none of the real ones: the end of the page in a low window.
  const topOf = () => scrollY - home.offsetTop,
    spot = () => {
      const t = topOf(),
        hi = t + 110,
        lo = t + innerHeight * 0.86;
      return perches
        .filter(p => p.free && p.y > hi + 20 && p.y < lo && !(p.name === 'chess' && chess.n === 2) && (p.name !== 'name' || skins[0]))
        .sort((a, b) => a.spare - b.spare || Math.abs(a.y - t - innerHeight * 0.42) - Math.abs(b.y - t - innerHeight * 0.42))[0];
    };
  function flyTo(to, { quick = false, then } = {}) {
    const a = { x: bug.x, y: bug.y },
      b = typeof to === 'function' ? to() : to,
      d = Math.hypot(b.x - a.x, b.y - a.y),
      W = home.clientWidth,
      T = topOf(),
      gone = d > innerHeight * 1.6 || a.y < T || a.y > T + innerHeight + bug.size * 0.7 || a.x < -bug.size * 0.1 || a.x > W + bug.size * 0.8;
    bug.mode = 'fly';
    if (Math.abs(b.x - a.x) > 30) bug.dir = b.x > a.x ? 1 : -1;
    if (b.keep) bug.dir = facing(b.x, b.y, b.k);
    // Out of sight it may come in from either side. Of the ways there, it takes the one that crosses the least text.
    const near = b.x > W / 2 ? -bug.size : W + bug.size,
      from = gone ? [near, W - near].flatMap(x => [-0.3, -0.55, 0.05].map(k => ({ x, y: b.y + innerHeight * k }))) : [a];
    let way,
      low = Infinity;
    for (const A of from) {
      const D = Math.hypot(b.x - A.x, b.y - A.y),
        lift = clamp(D * 0.28, 30, 150);
      for (const [side, up] of [
        [0.18, lift],
        [0.18, lift * 2.2],
        [-0.5, lift],
        [0.7, lift],
        [0, -lift],
      ]) {
        const c = { x: (A.x + b.x) / 2 + (b.y - A.y) * side, y: Math.min(A.y, b.y) - up };
        let n = 0;
        for (let e = 0.1; e < 1; e += 0.1)
          n += cover((1 - e) ** 2 * A.x + 2 * (1 - e) * e * c.x + e * e * b.x, (1 - e) ** 2 * A.y + 2 * (1 - e) * e * c.y + e * e * b.y, bug.dir);
        if (n < low) {
          low = n;
          way = { a: A, c, D };
        }
      }
    }
    const D = way.D;
    bug.act = {
      a: way.a,
      c: way.c,
      to: typeof to === 'function' ? to : () => to,
      k: bug.k,
      t: now(),
      s: quick ? clamp(D / 1100, 0.22, 0.6) : clamp(D / 620, 0.55, 1.25),
      then,
    };
  }
  async function land(p) {
    bug.mode = 'sit';
    bug.pose = 'sit';
    bug.tilt = 0;
    bug.next = now() + 2.2;
    if (!p || p.done) return;
    p.done = true;
    bug.since = now(); // else it leaves for the next letter before it bites this one
    await wait(260);
    if (bug.perch === p && bug.mode === 'sit') await bite(p);
    else p.done = false;
  }
  async function bite(p) {
    bug.mode = 'bite';
    for (const f of ['dip-1', 'dip-2', 'dip-3']) {
      bug.pose = f;
      await wait(55);
    }
    tone('tick');
    p?.e.classList.add('bitten');
    const s = skins.find(s => s.el.contains(p?.e));
    if (p) SCENE[p.name]?.(p, s);
    const full = bug.fill;
    tween(0.9, k => {
      if (bug.mode === 'bite') bug.fill = full + k * 0.55;
    });
    await wait(700);
    for (const f of ['dip-2', 'dip-1', 'sit']) {
      if (bug.mode !== 'bite') return;
      bug.pose = f;
      await wait(60);
    }
    bug.mode = 'sit';
    bug.since = now();
    bug.next = now() + 2.4;
  }
  function leave() {
    bug.perch = null;
    bug.act = null;
    flyTo({ x: home.clientWidth + bug.size * 1.3, y: topOf() + innerHeight * 0.3 }, { then: () => (bug.mode = 'away') });
  }
  function hoverNear(x, y, since = 0) {
    const p = clear(x, y);
    if (!p) return leave();
    flyTo(p, {
      quick: true,
      then: () => {
        bug.mode = 'hover';
        bug.at = now() - since;
      },
    });
  }
  const goPerch = p => {
    bug.perch = p;
    flyTo(() => ({ x: p.x, y: p.y, k: p.k, keep: true }), { then: () => land(p) });
  };
  async function dodge(x, y) {
    bug.perch = null;
    bug.mode = 'duck';
    for (const f of ['duck-1', 'duck-2', 'duck-3']) {
      bug.pose = f;
      await wait(26);
    }
    const w = home.clientWidth,
      t = topOf(),
      side = bug.x > x ? 1 : -1;
    const nx = clamp(x + side * (w * 0.28 + Math.random() * w * 0.18), bug.size * 0.7, w - 30);
    hoverNear(
      Math.abs(nx - x) < 90 ? (x > w / 2 ? bug.size * 0.8 : w - 40) : nx,
      clamp(y - 60 + Math.random() * 120, t + bug.size * 0.95, t + innerHeight * 0.85),
    );
  }
  bug.since = 0;
  let lastY = 0,
    fast = 0;
  function stepBug(t) {
    const v = Math.abs(scrollY - lastY);
    lastY = scrollY;
    fast = v > 26 ? t : fast;
    if (bug.act) {
      const A = bug.act,
        k = clamp((t - A.t) / A.s, 0, 1),
        e = ease.io(k),
        b = A.to(),
        q = 1 - e,
        px = bug.x;
      bug.x = q * q * A.a.x + 2 * q * e * A.c.x + e * e * b.x;
      bug.y = q * q * A.a.y + 2 * q * e * A.c.y + e * e * b.y;
      bug.k = A.k + ((b.k ?? 1) - A.k) * e;
      bug.tilt += (clamp((bug.x - px) * 1.4, -13, 13) - bug.tilt) * 0.15;
      bug.pose = 'beat-' + (1 + (Math.floor(t * 42) % 6));
      if (k >= 1) {
        bug.act = null;
        A.then?.();
      }
    } else if (bug.mode === 'hover') {
      bug.pose = 'beat-' + (1 + (Math.floor(t * 42) % 6));
      bug.y += Math.sin(t * 4) * 0.35;
      bug.tilt *= 0.9;
      if (t - bug.at > 2.6) {
        bug.mode = 'lost';
      }
    } else if (bug.mode === 'sit' && t > bug.next) {
      bug.next = t + 2.6 + Math.random() * 2.6;
      const r = Math.random();
      (async () => {
        const seq =
          r < 0.5
            ? [
                ['blink-1', 60],
                ['blink-2', 90],
                ['blink-1', 60],
              ]
            : r < 0.75
              ? [['left', 800]]
              : [['right', 800]];
        for (const [f, ms] of seq) {
          if (bug.mode !== 'sit') return;
          bug.pose = f;
          await wait(ms);
        }
        if (bug.mode === 'sit') bug.pose = 'sit';
      })();
    }
    if (['sit', 'lost', 'away'].includes(bug.mode) && t - fast > 0.16) {
      const T = topOf(),
        seen = bug.perch && bug.perch.y > T + 90 && bug.perch.y < T + innerHeight * 0.9 && bug.mode === 'sit';
      if (!seen) {
        const p = spot();
        if (p && p !== bug.perch) goPerch(p);
        else if (p) goPerch(p);
        else if (bug.mode !== 'away') leave();
      } else if (t - bug.since > 1.5) {
        const p = perches.find(p => p.free && !p.spare && !p.done && (p.name !== 'name' || skins[0]) && p.y > T + innerHeight * 0.24 && p.y < T + innerHeight * 0.8);
        if (p) goPerch(p);
      }
    }
  }
  // ---- What a bite starts. One scene at a time, because there is one mosquito.
  const skins = [],
    SCENE = {
      name(p, s) {
        if (!s) return;
        s.front = [p.x, p.y, 0];
        s.bite(p.x, p.y, 1.1);
        const far = s.word[2] * 1.15;
        tween(2.1, k => (s.front[2] = k * far), ease.io);
        tween(1.5, k => (s.rise = 1 + 0.22 * Math.sin(Math.PI * k)));
      },
      chess(p, s) {
        s?.bite(p.x - s.el.offsetLeft, p.y - s.el.offsetTop, 0.5);
        clearTimeout(chess.t);
        chess.t = setTimeout(() => {
          if (chess.n) return;
          hit();
          chess.t = setTimeout(hit, 1700);
        }, 1300);
      },
      drinks() {
        grow();
      },
      teach() {
        teach();
      },
      keys() {
        if (!$('.pad[aria-pressed="true"]')) press($('.pad'));
      },
      names() {
        type();
      },
      eat() {},
      can() {},
      last(p, s) {
        s?.bite(p.x - s.el.offsetLeft, p.y - s.el.offsetTop, 0.9);
      },
    };
  // 1. The app. Its films wait until all the rest is there, play once while they are in view, and rest on their last picture. With Reduce Motion or Save Data nothing plays until somebody asks.
  let drawn;
  const settled = Promise.all([
    new Promise(r => (drawn = r)),
    new Promise(r => (document.readyState === 'complete' ? r() : addEventListener('load', r, { once: true }))),
  ]);
  const frugal = !!navigator.connection?.saveData;
  const inView = new IntersectionObserver(
    all =>
      all.forEach(({ target, isIntersecting }) => {
        const v = target.film;
        if (!isIntersecting) v?.pause();
        else if (live() && !frugal && !target.stopped && !v?.ended) roll(target);
      }),
    { threshold: 0.45 },
  );
  async function roll(win, asked = false) {
    if (!asked) {
      await settled;
      const { top, bottom, height } = win.getBoundingClientRect();
      if (!height || bottom <= 0 || top >= innerHeight || win.stopped || win.film?.ended || !live() || frugal) return;
    }
    if (document.hidden) return;
    if (!win.film) {
      const v = (win.film = document.createElement('video')),
        halt = $('.halt', win.parentElement);
      Object.assign(v, { muted: true, playsInline: true, src: here + 'media/' + win.dataset.film + (matchMedia('(max-width: 599px)').matches ? '-s.mp4' : '.mp4') });
      v.setAttribute('aria-hidden', 'true');
      v.addEventListener('playing', () => v.classList.add('plays'), { once: true });
      if (halt) for (const n of ['play', 'pause', 'ended']) v.addEventListener(n, () => (halt.textContent = v.ended ? 'Again' : v.paused ? 'Play' : 'Pause'));
      win.append(v);
    }
    win.film.play().catch(() => {});
  }
  $$('.win[data-film]').forEach(win => {
    const halt = $('.halt', win.parentElement);
    inView.observe(win);
    if (!halt) return;
    halt.hidden = false;
    halt.textContent = 'Play';
    halt.onclick = () => {
      win.stopped = !!win.film && !win.film.paused;
      if (win.stopped) win.film.pause();
      else roll(win, true);
    };
  });
  const tabs = $$('[role="tab"]');
  function show(tab, focus) {
    tabs.forEach(b => {
      b.setAttribute('aria-selected', b === tab);
      b.tabIndex = b === tab ? 0 : -1;
      byId(b.getAttribute('aria-controls')).classList.toggle('on', b === tab);
    });
    if (focus) tab.focus();
    tab.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    tone('click');
    lay();
  }
  tabs.forEach((b, i) => {
    b.onclick = () => show(b);
    b.onkeydown = e => {
      const to = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (to === undefined) return;
      e.preventDefault();
      show(tabs[(to + tabs.length) % tabs.length], true);
    };
  });
  // 2. Chess
  const chess = { n: 0, e: $('.app.big'), said: byId('said') };
  function hit() {
    const s = skins[1],
      b = s?.blobs[5],
      [ox, oy] = b ? [b.x, b.y] : [0, 0];
    clearTimeout(chess.t);
    chess.n++;
    if (chess.n === 1) {
      say(chess.said, chess.said.dataset.one);
      tone('thud');
      if (b) {
        s.bite(ox + b.r * 0.3, oy - b.r * 0.3, 0.8);
        tween(1.1, k => {
          b.hurt = 1 - k;
          b.size = 1 - 0.13 * Math.sin(Math.PI * Math.min(1, k * 1.3)) + 0.05 * k;
        });
      }
      return;
    }
    if (chess.n === 2) {
      say(chess.said, chess.said.dataset.two);
      tone('thud');
      chess.e.classList.add('flat');
      if (b) {
        s.bite(ox, oy, 2);
        tween(0.5, k => {
          b.size = 1.05 - 0.5 * k;
          b.fill = 0.943 * (1 - k);
          b.flat = k;
        });
        s.blobs.slice(0, 5).forEach(o =>
          tween(1.2, k => {
            o.hurt = 1 - k;
          }),
        );
      }
      if (bug.perch?.name === 'chess') {
        const w = home.clientWidth,
          y = bug.y;
        bug.perch = null;
        bug.fill = 5;
        hoverNear(clamp(bug.x + 90, 120, w - 20), y - 110, 1);
      }
      chess.t = setTimeout(hit, 6000);
      return;
    }
    chess.n = 0;
    say(chess.said, chess.said.dataset.zero);
    chess.e.classList.remove('flat');
    if (b)
      tween(
        0.9,
        k => {
          b.size = 0.55 + 0.45 * k;
          b.fill = 0.943 * Math.min(1, k * 1.2);
          b.flat = 1 - Math.min(1, k);
          b.hurt = 0;
        },
        ease.pop,
      );
  }
  chess.e.onclick = () => {
    if (live()) hit();
  };
  // 3. Veins. The trunk follows the scroll, a branch grows when the blood gets there.
  const tree = $('.tree'),
    svg = $('.blood', tree),
    LI = $$('li', tree),
    NS = 'http://www.w3.org/2000/svg',
    // A drawing of its own: WebKit paints a whole drawing again when a part of it moves.
    pulse = document.createElementNS(NS, 'svg'),
    drop = document.createElementNS(NS, 'circle');
  pulse.setAttribute('class', 'pulse');
  pulse.setAttribute('viewBox', '-7 -7 14 14');
  pulse.append(drop);
  svg.after(pulse);
  let UP = 70,
    trunk,
    twigs = [],
    grown = false,
    veinT = 0;
  function veins() {
    const W = tree.clientWidth,
      H = tree.clientHeight,
      wide = innerWidth >= 900,
      cx = wide ? W / 2 : 14;
    UP = wide ? 70 : 34;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.replaceChildren();
    let d = `M${cx} ${-UP}`;
    for (let y = -UP, i = 0; y < H - 60; y += 90, i++) d += `S${cx + (i % 2 ? 9 : -9)} ${y + 60} ${cx} ${Math.min(H - 60, y + 90)}`;
    const path = (d, w) => {
      const p = document.createElementNS(NS, 'path');
      p.setAttribute('d', d);
      p.setAttribute('stroke-width', w);
      p.len = p.getTotalLength();
      p.style.strokeDasharray = p.len + 1;
      p.style.strokeDashoffset = live() && !grown ? p.len + 1 : live() ? p.style.strokeDashoffset : 0;
      svg.append(p);
      return p;
    };
    trunk = path(d, wide ? 15 : 10);
    twigs = LI.map((li, i) => {
      const k = $('.knob', li),
        r = k.offsetWidth / 2,
        shift = wide && i % 2 ? 66 : 0,
        x = li.offsetLeft + k.offsetLeft - (k.offsetParent === li ? 0 : li.offsetLeft) + r,
        y = li.offsetTop + li.offsetHeight / 2 + shift,
        s = x > cx ? 1 : -1,
        y0 = Math.max(-30, y - (wide ? 90 : 46));
      const p = path(`M${cx} ${y0}C${cx + s * 4} ${y0 + (y - y0) * 0.75} ${cx + (x - cx) * 0.4} ${y + 6} ${x - s * r * 0.6} ${y}`, wide ? 8 : 6);
      return { p, li, y0, on: li.classList.contains('on') };
    });
    drop.setAttribute('r', wide ? 6 : 4.5);
    pulse.style.opacity = 0;
    if (!live()) LI.forEach(l => l.classList.add('on'));
    else
      twigs.forEach(t => {
        if (t.on) t.p.style.strokeDashoffset = 0;
      });
  }
  const grow = () => {
    grown = true;
  };
  let reach = 0,
    beat = { i: -1, t: 0 };
  function stepVeins(t) {
    if (!trunk) return;
    const r = tree.getBoundingClientRect();
    if (r.bottom < -100 || r.top > innerHeight + 100) return;
    const H = r.height + 10,
      goal = clamp((innerHeight * 0.93 - r.top) / H, 0, 1);
    if (!grown && r.top < innerHeight * 0.8) grown = true;
    if (grown) reach = Math.max(reach, reach + clamp(goal - reach, 0, 0.02));
    trunk.style.strokeDashoffset = (trunk.len + 1) * (1 - reach);
    for (const w of twigs)
      if (!w.on && reach * H - UP > w.y0 + 8) {
        w.on = true;
        const p = w.p;
        tween(0.5, k => (p.style.strokeDashoffset = (p.len + 1) * (1 - k))).then(() => w.li.classList.add('on'));
      }
    const up = twigs.filter(w => w.on && w.li.classList.contains('on'));
    if (up.length < 2) return;
    if (beat.i < 0 || t - beat.t > 1.9) {
      const vis = up.filter(w => {
        const q = r.top + w.y0;
        return q > 60 && q < innerHeight - 140;
      });
      if (!vis.length) {
        pulse.style.opacity = 0;
        return;
      }
      beat.n = (beat.n ?? -1) + 1;
      beat.w = vis[beat.n % vis.length];
      beat.i = 1;
      beat.t = t;
      beat.hit = false;
    }
    const k = (t - beat.t) / 1.2;
    if (k < 1) {
      const a = Math.max(0, (beat.w.y0 + UP) / H - 0.1),
        at = k < 0.5 ? trunk.getPointAtLength(trunk.len * (a + ((beat.w.y0 + UP) / H - a) * k * 2)) : beat.w.p.getPointAtLength(beat.w.p.len * (k - 0.5) * 2);
      pulse.style.transform = `translate(${at.x}px, ${at.y}px)`;
      pulse.style.opacity = 1;
    } else {
      pulse.style.opacity = 0;
      if (!beat.hit) {
        beat.hit = true;
        const n = $('.knob', beat.w.li);
        n.classList.remove('gulp');
        void n.offsetWidth;
        n.classList.add('gulp');
      }
    }
  }
  new IntersectionObserver(([e]) => e.isIntersecting && $('.drips').classList.add('on'), { threshold: 0.2 }).observe($('.drips'));
  // 4. Three lines leave the program and become three rows.
  const lab = $('.lab'),
    got = $('.got', lab),
    marks = $$('mark', lab);
  let taught = false;
  async function teach() {
    if (taught || !live()) return;
    taught = true;
    got.classList.add('on');
    const row = $$('li', got);
    for (let i = 0; i < 3; i++) {
      const m = marks[i],
        a = m.getBoundingClientRect(),
        b = row[i].getBoundingClientRect(),
        c = document.createElement('span'),
        o = home.getBoundingClientRect();
      c.textContent = m.textContent;
      c.setAttribute('aria-hidden', 'true');
      c.style.cssText = `position:absolute;left:0;top:0;z-index:3;font:700 ${getComputedStyle(m).fontSize}/1.7 var(--mono);color:var(--blood);white-space:nowrap;pointer-events:none`;
      home.append(c);
      m.classList.add('out');
      const x0 = a.left - o.left,
        y0 = a.top - o.top,
        x1 = b.left - o.left + 20,
        y1 = b.top - o.top + b.height / 2 - 14;
      await tween(
        0.62,
        k => {
          const u = 1 - k,
            mx = (x0 + x1) / 2 + 30,
            my = Math.max(y0, y1) + 36;
          c.style.transform = `translate(${u * u * x0 + 2 * u * k * mx + k * k * x1}px, ${u * u * y0 + 2 * u * k * my + k * k * y1}px)`;
        },
        ease.io,
      );
      c.remove();
      row[i].classList.add('here');
      tone('tick');
      await wait(180);
    }
  }
  // The list must not wait for a late mosquito.
  new IntersectionObserver(
    ([e]) => {
      clearTimeout(lab.t);
      if (e.isIntersecting) lab.t = setTimeout(teach, 2600);
    },
    { threshold: 0.5 },
  ).observe(got);
  // 5. Keys: tap one, or press it on the keyboard.
  const caps = $$('.pad');
  function press(c) {
    caps.forEach(x => x.setAttribute('aria-pressed', x === c));
    tone('click');
  }
  caps.forEach(c => {
    c.setAttribute('aria-pressed', 'false');
    c.onclick = () => press(c);
  });
  addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.target.closest('button, a, input, pre') || $('dialog[open]')) return;
    const r = $('.pads').getBoundingClientRect();
    if (r.bottom < 80 || r.top > innerHeight - 80) return;
    const k = e.key === 'Enter' ? '↵' : e.code.replace('Key', '').replace('Comma', ','),
      all = caps.filter(c => c.dataset.key === k);
    if (all.length) {
      e.preventDefault();
      const i = all.findIndex(c => c.getAttribute('aria-pressed') === 'true');
      press(all[(i + 1) % all.length]);
    }
  });
  // 6. Names. Each letter lets most of the dots go, until one is left.
  const dots = byId('dots'),
    dx = dots.getContext('2d');
  let field = [],
    typed = false;
  const WORD = 'hop dong';
  function sow() {
    const w = dots.clientWidth,
      h = dots.clientHeight,
      r = Math.min(devicePixelRatio || 1, 2),
      g = w < 700 ? 11 : 15;
    dots.width = w * r;
    dots.height = h * r;
    dx.setTransform(r, 0, 0, r, 0, 0);
    field = [];
    const o = $('.over'),
      O = [o.offsetLeft - 26, o.offsetTop - 26, o.offsetLeft + o.offsetWidth + 26, o.offsetTop + o.offsetHeight + 26];
    let s = 7;
    const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let y = g; y < h - 6; y += g)
      for (let x = g / 2; x < w; x += g)
        if (x < O[0] || x > O[2] || y < O[1] || y > O[3]) field.push({ x, y, n: Math.floor(-Math.log(1 - rnd() * 0.9995) / 1.05), a: 1 });
    // On a phone the name found stands above the mosquito on the heading.
    const bx = w < 700 ? w * 0.4 : w * 0.66,
      by = $('.over').offsetTop - (w < 700 ? bug.size * 0.7 + 40 : 40);
    let best = field[0];
    for (const d of field) if (Math.hypot(d.x - bx, d.y - by) < Math.hypot(best.x - bx, best.y - by)) best = d;
    const F = $('.found');
    F.style.left = best.x + 20 + 'px';
    F.style.top = best.y - 18 + 'px';
    field.forEach(d => (d.n = Math.min(d.n, 7)));
    best.n = 99;
    if (!live()) {
      field.forEach(d => (d.a = d.n > 90 ? 1 : 0.16));
    }
    dust(typed ? 8 : 0);
  }
  function dust(k) {
    const w = dots.clientWidth,
      h = dots.clientHeight;
    dx.clearRect(0, 0, w, h);
    dx.fillStyle = '#f2efe8';
    for (const d of field) {
      const a = !live() ? d.a : d.n > 90 ? 1 : clamp(d.n + 1 - k, 0, 1);
      if (d.n > 90) continue;
      const s = 1 + 1.5 * a;
      dx.globalAlpha = 0.32 + 0.55 * a;
      dx.fillRect(d.x - s / 2, d.y - s / 2, s, s);
    }
    dx.globalAlpha = 1;
    const b = field.find(d => d.n > 90);
    if (b) {
      const q = clamp((k - 6) / 2, 0, 1);
      dx.fillStyle = q > 0 || !live() ? '#ea3a53' : '#f2efe8';
      dx.beginPath();
      dx.arc(b.x, b.y, 1.3 + (live() ? q : 1) * 8, 0, 7);
      dx.fill();
      if (q > 0 && q < 1) {
        dx.strokeStyle = '#ea3a53';
        dx.lineWidth = 2;
        dx.beginPath();
        dx.arc(b.x, b.y, 10 + q * 60, 0, 7);
        dx.globalAlpha = 1 - q;
        dx.stroke();
        dx.globalAlpha = 1;
      }
    }
  }
  async function type() {
    if (typed || !live()) return;
    typed = true;
    const s = $('.typed span');
    for (let i = 1; i <= WORD.length; i++) {
      s.textContent = WORD.slice(0, i);
      tone('tick');
      await tween(0.24, k => dust(i - 1 + k));
      await wait(50);
    }
    $('.found').classList.add('on');
  }
  // 9. The last try. It always gets away, and says how often.
  let misses = 0;
  const count = $('.missed');
  home.addEventListener('pointerdown', e => {
    const s = skins.find(s => s.el.contains(e.target));
    if (!s || e.target.closest('a, button, .pitch, .code, .under')) return;
    s.press = 1;
    const r = s.cv.getBoundingClientRect();
    s.p[0] = e.clientX - r.left;
    s.p[1] = e.clientY - r.top;
  });
  addEventListener(
    'pointermove',
    e => {
      for (const s of skins)
        if (s.near) {
          const r = s.cv.getBoundingClientRect(),
            x = e.clientX - r.left,
            y = e.clientY - r.top;
          if (e.pointerType === 'mouse') {
            s.p[0] += (x - s.p[0]) * 0.5;
            s.p[1] += (y - s.p[1]) * 0.5;
            s.press = y > 0 && y < r.height ? 0.55 : 0;
          } else if (s.press) {
            s.p[0] = x;
            s.p[1] = y;
          }
        }
    },
    { passive: true },
  );
  for (const n of ['pointerup', 'pointercancel']) addEventListener(n, e => skins.forEach(s => (s.press = e.pointerType === 'mouse' ? s.press : 0)));
  home.addEventListener('click', e => {
    const o = home.getBoundingClientRect(),
      hx = e.clientX - o.left,
      hy = e.clientY - o.top;
    if (
      live() &&
      !e.target.closest('a, button, .code, .last') &&
      Math.hypot(hx - bug.x + bug.dir * bug.size * 0.22, hy - bug.y + bug.size * 0.3) < bug.size * 0.4 &&
      ['sit', 'hover'].includes(bug.mode)
    ) {
      tone('thud');
      dodge(hx, hy);
      return;
    }
    if (!live() || e.target.closest('a, button, .code, .under')) return;
    const s = skins.find(s => s.el.contains(e.target));
    if (!s || (e.target.closest('.pitch, h2') && !s.el.matches('.last'))) return;
    const r = s.cv.getBoundingClientRect(),
      x = e.clientX - r.left,
      y = e.clientY - r.top;
    if (s.el.matches('.last')) {
      s.bite(x, y, 1.5);
      tone('thud');
      misses++;
      say(count, misses === 1 ? count.dataset.one : count.dataset.many.replace('{n}', misses));
      bug.act = null;
      dodge(x + s.el.offsetLeft, y + s.el.offsetTop);
      return;
    }
    if (['sit', 'hover', 'lost', 'away'].includes(bug.mode) || bug.act) {
      const X = x + s.el.offsetLeft,
        Y = y + s.el.offsetTop;
      if (cover(X, Y, facing(X, Y), HOVER)) {
        s.bite(x, y, 1.05);
        tone('tick');
        return;
      }
      bug.perch = null;
      flyTo(
        { x: X, y: Y, keep: true },
        {
          quick: true,
          then: async () => {
            bug.mode = 'bite';
            bug.tilt = 0;
            for (const f of ['dip-1', 'dip-3']) {
              bug.pose = f;
              await wait(50);
            }
            s.bite(x, y, 1.05);
            tone('tick');
            await wait(900);
            bug.pose = 'sit';
            bug.mode = 'hover';
            bug.at = now() - 1.2;
          },
        },
      );
    }
  });
  // ---- The film
  const f = byId('film'),
    play = $('.play'),
    ctl = $('.film .controls');
  f.controls = false;
  f.muted = true;
  // The film is mixed much louder than the sounds of the page.
  f.volume = 0.5;
  const words = () => {
    byId('pause').textContent = f.paused ? 'Play film' : 'Pause';
    byId('loud').textContent = f.muted ? 'Sound on' : 'Sound off';
  };
  play.onclick = () => {
    f.muted = !snd.on;
    const refused = e => {
      if (f.muted || e.name !== 'NotAllowedError') throw e;
      f.muted = true;
      return f.play();
    };
    f.play()
      .catch(refused)
      .then(
        () => {
          play.hidden = true;
          ctl.hidden = false;
          words();
        },
        () => {
          f.controls = true;
          play.hidden = true;
        },
      );
  };
  byId('pause').onclick = f.onclick = () => (f.paused ? f.play() : f.pause());
  byId('loud').onclick = () => {
    f.muted = !f.muted;
  };
  f.onplay = f.onpause = f.onvolumechange = words;
  f.onended = () => {
    play.hidden = false;
    ctl.hidden = true;
    f.load();
  };
  addEventListener('sound', () => {
    f.muted = !snd.on;
  });
  new IntersectionObserver(([e]) => {
    if (!e.isIntersecting && !f.paused) f.pause();
  }).observe(f);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) return;
    f.pause();
    $$('.win[data-film]').forEach(win => win.film?.pause());
  });
  // ---- One loop. It rests when the page is hidden or another page is shown, and draws the skin with fewer dots when the phone is slow.
  let raf = 0,
    prev = 0,
    slow = 0,
    frames = 0;
  function loop() {
    raf = 0;
    const t = now(),
      dt = t - prev;
    prev = t;
    if (document.hidden || !live()) return;
    for (const w of tweens) {
      const k = clamp((t - w.t) / w.s, 0, 1);
      w.f(w.e(k));
      if (k >= 1) {
        tweens.delete(w);
        w.done();
      }
    }
    stepBug(t);
    paint();
    stepVeins(t);
    const on = skins.filter(s => s.near);
    on.forEach(s => s.draw(t));
    if (on.length && dt < 0.2) {
      frames++;
      slow += dt;
      if (frames === 45) {
        if (slow / 45 > 0.0215 && dpr > 0.8) {
          dpr = Math.max(0.75, dpr - 0.35);
        }
        frames = slow = 0;
      }
    }
    raf = requestAnimationFrame(loop);
  }
  const wake = () => {
    raf ||= requestAnimationFrame(loop);
  };
  function still() {
    FLY.hidden = !skins[0];
    const p = perches[0];
    if (p && pics.mosquito) {
      bug.x = p.x;
      bug.y = p.y;
      bug.k = p.k;
      bug.dir = facing(p.x, p.y, p.k);
      bug.pose = 'sit';
      bug.fill = 3;
      bug.tilt = 0;
      paint();
    }
    skins.forEach(s => {
      s.rise = 1;
      if (s.word[2]) s.front = [0, 0, 9999];
      s.draw(4);
    });
    sow();
  }
  function mode() {
    const l = live();
    home.classList.toggle('moves', l);
    chess.said.textContent = l ? chess.said.dataset.zero : chess.said.dataset.two;
    if (!l) {
      $('.typed span').textContent = WORD;
      $$('.bit').forEach(b => b.classList.add('bitten'));
      chess.e.disabled = true;
    } else chess.e.disabled = false;
  }
  function lay() {
    const small = home.clientWidth < 700;
    if (skins[0] && small !== skins[0].small) {
      skins[0].small = small;
      skins[0].relief(relief(small));
    }
    measure();
    veins();
    sow();
    if (!live()) still();
    else if (!bug.act && bug.perch && !bug.perch.free) {
      bug.perch = null;
      bug.mode = 'lost';
    } else if (!bug.act && bug.perch) {
      bug.x = bug.perch.x;
      bug.y = bug.perch.y;
      bug.k = bug.perch.k;
      bug.dir = facing(bug.x, bug.y, bug.k);
    } else if (bug.mode === 'hover') bug.mode = 'lost';
  }
  let relay;
  addEventListener('resize', () => {
    clearTimeout(relay);
    relay = setTimeout(lay, 120);
  });
  new ResizeObserver(() => {
    clearTimeout(relay);
    relay = setTimeout(lay, 120);
  }).observe(home);
  document.addEventListener('visibilitychange', wake);
  calm.addEventListener('change', () => {
    if (!live()) $$('.win').forEach(w => w.film?.pause());
    mode();
    lay();
    wake();
  });
  // Safari may draw a canvas in another font for a moment after it calls this one loaded. The name must never be engraved in that.
  async function lettersReady() {
    await document.fonts.load('40px Dela', 'Muỗi');
    const x = document.createElement('canvas').getContext('2d');
    const width = font => {
      x.font = '40px ' + font;
      return x.measureText('Muỗi').width;
    };
    for (let i = 0; ['serif', 'monospace'].some(f => width('Dela, ' + f) === width(f)); i++) {
      if (i > 60) throw new Error('the letters did not load');
      await wait(50);
    }
  }
  mode();
  (async () => {
    try {
      await lettersReady();
      for (const e of $$('.open, .pop, .last')) skins.push(new Skin(e));
      skins[0].small = home.clientWidth < 700;
      skins[0].relief(relief(skins[0].small));
      home.classList.add('skinned');
    } catch {
      skins.length = 0;
      home.classList.add('bare');
    }
    measure();
    if (skins[0] && live()) {
      skins[0].rise = 0;
      wake();
      tween(1.1, k => (skins[0].rise = k), ease.pop);
    }
    await loadPics();
    drawn();
    lay();
    FLY.hidden = false;
    bug.x = home.clientWidth + bug.size;
    bug.y = topOf() + innerHeight * 0.1;
    bug.mode = 'lost';
    wake();
  })();
})();
