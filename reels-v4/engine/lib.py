import math,os
from PIL import Image,ImageDraw
import cards as C
from cards import F,OR,WH,GR,CY,GN,RD,CW,eo,back,panel,ctext,fit,S,WD,DUR
IM='/home/claude/work/v4/img/';B3='/home/claude/work/v3/img/';BL='/home/claude/work/v2/blend/';V3='/home/claude/work/v3/';V4='/home/claude/work/v4/'
_c={}
def ld(path,box=None,fitwh=None,circle=False,white=False,cover=None):
    k=(path,box,fitwh,circle,white,cover)
    if k in _c:return _c[k]
    im=Image.open(path).convert('RGBA')
    if box:im=im.crop(box)
    if white:
        a=im.split()[3];im=Image.new('RGBA',im.size,(255,255,255,255));im.putalpha(a)
    if cover:
        w,h=cover;r=max(w/im.width,h/im.height);im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
        l=(im.width-w)//2;t=(im.height-h)//2;im=im.crop((l,t,l+w,t+h))
    elif fitwh:im.thumbnail(fitwh,Image.LANCZOS)
    if circle:
        m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse((0,0,im.width-1,im.height-1),fill=255);im.putalpha(m)
    _c[k]=im;return im
PATH={'robo':BL,'kutu':BL,'kus':BL,'defter':V3,'sunucu':V3,'kalem':V3,'yildiz':V4,'cip':V4,'mikro':V4}
def ch(name,h):
    p=PATH[name]+name+'.png';im=Image.open(p).convert('RGBA');bb=im.split()[3].getbbox()
    return ld(p,box=bb,fitwh=(900,h))
def pst(base,im,cx,cy,sc=1.0,al=1.0,rot=0):
    if sc!=1:im=im.resize((max(2,int(im.width*sc)),max(2,int(im.height*sc))),Image.BILINEAR)
    if rot:im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    if al<1:
        im=im.copy();im.putalpha(im.split()[3].point(lambda v:int(v*al)))
    base.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def pop(tl,t0,dur=0.32):return back((tl-t0)/dur)
