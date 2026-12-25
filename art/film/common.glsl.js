// Shared shader code: camera, distance fields, the mosquito, blood shading and the dither.
window.GLSL_COMMON = `#version 300 es
precision highp float;
uniform vec2 uRes; uniform float uCell, uT, uFov, uLight;
uniform vec3 uRo, uTa; uniform float P[32];
uniform sampler2D uTex, uWorld;
uniform vec3 pal[4], ped[4]; uniform vec3 uBlood, uBloodDark;
out vec4 o;
const float FAR = 40.;
float gPix;
#define sat(x) clamp(x,0.,1.)
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
mat2 rot(float a){ float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
float sph(vec3 p,float r){ return length(p)-r; }
float ell(vec3 p,vec3 r){ float k0=length(p/r),k1=length(p/(r*r)); return k0*(k0-1.)/max(k1,1e-4); }
float box(vec3 p,vec3 b,float r){ vec3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
float cap(vec3 p,vec3 a,vec3 b,float r){ vec3 pa=p-a,ba=b-a; float h=sat(dot(pa,ba)/dot(ba,ba)); return length(pa-ba*h)-r; }
float cone(vec3 p,vec3 a,vec3 b,float r1,float r2){ vec3 pa=p-a,ba=b-a; float h=sat(dot(pa,ba)/dot(ba,ba)); return length(pa-ba*h)-mix(r1,r2,h); }
float cyl(vec3 p,float r,float h){ vec2 d=vec2(length(p.xz)-r,abs(p.y)-h); return min(max(d.x,d.y),0.)+length(max(d,0.)); }
float dropSD(vec3 p,float r){ float y=p.y/r; float w=y<0.?1.:pow(max(0.,1.-y/2.4),1.35); float d=length(p)-r; vec2 q=vec2(length(p.xz),p.y); float c=max(q.x-r*w*.98,max(p.y-2.4*r,-p.y))*.6; return min(d,c); }
vec2 U(vec2 a,vec2 b){ return a.x<b.x?a:b; }
// Thin parts keep at least most of a pixel, or legs break up.
float thin(float r){ return max(r,gPix); }

// The mosquito faces +x. Feet stand at y = -.62. Materials: 1 body, 2 eye, 3 leg, 4 beak.
vec2 mozzie(vec3 p,float beak,float raise){
  float b=length(p-vec3(-.1,.05,0))-1.55; if(b>.25) return vec2(b,1.);
  vec3 q=vec3(p.xy,abs(p.z)); float lean=.0;
  vec2 d=vec2(smin(ell(p-vec3(0,.02,0),vec3(.21,.175,.155)),ell(p-vec3(.12,-.02,0),vec3(.13,.12,.11)),.08),1.);
  d.x=smin(d.x,cone(p,vec3(-.1,.0,0),vec3(-.24,-.04,0),.12,.07),.06);
  d=U(d,vec2(smin(sph(p-vec3(.27,-.05,0),.075),cap(p,vec3(.12,-.02,0),vec3(.25,-.05,0),.04),.05),1.));
  d=U(d,vec2(sph(q-vec3(.285,-.03,.052),.068),2.));
  vec3 tip=vec3(.40,-.60-beak,0);
  d=U(d,vec2(cone(p,vec3(.33,-.09,0),tip,thin(.02),thin(.007)),4.));
  d=U(d,vec2(cap(q,vec3(.32,-.06,.03),vec3(.40,-.24,.05),thin(.012)),4.));
  vec3 a0=vec3(.31,.0,.04),a1=vec3(.5,.1,.13),a2=vec3(.72,.05,.2);
  d=U(d,vec2(min(cap(q,a0,a1,thin(.009)),cap(q,a1,a2,thin(.006))),3.));
  float l=1e3;
  l=min(l,cone(q,vec3(.1,-.08,.08),vec3(.38,.26,.3),thin(.026),thin(.018)));
  l=min(l,cone(q,vec3(.38,.26,.3),vec3(.6,-.5,.42),thin(.018),thin(.011)));
  l=min(l,cap(q,vec3(.6,-.5,.42),vec3(.78,-.615,.47),thin(.009)));
  l=min(l,cone(q,vec3(0,-.1,.1),vec3(-.06,.34,.42),thin(.026),thin(.018)));
  l=min(l,cone(q,vec3(-.06,.34,.42),vec3(-.02,-.5,.66),thin(.018),thin(.011)));
  l=min(l,cap(q,vec3(-.02,-.5,.66),vec3(.1,-.615,.74),thin(.009)));
  vec3 k=vec3(-.42,.32+raise*.1,.3),e=vec3(-.98,.42+raise*.25,.4),f=vec3(-1.28,.86+raise*.3,.42);
  l=min(l,cone(q,vec3(-.1,-.08,.08),k,thin(.026),thin(.018)));
  l=min(l,cone(q,k,e,thin(.018),thin(.011)));
  l=min(l,cap(q,e,f,thin(.009)));
  return U(d,vec2(l,3.));
}
float legBand(vec3 p){ return step(.62,fract(length(p-vec3(0,.1,0))*4.6)); }
// The belly is liquid. fill 0 is a thin dry abdomen, 1 is about to burst.
vec4 bellyFrame(vec3 p,float fill){ float a=-.30-.12*fill; vec3 q=p-vec3(-.17,-.05,0); q.xy=rot(a)*q.xy; q.x+=.40+.10*fill; return vec4(q,0.); }
float belly(vec3 p,float fill){ vec3 q=bellyFrame(p,fill).xyz; float r=.075+.30*fill; vec3 e=vec3(.42+.12*fill,r,r); float d=ell(q,e); float ring=.012*(1.-fill*.5)*cos(q.x*42.); return max(d,-1.)-ring*smoothstep(.0,.1,e.x-abs(q.x)); }
// Wings: thin plates, traced on their own so that they stay see-through.
float wings(vec3 p,float up,float spread){
  float b=length(p-vec3(-.45,.3,0))-1.5; if(b>.3) return b;
  vec3 q=vec3(p.xy,abs(p.z))-vec3(-.02,.13,.05);
  q.xy=rot(-up)*q.xy; q.xz=rot(-spread)*q.xz;
  q.x+=.58; float w=.17*(1.+.25*q.x)*sqrt(max(0.,1.-q.x*q.x/.36));
  float d=max(abs(q.y)-max(.003,gPix*.4),abs(q.z)-w); d=max(d,abs(q.x)-.6); return d*.8;
}
float wingTone(vec3 p,float up,float spread){
  vec3 q=vec3(p.xy,abs(p.z))-vec3(-.02,.13,.05); q.xy=rot(-up)*q.xy; q.xz=rot(-spread)*q.xz; q.x+=.58;
  float w=.17*(1.+.25*q.x)*sqrt(max(0.,1.-q.x*q.x/.36)); float e=smoothstep(w-.035,w-.01,abs(q.z));
  float v=0.; for(int i=0;i<5;i++){ float s=(float(i)-2.)/2.6; v=max(v,smoothstep(.014,.004,abs(q.z-w*s*(1.-.25*q.x)))); }
  v=max(v,smoothstep(.02,.008,abs(fract(q.x*2.6+q.z*2.)-.5)*.38)*step(-.3,q.x)*.7);
  return .30+.6*max(e,v);
}
vec2 map(vec3 p); float mapB(vec3 p); float tone(vec3 p,vec3 n,float m,vec3 rd,float t,inout float red); float sky(vec3 rd,vec2 uv,inout float red);
vec3 nrm(vec3 p,float e){ vec2 k=vec2(1,-1); return normalize(k.xyy*map(p+k.xyy*e).x+k.yyx*map(p+k.yyx*e).x+k.yxy*map(p+k.yxy*e).x+k.xxx*map(p+k.xxx*e).x); }
vec3 nrmB(vec3 p){ vec2 k=vec2(1,-1)*.0015; return normalize(k.xyy*mapB(p+k.xyy)+k.yyx*mapB(p+k.yyx)+k.yxy*mapB(p+k.yxy)+k.xxx*mapB(p+k.xxx)); }
void ray(vec2 px,out vec3 ro,out vec3 rd,out vec2 uv){
  uv=(px-.5*uRes)/uRes.y; vec3 f=normalize(uTa-uRo),r=normalize(cross(f,vec3(0,1,0))),u=cross(r,f);
  ro=uRo; rd=normalize(uv.x*r+uv.y*u+f/(2.*tan(uFov*.5)));
}
float pixAt(float t){ return t*2.*tan(uFov*.5)/uRes.y*uCell*.52; }
float shadow(vec3 p,vec3 l){ float s=1.,t=.03; for(int i=0;i<34;i++){ gPix=.004; float d=min(map(p+l*t).x,mapB(p+l*t)); s=min(s,10.*d/t); t+=clamp(d,.025,.3); if(s<.01||t>7.) break; } return sat(s); }
float ao(vec3 p,vec3 n){ float a=0.,w=1.; for(int i=1;i<5;i++){ float h=.05*float(i); a+=(h-min(map(p+n*h).x,mapB(p+n*h)))*w; w*=.7; } return sat(1.-2.2*a); }
const vec3 KEY=normalize(vec3(-.55,.75,.55));

// Blood reads as liquid because a four-pane window is mirrored in it.
vec3 blood(vec3 n,vec3 rd){
  vec3 r=reflect(rd,n); float ndv=sat(dot(n,-rd));
  float d=.5+.5*dot(n,KEY);
  vec3 c=mix(uBloodDark,uBlood,smoothstep(.12,.72,d));
  c=mix(c,uBlood*1.12+.03,smoothstep(.72,1.,d)*.5);
  c+=uBlood*.55*pow(1.-ndv,3.)*smoothstep(-.4,.6,r.y);
  vec3 W=normalize(vec3(-.55,.62,.6)); vec3 a=normalize(cross(vec3(0,1,0),W)),b=cross(W,a);
  float w=dot(r,W); if(w>.0){ vec2 q=vec2(dot(r,a),dot(r,b))/w; vec2 e=abs(q); float fr=smoothstep(.40,.36,max(e.x*1.15,e.y*.9)); float bar=smoothstep(.02,.045,min(e.x,e.y)); c=mix(c,vec3(1.,.93,.92),fr*bar*.92); }
  float low=smoothstep(.75,.98,dot(r,normalize(vec3(.6,-.35,.5)))); c+=low*uBlood*.35;
  return c;
}
float bayer(vec2 c){ ivec2 i=ivec2(mod(c,8.)); int v=0; int x=i.x,y=i.y; for(int k=0;k<3;k++){ v=v*4+((x&1)^(y&1))*2+(y&1); x>>=1; y>>=1; } int r=0; x=i.x;y=i.y; r=(((x^y)&1)<<5)|((y&1)<<4)|(((x^y)&2)<<2)|((y&2)<<1)|(((x^y)&4)>>1)|((y&4)>>2); return (float(r)+.5)/64.; }
vec3 dither(vec2 cell,float tone,float red){
  float b=bayer(cell); float v=sat(tone)*3.; int k=int(floor(v)); float f=fract(v); if(v>=3.){k=2;f=1.;}
  int s=k+(f>b?1:0); return red>bayer(cell+vec2(3,5))?ped[s]:pal[s];
}
float marchB(vec3 ro,vec3 rd,float maxT){ float t=.02; for(int i=0;i<140;i++){ float d=mapB(ro+rd*t); if(d<.0012) return t; t+=max(d*.8,.0015); if(t>maxT) break; } return -1.; }
`;
window.GLSL_WORLD = `
#ifndef HAS_WING
float mapW(vec3 p){ return 1e3; } float toneW(vec3 p){ return 0.; }
#endif
vec4 one(vec2 px){
  vec3 ro,rd; vec2 uv; ray(px,ro,rd,uv); float t=.02,m=0.; bool hit=false;
  for(int i=0;i<170;i++){ gPix=pixAt(t); vec2 d=map(ro+rd*t); if(d.x<.0016*(1.+t)){ hit=true; m=d.y; break; } t+=d.x*.82; if(t>FAR) break; }
  float red=0.,c; if(hit){ vec3 p=ro+rd*t; gPix=pixAt(t); vec3 n=nrm(p,max(.002,gPix*.35)); c=tone(p,n,m,rd,t,red); } else { t=FAR; c=sky(rd,uv,red); }
  float w=.02; for(int i=0;i<110;i++){ gPix=pixAt(w); float d=mapW(ro+rd*w); if(d<.0016){ if(w<t){ c=mix(c,toneW(ro+rd*w),.62); red*=.4; } break; } w+=d*.85; if(w>t) break; }
  return vec4(c,t,red,1);
}
void main(){ vec2 c=floor(gl_FragCoord.xy); vec4 s=vec4(0); float near=FAR;
  for(int i=0;i<4;i++){ vec4 v=one((c+vec2(.25+.5*float(i&1),.25+.5*float(i>>1)))*uCell); s+=v*.25; near=min(near,v.y); }
  o=vec4(s.x,near,s.z,1); }
`;
window.GLSL_FULL = `
#ifndef HAS_FRONT
vec4 front(vec2 px,vec2 uv){ return vec4(0); }
#endif
#ifndef HAS_DECAL
vec4 decal(vec3 p,float m,vec3 rd){ return vec4(0); }
#endif
#ifndef HAS_GRADE
vec3 grade(vec3 c,vec2 px,float tone,float red){ return c; }
#endif
void main(){
  vec2 px=gl_FragCoord.xy, cell=floor(px/uCell); vec4 w=texelFetch(uWorld,ivec2(cell),0);
  vec3 col=dither(cell,w.x,w.z);
  #ifdef BACKDROP
  { vec3 bg=texture(uTex,vec2(px.x/uRes.x,1.-px.y/uRes.y)).rgb; if(w.y>=FAR-.5) col=bg; else if(w.z<0.) col=dither(cell,w.x,0.)*bg/pal[3]; }
  #endif
  vec3 ro,rd; vec2 uv;
  #ifdef HAS_DECAL
  { vec4 a=vec4(0); for(int i=0;i<4;i++){ ray(px+vec2(float(i&1),float(i>>1))*.5-.25,ro,rd,uv); float t=.02; for(int k=0;k<150;k++){ gPix=.001; vec2 d=map(ro+rd*t); if(d.x<.0012*(1.+t)){ vec4 v=decal(ro+rd*t,d.y,rd); a+=vec4(v.rgb*v.a,v.a)*.25; break; } t+=d.x*.85; if(t>FAR) break; } } col=col*(1.-a.a)+a.rgb; }
  #endif
  #ifdef HAS_BLOOD
  { vec4 a=vec4(0); for(int i=0;i<4;i++){ ray(px+vec2(float(i&1),float(i>>1))*.5-.25,ro,rd,uv); gPix=.001; float t=marchB(ro,rd,w.y+gPix); if(t>0.&&t<w.y+.02){ vec3 p=ro+rd*t; a+=vec4(blood(nrmB(p),rd),1)*.25; } } col=col*(1.-a.a)+a.rgb; }
  #endif
  { vec4 a=vec4(0); for(int i=0;i<4;i++){ vec2 q=px+vec2(float(i&1),float(i>>1))*.5-.25; vec4 v=front(q,(q-.5*uRes)/uRes.y); a+=vec4(v.rgb*v.a,v.a)*.25; } col=col*(1.-a.a)+a.rgb; }
  o=vec4(grade(col,px,w.x,w.z),1);
}
`;
