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
        windows(x,x+w,base-h,base,[(255,200,110),(150,230,255),(255,150,200)],0.16,(6,9),(16,22))
        if rng.rand()<0.4:cv2.rectangle(bg,(x+w//2-2,base-h-60),(x+w//2+2,base-h),rgb((44,26,84)),-1);cv2.circle(bg,(x+w//2,base-h-62),4,rgb((255,70,70)),-1)
        x+=w+rng.randint(0,14)
    # near buildings (left and right) with neon signs
    near=[(-30,300,1300,(26,18,52)),(300,520,820,(30,20,58)),(520,780,1020,(24,16,48)),(780,1130,1240,(28,18,54))]
    for x0,x1,h,col in near:
        base=1500;cv2.rectangle(bg,(x0,base-h),(x1,base+80),rgb(col),-1)
        cv2.rectangle(bg,(x0,base-h),(x1,base-h+10),rgb((60,40,100)),-1)
        windows(x0,x1,base-h,base-120,[(255,190,100),(255,225,150),(120,210,255)],0.22)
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