def bob(tl,k=0,a=6,f=1.6):return a*math.sin(tl*2*math.pi/f+k)
def src(d,h,txt):d.text((CW//2,h-36),txt,font=F(24,False),fill=GR,anchor='mm')
def framed(img,col=OR):
    fr=Image.new('RGBA',(img.width+12,img.height+12),col+(255,));fr.paste(img,(6,6));return fr
def chip(txt,w,h,fillc=(30,34,58,255),tc=WH,sz=34,outc=OR):
    c=Image.new('RGBA',(w,h),(0,0,0,0));cd=ImageDraw.Draw(c);cd.rounded_rectangle((0,0,w-1,h-1),h//3,fill=fillc,outline=outc+(255,),width=4)
    cd.text((w//2,h//2),txt,font=fit(cd,txt,w-30,sz),fill=tc,anchor='mm');return c
def tile(path,sz=190,white=True,pad=24,bg=(245,245,250,255),fitwh=None):
    t=Image.new('RGBA',(sz,sz),(0,0,0,0));td=ImageDraw.Draw(t);td.rounded_rectangle((0,0,sz-1,sz-1),34,fill=bg,outline=OR+(255,),width=5)
    lg=ld(path,fitwh=fitwh or (sz-2*pad,sz-2*pad));t.paste(lg,((sz-lg.width)//2,(sz-lg.height)//2),lg);return t
_im={}
def raw(name):
    if name not in _im:_im[name]=Image.open(IM+name).convert('RGB')
    return _im[name]
def win(name,cover,cy0,cy1,zoom=1.0,cx=None,dur=3.5,tl=0.0,ytop=0):
    """kaydırmalı ekran görüntüsü penceresi: cy0->cy1 (piksel), zoom>=1"""
    im=raw(name);W0,H0=im.size;cw,ch_=cover
    ww=W0/zoom;wh=ww*ch_/cw
    if wh>H0:wh=H0;ww=wh*cw/ch_
    u=eo(tl/dur);cy=cy0+(cy1-cy0)*u;cxx=(W0/2 if cx is None else cx)
    x0=min(max(0,cxx-ww/2),W0-ww);y0=min(max(ytop,cy-wh/2),H0-wh)
    return im.crop((int(x0),int(y0),int(x0+ww),int(y0+wh))).resize((cw,ch_),Image.BILINEAR).convert('RGBA')
def title_lines(d,lines,y0=64,sz=56,gap=0):
    y=y0
    for txt,col,s in lines:
        ctext(d,y,txt,col,s or sz,maxw=CW-110);y+=int((s or sz)*1.18)+gap
# ---------- kart üreticiler ----------
def shot_card(title,img,cy0,cy1=None,zoom=1.0,cover=(690,320),cx=None,chips=(),char=None,srct='',h=640,logo=None,tcol=OR,sub=None,ytop=0,t0=0.25,dur=3.5):
    if cy1 is None:cy1=cy0
    def fn(tl):
        im=panel(h);d=ImageDraw.Draw(im)
        ty=62
        if logo:
            lg=ld(logo[0],fitwh=logo[1],white=(len(logo)>2 and logo[2]));pst(im,lg,70+logo[1][0]//2-30,ty+6,max(0.3,pop(tl,0.0,0.4)))
            ctext(d,ty+4,title,tcol,52,maxw=470,x=CW//2+90)
        else:ctext(d,ty+4,title,tcol,56,maxw=CW-110)
        if sub:ctext(d,ty+62,sub,WH,34,maxw=CW-110,b=False)
        top=112 if not sub else 150;bot=h-62 if not chips else h-128;sy=(top+bot)/2
        s=win(img,cover,cy0,cy1,zoom,cx,dur,tl-t0,ytop);p=pop(tl,t0,0.4)
        if p>1e-3:pst(im,framed(s),CW//2,sy+(1-eo((tl-t0)/0.4))*40,max(0.2,p))
        for i,(t,col) in enumerate(chips):
            q=pop(tl,1.0+0.45*i,0.3);n=len(chips);w=(CW-80)//n-14
            if q>1e-3:pst(im,chip(t,w,66,sz=30,outc=col),40+14+w//2+i*(w+14)+ (0),h-90+bob(tl,i,4,1.3),max(0.2,q))
        if char:pst(im,ch(char[0],char[1]),char[2],char[3],max(0.2,pop(tl,0.5,0.4)))
        if srct:src(d,h,srct)
        return im
    return fn
def logos_card(title,items,srct='',h=600,sub=None,tcol=OR,char=None,tl0=0.3,step=0.6,sz=190,cy=300):
    # items: [(file,label)]
    def fn(tl):
        im=panel(h);d=ImageDraw.Draw(im);ctext(d,72,title,tcol,58,maxw=CW-100)
        if sub:ctext(d,132,sub,WH,34,maxw=CW-100,b=False)
        n=len(items);gap=(CW-60-n*sz)/(n+1) if n<=3 else (CW-60-3*sz)/4
        for i,(f,lab) in enumerate(items):
            row=i//3;col=i%3;cnt=min(3,n-row*3);g=(CW-60-cnt*sz)/(cnt+1)
            x=30+g*(col+1)+sz*col+sz/2;y=cy+row*(sz+60)+(30 if sub else 0)
            p=pop(tl,tl0+step*i,0.4)
            if p<=1e-3:continue
            pst(im,tile(IM+f if not f.startswith('/') else f,sz),x,y+bob(tl,i*1.3,7,2.0),max(0.2,p))
            if p>0.8:ctext(d,y+sz//2+32,lab,WH,32,maxw=sz+40,x=int(x))
        if char:pst(im,ch(char[0],char[1]),char[2],char[3],max(0.2,pop(tl,1.0,0.4)))
        if srct:src(d,h,srct)
        return im
    return fn
def num_card(top,val,fmt,sub,sub2=None,srct='',h=600,char=None,col=OR,logo=None,t_count=1.4,big=150):
    def fn(tl):
        im=panel(h);d=ImageDraw.Draw(im)
        if logo:
            lg=ld(logo[0],fitwh=logo[1],white=logo[2] if len(logo)>2 else False);pst(im,lg,CW//2,95+bob(tl),max(0.3,pop(tl,0.0,0.4)))
        ctext(d,190 if logo else 120,top,WH,50,maxw=CW-100)
        v=val*eo((tl-0.4)/t_count);ctext(d,330,fmt(v),col,big,maxw=CW-80)
        ctext(d,455,sub,WH,44,maxw=CW-100)
        if sub2:ctext(d,515,sub2,GR,34,maxw=CW-100,b=False)
        if char:pst(im,ch(char[0],char[1]),char[2],char[3],max(0.2,pop(tl,0.8,0.4)))
        if srct:src(d,h,srct)
        return im
    return fn
def vs_card(title,rows,unit='%',pre='',vmax=None,srct='',h=640,sub=None,t0=0.4,char=None):
    # rows: [(label,value,color)]
    def fn(tl):
        im=panel(h);d=ImageDraw.Draw(im);ctext(d,70,title,OR,56,maxw=CW-100)
        if sub:ctext(d,128,sub,WH,32,maxw=CW-100,b=False)
        vm=vmax or max(r[1] for r in rows)*1.15;y=210 if sub else 190;bh=64;gp=(h-y-110)/max(1,len(rows))
        for i,(lab,v,col) in enumerate(rows):
            yy=y+i*gp;p=eo((tl-t0-0.35*i)/0.9)
            ctext(d,int(yy),lab,WH,32,maxw=CW-100,x=CW//2)
            w=int((CW-120)*(v/vm)*p);d.rounded_rectangle((60,int(yy)+26,60+max(8,w),int(yy)+26+bh),16,fill=col)
            d.text((60+max(8,w)-14 if w>230 else 60+max(8,w)+14,int(yy)+26+bh//2),(pre+('%.1f'%(v*p)).replace('.',',').rstrip('0').rstrip(',') if v%1 else pre+'%d'%round(v*p))+unit,font=F(40),fill=(20,20,30) if w>230 else WH,anchor='rm' if w>230 else 'lm')
        if char:pst(im,ch(char[0],char[1]),char[2],char[3],max(0.2,pop(tl,1.0,0.4)))
        if srct:src(d,h,srct)
        return im
    return fn
def code_card(title,lines,col=GN,chiptxt=None,srct='',h=600,logo=None,char=None,t0=0.5,tdur=1.6,boxh=270):
    def fn(tl):
        im=panel(h);d=ImageDraw.Draw(im)
        if logo:lg=ld(logo[0],fitwh=logo[1]);pst(im,lg,CW-110,95,max(0.3,pop(tl,0.0,0.4)))
        ctext(d,95,title,OR,56,maxw=CW-300 if logo else CW-100,x=(CW-150)//2 if logo else CW//2)
        box=Image.new('RGBA',(690,boxh),(0,0,0,0));bd=ImageDraw.Draw(box);bd.rounded_rectangle((0,0,689,boxh-1),26,fill=(8,10,18,255),outline=col+(255,),width=4)
        for i,c in enumerate((RD,(255,190,60),GN)):bd.ellipse((24+i*34,20,46+i*34,42),fill=c)
        txt='\n'.join(lines);k=int(min(1,max(0,(tl-t0)/tdur))*len(txt));y=88
        for ln in txt[:k].split('\n'):
            bd.text((28,y),ln,font=F(32),fill=col,anchor='lm');y+=50
        pst(im,box,CW//2,330+boxh//2-135,max(0.2,pop(tl,0.25,0.4)))
        if chiptxt and tl>t0+tdur+0.2:
            q=pop(tl,t0+tdur+0.2,0.35);pst(im,chip(chiptxt,420,70,sz=34),CW//2,h-80,max(0.2,q))
        if char:pst(im,ch(char[0],char[1]),char[2],char[3],max(0.2,pop(tl,0.5,0.4)))
        if srct:src(d,h,srct)
        return im
    return fn
def hook_card(l1,l2,l3,char,logo=None,h=640,c2=OR,s1=88,s2=104,s3=76):
    def fn(tl):
        im=panel(h);d=ImageDraw.Draw(im)
        if logo:lg=ld(logo[0],fitwh=logo[1],white=logo[2] if len(logo)>2 else False);pst(im,lg,CW//2,105+bob(tl),max(0.3,pop(tl,0.0,0.4)))
        ctext(d,270,l1,WH,s1,maxw=660);ctext(d,385,l2,c2,s2,maxw=660);ctext(d,495,l3,WH,s3,maxw=520,x=CW//2-70)
        pst(im,ch(char[0],char[1]),CW-105,505+bob(tl,1,5,1.3),max(0.2,pop(tl,0.5,0.4)))
        return im
    return fn
def cta_card(l1,word,l3='yoruma yaz, DM gelsin',h=640):
    def fn(tl):
        im=panel(h);d=ImageDraw.Draw(im);ctext(d,85,l1,WH,52,maxw=640)
        pst(im,chip('+ Takip et',260,70,sz=36,fillc=OR+(255,),tc=(20,20,30)),CW//2,175,max(0.2,pop(tl,0.2,0.3)))
        bub=Image.new('RGBA',(640,260),(0,0,0,0));bd=ImageDraw.Draw(bub);bd.rounded_rectangle((6,6,634,210),50,fill=(255,255,255,255),outline=OR+(255,),width=6);bd.polygon([(90,205),(150,205),(70,255)],fill=(255,255,255,255))
        bd.text((320,108),word,font=fit(bd,word,560,170),fill=(20,20,30),anchor='mm')
        s=1+0.04*math.sin(tl*7);pst(im,bub,CW//2,390,max(0.2,pop(tl,0.5,0.4))*s)
        ctext(d,548,l3,GR,32,b=False);return im
    return fn
def loop_card(l1,l2,names,h=640,hs=(230,230,230)):
    def fn(tl):
        im=panel(h);d=ImageDraw.Draw(im);ctext(d,110,l1,WH,100,maxw=640);ctext(d,235,l2,OR,100,maxw=700)
        for i,n in enumerate(names):pst(im,ch(n,hs[i]),150+i*240,450+bob(tl,i*2,8,1.0),max(0.2,pop(tl,0.2+0.25*i,0.4)))
        return im
    return fn
def cardlist(fns):
    s=[a for a,b in S];e=[b for a,b in S];e[-1]=DUR
    assert len(fns)==len(S),(len(fns),len(S))
    return [(s[i],e[i],fns[i]) for i in range(len(S))]
