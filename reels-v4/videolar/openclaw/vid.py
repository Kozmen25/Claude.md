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
SHADOW=(40,20,30)
# ------------- Savana gün batımı -------------
def make_bg():
    rng=np.random.RandomState(12)
    bg=vgrad([(0,(70,40,120)),(380,(200,80,120)),(700,(255,150,80)),(930,(255,205,110)),(940,(70,30,40)),(1920,(26,12,20))])
    # güneş
    cx,cy=540,820
    for r,a in [(330,0.12),(250,0.2),(180,0.35)]:
        ov=bg.copy();cv2.circle(ov,(cx,cy),r,rgb((255,220,130)),-1,cv2.LINE_AA);bg=cv2.addWeighted(ov,a,bg,1-a,0)
    cv2.circle(bg,(cx,cy),120,rgb((255,244,190)),-1,cv2.LINE_AA)
    # uzak tepeler
    for k,(base,col,amp) in enumerate([(930,(120,50,90),70),(990,(80,34,60),90),(1060,(52,22,40),110)]):
        pts=[(0,H)]+[(x,int(base-amp*(0.5+0.5*math.sin(x*0.006+k*2)) -30*math.sin(x*0.017+k))) for x in range(0,W+40,40)]+[(W,H)]
        cv2.fillPoly(bg,[np.array(pts,np.int32)],rgb(col),cv2.LINE_AA)
    # sürü silüetleri (zürafa/fil basit)
    def giraffe(x,y,s,col):
        cv2.line(bg,(x,y),(x+int(10*s),y-int(190*s)),col,int(16*s),cv2.LINE_AA);cv2.ellipse(bg,(x+int(10*s),y-int(200*s)),(int(26*s),int(14*s)),-20,0,360,col,-1,cv2.LINE_AA)
        cv2.ellipse(bg,(x-int(10*s),y+int(4*s)),(int(54*s),int(26*s)),0,0,360,col,-1,cv2.LINE_AA)
        for dx in (-40,-18,18,40):cv2.line(bg,(x+int(dx*s),y+int(10*s)),(x+int(dx*s),y+int(110*s)),col,int(8*s),cv2.LINE_AA)
    def elephant(x,y,s,col):
        cv2.ellipse(bg,(x,y),(int(90*s),int(56*s)),0,0,360,col,-1,cv2.LINE_AA);cv2.circle(bg,(x+int(86*s),y-int(14*s)),int(34*s),col,-1,cv2.LINE_AA)
        cv2.line(bg,(x+int(110*s),y),(x+int(118*s),y+int(74*s)),col,int(14*s),cv2.LINE_AA)
        for dx in (-54,-24,26,56):cv2.line(bg,(x+int(dx*s),y+int(30*s)),(x+int(dx*s),y+int(96*s)),col,int(18*s),cv2.LINE_AA)
    c1=rgb((40,16,30));giraffe(250,1065,1.0,c1);giraffe(335,1075,0.85,c1);elephant(820,1090,1.0,c1);elephant(960,1100,0.55,c1)
    # akasya ağaçları
    def acacia(x,y,s,col):
        cv2.line(bg,(x,y),(x+int(18*s),y-int(260*s)),col,int(22*s),cv2.LINE_AA);cv2.line(bg,(x+int(10*s),y-int(150*s)),(x-int(70*s),y-int(250*s)),col,int(12*s),cv2.LINE_AA)
        cv2.ellipse(bg,(x+int(18*s),y-int(290*s)),(int(230*s),int(54*s)),0,0,360,col,-1,cv2.LINE_AA);cv2.ellipse(bg,(x-int(100*s),y-int(250*s)),(int(130*s),int(36*s)),0,0,360,col,-1,cv2.LINE_AA)
    c2=rgb((22,8,18));acacia(130,1360,1.7,c2);acacia(930,1250,1.2,c2);acacia(560,1130,0.6,rgb((34,14,26)))
    # ön plan çimen
    for yb in range(1420,H):
        u=(yb-1420)/(H-1420);bg[yb]=(np.array(rgb((52,24,30)))*(1-0.7*u)+np.array(rgb((16,8,12)))*(0.7*u)).astype(np.uint8)
    for x in range(-20,W+20,18):
        h=rng.randint(60,200);cv2.line(bg,(x,H),(x+rng.randint(-24,24),H-h),rgb((70,34,40)),5,cv2.LINE_AA)
    return vignette(bg,0.4)
