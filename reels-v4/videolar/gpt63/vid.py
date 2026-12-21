import math,numpy as np,cv2
from sent import SENT
import lib as L
from lib import *
W,H=1080,1920
def rgb(c):return (c[2],c[1],c[0])
SHADOW=(20,40,50)
# ---------------- Okyanus tabanı (su altı) ----------------
def make_bg():
    rng=np.random.RandomState(7)
    y=np.arange(H,dtype=np.float32);bg=np.zeros((H,W,3),np.float32)
    stops=[(0,(70,190,215)),(500,(26,130,175)),(1000,(14,84,138)),(1500,(8,52,102)),(H,(6,34,74))]
    xs=[s[0] for s in stops]
    for c in range(3):bg[...,c]=np.interp(y,xs,[rgb(s[1])[c] for s in stops])[:,None]
    bg=np.clip(bg,0,255).astype(np.uint8)
    # uzak kayalar / mercan silueti
    far=bg.copy()
    for x0,w,h in [(-40,260,420),(180,300,300),(640,340,360),(860,300,520),(420,240,220)]:
        pts=np.array([(x0,1700),(x0+w*0.15,1700-h*0.7),(x0+w*0.4,1700-h),(x0+w*0.75,1700-h*0.6),(x0+w,1700)],np.int32)
        cv2.fillPoly(far,[pts],rgb((10,62,112)))
    far=cv2.GaussianBlur(far,(0,0),9);bg=cv2.addWeighted(bg,0.35,far,0.65,0)
    # kum zemin
    base=1640;yy=np.arange(base-30,H)
    top=base+14*np.sin(np.arange(W)/70.0)+8*np.sin(np.arange(W)/23.0)
    sand=np.zeros((H,W,3),np.float32)
    for c in range(3):sand[...,c]=np.interp(np.arange(H),[base-30,1800,H],[rgb((200,176,124))[c],rgb((150,128,92))[c],rgb((96,80,64))[c]])[:,None]
    mask=(np.arange(H)[:,None]>=top[None,:])
    bg=np.where(mask[...,None],sand,bg.astype(np.float32))
    bg=np.clip(bg,0,255).astype(np.uint8)
    # kum dalgaları
    for k in range(9):
        yb=1700+k*26;xs_=np.arange(0,W,6);ys=yb+6*np.sin(xs_/60.0+k)
        cv2.polylines(bg,[np.stack([xs_,ys],1).astype(np.int32)],False,rgb((226,204,152)) if k%2 else rgb((120,100,74)),2,cv2.LINE_AA)
    # mercanlar
    def coral(x,y0,hh,col,n=5,sp=40):
        for i in range(n):
            a=-math.pi/2+(i-(n-1)/2)*0.38;ln=hh*(0.65+0.35*rng.rand());px,py=x,y0
            for seg in range(3):
                nx=px+math.cos(a)*ln/3;ny=py+math.sin(a)*ln/3
                cv2.line(bg,(int(px),int(py)),(int(nx),int(ny)),rgb(col),max(6,int(16-seg*4)),cv2.LINE_AA);px,py=nx,ny;a+=rng.uniform(-0.4,0.4)
            cv2.circle(bg,(int(px),int(py)),9,rgb((255,210,200)),-1,cv2.LINE_AA)
    coral(70,1700,260,(255,110,130),6);coral(190,1730,180,(255,150,70),5);coral(1000,1700,300,(190,90,230),6);coral(900,1735,170,(255,110,130),4)
    # kayalar
    for cx,cy,rx,ry,col in [(1020,1790,150,90,(70,76,92)),(960,1830,110,70,(90,96,112)),(40,1820,130,80,(70,76,92)),(560,1900,160,50,(110,96,74))]:
        cv2.ellipse(bg,(cx,cy),(rx,ry),0,0,360,rgb(col),-1,cv2.LINE_AA);cv2.ellipse(bg,(cx-rx//4,cy-ry//3),(rx//2,ry//3),0,0,360,rgb(tuple(min(255,v+26) for v in col)),-1,cv2.LINE_AA)
    # deniz yıldızı + kabuk
    for x,y,r,col in [(300,1845,34,(255,140,60)),(730,1870,28,(255,170,90))]:
        pts=[(x+(r if i%2==0 else r*0.45)*math.cos(math.pi/2+i*math.pi/5),y-(r if i%2==0 else r*0.45)*math.sin(math.pi/2+i*math.pi/5)) for i in range(10)]
        cv2.fillPoly(bg,[np.array(pts,np.int32)],rgb(col),cv2.LINE_AA)
    yyi,xxi=np.mgrid[0:H,0:W];vig=(1-0.40*np.clip(((xxi-540)/760)**2+((yyi-900)/1300)**2,0,1))[...,None].astype(np.float32)
    return np.clip(bg*vig,0,255).astype(np.uint8)
BG=make_bg()
# ışık huzmeleri (statik, hareketle kaydırılır)
def make_rays():
    ray=np.zeros((H,W),np.float32)
    for x,w,a in [(120,120,1),(330,90,0.8),(560,150,1.0),(800,100,0.8),(980,130,0.9)]:
        pts=np.array([(x-w*0.3,0),(x+w*0.3,0),(x+w*2.2,1500),(x-w*1.6,1500)],np.int32);cv2.fillPoly(ray,[pts],a*255)
    ray=cv2.GaussianBlur(cv2.resize(ray,(W//4,H//4)),(0,0),10);ray=cv2.resize(ray,(W,H))
    fade=np.clip(1-np.arange(H)/1500.0,0,1)[:,None]**1.2
    return (ray*fade/255.0).astype(np.float32)
RAYS=make_rays();RAYC=np.array([0.55,0.5,0.15],np.float32)*255*0.45
rng=np.random.RandomState(3)
# denizaltı bitkileri
KELP=[(rng.uniform(20,150) if i<4 else rng.uniform(930,1060),1710+rng.randint(-10,30),rng.uniform(330,640),rng.uniform(0,6.28),rng.uniform(0.7,1.2)) for i in range(8)]
FISH=[(rng.uniform(0,1),rng.uniform(260,1500),rng.uniform(0.04,0.11)*(1 if i%2 else -1),rng.uniform(28,60),[(255,150,40),(80,190,255),(255,220,70),(255,120,160)][i%4],rng.uniform(0,6)) for i in range(9)]
BUBS=[(rng.uniform(40,1040),rng.uniform(0,H),rng.uniform(90,260),rng.uniform(5,22),rng.uniform(0,6.28)) for _ in range(55)]
SNOW=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(12,40),rng.uniform(1,3)) for _ in range(70)]
def bg_fx(fr,t):
    # ışık huzmeleri
    sh=int(22*math.sin(t*0.5));M=np.float32([[1,0,sh],[0,1,0]]);r=cv2.warpAffine(RAYS,M,(W,H))
    g=(0.75+0.25*math.sin(t*1.3))*r
    add=(g[...,None]*RAYC[None,None,:]).astype(np.uint8);fr[:]=cv2.add(fr,add[...,[2,1,0]] if False else add)
    # balıklar
    ov=fr.copy()
    for x0,y0,sp,sz,col,ph in FISH:
        x=((x0+sp*t*(1 if sp>0 else 1))%1.3)*(W+300)-150 if sp>0 else W+150-((x0-sp*t)%1.3)*(W+300)
        y=y0+22*math.sin(t*1.7+ph);d=1 if sp>0 else -1
        body=np.array([(x+d*sz,y),(x,y-sz*0.42),(x-d*sz*0.9,y),(x,y+sz*0.42)],np.int32)
        wag=math.sin(t*9+ph)*sz*0.25
        tail=np.array([(x-d*sz*0.8,y),(x-d*sz*1.45,y-sz*0.42+wag),(x-d*sz*1.45,y+sz*0.42+wag)],np.int32)
        cv2.fillPoly(ov,[tail],rgb(col),cv2.LINE_AA);cv2.fillPoly(ov,[body],rgb(col),cv2.LINE_AA)
        cv2.circle(ov,(int(x+d*sz*0.55),int(y-sz*0.08)),max(2,int(sz*0.07)),(255,255,255),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.85,fr,0.15,0)
    # yosunlar
    ov=fr.copy()
    for x,yb,hh,ph,sc in KELP:
        pts=[]
        for k in range(14):
            u=k/13;pts.append((x+math.sin(t*1.4*sc+ph+u*2.4)*38*u,yb-hh*u))
        cv2.polylines(ov,[np.array(pts,np.int32)],False,rgb((30,160,90)),14,cv2.LINE_AA)
        cv2.polylines(ov,[np.array([(a+8,b) for a,b in pts],np.int32)],False,rgb((70,200,120)),5,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.9,fr,0.1,0)
def fg_fx(fr,t):
    ov=fr.copy()
    for x,y0,sp,r,ph in BUBS:
        y=(y0-sp*t)%(H+80)-40;xx=x+math.sin(t*1.6+ph)*14
        c=(int(xx),int(y));cv2.circle(ov,c,int(r),(255,240,225),max(1,int(r/8)),cv2.LINE_AA)
        cv2.circle(ov,(c[0]-int(r*0.35),c[1]-int(r*0.35)),max(1,int(r*0.2)),(255,255,255),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.55,fr,0.45,0)
    ov=fr.copy()
    for x,y0,sp,r in SNOW:
        y=(y0-sp*t*0.5)%H;cv2.circle(ov,(int((x+math.sin(t+y0)*12)%W),int(y)),int(r),(215,235,235),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.35,fr,0.65,0)
# ---------------- kartlar ----------------
OAI=IM+'wm_OpenAI_logo_2025_symbol.png';CG=IM+'wm_ChatGPT_logo.png'
def fns():
    return [
     shot_card('GPT-6.3 ASTRA GELDİ','gpt_hero.jpg',330,330,zoom=1.25,logo=(OAI,(80,80),True),srct='Kaynak: openai.com',cover=(690,380),dur=4.0),
     shot_card('CHATGPT + CODEX','gpt_intro.jpg',690,690,zoom=1.7,cx=520,logo=(CG,(90,90)),chips=[('11 Aralık',OR),('ChatGPT',CY),('Codex',GN)],srct='Kaynak: openai.com',cover=(690,300)),
     num_card('KULLANIM LİMİTİ',3,lambda v:'×%d'%round(v),'Plus, Pro, Business','önceki modele göre',srct='Kaynak: openai.com',char=('yildiz',120,CW-90,520),logo=(CG,(110,110))),
     logos_card('DOĞRUDAN ANLIYOR',[('wm_Microphone_icon.png','Ses'),('wm_Camera_icon.png','Video')],srct='Kaynak: openai.com',sub='yazıya çevirmeden',char=('robo',140,CW-90,500),sz=200,cy=310),
     shot_card('PERSISTENT MOD','gpt_persist.jpg',210,210,zoom=2.0,cx=510,chips=[('Saatlerce',CY),('Bir günden fazla',GN)],srct='Kaynak: openai.com',cover=(690,320)),
     shot_card('FİYAT AYNI','gpt_bench.jpg',330,330,zoom=1.35,cover=(600,340),chips=[('Girdi: 8$ / 1M',CY),('Çıktı: 40$ / 1M',OR)],srct='Kaynak: openai.com, Reuters'),
     shot_card('İZİN SORMADAN DEVAM','gpt_vb.jpg',455,455,zoom=1.8,cx=360,ytop=300,chips=[('Şimdi %29,3',RD),('Önceki %17,4',GN)],srct='Kaynak: Reuters / Virginia Business',cover=(690,300)),
     shot_card('GÜÇ MÜ, GÜVENLİK Mİ?','gpt_safety.jpg',420,420,zoom=1.9,cx=510,chips=[('Yoruma yaz',OR)],srct='Kaynak: openai.com',cover=(690,320)),
     loop_card('DENEDİN Mİ?','ASTRA',['yildiz','robo','kutu']),
    ]
GUEST={0:'yildiz',1:'robo',2:'kutu',3:'kalem',4:'sunucu',5:'defter',6:'kus',7:'robo',8:'yildiz'}
def bub(S):
    return [(0.55,1.95,'Astra geldi!'),(S[1][0]+0.2,S[1][0]+1.9,'Codex\'te de!'),(S[2][0]+0.2,S[2][0]+1.9,'Limit ×3!'),(S[4][0]+0.2,S[4][0]+1.9,'Gün boyu!'),(S[5][0]+0.2,S[5][0]+1.9,'Fiyat aynı'),(S[6][0]+0.3,S[6][0]+2.0,'İzin sormadı!'),(S[7][0]+1.4,S[7][0]+3.0,'Yoruma yaz!')]
TICKS=[(2,0.6,2200),(2,0.8,2600),(2,1.0,3000),(4,0.8,1800),(4,1.5,2400),(5,0.8,2000),(5,1.6,2800),(6,1.0,2400),(6,2.2,2000),(7,0.5,2200),(7,2.5,2800)]
