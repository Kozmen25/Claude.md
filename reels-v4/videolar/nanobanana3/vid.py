import math,numpy as np,cv2
from sent import SENT
import lib as L
from lib import *
W,H=1080,1920
def rgb(c):return (c[2],c[1],c[0])
SHADOW=(20,14,36)
# ------------- Grafiti sokağı, alacakaranlık -------------
def make_bg():
    rng=np.random.RandomState(21)
    y=np.arange(H,dtype=np.float32);bg=np.zeros((H,W,3),np.float32)
    stops=[(0,(40,30,84)),(260,(130,64,128)),(420,(246,128,110))]
    for c in range(3):bg[...,c]=np.interp(y,[s[0] for s in stops],[rgb(s[1])[c] for s in stops])[:,None]
    bg=np.clip(bg,0,255).astype(np.uint8)
    # tuğla duvar
    WALL0=330;FLOOR0=1560
    for r,yb in enumerate(range(WALL0,FLOOR0,44)):
        off=0 if r%2==0 else 60
        for x in range(-120+off,W,120):
            base=np.array(rgb((132+rng.randint(-14,14),56+rng.randint(-10,10),48+rng.randint(-8,8))))
            cv2.rectangle(bg,(x,yb),(x+116,yb+40),tuple(int(v) for v in base),-1)
    for yb in range(WALL0,FLOOR0,44):cv2.line(bg,(0,yb),(W,yb),rgb((70,30,34)),3)
    # grafiti: renkli blok yazılar, yıldız, spiral, damla
    def blob(cx,cy,w,h,col,ang=0):cv2.ellipse(bg,(cx,cy),(w,h),ang,0,360,rgb(col),-1,cv2.LINE_AA)
    pal=[(255,64,120),(40,220,230),(255,214,40),(110,230,90),(150,90,255),(255,140,40)]
    for i in range(16):
        cx=rng.randint(40,W-40);cy=rng.randint(480,1500);col=pal[i%6]
        ov=bg.copy();blob(cx,cy,rng.randint(60,170),rng.randint(40,110),col,rng.randint(0,180))
        for k in range(5):blob(cx+rng.randint(-120,120),cy+rng.randint(-80,80),rng.randint(20,70),rng.randint(16,46),pal[(i+k+1)%6],rng.randint(0,180))
        bg=cv2.addWeighted(ov,0.35,bg,0.65,0) if False else cv2.addWeighted(bg,0.3,ov,0.7,0)
    # çerçeveli büyük "mural" panoları
    for (x0,y0,x1,y1,c1,c2) in [(60,560,420,980,(255,64,120),(255,214,40)),(640,700,1020,1180,(40,220,230),(150,90,255)),(120,1180,500,1500,(110,230,90),(255,140,40))]:
        for yy in range(y0,y1):
            u=(yy-y0)/(y1-y0);cv2.line(bg,(x0,yy),(x1,yy),tuple(int(rgb(c1)[k]*(1-u)+rgb(c2)[k]*u) for k in range(3)),1)
        cv2.rectangle(bg,(x0,y0),(x1,y1),rgb((250,248,240)),8)
        cx=(x0+x1)//2;cy=(y0+y1)//2
        cv2.circle(bg,(cx,cy),int((x1-x0)*0.22),rgb((250,248,240)),10,cv2.LINE_AA)
        pts=np.array([(cx+int(math.cos(a)*(x1-x0)*(0.1 if k%2 else 0.3)),cy+int(math.sin(a)*(x1-x0)*(0.1 if k%2 else 0.3))) for k,a in enumerate(np.linspace(0,2*math.pi,11)[:-1]-1.57)],np.int32)
        cv2.polylines(bg,[pts],True,rgb((20,20,40)),8,cv2.LINE_AA)
    # sprey damlaları
    for _ in range(26):
        x=rng.randint(30,W-30);y0=rng.randint(500,1400);ln=rng.randint(40,150);col=pal[rng.randint(0,6)]
        cv2.line(bg,(x,y0),(x,y0+ln),rgb(col),5,cv2.LINE_AA);cv2.circle(bg,(x,y0+ln),6,rgb(col),-1,cv2.LINE_AA)
    # çatı çizgisi + gökyüzü kenarı
    cv2.rectangle(bg,(0,WALL0-28),(W,WALL0),rgb((60,30,40)),-1)
    # kaldırım taşı zemin
    for yb in range(FLOOR0,H):
        u=(yb-FLOOR0)/(H-FLOOR0);bg[yb]=(np.array(rgb((112,96,120)))*(1-0.5*u)+np.array(rgb((50,38,66)))*(0.5*u)).astype(np.uint8)
    cv2.line(bg,(0,FLOOR0),(W,FLOOR0),rgb((40,28,46)),6)
    for k in range(1,11):
        yb=int(FLOOR0+(H-FLOOR0)*(k/10.0)**1.4);cv2.line(bg,(0,yb),(W,yb),rgb((80,66,92)),2,cv2.LINE_AA)
    for x in range(-900,2000,170):cv2.line(bg,(int(540+(x-540)*0.45),FLOOR0),(x,H),rgb((80,66,92)),2,cv2.LINE_AA)
    # boya kutuları ve sprey kutusu
    for px,col in [(120,(255,64,120)),(960,(40,220,230))]:
        cv2.rectangle(bg,(px-30,1620),(px+30,1710),rgb((236,236,240)),-1);cv2.rectangle(bg,(px-30,1620),(px+30,1650),rgb(col),-1);cv2.rectangle(bg,(px-14,1600),(px+14,1620),rgb((90,90,100)),-1)
    yyi,xxi=np.mgrid[0:H,0:W];vig=(1-0.4*np.clip(((xxi-540)/780)**2+((yyi-900)/1250)**2,0,1))[...,None].astype(np.float32)
    return np.clip(bg*vig,0,255).astype(np.uint8)
