import math,numpy as np,cv2
from sent import SENT
import lib as L
from lib import *
W,H=1080,1920
def rgb(c):return (c[2],c[1],c[0])
SHADOW=(40,44,70)
WATER0=1330;WATER1=1640
# ------------- Paris, Seine kıyısı, şafak -------------
def make_bg():
    rng=np.random.RandomState(31)
    y=np.arange(H,dtype=np.float32);bg=np.zeros((H,W,3),np.float32)
    stops=[(0,(70,96,160)),(420,(160,150,200)),(800,(250,184,170)),(1150,(255,222,176)),(H,(150,150,170))]
    for c in range(3):bg[...,c]=np.interp(y,[s[0] for s in stops],[rgb(s[1])[c] for s in stops])[:,None]
    bg=np.clip(bg,0,255).astype(np.uint8)
    for _ in range(26):cv2.circle(bg,(rng.randint(0,W),rng.randint(0,300)),1,(240,236,250),-1,cv2.LINE_AA)
    # güneş
    g=np.zeros((H,W,3),np.uint8);cv2.circle(g,(300,1100),240,rgb((255,170,110)),-1,cv2.LINE_AA);g=cv2.GaussianBlur(g,(0,0),80);bg=cv2.add(bg,g)
    cv2.circle(bg,(300,1100),90,rgb((255,236,196)),-1,cv2.LINE_AA)
    # bulutlar
    for cx,cy,w in [(780,420,300),(250,600,260),(900,760,220)]:
        ov=bg.copy()
        for k in range(7):cv2.ellipse(ov,(int(cx+rng.normal(0,w*0.3)),int(cy+rng.normal(0,12))),(int(w*rng.uniform(0.3,0.6)),int(rng.uniform(14,26))),0,0,360,rgb((255,200,190)),-1,cv2.LINE_AA)
        ov=cv2.GaussianBlur(ov,(0,0),8);bg=cv2.addWeighted(bg,0.5,ov,0.5,0)
    far=rgb((150,140,176))
    # uzak şehir
    for x in range(0,W,70):cv2.rectangle(bg,(x,int(1130-30*abs(math.sin(x*0.07)))),(x+66,WATER0),far,-1)
    # Eyfel silüeti
    ex,ey0,ey1=790,520,1180
    def lat(y):return int(14+190*((y-ey0)/(ey1-ey0))**1.8)
    ef=rgb((110,100,150))
    for yy in range(ey0,ey1,3):
        w=lat(yy);cv2.line(bg,(ex-w,yy),(ex-w+6,yy),ef,2);cv2.line(bg,(ex+w-6,yy),(ex+w,yy),ef,2)
    cv2.line(bg,(ex,ey0-60),(ex,ey0),ef,4,cv2.LINE_AA)
    for yy in (700,850,990):
        w=lat(yy);cv2.rectangle(bg,(ex-w,yy),(ex+w,yy+14),ef,-1)
    for yy in range(ey0,ey1-30,52):
        w1=lat(yy);w2=lat(yy+52);cv2.line(bg,(ex-w1,yy),(ex+w2,yy+52),ef,2,cv2.LINE_AA);cv2.line(bg,(ex+w1,yy),(ex-w2,yy+52),ef,2,cv2.LINE_AA)
    cv2.ellipse(bg,(ex,ey1-60),(lat(ey1)-20,120),0,180,360,rgb((255,214,176)),-1,cv2.LINE_AA);cv2.ellipse(bg,(ex,ey1-60),(lat(ey1)-20,120),0,180,360,ef,6,cv2.LINE_AA)
    # köprü
    br=rgb((176,150,160))
    cv2.rectangle(bg,(0,1220),(W,1262),br,-1);cv2.rectangle(bg,(0,1262),(W,1290),rgb((140,116,136)),-1)
    for k in range(4):
        cx=100+k*290;cv2.ellipse(bg,(cx,1290),(135,58),0,180,360,rgb((255,214,170)),-1,cv2.LINE_AA);cv2.ellipse(bg,(cx,1290),(135,58),0,180,360,br,7,cv2.LINE_AA)
    for x in range(0,W,40):cv2.rectangle(bg,(x,1196),(x+8,1222),br,-1)
    cv2.rectangle(bg,(0,1190),(W,1198),br,-1)
    # Haussmann cepheleri (solda)
    def fac(x0,x1,top,col):
        cv2.rectangle(bg,(x0,top),(x1,WATER0),rgb(col),-1)
        cv2.rectangle(bg,(x0-8,top-34),(x1+8,top),rgb((88,88,112)),-1)
        for r in range(3):cv2.rectangle(bg,(x0,top+120+r*120+50),(x1,top+120+r*120+58),rgb(tuple(int(v*0.8) for v in col)),-1)
        n=max(2,(x1-x0)//78)
        for r in range(4):
            for i in range(n):
                cx=x0+(i+0.5)*(x1-x0)/n;yb=top+60+r*120
                cv2.rectangle(bg,(int(cx-20),yb),(int(cx+20),yb+82),rgb((255,206,130) if rng.rand()<0.5 else (86,86,120)),-1)
                cv2.rectangle(bg,(int(cx-20),yb),(int(cx+20),yb+82),rgb(tuple(int(v*0.6) for v in col)),3)
                cv2.rectangle(bg,(int(cx-26),yb+60),(int(cx+26),yb+68),rgb((40,40,60)),-1)
    fac(-20,330,520,(232,214,184));fac(330,520,720,(214,194,168))
    # sol-ön kıyı duvarı + bukinist kutuları
    cv2.rectangle(bg,(0,WATER0),(W,WATER1),rgb((200,182,190)),-1)
    wy=np.arange(WATER0,WATER1);water=np.zeros((WATER1-WATER0,W,3),np.float32)
    for c in range(3):water[...,c]=np.interp(wy,[WATER0,1450,WATER1],[rgb((255,206,170))[c],rgb((190,150,176))[c],rgb((96,100,140))[c]])[:,None]
    bg[WATER0:WATER1]=np.clip(water,0,255).astype(np.uint8)
    # rıhtım
    for yb in range(WATER1,H):
        u=(yb-WATER1)/(H-WATER1);bg[yb]=(np.array(rgb((170,156,166)))*(1-0.45*u)+np.array(rgb((88,82,108)))*(0.45*u)).astype(np.uint8)
    cv2.line(bg,(0,WATER1),(W,WATER1),rgb((100,88,104)),6)
    for k in range(1,9):
        yb=int(WATER1+(H-WATER1)*(k/8.0)**1.5);cv2.line(bg,(0,yb),(W,yb),rgb((130,118,130)),2,cv2.LINE_AA)
    for x in range(-700,1800,160):cv2.line(bg,(int(540+(x-540)*0.5),WATER1),(x,H),rgb((130,118,130)),2,cv2.LINE_AA)
    # bukinist kutuları (kıyıda, yeşil)
    for bx in (80,640):
        cv2.rectangle(bg,(bx,1560),(bx+340,1640),rgb((40,86,64)),-1);cv2.rectangle(bg,(bx-8,1552),(bx+348,1566),rgb((24,60,44)),-1)
        for k in range(10):cv2.rectangle(bg,(bx+14+k*32,1530),(bx+14+k*32+24,1554),rgb((170+rng.randint(-40,60),80+rng.randint(-20,60),70+rng.randint(0,80))),-1)
    # sokak lambaları
    for px in (60,1020):
        cv2.line(bg,(px,1100),(px,1720),rgb((40,50,60)),10,cv2.LINE_AA);cv2.ellipse(bg,(px,1100),(18,22),0,0,360,rgb((255,236,170)),-1,cv2.LINE_AA)
        cv2.line(bg,(px-26,1130),(px+26,1130),rgb((40,50,60)),5)
    yyi,xxi=np.mgrid[0:H,0:W];vig=(1-0.32*np.clip(((xxi-540)/760)**2+((yyi-900)/1300)**2,0,1))[...,None].astype(np.float32)
    return np.clip(bg*vig,0,255).astype(np.uint8)
BG=make_bg()
HH=WATER1-WATER0
SRC=cv2.GaussianBlur(cv2.flip(BG[WATER0-HH:WATER0],0),(0,0),sigmaX=3,sigmaY=6)
YY,XX=np.mgrid[0:HH,0:W].astype(np.float32)
def water_fx(fr,t):
    dx=7*np.sin(YY/9.0+t*2.2)*(0.4+YY/HH)+3*np.sin(XX/37.0+t*1.6);dy=2*np.sin(XX/53.0+t*1.2)
    refl=cv2.remap(SRC,XX+dx,np.clip(YY+dy,0,HH-1),cv2.INTER_LINEAR)
    band=fr[WATER0:WATER1].astype(np.float32);u=(YY/HH)[...,None]
    fr[WATER0:WATER1]=np.clip((band*0.45+refl.astype(np.float32)*0.55)*(1-0.2*u),0,255).astype(np.uint8)
rng=np.random.RandomState(5)
MIST=[(rng.uniform(0,W),rng.uniform(1000,1350),rng.uniform(25,60),rng.uniform(180,340)) for _ in range(8)]
BIRD=[(rng.uniform(0,1),rng.uniform(220,640),rng.uniform(0.02,0.05),rng.uniform(20,36),rng.uniform(0,6)) for _ in range(7)]
PET=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(50,110),rng.uniform(5,11),rng.uniform(0,6.28)) for _ in range(20)]
def bg_fx(fr,t):
    water_fx(fr,t)
    ov=fr.copy()
    for x0,y0,sp,w in MIST:
        x=((x0+sp*t)%(W+500))-250;cv2.ellipse(ov,(int(x),int(y0)),(int(w),int(w*0.18)),0,0,360,(255,236,230),-1,cv2.LINE_AA)
    ov=cv2.GaussianBlur(ov,(0,0),18);fr[:]=cv2.addWeighted(ov,0.35,fr,0.65,0)
    ov=fr.copy()
    for x0,y0,sp,sz,ph in BIRD:
        x=((x0+sp*t)%1.2)*(W+200)-100;y=y0+16*math.sin(t*1.1+ph);f=math.sin(t*7+ph)*sz*0.5
        cv2.polylines(ov,[np.array([(x-sz,y-f),(x,y),(x+sz,y-f)],np.int32)],False,rgb((70,60,100)),3,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.9,fr,0.1,0)
