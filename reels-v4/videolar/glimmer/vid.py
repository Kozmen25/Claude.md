import math,numpy as np,cv2
from sent import SENT
import lib as L
from lib import *
W,H=1080,1920
def rgb(c):return (c[2],c[1],c[0])
SHADOW=(40,24,50)
# ------------- Zen bahçesi, alacakaranlık -------------
def make_bg():
    rng=np.random.RandomState(11)
    y=np.arange(H,dtype=np.float32);bg=np.zeros((H,W,3),np.float32)
    stops=[(0,(30,22,70)),(500,(78,44,118)),(900,(176,84,130)),(1180,(250,160,120)),(1260,(255,196,140)),(H,(120,96,130))]
    xs=[s[0] for s in stops]
    for c in range(3):bg[...,c]=np.interp(y,xs,[rgb(s[1])[c] for s in stops])[:,None]
    bg=np.clip(bg,0,255).astype(np.uint8)
    for _ in range(60):cv2.circle(bg,(rng.randint(0,W),rng.randint(0,650)),rng.choice([1,1,2]),(235,225,250),-1,cv2.LINE_AA)
    # ay
    glow=np.zeros((H,W,3),np.uint8);cv2.circle(glow,(820,340),210,rgb((120,90,160)),-1,cv2.LINE_AA);glow=cv2.GaussianBlur(glow,(0,0),60);bg=cv2.add(bg,glow)
    cv2.circle(bg,(820,340),115,rgb((255,244,218)),-1,cv2.LINE_AA)
    for cx,cy,r in [(790,310,22),(850,380,16),(800,380,12)]:cv2.circle(bg,(cx,cy),r,rgb((236,222,196)),-1,cv2.LINE_AA)
    # uzak dağlar
    for k,(col,base,amp) in enumerate([((110,60,130),1300,260),((84,44,104),1340,190),((58,34,82),1390,120)]):
        xs_=np.arange(0,W+20,20);ys=base-amp*(0.5+0.5*np.sin(xs_/230.0+k*1.7))*(0.6+0.4*np.sin(xs_/97.0+k))
        pts=np.concatenate([np.stack([xs_,ys],1),[[W+20,1500],[0,1500]]]).astype(np.int32);cv2.fillPoly(bg,[pts],rgb(col),cv2.LINE_AA)
    # pagoda (sağ uzak)
    def pagoda(x,base,s,col):
        for i in range(5):
            w=(200-i*28)*s;h=60*s;yb=base-i*92*s
            cv2.rectangle(bg,(int(x-w*0.32),int(yb-h)),(int(x+w*0.32),int(yb)),rgb(col),-1)
            roof=np.array([(x-w*0.62,yb-h),(x+w*0.62,yb-h),(x+w*0.4,yb-h-28*s),(x-w*0.4,yb-h-28*s)],np.int32);cv2.fillPoly(bg,[roof],rgb(col),cv2.LINE_AA)
        cv2.line(bg,(int(x),int(base-5*92*s)),(int(x),int(base-5*92*s-110*s)),rgb(col),int(6*s),cv2.LINE_AA)
    pagoda(870,1400,1.0,(46,26,70))
    # zemin: tırmıklanmış kum
    base=1430;sand=np.zeros((H,W,3),np.float32)
    for c in range(3):sand[...,c]=np.interp(np.arange(H),[base,1650,H],[rgb((196,170,176))[c],rgb((170,146,160))[c],rgb((106,86,112))[c]])[:,None]
    bg=np.where((np.arange(H)[:,None]>=base)[...,None],sand,bg.astype(np.float32)).astype(np.uint8)
    for k in range(24):   # tırmık çizgileri
        yb=base+30+k*22;xs_=np.arange(0,W+10,8);ys=yb+(3+k*0.4)*np.sin(xs_/(70+k*4.0)+k*0.6)
        cv2.polylines(bg,[np.stack([xs_,ys],1).astype(np.int32)],False,rgb((226,204,206)) if k%2 else rgb((120,98,126)),2,cv2.LINE_AA)
    # taşlar ve çevresindeki halkalar
    for cx,cy,rx,ry in [(250,1640,120,44),(760,1580,90,32),(930,1780,110,40)]:
        for k in range(1,5):cv2.ellipse(bg,(cx,cy),(rx+k*34,int(ry+k*11)),0,0,360,rgb((226,204,206)) if k%2 else rgb((120,98,126)),2,cv2.LINE_AA)
        cv2.ellipse(bg,(cx,cy),(rx,int(ry*1.7)),0,0,360,rgb((80,72,88)),-1,cv2.LINE_AA);cv2.ellipse(bg,(cx-rx//4,cy-int(ry*0.5)),(rx//2,int(ry*0.8)),0,0,360,rgb((118,108,126)),-1,cv2.LINE_AA)
        cv2.ellipse(bg,(cx-rx//3,cy-int(ry*0.85)),(rx//3,int(ry*0.25)),0,0,360,rgb((86,140,96)),-1,cv2.LINE_AA)
    # torii (sol)
    red=rgb((196,40,44));dk=rgb((120,24,30))
    for px in (70,300):cv2.rectangle(bg,(px,980),(px+44,1500),red,-1);cv2.rectangle(bg,(px+30,980),(px+44,1500),dk,-1);cv2.rectangle(bg,(px-8,1480),(px+52,1510),rgb((60,50,60)),-1)
    cv2.rectangle(bg,(40,1070),(370,1108),red,-1)
    kas=np.array([(10,1000),(400,1000),(372,1040),(38,1040)],np.int32);cv2.fillPoly(bg,[kas],rgb((36,28,36)),cv2.LINE_AA)
    cv2.rectangle(bg,(24,962),(386,1004),rgb((36,28,36)),-1)
    # sakura dalları (üst köşeler)
    def branch(x0,y0,pts,th):
        pp=[(x0+a,y0+b) for a,b in pts];cv2.polylines(bg,[np.array(pp,np.int32)],False,rgb((64,36,40)),th,cv2.LINE_AA)
        for a,b in pp[1:]:
            for _ in range(26):
                dx,dy=rng.normal(0,48),rng.normal(0,34);r=rng.randint(7,16)
                col=[(255,190,210),(255,214,226),(250,160,196)][rng.randint(3)];cv2.circle(bg,(int(a+dx),int(b+dy)),r,rgb(col),-1,cv2.LINE_AA)
    branch(-20,80,[(0,0),(150,50),(300,40),(430,110),(540,100)],18);branch(-20,150,[(0,0),(120,60),(250,110)],11)
    branch(1100,40,[(0,0),(-160,80),(-300,60),(-420,150)],16)
    # taş fenerler
    def lantern(x,yb,s):
        st=rgb((104,98,112));lt=rgb((70,66,80))
        cv2.rectangle(bg,(int(x-60*s),int(yb-20*s)),(int(x+60*s),int(yb)),lt,-1)
        cv2.rectangle(bg,(int(x-18*s),int(yb-190*s)),(int(x+18*s),int(yb-20*s)),st,-1)
        cv2.rectangle(bg,(int(x-70*s),int(yb-230*s)),(int(x+70*s),int(yb-190*s)),lt,-1)
        cv2.rectangle(bg,(int(x-46*s),int(yb-330*s)),(int(x+46*s),int(yb-230*s)),st,-1)
        cv2.rectangle(bg,(int(x-26*s),int(yb-308*s)),(int(x+26*s),int(yb-250*s)),rgb((255,200,110)),-1)
        roof=np.array([(x-100*s,yb-330*s),(x+100*s,yb-330*s),(x+40*s,yb-390*s),(x-40*s,yb-390*s)],np.int32);cv2.fillPoly(bg,[roof],lt,cv2.LINE_AA)
        cv2.circle(bg,(int(x),int(yb-402*s)),int(14*s),st,-1,cv2.LINE_AA)
    lantern(985,1790,1.0);lantern(640,1520,0.55)
    yyi,xxi=np.mgrid[0:H,0:W];vig=(1-0.38*np.clip(((xxi-540)/760)**2+((yyi-900)/1300)**2,0,1))[...,None].astype(np.float32)
    return np.clip(bg*vig,0,255).astype(np.uint8)
BG=make_bg()
def lamp_layer():
    g=np.zeros((H,W,3),np.uint8)
    for x,y,r in [(985,1790-280,120),(640,1520-154,70)]:cv2.circle(g,(x,y),r,rgb((255,170,70)),-1,cv2.LINE_AA)
    g=cv2.GaussianBlur(cv2.resize(g,(W//4,H//4)),(0,0),14);return cv2.resize(g,(W,H))
LAMP=lamp_layer()
rng=np.random.RandomState(5)
PET=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(70,150),rng.uniform(-40,-10),rng.uniform(0,6.28),rng.uniform(9,16)) for _ in range(46)]
FLY=[(rng.uniform(40,1040),rng.uniform(1150,1750),rng.uniform(0,6.28),rng.uniform(30,70)) for _ in range(26)]
def bg_fx(fr,t):
    f=0.8+0.2*math.sin(t*5.1)+0.08*math.sin(t*13.0)
    fr[:]=cv2.add(fr,cv2.convertScaleAbs(LAMP,alpha=0.62*f))
    ov=fr.copy()
    for x,y,ph,r in FLY:
        a=0.5+0.5*math.sin(t*2.3+ph);xx=x+math.sin(t*0.7+ph)*r;yy=y+math.cos(t*0.9+ph)*r*0.6
        cv2.circle(ov,(int(xx),int(yy)),int(3+2*a),rgb((255,236,140)),-1,cv2.LINE_AA);cv2.circle(ov,(int(xx),int(yy)),int(9+4*a),rgb((255,210,90)),1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.7,fr,0.3,0)
def fg_fx(fr,t):
    ov=fr.copy()
    for x0,y0,vy,vx,ph,r in PET:
        y=(y0+vy*t)%(H+60)-30;x=(x0+vx*t+math.sin(t*1.3+ph)*40)%(W+60)-30
        a=t*2+ph;c=(int(x),int(y));ax=(int(r),max(2,int(r*0.55*abs(math.cos(a)))+2))
        cv2.ellipse(ov,c,ax,math.degrees(a)%180,0,360,rgb((255,196,214)),-1,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.82,fr,0.18,0)
# ------------- kartlar -------------
META=IM+'wm_Meta_Platforms_Inc._logo_cropped.png';APA=IM+'wm_Apache_Feather_Logo.png';NV=IM+'wm_NVIDIA_logo.png';GH=IM+'gh.png';PY=IM+'wm_Python-logo-notext.png';PT=IM+'wm_PyTorch_logo_icon.png'
def fns():
    return [
     hook_card('META','GLIMMER 1.5','TEK KARTA SIĞAR',('cip',150),logo=(META,(190,100))),
     shot_card('MUSE GLIMMER 1.5','hf_top.jpg',110,110,zoom=1.7,cx=330,logo=(META,(110,66)),chips=[('18 Aralık',OR),('Meta',CY),('Hugging Face',GN)],srct='Kaynak: huggingface.co',cover=(690,310),dur=4.0),
     num_card('PARAMETRE',30,lambda v:'%dB'%round(v),'ağırlıklar açık','lisans: Apache 2.0',srct='Kaynak: Hugging Face model kartı',char=('cip',120,CW-90,520),logo=(APA,(110,110))),
     shot_card('GÖRÜNTÜ + VİDEO','hf_over.jpg',1262,1262,zoom=1.0,cover=(640,300),chips=[('Metin',CY),('Görüntü',GN),('Video',OR)],srct='Kaynak: huggingface.co'),
     shot_card('BAĞLAM PENCERESİ','hf_over.jpg',1205,1205,zoom=1.0,cover=(640,300),chips=[('1 milyon token',OR)],srct='Kaynak: huggingface.co'),
     num_card('TEK EKRAN KARTI',24,lambda v:'%d GB'%round(v),'512 bin token bağlam','NVFP4 ve INT4 sürümleri var',srct='Kaynak: Hugging Face model kartı',char=('kutu',110,CW-82,110),logo=(NV,(240,70),True)),
     shot_card('KODLAMA + AJAN','hf_bench.jpg',640,640,zoom=1.0,cover=(520,340),chips=[('DeepSWE 74,1',GN),('Terminal-Bench 34,9',CY)],srct='Kaynak: huggingface.co'),
     shot_card('MUSE-INFERENCE','hf_install.jpg',500,500,zoom=2.4,cx=330,logo=(GH,(80,80),True),chips=[('uv pip install',GN),('muse-inference serve',CY)],srct='Kaynak: github.com ve huggingface.co'),
     logos_card('SEN HANGİSİNİ ÇALIŞTIRIYORSUN?',[('wm_Python-logo-notext.png','Python'),('wm_PyTorch_logo_icon.png','PyTorch'),('wm_Meta_Platforms_Inc._logo_cropped.png','Muse')],sub='yoruma yaz',srct='',sz=190,cy=290),
     loop_card('MODEL SENDE','VERİ SENDE',['cip','robo','kutu']),
    ]
GUEST={0:'cip',1:'kalem',2:'defter',3:'kus',4:'sunucu',5:'yildiz',6:'robo',7:'kutu',8:'mikro',9:'cip'}
def bub(S):
    return [(0.55,1.95,'Meta açtı!'),(S[1][0]+0.2,S[1][0]+1.9,'Glimmer 1.5'),(S[2][0]+0.2,S[2][0]+1.9,'Apache 2.0'),(S[3][0]+0.2,S[3][0]+1.9,'Video da!'),(S[4][0]+0.2,S[4][0]+1.9,'1M token!'),(S[5][0]+0.3,S[5][0]+2.0,'24 GB yeter!'),(S[7][0]+0.3,S[7][0]+2.0,"GitHub'da!"),(S[8][0]+1.4,S[8][0]+2.8,'Yoruma yaz!'),(S[9][0]+0.3,S[9][0]+1.8,'Sende kalsın')]
TICKS=[(2,0.8,2200),(2,1.2,2600),(3,1.5,2400),(4,0.9,2000),(5,0.8,2400),(5,1.8,2800),(6,0.9,2000),(7,0.6,2400),(7,1.8,2600),(8,0.5,2200)]
