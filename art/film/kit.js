// Shared kit: camera, light, skin, blood, focus, motion blur and text.
// Every frame averages N renders spread over the shutter, the lens and the pixel, so blur and focus are real.
// A shot registers itself with SHOT(name, { len, glsl, state(t), words(t), paint?, sdf? }) and is a pure function of its own time.
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k;
const sm = x => x * x * x * (x * (6 * x - 15) + 10), out = x => 1 - Math.pow(1 - x, 4);
const SHOTS = {}; window.SHOT = (name, o) => { SHOTS[name] = o; };

const KIT_A = `
uniform float Q[32]; uniform vec2 uSub, uLens; uniform float uFocus, uLit; uniform sampler2D uSdf;
float jit, NOC=0.; // NOC 1 leaves the curtain out, so that it throws no shadow on the scene
float smax(float a,float b,float k){ return -smin(-a,-b,k); }
// Finer rings than the shared belly, and wings folded like a roof so that a side view shows their face.
float bel(vec3 p,float f){ vec3 q=bellyFrame(p,f).xyz; float r=.07+.31*f; r*=1.-.10*q.x; vec3 e=vec3(.40+.14*f,r,r); float d=ell(q,e); return d+.009*(1.-.4*f)*smoothstep(.0,.12,e.x-abs(q.x))*(1.-pow(abs(cos(q.x*(26.-7.*f))),.35)); }
vec3 wq(vec3 p,float f){ vec3 q=vec3(p.xy,abs(p.z))-vec3(-.02,.14,.045); q.xy=rot(-(.16-.02*f))*q.xy; q.yz=rot(-.95)*q.yz; q.xz=rot(-.20-.22*f)*q.xz; q.x+=.56; return q; }
float wing2(vec3 p,float f){ float b=length(p-vec3(-.45,.3,0))-1.5; if(b>.3) return b; vec3 q=wq(p,f); float w=.19*(1.+.35*q.x)*sqrt(max(0.,1.-q.x*q.x/.36)); float d=max(abs(q.y+.05*q.z*q.z*8.)-.0025,abs(q.z)-w); return max(d,abs(q.x)-.6)*.75; }
float vein2(vec3 p,float f){ vec3 q=wq(p,f); float w=.19*(1.+.35*q.x)*sqrt(max(0.,1.-q.x*q.x/.36)),v=smoothstep(w-.022,w-.004,abs(q.z)); for(int i=0;i<4;i++){ float k=(float(i)-1.5)/2.2; v=max(v,smoothstep(.011,.002,abs(q.z-w*k*(1.-.3*q.x)))*.8); } return v; }
// The hand lies palm down at y = 0. Fingertips point to -x, the arm leaves to +x, the thumb is on the near side.
vec3 fingerTip(int i){ float f=float(i); float l=i==0?1.02:i==1?1.36:i==2?1.46:1.30; return vec3(-l,.085,-.60+.385*f+.05*(f-1.5)); }
float hand(vec3 p){ if(p.y>1.7) return p.y-1.1; float d=box(p-vec3(1.05,.26+.03*p.z,0),vec3(.86,.17,.74),.16);
  d=smin(d,ell(p-vec3(1.45,.20,.55),vec3(.55,.20,.36)),.16);
  for(int i=0;i<4;i++){ vec3 e=fingerTip(i),a=vec3(.32,.27,-.56+.375*float(i)); vec3 k=mix(a,e,.46)+vec3(0,.10,0),j=mix(a,e,.78)+vec3(0,.055,0); float r=i==0?.125:.145;
    float g=min(cone(p,a,k,r*1.12,r),min(cone(p,k,j,r,r*.90),cone(p,j,e,r*.90,r*.74))); g=smin(g,sph(p-k-vec3(0,.012,0),r*1.02),.05); d=smin(d,g,i==0?.07:.075); }
  float th=min(cone(p,vec3(1.45,.18,.72),vec3(.80,.17,1.16),.20,.155),cone(p,vec3(.80,.17,1.16),vec3(.30,.11,1.27),.15,.115)); d=smin(d,th,.16);
  return smin(d,cone(p,vec3(1.85,.32,0),vec3(5.2,.95,0),.50,.60),.45); }
float nail(vec3 p){ float d=1e3; for(int i=0;i<4;i++){ vec3 e=fingerTip(i); vec3 q=p-e-vec3(.045,.085,0); q.xy=rot(.10)*q.xy; d=min(d,box(q,vec3(.105,.05,.066),.045)); } vec3 q=p-vec3(.37,.21,1.26); q.xz=rot(.22)*q.xz; return min(d,box(q,vec3(.125,.05,.085),.055)); }
`;
// The hooks a shot may define: LM (its mosquito's own space), mapW and veinW (wings), mat (materials from 10 up), tint and liq (blood).
const KIT_B = `
#ifndef KD
#define KD normalize(vec3(-.42,.80,-.50))
#endif
#ifndef FD
#define FD normalize(vec3(-.5,.35,.8))
#endif
#ifndef FOG
#define FOG vec2(5.,8.)
#endif
#ifndef KEYK
#define KEYK 1.
#endif
#ifndef HAS_LM
vec3 LM(vec3 p){ return p; }
#endif
#ifndef HAS_WINGS
float mapW(vec3 p){ return 1e3; } float veinW(vec3 p){ return 0.; }
#endif
#ifndef HAS_MAT
void mat(vec3 p,vec3 n,float m,inout vec3 al,inout float g,inout vec3 em){}
#endif
#ifndef HAS_TINT
void tint(vec3 p,inout vec3 deep,inout vec3 thin,inout float th){}
#endif
#ifndef HAS_LIQ
void liq(vec3 p,vec3 n,inout vec3 c){}
#endif
#ifndef HAS_BACK
vec3 back(vec3 rd){ return vec3(.0042,.0036,.0042)*(1.+3.2*exp(-7.*pow(rd.y-.02,2.)*6.))*uLit; }
#endif
float tone(vec3 p,vec3 n,float m,vec3 rd,float t,inout float r){return 0.;} float sky(vec3 rd,vec2 uv,inout float r){return 0.;}
// Two soft boxes, no hard edge anywhere.
vec3 env(vec3 r){ float a=smoothstep(.80,.97,dot(r,normalize(vec3(-.55,.75,.25)))), b=smoothstep(.86,.99,dot(r,normalize(vec3(.75,.35,-.55)))); return (vec3(1.,.96,.94)*a*1.3+vec3(.9,.93,1.)*b*.6+vec3(.008,.0075,.009)*(1.+r.y))*uLit*KEYK; }
float soft(vec3 p,vec3 l){ float s=1.,t=.03+.10*jit; for(int i=0;i<26;i++){ float d=min(map(p+l*t).x,mapB(p+l*t)); s=min(s,5.*d/t); t+=clamp(d*.8,.04,.35); if(s<.01||t>5.) break; } return sat(s); }
vec3 shade(vec3 ro,vec3 rd){ jit=h2(gl_FragCoord.xy+uSub*71.);
  float t=.6,m=0.; bool hit=false; for(int i=0;i<130;i++){ gPix=max(.0011*t,.0015); vec2 d=map(ro+rd*t); if(d.x<.0012*t){hit=true;m=d.y;break;} t+=d.x*.9; if(t>13.) break; }
  if(!hit) t=13.;
  float tb=.6; bool hb=false; for(int i=0;i<110;i++){ float d=mapB(ro+rd*tb); if(d<.0012){hb=true;break;} tb+=max(d*.8,.002); if(tb>t) break; }
  vec3 c;
  if(hb&&tb<t+.01){ vec3 p=ro+rd*tb,n=nrmB(p); float ndv=sat(dot(n,-rd)); // thickness lets light through the thin rim
    float th=0.,s=.03; for(int i=0;i<10;i++){ float d=mapB(p+rd*s); if(d>0.) break; s+=max(-d*1.2,.02); } th=s;
    float k=soft(p+n*.02,KD); vec3 deep=vec3(.040,.0006,.0022),thin=vec3(.84,.017,.042); tint(p,deep,thin,th);
    c=mix(deep,thin,exp(-th*2.6))*(.22+1.25*k)*uLit*KEYK+thin*.36*sat(dot(n,FD)*.5+.5)*.42*uLit*(.35+.65*k);
    vec3 r=reflect(rd,n); c+=env(r)*(.05+.95*pow(1.-ndv,5.))*1.7*(.25+.75*k); liq(p,n,c); t=tb;
  } else if(hit){ vec3 p=ro+rd*t; gPix=.0015; vec3 n=nrm(p,m==5.?.004:.0022); float k=soft(p+n*.02,KD),a=ao(p,n),ndv=sat(dot(n,-rd)); vec3 r=reflect(rd,n);
    float dk=sat(dot(n,KD))*k,df=sat(dot(n,FD))*.5+.12;
    if(m==7.){ // skin: light bleeds red past the edge of the shadow
      float w=sat((dot(n,KD)+.30)/1.30)*(.15+.85*k); vec3 al=vec3(.30,.165,.120)*(.86+.28*vn(p.xz*9.)); float nl=0.; mat(p,n,m,al,nl,c); vec3 e0=vec3(0); if(nl>0.) al=mix(al,vec3(.46,.27,.22),nl);
      c=al*(pow(vec3(w),vec3(.85,1.25,1.4))*1.15*KEYK+df*.13*a)*uLit+vec3(.5,.10,.07)*pow(1.-ndv,3.)*.07*uLit+env(r)*(.035+.16*nl+.35*pow(1.-ndv,5.))*(.2+.8*k); }
    else if(m>=5.){ vec3 al=vec3(.040,.027,.025),em=vec3(0); float gl=.03; mat(p,n,m,al,gl,em); c=al*(dk*2.2*KEYK+df*.12*a)*uLit+env(r)*(gl+(1.-gl)*pow(1.-ndv,5.)*step(.05,gl))*(.25+.75*k)+em*uLit; }
    else { vec3 al=vec3(.030,.026,.028); float g=.05; vec3 q=LM(p); if(m==3.) al=mix(al,vec3(.34,.32,.31),smoothstep(.45,.55,.5+.5*sin(length(q)*21.))*.75); if(m==2.) g=.5; if(m==1.&&length(q)<.4) al=mix(al,vec3(.45,.43,.42),smoothstep(.016,.004,abs(abs(q.z)-.055))*smoothstep(-.17,-.10,q.x)*step(.03,q.y)*.8);
      c=al*(dk*2.4*KEYK+df*.5*a)*uLit+env(r)*(g+(1.-g)*pow(1.-ndv,5.))*(.3+.7*k)*.9; c+=vec3(.55,.52,.50)*pow(1.-ndv,3.5)*.20*(.3+.7*k)*uLit*KEYK; }
  } else c=back(rd);
  c=mix(c,back(rd),sat((t-FOG.x)/FOG.y));
  float w=.6; for(int i=0;i<70;i++){ gPix=.0015; float d=mapW(ro+rd*w); if(d<.0015){ if(w<t){ vec3 q=ro+rd*w; float v=veinW(q),k=soft(q+KD*.05,KD); c=c*(.86-.35*v)+(vec3(.016,.017,.020)+vec3(.13,.12,.115)*v)*(.2+.8*k)*uLit*KEYK; } break; } w+=max(d*.85,.003); if(w>t) break; }
  return c;
}
`;
const KIT_MAIN = `
#ifndef UPV
#define UPV vec3(0,1,0)
#endif
void main(){ vec2 px=gl_FragCoord.xy+uSub; vec2 uv=(px-.5*uRes)/uRes.y; vec3 f=normalize(uTa-uRo),r=normalize(cross(f,UPV)),u=cross(r,f);
  float h=6.2831*h2(gl_FragCoord.xy); mat2 R=rot(h); vec2 l=R*uLens; vec3 dir=uv.x*r+uv.y*u+f/(2.*tan(uFov*.5)); vec3 fp=uRo+dir*(uFocus/dot(dir,f)); vec3 ro=uRo+(l.x*r+l.y*u); vec3 c=shade(ro,normalize(fp-ro)); o=vec4(min(c,vec3(12.)),1); }
`;
const FIN = `#version 300 es
precision highp float; uniform sampler2D uA; uniform float uN; uniform vec2 uRes; out vec4 o; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){ vec3 c=texelFetch(uA,ivec2(gl_FragCoord.xy),0).rgb/uN; vec3 g=vec3(0); float w=0.; for(int i=0;i<40;i++){ float a=float(i)*2.4+6.28*h(gl_FragCoord.xy),r=sqrt(float(i)+h(gl_FragCoord.yx))*uRes.y*.0095; vec3 s=texture(uA,(gl_FragCoord.xy+vec2(cos(a),sin(a))*r)/uRes).rgb/uN; float k=exp(-float(i)*.05); float q=dot(s,vec3(.3,.59,.11)); g+=s*max(q-.32,0.)/max(q,.01)*k; w+=k; } c+=g/w*.22;
  c*=2.1; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); vec2 q=gl_FragCoord.xy/uRes-.5; c*=1.-.55*dot(q,q); o=vec4(c+(h(gl_FragCoord.xy)-.5)/120.,1); }`;

