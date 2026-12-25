// SWAT with toys. Muỗi drinks from a dull search box through its straw, notices the shadow, and gets bonked.
// The blood runs over the box, two eyes open in it, and the box is now Muỗi.
// P: 0 belly, 1 fist height, 2 hit, 3 head pitch, 4 head bob, 5 splat, 6 time, 7 coat, 8 eye open, 9 eye size, 10 look x, 11 look y,
//    12 brows, 13 gulp in the straw, 14 squash, 15 wing, 16 antenna, 17 time after the hit, 18 fist squash, 19 dome, 20 dome eye open, 21 dome look x, 22 dome look y
{
  const LEN = 11, HIT = 4.9, LINE = 'a small launcher that bites', TYPE = 8.5, GULP = [.45, 1.2, 1.95, 2.7];
  const spring = (x, f = 13, d = 5.5) => x <= 0 ? 0 : 1 - Math.exp(-d * x) * Math.cos(f * x), bump = (t, a, b) => Math.sin(Math.PI * seg(t, a, b)), blink = (t, a) => 1 - .92 * bump(t, a, a + .2);
  SHOT('swat', {
    len: LEN, size: [2048, 840],
    state(t) {
      const gulp = GULP.reduce((s, a) => s + spring(t - a - .34) / 4, 0), joy = GULP.reduce((s, a) => s + bump(t, a + .22, a + .62), 0), live = GULP.find(a => t >= a && t < a + .38);
      const alarm = spring(t - 3.62, 15, 7), look = sm(seg(t, 3.8, 4.25)), hover = sm(seg(t, 3.3, 4.35)), wind = sm(seg(t, 4.4, 4.74)), hit = Math.pow(seg(t, HIT - .13, HIT), 2), lift = sm(seg(t, 5.55, 6.6));
      const y = t < HIT ? lerp(lerp(3.6, 1.80, hover) + .38 * wind, -.02, hit) : lerp(-.02, 4.2, lift), a = t - HIT, squash = a < 0 ? 0 : .10 * Math.exp(-7 * a) * Math.cos(17 * a) + .025 * (1 - lift);
      const pull = sm(seg(t, 0, LEN) * .8 + .1), bob = joy * .045, up = spring(t - 7.35, 11, 5), typed = seg(t, TYPE, TYPE + LINE.length * .055);
      return { cam: [-.15, .98, 6.15 + .35 * pull], ta: [.06, .50, 0], fov: .5, lens: .085, focus: 5.75 + .35 * pull, lit: 1 - sm(seg(t, LEN - .35, LEN)),
        P: [.22 + .78 * gulp, y, a >= 0 ? 1 : 0, -.035 * joy + .34 * look, -bob, out(seg(t, HIT, HIT + .45)), t, seg(t, 5.9, 7.7),
          lerp(lerp(1, .12, clamp(joy)), 1, alarm > 0 ? 1 : 0), 1 + .12 * alarm, .9 * look, 1.0 * look, clamp(joy) * .3 + 1.0 * alarm, live === undefined ? -1 : seg(t, live, live + .38), t > HIT - .13 ? clamp(y / 1.62 - 1, -.88, 0) : -.05 * joy + .07 * bump(t, 3.62, 3.95), .05 * Math.sin(t * 2) + .22 * alarm, .035 * Math.sin(t * 2.6) + .05 * joy * Math.sin(t * 22) + .13 * alarm, a, squash,
          up, t < 7.75 ? .05 : blink(t, 8.05) * blink(t, 10.1) * out(seg(t, 7.75, 7.95)), lerp(0, lerp(-1, 1, typed), seg(t, 8.25, 8.45)) * (1 - sm(seg(t, 10.05, 10.2))), -seg(t, 8.25, 8.45) * (1 - sm(seg(t, 10.05, 10.2)))] };
    },
    paint(q, t) {
      q.fillStyle = '#000'; q.fillRect(0, 0, 2048, 840); q.strokeStyle = q.fillStyle = '#fff'; q.lineWidth = 17; q.lineCap = 'round'; q.beginPath(); q.arc(196, 200, 46, 0, 7); q.moveTo(230, 234); q.lineTo(272, 276); q.stroke(); q.font = mono(150, 700); q.fillText('Search', 330, 262);
      const px = 104, cw = px * .6, x0 = 1024 - LINE.length * cw / 2; q.font = mono(px, 700); [...LINE].forEach((c, i) => { const k = out(seg(t, TYPE + i * .055, TYPE + i * .055 + .4)); q.save(); q.beginPath(); q.rect(0, 420 + 125, 2048, 160); q.clip(); q.fillStyle = '#fff'; if (k > 0) q.fillText(c, x0 + i * cw, 420 + 246 + (1 - k) * 140); q.restore(); });
      const c = sm(seg(t, TYPE - .25, TYPE)); if (c > 0) q.fillRect(x0 + lerp(0, LINE.length * cw, seg(t, TYPE, TYPE + LINE.length * .055)) + 8, 420 + 212 - 62 * c, 9, 124 * c);
    },
    core: TOY_CORE,
    glsl: TOY + `
#define HAS_LIQ
#define HAS_MAT
float slab(vec3 p){ return box(p-vec3(0,-.42,-.50),vec3(2.05,.42,1.12),.24); }
const vec3 DM=vec3(.12,-.03,.12);
vec3 domeEye(vec3 p){ vec3 q=p-DM-vec3(0,.30*P[19],.395); return vec3(abs(q.x)-.185,q.yz); }
vec2 map(vec3 p){ vec2 d=U(room(p),vec2(slab(p),10.)); if(P[2]<.5) d=U(d,toy(p)); if(P[1]<4.1) d=U(d,fist(p)); if(P[19]>.3) d=U(d,vec2(ell(domeEye(p),vec3(.082,max(.115*P[20],.018),.045)),18.)); return d; }
float mapW(vec3 p){ return P[2]<.5?toyWing(p):1e3; } float veinW(vec3 p){ return toyVein(p); }
// The coat runs from the top of the box down its face. Each column has its own speed, and its lower edge is thick.
float coat(vec3 p){ float K=P[7],b=slab(p); if(K<=0.) return 1e3; if(b>.35) return b-.10;
  float ax=abs(p.x-.10),st=sat(K*2.1-ax*.36),sp=.18+1.25*pow(vn(vec2(p.x*2.7+4.,3.)),1.3)+.30*vn(vec2(p.x*6.,9.)); float yf=.12-2.3*pow(st,1.5)*sp-1.3*smoothstep(.62,1.,K)*st;
  float th=.030+.050*exp(-pow((p.y-yf-.08)/.09,2.)); float reach=.60+2.1*smoothstep(0.,.8,K);
  float d=smax(b-th,(yf-p.y)*.30,.10); return smax(d,(ax-reach)*.6,.08)*.8; }
float splat(vec3 p){ float g=P[5],d=1e3; vec3 q=p-vec3(.10,.008,.02); for(int i=0;i<8;i++){ float f=float(i),a=f*2.4,r=(.12+.55*h1(f+2.))*g; vec3 e=vec3(.32-.13*h1(f+9.),.055,.22-.08*h1(f+5.))*(.4+.6*g); d=smin(d,ell(q-vec3(cos(a)*r*1.5,0,sin(a)*r*.55),e),.14); }
  float s=P[17]; if(s<1.) for(int i=0;i<11;i++){ float f=float(i),a=mix(-.1,3.25,h1(f+31.)),v=1.5+2.1*h1(f+17.); vec3 c=vec3(.1+cos(a)*v*s,.10+(.9+2.2*h1(f+3.))*s-4.9*s*s,(.3+.9*h1(f+7.))*s*1.3); d=smin(d,sph(p-c,.035+.05*h1(f+5.)),.04); } return d; }
float mapB(vec3 p){ if(P[2]<.5) return toyBelly(p); float d=splat(p); if(P[7]>0.) d=smin(d,coat(p),.06); if(P[19]>0.) d=smin(d,ell(p-DM,vec3(.50,.02+.56*P[19],.42)),.20); return d; }
vec2 face(vec3 p){ return vec2((p.x+2.05)/4.1,(p.y+.84)/.84); }
void liq(vec3 p,vec3 n,inout vec3 c){ if(p.z>.48&&P[7]>0.){ vec2 u=face(p); float a=texture(uTex,vec2(u.x,u.y*.5)).r*step(abs(u.y-.5),.5); c=mix(c,vec3(1.25,1.2,1.15),a); } }
void mat(vec3 p,vec3 n,float m,inout vec3 al,inout float g,inout vec3 em){ if(m==10.){ al=vec3(.60,.595,.58); g=.03; if(p.z>.48){ vec2 u=face(p); al=mix(al,vec3(.26,.26,.265),texture(uTex,vec2(u.x,.5+u.y*.5)).r); } }
  if(m==18.){ al=vec3(.012,.011,.016); g=.05; vec3 q=p-DM-vec3(0,.30*P[19],.395); q.x-=.185*sign(q.x); vec2 u=q.xy-vec2(P[21]*.022,P[22]*.030); em=vec3(.95)*max(smoothstep(.033,.027,length(u-vec2(-.024,.042))),smoothstep(.015,.010,length(u-vec2(.028,-.040))))*smoothstep(.35,.7,P[20]); } }
`
  });
}