def fg_fx(fr,t):
    ov=fr.copy()
    for x,y0,sp,r,ph in PET:
        y=(y0+sp*t)%(H+60)-30;xx=x+math.sin(t*1.2+ph)*30
        cv2.ellipse(ov,(int(xx),int(y)),(int(r*1.6),int(r)),int(t*60+ph*40)%180,0,360,rgb((255,198,206)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.8,fr,0.2,0)
# ------------- kartlar -------------
MIS=IM+'wm_Mistral.png'
def fns():
    return [
     hook_card('MISTRAL','5 FLEŞ + NANO','İKİ AÇIK MODEL',('kus',150),logo=(MIS,(190,134))),
     shot_card('MISTRAL 5 ÖNİZLEME','mi_hf.jpg',110,110,zoom=1.7,cx=330,logo=(MIS,(100,70)),chips=[('17 Aralık',OR),('Mistral',CY),('Hugging Face',GN)],srct='Kaynak: huggingface.co',cover=(690,310),dur=4.0),
     num_card('FLEŞ PARAMETRE',422,lambda v:'%dB'%round(v),'her adımda 24B çalışıyor','MoE (uzman karışımı) yapısı',srct='Kaynak: Mistral / Hugging Face',char=('kutu',110,CW-82,110),logo=(MIS,(120,84))),
     shot_card('NANO: TEK GPU','mi_spec.jpg',212,212,zoom=1.0,cover=(450,430),chips=[('95,2B toplam',OR),('1x H100',GN)],srct='Kaynak: Hugging Face model kartı'),
     num_card('BAĞLAM PENCERESİ',1,lambda v:'%dM'%round(v),'token bağlam','metin + resim girişi',srct='Kaynak: Hugging Face model kartı',char=('yildiz',115,CW-90,520),logo=(IM+'wm_NVIDIA_logo.png',(220,60),True)),
     vs_card('ZEKÂ ENDEKSİ',[('Mistral 5 Flash',40.4,OR),('Mistral 5 Nano',35.6,CY)],unit='',srct='Kaynak: Artificial Analysis / Hugging Face',h=640,sub='Artificial Analysis'),
     code_card('LİSANS',['Mistral 5 Ecosystem','Open-Weight License','> gelir 1 milyar $ üstü:','> ayrı anlaşma'],col=CY,chiptxt='Değiştirilmiş MIT',srct='Kaynak: Hugging Face model kartı',logo=(MIS,(90,64)),boxh=300),
     shot_card('ÖNİZLEME SÜRÜMÜ','mi_vllm.jpg',130,130,zoom=1.0,cover=(640,250),chips=[('Preview',RD),('vLLM',CY)],srct='Kaynak: huggingface.co'),
     cta_card('HANGİSİNİ DENERDİN?','YORUMA YAZ','en çok merak ettiğini yaz'),
     loop_card('SADECE ÇİN','DEĞİL',['kus','robo','kutu']),
    ]
GUEST={0:'kus',1:'cip',2:'kutu',3:'sunucu',4:'yildiz',5:'robo',6:'defter',7:'kalem',8:'mikro',9:'kus'}
def bub(S):
    return [(0.55,1.95,'Fransa açtı!'),(S[1][0]+0.2,S[1][0]+1.9,'Flash + Nano'),(S[2][0]+0.2,S[2][0]+1.9,'422 milyar!'),(S[3][0]+0.3,S[3][0]+2.0,'Tek GPU!'),(S[4][0]+0.2,S[4][0]+1.9,'1M token!'),(S[5][0]+0.2,S[5][0]+1.9,'Çin dışı 1.!'),(S[6][0]+0.2,S[6][0]+1.9,'Şartlı MIT'),(S[7][0]+0.2,S[7][0]+1.9,'Önizleme!'),(S[8][0]+1.3,S[8][0]+2.7,'Yoruma yaz!'),(S[9][0]+0.2,S[9][0]+1.8,'Her yerden!')]
TICKS=[(2,0.8,2200),(2,1.5,2600),(3,1.2,2400),(4,0.9,2000),(5,0.7,2400),(5,2.0,2800),(6,0.8,2000),(7,0.9,2200),(8,0.5,2400)]
