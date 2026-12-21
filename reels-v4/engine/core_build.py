import sys,math,json,os,numpy as np,cv2,random
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import rigmod as R,cards as C,lib as K
W,H=1080,1920;CX=450;FPS=30
TM=C.TM;S=C.S;WD=C.WD;DUR=TM['dur'];N=int(DUR*FPS)+1
env=np.load('env.npy')
def mouth_at(t):
    i=int(t*100);a=env[max(0,i-6):i+7].mean() if i<len(env) else 0
    return float(min(1,(a/0.20))**0.8)
import vid as V
BG=V.BG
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
    for a,b in ((0.35,2.1),(S[-1][0]+0.4,DUR-0.3)):v=max(v,e((t-a)/0.4)*(1-e((t-(b-0.4))/0.4)))
    return v
def blit(fr,im,cx,cy,scale=1.0,alpha=1.0):
    if scale!=1.0:im=im.resize((max(4,int(im.width*scale)),max(4,int(im.height*scale))),Image.BILINEAR)
    a=np.asarray(im);x=int(cx-im.width/2);y=int(cy-im.height/2)
    x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+im.width),min(H,y+im.height)
    if x1<=x0 or y1<=y0:return
    s=a[y0-y:y1-y,x0-x:x1-x].astype(np.float32);al=s[...,3:4]/255*alpha;rgb=s[...,[2,1,0]]
    roi=fr[y0:y1,x0:x1].astype(np.float32);fr[y0:y1,x0:x1]=np.clip(roi*(1-al)+rgb*al,0,255).astype(np.uint8)
CARDS=K.cardlist(V.fns());CY0=540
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
BUB=V.bub(S)
def draw_bub(fr,t):
    for a,b,txt in BUB:
        if a<=t<b:
            im=Image.new('RGBA',(300,170),(0,0,0,0));d=ImageDraw.Draw(im)
            d.rounded_rectangle((8,8,292,118),38,fill=(255,255,255,255),outline=C.OR+(255,),width=5)
            d.polygon([(240,114),(268,114),(284,160)],fill=(255,255,255,255))
            f=C.fit(d,txt,250,50);d.text((150,63),txt,font=f,fill=(20,20,30),anchor='mm')
            p=C.back((t-a)/0.25);q=min(1,(b-t)/0.12);blit(fr,im,185,1135,0.2+0.8*p,q);return
GUEST=V.GUEST
def draw_guest(fr,t):
    for i,(a,b) in enumerate(S):
        if i in GUEST and a<=t<(b if i<len(S)-1 else DUR):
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
    V.bg_fx(fr,t)
    sh=fr.copy();cv2.ellipse(sh,(CX,1790),(190,26),0,0,360,V.SHADOW,-1,cv2.LINE_AA);fr=cv2.addWeighted(sh,0.6,fr,0.4,0)
    br=1+0.012*math.sin(t*2*math.pi*0.9)
    lay=R.front_pose(t,wave_env(t),mouth_at(t))
    paste_char(fr,lay,CX,1790,1/br,br,1.0*math.sin(t*2*math.pi*0.45))
    draw_guest(fr,t)
    im=Image.new('RGBA',(430,76),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((3,3,427,73),22,fill=(17,17,17,255),outline=C.OR+(255,),width=4);d.text((215,38),'@omershowr',font=C.F(40),fill='white',anchor='mm');blit(fr,im,CX,105)
    draw_card(fr,t);draw_sub(fr,t);draw_bub(fr,t);V.fg_fx(fr,t)
    glitch(fr,t,fi);return fr
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('fr',exist_ok=True)
    step=int(sys.argv[3]) if len(sys.argv)>3 else 1
    for fi in range(a,b,step):
        cv2.imwrite(f'fr/{fi:05d}.jpg',render(fi),[cv2.IMWRITE_JPEG_QUALITY,94])
