// Pieces shared by the shots after the opening: more than one mosquito, the curtain of blood, and the real window that it leaves behind.
// Several mosquitoes share one shape. Before it is drawn, MO is where it stands, MS its size, MX -1 to face left, MY its turn, BF its belly. Only the one with LIVE follows the pose in P.
const MANY = `
#define HAS_PV
vec3 MO=vec3(0); float MS=1.,MX=1.,MY=0.,BF=.2,LIVE=1.;
float pv(int i){ return LIVE>.5?P[i]:i==8||i==9?1.:i==13?-1.:i==0?BF:i==9?1.+.14*Q[24]:i==12?Q[24]:i==10?.8*Q[24]:i==16?.12*Q[24]:0.; }
` + (() => { const cut = (s, a, b) => { if (!s.includes(a)) throw new Error('world: missing ' + a); return s.replaceAll(a, b); }; let s = TOY.replace(/P\[(\d+)\]/g, (m, i) => i === '1' || i === '18' ? m : `pv(${i})`); s = cut(s, 'p-=CP; p.xz=rot(YAW)*p.xz;', 'p=(p-MO)/MS; p.x*=MX; p-=CP; p.xz=rot(YAW+MY)*p.xz;'); return s; })();
// The curtain hangs CZ in front of the lens. K1 lets it fall, K2 lets it run out. SCR is the plane of the window behind it.
const CURTAIN = `
vec2 face(vec3 p){ return vec2(0); } // only the search block of the opening has a face
float curtain(vec3 p,float z,float K1,float K2){ if(NOC>.5||K1<=0.||K2>=1.) return 1e3; float b=abs(p.z-z); if(b>.6) return b-.35;
  float x=p.x,run=.42*sin(x*1.9+.6)+.24*sin(x*4.1+2.1)+.10*sin(x*9.3+.4),fold=.5+.5*sin(x*5.2+.5*sin(p.y*.8+1.)+2.*K1+1.5*K2);
  float lo=mix(2.4,-3.4,K1)-1.1*pow(.5+.5*run/.76,2.)*sin(3.14*sat(K1*.9+.1)),hi=mix(3.2,-3.0,K2)-.85*run*sin(3.14*sat(K2*.85+.15));
  float th=.05+.05*exp(-pow((p.y-lo-.12)/.13,2.))+.05*fold; float d=b-th; d=smax(d,(lo-p.y)*.55,.09); if(K2>0.) d=smax(d,(p.y-hi)*.55,.09); return d*.62; }
// The curtain belongs to the lens, not to the room. It keeps its shape and its light when the camera behind it changes.
mat3 lensAxes(){ vec3 f=normalize(uTa-uRo),r=normalize(cross(f,vec3(0,1,0))); return mat3(r,cross(r,f),-f); }
float veil(vec3 p){ const float K=.70; return curtain((p-uRo)*lensAxes()/K,-5.3,Q[16],Q[17])*K; }
#define HAS_TURN
void turn(vec3 p,inout vec3 n,inout vec3 rd){ if(veil(p)<.01){ mat3 A=lensAxes(); n=n*A; rd=rd*A; } }
float card(vec3 p,vec2 h,float r){ vec2 e=abs(p.xy)-h+r; return max(length(max(e,0.))+min(max(e.x,e.y),0.)-r,abs(p.z)-.012); }
// The capture must reach the viewer in its own colours, so this undoes the film's tone curve.
vec3 unmap(vec3 y){ y=min(y,vec3(.97)); vec3 A=2.51-2.43*y,B=.03-.59*y; return (-B+sqrt(B*B+4.*A*.14*y))/(2.*A)/2.1; }
`;
// The real window: card() is its plate at z = SZ, screen() its picture. The capture sits in the paint canvas at x 0, y 1000.
const WINDOW = c => { const h = 1.2, w = (c.width / c.height * h).toFixed(4); return `
const float SZ=2.45;
vec2 windowSD(vec3 p){ return vec2(card(p-vec3(0,0,SZ),vec2(${w},${h}),.075),23.); }
vec3 screen(vec3 p){ vec2 u=vec2(p.x/${w},p.y/${h})*.5+.5; return unmap(texture(uTex,vec2(u.x*${(c.width / 2048).toFixed(5)},1.-(1000.+(1.-u.y)*${c.height}.)/2048.)).rgb); }
`; };
// Letters with real shape. Each word gets its own row of signed distance, in ems, so a word can be raised, filled or drained. word(p, row) takes p from the start of the word on its baseline.
const LET = { px: 160, pad: 40, rh: 260, base: 200 };
const letters = (rows, cols) => {
  const { px, pad, rh, base } = LET, w = Math.ceil(cols * px * .6) + pad * 2, h = rh * rows.length, data = new Float32Array(w * h), c = document.createElement('canvas'); c.width = w; c.height = rh; const q = c.getContext('2d', { willReadFrequently: true });
  const pass = (f, n) => { const v = new Int32Array(n), z = new Float64Array(n + 1), d = new Float64Array(n); let k = 0; v[0] = 0; z[0] = -1e20; z[1] = 1e20; for (let i = 1; i < n; i++) { let s; do { const r = v[k]; s = (f[i] + i * i - f[r] - r * r) / (2 * i - 2 * r); } while (s <= z[k] && --k > -1); k++; v[k] = i; z[k] = s; z[k + 1] = 1e20; } k = 0; for (let i = 0; i < n; i++) { while (z[k + 1] < i) k++; d[i] = (i - v[k]) ** 2 + f[v[k]]; } return d; };
  const edt = on => { const g = new Float64Array(w * rh); for (let x = 0; x < w; x++) { const f = new Float64Array(rh); for (let y = 0; y < rh; y++) f[y] = on(x, y); const d = pass(f, rh); for (let y = 0; y < rh; y++) g[y * w + x] = d[y]; } for (let y = 0; y < rh; y++) { const d = pass(g.slice(y * w, y * w + w), w); g.set(d, y * w); } return g; };
  rows.forEach((s, r) => { q.fillStyle = '#000'; q.fillRect(0, 0, w, rh); q.fillStyle = '#fff'; q.font = mono(px, 700); q.fillText(s, pad, base); const im = q.getImageData(0, 0, w, rh).data, A = (x, y) => im[(y * w + x) * 4] / 255, o = edt((x, y) => { const a = A(x, y); return a >= 1 ? 0 : a <= 0 ? 1e12 : Math.max(0, .5 - a) ** 2; }), i = edt((x, y) => { const a = A(x, y); return a <= 0 ? 0 : a >= 1 ? 1e12 : Math.max(0, a - .5) ** 2; }); for (let k = 0; k < w * rh; k++) data[r * w * rh + k] = (Math.sqrt(o[k]) - Math.sqrt(i[k])) / px; });
  return { w, h, data, glsl: `
float word(vec2 p,float row){ vec2 u=vec2(${pad}.+p.x*${px}.,${base}.-p.y*${px}.),v=clamp(u,vec2(1.),vec2(${w - 1}.,${rh - 1}.)); return textureLod(uSdf,(v+vec2(0.,row*${rh}.))/vec2(${w}.,${h}.),0.).r+length(u-v)/${px}.; }
` };
};
const paintWindow = (q, c) => { q.save(); q.beginPath(); q.roundRect(2, 1002, c.width - 4, c.height - 4, 34); q.clip(); q.drawImage(c, 0, 1000); q.restore(); };
const CAPS = {}; // name -> image. The files are real captures of the app and are never drawn by hand.
const cap = (name, src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { CAPS[name] = i; ok(); }; i.onerror = () => no(new Error('capture ' + src)); i.src = src; });
// What every shot with a real window does at its end: the curtain falls at a, the window is behind it at a + .43, and it stands clear at a + 1.12.
const reveal = (t, a, Q) => { Q[16] = linearEase(t, a, a + .46); Q[17] = linearEase(t, a + .50, a + 1.12); Q[18] = t >= a + .43 ? 1 : 0; return Q; };
const SHOWN = { cam: [0, 0, 7.9], ta: [0, 0, 0], fov: .5, lens: .012, focus: 5.43, lit: 1 };
const springy = (x, f = 13, d = 5.5) => x <= 0 ? 0 : 1 - Math.exp(-d * x) * Math.cos(f * x);
const linearEase = (t, a, b) => { const x = seg(t, a, b); return x * x * (3 - 2 * x); };
