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
SHADOW=(26,16,6)
# ------------- Arşiv odası -------------
def make_bg():
    rng=np.random.RandomState(31)
    bg=vgrad([(0,(30,22,12)),(900,(64,46,24)),(1500,(48,34,18)),(1560,(70,44,20)),(1920,(30,18,8))])
    # tuğla-yeşil lambri duvar
    for yb in range(0,1560,60):cv2.line(bg,(0,yb),(W,yb),rgb((42,30,16)),2)
    # pencere (gece şehri)
    cv2.rectangle(bg,(330,140),(750,560),rgb((20,24,48)),-1)
    for _ in range(90):
        x=rng.randint(340,740);y=rng.randint(380,550);cv2.rectangle(bg,(x,y),(x+rng.randint(6,16),y+rng.randint(16,60)),rgb((rng.randint(160,255),rng.randint(140,220),90)),-1)
    for _ in range(40):cv2.circle(bg,(rng.randint(340,740),rng.randint(150,380)),2,rgb((240,240,255)),-1)
    cv2.rectangle(bg,(330,140),(750,560),rgb((90,60,30)),14);cv2.line(bg,(540,140),(540,560),rgb((90,60,30)),10);cv2.line(bg,(330,350),(750,350),rgb((90,60,30)),10)
    # dosya dolapları
    def cabinet(x0,y0,w,h,col):
        cv2.rectangle(bg,(x0,y0),(x0+w,y0+h),rgb(col),-1);cv2.rectangle(bg,(x0,y0),(x0+w,y0+h),rgb((20,14,8)),5)
        n=4;dh=h//n
        for i in range(n):
            yy=y0+i*dh;cv2.rectangle(bg,(x0+10,yy+10),(x0+w-10,yy+dh-8),tuple(int(v*0.85) for v in rgb(col)),-1);cv2.rectangle(bg,(x0+10,yy+10),(x0+w-10,yy+dh-8),rgb((20,14,8)),3)
            cv2.rectangle(bg,(x0+w//2-36,yy+dh//2-12),(x0+w//2+36,yy+dh//2+12),rgb((190,170,120)),-1);cv2.rectangle(bg,(x0+w//2-26,yy+22),(x0+w//2+26,yy+52),rgb((236,226,196)),-1)
    cols=[(60,88,70),(70,70,92),(96,72,56),(60,88,70),(84,62,60)]
    for i,x in enumerate(range(-10,330,170)):cabinet(x,620+(i%2)*40,166,860-(i%2)*40,cols[i%5])
    for i,x in enumerate(range(760,W+20,170)):cabinet(x,640-(i%2)*30,166,840+(i%2)*30,cols[(i+2)%5])
    # kutular (üst raf)
    for x in range(10,320,80):cv2.rectangle(bg,(x,520),(x+70,610),rgb((150,120,80)),-1);cv2.rectangle(bg,(x,520),(x+70,610),rgb((60,40,20)),3)
    # masa + banker lambası
    cv2.rectangle(bg,(0,1480),(W,1560),rgb((90,56,26)),-1);cv2.rectangle(bg,(0,1480),(W,1490),rgb((130,86,40)),-1)
    for yb in range(1560,H):
        u=(yb-1560)/(H-1560);bg[yb]=(np.array(rgb((92,58,28)))*(1-0.6*u)+np.array(rgb((34,20,10)))*(0.6*u)).astype(np.uint8)
    for x in range(0,W,150):cv2.line(bg,(x,1560),(x-100+int(0.3*x),H),rgb((60,36,18)),3)
    # lamba
    cv2.rectangle(bg,(150,1440),(240,1480),rgb((20,70,50)),-1);cv2.line(bg,(195,1440),(195,1330),rgb((190,160,60)),8);cv2.ellipse(bg,(230,1320),(90,36),-12,180,360,rgb((24,110,70)),-1,cv2.LINE_AA)
    return vignette(bg,0.5)
BG=make_bg()
rng=np.random.RandomState(4)
PAP=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(20,70),rng.uniform(0,6.28),rng.uniform(40,100)) for _ in range(14)]
DUST=[(rng.uniform(0,W),rng.uniform(300,1500),rng.uniform(0.4,1.4),rng.uniform(0,6.28)) for _ in range(50)]
def bg_fx(fr,t):
    f=0.85+0.15*math.sin(t*5.0)*math.sin(t*1.3)
    ov=np.zeros_like(fr);cv2.circle(ov,(230,1340),int(420*f),rgb((255,190,80)),-1,cv2.LINE_AA)
    gl=cv2.GaussianBlur(cv2.resize(ov,(W//6,H//6)),(0,0),12);fr[:]=cv2.add(fr,cv2.resize(gl,(W,H))//2)
    ov=fr.copy();cv2.fillPoly(ov,[np.array([(400,560),(700,560),(980,1500),(100,1500)],np.int32)],rgb((255,220,150)),cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.06,fr,0.94,0)
def fg_fx(fr,t):
    ov=fr.copy()
    for x,y,s,ph,sp in PAP:
        yy=(y+sp*t)%(H+120)-60;xx=x+60*math.sin(t*0.7+ph);a=math.radians(30*math.sin(t*1.5+ph))
        c,sn=math.cos(a),math.sin(a);p=np.array([(-s*0.5,-s*0.7),(s*0.5,-s*0.7),(s*0.5,s*0.7),(-s*0.5,s*0.7)])
        q=np.array([(xx+px*c-py*sn,yy+px*sn+py*c) for px,py in p],np.int32);cv2.fillPoly(ov,[q],rgb((244,238,214)),cv2.LINE_AA);cv2.polylines(ov,[q],True,rgb((120,100,70)),2,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.55,fr,0.45,0)
    ov=fr.copy()
    for x,y,sp,ph in DUST:
        yy=(y-sp*30*t)%1200+300;xx=x+25*math.sin(t*0.8+ph);cv2.circle(ov,(int(xx),int(yy)),int(3+2*math.sin(t*2+ph)),rgb((255,236,190)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.7,fr,0.3,0)
# ------------- kartlar -------------
CLA=IM+'wm_Claude_AI_symbol.png';GH=IM+'gh.png'
def fns():
    return [
     hook_card('OFİS YOK','DOSYA','YİNE DE OLUR',('sunucu',150),logo=(GH,(120,120))),
     shot_card('OFFICECLI','oc_word1.jpg',231,231,zoom=1.0,cover=(690,360),logo=(GH,(80,80)),chips=[('Word',OR),('Excel',CY),('PowerPoint',GN)],srct='Kaynak: GitHub, iOfficeAI/OfficeCLI'),
     logos_card('OKUR, DEĞİŞTİRİR, YAPAR',[('logo_wd.png','Word'),('logo_xl.png','Excel'),('logo_pp.png','PowerPoint')],sub='Office kurulu olmadan',srct='Kaynak: GitHub, iOfficeAI/OfficeCLI',sz=190,cy=300),
     num_card('FORMÜL FONKSİYONU',350,lambda v:'%d+'%round(v),'Excel formül motoru içinde','',srct='Kaynak: GitHub, iOfficeAI/OfficeCLI',char=('kalem',110,CW-90,520),logo=(GH,(100,100)),big=150),
     shot_card('KENDİ KONTROL EDİYOR','oc_first-ppt-aionui.jpg',223,223,zoom=1.0,cover=(690,360),chips=[('Görsele çevirir',OR),('HTML / PNG',CY)],srct='Kaynak: GitHub, iOfficeAI/OfficeCLI'),
     logos_card('LİSANS VE YILDIZ',[('wm_Apache_Feather_Logo.png','Apache 2.0'),('gh.png','32 bin yıldız'),('wm_Claude_AI_symbol.png','MCP sunucusu')],srct='Kaynak: GitHub, iOfficeAI/OfficeCLI',sz=190,cy=300),
     cta_card('HANGİ DOSYAYI?','YORUMA YAZ','sonra denediğini anlat'),
     loop_card('DOSYAYI','YAPTIR',['sunucu','kalem','robo']),
    ]
GUEST={0:'sunucu',1:'robo',2:'kalem',3:'defter',4:'cip',5:'yildiz',6:'kutu',7:'sunucu'}
def bub(S):
    t=['Ofis yok!','OfficeCLI!','Üç dosya!','350+!','Kendi bakıyor!','Apaçi!','Yoruma yaz!','Gönder!']
    out=[(0.55,1.95,t[0])]
    for i in range(1,8):out.append((S[i][0]+(1.2 if i==6 else 0.2),S[i][0]+(2.7 if i==6 else 1.9),t[i]))
    return out
TICKS=[(2,0.8,2200),(3,1.2,2400),(4,1.0,2800),(5,0.8,2000)]
