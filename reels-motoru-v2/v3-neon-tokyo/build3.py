import sys,math,json,os,numpy as np,cv2,random
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import rigmod as R,cards as C,cards3 as K
W,H=1080,1920;CX=450;FPS=30
TM=C.TM;S=C.S;WD=C.WD;DUR=TM['dur'];N=int(DUR*FPS)+1
env=np.load('env.npy')
def mouth_at(t):
    i=int(t*100);a=env[max(0,i-6):i+7].mean() if i<len(env) else 0
    return float(min(1,(a/0.20))**0.8)
# ---------- background: Yağmurlu neon Tokyo gecesi ----------
def rgb(c):return (c[2],c[1],c[0])
def make_bg():
    rng=np.random.RandomState(21)
    y=np.arange(H,dtype=np.float32);bg=np.zeros((H,W,3),np.float32)
    stops=[(0,(14,8,34)),(500,(34,16,70)),(900,(76,30,104)),(1120,(150,52,120)),(1300,(110,40,100)),(H,(24,18,44))]
    xs=[s[0] for s in stops]
    for ch in range(3):bg[...,ch]=np.interp(y,xs,[rgb(s[1])[ch] for s in stops])[:,None]
    bg=bg.astype(np.uint8).copy()
    for _ in range(40):cv2.circle(bg,(rng.randint(0,W),rng.randint(0,500)),1,(225,215,250),-1)
    glow=[np.zeros((H,W,3),np.uint8) for _ in range(3)]   # neon halo layers
    def windows(x0,x1,ytop,ybase,col,p,sz=(9,13),gap=(20,30)):
        yy=ytop+18
        while yy<ybase-30:
            x=x0+12
            while x<x1-18:
                if rng.rand()<p:
                    c=col[rng.randint(len(col))];cv2.rectangle(bg,(int(x),int(yy)),(int(x+sz[0]),int(yy+sz[1])),rgb(c),-1)
                x+=gap[0]
            yy+=gap[1]
    # far skyline
    x=-20
    while x<W+20:
        w=rng.randint(70,150);h=rng.randint(420,980);base=1420
        cv2.rectangle(bg,(x,base-h),(x+w,base+80),rgb((44,26,84)),-1)
        windows(x,x+w,base-h,base,[(150,115,70),(90,135,150),(150,90,120)],0.10,(6,9),(16,22))
        if rng.rand()<0.4:cv2.rectangle(bg,(x+w//2-2,base-h-60),(x+w//2+2,base-h),rgb((44,26,84)),-1);cv2.circle(bg,(x+w//2,base-h-62),4,rgb((255,70,70)),-1)
        x+=w+rng.randint(0,14)
    # near buildings (left and right) with neon signs
    near=[(-30,300,1300,(26,18,52)),(300,520,820,(30,20,58)),(520,780,1020,(24,16,48)),(780,1130,1240,(28,18,54))]
    for x0,x1,h,col in near:
        base=1500;cv2.rectangle(bg,(x0,base-h),(x1,base+80),rgb(col),-1)
        cv2.rectangle(bg,(x0,base-h),(x1,base-h+10),rgb((60,40,100)),-1)
        windows(x0,x1,base-h,base-120,[(190,140,80),(200,175,120),(90,150,190)],0.14)
    # neon signs: (group, x, y, w, h, colour, text)
    signs=[(0,30,560,120,430,(255,60,150),'RAMEN'),(1,830,620,130,380,(60,230,255),'BAR'),(2,300,900,200,90,(255,160,50),'24H'),(0,560,760,190,80,(120,255,150),'MEMO'),(1,905,1010,150,100,(255,80,200),'OPEN'),(2,70,1090,170,90,(90,170,255),'NOTE')]
    for g,x,yy_,w,h,col,txt in signs:
        for lay in (bg,glow[g]):
            cv2.rectangle(lay,(x,yy_),(x+w,yy_+h),rgb(tuple(int(v*0.25) for v in col)),-1)
            cv2.rectangle(lay,(x,yy_),(x+w,yy_+h),rgb(col),5,cv2.LINE_AA)
        pil=Image.new('RGB',(W,H),(0,0,0));pd=ImageDraw.Draw(pil)
        if h>w:   # vertical stacked text
            fs=int(w*0.62);ty=yy_+fs*0.62
            for chh in txt:pd.text((x+w/2,ty),chh,font=C.F(fs),fill=rgb(col),anchor='mm');ty+=fs*1.02
        else:pd.text((x+w/2,yy_+h/2),txt,font=C.F(int(h*0.62)),fill=rgb(col),anchor='mm')
        ta=np.asarray(pil);m=ta.sum(2)>0;bg[m]=ta[m];glow[g][m]=ta[m]
    glow=[cv2.GaussianBlur(cv2.resize(gl,(W//4,H//4)),(0,0),9) for gl in glow]
    glow=[cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR) for gl in glow]
    # street
    base=1480;st=np.zeros((H-base,W,3),np.float32)
    for ch in range(3):st[...,ch]=np.interp(np.arange(H-base),[0,H-base],[rgb((34,26,58))[ch],rgb((14,12,26))[ch]])[:,None]
    refl=cv2.flip(bg[base-(H-base):base],0).astype(np.float32);refl=cv2.GaussianBlur(refl,(0,0),sigmaX=7,sigmaY=14)
    rg=cv2.flip(sum(g.astype(np.float32) for g in glow)[base-(H-base):base],0)
    street=np.clip(st+refl*0.42+rg*0.5,0,255)
    bg=bg.astype(np.float32);bg[base:]=street
    for k in range(9):   # lane marks
        x=60+k*130;pts=np.array([(x,base+60+k*0),(x+60,base+60),(x+110,base+240),(x+20,base+240)],np.int32)
    bg=np.clip(bg,0,255).astype(np.uint8)
    for yb in (1560,1700,1850):cv2.line(bg,(0,yb),(W,yb),rgb((54,48,86)),2)
    for _ in range(14):
        xx=rng.randint(0,W);yb=rng.randint(1540,1880);r=rng.randint(40,130)
        ov=bg.copy();cv2.ellipse(ov,(xx,yb),(r,int(r*.16)),0,0,360,rgb((110,70,150)),-1,cv2.LINE_AA);bg=cv2.addWeighted(ov,0.35,bg,0.65,0)
    return bg,glow
BG,GLOW=make_bg()
yy,xx=np.mgrid[0:H,0:W];vig=(1-0.38*np.clip(((xx-540)/760)**2+((yy-960)/1250)**2,0,1))[...,None].astype(np.float32)
BG=np.clip(BG*vig,0,255).astype(np.uint8)
rng=np.random.RandomState(4)
RAIN=[(rng.uniform(0,W+400),rng.uniform(0,H),rng.uniform(1300,2100),rng.uniform(34,90),rng.randint(1,3)) for _ in range(170)]
RIP=[(rng.uniform(80,1000),rng.uniform(1540,1880),rng.uniform(0,1.4),rng.uniform(0.9,1.5)) for _ in range(16)]
FLK=[lambda t:0.85+0.15*math.sin(t*3.1),lambda t:(0.35 if (int(t*9)%11==0 and (t*9)%1<0.5) else 1.0)*(0.9+0.1*math.sin(t*5)),lambda t:0.8+0.2*math.sin(t*2.3+1)]
def night(fr,t):
    for g,f in zip(GLOW,FLK):
        fr[:]=cv2.add(fr,cv2.convertScaleAbs(g,alpha=0.55*f(t)))
def rain(fr,t):
    ov=fr.copy()
    for x0,y0,sp,ln,wd in RAIN:
        y=(y0+sp*t)%(H+120)-60;x=(x0-0.17*sp*t)%(W+400)-100
        cv2.line(ov,(int(x),int(y)),(int(x-0.17*ln),int(y-ln)),(235,215,200),wd,cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.38,fr,0.62,0)
    ov=fr.copy()
    for x,y,ph,per in RIP:
        u=((t+ph)%per)/per;r=int(10+70*u);a=1-u
        cv2.ellipse(ov,(int(x),int(y)),(r,max(1,int(r*0.22))),0,0,360,(235,215,190),max(1,int(2*a)+1),cv2.LINE_AA)
    fr[:]=cv2.addWeighted(ov,0.35,fr,0.65,0)

def blitc(fr,a,cx,cy,sc=1.0):
    h,w=a.shape[:2];nw,nh=max(2,int(w*sc)),max(2,int(h*sc));r=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA)
    x=int(cx-nw/2);y=int(cy-nh/2);x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+nw),min(H,y+nh)
    if x1<=x0 or y1<=y0:return
    s=r[y0-y:y1-y,x0-x:x1-x].astype(np.float32);al=s[...,3:4]/255;rgb=s[...,[2,1,0]]
    roi=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=np.clip(roi*(1-al)+rgb*al,0,255).astype(np.uint8)
# ---------- character ----------
SCc=770/980
def paste_char(fr,lay,cx,foot,sx=1,sy=1,rot=0.0):
    h,w=lay.shape[:2];nw,nh=max(2,int(w*SCc*sx)),max(2,int(h*SCc*sy))
    p=lay.copy();p[...,:3]*=p[...,3:4];r=cv2.resize(p,(nw,nh),interpolation=cv2.INTER_AREA)
    if rot:
        M=cv2.getRotationMatrix2D((nw/2,nh),rot,1.0);r=cv2.warpAffine(r,M,(nw,nh),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    x=int(cx-nw/2);y=int(foot+R.PB*SCc*sy-nh)
    x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+nw),min(H,y+nh)
    a=r[y0-y:y1-y,x0-x:x1-x,3:4];rgb=r[y0-y:y1-y,x0-x:x1-x,:3]
    roi=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=np.clip(roi*(1-a)+rgb,0,255).astype(np.uint8)
def wave_env(t):
    def e(x):x=min(1,max(0,x));return x*x*(3-2*x)
    v=0
    for a,b in ((0.35,2.1),(S[9][0]+0.4,DUR-0.3)):v=max(v,e((t-a)/0.4)*(1-e((t-(b-0.4))/0.4)))
    return v
def blit(fr,im,cx,cy,scale=1.0,alpha=1.0):
    if scale!=1.0:im=im.resize((max(4,int(im.width*scale)),max(4,int(im.height*scale))),Image.BILINEAR)
    a=np.asarray(im);x=int(cx-im.width/2);y=int(cy-im.height/2)
    x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+im.width),min(H,y+im.height)
    if x1<=x0 or y1<=y0:return
    s=a[y0-y:y1-y,x0-x:x1-x].astype(np.float32);al=s[...,3:4]/255*alpha;rgb=s[...,[2,1,0]]
    roi=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=np.clip(roi*(1-al)+rgb*al,0,255).astype(np.uint8)
CARDS=K.cardlist();CY0=540
def draw_card(fr,t):
    for i,(a,b,fn) in enumerate(CARDS):
        if a<=t<b:
            tl=t-a;im=fn(tl);pop=C.back(tl/0.32);sc=0.55+0.45*pop if i>0 else 0.88+0.12*pop
            al=min(1,0.25+tl/0.12) if i>0 else 1.0
            ex=(b-t)
            if ex<0.1 and i<len(CARDS)-1:al*=max(0,ex/0.1)
            yoff=-(1-C.eo(tl/0.3))*30 if i>0 else 0
            cy=max(CY0,250+im.height/2+8)
            blit(fr,im,CX,cy+yoff,max(0.1,sc),al);return i
    return -1
SUBS=[]
def build_subs():
    ch=[]
    for w,a,b,si in WD:
        if ch and (sum(len(x[0])+1 for x in ch)+len(w)>22 or ch[-1][3]!=si):SUBS.append(ch);ch=[]
        ch.append((w,a,b,si))
    if ch:SUBS.append(ch)
build_subs()
def draw_sub(fr,t):
    for k,ch in enumerate(SUBS):
        a=ch[0][1];b=SUBS[k+1][0][1] if k+1<len(SUBS) and SUBS[k+1][0][3]==ch[0][3] else ch[-1][2]+0.3
        if a<=t<b:
            im=Image.new('RGBA',(820,130),(0,0,0,0));d=ImageDraw.Draw(im)
            f=C.F(62);txt=' '.join(x[0] for x in ch);tw=d.textlength(txt,font=f)
            if tw>780:f=C.F(int(62*780/tw));tw=d.textlength(txt,font=f)
            x=410-tw/2
            for w,wa,wb,si in ch:
                col=C.OR if wa<=t<wb+0.05 else (255,255,255)
                d.text((x,65),w,font=f,fill=col,anchor='lm',stroke_width=7,stroke_fill=(0,0,0))
                x+=d.textlength(w+' ',font=f)
            pop=C.back((t-a)/0.18);blit(fr,im,CX,955,0.85+0.15*pop,min(1,(t-a)/0.08+0.4));return
BUB=[(0.55,1.95,'Gizli kalsın!'),(S[3][0]+0.2,S[3][0]+1.9,'Etiketle!'),(S[4][0]+0.2,S[4][0]+1.9,'Tek komut!'),(S[7][0]+0.2,S[7][0]+2.0,'Kodu açık!'),(S[8][0]+0.1,S[8][0]+1.8,'REPO yaz!')]
def draw_bub(fr,t):
    for a,b,txt in BUB:
        if a<=t<b:
            im=Image.new('RGBA',(300,170),(0,0,0,0));d=ImageDraw.Draw(im)
            d.rounded_rectangle((8,8,292,118),38,fill=(255,255,255,255),outline=C.OR+(255,),width=5)
            d.polygon([(240,114),(268,114),(284,160)],fill=(255,255,255,255))
            f=C.fit(d,txt,250,50);d.text((150,63),txt,font=f,fill=(20,20,30),anchor='mm')
            p=C.back((t-a)/0.25);q=min(1,(b-t)/0.12);blit(fr,im,185,1135,0.2+0.8*p,q);return
GUEST={0:'sunucu',1:'kalem',2:'defter',3:'kalem',4:'robo',5:'kutu',6:'kus',7:'robo',8:'kus',9:'defter'}
def draw_guest(fr,t):
    for i,(a,b) in enumerate(S):
        if i in GUEST and a<=t<(b if i<9 else DUR):
            tl=t-a;p=C.back(tl/0.4);
            if p<=1e-3:return
            im=K.ch(GUEST[i],300);hop=abs(math.sin(tl*5.5))*14 if tl>0.4 else 0
            ex=min(1,(b-t)/0.12);blit(fr,im,125,1790-150-hop,max(0.2,p),ex);return
def glitch(fr,t,fi):
    cuts=[0.0]+[a for a,b in S[1:]]
    for c in cuts:
        dt=t-(c-0.04)
        if 0<=dt<0.17:
            k=1-dt/0.17;rs=np.random.RandomState(int(fi*7+c*100)%9999);sh=int(22*k)+2
            fr[...,0]=np.roll(fr[...,0],sh,1);fr[...,2]=np.roll(fr[...,2],-sh,1)
            for _ in range(7):
                y=rs.randint(250,1750);hh=rs.randint(8,60);dx=rs.randint(-60,60);fr[y:y+hh]=np.roll(fr[y:y+hh],dx,1)
            if rs.rand()<0.5:cv2.add(fr,np.uint8([14,14,14]),fr)
            return
def render(fi):
    t=fi/FPS;sw=(3*math.sin(t*0.9),2*math.sin(t*1.3))
    fr=cv2.warpAffine(BG,np.float32([[1,0,sw[0]],[0,1,sw[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    night(fr,t)
    sh=fr.copy();cv2.ellipse(sh,(CX,1790),(190,26),0,0,360,(4,4,12),-1,cv2.LINE_AA);fr=cv2.addWeighted(sh,0.6,fr,0.4,0)
    br=1+0.012*math.sin(t*2*math.pi*0.9)
    lay=R.front_pose(t,wave_env(t),mouth_at(t))
    paste_char(fr,lay,CX,1790,1/br,br,1.0*math.sin(t*2*math.pi*0.45))
    draw_guest(fr,t)
    im=Image.new('RGBA',(430,76),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((3,3,427,73),22,fill=(17,17,17,255),outline=C.OR+(255,),width=4);d.text((215,38),'@omershowr',font=C.F(40),fill='white',anchor='mm');blit(fr,im,CX,105)
    draw_card(fr,t);draw_sub(fr,t);draw_bub(fr,t);rain(fr,t)
    glitch(fr,t,fi);return fr
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('fr',exist_ok=True)
    step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    for fi in range(a,b,step):
        cv2.imwrite(f'fr/{fi:05d}.jpg',render(fi),[cv2.IMWRITE_JPEG_QUALITY,94])