const cv = document.createElement('canvas'), gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }), oc = document.createElement('canvas'), g = oc.getContext('2d'), tc = document.createElement('canvas'), tg = tc.getContext('2d');
gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear'); const ANI = gl.getExtension('EXT_texture_filter_anisotropic');
function mk(fs) { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, '#version 300 es\nin vec2 a; void main(){ gl_Position=vec4(a,0,1); }'], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) { const l = gl.getShaderInfoLog(h), n = +(/0:(\d+)/.exec(l)?.[1] || 1); throw new Error(l + '\n' + s.split('\n')[n - 1]); } gl.attachShader(p, h); } gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n); } return { p, u }; }
let F, tex, fb, pic, sdf, sw = 0, sh = 0, painted = '';
const wrap = (a, b) => { for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, a); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, b); };
function setup(w, h) {
  if (!F) { F = mk(FIN); const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); tex = gl.createTexture(); fb = gl.createFramebuffer(); pic = gl.createTexture(); sdf = gl.createTexture(); }
  if (sw === w && sh === h) return; cv.width = oc.width = sw = w; cv.height = oc.height = sh = h; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null); wrap(gl.LINEAR, gl.LINEAR);
}
const mono = (px, w) => `${w} ${px}px "JetBrains Mono"`;
// Letters rise from behind a line, one after another, then stay.
function rise(s, x, y, px, w, col, t, at, off = 1e9, q = g, step = .035) { q.font = mono(px, w); const cw = q.measureText('0').width; q.save(); q.beginPath(); q.rect(x - 20, y - px * 1.05, cw * s.length + 40, px * 1.32); q.clip(); q.fillStyle = col; [...s].forEach((c, i) => { const k = out(seg(t, at + i * step, at + i * step + .6)), e = Math.pow(seg(t, off + i * .02, off + i * .02 + .3), 3); if (k > 0 && e < 1) q.fillText(c, x + i * cw, y + px * 1.3 * (1 - k) - px * 1.35 * e); }); q.restore(); return cw * s.length; }
// Keys are drawn as buttons, as in the footer of the app.
function keycap(s, x, y, px, t, at, off = 1e9, press = 1e9) { g.font = mono(px, 700); const w = Math.max(g.measureText(s).width + px * .8, px * 1.6), k = out(seg(t, at, at + .6)), e = Math.pow(seg(t, off, off + .3), 3), d = Math.sin(Math.PI * seg(t, press, press + .22)); if (k <= 0 || e >= 1) return w; g.save(); g.globalAlpha = k * (1 - e); g.translate(0, px * .35 * (1 - k) + d * px * .10); g.beginPath(); g.roundRect(x, y - px * 1.13, w, px * 1.6, px * .32); g.fillStyle = d > .02 ? '#3a1118' : '#17171a'; g.fill(); g.lineWidth = 3; g.strokeStyle = d > .02 ? '#e8324c' : '#4a4a50'; g.stroke(); g.fillStyle = '#f2f2f2'; g.textAlign = 'center'; g.fillText(s, x + w / 2, y); g.restore(); return w; }
window.FILM = []; // [name, seconds] in order
const pick = t => { if (window.SOLO) return [window.SOLO, t]; let a = 0; for (const [n, l] of FILM) { if (t < a + l - 1e-6) return [n, t - a]; a += l; } const [n, l] = FILM[FILM.length - 1]; return [n, l]; };
// A large frame is drawn in strips and waited for, or macOS stops the graphics card halfway and every later frame is empty.
const strips = (w, h) => { const n = h > 720 ? 6 : 1, px = new Float32Array(4); if (n > 1) gl.enable(gl.SCISSOR_TEST); for (let i = 0; i < n; i++) { const a = Math.round(h * i / n); gl.scissor(0, a, w, Math.round(h * (i + 1) / n) - a); gl.drawArrays(gl.TRIANGLES, 0, 3); if (n > 1) gl.readPixels(0, a, 1, 1, gl.RGBA, gl.FLOAT, px); } gl.disable(gl.SCISSOR_TEST); };
// A shot's rich(t) asks for more samples where its blur is large.
window.render = (T, w, h, N = 40) => {
  const [name, t] = pick(T), S = SHOTS[name]; N = Math.round(N * (S.rich?.(t) || 1)); setup(w, h); S.prog ||= mk(GLSL_COMMON + KIT_A + S.glsl + (S.core || KIT_B) + KIT_MAIN); const u = S.prog.u;
  if (S.paint && (painted !== name || !S.still)) { [tc.width, tc.height] = S.size; tg.textBaseline = 'alphabetic'; S.paint(tg, t); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, pic); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, tc); gl.generateMipmap(gl.TEXTURE_2D); wrap(gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR); if (ANI) gl.texParameterf(gl.TEXTURE_2D, ANI.TEXTURE_MAX_ANISOTROPY_EXT, 8); }
  if (S.sdf && painted !== name) { const d = S.sdf(); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, sdf); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R32F, d.w, d.h, 0, gl.RED, gl.FLOAT, d.data); wrap(gl.LINEAR, gl.LINEAR); }
  painted = name; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, null);
  gl.useProgram(S.prog.p); gl.uniform1i(u.uTex, 1); gl.uniform1i(u.uSdf, 2); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0); gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform2f(u.uRes, w, h);
  for (let i = 0; i < N; i++) { const s = S.state(Math.max(0, t + (i / N - .5) / 120)); gl.uniform1f(u.uFov, s.fov || .5); gl.uniform3fv(u.uRo, s.cam); gl.uniform3fv(u.uTa, s.ta); gl.uniform1f(u.uLit, s.lit); const pr = new Float32Array(32); s.P.forEach((x, k) => pr[k] = x || 0); gl.uniform1fv(u.P, pr); if (u.Q && s.Q) { const qr = new Float32Array(32); s.Q.forEach((x, k) => qr[k] = x || 0); gl.uniform1fv(u.Q, qr); } if (u.J && s.J) gl.uniform3fv(u.J, s.J); const j = (i * 7) % N, a = j * 2.39996, r = (s.lens || .042) * Math.sqrt((j + .5) / N); gl.uniform2f(u.uLens, Math.cos(a) * r, Math.sin(a) * r); gl.uniform2f(u.uSub, ((i * .7549) % 1) - .5, ((i * .5698) % 1) - .5); gl.uniform1f(u.uFocus, s.focus); strips(w, h); }
  if (gl.isContextLost() || gl.getError()) throw new Error(`The graphics card gave up at ${T} s`);
  gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindTexture(gl.TEXTURE_2D, tex); gl.useProgram(F.p); gl.uniform1i(F.u.uA, 0); gl.uniform1f(F.u.uN, N); gl.uniform2f(F.u.uRes, w, h); gl.drawArrays(gl.TRIANGLES, 0, 3); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.textAlign = 'left'; g.drawImage(cv, 0, 0);
  g.save(); g.scale(h / 1080, h / 1080); if (S.words) S.words(t); g.restore(); return oc;
};
// Light comes up at the start of a shot and goes down at its end.
const lamp = (t, len, a = .7, b = .35) => sm(seg(t, 0, a)) * (1 - sm(seg(t, len - b, len)));
