import sys,math,json,os,numpy as np,cv2,random
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import rigmod as R,cards as C
W,H=1080,1920;CX=450;FPS=30
TM=C.TM;S=C.S;WD=C.WD;DUR=TM['dur'];N=int(DUR*FPS)+1
env=np.load('env.npy')
def mouth_at(t):
    i=int(t*100);a=env[max(0,i-6):i+7].mean() if i<len(env) else 0
    return float(min(1,(a/0.20))**0.8)
# ---------- background ----------
def make_bg():
    rng=np.random.RandomState(7)
    y=np.arange(H,dtype=np.float32)[:,None];bg=np.zeros((H,W,3),np.float32)
    stops=[(0,(40,16,12)),(500,(95,45,60)),(850,(120,90,200)),(1000,(120,170,255)),(1010,(70,60,50)),(1400,(40,30,24)),(1470,(25,22,20)),(H,(18,22,30))]
    # BGR stops
    xs=[s[0] for s in stops]
    for ch in range(3):
        bg[...,ch]=np.interp(y[:,0],xs,[s[1][ch] for s in stops])[:,None]
    # stars
    for _ in range(90):
        cv2.circle(bg,(rng.randint(0,W),rng.randint(250,700)),1,(235,235,255),-1)
    cv2.circle(bg,(160,380),44,(215,230,245),-1,cv2.LINE_AA);cv2.circle(bg,(176,372),40,(60,35,55),-1,cv2.LINE_AA)
    # far shore skyline (istanbul silhouette)
    sk=np.zeros((H,W),np.uint8);base=1006
    cv2.rectangle(sk,(0,base-26),(W,base),255,-1)
    for x in range(0,W,38):cv2.rectangle(sk,(x,base-24-rng.randint(0,40)),(x+30,base),255,-1)
    for cx,r in [(300,64),(640,52),(900,44)]:
        cv2.ellipse(sk,(cx,base-30),(r,int(r*.8)),0,180,360,255,-1);cv2.rectangle(sk,(cx-r,base-30),(cx+r,base),255,-1)
        for dx in (-r-14,r+14):
            cv2.rectangle(sk,(cx+dx-5,base-170-r//2),(cx+dx+5,base),255,-1);cv2.triangle=None
            cv2.fillPoly(sk,[np.array([(cx+dx-8,base-170-r//2),(cx+dx+8,base-170-r//2),(cx+dx,base-210-r//2)])],255)
    bg[sk>0]=(46,30,40)
    for _ in range(140):
        x=rng.randint(0,W);yy=rng.randint(base-60,base-4)
        if sk[yy,x]>0:bg[yy,x]=(120,210,255)
    # bridge
    for tx in (200,860):
        cv2.rectangle(bg,(tx-12,760),(tx+12,base),(40,28,34),-1)
        cv2.rectangle(bg,(tx-12,790),(tx+12,800),(50,36,44),-1)
    cv2.line(bg,(0,base-12),(W,base-12),(52,38,46),6)
    for a,b_,sag in [(-200,200,150),(200,860,190),(860,1280,150)]:
        xs_=np.linspace(a,b_,60);ys=770+sag*(1-((xs_-(a+b_)/2)/((b_-a)/2))**2)*-1+sag
        pts=np.stack([xs_,770+ (sag)*(1-(1-((xs_-(a+b_)/2)/((b_-a)/2))**2))*0+ sag*(1-((xs_-(a+b_)/2)/((b_-a)/2))**2)*-0.0+ sag*(((xs_-(a+b_)/2)/((b_-a)/2))**2)],1).astype(np.int32)
        cv2.polylines(bg,[pts.reshape(-1,1,2)],False,(70,52,64),3,cv2.LINE_AA)
    # water + reflections
    wy0=1010
    for k in range(60):
        yy=rng.randint(wy0+6,1360);x=rng.randint(0,W);ln=rng.randint(30,160)
        cv2.line(bg,(x,yy),(x+ln,yy),(70+rng.randint(0,60),110+rng.randint(0,60),190+rng.randint(0,50)),2,cv2.LINE_AA)
    # deck floor planks
    for i,yy in enumerate(range(1470,H,56)):
        cv2.line(bg,(0,yy),(W,yy),(14,16,22),3)
        for xx in range(-(i%2)*120,W,240):cv2.line(bg,(xx,yy),(xx,yy+56),(14,16,22),2)
    # railing
    cv2.rectangle(bg,(0,1352),(W,1372),(205,205,215),-1);cv2.rectangle(bg,(0,1372),(W,1384),(120,120,135),-1)
    for x in range(30,W,90):cv2.rectangle(bg,(x,1384),(x+12,1470),(170,170,185),-1)
    cv2.rectangle(bg,(0,1440),(W,1470),(60,60,70),-1)
    # snow on rail
    for x in range(0,W,6):cv2.circle(bg,(x,1352-rng.randint(0,6)),rng.randint(5,9),(250,250,255),-1,cv2.LINE_AA)
    # wreath (left) and simit (right) on rail
    cv2.circle(bg,(120,1290),52,(40,110,40),20,cv2.LINE_AA)
    for a in np.linspace(0,6.28,14):cv2.circle(bg,(int(120+52*math.cos(a)),int(1290+52*math.sin(a))),5,(60,60,230),-1,cv2.LINE_AA)
    cv2.fillPoly(bg,[np.array([(100,1248),(120,1262),(140,1248),(130,1272),(110,1272)])],(40,40,200))
    cv2.circle(bg,(790,1318),40,(70,150,215),19,cv2.LINE_AA);cv2.circle(bg,(790,1318),40,(95,175,235),4,cv2.LINE_AA)
    for a in np.linspace(0,6.28,26):cv2.circle(bg,(int(790+40*math.cos(a)),int(1318+40*math.sin(a))),1,(210,235,250),-1)
    return np.clip(bg,0,255).astype(np.uint8)
BG=make_bg()
vig=np.ones((H,W),np.float32);yy,xx=np.mgrid[0:H,0:W];vig=1-0.38*np.clip(((xx-540)/760)**2+((yy-960)/1250)**2,0,1);vig=vig[...,None].astype(np.float32)
BG=np.clip(BG*vig,0,255).astype(np.uint8)
# fairy lights
LIGHTS=[(int(x),int(205+38*math.sin((x/W)*math.pi*2.2)),random.Random(int(x)).choice([(60,60,255),(80,230,255),(90,255,120),(255,170,70),(255,90,220)])) for x in range(30,W,62)]
rng=np.random.RandomState(3);FL=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(70,170),rng.uniform(1.5,5),rng.uniform(0,6.28)) for _ in range(150)]
def lights(fr,t):
    ov=np.zeros((H,W,3),np.uint8)
    pts=np.array([(x,y) for x,y,_ in LIGHTS],np.int32);cv2.polylines(ov,[pts.reshape(-1,1,2)],False,(30,30,34),3,cv2.LINE_AA)
    for i,(x,y,c) in enumerate(LIGHTS):
        b=0.55+0.45*math.sin(t*3+i*1.7);cv2.circle(ov,(x,y+10),9,tuple(int(v*b) for v in c),-1,cv2.LINE_AA)
    g=cv2.GaussianBlur(cv2.resize(ov,(W//4,H//4)),(0,0),5);g=cv2.resize(g,(W,H))
    cv2.add(fr,ov,fr);cv2.add(fr,(g*1.6).clip(0,255).astype(np.uint8),fr)
def snow(fr,t):
    for x0,y0,sp,r,ph in FL:
        x=(x0+25*math.sin(t*1.2+ph))%W;y=(y0+sp*t)%(H+20)-10
        cv2.circle(fr,(int(x),int(y)),int(r),(250,250,255),-1,cv2.LINE_AA)
# ---------- character ----------
SCc=770/980
def paste_char(fr,lay,cx,foot,sx=1,sy=1,rot=0.0):
    h,w=lay.shape[:2];nw,nh=max(2,int(w*SCc*sx)),max(2,int(h*SCc*sy))
    p=lay.copy();p[...,:3]*=p[...,3:4];r=cv2.resize(p,(nw,nh),interpolation=cv2.INTER_AREA)
    if rot:
        M=cv2.getRotationMatrix2D((nw/2,nh),rot,1.0);r=cv2.warpAffine(r,M,(nw,nh),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    x=int(cx-nw/2);y=int(foot+R.PB*SCc*sy-nh)
    x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+nw),min(H,y+nh)
    a=r[y0-y:y1-y,x0-x:x1-x,3:4];rgb=r[y0-y:y1-y,x0-x:x1-x,:3]  # premult
    roi=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=np.clip(roi*(1-a)+rgb,0,255).astype(np.uint8)
def wave_env(t):
    def seg(a,b):return R.__dict__['math'].sin(0) if False else (0)
    def e(x):x=min(1,max(0,x));return x*x*(3-2*x)
    v=0
    for a,b in ((0.35,2.1),(31.6,34.0)):
        v=max(v,e((t-a)/0.4)*(1-e((t-(b-0.4))/0.4)))
    return v
# ---------- overlays ----------
def blit(fr,im,cx,cy,scale=1.0,alpha=1.0):
    if scale!=1.0:im=im.resize((max(4,int(im.width*scale)),max(4,int(im.height*scale))),Image.BILINEAR)
    a=np.asarray(im);x=int(cx-im.width/2);y=int(cy-im.height/2)
    x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+im.width),min(H,y+im.height)
    if x1<=x0 or y1<=y0:return
    s=a[y0-y:y1-y,x0-x:x1-x].astype(np.float32);al=s[...,3:4]/255*alpha
    rgb=s[...,2::-1] if False else s[...,[2,1,0]]
    roi=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=np.clip(roi*(1-al)+rgb*al,0,255).astype(np.uint8)
CARDS=C.cardlist();CY0=520
def draw_card(fr,t):
    for i,(a,b,fn) in enumerate(CARDS):
        if a<=t<b+0.0:
            tl=t-a;im=fn(tl);pop=C.back(tl/0.32);sc=0.55+0.45*pop if i>0 else 0.88+0.12*pop
            al=min(1,0.25+tl/0.12) if i>0 else 1.0
            ex=(b-t)
            if ex<0.1:al*=max(0,ex/0.1)
            yoff=-(1-C.eo(tl/0.3))*30 if i>0 else 0
            blit(fr,im,CX,CY0+yoff,max(0.1,sc),al);return i
    return -1
SUBS=[]
def build_subs():
    cur=[];ch=[]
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
            pop=C.back((t-a)/0.18);blit(fr,im,CX,935,0.85+0.15*pop,min(1,(t-a)/0.08+0.4));return
BUB=[(5.95,7.3,'Proje aç!'),(23.3,25.4,'Dikkat!'),(31.6,33.4,'Gönder!')]
def draw_bub(fr,t):
    for a,b,txt in BUB:
        if a<=t<b:
            im=Image.new('RGBA',(300,170),(0,0,0,0));d=ImageDraw.Draw(im)
            d.rounded_rectangle((8,8,292,118),38,fill=(255,255,255,255),outline=C.OR+(255,),width=5)
            d.polygon([(240,114),(268,114),(284,160)],fill=(255,255,255,255))
            f=C.fit(d,txt,250,50);d.text((150,63),txt,font=f,fill=(20,20,30),anchor='mm')
            p=C.back((t-a)/0.25);q=min(1,(b-t)/0.12);blit(fr,im,185,1135,0.2+0.8*p,q);return
def glitch(fr,t,fi):
    # transition glitches at card boundaries + intro
    cuts=[0.0]+[a for a,b in S[1:]]
    for c in cuts:
        dt=t-(c-0.04)
        if 0<=dt<0.17:
            k=1-dt/0.17;rs=np.random.RandomState(int(fi*7+c*100)%9999)
            sh=int(22*k)+2
            fr[...,0]=np.roll(fr[...,0],sh,1);fr[...,2]=np.roll(fr[...,2],-sh,1)
            for _ in range(7):
                y=rs.randint(250,1750);hh=rs.randint(8,60);dx=rs.randint(-60,60)
                fr[y:y+hh]=np.roll(fr[y:y+hh],dx,1)
            if rs.rand()<0.5:cv2.add(fr,np.uint8([14,14,14]),fr)
            return
def render(fi):
    t=fi/FPS
    sw=(3*math.sin(t*0.9),2*math.sin(t*1.3))
    fr=cv2.warpAffine(BG,np.float32([[1,0,sw[0]],[0,1,sw[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    lights(fr,t)
    # shadow
    sh=fr.copy();cv2.ellipse(sh,(CX,1790),(190,26),0,0,360,(5,5,8),-1,cv2.LINE_AA);fr=cv2.addWeighted(sh,0.5,fr,0.5,0)
    br=1+0.012*math.sin(t*2*math.pi*0.9)
    lay=R.front_pose(t,wave_env(t),mouth_at(t))
    paste_char(fr,lay,CX,1790,1/br,br,1.0*math.sin(t*2*math.pi*0.45))
    snow(fr,t)
    # brand tag
    im=Image.new('RGBA',(430,76),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((3,3,427,73),22,fill=(17,17,17,255),outline=C.OR+(255,),width=4);d.text((215,38),'@omershowr',font=C.F(40),fill='white',anchor='mm');blit(fr,im,CX,105)
    draw_card(fr,t);draw_sub(fr,t);draw_bub(fr,t)
    glitch(fr,t,fi)
    return fr
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('fr',exist_ok=True)
    step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    for fi in range(a,b,step):
        cv2.imwrite(f'fr/{fi:05d}.jpg',render(fi),[cv2.IMWRITE_JPEG_QUALITY,94])
