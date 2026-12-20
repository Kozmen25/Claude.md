import sys,math,json,os,numpy as np,cv2,random
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import rigmod as R,cards as C,cards2 as K
W,H=1080,1920;CX=450;FPS=30
TM=C.TM;S=C.S;WD=C.WD;DUR=TM['dur'];N=int(DUR*FPS)+1
env=np.load('env.npy')
def mouth_at(t):
    i=int(t*100);a=env[max(0,i-6):i+7].mean() if i<len(env) else 0
    return float(min(1,(a/0.20))**0.8)
# ---------- background: Kapadokya gündoğumu ----------
def rock(bg,cx,base,hgt,wd,col,cap,rng,light):
    # peri bacası: tapering body + cap
    top=base-hgt;pts=[]
    for k in range(0,21):
        f=k/20;y=base-hgt*f;w=wd*(0.5+0.5*(1-f)**0.8)*(1+0.05*math.sin(f*9+cx))
        pts.append((cx-w/2,y))
    for k in range(20,-1,-1):
        f=k/20;y=base-hgt*f;w=wd*(0.5+0.5*(1-f)**0.8)*(1+0.05*math.sin(f*9+cx))
        pts.append((cx+w/2,y))
    cv2.fillPoly(bg,[np.array(pts,np.int32)],col,cv2.LINE_AA)
    # lit side (sun on right)
    lp=[(p[0]+(wd*0.18 if i>20 else 0),p[1]) for i,p in enumerate(pts)]
    side=np.array([p for p in pts[21:]]+[(cx+wd*0.05*(1-(base-p[1])/hgt),p[1]) for p in pts[20::-1]][::1],np.int32)
    cv2.fillPoly(bg,[side],light,cv2.LINE_AA)
    cv2.ellipse(bg,(int(cx),int(top)),(int(wd*0.34),int(wd*0.16)),0,180,360,cap,-1,cv2.LINE_AA)
    cv2.ellipse(bg,(int(cx),int(top)),(int(wd*0.34),int(wd*0.07)),0,0,180,tuple(int(v*0.8) for v in cap),-1,cv2.LINE_AA)
def balloon(c1,c2,w=170):
    h=int(w*1.35);im=np.zeros((h+90,w,4),np.uint8);pil=Image.new('RGBA',(w,h+90),(0,0,0,0));d=ImageDraw.Draw(pil)
    n=8
    d.ellipse((2,2,w-3,int(h*0.86)),fill=c1+(255,))
    for i in range(n):
        if i%2==0:continue
        x0=w/2+(i-n/2)*w/n;x1=w/2+(i+1-n/2)*w/n
        d.pieslice((2,2,w-3,int(h*0.86)),0,0,fill=c2+(255,)) if False else None
    # gores via polygon clipping
    m=Image.new('L',pil.size,0);ImageDraw.Draw(m).ellipse((2,2,w-3,int(h*0.86)),fill=255)
    st=Image.new('RGBA',pil.size,(0,0,0,0));sd=ImageDraw.Draw(st)
    for i in range(n):
        if i%2:sd.polygon([(w/2+(i-n/2)*w/n*0.0+ (i-n/2)*w/n*1.2,0),(w/2+(i+1-n/2)*w/n*1.2,0),(w/2+(i+1-n/2)*w/n*0.35,h*0.9),(w/2+(i-n/2)*w/n*0.35,h*0.9)],fill=c2+(255,))
    pil.paste(st,(0,0),Image.composite(st.split()[3],Image.new('L',pil.size,0),m))
    d.polygon([(w*0.38,h*0.84),(w*0.62,h*0.84),(w*0.56,h*0.97),(w*0.44,h*0.97)],fill=(60,40,30,255))
    d.line((w*0.4,h*0.9,w*0.44,h+30),fill=(60,40,30,255),width=2);d.line((w*0.6,h*0.9,w*0.56,h+30),fill=(60,40,30,255),width=2)
    d.rectangle((w*0.42,h+28,w*0.58,h+60),fill=(150,95,50,255))
    d.ellipse((w*0.2,h*0.12,w*0.45,h*0.34),fill=(255,255,255,70))
    a=np.asarray(pil);return a
