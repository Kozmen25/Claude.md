import cv2,numpy as np,math,subprocess,os
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;SC=1150/980
PAD=260;PB=40
def padl(im):return np.pad(im,((PAD,PB),(PAD,PAD),(0,0)))
F=padl(cv2.imread('kitT/on.png',cv2.IMREAD_UNCHANGED));S=padl(cv2.imread('kitT/yan_sol.png',cv2.IMREAD_UNCHANGED))
def P(pts):return [(x+PAD,y+PAD) for x,y in pts]
def over(dst,src):  # float RGBA (0..1 alpha, 0..255 rgb), non premult
    sa=src[...,3:4];da=dst[...,3:4];oa=sa+da*(1-sa)
    rgb=np.where(oa>1e-6,(src[...,:3]*sa+dst[...,:3]*da*(1-sa))/np.maximum(oa,1e-6),0)
    return np.concatenate([rgb,oa],2)
def tof(im):
    f=im.astype(np.float32);f[...,3]/=255.;return f
def rot(layer,pivot,ang,dark=1.0):
    h,w=layer.shape[:2];M=cv2.getRotationMatrix2D(pivot,ang,1.0)
    p=layer.copy();p[...,:3]*=p[...,3:4]  # premult for clean warp
    r=cv2.warpAffine(p,M,(w,h),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    a=r[...,3:4];r[...,:3]=np.where(a>1e-6,r[...,:3]/np.maximum(a,1e-6),0)*dark
    return r
def poly_mask(shape,pts):
    m=np.zeros(shape[:2],np.uint8);cv2.fillPoly(m,[np.array(pts,np.int32)],255);return m
# ---------- FRONT RIG ----------
Ff=tof(F);fh,fw=Ff.shape[:2]
def front_arm(side):  # side='R' viewer-right arm
    pts=[(262,250),(300,246),(322,300),(326,540),(322,560),(318,642),(262,642),(262,560),(258,420)]
    pts=P(pts)
    if side=='L': pts=[(fw-1-x,y) for x,y in pts]
    m=poly_mask(Ff.shape,pts)>0
    arm=Ff.copy();arm[~m]=0
    base=Ff.copy()
    sleeve=m.copy();sleeve[557+PAD:]=False
    yy_,xx_=np.mgrid[0:Ff.shape[0],0:Ff.shape[1]]
    pv=(244+PAD,272+PAD) if side=='R' else (fw-1-244-PAD,272+PAD)
    cap=((xx_-pv[0])**2+(yy_-pv[1])**2)<38**2
    base[sleeve&~cap,3]=0
    base[sleeve&cap,:3]=np.array(FILLF)*0.55
    hand=m.copy();hand[:557+PAD]=False;base[hand]=0
    pivot=(244+PAD,272+PAD) if side=='R' else (fw-1-244-PAD,272+PAD)
    return arm,base,pivot
FILLF=tuple(float(v) for v in np.median(Ff[(Ff[...,3]>.99)][:, :3][(Ff[(Ff[...,3]>.99)][:,:3].sum(1)<150)],0))
armR,baseF1,pvR=front_arm('R')
armL,baseF2,pvL=front_arm('L')
# combine base: apply both removals
baseF=Ff.copy()
for b,ff in ((baseF1,'R'),):
    chg=(b!=Ff).any(2);baseF[chg]=b[chg]
MOUTH_F=(163+PAD,170+PAD)
def mouth_overlay(layer,cx,cy,wd,op):
    if op<0.04:return layer
    o=np.zeros_like(layer);h=int(1+op*6)
    m=np.zeros(layer.shape[:2],np.uint8)
    cv2.ellipse(m,(cx,cy+h//3),(int(wd/2),h),0,0,360,255,-1,cv2.LINE_AA)
    m=cv2.GaussianBlur(m,(3,3),0).astype(np.float32)/255
    interior=np.array([35,22,60],np.float32)   # BGR dark red-brown
    out=layer.copy()
    a=m[...,None]
    out[...,:3]=out[...,:3]*(1-a)+interior*a
    out[...,3:4]=np.maximum(out[...,3:4],a)
    # lower lip
    lm=np.zeros(layer.shape[:2],np.uint8)
    cv2.ellipse(lm,(cx,cy+h//3+h-1),(int(wd/2)-3,3),0,0,180,255,-1,cv2.LINE_AA)
    la=(cv2.GaussianBlur(lm,(3,3),0).astype(np.float32)/255)[...,None]
    out[...,:3]=out[...,:3]*(1-la*0.8)+np.array([110,120,205],np.float32)*la*0.8
    # tongue hint
    return out
def front_pose(t,wave,talk):
    L=baseF.copy()
    angR=0
    if wave>0: angR=125*wave+9*math.sin(t*2*math.pi*2.2)*wave
    rl=rot(armR,pvR,angR)
    angL=-3*math.sin(t*2*math.pi*0.9)
    ll=rot(armL,pvL,angL)
    out=np.zeros_like(Ff)
    out=over(out,ll);out=over(out,L);out=over(out,rl)
    if wave>0.05:
        cap=np.zeros_like(out);yy_,xx_=np.mgrid[0:out.shape[0],0:out.shape[1]]
        m=(((xx_-pvR[0])**2+(yy_-pvR[1])**2)<34**2)
        cap[m,:3]=np.array(FILLF)*0.55;cap[m,3]=1.0
        cap[...,3]=cv2.GaussianBlur(cap[...,3],(7,7),0)
        out=over(out,cap)
    # talk: syllable-like openness
    op=0.0
    if isinstance(talk,float): op=talk
    elif talk: op=max(0,math.sin(t*2*math.pi*3.1)*0.6+math.sin(t*2*math.pi*5.3)*0.4)
    out=mouth_overlay(out,MOUTH_F[0],MOUTH_F[1],30,op)
    return out
# ---------- SIDE RIG (faces left) ----------
Sf=tof(S);sh,sw=Sf.shape[:2]
HIP=(115+PAD,556+PAD)
leg=Sf.copy();leg[:552+PAD]=0
upper=Sf.copy();upper[560+PAD:]=0
armpts=[(80,255),(190,255),(205,330),(190,540),(160,556),(140,556),(80,556),(60,540),(35,460),(45,330)]
armpts=P(armpts)
am=poly_mask(Sf.shape,armpts)>0;am[556+PAD:]=False
armS=upper.copy();armS[~am]=0
handm=poly_mask(Sf.shape,P([(70,556),(145,556),(145,645),(70,645)]))>0
handlayer=Sf.copy();handlayer[~handm]=0
armS=over(armS,handlayer)
upper_base=upper.copy();upper_base[am,:3]=FILLF
# remove the hand from base legs layer (hand sits on pants): carve from leg layer
PANTS=tuple(float(v) for v in np.median(Sf[PAD+700:PAD+800,PAD+90:PAD+140][...,:3].reshape(-1,3),0))
leg_base=leg.copy()
_rgb=np.clip(leg_base[...,:3],0,255).astype(np.uint8)
_rgb=cv2.inpaint(_rgb,(handm&(leg_base[...,3]>0.5)).astype(np.uint8)*255,9,cv2.INPAINT_TELEA)
leg_base[...,:3]=_rgb
SPIV=(128+PAD,267+PAD)
def side_pose(ph):
    s=math.sin(ph);bob=abs(math.cos(ph))*0   # bob applied at placement
    out=np.zeros_like(Sf)
    out=over(out,rot(leg_base,HIP,-16*s,0.7))   # back leg
    out=over(out,rot(armS,SPIV,16*s,0.75))      # far arm swing
    out=over(out,rot(leg_base,HIP,16*s))        # front leg
    out=over(out,upper_base)
    out=over(out,rot(armS,SPIV,-18*s))
    return out