BG=make_bg()
rng=np.random.RandomState(3)
BIRD=[(rng.uniform(0,W),rng.uniform(300,700),rng.uniform(60,140),rng.uniform(0,6)) for _ in range(9)]
CLOUD=[(rng.uniform(0,W),rng.uniform(200,620),rng.uniform(160,300),rng.uniform(20,50)) for _ in range(6)]
FLK=[(rng.uniform(0,W),rng.uniform(900,1850),rng.uniform(0.5,1.5),rng.uniform(0,6.28)) for _ in range(40)]
def bg_fx(fr,t):
    ov=fr.copy()
    for x,y,w,sp in CLOUD:
        xx=(x+sp*t)%(W+600)-300;cv2.ellipse(ov,(int(xx),int(y)),(int(w),int(w*0.18)),0,0,360,rgb((255,170,140)),-1,cv2.LINE_AA);cv2.ellipse(ov,(int(xx+w*0.3),int(y-w*0.1)),(int(w*0.6),int(w*0.16)),0,0,360,rgb((255,190,150)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.35,fr,0.65,0)
    for x,y,sp,ph in BIRD:
        xx=(x+sp*t)%(W+200)-100;yy=y+20*math.sin(t*1.5+ph);f=math.sin(t*8+ph)*10
        cv2.polylines(fr,[np.array([(xx-22,yy+f),(xx,yy),(xx+22,yy+f)],np.int32)],False,rgb((40,16,30)),4,cv2.LINE_AA)
    g=0.5+0.5*math.sin(t*1.2);ov=np.zeros_like(fr);cv2.circle(ov,(540,820),int(300+20*g),rgb((255,190,110)),-1,cv2.LINE_AA)
    gl=cv2.GaussianBlur(cv2.resize(ov,(W//6,H//6)),(0,0),9);fr[:]=cv2.add(fr,cv2.resize(gl,(W,H))//4)
def fg_fx(fr,t):
    ov=fr.copy()
    for x,y,sp,ph in FLK:
        yy=(y-sp*45*t)%1000+880;xx=x+30*math.sin(t*0.9+ph);cv2.circle(ov,(int(xx),int(yy)),int(3+2*math.sin(t*3+ph)),rgb((255,210,120)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.8,fr,0.2,0)
# ------------- kartlar -------------
CLA=IM+'wm_Claude_AI_symbol.png';GH=IM+'gh.png'
def fns():
    return [
     hook_card('ASİSTANIN','KİMDE?','SUNUCUDA',('kus',150),logo=(GH,(120,120))),
     shot_card('OPENCLAW','oc_banner_oc.png',179,179,zoom=1.0,cover=(690,260),logo=(GH,(80,80)),chips=[('Açık kaynak',OR),('Kendi PC\'n',CY),('MIT',GN)],srct='Kaynak: GitHub, openclaw/openclaw'),
     logos_card('SOHBET UYGULAMALARINDAN',[('wm_WhatsApp.png','WhatsApp'),('logo_tg.png','Telegram'),('logo_sl.png','Slack')],sub='ve 20\'den fazlası',srct='Kaynak: GitHub, openclaw/openclaw',sz=190,cy=300),
     logos_card('MODELİ SEN SEÇ',[('wm_Claude_AI_symbol.png','Claude'),('wm_OpenAI_logo_2025_symbol.png','Codex'),('wm_Python-logo-notext.png','Yerel')],sub='sağlayıcılar eklenti',srct='Kaynak: GitHub, openclaw/openclaw',sz=190,cy=300),
     num_card('GITHUB YILDIZI',395,lambda v:'%dK'%round(v),'ve MIT lisansı','',srct='Kaynak: GitHub, openclaw/openclaw',char=('yildiz',110,CW-90,520),logo=(GH,(100,100)),big=150),
     code_card('TEK SATIR KURULUM',['$ curl -fsSL openclaw.ai/install.sh','  | bash','$ openclaw onboard'],chiptxt='Mac, Linux, Windows',srct='Kaynak: GitHub, openclaw/openclaw',logo=(GH,(90,90))),
     cta_card('HANGİ UYGULAMADAN?','YORUMA YAZ','sonra denediğini anlat'),
     loop_card('ASİSTAN','SENDE',['kus','kalem','cip']),
    ]
GUEST={0:'kus',1:'robo',2:'cip',3:'kalem',4:'yildiz',5:'sunucu',6:'kutu',7:'kus'}
def bub(S):
    t=['Kimin sunucusu?','Open Klo!','Her uygulama!','Modeli seç!','395 bin yıldız!','Tek satır!','Yoruma yaz!','Gönder!']
    out=[(0.55,1.95,t[0])]
    for i in range(1,8):out.append((S[i][0]+(1.2 if i==6 else 0.2),S[i][0]+(2.7 if i==6 else 1.9),t[i]))
    return out
TICKS=[(2,0.8,2200),(3,1.2,2400),(4,1.0,2800),(5,0.8,2000)]
