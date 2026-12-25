// THE NAME. Muỗi stands on its own name. weigh.js and the pictures of the README change this shot into theirs. Each bite sends a ring through the picture that turns the blood into the colour of the next theme.
// Q 0 how full the letters are, 1 colour before the ring, 2 colour after it, 3 how far the ring has come, 4 how bright it still is.
{
  const LEN = 7, EM = 1.62, CELL = EM * .6, X0 = -2 * CELL, Y0 = -.62, MSZ = .54, BX = X0 + .80 * CELL, BY = Y0 + .74 * EM, FILL = [.35, 1.35], BITES = [[1.75, 1, 'amber'], [2.70, 2, 'swamp'], [3.65, 3, 'vein'], [4.60, 0, 'blood']]; let S; const L = () => S ||= letters(['Muỗi'], 4);
  SHOT('end', {
    len: LEN, core: INK_CORE, sdf: () => L(),
    state(t) {
      const n = BITES.findLastIndex(b => t >= b[0]), b = BITES[n], a = b ? t - b[0] : 0, nod = BITES.reduce((s, x) => s + Math.sin(Math.PI * seg(t, x[0] - .22, x[0] + .06)), 0), Q = [sm(seg(t, ...FILL)), n > 0 ? BITES[n - 1][1] : 0, b ? b[1] : 0, b ? a * 7.5 : 0, b ? Math.exp(-3.2 * a) : 0];
      const drink = sm(seg(t, .2, .4)) * (1 - sm(seg(t, 1.3, 1.5))), done = sm(seg(t, 4.9, 5.3)), P = [.95 - .62 * Q[0], 9, 0, .16 * nod + .30 * done, 0, 0, t, 0, lerp(1, .12, drink) * (1 - .9 * Math.sin(Math.PI * seg(t, 5.6, 5.8))), 1 + .08 * done, .4 * done, .1 * done, .2 * nod + .3 * drink, -1, 0, .08 * nod, .05 * nod]; P[24] = -1;
      return { cam: [0, .32, 7.55 - .12 * sm(t / LEN)], ta: [0, .16, 0], fov: .5, lens: .024, focus: 7.25, lit: 1 - sm(seg(t, LEN - .3, LEN)), P, Q };
    },
    words() {},
    get glsl() { return MANY + `
#define HAS_WORLD
#define HAS_DARK
#define HAS_BELLY
#define HAS_HUE
#define BT vec3(${BX.toFixed(3)},${BY.toFixed(3)},0.)
vec2 face(vec3 p){ return vec2(0); } vec3 screen(vec3 p){ return vec3(0); }
` + L().glsl + `
const float EM=${EM}, X0=${X0.toFixed(4)}, Y0=${Y0}, TH=.17;
vec3 tone4(float i){ return i<.5?vec3(1.,.020,.056):i<1.5?vec3(1.,.40,.030):i<2.5?vec3(.30,.80,.085):vec3(.16,.42,1.15); }
vec3 now(vec3 p){ return mix(tone4(Q[2]),tone4(Q[1]),smoothstep(-.10,.10,length(p-BT)-Q[3])); }
vec3 hue(vec3 c,vec3 p){ return now(p)*c.r*(1.+1.6*Q[4]*exp(-pow((length(p-BT)-Q[3])/.22,2.))); }
void bug(){ MS=${MSZ}; MX=1.; MO=vec3(${(BX - .62 * MSZ + .0).toFixed(4)},${(BY - .02).toFixed(4)},${(-.325 * MSZ).toFixed(4)}); }
bool bellyAt(vec3 p){ return p.y>${(BY + .1).toFixed(3)}&&toyBelly(p)*MS<.02; }
float flat2(vec3 p){ vec2 q=vec2(p.x-X0,p.y-Y0)/EM,e=vec2(.0075,-.0075); return (word(q+e.xx,0.)+word(q+e.xy,0.)+word(q+e.yx,0.)+word(q+e.yy,0.))*.25*EM; }
float solid(vec3 p,float d,float th,float r){ vec2 w=vec2(d+r,abs(p.z)-th+r); return min(max(w.x,w.y),0.)+length(max(w,0.))-r; }
float top(vec3 p){ float K=Q[0]; return mix(Y0-.10,Y0+1.12*EM,K)+.05*sin(p.x*4.+P[6]*6.)*sin(3.14*K); }
vec2 map(vec3 p){ vec2 d=vec2(p.y-Y0+.012,20.); if(Q[0]<1.) d=U(d,vec2(max(solid(p,flat2(p)+.012,TH-.02,.02),top(p)-p.y-.03)*.9,22.)); bug(); vec2 b=toy(p); return U(d,vec2(b.x*MS,b.y)); }
float mapB(vec3 p){ float d=1e3; if(Q[0]>0.) d=smax(solid(p,flat2(p),TH,.075),(p.y-top(p))*.8,.03)*.85; bug(); return min(d,toyBelly(p)*MS); }
float mapW(vec3 p){ bug(); return toyWing(p)*MS; } float veinW(vec3 p){ return toyVein(p); }
#define INKC vec3(1.12,1.08,1.00)
float line(float f,float w); void lod(float freq,float t,float ndv);
void liq(vec3 p,vec3 n,inout vec3 c){}
vec3 ripple(vec3 p,float r,float n,float w){ float b=Q[4]*exp(-pow((r-Q[3])/.34,2.)); return mix(INKC*(.05+.17*exp(-.55*r)),now(p)*.9,sat(b*1.6))*(1.+1.2*b)*line(r*n-b*.6,min(1.,w+.35*b)); }
vec3 dark(vec3 ro,vec3 rd){ float s=(-3.2-ro.z)/rd.z; vec3 p=ro+rd*s; p.z=0.; float r=length(p.xy-BT.xy*1.42)*.72; return ripple(p,r,3.6,.06+.16*exp(-.5*r))*.55*exp(-.10*r)+vec3(.006,.0055,.006); }
vec3 world(vec3 p,vec3 n,float m,float w,float k,float a,float rim,float t,float ndv){ if(m==22.){ float d=flat2(p); lod(13.,t,ndv); return INKC*max(smoothstep(-.045,-.030,d)*.75,line((p.y-Y0)*13.,.12+.25*w)*.5)*(n.z>.5?1.:.35); } lod(7.,t,ndv); return ripple(p,length(p-BT),7.,w*.36+.03); }
`; }
  });
}
