import math,numpy as np,cv2
from sent import SENT
import lib as L
from lib import *
W,H=1080,1920
def rgb(c):return (c[2],c[1],c[0])
SHADOW=(34,20,12)
FLOOR0=1560
# ------------- Kafe içi -------------
def make_bg():
    rng=np.random.RandomState(41)
    bg=np.zeros((H,W,3),np.uint8);bg[:]=rgb((150,96,72))
    # tuğla duvar
    for r,yb in enumerate(range(0,FLOOR0,46)):
        off=0 if r%2==0 else 62
        for x in range(-124+off,W,124):
            base=(150+rng.randint(-14,14),88+rng.randint(-10,10),66+rng.randint(-8,8));cv2.rectangle(bg,(x,yb),(x+120,yb+42),rgb(base),-1)
    # büyük pencere (şehir akşam)
    x0,y0,x1,y1=130,360,950,1080
    for yy in range(y0,y1):
        u=(yy-y0)/(y1-y0);cv2.line(bg,(x0,yy),(x1,yy),tuple(int(rgb((50,60,120))[k]*(1-u)+rgb((250,150,110))[k]*u) for k in range(3)),1)
    for x in range(x0+20,x1-20,60):cv2.rectangle(bg,(x,int(y1-90-60*abs(math.sin(x*0.05))),),(x+50,y1),rgb((36,40,80)),-1)
    for x in range(x0+24,x1-20,60):
        for yy in range(y1-80,y1-10,24):
            if rng.rand()<0.5:cv2.rectangle(bg,(x,yy),(x+10,yy+12),rgb((255,220,130)),-1)
    cv2.rectangle(bg,(x0,y0),(x1,y1),rgb((46,30,24)),22);cv2.line(bg,((x0+x1)//2,y0),((x0+x1)//2,y1),rgb((46,30,24)),14);cv2.line(bg,(x0,(y0+y1)//2),(x1,(y0+y1)//2),rgb((46,30,24)),14)
    cv2.rectangle(bg,(x0-30,y1),(x1+30,y1+30),rgb((88,56,40)),-1)
    # rafın üstü: saksı + fincan
    for sx,col in [(200,(80,160,90)),(430,(240,236,226)),(700,(210,120,90)),(880,(80,160,90))]:
        cv2.rectangle(bg,(sx-40,y1-60),(sx+40,y1),rgb((190,96,70)),-1)
        for k in range(7):cv2.ellipse(bg,(sx+int(rng.normal(0,18)),y1-100-k*5),(20,40),int(rng.randint(-40,40)),0,360,rgb(col),-1,cv2.LINE_AA)
    # raflar (üstte)
    for yb in (150,260):
        cv2.rectangle(bg,(60,yb),(1020,yb+20),rgb((92,58,40)),-1)
        for k in range(11):
            cx=100+k*86;col=[(240,236,226),(80,140,170),(200,80,70),(250,200,90)][k%4]
            cv2.rectangle(bg,(cx-24,yb-54),(cx+24,yb),rgb(col),-1);cv2.ellipse(bg,(cx+34,yb-28),(12,14),0,-90,90,rgb(col),5,cv2.LINE_AA)
    # tezgâh altı ahşap zemin
    for yb in range(FLOOR0,H):
        u=(yb-FLOOR0)/(H-FLOOR0);bg[yb]=(np.array(rgb((178,120,74)))*(1-0.4*u)+np.array(rgb((100,62,40)))*(0.4*u)).astype(np.uint8)
    cv2.line(bg,(0,FLOOR0),(W,FLOOR0),rgb((70,44,30)),8)
    for x in range(-60,W+60,120):cv2.line(bg,(x,FLOOR0),(int(540+(x-540)*1.7),H),rgb((120,78,50)),2,cv2.LINE_AA)
    # sandalye ve masa kenarları
    cv2.rectangle(bg,(850,1600),(1100,1640),rgb((70,44,34)),-1);cv2.rectangle(bg,(880,1640),(900,1800),rgb((70,44,34)),-1);cv2.rectangle(bg,(1040,1640),(1060,1800),rgb((70,44,34)),-1)
    for cx in (120,):
        cv2.ellipse(bg,(cx,1620),(60,16),0,0,360,rgb((240,236,226)),-1,cv2.LINE_AA);cv2.rectangle(bg,(cx-50,1560),(cx+50,1620),rgb((240,236,226)),-1);cv2.ellipse(bg,(cx,1560),(50,12),0,0,360,rgb((70,40,30)),-1,cv2.LINE_AA)
    yyi,xxi=np.mgrid[0:H,0:W];vig=(1-0.42*np.clip(((xxi-540)/760)**2+((yyi-900)/1250)**2,0,1))[...,None].astype(np.float32)
    return np.clip(bg*vig,0,255).astype(np.uint8)
BG=make_bg()
rng=np.random.RandomState(9)
LAMP=[(190,520,70),(540,380,90),(890,560,70)]
STEAM=[(rng.uniform(80,180),rng.uniform(0,6.28),rng.uniform(0.5,1.3)) for _ in range(9)]
RAIN=[(rng.uniform(150,930),rng.uniform(380,1060),rng.uniform(500,900)) for _ in range(34)]
def bg_fx(fr,t):
    # pencere dışında yağmur
    ov=fr.copy()
    for x,y0,sp in RAIN:
        y=380+((y0-380+sp*t)%680);cv2.line(ov,(int(x),int(y)),(int(x-5),int(y+22)),rgb((190,210,255)),2,cv2.LINE_AA)
    m=np.zeros((H,W),np.uint8);cv2.rectangle(m,(152,382),(928,1058),255,-1);cv2.rectangle(m,(526,382),(554,1058),0,-1);cv2.rectangle(m,(152,712),(928,728),0,-1)
    fr[m>0]=cv2.addWeighted(ov,0.8,fr,0.2,0)[m>0]
    # sarkıt lambalar
    ov=fr.copy()
    for i,(x,y,r) in enumerate(LAMP):
        sw=math.sin(t*0.9+i)*8;xx=int(x+sw)
        cv2.line(ov,(xx,0),(xx,y-r//2),rgb((30,20,16)),4);cv2.ellipse(ov,(xx,y),(r,int(r*0.6)),0,180,360,rgb((40,30,26)),-1,cv2.LINE_AA)
        a=0.7+0.3*math.sin(t*2.2+i*1.7);cv2.ellipse(ov,(xx,y+6),(int(r*0.8),int(r*0.3)),0,0,180,rgb((255,int(220*a),130)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.95,fr,0.05,0)
    gl=cv2.GaussianBlur(cv2.resize(ov,(W//6,H//6)),(0,0),6);fr[:]=cv2.add(fr,cv2.resize(gl,(W,H))//7)
    # buhar
    ov=fr.copy()
    for k,(x,ph,sp) in enumerate(STEAM):
        for j in range(5):
            u=((t*sp*0.4+j/5.0+ph)%1);yy=1560-u*220;xx=120+(k%3-1)*14+14*math.sin(u*6+ph+j)
            cv2.circle(ov,(int(xx),int(yy)),int(8+u*18),(240,240,240),-1,cv2.LINE_AA)
    ov=cv2.GaussianBlur(ov,(0,0),7);fr[:]=cv2.addWeighted(ov,0.22,fr,0.78,0)
def fg_fx(fr,t):
    # sıcak toz parçacıkları
    ov=fr.copy()
    for i in range(18):
        x=(i*97+40*math.sin(t*0.6+i))%W;y=(i*211-30*t*(1+i%3))%H
        cv2.circle(ov,(int(x),int(y)),int(3+i%4),rgb((255,220,150)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.55,fr,0.45,0)
# ------------- kartlar -------------
CLA=IM+'wm_Claude_AI_symbol.png'
def fns():
    return [
     hook_card('KLAVYE YOK','KONUŞ','YAZILSIN',('mikro',150),logo=(CLA,(130,130))),
     shot_card('CLAUDE QUICK WRITE','cl_top.jpg',330,330,zoom=1.5,logo=(CLA,(80,80)),chips=[('17 Aralık',OR),('Anthropic',CY),('Beta',GN)],srct='Kaynak: claude.com',cover=(690,310),dur=4.0),
     shot_card('BAS, TUT, KONUŞ','cl_bar.jpg',125,125,zoom=1.0,cover=(620,350),chips=[('Kısayola bas',OR),('Konuş',CY)],srct='Kaynak: claude.com'),
     shot_card('CLAUDE YAZSIN','cl_text.jpg',470,470,zoom=1.25,cover=(680,330),chips=[('Cevabı yazar',OR),('Metni düzeltir',GN)],srct='Kaynak: claude.com'),
     logos_card('HER MASAÜSTÜNDE',[('wm_Apple_logo_black.png','Mac'),('win.png','Windows'),('tux.png','Linux')],sub='ücretsiz planda da var',srct='Kaynak: claude.com',sz=190,cy=300),
     num_card('DİKTE DİLİ',60,lambda v:'%d dil'%round(v),'önceden 23 dildi','sesli mod: 15 → 50 dil',srct='Kaynak: claude.com',char=('yildiz',115,CW-90,520),logo=(CLA,(100,100))),
     shot_card('SESLİ SOHBET','cl_lang.jpg',265,265,zoom=1.35,cover=(680,330),chips=[('50 dil',OR),('Beta',RD)],srct='Kaynak: claude.com'),
     shot_card('CANLI ÇEVİRİ','cl_lang.jpg',715,715,zoom=1.15,cover=(660,340),chips=[('iPhone + Android',OR),('Ücretli plan',CY)],srct='Kaynak: claude.com'),
     cta_card('NEREDE DENERDİN?','YORUMA YAZ','en çok merak ettiğini yaz'),
     loop_card('KONUŞ','YAZILSIN',['mikro','robo','yildiz']),
    ]
GUEST={0:'mikro',1:'defter',2:'cip',3:'kalem',4:'sunucu',5:'kutu',6:'yildiz',7:'robo',8:'kus',9:'mikro'}
def bub(S):
    return [(0.55,1.95,'Konuş yeter!'),(S[1][0]+0.2,S[1][0]+1.9,'Quick Write'),(S[2][0]+0.2,S[2][0]+1.9,'Bas ve konuş!'),(S[3][0]+0.3,S[3][0]+2.0,'Claude yazar!'),(S[4][0]+0.2,S[4][0]+1.9,'Üç sistem!'),(S[5][0]+0.2,S[5][0]+1.9,'60 dil!'),(S[6][0]+0.2,S[6][0]+1.9,'50 dil!'),(S[7][0]+0.2,S[7][0]+1.9,'Canlı çeviri!'),(S[8][0]+1.3,S[8][0]+2.7,'Yoruma yaz!'),(S[9][0]+0.2,S[9][0]+1.8,'Konuş yeter!')]
TICKS=[(2,0.8,2200),(3,1.2,2400),(3,2.0,2800),(4,1.0,2000),(5,0.6,2400),(6,0.7,2800),(7,0.9,2200),(8,0.5,2400)]
