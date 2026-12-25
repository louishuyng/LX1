// Every sound is computed here, sample by sample, so the files of the app come from the same lines.
const SR=48000,TAU=Math.PI*2;
function make(ms,parts,peak){
  const n=Math.round(SR*ms/1000),o=new Float32Array(n);
  for(const p of parts)p(o);
  let m=0;for(const x of o)m=Math.max(m,Math.abs(x));
  const fade=Math.min(n,240);
  for(let i=0;i<n;i++)o[i]*=peak/m*(i>n-fade?(n-i)/fade:1);
  return o}
const env=(t,a,d)=>t<0?0:(t<a?t/a:Math.exp(-(t-a)/d));
// A tone that slides from f0 to f1: a drop when it rises, a thump when it falls.
const drop=(at,f0,f1,slide,decay,g=1)=>o=>{let p=0;for(let i=Math.round(at*SR);i<o.length;i++){const t=i/SR-at,f=f1+(f0-f1)*Math.exp(-t/slide);p+=TAU*f/SR;o[i]+=g*env(t,.0015,decay)*(Math.sin(p)+.18*Math.sin(2*p))}};
// Noise through a band that may move from f0 to f1.
const hiss=(at,f0,f1,len,q,decay,g=1,seed=7)=>o=>{let s=seed,a=0,b=0;for(let i=Math.round(at*SR);i<o.length;i++){const t=i/SR-at;s=(s*1103515245+12345)&0x7fffffff;const x=s/0x3fffffff-1,f=f0*Math.pow(f1/f0,Math.min(1,t/len)),k=2*Math.sin(Math.PI*f/SR);a+=k*b;const h=x-a-b/q;b+=k*h;o[i]+=g*env(t,.0008,decay)*b}};
// Wings: a pinched tone that shivers.
const wing=(at,f0,f1,len,g=1,shiver=.25)=>o=>{let p=0;for(let i=Math.round(at*SR);i<Math.min(o.length,Math.round((at+len)*SR));i++){const t=i/SR-at,u=t/len,f=(f0+(f1-f0)*u)*(1+.02*Math.sin(TAU*31*t));p+=TAU*f/SR;const w=Math.sin(p)+.55*Math.sin(2*p+.4)+.3*Math.sin(3*p)+.16*Math.sin(5*p);o[i]+=g*Math.sin(Math.PI*Math.min(1,u))**.7*(1-shiver+shiver*Math.sin(TAU*74*t))*w}};
const slap=(at,g=1)=>o=>{hiss(at,1500,900,.03,.9,.011,4.5*g,3)(o);hiss(at+.007,2300,1300,.03,1,.009,3*g,11)(o);drop(at,640,380,.02,.022,.8*g)(o)};
const THREE=[1,.92,1.07];
const CUES={
  show:make(120,[wing(0,470,640,.11)],.1),
  move:THREE.map(r=>make(60,[drop(0,560*r,1040*r,.014,.012)],.16)),held:make(38,[drop(0,640,1040,.01,.007)],.07),
  open:make(150,[hiss(0,5200,5200,.01,2,.002,.5),drop(.004,360,1180,.03,.03)],.34),
  turn:make(110,[drop(0,520,760,.012,.012,.8),drop(.042,760,1120,.012,.014)],.18),
  done:make(260,[drop(0,330,900,.07,.05,.9),drop(.125,620,1420,.02,.028)],.28),
  delete:make(260,[slap(0),drop(.15,700,1250,.014,.014,.16)],.5),
  no:make(150,[drop(0,660,470,.02,.018),drop(.07,600,430,.02,.022,.9)],.26)};
