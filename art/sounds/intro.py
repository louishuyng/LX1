"""Run python3 intro.py. One dry, physically modelled electric bass and mechanical foley."""
import math, random, sys, wave, array, hashlib
from pathlib import Path
from math import exp, pi, cos, log10
R = 44100
def ms(t): return round(t*R/1000)
mix = [0.]*ms(2400)
rng = random.Random(13009)

def put(start,x,level,attack,release):
    for i in range(len(x)):
        g=min(1,i/ms(attack),(len(x)-1-i)/ms(release))
        x[i]*=g*g*(3-2*g)
    factor=10**(level/20)/max(map(abs,x))
    for i,y in enumerate(x): mix[ms(start)+i]+=y*factor

def lp(x,f):
    a=1-exp(-2*pi*f/R)
    y=0
    for i,v in enumerate(x):
        y+=a*(v-y)
        x[i]=y

# A short contact force driving damped mechanical modes, not pitched oscillators.
def contact(d,force,modes,cut):
    y=[0.]*ms(d)
    excitation=[rng.uniform(-1,1)*exp(-i/ms(force)) for i in range(len(y))]
    for freq,decay,weight in modes:
        r=exp(-1/ms(decay))
        a,b=2*r*cos(2*pi*freq/R),r*r
        u=v=0
        for i,p in enumerate(excitation):
            u,v=p+a*u-b*v,u
            y[i]+=weight*u*freq
    lp(y,cut)
    return y

def string(start,d,level,muted,pick):
    # Two travelling waves on a 34-inch A string, fixed ends. Initial triangular
    # displacement rounds off over the pick width. The pickup senses velocity.
    length=.864
    tension,linear_density=186,.0206
    N=round(R*length/(tension/linear_density)**.5)
    def displacement(i):
        x=i/N
        return min(x/pick,(1-x)/(1-pick))
    right=[.5*displacement(i) for i in range(N)]
    left=right.copy()
    p=round(.81*N)
    loss=.86 if muted else .984
    memory=.68 if muted else .29
    bridge=nut=last=0.
    audio=[]
    for i in range(ms(d)):
        j=i%N
        # Circular buffers indexed by propagation time, with opposite reflections.
        incoming,back=right[j],left[(-j)%N]
        bridge+= (1-memory)*(incoming-bridge)
        nut+= (1-memory)*(back-nut)
        right[j]=-loss*nut
        left[(-j)%N]=-loss*bridge
        pos=sum(right[(j+q)%N]+left[(q-j)%N] for q in (p-2,p,p+2))/3
        audio.append(pos-last)
        last=pos
    lp(audio,950 if muted else 1850)
    lp(audio,1550 if muted else 2450)
    # Finite pick scrape and a hand stopping the free vibration.
    edge=contact(42,2.9,[(810,4,1),(1840,2,.6)],2650)
    scale=.29*max(map(abs,audio))/max(map(abs,edge))
    for i,v in enumerate(edge):audio[i]+=scale*v
    put(start,audio,level,1.2,55 if muted else 165)

put(0,contact(109,2.2,[(435,17,1),(965,9,.57),(2350,4,.21)],3200),-19,1,14)
put(76,contact(60,1.5,[(750,9,1),(1680,5,.5)],2550),-29,1,10)
string(196,141,-17,True,.23)
string(382,858,-12,False,.19)
# Intentional air before the slider catches.
slide=contact(140,170,[(510,6,1),(1240,3,.46)],2200)
put(1510,slide,-32,65,35)
put(1650,contact(146,3,[(310,21,1),(690,13,.8),(1940,5,.34)],3100),-14,1,23)
put(1672,contact(85,1.6,[(850,11,1),(1470,5,.6)],2500),-22,1,14)
string(1650,635,-16,False,.285)

gain=10**(-12/20)/max(map(abs,mix))
pcm=array.array('h',(int(v*gain*32768) for v in mix))
if sys.byteorder!='little':pcm.byteswap()
out=Path(__file__).with_name('intro.wav')
with wave.open(str(out),'wb') as w:
    w.setparams((1,2,R,0,'NONE',''))
    w.writeframes(pcm.tobytes())
with wave.open(str(out),'rb') as w:
    assert w.getparams()[:4]==(1,2,R,105840)
    data=array.array('h',w.readframes(w.getnframes()))
    if sys.byteorder!='little':data.byteswap()
def db(x):return round(20*log10(max(x,1e-9)/32768),3)
assert max(map(abs,data))<=32768*10**(-12/20)
assert not any(data[ms(1240):ms(1510)]) and not any(data[ms(2285):])
for a,b in [(0,136),(196,337),(382,1240),(1510,1650),(1650,2285)]:
    x=data[ms(a):ms(b)]
    print(a,b,'onset -60',round(a+next(i for i,v in enumerate(x) if abs(v)>32)*1000/R,2),'peak',db(max(map(abs,x))))
print('rms',db((sum(v*v for v in data)/len(data))**.5),'step',db(max(abs(a-b) for a,b in zip(data,data[1:]))))
print(hashlib.sha256(out.read_bytes()).hexdigest())
