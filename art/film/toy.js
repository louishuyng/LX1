// The toy world: a vinyl tiger mosquito with button eyes, a pounding right hand in a knitted sleeve, and a soft daylit room.
// Character space: y = 0 is the floor under its feet, +z is where it looks. Its pose comes from P, listed in toySwat.js.
const TOY = `
const float YAW=-1.02, CS=1.10, HY=.40; const vec3 CP=vec3(-.12,0.,-.55);
vec3 CL(vec3 p){ p-=CP; p.xz=rot(YAW)*p.xz; p/=CS; float s=1.+P[14]; p.y/=s; p.xz*=mix(1.,sqrt(s),.8); return p; }
// Head space: the origin is the neck. The head turns a little towards the lens so that both eyes show.
const float HS=.90; const vec3 NK=vec3(0,.68,.22);
vec3 HL(vec3 p){ p-=NK+vec3(0,P[4],0); p.xz=rot(HY)*p.xz; p.yz=rot(-P[3])*p.yz; return p/HS; }
const vec3 HC=vec3(0,.05,.28), SR=vec3(0,-.112,.655), SM=vec3(0,-.424,.818), ST=vec3(0,-.760,.93);
vec3 beakAt(float k){ return mix(mix(ST,SM,k),mix(SM,SR,k),k); } // 0 is the tip, 1 is the nose
float hang(){ return smoothstep(.08,.26,P[3]); } // a drop hangs from the beak only while it is out of the block
vec3 eyeAt(vec3 h){ return vec3(abs(h.x),h.yz)-vec3(.178,.030+P[11]*.02,.588); }
float eyeSD(vec3 q){ float sx=.118*P[9]*(1.+.25*(1.-P[8])),sy=max(.156*P[9]*P[8],.020); q.xz=rot(-.40)*q.xz; return ell(q,vec3(sx,sy,.050)); }
float seg2(vec3 p,vec3 a,vec3 b,vec3 c,float r0,float r1,float r2){ return smin(cone(p,a,b,r0,r1),cone(p,b,c,r1,r2),.02); }
// Distance to a curved line and the place along it: scan, then refine.
vec3 bz(vec3 a,vec3 b,vec3 c,float k){ return mix(mix(a,b,k),mix(b,c,k),k); }
vec2 curve(vec3 p,vec3 a,vec3 b,vec3 c){ float k=0.,m=1e3; for(int i=0;i<7;i++){ float u=float(i)/6.; vec3 q=p-bz(a,b,c,u); float d=dot(q,q); if(d<m){ m=d; k=u; } } vec3 A=a-2.*b+c,B=b-a; for(int i=0;i<3;i++){ vec3 q=a+2.*B*k+A*k*k-p,d1=2.*B+2.*A*k; k=sat(k-dot(q,d1)/max(dot(d1,d1)+dot(q,2.*A),.05)); } return vec2(length(p-bz(a,b,c,k)),k); }
// 1 vinyl head, 2 eye, 3 leg, 4 beak, 9 thorax, 14 brow and antenna
vec2 toy(vec3 w){ vec3 p=CL(w); float b=length(p-vec3(0,.85,-.35))-1.75; if(b>.3) return vec2(b*CS,1.);
  vec3 h=HL(p),s=vec3(abs(p.x),p.yz),e=vec3(abs(h.x),h.yz);
  float hd=ell(h-HC,vec3(.415,.365,.350)); hd=smin(hd,cone(h,vec3(0,-.095,.56),SR,.060,.032),.06); vec2 d=vec2(hd*HS,1.);
  d=U(d,vec2(eyeSD(eyeAt(h))*HS,2.));
  float bw=.017*smoothstep(.35,.75,P[12]); if(bw>.002){ vec3 br=e-vec3(.175,.262+P[12]*.035,.520); br.xy=rot(.06-.42*P[12])*br.xy; d=U(d,vec2((cap(br,vec3(-.045,0,0),vec3(.045,0,-.02),bw))*HS,14.)); }
  float sw=P[16]; vec2 av=curve(e,vec3(.09,.34,.44),vec3(.16+sw*.2,.64,.62),vec3(.30+sw,.60-.2*abs(sw),.96)); d=U(d,vec2((av.x-(.0125-.0065*av.y))*HS,14.));
  vec2 bk=curve(h,ST,SM,SR); float st=bk.x-(.0070+.0165*bk.y); if(hang()>.02){ float R=.032*hang(); vec3 c=h-ST+vec3(0,R*.7,0); st=smin(st,min(sph(c,R),cone(c,vec3(0),vec3(0,R*2.1,0),R*.86,R*.2)),.010); } if(P[13]>=0.) st=smin(st,ell(h-beakAt(P[13]),vec3(.044,.058,.044)),.05); d=U(d,vec2(st*HS,4.));
  vec3 t=p-vec3(0,.93,-.07); t.yz=rot(.36)*t.yz; float th=ell(t,vec3(.235,.280,.290)); th=smin(th,cone(p,vec3(0,.86,.08),NK+vec3(0,0,.05),.14,.10),.10); d=U(d,vec2(th,9.));
  // Two pairs stand. The last pair is held up behind, as a mosquito does.
  float l=seg2(s,vec3(.13,.76,.06),vec3(.42,1.20,.08),vec3(.53,.085,.28),.036,.030,.022); l=min(l,cap(s,vec3(.53,.085,.28),vec3(.60,.028,.42),.026));
  l=min(l,min(seg2(s,vec3(.15,.75,-.08),vec3(.50,1.28,-.22),vec3(.59,.085,-.36),.036,.030,.022),cap(s,vec3(.59,.085,-.36),vec3(.69,.028,-.28),.026)));
  vec2 hv=curve(s,vec3(.44,1.34,-.50),vec3(.58,.52,-.98),vec3(.60,1.14,-1.50)); l=min(l,smin(cone(s,vec3(.13,.76,-.20),vec3(.44,1.34,-.50),.036,.030),hv.x-(.030-.009*hv.y),.02));
  d=U(d,vec2(l,3.));
  return vec2(d.x*CS*.90*min(1.,1.+P[14]),d.y); }
// The belly hangs behind: a thin tube when empty, a balloon when full. q.z runs from -1 at the tail to 1 at the thorax.
vec3 belR(){ float f=P[0]; return vec3(.095+.35*f,.095+.34*f,.50+.03*f); }
vec3 bq(vec3 w){ vec3 q=CL(w)-vec3(0,.84,-.22); q.yz=rot(-.34-.04*P[0])*q.yz; q.z+=belR().z; return q; }
float bandAt(vec3 w){ float z=bq(w).z/belR().z; return smoothstep(.215,.175,abs(fract(z*1.5+.40)-.5)); }
float toyBelly(vec3 w){ vec3 q=bq(w),r=belR(); float z=q.z/r.z; float d=smin(ell(q,r),cone(q,vec3(0,0,-r.z*.80),vec3(0,0,-r.z+.022),.060,.045),.10); return (d+.004*smoothstep(.07,.0,abs(abs(fract(z*1.5+.40)-.5)-.195)))*CS*.90; }
// Long narrow wings, raised over the back, each turned so that its face shows from the side.
vec3 wl(vec3 w){ vec3 p=CL(w); p=vec3(abs(p.x),p.yz)-vec3(.06,1.12,-.14); p.xy=rot(-.36-P[15])*p.xy; p.yz=rot(-.80)*p.yz; p.xz=rot(.50)*p.xz; return p; }
float wingW(float y){ float v=(y-.50)/.54; return .160*sqrt(max(0.,1.-v*v))*(1.+.45*v); }
float toyWing(vec3 w){ float b=length(CL(w)-vec3(0,1.4,-.6))-1.5; if(b>.3) return b*CS; vec3 q=wl(w); float y=clamp(q.y,-.03,1.03),wd=wingW(y),sl=(wingW(y+.008)-wingW(y-.008))/.016; vec2 e=vec2((abs(q.x)-wd)/sqrt(1.+sl*sl),abs(q.y-.50)-.54); float d=length(max(vec2(max(e.x,e.y)+.010,abs(q.z+.10*q.x*q.x)),0.))-.010; return d*.60*CS; }
float toyVein(vec3 w){ vec3 q=wl(w); float y=clamp(q.y,-.03,1.03),wd=wingW(y),sl=(wingW(y+.008)-wingW(y-.008))/.016,v=smoothstep(-.018,-.010,max((abs(q.x)-wd)/sqrt(1.+sl*sl),abs(q.y-.50)-.54)); for(int i=0;i<3;i++){ float k=float(i)-1.; v=max(v,smoothstep(.009,.004,abs(q.x-wd*k*.48))*smoothstep(.96-.14*abs(k),.45,q.y)*.85); } return v; }
// 7 skin, 19 nail, 8 sleeve, 15 cuff. A right hand that pounds: little finger down, knuckles to the left, palm side to the lens, thumb locked over the fingers.
const vec3 AX=vec3(.90,.36,-.24), T0=vec3(.60,.70,.18), T1=vec3(.40,1.10,.52), T2=vec3(.05,.86,.68);
vec3 fl(vec3 p){ return p-vec3(.06,P[1],-.28); }
// Fist space: the squash pushes the hand down and spreads what touches the block.
vec3 fq(vec3 p){ float s=P[18]; vec3 q=p+vec3(0,s,0); q.xz/=1.+1.3*s*exp(-max(p.y,0.)/.22); q.xy=rot(.14)*q.xy; return q; }
vec3 nailQ(vec3 q){ vec3 X=normalize(T2-T1),N=normalize(vec3(-.08,.26,.95)-X*dot(vec3(-.08,.26,.95),X)),Y=cross(N,X),n=q-T2-X*.022; return vec3(dot(n,X),dot(n,Y),dot(n,N)); }
float nailR(vec3 n){ float c=mix(.066,.036,smoothstep(-.05,.05,n.x)); vec2 e=max(abs(n.xy)-vec2(.105,.070)+c,0.); return length(e)-c; }
float thumbSD(vec3 q){ float d=smin(cone(q,T0,T1,.20,.168),cone(q,T1,T2,.168,.145),.03); vec3 X=normalize(T2-T1); d=smin(d,sph(q-T1-vec3(.01,.03,.02),.165),.04); float x=dot(q-T1,X); return d+.009*exp(-pow((x-.055)/.016,2.)); }
void finger(int i,out vec3 K,out vec3 J,out vec3 T,out vec3 E,out float r){ float y=i==0?.170:i==1?.490:i==2?.835:1.165,k=i==0?-.34:i==1?-.44:i==2?-.50:-.44,l=i==0?.30:i==1?.41:i==2?.44:.38; r=i==0?.145:i==1?.180:i==2?.190:.182; K=vec3(k,y,i==2?-.425:i==0?-.36:-.40); J=vec3(k+.05,y,.35); T=vec3(k+.05+l,y,.375); E=vec3(k+.13+l,y,.20); }
float metaSD(vec3 q){ float d=1e3; vec3 K,J,T,E; float r; for(int i=0;i<4;i++){ finger(i,K,J,T,E,r); d=smin(d,cone(q,K,vec3(.25,.70+(K.y-.70)*.75,-.36),r*1.05,r*.95),.05); } return d; }
vec2 fist(vec3 w){ vec3 p=fl(w); float b=length(p-vec3(1.5,1.4,-.5))-3.4; if(b>.4) return vec2(b,7.); vec3 A=normalize(AX),q=fq(p);
  float d=box(q-vec3(.18,.70,-.15),vec3(.48,.62,.42),.32); // the palm and the back of the hand
  d=smin(d,ell(q-vec3(.36,.22,-.02),vec3(.34,.25,.34)),.12); // the heel
  d=smin(d,ell(q-vec3(.50,.62,.16),vec3(.25,.42,.28)),.10); // the pad under the thumb
  float pad=ell(q-vec3(.50,.62,.16),vec3(.33,.50,.34)); d+=.009*exp(-pow(pad/.022,2.))*smoothstep(.05,.2,q.z)*smoothstep(.62,.40,q.x);
  d=smin(d,metaSD(q),.08);
  for(int i=0;i<4;i++){ vec3 K,J,T,E; float r; finger(i,K,J,T,E,r); float k=K.x; float g=smin(cone(q,K,J,r*1.07,r),cone(q,J,T,r,r*.92),.03); g=smin(g,cone(q,T,E,r*.92,r*.82),.03); g+=.009*exp(-pow((q.x-T.x+.01)/.018,2.))*step(.30,q.z)+.006*exp(-pow((q.z-J.z+.06)/.020,2.))*step(q.x,k); d=smin(d,g,.035); }
  float th=thumbSD(q); vec3 n=nailQ(q); float nr=nailR(n); if(n.z>0.) th+=.012*exp(-pow((nr-.006)/.012,2.)); d=smin(d,th,.030);
  vec3 u=p+vec3(0,P[18],0)-vec3(.30,.76,-.15); float h=dot(u,A); vec3 r=u-A*h; float R=length(r); d=smin(d,max(R-.36-.02*h,abs(h-.55)-.50),.18); d=smax(d,-w.y,.05); vec2 o=vec2(d*.90,7.);
  if(n.z>0.) o=U(o,vec2(max(thumbSD(q)-.003,nr+.006)*.90,19.));
  float cuff=length(max(vec2(abs(R-.44)-.09,abs(h-1.04)-.17),0.))-.085; cuff+=.010*sin(atan(r.z,r.x)*34.)*smoothstep(.0,.03,.23-abs(h-1.04)); float arm=max(R-.50-.03*h,-(h-1.16))-.04; o=U(o,vec2(cuff*.8,15.)); return U(o,vec2(arm*.9,8.)); }
// The room: desk, wall, window, a mug and a plant, all out of focus.
vec2 room(vec3 p){ vec2 d=vec2(p.y+.836,5.); d=U(d,vec2(p.z+5.2,6.)); vec3 q=p-vec3(-4.3,2.5,-5.1); float fr=max(box(q,vec3(2.5,2.0,.16),.05),-box(q,vec3(2.3,1.8,1.),.02)); fr=min(fr,box(q-vec3(.5,0,0),vec3(.07,1.9,.12),.03)); d=U(d,vec2(fr,12.)); d=U(d,vec2(box(q,vec3(2.35,1.85,.06),.01),11.));
  vec3 m=p-vec3(2.75,-.36,-1.9); float mg=max(cyl(m,.40,.50)-.03,-cyl(m-vec3(0,.2,0),.33,.55)); vec3 ha=m-vec3(.47,.02,0); mg=min(mg,length(vec2(length(ha.xy)-.22,ha.z))-.055); d=U(d,vec2(mg,13.));
  vec3 c=p-vec3(-3.05,-.40,-2.4); float pot=cyl(c,.42-.10*(.45-c.y),.45)-.03; d=U(d,vec2(pot,16.)); if(length(c-vec3(0,1.,0))<1.6){ float lf=1e3; for(int i=0;i<7;i++){ float f=float(i),a=f*2.4; vec3 u=vec3(cos(a),1.9-.13*f,sin(a)); lf=min(lf,ell((c-vec3(0,.45,0)-normalize(u)*.55)-vec3(0),vec3(.26,.52,.26)*(.8+.2*h1(f)))); } d=U(d,vec2(lf*.7,17.)); } return d; }
`;
const TOY_CORE = `
#ifndef HAS_LIQ
void liq(vec3 p,vec3 n,inout vec3 c){}
#endif
float tone(vec3 p,vec3 n,float m,vec3 rd,float t,inout float r){return 0.;} float sky(vec3 rd,vec2 uv,inout float r){return 0.;}
const vec3 KD=normalize(vec3(-.62,.78,.52)), RD=normalize(vec3(.75,.45,-.60));
float every(vec3 p){ return min(map(p).x,mapB(p)); }
float soft(vec3 p,vec3 l){ float s=1.,t=.03+.08*jit; for(int i=0;i<24;i++){ float d=every(p+l*t); s=min(s,3.6*d/t); t+=clamp(d*.8,.05,.4)*(.75+.5*jit); if(s<.01||t>5.) break; } s=sat(s); return s*s*(3.-2.*s); }
float wide(vec3 p,vec3 n){ float a=0.,w=1.,z=0.; for(int i=0;i<5;i++){ float h=.04+(.10+.06*jit)*float(i); a+=w*sat(every(p+n*h)/h); z+=w; w*=.8; } return a/z; }
vec3 env(vec3 r){ vec3 W=normalize(vec3(-.62,.55,.56)),X=normalize(cross(vec3(0,1,0),W)),Y=cross(W,X); float w=dot(r,W); vec2 q=vec2(dot(r,X),dot(r,Y))/max(w,.01); float pane=smoothstep(.52,.40,abs(q.x))*smoothstep(.60,.48,abs(q.y))*step(0.,w); return mix(vec3(.20,.17,.15),vec3(.42,.47,.48),sat(r.y*.5+.5))+vec3(2.6,2.6,2.5)*pane; }
vec3 lit(vec3 al,vec3 n,float k,float a,float wr){ float d=sat((dot(n,KD)+wr)/(1.+wr)); vec3 amb=mix(vec3(.30,.235,.20),vec3(.46,.52,.55),n.y*.5+.5)*a; return al*(vec3(1.62,1.48,1.28)*d*k+amb*.66+vec3(.30,.34,.40)*sat(dot(n,RD))*a); }
vec3 shade(vec3 ro,vec3 rd){ jit=h2(gl_FragCoord.xy+uSub*71.); gPix=.001;
  float t=1.,m=0.; bool hit=false; for(int i=0;i<150;i++){ vec2 d=map(ro+rd*t); if(d.x<.0010*t){hit=true;m=d.y;break;} t+=d.x*.9; if(t>22.) break; } if(!hit) t=22.;
  float tb=1.; bool hb=false; for(int i=0;i<120;i++){ float d=mapB(ro+rd*tb); if(d<.0012){hb=true;break;} tb+=max(d*.8,.002); if(tb>t) break; }
  vec3 c=vec3(.3);
  if(hb&&tb<t+.01){ vec3 p=ro+rd*tb,n=nrmB(p); float ndv=sat(dot(n,-rd)),s=.03; for(int i=0;i<10;i++){ float d=mapB(p+rd*s); if(d>0.) break; s+=max(-d*1.2,.02); }
    float k=soft(p+n*.02,KD),a=wide(p,n); vec3 al=mix(vec3(.30,.004,.016),vec3(.90,.045,.075),exp(-s*1.5)); float band=0.; if(P[2]<.5){ band=bandAt(p); } al=mix(al,al*vec3(.45,.35,.4),band*.75);
    c=lit(al,n,.25+.75*k,a,.45); vec3 r=reflect(rd,n); c+=env(r)*(.05+.60*pow(1.-ndv,4.))*(.35+.65*k); liq(p,n,c); t=tb; }
  else if(hit){ vec3 p=ro+rd*t,n=nrm(p,.0018); float k=m==6.||m>=11.&&m<=13.?1.:soft(p+n*.02,KD),a=wide(p,n),ndv=sat(dot(n,-rd)); vec3 al=vec3(.5); float gl=.03,wr=.18; vec3 em=vec3(0); vec3 L=CL(p),H=HL(L);
    if(m==1.){ al=vec3(.86,.79,.70); vec2 ck=(vec2(abs(H.x),H.y)-vec2(.300,-.085))/vec2(.068,.044); al=mix(al,vec3(.90,.40,.34),.36*smoothstep(1.25,.45,length(ck))*step(.2,H.z)); gl=.035; wr=.3; }
    else if(m==2.){ al=vec3(.012,.011,.016); gl=.05; vec3 q=eyeAt(H); q.x*=sign(H.x); vec2 u=(q.xy-vec2(P[10]*.034,P[11]*.045))/(P[9]*1.42); float o1=smoothstep(.034,.029,length(u-vec2(-.020,.036))); em=vec3(.95)*o1*smoothstep(.35,.7,P[8]); }
    else if(m==3.){ float v=L.z<-.50?length(L-vec3(sign(L.x)*.44,1.34,-.50))*2.4+.32:L.y*2.7; al=mix(vec3(.050,.045,.055),vec3(.84,.79,.72),smoothstep(.60,.64,fract(v))*smoothstep(.98,.94,fract(v))*step(.10,L.y)*step(.30,abs(L.x))); wr=.2; }
    else if(m==4.){ al=vec3(.070,.060,.070); al=mix(al,vec3(.80,.045,.08),step(.02,hang())*smoothstep(.024,.016,H.y-ST.y)); if(P[13]>=0.) al=mix(al,vec3(.80,.045,.08),smoothstep(.10,.065,length(H-beakAt(P[13])))); }
    else if(m==9.){ al=vec3(.055,.049,.060); float x=abs(L.x),ly=min(abs(x-.045),abs(x-.150-.05*sin(L.z*7.+1.))); al=mix(al,vec3(.86,.80,.72),smoothstep(.020,.013,ly)*step(.96,L.y)*smoothstep(-.34,-.30,L.z)*smoothstep(.20,.15,L.z)); al=mix(al,vec3(.86,.80,.72),smoothstep(.055,.047,length(vec2(L.y-.90,L.z+.04)))*step(.15,x)); gl=.035; wr=.2; }
    else if(m==14.) al=vec3(.055,.048,.056); else if(m==19.){ al=vec3(.87,.50,.43); gl=.07; wr=.4; }
    else if(m==7.){ al=vec3(.83,.54,.41); al=mix(al,vec3(.86,.40,.32),.35*sat(-fl(p).y*2.+.6)); gl=.022; wr=.42; }
    else if(m==8.||m==15.){ vec3 q=fl(p); float h=dot(q-vec3(0,.8,0),normalize(AX)); al=m==15.?vec3(.115,.15,.21):mix(vec3(.115,.15,.21),vec3(.74,.69,.60),smoothstep(.30,.33,abs(fract(h*1.55+.1)-.5))); al*=.90+.10*sin(h*120.); gl=0.; wr=.35; }
    else if(m==5.){ float g=vn(vec2(p.x*.7+3.,p.z*9.))*.6+vn(vec2(p.x*1.6,p.z*34.))*.4; al=mix(vec3(.40,.245,.155),vec3(.52,.335,.215),g); gl=.03; }
    else if(m==6.) al=vec3(.40,.475,.42);
    else if(m==11.){ al=vec3(0); em=mix(vec3(.50,.64,.86),vec3(.72,.80,.92),sat(p.y*.2+rd.x*.6)); gl=0.; }
    else if(m==12.) al=vec3(.86,.85,.82); else if(m==13.) al=vec3(.86,.62,.22); else if(m==16.) al=vec3(.72,.40,.28); else if(m==17.) al=vec3(.17,.34,.20);
    #ifdef HAS_MAT
    mat(p,n,m,al,gl,em);
    #endif
    c=lit(al,n,k,a,wr); if(m==7.) c+=vec3(.30,.05,.02)*al.r*smoothstep(.55,.0,abs(dot(n,KD)*k-.12))*.30; if(m==1.||m==7.) c+=vec3(.10,.09,.08)*pow(1.-ndv,3.);
    if(gl>0.) c+=env(reflect(rd,n))*(gl+(m==2.?.5:.16)*pow(1.-ndv,4.))*(.4+.6*k)*(m==5.?.5:1.); c+=em; }
  float w=1.; for(int i=0;i<120;i++){ float d=mapW(ro+rd*w); if(d<.0015){ if(w<t){ vec3 q=ro+rd*w; float v=veinW(q),k=soft(q+KD*.08,KD); vec3 fr=vec3(.74,.82,.88)*(.55+.55*k); c=mix(c,fr,.50+.10*v); c=mix(c,vec3(.10,.095,.11),v*.80); } break; } w+=max(d*.9,.003); if(w>t) break; }
  c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,1.16); return max(c,0.)*.39*uLit;
}
`;