def make_bg():
    rng=np.random.RandomState(11)
    y=np.arange(H,dtype=np.float32);bg=np.zeros((H,W,3),np.float32)
    stops=[(0,(70,24,44)),(380,(110,50,120)),(760,(150,95,215)),(930,(110,150,255)),(1010,(150,215,255)),(1040,(170,230,255)),(1100,(110,150,215)),(1500,(70,95,150)),(H,(40,52,90))]
    xs=[s[0] for s in stops]
    for ch in range(3):bg[...,ch]=np.interp(y,xs,[s[1][ch] for s in stops])[:,None]
    for _ in range(70):cv2.circle(bg,(rng.randint(0,W),rng.randint(0,520)),1,(235,225,255),-1)
    # sun glow
    yy,xx=np.mgrid[0:1100,0:W].astype(np.float32);d2=np.sqrt((xx-740)**2+((yy-1010)*1.15)**2)
    g=np.exp(-d2/190)[...,None]*np.array([120,190,255],np.float32);bg[:1100]+=g
    cv2.circle(bg,(740,1000),84,(215,245,255),-1,cv2.LINE_AA)
    # far ridges
    for base,col,amp,ph in ((1030,(135,100,165),38,0.7),(1060,(105,76,150),46,1.9)):
        pts=[(x,base-amp*(0.5+0.5*math.sin(x/130+ph))-amp*0.5*math.sin(x/47+ph*2)) for x in range(-10,W+20,10)]
        cv2.fillPoly(bg,[np.array(pts+[(W+20,H),(-10,H)],np.int32)],col,cv2.LINE_AA)
    # fairy chimneys layers
    L=[(1130,(80,105,170),(110,150,215),(70,90,150),0.55,[(120,150,80),(330,190,100),(520,120,70),(900,170,90),(1010,110,60)]),
       (1290,(56,80,140),(96,130,195),(52,72,125),0.8,[(40,220,120),(250,260,150),(640,230,130),(820,300,160),(1050,210,110)]),
       (1480,(40,58,112),(78,108,170),(36,52,100),1.0,[(70,330,170),(300,270,140),(560,360,180),(880,300,150)])]
    for base,col,light,cap,sc,lst in L:
        cv2.rectangle(bg,(0,base),(W,base+60),col,-1)
        for cx,hg,wd in lst:rock(bg,cx,base,int(hg*sc*1.1),int(wd*sc*1.1),col,tuple(int(v*0.82) for v in cap),rng,light)
    # ground
    pts=[(x,1450+20*math.sin(x/160)) for x in range(-10,W+20,10)]
    cv2.fillPoly(bg,[np.array(pts+[(W+20,H),(-10,H)],np.int32)],(46,70,118),cv2.LINE_AA)
    for k in range(40):
        yy_=rng.randint(1480,H);x=rng.randint(0,W);cv2.line(bg,(x,yy_),(x+rng.randint(40,200),yy_),(58,84,136),2)
    for _ in range(26):
        x=rng.randint(0,W);yb=rng.randint(1500,1860);r=rng.randint(10,38)
        cv2.ellipse(bg,(x,yb),(r,int(r*.6)),0,0,360,(38,56,100),-1,cv2.LINE_AA);cv2.ellipse(bg,(x+r//4,yb-r//5),(int(r*.7),int(r*.35)),0,0,360,(70,98,150),-1,cv2.LINE_AA)
    return np.clip(bg,0,255).astype(np.uint8)
BG=make_bg()
yy,xx=np.mgrid[0:H,0:W];vig=(1-0.34*np.clip(((xx-540)/760)**2+((yy-960)/1250)**2,0,1))[...,None].astype(np.float32)
BG=np.clip(BG*vig,0,255).astype(np.uint8)
BAL=[(balloon((60,60,235),(240,240,250)),0.60,90,380,24,2.0),(balloon((60,170,250),(250,250,255),),0.95,640,300,-30,1.3),(balloon((200,80,60),(250,200,60)),0.75,820,620,18,1.7),
     (balloon((80,200,90),(250,240,240)),0.5,260,720,-14,2.4),(balloon((200,60,200),(80,220,250)),1.15,420,520,34,0.9),(balloon((40,120,240),(250,230,200)),0.45,960,820,-10,2.8),(balloon((60,60,235),(255,200,60)),0.55,640,860,12,2.1)]
rng=np.random.RandomState(3);DM=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(25,80),rng.uniform(1.2,3.6),rng.uniform(0,6.28)) for _ in range(110)]
def blitc(fr,a,cx,cy,sc=1.0):
    h,w=a.shape[:2];nw,nh=max(2,int(w*sc)),max(2,int(h*sc));r=cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA)
    x=int(cx-nw/2);y=int(cy-nh/2);x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+nw),min(H,y+nh)
    if x1<=x0 or y1<=y0:return
    s=r[y0-y:y1-y,x0-x:x1-x].astype(np.float32);al=s[...,3:4]/255;rgb=s[...,[2,1,0]]
    roi=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=np.clip(roi*(1-al)+rgb*al,0,255).astype(np.uint8)
