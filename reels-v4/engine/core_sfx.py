import numpy as np,json,wave,sys
sys.path.insert(0,'.')
import vid as V
SR=44100;TM=json.load(open('timing.json'));S=TM['sent'];WD=TM['words'];DUR=TM['dur']
out=np.zeros(int((DUR+0.5)*SR),np.float32);rng=np.random.RandomState(5)
def add(t,x,g=1.0):
    i=int(t*SR);j=min(len(out),i+len(x))
    if i<len(out):out[i:j]+=x[:j-i]*g
def sine(f,d,f2=None):
    n=int(d*SR);tt=np.arange(n)/SR;ff=f if f2 is None else np.linspace(f,f2,n)
    ph=2*np.pi*np.cumsum(ff*np.ones(n))/SR;e=np.minimum(1,np.arange(n)/(0.004*SR))*np.exp(-tt*(5/d))
    return np.sin(ph)*e
def whoosh(d=0.2):
    n=int(d*SR);x=rng.randn(n).astype(np.float32);k=np.cumsum(x);y=np.zeros(n,np.float32)
    for i,w in enumerate(np.linspace(40,4,n).astype(int)):y[i]=(k[i]-k[max(0,i-w)])/w
    e=np.sin(np.linspace(0,np.pi,n))**1.5;return y/np.abs(y).max()*e
add(0.02,sine(1000,0.09)+0.6*sine(1500,0.09),0.35)
for a,b in S[1:]:
    add(a-0.07,whoosh(0.22),0.30);add(a-0.02,sine(420,0.12,f2=140),0.22)
for si,off,f in V.TICKS:add(S[si][0]+off,sine(f,0.05),0.18)
e=S[-1][0]
add(e+0.3,sine(660,0.12),0.2);add(e+0.38,sine(990,0.18),0.2);add(e+0.46,sine(1320,0.3),0.18)
x=np.clip(out,-1,1);w=wave.open('sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close();print('sfx ok')
