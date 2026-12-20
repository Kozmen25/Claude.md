import numpy as np,json,re
env=np.load('env.npy');DUR=len(env)/100
SENT=["Claude'a aynı talimatı yazmayı bırak.","Her yeni sohbette baştan anlatıyorsan, zamanın gidiyor.","Claude'da bir proje aç.","Proje talimatlarına kuralını bir kere yaz: rolü, tonu, formatı.","O projedeki her sohbet, bu talimatı otomatik kullanır.","Dosyalarını da yükle.","Bilgi alanı dolmaya yaklaşınca, ücretli planda Claude kapasiteyi kendisi genişletir.","Dikkat: projenin adını ve açıklamasını Claude görmez.","Kuralı talimat kutusuna yaz.","Ücretsiz hesapta en fazla beş proje açabilirsin.","Her gün aynı şeyi yazan birine gönder.","Talimatı bir kere yaz."]
thr=env.max()*0.035;sil=env<thr
# voiced start/end
idx=np.where(~sil)[0];v0,v1=idx[0]/100,idx[-1]/100
pauses=[];i=0
while i<len(sil):
    if sil[i]:
        j=i
        while j<len(sil) and sil[j]:j+=1
        if (j-i)>=14 and i/100>v0 and j/100<v1:pauses.append(((i+j)/200,(j-i)/100))
        i=j
    else:i+=1
# cumulative voiced time
vo=(~sil).astype(float);cum=np.cumsum(vo)/100;totv=cum[-1]
def t_at_voiced(x):  # voiced seconds -> real time
    return float(np.searchsorted(cum,x))/100
words=[];sw=[]
for si,s in enumerate(SENT):
    for w in s.split():words.append((si,w))
wl=np.array([len(re.sub(r'[^\wçğıöşüÇĞİÖŞÜ]','',w))+0.8 for _,w in words]);wc=np.cumsum(wl)/wl.sum()*totv
ws=np.concatenate([[0],wc[:-1]])
# sentence boundaries via DP over pauses
nS=len(SENT);exp=[]
for si in range(nS-1):
    last=max(k for k,(s,_) in enumerate(words) if s==si);exp.append(wc[last])
pv=[float(cum[min(len(cum)-1,int(p*100))]) for p,_ in pauses];P=len(pauses)
INF=1e9
dp=[[INF]*P for _ in range(nS-1)];bk=[[-1]*P for _ in range(nS-1)]
for j in range(P):dp[0][j]=(pv[j]-exp[0])**2-3*pauses[j][1]
for i in range(1,nS-1):
    for j in range(i,P):
        for k in range(i-1,j):
            c=dp[i-1][k]+(pv[j]-exp[i])**2-3*pauses[j][1]
            if c<dp[i][j]:dp[i][j]=c;bk[i][j]=k
j=min(range(P),key=lambda j:dp[nS-2][j]);ch=[j]
for i in range(nS-2,0,-1):j=bk[i][j];ch.append(j)
ch=ch[::-1];sb=[0.0]+[pauses[j][0] for j in ch]+[DUR]
sstart=[v0]+sb[1:-1]+[0];send=sb[1:-1]+[v1,0]
S=[]
for i in range(len(SENT)):
    a=v0 if i==0 else sb[i]
    b=v1 if i==len(SENT)-1 else sb[i+1]
    S.append((a,b))
# word times within sentence via proportion between a,b
W=[]
for si in range(len(SENT)):
    ids=[k for k,(s,_) in enumerate(words) if s==si];a,b=S[si]
    tot=wl[ids].sum();c=a
    for k in ids:
        d=(b-a-0.12)*wl[k]/tot;W.append((words[k][1],c,c+d,si));c+=d
json.dump({'sent':S,'words':W,'dur':DUR},open('timing.json','w'),ensure_ascii=False)
for i,(a,b) in enumerate(S):print(i+1,'%.2f-%.2f'%(a,b),SENT[i][:30])