def balloons(fr,t):
    for a,sc,x0,y0,vx,ph in BAL:
        x=(x0+vx*t*1.4+60)%(W+240)-120;y=y0+14*math.sin(t*0.8+ph)-t*7
        # slight tint to fit dawn light
        blitc(fr,a,x,y,sc)
def dust(fr,t):
    for x0,y0,sp,r,ph in DM:
        x=(x0+25*math.sin(t*0.9+ph))%W;y=(y0-sp*t)%(H+20)-10
        cv2.circle(fr,(int(x),int(y)),int(r),(170,215,255),-1,cv2.LINE_AA)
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
BUB=[(0.55,1.95,'Bedava!'),(S[4][0]+0.15,S[4][0]+1.9,'Her model!'),(S[7][0]+0.2,S[7][0]+2.0,'Kodu açık!'),(S[9][0]+0.1,S[9][0]+1.6,'Gönder!')]
def draw_bub(fr,t):
    for a,b,txt in BUB:
        if a<=t<b:
            im=Image.new('RGBA',(300,170),(0,0,0,0));d=ImageDraw.Draw(im)
            d.rounded_rectangle((8,8,292,118),38,fill=(255,255,255,255),outline=C.OR+(255,),width=5)
            d.polygon([(240,114),(268,114),(284,160)],fill=(255,255,255,255))
            f=C.fit(d,txt,250,50);d.text((150,63),txt,font=f,fill=(20,20,30),anchor='mm')
            p=C.back((t-a)/0.25);q=min(1,(b-t)/0.12);blit(fr,im,185,1135,0.2+0.8*p,q);return
GUEST={0:'robo',1:'robo',2:'kus',3:'kus',4:'kutu',7:'robo'}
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
    balloons(fr,t)
    sh=fr.copy();cv2.ellipse(sh,(CX,1790),(190,26),0,0,360,(10,14,30),-1,cv2.LINE_AA);fr=cv2.addWeighted(sh,0.5,fr,0.5,0)
    br=1+0.012*math.sin(t*2*math.pi*0.9)
    lay=R.front_pose(t,wave_env(t),mouth_at(t))
    paste_char(fr,lay,CX,1790,1/br,br,1.0*math.sin(t*2*math.pi*0.45))
    draw_guest(fr,t);dust(fr,t)
    im=Image.new('RGBA',(430,76),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((3,3,427,73),22,fill=(17,17,17,255),outline=C.OR+(255,),width=4);d.text((215,38),'@omershowr',font=C.F(40),fill='white',anchor='mm');blit(fr,im,CX,105)
    draw_card(fr,t);draw_sub(fr,t);draw_bub(fr,t)
    glitch(fr,t,fi);return fr
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('fr',exist_ok=True)
    step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    for fi in range(a,b,step):
        cv2.imwrite(f'fr/{fi:05d}.jpg',render(fi),[cv2.IMWRITE_JPEG_QUALITY,94])
