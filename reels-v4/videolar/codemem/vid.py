import math,numpy as np,cv2
from sent import SENT
import lib as L
from lib import *
W,H=1080,1920
def rgb(c):return (c[2],c[1],c[0])
def vgrad(stops):
    y=np.arange(H,dtype=np.float32);bg=np.zeros((H,W,3),np.float32)
    for c in range(3):bg[...,c]=np.interp(y,[s[0] for s in stops],[rgb(s[1])[c] for s in stops])[:,None]
    return np.clip(bg,0,255).astype(np.uint8)
def vignette(bg,k=0.4):
    yyi,xxi=np.mgrid[0:H,0:W];vig=(1-k*np.clip(((xxi-540)/780)**2+((yyi-900)/1250)**2,0,1))[...,None].astype(np.float32)
    return np.clip(bg*vig,0,255).astype(np.uint8)
SHADOW=(10,8,30)
# ------------- Kristal mağara -------------
def make_bg():
    rng=np.random.RandomState(5)
    bg=vgrad([(0,(10,8,30)),(500,(26,18,64)),(1100,(18,40,84)),(1560,(12,30,60)),(1920,(8,14,30))])
    # arka kaya duvarı
    for k in range(40):
        cx=rng.randint(0,W);cy=rng.randint(300,1500);r=rng.randint(80,260);c=rng.randint(20,44)
        ov=bg.copy();cv2.ellipse(ov,(cx,cy),(r,int(r*0.7)),rng.randint(0,180),0,360,rgb((c,c//2+10,c*2)),-1,cv2.LINE_AA);bg=cv2.addWeighted(ov,0.5,bg,0.5,0)
    # sarkıtlar
    for x in range(-40,W+60,70):
        h=rng.randint(160,520);w=rng.randint(34,60)
        cv2.fillPoly(bg,[np.array([(x-w,0),(x+w,0),(x+rng.randint(-10,10),h)],np.int32)],rgb((30,24,64)),cv2.LINE_AA)
        cv2.fillPoly(bg,[np.array([(x-w//3,0),(x+w,0),(x+rng.randint(-6,6),h)],np.int32)],rgb((44,34,88)),cv2.LINE_AA)
    # kristaller (sol-sağ-alt)
    cols=[(120,80,255),(60,220,255),(255,90,200),(90,255,190)]
    def crystal(bx,by,h,w,col,ang):
        a=math.radians(ang);ux,uy=math.sin(a),-math.cos(a);vx,vy=math.cos(a),math.sin(a)
        p=[(bx-vx*w,by-vy*w),(bx+vx*w,by+vy*w),(bx+vx*w*0.8+ux*h*0.75,by+vy*w*0.8+uy*h*0.75),(bx+ux*h,by+uy*h),(bx-vx*w*0.8+ux*h*0.75,by-vy*w*0.8+uy*h*0.75)]
        P=np.array(p,np.int32);cv2.fillPoly(bg,[P],rgb(tuple(int(v*0.55) for v in col)),cv2.LINE_AA)
        P2=np.array([p[0],p[3],p[4]],np.int32);cv2.fillPoly(bg,[P2],rgb(col),cv2.LINE_AA)
        cv2.polylines(bg,[P],True,rgb((235,235,255)),3,cv2.LINE_AA)
    for i in range(16):
        side=i%2;bx=rng.randint(10,300) if side==0 else rng.randint(W-300,W-10);by=rng.randint(900,1600)
        crystal(bx,by,rng.randint(200,480),rng.randint(34,70),cols[i%4],rng.randint(-35,35) if side==0 else rng.randint(-35,35))
    # zemin
    for yb in range(1560,H):
        u=(yb-1560)/(H-1560);bg[yb]=(np.array(rgb((46,36,86)))*(1-0.6*u)+np.array(rgb((14,10,30)))*(0.6*u)).astype(np.uint8)
    cv2.line(bg,(0,1560),(W,1560),rgb((90,70,150)),5)
    for i in range(14):
        crystal(rng.randint(30,W-30),rng.randint(1640,1820),rng.randint(90,220),rng.randint(20,36),cols[i%4],rng.randint(-25,25))
    return vignette(bg,0.45)
BG=make_bg()
rng=np.random.RandomState(9)
FLY=[(rng.uniform(0,W),rng.uniform(300,1700),rng.uniform(0.4,1.2),rng.uniform(0,6.28),rng.randint(0,4)) for _ in range(46)]
GLOW=[(rng.randint(40,W-40),rng.randint(700,1600),rng.randint(0,4)) for _ in range(10)]
pal=[(120,80,255),(60,220,255),(255,90,200),(90,255,190)]
def bg_fx(fr,t):
    ov=np.zeros_like(fr)
    for i,(x,y,c) in enumerate(GLOW):
        a=0.55+0.45*math.sin(t*2.0+i*1.3);cv2.circle(ov,(x,y),int(120+40*a),rgb(pal[c]),-1,cv2.LINE_AA)
    gl=cv2.GaussianBlur(cv2.resize(ov,(W//6,H//6)),(0,0),9);fr[:]=cv2.add(fr,cv2.resize(gl,(W,H))//2)
    # ışık hüzmesi
    ov2=fr.copy()
    for k in range(3):
        x0=200+k*330+int(30*math.sin(t*0.6+k));cv2.fillPoly(ov2,[np.array([(x0-30,0),(x0+30,0),(x0+160,1500),(x0-160,1500)],np.int32)],rgb((120,140,255)),cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov2,0.07,fr,0.93,0)
def fg_fx(fr,t):
    ov=fr.copy()
    for x,y,sp,ph,ci in FLY:
        yy=(y-sp*60*t)%1700+100;xx=x+40*math.sin(t*0.8+ph);a=0.5+0.5*math.sin(t*3+ph)
        cv2.circle(ov,(int(xx),int(yy)),int(4+3*a),rgb(pal[ci]),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.8,fr,0.2,0)
# ------------- kartlar -------------
CLA=IM+'wm_Claude_AI_symbol.png';GH=IM+'gh.png';TUX=IM+'tux.png'
def fns():
    return [
     hook_card('CLAUDE CODE','BAŞTAN MI?','OKUYOR',('robo',150),logo=(CLA,(130,130))),
     shot_card('KOD, GRAFİĞE DÖNÜYOR','cm_lens-galaxy.jpg',360,360,zoom=1.05,cover=(690,330),logo=(GH,(80,80)),chips=[('Bir kez',OR),('Yerel',CY),('17 araç',GN)],srct='Kaynak: GitHub, codebase-memory-mcp'),
     shot_card('DOSYA DOSYA DEĞİL','cm_lens-explore.jpg',360,360,zoom=1.05,cover=(690,330),chips=[('Grafiğe sorar',OR),('Bağımlılıklar',CY)],srct='Kaynak: GitHub, codebase-memory-mcp'),
     num_card('DESTEKLENEN DİL',162,lambda v:'%d'%round(v),'programlama dili ve dosya biçimi','',srct='Kaynak: GitHub, codebase-memory-mcp',char=('kalem',110,CW-90,520),logo=(GH,(100,100))),
     num_card('TOKEN HARCAMASI',10,lambda v:'%dx az'%round(v),'31 projelik ön baskı çalışması','dosya dosya gezmeye göre',srct='Kaynak: arXiv 2603.27277',char=('yildiz',110,CW-90,520),logo=(CLA,(100,100)),big=130),
     num_card('LINUX ÇEKİRDEĞİ',28,lambda v:'%d M satır'%round(v),'yaklaşık 3 dakikada indekslendi','Django: yaklaşık 6 saniye',srct='Kaynak: GitHub, codebase-memory-mcp',char=('sunucu',110,CW-90,520),logo=(TUX,(100,100)),big=120),
     code_card('TEK SATIR KURULUM',['$ curl -fsSL install.sh | bash','> "Index this project"','# MIT lisansı'],chiptxt='Ücretsiz, yerel',srct='Kaynak: GitHub, codebase-memory-mcp',logo=(GH,(90,90))),
     cta_card('HANGİ PROJENDE?','YORUMA YAZ','sonra denediğini anlat'),
     loop_card('KODA','SOR',['robo','kalem','cip']),
    ]
GUEST={0:'robo',1:'kalem',2:'defter',3:'cip',4:'yildiz',5:'sunucu',6:'kutu',7:'kus',8:'robo'}
def bub(S):
    t=['Baştan mı?','Grafik oldu!','Sadece sor!','162 dil!','10 kat az!','28 milyon!','Tek satır!','Yoruma yaz!','Gönder!']
    out=[(0.55,1.95,t[0])]
    for i in range(1,9):out.append((S[i][0]+(1.2 if i==7 else 0.2),S[i][0]+(2.7 if i==7 else 1.9),t[i]))
    return out
TICKS=[(2,0.8,2200),(3,1.2,2400),(4,1.0,2800),(5,0.8,2000),(6,0.6,2400)]