BG=make_bg()
rng=np.random.RandomState(7)
BULB=[(60+i*95,300+int(70*math.sin(math.pi*(i%6)/5.0))) for i in range(12)]
DROP=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(120,260),rng.uniform(7,17),rng.randint(0,6)) for _ in range(30)]
pal=[(255,64,120),(40,220,230),(255,214,40),(110,230,90),(150,90,255),(255,140,40)]
def bg_fx(fr,t):
    # sallanan ışık zinciri
    for k in range(2):
        pts=np.array([(x,int(250+k*60+60*math.sin(math.pi*x/W*2)+10*math.sin(t*1.5+x*0.01))) for x in range(0,W+20,20)],np.int32)
        cv2.polylines(fr,[pts],False,rgb((30,20,40)),3,cv2.LINE_AA)
    ov=fr.copy()
    for i,(x,y) in enumerate(BULB):
        a=0.55+0.45*math.sin(t*3.0+i*0.9);yy=int(y+10*math.sin(t*1.5+x*0.01))
        cv2.circle(ov,(x,yy),16,rgb(pal[i%6]),-1,cv2.LINE_AA);cv2.circle(ov,(x,yy),7,rgb((255,250,230)),-1,cv2.LINE_AA)
        cv2.circle(ov,(x,yy),34,rgb(pal[i%6]),2 if a>0.6 else 1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.85,fr,0.15,0)
    gl=cv2.GaussianBlur(cv2.resize(ov,(W//6,H//6)),(0,0),5);fr[:]=cv2.add(fr,cv2.resize(gl,(W,H))//5)
def fg_fx(fr,t):
    ov=fr.copy()
    for x,y0,sp,r,ci in DROP:
        y=(y0+sp*t)%(H+80)-40;xx=x+14*math.sin(t*1.1+ci)
        cv2.ellipse(ov,(int(xx),int(y)),(int(r*0.8),int(r*1.5)),0,0,360,rgb(pal[ci]),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.75,fr,0.25,0)
# ------------- kartlar -------------
GEM=IM+'wm_Google_Gemini_icon_2025.png'
def fns():
    return [
     hook_card('GOOGLE','NANO BANANA 3','TEK ŞEYİ DEĞİŞTİR',('robo',150),logo=(IM+'wm_Google_Gemini_logo.png',(220,80))),
     shot_card('NANO BANANA 3','nb_top.jpg',360,360,zoom=1.4,logo=(GEM,(84,84)),chips=[('8 Aralık',OR),('Google',CY),('Resim modeli',GN)],srct='Kaynak: blog.google',cover=(690,310),dur=4.0),
     code_card('DOKUN YA DA TARİF ET',['> gömleği kırmızı yap','> sadece o değişir','> gerisine dokunmaz'],chiptxt='Seçili nesne değişir',srct='Kaynak: blog.google',logo=(GEM,(90,90)),char=None),
     code_card('KATMANLARA AYIR',['[1] arka plan','[2] nesneler','[3] yazı'],col=CY,chiptxt='Gizli yerleri doldurur',srct='Kaynak: blog.google',logo=(GEM,(90,90))),
     shot_card('ŞEFFAF ARKA PLAN','nb_stick.jpg',540,540,zoom=1.15,cover=(660,330),chips=[('Çıkartma',OR),('İkon',GN)],srct='Kaynak: blog.google'),
     shot_card('HEX KODU + YAZI TİPİ','nb_brand.jpg',210,210,zoom=1.0,cover=(660,370),chips=[('#HEX rengi',OR),('Yazı tipi adı',CY)],srct='Kaynak: blog.google'),
     num_card('YÜKSELTME',8,lambda v:'%dK'%round(v),'1K ve 2K doğrudan üretim','4K ve 8K yükseltme',srct='Kaynak: blog.google',char=('kalem',110,CW-90,520),logo=(GEM,(100,100))),
     shot_card('HERKESE ÜCRETSİZ','nb_try.jpg',660,660,zoom=1.25,cover=(660,330),chips=[('Gemini',OR),('Google Arama',CY)],srct='Kaynak: blog.google'),
     cta_card('NEYİ DEĞİŞTİRİRDİN?','YORUMA YAZ','en çok merak ettiğini yaz'),
     loop_card('TEK PARÇA','DEĞİL',['kalem','robo','cip']),
    ]
GUEST={0:'robo',1:'kalem',2:'yildiz',3:'defter',4:'cip',5:'kutu',6:'sunucu',7:'mikro',8:'kus',9:'robo'}
def bub(S):
    return [(0.55,1.95,'Yeni model!'),(S[1][0]+0.2,S[1][0]+1.9,'Nano Banana 3'),(S[2][0]+0.2,S[2][0]+1.9,'Sadece o!'),(S[3][0]+0.3,S[3][0]+2.0,'Katman katman!'),(S[4][0]+0.2,S[4][0]+1.9,'Şeffaf!'),(S[5][0]+0.2,S[5][0]+1.9,'Hex kodu!'),(S[6][0]+0.2,S[6][0]+1.9,'8K!'),(S[7][0]+0.2,S[7][0]+1.9,'Bedava!'),(S[8][0]+1.3,S[8][0]+2.8,'Yoruma yaz!'),(S[9][0]+0.2,S[9][0]+1.8,'Parça parça')]
TICKS=[(2,0.8,2200),(3,1.2,2400),(3,2.0,2800),(4,1.0,2000),(5,0.6,2400),(6,0.7,2800),(7,0.9,2200),(8,0.5,2400)]
