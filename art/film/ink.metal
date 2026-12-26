// The Muỗi look: a white-line engraving on black. Lines are fixed to the surface they draw, so nothing crawls when it moves.
// Light only makes a line thicker. Blood is the one thing with colour and volume.
//
// The film puts "#define WORLD n" in front of this file:
//   WORLD 0  the block that shows a row of the app, and the fist. With PHOTO a picture lands on the mosquito instead
//   WORLD 1  the fist on the block, and the mosquito on the fist
//   WORLD 2  the name, whose letters fill with blood
//   WORLD 3  the mosquito alone on the floor, or with COLUMNS on the fullest of seven columns
//
// P and Q are the pose, one row of numbers for each moment. pose.blood works them out and says what each one means.
#ifndef PHOTO
#define PHOTO 0
#endif
#ifndef COLUMNS
#define COLUMNS 0
#endif
#define sat(x) clamp(x,0.,1.)
#define KD normalize(float3(-.55,.80,.42))
constant float3 HB=float3(.30,1.27,.24); // where the hand was bitten
constant float EM=1.62, X0=-1.944, Y0=-.62, TH=.17; // the letters of the name, and the floor
// BT is where the beak touches. MS and MO are the size and the place of the mosquito, FS the size of the fist.
#if WORLD==0
constant float3 BT=float3(.62,0.,.325); constant float MS=1.;
#elif WORLD==1
constant float3 BT=HB, MO=float3(-.072,1.27,.045); constant float MS=.60;
#elif WORLD==2
constant float3 BT=float3(-1.166,.579,0.), MO=float3(-1.5012,.5588,-.1755); constant float MS=.54, FS=.80;
#elif COLUMNS
constant float3 BT=float3(1.86,.92,0.), MO=float3(1.4756,.9,-.2015); constant float MS=.62;
#else
constant float3 BT=float3(0.,-.62,0.), MO=float3(-.62,-.64,-.325); constant float MS=1.;
#endif
// The feet stand closer together on a letter, because its top is narrow.
#if WORLD<2
constant float3 FOOT[4]={float3(.53,.085,.28),float3(.60,.028,.42),float3(.59,.085,-.36),float3(.69,.028,-.28)};
#else
constant float3 FOOT[4]={float3(.53,.085,.18),float3(.60,.028,.32),float3(.57,.085,-.29),float3(.65,.028,-.21)};
#endif
constant float YAW=-1.02, CS=1.10, HY=.40, HS=.90;
constant float3 CP=float3(-.12,0.,-.55), NK=float3(0,.68,.22);
constant float3 HC=float3(0,.05,.28), SR=float3(0,-.112,.655), SM=float3(0,-.424,.818), ST=float3(0,-.760,.93);
constant float3 AX=float3(.90,.36,-.24), T0=float3(.60,.70,.18), T1=float3(.40,1.10,.52), T2=float3(.05,.86,.68);
constant float3 INK=float3(1.12,1.08,1.00), RED=float3(1.00,.020,.055);
constant uint ROW=64;
constexpr sampler smooth_s(filter::linear,mip_filter::linear,address::clamp_to_edge);

