// THE MUỖI LOOK. The world is a white-line engraving on black. Every line of the block and the dark behind it is a ring around one point: the bite.
// Lines are fixed to the surface they draw, so nothing crawls when it moves. Light only makes a line thicker. Blood is the one thing with colour and volume.
{
  // A shot may replace: BT the bite, pv the pose of a mosquito, pick which mosquito owns a point, bellyAt, world for its own materials from 20 up, dark for what no ray hits.
  const INK_CORE = window.INK_CORE = `
#ifndef HAS_PV
#define pv(i) P[i]
#endif
#ifndef HAS_PICK
void pick(vec3 p){}
#endif
#ifndef HAS_TURN
void turn(vec3 p,inout vec3 n,inout vec3 rd){}
#endif
#ifndef HAS_HUE
vec3 hue(vec3 c,vec3 p){ return c; }
#endif
#ifndef HAS_BELLY
bool bellyAt(vec3 p){ return P[2]<.5; }
#endif
float tone(vec3 p,vec3 n,float m,vec3 rd,float t,inout float r){return 0.;} float sky(vec3 rd,vec2 uv,inout float r){return 0.;}
const vec3 KD=normalize(vec3(-.55,.80,.42));
#ifndef BT
#define BT vec3(.62,0.,.325)
#endif
float every(vec3 p){ NOC=1.; float d=min(map(p).x,mapB(p)); NOC=0.; return d; }
float soft(vec3 p,vec3 l){ float s=1.,t=.03+.06*jit; for(int i=0;i<24;i++){ float d=every(p+l*t); s=min(s,6.*d/t); t+=clamp(d*.8,.04,.4)*(.75+.5*jit); if(s<.01||t>5.) break; } s=sat(s); return s*s*(3.-2.*s); }
float wide(vec3 p,vec3 n){ float a=0.,w=1.,z=0.; for(int i=0;i<5;i++){ float h=.04+(.10+.06*jit)*float(i); a+=w*sat(every(p+n*h)/h); z+=w; w*=.8; } return a/z; }
// Lines closer than a few pixels turn into their average tone, or they shimmer when they move.
float LF=1.; void lod(float freq,float t,float ndv){ LF=smoothstep(2.4,4.6,1./(freq*t*2.*tan(uFov*.5)/uRes.y/max(ndv,.12))); }
float line(float f,float w){ return mix(sat(w),smoothstep(w+.05,w-.05,abs(fract(f)-.5)*2.),LF)*smoothstep(.02,.10,w); }
// The lines of the hand are counted along each bone, so they always wrap round a finger. xyz is the bone's direction, w the distance along it.
void bones(vec3 q,vec3 a[4],int n,float r,inout float best,inout vec4 o){ float base=0.; const float W=.24; for(int i=0;i<n;i++){ vec3 v=a[i+1]-a[i]; float L=length(v); vec3 u=v/L; float t=dot(q-a[i],u),d=length(q-a[i]-u*clamp(t,0.,L))-r;
  if(d<best){ best=d; float s=t; vec3 ax=u; if(t>L&&i<n-1){ float x=t-L,y=max(0.,-dot(q-a[i+1],normalize(a[i+2]-a[i+1]))),k=x/(x+y+1e-4); s=L+W*k; ax=normalize(mix(u,normalize(a[i+2]-a[i+1]),k)); } if(t<0.&&i>0){ float x=max(0.,dot(q-a[i],normalize(a[i]-a[i-1]))),y=-t,k=y/(x+y+1e-4); s=-W*k; ax=normalize(mix(u,normalize(a[i]-a[i-1]),k)); } o=vec4(ax,base+s); } base+=L+W; } }
vec4 handLines(vec3 q){ vec4 o=vec4(1,0,0,q.x+3.); float b=min(metaSD(q),min(box(q-vec3(.18,.70,-.15),vec3(.48,.62,.42),.32),min(ell(q-vec3(.36,.22,-.02),vec3(.34,.25,.34)),ell(q-vec3(.50,.62,.16),vec3(.25,.42,.28)))))+.012; vec3 a[4]; float r; for(int i=0;i<4;i++){ finger(i,a[0],a[1],a[2],a[3],r); if(dot(q-a[0],a[1]-a[0])>0.) bones(q,a,3,r,b,o); } a[0]=T0; a[1]=T1; a[2]=T2; a[3]=T2; bones(q,a,2,.170,b,o); return o; }
vec3 env(vec3 r){ vec3 W=normalize(vec3(-.50,.62,.60)),X=normalize(cross(vec3(0,1,0),W)),Y=cross(W,X); float w=dot(r,W); vec2 q=vec2(dot(r,X),dot(r,Y))/max(w,.01); float pane=smoothstep(.46,.40,abs(q.x))*smoothstep(.62,.56,abs(q.y))*step(0.,w); float strip=smoothstep(.93,.985,dot(r,normalize(vec3(.85,.15,-.35)))); return vec3(3.4,3.2,3.1)*pane+vec3(1.5,1.4,1.4)*strip+vec3(.02); }
const vec3 INK=vec3(1.12,1.08,1.00), RED=vec3(1.00,.020,.055);
// The rings of the block stay dim. Blood that is drunk stains the inner ones, and the stain fades outwards.
float sip(float r){ return P[26]*exp(-pow((r-P[20])/.11,2.)); }
float bend(float r){ return P[22]*exp(-pow((r-P[21])/.34,2.)); }
vec3 rings(vec3 p,float n,float w){ float r=length(p-BT),s=smoothstep(.12,-.10,r-P[24]),g=sip(r),b=bend(r); return mix(INK*(.05+.17*exp(-.75*r)+.30*g+.34*abs(b)),RED*.85,s*s)*line(r*n-.25-b*1.6,min(1.,w*(1.+.9*s+.7*g+.5*abs(b)))); }
vec3 shade(vec3 ro,vec3 rd){ jit=h2(gl_FragCoord.xy+uSub*71.); gPix=.001;
  float t=1.,m=0.; bool hit=false; for(int i=0;i<150;i++){ vec2 d=map(ro+rd*t); if(d.x<.0010*t){hit=true;m=d.y;break;} t+=d.x*.9; if(t>14.) break; } if(!hit) t=14.;
  float tb=1.; bool hb=false; for(int i=0;i<120;i++){ float d=mapB(ro+rd*tb); if(d<.0012){hb=true;break;} tb+=max(d*.8,.002); if(tb>t) break; }
  vec3 c;
  if(hb&&tb<t+.01){ vec3 p=ro+rd*tb,n=nrmB(p); float ndv=sat(dot(n,-rd)),s=.03; for(int i=0;i<10;i++){ float d=mapB(p+rd*s); if(d>0.) break; s+=max(-d*1.2,.02); }
    float k=soft(p+n*.02,KD),a=wide(p,n); vec3 al=mix(vec3(.20,.002,.010),vec3(.80,.016,.045),exp(-s*1.2)); al=hue(al,p); pick(p); if(bellyAt(p)) al*=1.-.72*bandAt(p);
    vec3 tn=n,tr=rd; turn(p,tn,tr); c=al*(1.55*sat((dot(tn,KD)+.4)/1.4)*(.25+.75*k)+.26*a)+hue(vec3(.40,.005,.02),p)*pow(1.-ndv,3.)*a; c+=env(reflect(tr,tn))*(.06+.70*pow(1.-ndv,4.))*(.3+.7*k); liq(p,n,c); t=tb; }
  else if(hit){ vec3 p=ro+rd*t,n=nrm(p,.0018); float k=soft(p+n*.02,KD),a=wide(p,n),ndv=sat(dot(n,-rd)),df=sat(dot(n,KD)); pick(p); vec3 L=CL(p),H=HL(L); float w=df*k*1.05+.16*a+.10*a*n.y,rim=smoothstep(.34,.22,ndv); LF=1.;
    c=vec3(.006);
    #ifdef HAS_WORLD
    if(m==23.) return screen(p);
    if(m>=20.) c=world(p,n,m,w,k,a,rim,t,ndv); else
    #endif
    if(m==1.){ lod(13.5/.38,t,ndv); vec3 u=normalize(H-HC-vec3(0,-.06,0)); c=INK*max(line(acos(clamp(dot(u,normalize(vec3(0,-.27,1.))),-1.,1.))*13.5,w*1.08),rim); }
    else if(m==2.){ vec3 q=eyeAt(H); q.x*=sign(H.x); vec2 u=(q.xy-vec2(pv(10)*.034,pv(11)*.045))/(pv(9)*1.42); c=INK*max(max(smoothstep(.040,.035,length(u-vec2(-.020,.034))),smoothstep(.016,.012,length(u-vec2(.026,-.040))))*smoothstep(.35,.7,pv(8)),rim*.9); }
    else if(m==3.){ float v=L.z<-.50?length(L-vec3(sign(L.x)*.44,1.34,-.50))*2.4+.32:L.y*2.7; float b=smoothstep(.60,.64,fract(v))*smoothstep(.98,.94,fract(v))*step(.10,L.y)*step(.30,abs(L.x)); c=INK*max(b*(.35+.65*sat(w*1.5)),smoothstep(.60,.42,ndv)*.85); }
    else if(m==4.){ c=INK*(.30+.70*sat(w*1.4)); if(pv(13)>=0.) c=mix(c,RED*1.1,smoothstep(.11,.07,length(H-beakAt(pv(13))))); float dr=step(.02,hang())*smoothstep(.030,.022,H.y-ST.y); if(dr>0.) c=mix(c,vec3(.80,.016,.045)*(1.55*sat((dot(n,KD)+.4)/1.4)*(.25+.75*k)+.26*a)+env(reflect(rd,n))*(.06+.70*pow(1.-ndv,4.)),dr); }
    else if(m==9.){ lod(17.,t,ndv); float x=abs(L.x),ly=min(abs(x-.045),abs(x-.150-.05*sin(L.z*7.+1.))); float y=smoothstep(.022,.014,ly)*step(.96,L.y)*smoothstep(-.34,-.30,L.z)*smoothstep(.20,.15,L.z); y=max(y,smoothstep(.055,.047,length(vec2(L.y-.90,L.z+.04)))*step(.15,x)); c=INK*max(max(y*(.4+.6*sat(w*1.5)),line((L.z*.9-L.y*.45)*19.,w*.22)),rim*.8); }
    else if(m==14.&&H.y<.335&&H.z<.62) c=vec3(.004); else if(m==14.) c=INK*(.35+.65*sat(w*1.4));
    else if(m==19.) c=INK*(.30+.62*sat(w));
    else if(m==7.){ lod(21.,t,ndv); vec3 q=fq(fl(p)),qn=normalize(fq(fl(p+n*.01))-q); vec4 b=handLines(q); w=max(w*.92,.20*smoothstep(.12,.40,a)); float cap=smoothstep(.80,.93,abs(dot(qn,b.xyz))); vec3 nl=nailQ(q); float gr=nl.z>0.?smoothstep(.020,.030,nailR(nl)):1.; c=INK*.92*max(mix(line(b.w*21.,w),w*.55*smoothstep(.30,.60,a),cap),rim*.85)*gr; }
    else if(m==8.||m==15.){ vec3 q=fl(p)+vec3(0,P[18],0)-vec3(.30,.76,-.15); float h=dot(q,normalize(AX)); float s=m==15.?0.:smoothstep(.02,-.02,abs(fract(h*1.55+.1)-.5)-.16); vec3 r=q-normalize(AX)*h; lod(24.,t,ndv); c=INK*max(m==15.?line(atan(r.z,r.x)*9.,w*.55):line(h*24.,mix(w*.16,w*.95,s)),rim*.6); c=mix(c,INK*.05,smoothstep(-.35,-.70,dot(n,normalize(AX)))); }
    else if(m==10.){ lod(13.,t,ndv); float x=0.,y=0.; if(p.z>.48&&P[7]<.35){ vec2 u=face(p); u.y=.5+u.y*.5; x=texture(uTex,u).r; y=sat(textureLod(uTex,u,5.5).r*5.); } c=rings(p,13.,w*.40+.03)*(1.-y)+INK*.30*x; c=max(c,INK*rim*.14); }
    else c=INK*.05*k*exp(-.5*length(p.xz-BT.xz));
    if(m==7.||m==8.||m==15.||m==19.) c*=1.-P[27]; } // the hand leaves the light as it lifts, so its lines do not strobe
  #if defined(HAS_DARK)
  else c=dark(ro,rd);
  #elif defined(PLAIN)
  else c=vec3(.006);
  #else
  else { float s=(-3.2-ro.z)/rd.z; vec3 p=ro+rd*s; float r=length(p-BT-vec3(0,0,-3.2)); float b=bend(r*.62); c=INK*(.030+.10*abs(b))*line(r*2.6-b*.8,.06+.16*exp(-.5*r)+.12*abs(b))*exp(-.16*r)+vec3(.006,.0055,.006); }
  #endif
  float w=1.; for(int i=0;i<120;i++){ float d=mapW(ro+rd*w); if(d<.0015){ if(w<t){ vec3 q=ro+rd*w; float v=veinW(q),k=soft(q+KD*.08,KD); c=mix(c,INK*.16,.30)+INK*v*(.45+.50*k); } break; } w+=max(d*.9,.003); if(w>t) break; }
  return max(c,0.)*.39*uLit;
}
`;
  const S = SHOTS.swat, cut = (s, a, b) => { if (!s.includes(a)) throw new Error('ink: missing ' + a); return s.replace(a, b); };
  let G = cut(S.glsl, 'U(room(p),vec2(slab(p),10.))', 'U(vec2(p.y+.836,5.),vec2(slab(p),10.))'); G = cut(G, 'void mat(vec3 p,vec3 n,float m', 'void mat_(vec3 p,vec3 n,float m');
  const sub = (a, b) => { G = cut(G, a, b); };
  sub('vec3 q=p-vec3(.10,.008,.02);', 'vec3 q=p-mix(vec3(.10,.008,.02),vec3(.62,.008,.30),P[25]);'); // the pool is drawn back to the bite
  sub('*(.4+.6*g);', '*(.4+.6*g)*(1.-.98*P[25]);');
  sub('float s=P[17]; if(s<1.)', 'd+=.20*P[25]*P[25]; float s=P[17]; if(s<1.)');
  sub('sp=.18+1.25*pow', 'sp=.52+.95*pow'); // no column is so slow that the pour tears
  sub('float ax=abs(p.x-.10)', 'float ax=abs(p.x-.62)'); sub('ax*.36)', 'ax*.33)'); sub('reach=.60+2.1*', 'reach=.30+2.9*');
  sub('float d=splat(p); if(P[7]>0.)', 'float d=splat(p); if(P[23]>0.) d=smin(d,ell(p-vec3(.62,.075*P[23],.30),vec3(.135,.120,.130)*P[23]),.03); if(P[7]>0.)');
  // SHOTS 1 AND 2, nine seconds. P 0 to 18 as in toySwat.js, then 20 sip radius, 26 sip strength, 21 bend radius, 22 bend strength, 23 last drop, 24 stain, 25 pool drawn in.
  const LEN = 9, HIT = 3.9, TYPE = 7.35, STEP = .045, GULP = [.40, 1.45], UP = .60, LINE = 'a small launcher that bites';
  const spring = (x, f = 13, d = 5.5) => x <= 0 ? 0 : 1 - Math.exp(-d * x) * Math.cos(f * x), bump = (t, a, b) => Math.sin(Math.PI * seg(t, a, b));
  SHOT('ink', {
    ...S, len: LEN, core: INK_CORE, glsl: G,
    state(t) {
      const gulp = GULP.reduce((s, a) => s + sm(seg(t, a + UP - .06, a + UP + .62)) / GULP.length, 0), joy = clamp(GULP.reduce((s, a) => s + sm(seg(t, a + .30, a + .52)) - sm(seg(t, a + 1.0, a + 1.22)), 0)), live = GULP.find(a => t >= a && t < a + UP), last = GULP.findLast(a => t >= a + UP);
      const alarm = spring(t - 2.75, 9, 7), look = sm(seg(t, 2.85, 3.30)), hover = sm(seg(t, 2.6, 3.4)), wind = sm(seg(t, 3.42, 3.76)), hit = Math.pow(seg(t, HIT - .13, HIT), 2), lift = sm(seg(t, 4.35, 5.25)), a = t - HIT;
      const y = t < HIT ? lerp(lerp(3.6, 1.80, hover) + .38 * wind, -.02, hit) : lerp(-.02, 4.2, lift), pull = sm(seg(t, 4.75, 5.75)), pour = seg(t, 6.15, 7.55), R = last === undefined ? 0 : (t - last - UP) * 1.5;
      const P = [.12 + .88 * gulp, y, a >= 0 ? 1 : 0, .34 * look, 0, out(seg(t, HIT, HIT + .45)) * (1 - .97 * pull), t, pour, lerp(lerp(1, .12, joy), 1, alarm > 0 ? 1 : 0), 1 + .12 * alarm, .9 * look, look, .3 * joy + alarm, live === undefined ? -1 : sm(seg(t, live, live + UP) * .5 + .25) * 1.21 - .105, t > HIT - .13 ? clamp(y / 1.62 - 1, -.88, 0) : 0, .22 * alarm, .13 * alarm, a, a < 0 ? 0 : .10 * Math.exp(-7 * a) * Math.cos(17 * a) + .025 * (1 - lift), 0];
      P[20] = R; P[26] = last === undefined ? 0 : Math.exp(-1.5 * R); P[21] = Math.max(0, a) * 3.0; P[22] = a < 0 ? 0 : Math.exp(-1.5 * a) * seg(a, 0, .05); P[23] = spring(t - 5.45, 12, 6) * (1 - sm(seg(t, 6.2, 6.6))); P[24] = (.10 + .55 * gulp) * (1 - .75 * pull) * (1 - sm(seg(t, 6.2, 6.6))) - .12 * seg(t, 5.7, 6.6); P[25] = pull; P[27] = .88 * sm(seg(t, 4.18, 4.52));
      return { cam: [-.30, .74, 5.30 + .22 * sm(t / LEN * .8 + .1)], ta: [-.02, .57, 0], fov: .5, lens: .035, focus: 4.95, lit: 1, P };
    },
    paint(q, t) {
      q.fillStyle = '#000'; q.fillRect(0, 0, 2048, 840); q.strokeStyle = q.fillStyle = '#fff'; q.lineWidth = 17; q.lineCap = 'round'; q.beginPath(); q.arc(196, 200, 46, 0, 7); q.moveTo(230, 234); q.lineTo(272, 276); q.stroke(); q.font = mono(150, 700); q.fillText('Search', 330, 262);
      const px = 104, cw = px * .6, x0 = 1024 - LINE.length * cw / 2, end = TYPE + LINE.length * STEP; q.font = mono(px, 700); [...LINE].forEach((c, i) => { const k = out(seg(t, TYPE + i * STEP, TYPE + i * STEP + .4)); q.save(); q.beginPath(); q.rect(0, 545, 2048, 160); q.clip(); if (k > 0) q.fillText(c, x0 + i * cw, 666 + (1 - k) * 140); q.restore(); });
      const c = sm(seg(t, TYPE - .2, TYPE)); if (c > 0) q.fillRect(x0 + lerp(0, LINE.length * cw, seg(t, TYPE, end)) + 8, 632 - 62 * c, 9, 124 * c);
    }
  });
  const M = SHOTS.model; SHOT('inkmodel', { ...M, core: '#define PLAIN\nvec2 face(vec3 p){ return vec2(0); }\nvoid liq(vec3 p,vec3 n,inout vec3 c){}\n' + INK_CORE });
}
