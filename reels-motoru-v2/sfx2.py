import numpy as np,json,wave
SR=44100;TM=json.load(open('timing.json'));S=TM['sent'];WD=TM['words'];DUR=TM['dur']
out=np.zeros(int((DUR+0.5)*SR),np.float32);rng=np.random.RandomState(5)
def add(t,x,g=1.0):
    i=int(t*SR);j=min(len(out),i+len(x));
    if i<len(out):out[i:j]+=x[:j-i]*g
def sine(f,d,env=None,f2=None):
    n=int(d*SR);tt=np.arange(n)/SR;ff=f if f2 is None else np.linspace(f,f2,n)
    ph=2*np.pi*np.cumsum(ff*np.ones(n))/SR;e=np.minimum(1,np.arange(n)/(0.004*SR))*np.exp(-tt*(5/d))
    return np.sin(ph)*e
def whoosh(d=0.2):
    n=int(d*SR);x=rng.randn(n).astype(np.float32)
    # simple moving-average lowpass with time-varying window via two passes
    k=np.cumsum(x);y=np.zeros(n,np.float32)
    for i,w in enumerate(np.linspace(40,4,n).astype(int)):y[i]=(k[i]-k[max(0,i-w)])/w
    e=np.sin(np.linspace(0,np.pi,n))**1.5;return y/np.abs(y).max()*e
add(0.02,sine(1000,0.09)+0.6*sine(1500,0.09),0.35)
for a,b in S[1:]:
    add(a-0.07,whoosh(0.22),0.30);add(a-0.02,sine(420,0.12,f2=140),0.22)
tk=lambda t,f=2400:add(t,sine(f,0.05),0.18)
def wt(word,si):
    for w,a,b,s_ in WD:
        if s_==si and w.strip(',.:').lower()==word:return a
    return S[si][0]+0.3
s1=S[1][0]
for i in range(15):tk(s1+0.5+i*0.1,1800+i*40)
for t0 in (0.3,0.95,1.55):tk(S[2][0]+t0+0.0,3000)
for w in ('claude','gpt','gemini','llama'):tk(wt(w,4)+0.02,2600)
for i in range(3):tk(S[5][0]+0.5+i*0.7+0.95,1500)
tk(S[3][0]+0.35,2200)
tk(S[7][0]+0.2,2000);tk(S[7][0]+0.9,2400)
for i in range(5):tk(S[8][0]+0.2+0.15*i,2000+i*200)
tk(S[8][0]+0.9,2600)
for i in range(3):tk(S[6][0]+0.2+0.35*i,2200)
add(wt('ücretsiz',9),sine(660,0.12),0.2);add(wt('ücretsiz',9)+0.08,sine(990,0.18),0.2);add(wt('ücretsiz',9)+0.16,sine(1320,0.25),0.18)
x=np.clip(out,-1,1);w=wave.open('sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close();print('ok',x.max())
