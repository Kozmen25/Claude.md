import math,numpy as np,cv2
from sent import SENT
import lib as L
from lib import *
W,H=1080,1920
def rgb(c):return (c[2],c[1],c[0])
SHADOW=(30,28,60)
WATER0=1400;WATER1=1700
# ------------- Venedik kanalı, gün batımı -------------
def make_bg():
    rng=np.random.RandomState(13)
    y=np.arange(H,dtype=np.float32);bg=np.zeros((H,W,3),np.float32)
    stops=[(0,(62,54,132)),(450,(150,84,150)),(800,(236,118,128)),(1080,(255,184,118)),(1400,(255,214,150)),(H,(150,110,130))]
    xs=[s[0] for s in stops]
    for c in range(3):bg[...,c]=np.interp(y,xs,[rgb(s[1])[c] for s in stops])[:,None]
    bg=np.clip(bg,0,255).astype(np.uint8)
    for _ in range(40):cv2.circle(bg,(rng.randint(0,W),rng.randint(0,380)),1,(240,230,250),-1,cv2.LINE_AA)
    # bulutlar
    for cx,cy,w in [(250,520,260),(800,430,320),(560,700,240),(930,760,200)]:
        ov=bg.copy()
        for k in range(7):cv2.ellipse(ov,(int(cx+rng.normal(0,w*0.3)),int(cy+rng.normal(0,14))),(int(w*rng.uniform(0.3,0.6)),int(rng.uniform(16,30))),0,0,360,rgb((255,170,150)),-1,cv2.LINE_AA)
        ov=cv2.GaussianBlur(ov,(0,0),9);bg=cv2.addWeighted(bg,0.5,ov,0.5,0)
    # güneş
    g=np.zeros((H,W,3),np.uint8);cv2.circle(g,(690,1120),260,rgb((255,150,80)),-1,cv2.LINE_AA);g=cv2.GaussianBlur(g,(0,0),70);bg=cv2.add(bg,g)
    cv2.circle(bg,(690,1120),120,rgb((255,236,176)),-1,cv2.LINE_AA)
    # uzak şehir silueti: kubbe + çan kulesi
    far=rgb((176,112,140))
    cv2.rectangle(bg,(0,1250),(W,1400),far,-1)
    def dome(cx,base,r,h):
        cv2.rectangle(bg,(cx-r,base-h),(cx+r,base),far,-1);cv2.ellipse(bg,(cx,base-h),(r,int(r*1.1)),0,180,360,far,-1,cv2.LINE_AA);cv2.rectangle(bg,(cx-5,base-h-int(r*1.1)-40),(cx+5,base-h-int(r*1.1)),far,-1)
    dome(430,1400,70,60);dome(560,1400,40,40)
    cv2.rectangle(bg,(250,1000),(290,1400),far,-1);pts=np.array([(244,1000),(296,1000),(270,940)],np.int32);cv2.fillPoly(bg,[pts],far,cv2.LINE_AA)
    cv2.rectangle(bg,(258,1010),(282,1050),rgb((210,150,150)),-1)
    for x in range(310,1080,60):cv2.rectangle(bg,(x,1310-int(40*abs(math.sin(x))),),(x+50,1400),far,-1)
    # köprü (uzakta)
    br=rgb((190,128,128));cv2.rectangle(bg,(330,1340),(790,1372),br,-1);cv2.ellipse(bg,(560,1372),(190,70),0,180,360,rgb((255,205,150)),-1,cv2.LINE_AA)
    cv2.ellipse(bg,(560,1372),(190,70),0,180,360,br,6,cv2.LINE_AA);cv2.rectangle(bg,(330,1322),(790,1330),br,-1)
    for x in range(340,790,28):cv2.rectangle(bg,(x,1322),(x+6,1342),br,-1)
    # yakın cepheler
    def facade(x0,x1,top,col,roof,win_rows,shut):
        cv2.rectangle(bg,(x0,top),(x1,WATER0+110),rgb(col),-1)
        cv2.rectangle(bg,(x0-6,top-26),(x1+6,top),rgb(roof),-1)
        cv2.rectangle(bg,(x0,top+50),(x1,top+58),rgb(tuple(int(v*0.75) for v in col)),-1)
        w=x1-x0;n=max(2,int(w//90))
        for r in range(win_rows):
            yb=top+130+r*170
            for i in range(n):
                cx=x0+(i+0.5)*w/n
                cv2.rectangle(bg,(int(cx-26),int(yb)),(int(cx+26),int(yb+95)),rgb((255,196,104) if rng.rand()<0.55 else (70,46,70)),-1)
                cv2.ellipse(bg,(int(cx),int(yb)),(26,26),0,180,360,rgb((255,196,104)) if rng.rand()<0.55 else rgb((70,46,70)),-1,cv2.LINE_AA)
                cv2.rectangle(bg,(int(cx-26),int(yb)),(int(cx+26),int(yb+95)),rgb(tuple(int(v*0.65) for v in col)),3)
                cv2.rectangle(bg,(int(cx-52),int(yb)),(int(cx-30),int(yb+95)),rgb(shut),-1);cv2.rectangle(bg,(int(cx+30),int(yb)),(int(cx+52),int(yb+95)),rgb(shut),-1)
                cv2.rectangle(bg,(int(cx-34),int(yb+95)),(int(cx+34),int(yb+108)),rgb((60,40,50)),-1)
        for i in range(3):cv2.rectangle(bg,(x0+int(rng.uniform(20,w-60)),top-60),(x0+int(rng.uniform(20,w-60))+26,top-26),rgb(roof),-1)
    facade(-20,300,520,(216,142,96),(150,70,70),6,(70,120,90));facade(300,430,780,(228,176,120),(160,80,76),4,(90,60,90))
    facade(760,1100,600,(200,106,84),(140,64,70),5,(60,100,100));facade(640,780,860,(236,196,140),(150,76,80),3,(70,110,90))
    # festoon ışıkları
    pts=[(0+x,820+90*math.sin(math.pi*x/340)) for x in range(0,340,6)]
    for a,b in [(0,0)]:pass
    def fest(x0,y0,x1,y1,sag):
        xs_=np.linspace(x0,x1,60);ys=np.linspace(y0,y1,60)+sag*np.sin(np.linspace(0,math.pi,60));cv2.polylines(bg,[np.stack([xs_,ys],1).astype(np.int32)],False,rgb((60,40,50)),2,cv2.LINE_AA)
        for k in range(1,12):i=int(k*60/12.0);cv2.circle(bg,(int(xs_[i]),int(ys[i])+8),7,rgb((255,236,150)),-1,cv2.LINE_AA)
    fest(300,640,760,700,90);fest(300,760,760,800,70)
    # su
    wy=np.arange(WATER0,H)
    water=np.zeros((H-WATER0,W,3),np.float32)
    for c in range(3):water[...,c]=np.interp(wy,[WATER0,1560,WATER1,H],[rgb((255,190,130))[c],rgb((200,120,130))[c],rgb((100,70,120))[c],rgb((100,70,120))[c]])[:,None]
    bg[WATER0:]=np.clip(water,0,255).astype(np.uint8)
    # kıyı kaldırımı
    for yb in range(WATER1,H):
        u=(yb-WATER1)/(H-WATER1);col=np.array(rgb((176,152,152)))*(1-0.45*u)+np.array(rgb((96,80,100)))*(0.45*u);bg[yb]=col.astype(np.uint8)
    cv2.line(bg,(0,WATER1),(W,WATER1),rgb((110,86,96)),5)
    for k in range(1,9):
        yb=int(WATER1+(H-WATER1)*(k/8.0)**1.5);cv2.line(bg,(0,yb),(W,yb),rgb((130,108,116)),2,cv2.LINE_AA)
    for x in range(-600,1700,150):cv2.line(bg,(int(540+(x-540)*0.5),WATER1),(x,H),rgb((130,108,116)),2,cv2.LINE_AA)
    # bricola direkleri
    for px in (60,1010):
        for k in range(8):
            yb=1480+k*38;cv2.rectangle(bg,(px-20,yb),(px+20,yb+38),rgb((40,70,150)) if k%2 else rgb((246,240,230)),-1)
        cv2.rectangle(bg,(px-26,1470),(px+26,1486),rgb((90,60,40)),-1);cv2.rectangle(bg,(px-26,1770),(px+26,1790),rgb((60,44,40)),-1)
    yyi,xxi=np.mgrid[0:H,0:W];vig=(1-0.36*np.clip(((xxi-540)/760)**2+((yyi-900)/1300)**2,0,1))[...,None].astype(np.float32)
    return np.clip(bg*vig,0,255).astype(np.uint8)
BG=make_bg()
# su yansıması (statik kaynaktan, her karede dalgalandırılır)
SRC=cv2.flip(BG[WATER0-(WATER1-WATER0):WATER0],0)   # (300,W,3)
SRC=cv2.GaussianBlur(SRC,(0,0),sigmaX=3,sigmaY=6)
HH=WATER1-WATER0
YY,XX=np.mgrid[0:HH,0:W].astype(np.float32)
def water_fx(fr,t):
    dx=7*np.sin(YY/9.0+t*2.4)*(0.4+YY/HH)+3*np.sin(XX/37.0+t*1.7);dy=2*np.sin(XX/53.0+t*1.3)
    refl=cv2.remap(SRC,XX+dx,np.clip(YY+dy,0,HH-1),cv2.INTER_LINEAR)
    band=fr[WATER0:WATER1].astype(np.float32);u=(YY/HH)[...,None]
    mix=band*0.45+refl.astype(np.float32)*0.55
    fr[WATER0:WATER1]=np.clip(mix*(1-0.25*u),0,255).astype(np.uint8)
rng=np.random.RandomState(4)
GLIT=[(rng.uniform(420,960),rng.uniform(0,6.28),rng.uniform(1,3)) for _ in range(34)]
BIRD=[(rng.uniform(0,1),rng.uniform(220,640),rng.uniform(0.02,0.05),rng.uniform(20,36),rng.uniform(0,6)) for _ in range(6)]
LANT=[(rng.uniform(60,1020),rng.uniform(0,H),rng.uniform(60,120),rng.uniform(16,30),rng.uniform(0,6.28)) for _ in range(22)]
def gondola(fr,t):
    per=20.0;u=(t/per+0.15)%1;x=-260+u*(W+520);y=1540+4*math.sin(t*1.5)
    hull=np.array([(x-190,y-34),(x-120,y+14),(x+120,y+14),(x+190,y-46),(x+170,y-52),(x+110,y-6),(x-110,y-6),(x-176,y-50)],np.int32)
    ov=fr.copy();cv2.fillPoly(ov,[hull],rgb((26,18,30)),cv2.LINE_AA)
    cv2.rectangle(ov,(int(x-18),int(y-100)),(int(x+18),int(y-6)),rgb((190,40,50)),-1);cv2.rectangle(ov,(int(x-18),int(y-70)),(int(x+18),int(y-58)),rgb((250,240,230)),-1)
    cv2.circle(ov,(int(x),int(y-116)),16,rgb((240,200,170)),-1,cv2.LINE_AA);cv2.ellipse(ov,(int(x),int(y-126)),(24,8),0,0,360,rgb((200,50,50)),-1,cv2.LINE_AA)
    cv2.line(ov,(int(x+18),int(y-80)),(int(x+120),int(y+34)),rgb((70,46,36)),5,cv2.LINE_AA)
    cv2.ellipse(ov,(int(x+190),int(y-48)),(10,28),0,0,360,rgb((210,200,190)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.95,fr,0.05,0)
def bg_fx(fr,t):
    water_fx(fr,t)
    ov=fr.copy()
    for x,ph,sp in GLIT:
        yy=WATER0+20+((t*sp*14+ph*30)%(HH-40));a=0.5+0.5*math.sin(t*3+ph)
        cv2.line(ov,(int(x-20-yy*0.04),int(yy)),(int(x+20+yy*0.04),int(yy)),rgb((255,236,180)),2 if a>0.5 else 1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.6,fr,0.4,0)
    gondola(fr,t)
    ov=fr.copy()
    for x0,y0,sp,sz,ph in BIRD:
        x=((x0+sp*t)%1.2)*(W+200)-100;y=y0+16*math.sin(t*1.1+ph);f=math.sin(t*7+ph)*sz*0.5
        cv2.polylines(ov,[np.array([(x-sz,y-f),(x,y),(x+sz,y-f)],np.int32)],False,rgb((70,40,70)),3,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.9,fr,0.1,0)
def fg_fx(fr,t):
    ov=fr.copy()
    for x,y0,sp,r,ph in LANT:
        y=(y0-sp*t)%(H+120)-60;xx=x+math.sin(t*0.9+ph)*26
        cv2.ellipse(ov,(int(xx),int(y)),(int(r),int(r*1.25)),0,0,360,rgb((255,150,60)),-1,cv2.LINE_AA);cv2.ellipse(ov,(int(xx),int(y)),(int(r*0.55),int(r*0.8)),0,0,360,rgb((255,226,150)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.8,fr,0.2,0)
    gl=np.zeros((H//8,W//8,3),np.uint8)
    for x,y0,sp,r,ph in LANT:
        y=(y0-sp*t)%(H+120)-60;xx=x+math.sin(t*0.9+ph)*26;cv2.circle(gl,(int(xx/8),int(y/8)),int(r/3),rgb((255,140,40)),-1)
    gl=cv2.GaussianBlur(gl,(0,0),4);fr[:]=cv2.add(fr,cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR)//2)
# ------------- kartlar -------------
GEM=IM+'wm_Google_Gemini_icon_2025.png'
def fns():
    return [
     shot_card('GOOGLE GEMINI LIVE','gem_top.jpg',350,350,zoom=1.4,logo=(GEM,(84,84)),srct='Kaynak: blog.google',cover=(690,330),dur=4.0),
     shot_card('GEMINI LIVE DUPLEX 1','gem_hero.jpg',275,275,zoom=1.0,cover=(690,388),chips=[('16 Aralık',OR),('Google',CY)],srct='Kaynak: blog.google'),
     shot_card('İLK TAM ÇİFT YÖNLÜ','gem_fd.jpg',276,276,zoom=1.0,cover=(600,320),chips=[('Duplex: %88,4',GN),('GPT-Live-1: %80,1',GR)],srct='Kaynak: Full-Duplex-Bench v1.5 / blog.google'),
     logos_card('AYNI ANDA',[('wm_Microphone_icon.png','Dinliyor'),('wm_Camera_icon.png','Bakıyor'),('wm_Speaker_Icon.png','Konuşuyor')],srct='Kaynak: blog.google',sz=190,cy=300),
     shot_card('CANLI GÖRÜNTÜ TESTİ','gem_av.jpg',276,276,zoom=1.0,cover=(640,400),chips=[('Duplex 72,8',GN),('GPT-Realtime-2.1 47,1',GR)],srct='Kaynak: LiveAV-Bench / blog.google'),
     shot_card('GEMINI LIVE 1','gem_tau.jpg',300,300,zoom=1.0,ytop=70,cover=(640,330),logo=(GEM,(80,80)),chips=[('70+ dil',OR),('Görev başarısı %88',GN)],srct='Kaynak: Tau-Bench 3.0 Voice / blog.google'),
     hook_card('DİKKAT','İNGİLİZCE','AĞIRLIKLI',('kutu',150),c2=RD),
     shot_card("AI STUDIO'DA DENE",'gem_s2s.jpg',250,250,zoom=1.0,cover=(640,330),logo=(GEM,(80,80)),chips=[('Duplex: 1.',GN),('Live 1: 3.',CY)],srct='Kaynak: Artificial Analysis S2S / blog.google'),
     cta_card('NE SORUYORSUN?','YORUMA YAZ','en çok merak ettiğini yaz'),
     loop_card('SIRA','BEKLEMEZ',['mikro','robo','yildiz']),
    ]
GUEST={0:'mikro',1:'yildiz',2:'robo',3:'kutu',4:'kalem',5:'cip',6:'defter',7:'sunucu',8:'kus',9:'mikro'}
def bub(S):
    return [(0.55,1.95,'Yeni ses!'),(S[1][0]+0.2,S[1][0]+1.9,'Duplex 1'),(S[2][0]+0.2,S[2][0]+1.9,'Çift yönlü!'),(S[3][0]+0.3,S[3][0]+2.0,'Aynı anda!'),(S[4][0]+0.2,S[4][0]+1.9,'Göster!'),(S[5][0]+0.2,S[5][0]+1.9,'70+ dil!'),(S[6][0]+0.2,S[6][0]+1.8,'Şimdilik EN'),(S[7][0]+0.2,S[7][0]+1.9,'AI Studio!'),(S[8][0]+1.3,S[8][0]+2.8,'Yoruma yaz!'),(S[9][0]+0.2,S[9][0]+1.8,'Sıra yok!')]
TICKS=[(2,0.8,2200),(3,1.2,2400),(3,2.0,2800),(4,1.0,2000),(5,0.6,2400),(5,1.4,2800),(6,0.7,1800),(7,0.9,2200),(8,0.5,2400)]