struct Ink {
float P[32],Q[16]; float2 uRes,uSub,frag; float uFov,uLit,gPix,jit,NOC=0.,LF=1.;
#if WORLD<2
// The film has drawn the front of the block under this shader, 2048 units across and 840 high. The top half is written on the block, the rest is for PHOTO.
device const uchar4 *under; uint stride;
float3 texel(int2 p){ p=clamp(p,int2(0),int2(int(uRes.x)-1,int(uRes.x*840./2048.)-1)); return bm_to_lin(float3(under[p.y*stride+p.x].zyx)/255.); }
float3 front(float2 u){ float2 q=float2(u.x,(1.-u.y)*840./2048.)*uRes.x-.5; int2 a=int2(floor(q)); float2 f=q-float2(a); return mix(mix(texel(a),texel(a+int2(1,0)),f.x),mix(texel(a+int2(0,1)),texel(a+int2(1,1)),f.x),f.y); }
// How much is written near a point. The rings give way to it. The 49 places move with every sample, so that no grid shows round the letters.
float writing(float2 u){ float2 move=fract(float2(bm_ign(frag),bm_ign(frag.yx+17.))+uSub)-.5; float v=0.,z=0.; for(int i=-3;i<=3;i++) for(int j=-3;j<=3;j++){ float2 d=(float2(i,j)+move)/3.5; float w=max(0.,1.-abs(d.x))*max(0.,1.-abs(d.y)); d=u+d*float2(64./2048.,64./840.); v+=w*texel(int2(floor(float2(d.x,(1.-d.y)*840./2048.)*uRes.x))).x; z+=w; } return sat(v/z*5.); }
#elif WORLD==2
texture2d<float> letters;
float word(float2 p){ float2 u=float2(40.+p.x*160.,200.-p.y*160.),v=clamp(u,1.,float2(463.,259.)); return letters.sample(smooth_s,v/float2(464.,260.),level(0)).r+length(u-v)/160.; }
#endif
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
float h2(float2 p){ return fract(sin(dot(p,float2(127.1,311.7)))*43758.5453); }

float2x2 rot(float a){ float c=cos(a),s=sin(a); return float2x2(c,-s,s,c); }
float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
float sph(float3 p,float r){ return length(p)-r; }
float ell(float3 p,float3 r){ float k0=length(p/r),k1=length(p/(r*r)); return k0*(k0-1.)/max(k1,1e-4); }
float box(float3 p,float3 b,float r){ float3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
float cap(float3 p,float3 a,float3 b,float r){ float3 pa=p-a,ba=b-a; float h=sat(dot(pa,ba)/dot(ba,ba)); return length(pa-ba*h)-r; }
float cone(float3 p,float3 a,float3 b,float r1,float r2){ float3 pa=p-a,ba=b-a; float h=sat(dot(pa,ba)/dot(ba,ba)); return length(pa-ba*h)-mix(r1,r2,h); }
float2 U(float2 a,float2 b){ return a.x<b.x?a:b; }
float3 nrm(float3 p,float e){ float2 k=float2(1,-1); return normalize(k.xyy*map(p+k.xyy*e).x+k.yyx*map(p+k.yyx*e).x+k.yxy*map(p+k.yxy*e).x+k.xxx*map(p+k.xxx*e).x); }
float3 nrmB(float3 p){ float2 k=float2(1,-1)*.0015; return normalize(k.xyy*mapB(p+k.xyy)+k.yyx*mapB(p+k.yyx)+k.yxy*mapB(p+k.yxy)+k.xxx*mapB(p+k.xxx)); }
float smax(float a,float b,float k){ return -smin(-a,-b,k); }
float3 CL(float3 p){
#if WORLD==0
  p-=CP+float3(P[28],P[29],0.); p.y-=.8; p.xy=rot(P[30])*p.xy; p.y+=.8;
#elif WORLD==1
  p=(p-MO-float3(P[28],P[29],0.))/MS-CP;
#else
  p=(p-MO)/MS-CP;
#endif
  p.xz=rot(YAW)*p.xz; p/=CS; float s=1.+P[14]; p.y/=s; p.xz*=mix(1.,sqrt(s),.8); return p; }
float3 HL(float3 p){ p-=NK+float3(0,P[4],0); p.xz=rot(HY+Q[11])*p.xz; p.yz=rot(-P[3])*p.yz; return p/HS; }
float3 beakAt(float k){ return mix(mix(ST,SM,k),mix(SM,SR,k),k); }
float hang(){ return smoothstep(.08,.26,P[3]); }
float3 eyeAt(float3 h){ return float3(abs(h.x),h.yz)-float3(.178,.030+P[11]*.02,.588); }
float eyeSD(float3 q){ float sx=.118*P[9]*(1.+.25*(1.-P[8])),sy=max(.156*P[9]*P[8],.020); q.xz=rot(-.40)*q.xz; return ell(q,float3(sx,sy,.050)); }
float seg2(float3 p,float3 a,float3 b,float3 c,float r0,float r1,float r2){ return smin(cone(p,a,b,r0,r1),cone(p,b,c,r1,r2),.02); }
float3 bz(float3 a,float3 b,float3 c,float k){ return mix(mix(a,b,k),mix(b,c,k),k); }
float2 curve(float3 p,float3 a,float3 b,float3 c){ float k=0.,m=1e3; for(int i=0;i<7;i++){ float u=float(i)/6.; float3 q=p-bz(a,b,c,u); float d=dot(q,q); if(d<m){ m=d; k=u; } } float3 A=a-2.*b+c,B=b-a; for(int i=0;i<3;i++){ float3 q=a+2.*B*k+A*k*k-p,d1=2.*B+2.*A*k; k=sat(k-dot(q,d1)/max(dot(d1,d1)+dot(q,2.*A),.05)); } return float2(length(p-bz(a,b,c,k)),k); }
float2 toy(float3 w){ float3 p=CL(w); float b=length(p-float3(0,.85,-.35))-1.75; if(b>.3) return float2(b*CS,1.);
  float3 h=HL(p),s=float3(abs(p.x),p.yz),e=float3(abs(h.x),h.yz);
  float hd=ell(h-HC,float3(.415,.365,.350)); hd=smin(hd,cone(h,float3(0,-.095,.56),SR,.060,.020),.06); float2 d=float2(hd*HS,1.);
  d=U(d,float2(eyeSD(eyeAt(h))*HS,2.));
  float bw=.017*smoothstep(.35,.75,P[12]); if(bw>.002){ float3 br=e-float3(.175,.262+P[12]*.035,.520); br.xy=rot(.06-.42*P[12])*br.xy; d=U(d,float2((cap(br,float3(-.045,0,0),float3(.045,0,-.02),bw))*HS,14.)); }
  float sw=P[16]; float2 av=curve(e,float3(.09,.34,.44),float3(.16+sw*.2,.64,.62),float3(.30+sw,.60-.2*abs(sw),.96)); d=U(d,float2((av.x-(.0125-.0065*av.y))*HS,14.));
  float2 bk=curve(h,ST,SM,SR); float st=bk.x-mix(.0070+.0165*bk.y,.0055+.0100*bk.y,Q[9]); if(hang()>.02){ float R=.032*hang(); float3 c=h-ST+float3(0,R*.7,0); st=smin(st,min(sph(c,R),cone(c,float3(0),float3(0,R*2.1,0),R*.86,R*.2)),.010); } if(P[13]>.16&&P[13]<1.) st=smin(st,ell(h-beakAt(P[13]),float3(.040,.054,.040)*mix(1.,.8,Q[9])*smoothstep(.16,.34,P[13])*smoothstep(1.02,.80,P[13])),.03); d=U(d,float2(st*HS,4.));
  float3 t=p-float3(0,.93,-.07); t.yz=rot(.36)*t.yz; float th=ell(t,float3(.235,.280,.290)); th=smin(th,cone(p,float3(0,.86,.08),NK+float3(0,0,.05),.14,.10),.10); d=U(d,float2(th,9.));
  
  float l=seg2(s,float3(.13,.76,.06),float3(.42,1.20,.08),FOOT[0],.036,.030,.022); l=min(l,cap(s,FOOT[0],FOOT[1],.026));
  l=min(l,min(seg2(s,float3(.15,.75,-.08),float3(.50,1.28,-.22),FOOT[2],.036,.030,.022),cap(s,FOOT[2],FOOT[3],.026)));
  float2 hv=curve(s,float3(.44,1.34,-.50),float3(.58,.52,-.98),float3(.60,1.14,-1.50)); l=min(l,smin(cone(s,float3(.13,.76,-.20),float3(.44,1.34,-.50),.036,.030),hv.x-(.030-.009*hv.y),.02));
  d=U(d,float2(l,3.));
  return float2(d.x*CS*.90*min(1.,1.+P[14]),d.y); }
float3 belR(){ float f=P[0]; return float3(.095+.35*f,.095+.34*f,.50+.03*f); }
float3 bq(float3 w){ float3 q=CL(w)-float3(0,.84,-.22); q.yz=rot(-.34-.04*P[0])*q.yz; q.z+=belR().z; return q; }
float bandAt(float3 w){ float z=bq(w).z/belR().z; return smoothstep(.215,.175,abs(fract(z*1.5+.40)-.5)); }
float toyBelly(float3 w){ float3 q=bq(w),r=belR(); float z=q.z/r.z; float d=smin(ell(q,r),cone(q,float3(0,0,-r.z*.80),float3(0,0,-r.z+.022),.060,.045),.10); return (d+.004*smoothstep(.07,.0,abs(abs(fract(z*1.5+.40)-.5)-.195)))*CS*.90; }
float3 wl(float3 w){ float3 p=CL(w); p=float3(abs(p.x),p.yz)-float3(.06,1.12,-.14); p.xy=rot(-.36-P[15])*p.xy; p.yz=rot(-.80)*p.yz; p.xz=rot(.50)*p.xz; return p; }
float wingW(float y){ float v=(y-.50)/.54; return .160*sqrt(max(0.,1.-v*v))*(1.+.45*v); }
float toyWing(float3 w){ float b=length(CL(w)-float3(0,1.4,-.6))-1.5; if(b>.3) return b*CS; float3 q=wl(w); float y=clamp(q.y,-.03,1.03),wd=wingW(y),sl=(wingW(y+.008)-wingW(y-.008))/.016; float2 e=float2((abs(q.x)-wd)/sqrt(1.+sl*sl),abs(q.y-.50)-.54); float d=length(max(float2(max(e.x,e.y)+.010,abs(q.z+.10*q.x*q.x)),0.))-.010; return d*.60*CS; }
float toyVein(float3 w){ float3 q=wl(w); float y=clamp(q.y,-.03,1.03),wd=wingW(y),sl=(wingW(y+.008)-wingW(y-.008))/.016,v=smoothstep(-.018,-.010,max((abs(q.x)-wd)/sqrt(1.+sl*sl),abs(q.y-.50)-.54)); for(int i=0;i<3;i++){ float k=float(i)-1.; v=max(v,smoothstep(.009,.004,abs(q.x-wd*k*.48))*smoothstep(.96-.14*abs(k),.45,q.y)*.85); } return v; }
#if WORLD==1
float3 fl(float3 p){ return p-float3(Q[1],Q[2],0.)-float3(.06,P[1],-.28); }
#elif WORLD==2
float3 fl(float3 p){ return (p-float3(-1.56,Q[5],.12))/FS-float3(.06,P[1],-.28); }
#else
float3 fl(float3 p){ return p-float3(.06,P[1],-.28); }
#endif
float3 fq(float3 p){ float s=P[18]; float3 q=p+float3(0,s,0); q.xz/=1.+1.3*s*exp(-max(p.y,0.)/.22); q.xy=rot(.14)*q.xy; return q; }
float3 nailQ(float3 q){ float3 X=normalize(T2-T1),N=normalize(float3(-.08,.26,.95)-X*dot(float3(-.08,.26,.95),X)),Y=cross(N,X),n=q-T2-X*.022; return float3(dot(n,X),dot(n,Y),dot(n,N)); }
float nailR(float3 n){ float c=mix(.066,.036,smoothstep(-.05,.05,n.x)); float2 e=max(abs(n.xy)-float2(.105,.070)+c,0.); return length(e)-c; }
float thumbSD(float3 q){ float d=smin(cone(q,T0,T1,.20,.168),cone(q,T1,T2,.168,.145),.03); float3 X=normalize(T2-T1); d=smin(d,sph(q-T1-float3(.01,.03,.02),.165),.04); float x=dot(q-T1,X); return d+.009*exp(-pow((x-.055)/.016,2.)); }
void finger(int i,thread float3 &K,thread float3 &J,thread float3 &T,thread float3 &E,thread float &r){ float y=i==0?.170:i==1?.490:i==2?.835:1.165,k=i==0?-.34:i==1?-.44:i==2?-.50:-.44,l=i==0?.30:i==1?.41:i==2?.44:.38; r=i==0?.145:i==1?.180:i==2?.190:.182; K=float3(k,y,i==2?-.425:i==0?-.36:-.40); J=float3(k+.05,y,.35); T=float3(k+.05+l,y,.375); E=float3(k+.13+l,y,.20); }
float metaSD(float3 q){ float d=1e3; float3 K,J,T,E; float r; for(int i=0;i<4;i++){ finger(i,K,J,T,E,r); d=smin(d,cone(q,K,float3(.25,.70+(K.y-.70)*.75,-.36),r*1.05,r*.95),.05); } return d; }
float2 fist(float3 w){ float3 p=fl(w); float b=length(p-float3(1.5,1.4,-.5))-(WORLD==0?3.4:7.); if(b>.4) return float2(b,7.); float3 A=normalize(AX),q=fq(p);
  float d=box(q-float3(.18,.70,-.15),float3(.48,.62,.42),.32); 
  d=smin(d,ell(q-float3(.36,.22,-.02),float3(.34,.25,.34)),.12); 
  d=smin(d,ell(q-float3(.50,.62,.16),float3(.25,.42,.28)),.10); 
  float pad=ell(q-float3(.50,.62,.16),float3(.33,.50,.34)); d+=.009*exp(-pow(pad/.022,2.))*smoothstep(.05,.2,q.z)*smoothstep(.62,.40,q.x);
  d=smin(d,metaSD(q),.08);
  for(int i=0;i<4;i++){ float3 K,J,T,E; float r; finger(i,K,J,T,E,r); float k=K.x; float g=smin(cone(q,K,J,r*1.07,r),cone(q,J,T,r,r*.92),.03); g=smin(g,cone(q,T,E,r*.92,r*.82),.03); g+=.009*exp(-pow((q.x-T.x+.01)/.018,2.))*step(.30,q.z)+.006*exp(-pow((q.z-J.z+.06)/.020,2.))*step(q.x,k); d=smin(d,g,.035); }
  float th=thumbSD(q); float3 n=nailQ(q); float nr=nailR(n); if(n.z>0.) th+=.012*exp(-pow((nr-.006)/.012,2.)); d=smin(d,th,.030);
  float3 u=p+float3(0,P[18],0)-float3(.30,.76,-.15); float h=dot(u,A); float3 r=u-A*h; float R=length(r); d=smin(d,max(R-.36-.02*h,abs(h-.55)-.50),.18); d=smax(d,-p.y-P[1],.05); float2 o=float2(d*.90,7.);
  if(n.z>0.) o=U(o,float2(max(thumbSD(q)-.003,nr+.006)*.90,19.));
  float cuff=length(max(float2(abs(R-.44)-.09,abs(h-1.04)-.17),0.))-.085; cuff+=.010*sin(atan2(r.z,r.x)*34.)*smoothstep(.0,.03,.23-abs(h-1.04)); float arm=max(R-.50-.03*h,-(h-1.16))-.04; o=U(o,float2(cuff*.8,15.)); return U(o,float2(arm*.9,8.)); }
float slab(float3 p){ return box(p-float3(0,-.42+P[31],-.50),float3(2.05,.42,1.12),.24); }
#if WORLD==2
float edge(float3 p){ float2 q=float2(p.x-X0,p.y-Y0)/EM,e=float2(.0075,-.0075); return (word(q+e.xx)+word(q+e.xy)+word(q+e.yx)+word(q+e.yy))*.25*EM; }
float letter(float3 p,float d,float th,float r){ float2 w=float2(d+r,abs(p.z)-th+r); return min(max(w.x,w.y),0.)+length(max(w,0.))-r; }
float level_(float3 p){ return mix(Y0-.10,Y0+1.12*EM,Q[0])+.05*sin(p.x*4.+P[6]*6.)*sin(3.14*Q[0]); }
#endif
#if PHOTO
float3 photoAt(float3 p){ float3 q=p-float3(-.02,P[1]+1.02,-.12); q.xy=rot(-.035)*q.xy; return q; }
#endif
#if COLUMNS
float column(float3 p,float x,float h){ return box(p-float3(x,Y0+h*.5,0.),float3(.27,h*.5,.27),.05); }
#endif
// Everything that is not blood: how far away it is, and what it is made of.
float2 map(float3 p){
#if WORLD==0
  float2 d=U(float2(p.y+.836,5.),float2(slab(p),10.)); if(P[2]<.5) d=U(d,toy(p));
#if PHOTO
  if(P[1]<4.1) d=U(d,float2(box(photoAt(p),float3(1.56,1.0,.05),.05),21.));
#else
  if(P[1]<4.1) d=U(d,fist(p));
#endif
  return d;
#else
  float2 b=toy(p); b.x*=MS;
#if WORLD==1
  return U(U(U(float2(p.y+.836,5.),float2(slab(p),10.)),b),fist(p));
#else
  float2 d=U(float2(p.y-Y0+.012,20.),b);
#endif
#if WORLD==2
  if(Q[0]<1.) d=U(d,float2(max(letter(p,edge(p)+.012,TH-.02,.02),level_(p)-p.y-.03)*.9,22.));
  if(Q[5]<3.){ float2 f=fist(p); d=U(d,float2(f.x*FS,f.y)); }
  return d;
#elif COLUMNS
  return U(d,float2(min(min(column(p,-.38,.20),column(p,.32,.34)),min(column(p,1.02,.52),min(column(p,2.70,.28),column(p,3.40,.16)))),24.));
#elif WORLD==3
  return d;
#endif
#endif
}
float mapW(float3 p){ return WORLD==0&&P[2]>.5?1e3:toyWing(p)*MS; }

float splat(float3 p){ float g=P[5],d=1e3; float3 q=p-mix(float3(.10,.008,.02),float3(.62,.008,.30),P[25]); for(int i=0;i<8;i++){ float f=float(i),a=f*2.4,r=(.12+.55*h1(f+2.))*g; float3 e=float3(.32-.13*h1(f+9.),.055,.22-.08*h1(f+5.))*(.4+.6*g)*(1.-.98*P[25]); d=smin(d,ell(q-float3(cos(a)*r*1.5,0,sin(a)*r*.55),e),.14); }
  d+=.20*P[25]*P[25]; float s=P[17]; if(s<1.) for(int i=0;i<11;i++){ float f=float(i),a=mix(-.1,3.25,h1(f+31.)),v=1.5+2.1*h1(f+17.); float3 c=float3(.1+cos(a)*v*s,.10+(.9+2.2*h1(f+3.))*s-4.9*s*s,(.3+.9*h1(f+7.))*s*1.3); d=smin(d,sph(p-c,.035+.05*h1(f+5.)),.04); } return d; }
float mapB(float3 p){
#if WORLD==0
  if(P[2]<.5) return toyBelly(p); float d=splat(p); if(P[23]>0.) d=smin(d,ell(p-float3(.62,.075*P[23],.30),float3(.135,.120,.130)*P[23]),.03); return d;
#elif WORLD==2
  float d=toyBelly(p)*MS; if(Q[0]>0.) d=min(d,smax(letter(p,edge(p),TH,.075),(p.y-level_(p))*.8,.03)*.85); return d;
#elif COLUMNS
  return min(toyBelly(p)*MS,box(p-float3(1.86,.15,0.),float3(.40,.77,.30),.09));
#else
  return toyBelly(p)*MS;
#endif
}
bool ownBelly(float3 p){
#if WORLD==0
  return P[2]<.5;
#elif WORLD==1
  return true;
#else
  return toyBelly(p)*MS<.02&&p.y>BT.y+(WORLD==2?.1:-9.);
#endif
}
float2 face(float3 p){ return float2((p.x+2.05)/4.1,(p.y+.84-P[31])/.84); }
float every(float3 p){ NOC=1.; float d=min(map(p).x,mapB(p)); NOC=0.; return d; }
float soft(float3 p,float3 l){ float s=1.,t=.03+.06*jit; for(int i=0;i<24;i++){ float d=every(p+l*t); s=min(s,6.*d/t); t+=clamp(d*.8,.04,.4)*(.75+.5*jit); if(s<.01||t>5.) break; } s=sat(s); return s*s*(3.-2.*s); }
float wide(float3 p,float3 n){ float a=0.,w=1.,z=0.; for(int i=0;i<5;i++){ float h=.04+(.10+.06*jit)*float(i); a+=w*sat(every(p+n*h)/h); z+=w; w*=.8; } return a/z; }
void lod(float freq,float t,float ndv){ LF=smoothstep(2.4,4.6,1./(freq*t*2.*tan(uFov*.5)/uRes.y/max(ndv,.12))); }
float line(float f,float w){ return mix(sat(w),smoothstep(w+.05,w-.05,abs(fract(f)-.5)*2.),LF)*smoothstep(.02,.10,w); }
void bones(float3 q,thread float3 *a,int n,float r,thread float &best,thread float4 &o){ float base=0.; const float W=.24; for(int i=0;i<n;i++){ float3 v=a[i+1]-a[i]; float L=length(v); float3 u=v/L; float t=dot(q-a[i],u),d=length(q-a[i]-u*clamp(t,0.,L))-r;
  if(d<best){ best=d; float s=t; float3 ax=u; if(t>L&&i<n-1){ float x=t-L,y=max(0.,-dot(q-a[i+1],normalize(a[i+2]-a[i+1]))),k=x/(x+y+1e-4); s=L+W*k; ax=normalize(mix(u,normalize(a[i+2]-a[i+1]),k)); } if(t<0.&&i>0){ float x=max(0.,dot(q-a[i],normalize(a[i]-a[i-1]))),y=-t,k=y/(x+y+1e-4); s=-W*k; ax=normalize(mix(u,normalize(a[i]-a[i-1]),k)); } o=float4(ax,base+s); } base+=L+W; } }
float4 handLines(float3 q){ float4 o=float4(1,0,0,q.x+3.); float b=min(metaSD(q),min(box(q-float3(.18,.70,-.15),float3(.48,.62,.42),.32),min(ell(q-float3(.36,.22,-.02),float3(.34,.25,.34)),ell(q-float3(.50,.62,.16),float3(.25,.42,.28)))))+.012; float3 a[4]; float r; for(int i=0;i<4;i++){ finger(i,a[0],a[1],a[2],a[3],r); if(dot(q-a[0],a[1]-a[0])>0.) bones(q,a,3,r,b,o); } a[0]=T0; a[1]=T1; a[2]=T2; a[3]=T2; bones(q,a,2,.170,b,o); return o; }
float3 env(float3 r){ float3 W=normalize(float3(-.50,.62,.60)),X=normalize(cross(float3(0,1,0),W)),Y=cross(W,X); float w=dot(r,W); float2 q=float2(dot(r,X),dot(r,Y))/max(w,.01); float pane=smoothstep(.46,.40,abs(q.x))*smoothstep(.62,.56,abs(q.y))*step(0.,w); float strip=smoothstep(.93,.985,dot(r,normalize(float3(.85,.15,-.35)))); return float3(3.4,3.2,3.1)*pane+float3(1.5,1.4,1.4)*strip+float3(.02); }
float sip(float r){ return P[26]*exp(-pow((r-P[20])/.11,2.)); }
float bend(float r){ return P[22]*exp(-pow((r-P[21])/.34,2.)); }
#if WORLD<2
float3 rings(float3 p,float n,float w){ float r=length(p-BT),s=smoothstep(.12,-.10,length(p-float3(.62,0.,.325))-P[24]),g=sip(r),b=bend(r); return mix(INK*(.05+.17*exp(-.75*r)+.30*g+.34*abs(b)),RED*.85,s*s)*line(r*n-.25-b*1.6,min(1.,w*(1.+.9*s+.7*g+.5*abs(b)))); }
#else
float3 rings(float r,float n,float w){ float b=Q[4]*exp(-pow((r-Q[3])/.34,2.)); return mix(INK*(.05+.17*exp(-.55*r)),float3(1.,.020,.056)*.9,sat(b*1.6))*(1.+1.2*b)*line(r*n-b*.6,min(1.,w+.35*b)); }
#endif
// White lines in circles round the beak, for the head and the lid.
float3 skin(float3 H,float w,float rim,float t,float ndv){ lod(13.5/.38,t,ndv); float3 u=normalize(H-HC-float3(0,-.06,0)); return INK*max(line(acos(clamp(dot(u,normalize(float3(0,-.27,1.))),-1.,1.))*13.5,w*1.08),rim); }
// Wet blood: v is how much it faces the light.
float3 wet(float3 n,float3 rd,float ndv,float v,float a){ return float3(.80,.016,.045)*(1.55*sat((dot(n,KD)+.4)/1.4)*v+.26*a)+env(reflect(rd,n))*(.06+.70*pow(1.-ndv,4.)); }
float3 shade(float3 ro,float3 rd){ jit=fract(bm_ign(frag)+uSub.x+.5); gPix=.001;
  float t=1.,m=0.; bool hit=false; for(int i=0;i<150;i++){ float2 d=map(ro+rd*t); if(d.x<.0010*t){hit=true;m=d.y;break;} t+=d.x*.9; if(t>14.) break; } if(!hit) t=14.;
  float tb=1.; bool hb=false; for(int i=0;i<120;i++){ float d=mapB(ro+rd*tb); if(d<.0012){hb=true;break;} tb+=max(d*.8,.002); if(tb>t) break; }
  float3 c;
  if(hb&&tb<t+.01){ float3 p=ro+rd*tb,n=nrmB(p); float ndv=sat(dot(n,-rd)),s=.03; for(int i=0;i<10;i++){ float d=mapB(p+rd*s); if(d>0.) break; s+=max(-d*1.2,.02); }
    float k=soft(p+n*.02,KD),a=wide(p,n); float3 al=mix(float3(.20,.002,.010),float3(.80,.016,.045),exp(-s*1.2)); if(ownBelly(p)) al*=1.-.72*bandAt(p);
    c=al*(1.55*sat((dot(n,KD)+.4)/1.4)*(.25+.75*k)+.26*a)+float3(.40,.005,.02)*pow(1.-ndv,3.)*a;
#if WORLD>=2
    c=float3(1.,.020,.056)*c.r*(1.+1.6*Q[4]*exp(-pow((length(p-BT)-Q[3])/.22,2.)));
#endif
    c+=env(reflect(rd,n))*(.06+.70*pow(1.-ndv,4.))*(.3+.7*k);    t=tb; }
  else if(hit){ float3 p=ro+rd*t,n=nrm(p,.0018); float k=soft(p+n*.02,KD),a=wide(p,n),ndv=sat(dot(n,-rd)),df=sat(dot(n,KD)); float3 L=CL(p),H=HL(L); float w=df*k*1.05+.16*a+.10*a*n.y,rim=smoothstep(.34,.22,ndv); LF=1.;
    c=float3(.006);
    if(m==1.){ c=skin(H,w,rim,t,ndv); c=mix(c,INK*(.62+.36*sat(w*1.3)),smoothstep(.056,.046,length(H-SR))); }
    else if(m==2.){ float3 q=eyeAt(H); q.x*=sign(H.x); float2 u=(q.xy-float2(P[10]*.034,P[11]*.045))/(P[9]*1.42); c=INK*max(max(smoothstep(.040,.035,length(u-float2(-.020,.034))),smoothstep(.016,.012,length(u-float2(.026,-.040))))*smoothstep(.35,.7,P[8]),rim*.9); if(Q[8]>0.){ float e=q.y-.156*P[9]*(1.-.86*Q[8])+q.x*.08; c=mix(c,skin(H,w,rim,t,ndv),smoothstep(-.002,.004,e)); c*=1.-smoothstep(.010,.005,abs(e)); }
      if(Q[10]>.5){ float v=q.y+.055-q.x*q.x*5.0; c=max(INK*(.50+.45*sat(w*1.2)),INK*rim*.8)*(1.-.97*smoothstep(.0215,.0150,abs(v))*smoothstep(.118,.104,abs(q.x))); } }
    else if(m==3.){ float v=L.z<-.50?length(L-float3(sign(L.x)*.44,1.34,-.50))*2.4+.32:L.y*2.7; float b=smoothstep(.60,.64,fract(v))*smoothstep(.98,.94,fract(v))*step(.10,L.y)*step(.30,abs(L.x)); c=INK*max(b*(.35+.65*sat(w*1.5)),smoothstep(.60,.42,ndv)*.85); }
    else if(m==4.){ c=INK*(.30+.70*sat(w*1.4))*(1.-.9*Q[9]*smoothstep(.16,.06,abs(n.x-.22))*step(.03,length(H-SR))); if(P[13]>.16&&P[13]<1.) c=mix(c,wet(n,rd,ndv,1.,a),smoothstep(.085,.060,length(H-beakAt(P[13])))*smoothstep(1.,.90,P[13])); float dr=step(.02,hang())*smoothstep(.030,.022,H.y-ST.y); if(dr>0.) c=mix(c,wet(n,rd,ndv,.25+.75*k,a),dr); }
    else if(m==9.){ lod(17.,t,ndv); float x=abs(L.x),ly=min(abs(x-.045),abs(x-.150-.05*sin(L.z*7.+1.))); float y=smoothstep(.022,.014,ly)*step(.96,L.y)*smoothstep(-.34,-.30,L.z)*smoothstep(.20,.15,L.z); y=max(y,smoothstep(.055,.047,length(float2(L.y-.90,L.z+.04)))*step(.15,x)); c=INK*max(max(y*(.4+.6*sat(w*1.5)),line((L.z*.9-L.y*.45)*19.,w*.22)),rim*.8); }
    else if(m==14.&&H.y<.335&&H.z<.62) c=float3(.004); else if(m==14.) c=INK*(.35+.65*sat(w*1.4));
    else if(m==19.) c=INK*(.30+.62*sat(w));
    else if(m==7.){ lod(21.,t,ndv); float3 q=fq(fl(p)),qn=normalize(fq(fl(p+n*.01))-q); float4 b=handLines(q); w=max(w*.92,.20*smoothstep(.12,.40,a)); float cap=smoothstep(.80,.93,abs(dot(qn,b.xyz))); float3 nl=nailQ(q); float gr=nl.z>0.?smoothstep(.020,.030,nailR(nl)):1.; float hs=Q[7]>0.?smoothstep(.05,-.05,length(fl(p)+float3(.06,P[1],-.28)-HB)-Q[7]):0.; c=mix(INK,RED*1.25,hs)*.92*max(mix(line(b.w*21.,mix(w,max(w,.42),hs)),w*.55*smoothstep(.30,.60,a),cap),rim*.85)*gr; }
    else if(m==8.||m==15.){ float3 q=fl(p)+float3(0,P[18],0)-float3(.30,.76,-.15); float h=dot(q,normalize(AX)); float s=m==15.?0.:smoothstep(.02,-.02,abs(fract(h*1.55+.1)-.5)-.16); float3 r=q-normalize(AX)*h; lod(24.,t,ndv); c=INK*max(m==15.?line(atan2(r.z,r.x)*9.,w*.55):line(h*24.,mix(w*.16,w*.95,s)),rim*.6); c=mix(c,INK*.05,smoothstep(-.35,-.70,dot(n,normalize(AX)))); }
#if WORLD<2
    else if(m==10.){ lod(13.,t,ndv); float x=0.,y=0.; if(p.z>.48){ float2 u=face(p); float left=step(u.x,Q[6]); u.y=.5+u.y*.5; float s=smoothstep(.48,.60,p.z); y=writing(u)*s; x=front(u).x*smoothstep(.485,.52,p.z); c=mix(INK*.95,RED*1.3,left)*x; } else c=float3(0.);
      c+=rings(p-float3(0,P[31],0),13.,w*.40+.03)*(1.-y); c=max(c,INK*rim*.14)*mix(.30,1.,smoothstep(.05,.95,a)); }
#if PHOTO
    // The pasted picture: its own light makes the lines thick, and it is a sunset, so it is red.
    else if(m==21.){ float3 q=photoAt(p); float2 u=q.xy/float2(1.47,.91); if(n.z<.6) c=INK*(.10+.5*sat(w)); else if(max(abs(u.x),abs(u.y))>1.) c=INK*(.62+.30*sat(w));
      else { float3 C=front(float2((u.x*.5+.5)*560./2048.,1.-(460.+(.5-u.y*.5)*350.)/840.)); lod(17.,t,ndv); c=mix(RED*1.05,INK,.10)*line(q.y*17.,.10+1.35*dot(C,float3(.45,.45,.1))); } }
#endif
    else c=INK*.05*k*exp(-.5*length(p.xz-BT.xz));
#else
#if WORLD==2
    else if(m==22.){ float d=edge(p); lod(13.,t,ndv); c=INK*max(smoothstep(-.045,-.030,d)*.75,line((p.y-Y0)*13.,.12+.25*w)*.5)*(n.z>.5?1.:.35); }
#endif
    else if(m==24.){ lod(11.,t,ndv); c=INK*max(line((p.y-Y0)*11.,.10+.62*w),rim*.75)*(.35+.65*a); }
    else { lod(7.,t,ndv); c=rings(length(p-BT),7.,w*.36+.03); }
#endif
    if(m==7.||m==8.||m==15.||m==19.) c*=1.-P[27]; }
  else { float3 p=ro+rd*((-3.2-ro.z)/rd.z);
#if WORLD<2
    float r=length(p-BT-float3(0,0,-3.2)),b=bend(r*.62); c=INK*(.030+.10*abs(b))*line(r*2.6-b*.8,.06+.16*exp(-.5*r)+.12*abs(b))*exp(-.16*r)+float3(.006,.0055,.006);
#else
    float r=length(p.xy-BT.xy*1.42)*.72; c=rings(r,3.6,.06+.16*exp(-.5*r))*.55*exp(-.10*r)+float3(.006,.0055,.006);
#endif
  }
  float w=1.; for(int i=0;i<120;i++){ float d=mapW(ro+rd*w); if(d<.0015){ if(w<t){ float3 q=ro+rd*w; float v=toyVein(q),k=soft(q+KD*.08,KD); c=mix(c,INK*.16,.30)+INK*v*(.45+.50*k); } break; } w+=max(d*.9,.003); if(w>t) break; }
  return max(c,0.)*.39*uLit;
}};

kernel void muoi_ink(device uchar4 *img [[buffer(0)]],constant BmCustomUni &u [[buffer(1)]],
#if WORLD<2
                     device const uchar4 *under [[buffer(2)]],
#elif WORLD==2
                     texture2d<float> letters [[texture(0)]],
#endif
                     device const float *pose [[buffer(7)]],uint2 g [[thread_position_in_grid]]) {
    uint2 at=uint2(u.x0+g.x,u.y0+g.y);
    int n=int(u.params[0]), rows=int(u.params[2]), subs=int(u.params[4]), all=n*subs;
    Ink k; k.uRes=float2(u.w,u.h); k.frag=float2(at.x+.5,float(u.h)-at.y-.5);
#if WORLD<2
    k.under=under; k.stride=u.stride;
#elif WORLD==2
    k.letters=letters;
#endif
    float h=6.2831*bm_ign(k.frag); float3 sum=float3(0);
    for (int i=0;i<n;i++) {
        // Every sample has its own moment, place in the pixel and place on the lens.
        int s=int(u.params[3])*n+i, j=(s*7)%all;
        float t=u.time_s+((i+.5)/n-.5)*u.params[5];
        device const float *q=pose+ROW*clamp(int(t*u.params[1]+.5),0,rows-1);
        for (int c=0;c<32;c++) k.P[c]=q[c];
        for (int c=0;c<16;c++) k.Q[c]=q[32+c];
        q+=48; float3 ro=float3(q[0],q[1],q[2]), ta=float3(q[3],q[4],q[5]); k.uFov=q[6]; k.uLit=q[9]; k.NOC=0.; k.LF=1.;
        k.uSub=float2(fract(s*.7549),fract(s*.5698))-.5;
        float2 uv=(k.frag+k.uSub-.5*k.uRes)/k.uRes.y;
        float3 f=normalize(ta-ro), r=normalize(cross(f,float3(0,1,0))), up=cross(r,f);
        float a=j*2.39996+h, l=q[7]*sqrt((j+.5)/all);
        float3 dir=uv.x*r+uv.y*up+f/(2.*tan(k.uFov*.5)), fp=ro+dir*(q[8]/dot(dir,f)), eye=ro+l*(cos(a)*r+sin(a)*up);
        sum+=min(k.shade(eye,normalize(fp-eye)),float3(12.));
    }
    float3 c=2.1*sum/n; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),float3(1./2.2));
    float2 e=k.frag/k.uRes-.5; c*=1.-.55*dot(e,e); c+=(k.h2(k.frag+u.params[3])-.5)/255.;
    img[at.y*u.stride+at.x]=uchar4(uchar3(clamp(c.zyx,0.,1.)*255.+.5),255);
}
