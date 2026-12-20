import math
from PIL import Image,ImageDraw
import cards as C
from cards import F,OR,WH,GR,CY,GN,RD,CW,eo,back,panel,ctext,fit,S,WD
IM='/home/claude/work/v3/img/';BL='/home/claude/work/v2/blend/';B3='/home/claude/work/v3/'
DUR=C.DUR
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
PATH={'robo':BL,'kutu':BL,'kus':BL,'defter':B3,'sunucu':B3,'kalem':B3}
def ch(name,h):
    p=PATH[name]+name+'.png';im=Image.open(p).convert('RGBA');bb=im.split()[3].getbbox()
    return ld(p,box=bb,fitwh=(900,h))
def pst(base,im,cx,cy,sc=1.0,al=1.0,rot=0):
    if sc!=1:im=im.resize((max(2,int(im.width*sc)),max(2,int(im.height*sc))),Image.LANCZOS)
    if rot:im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    if al<1:
        im=im.copy();im.putalpha(im.split()[3].point(lambda v:int(v*al)))
    base.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def wt(word,si):
    for w,a,b,s in WD:
        if s==si and w.strip(',.:').lower()==word.lower():return a-S[si][0]
    return 0.3
def src(d,h,txt='Kaynak: github.com/usememos/memos'):
    d.text((CW//2,h-38),txt,font=F(24,False),fill=GR,anchor='mm')
def pop(tl,t0,dur=0.32):return back((tl-t0)/dur)
def bob(tl,k=0,a=6,f=1.6):return a*math.sin(tl*2*math.pi/f*1.0+k)
def framed(img,col=OR):
    fr=Image.new('RGBA',(img.width+12,img.height+12),col+(255,));fr.paste(img,(6,6));return fr
def chip(txt,w,h,fillc=(30,34,58,255),tc=WH,sz=34,outc=OR):
    c=Image.new('RGBA',(w,h),(0,0,0,0));cd=ImageDraw.Draw(c);cd.rounded_rectangle((0,0,w-1,h-1),h//3,fill=fillc,outline=outc+(255,),width=4)
    cd.text((w//2,h//2),txt,font=fit(cd,txt,w-30,sz),fill=tc,anchor='mm');return c
# ---- 0 hook
def c0(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    lg=ld(IM+'lockup_dark.png',fitwh=(520,160));pst(im,lg,CW//2,110+bob(tl),max(0.3,pop(tl,0.0,0.4)))
    ctext(d,270,'NOTLARIN',WH,88);ctext(d,385,'BAŞKASININ',OR,110,maxw=660);ctext(d,495,'SUNUCUSUNDA?',WH,80,maxw=560,x=CW//2-70)
    pst(im,ch('defter',150),CW-105,505+bob(tl,1,5,1.3),max(0.2,pop(tl,0.5,0.4)))
    src(d,h);return im
# ---- 1 stars
def c1(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    gh=ld(IM+'wm_GitHub_Invertocat_Logo.svg',white=True,fitwh=(110,110));pst(im,gh,110,100,max(0.3,pop(tl,0.0)))
    ctext(d,100,'MEMOS',OR,100,maxw=520,x=470)
    v=65*eo((tl-0.8)/1.6);ctext(d,225,'★ %dK+'%v,WH,120,maxw=640)
    shot=ld(IM+'tl_light.png',cover=(600,230));p=pop(tl,1.3,0.4)
    if p>1e-3:pst(im,framed(shot),CW//2,440+(1-eo((tl-1.3)/0.4))*40,max(0.2,p))
    src(d,h);return im
# ---- 2 markdown
def c2(tl):
    h=600;im=panel(h);d=ImageDraw.Draw(im)
    md=ld(IM+'wm_Markdown-mark.svg',white=True,fitwh=(240,150));pst(im,md,170,150+bob(tl,0,6,1.7),max(0.3,pop(tl,0.0,0.4)))
    ctext(d,110,'MARKDOWN',WH,60,maxw=420,x=520);ctext(d,185,'DESTEKLİ',OR,60,maxw=420,x=520)
    lines=['# Bugünkü fikir','- sunucu kur','- **notları** yaz','#fikir #iş']
    box=Image.new('RGBA',(640,290),(0,0,0,0));bd=ImageDraw.Draw(box);bd.rounded_rectangle((0,0,639,289),26,fill=(10,12,22,255),outline=OR+(255,),width=4)
    ntot=sum(len(x) for x in lines);k=int(min(1,max(0,(tl-0.5)/1.6))*ntot);y=48
    for ln in lines:
        part=ln[:max(0,k)];k-=len(ln)
        col=CY if ln.startswith('#') and ' ' in ln else (GN if ln.startswith('-') else (OR if ln.startswith('#') else WH))
        bd.text((30,y),part,font=F(36),fill=col,anchor='lm');y+=62
        if k<0:break
    if int(tl*3)%2==0:bd.rectangle((600,30,610,70),fill=WH)
    pst(im,box,CW//2,400,max(0.2,pop(tl,0.3,0.4)))
    src(d,h);return im
# ---- 3 timeline
def c3(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,70,'HER NOT = BİR GÜN',OR,56,maxw=640)
    shot=ld(IM+'tl_dark.png',cover=(680,330));p=pop(tl,0.2,0.4)
    if p>1e-3:pst(im,framed(shot),CW//2,320+(1-eo((tl-0.2)/0.4))*40,max(0.2,p))
    for i,t in enumerate(['#fikir','#iş','#okuma']):
        q=pop(tl,1.0+0.5*i,0.3)
        if q>1e-3:pst(im,chip(t,190,64,sz=34),150+i*240,545+bob(tl,i,4,1.3),max(0.2,q))
    src(d,h);return im
# ---- 4 docker
def c4(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    dk=ld(IM+'wm_Docker_container_engine_logo.svg',fitwh=(430,110));pst(im,dk,CW//2-60,95+bob(tl,0,5,1.8),max(0.3,pop(tl,0.0,0.4)))
    pst(im,ch('sunucu',150),CW-95,100,max(0.2,pop(tl,0.3,0.4)))
    box=Image.new('RGBA',(680,260),(0,0,0,0));bd=ImageDraw.Draw(box);bd.rounded_rectangle((0,0,679,259),26,fill=(8,10,18,255),outline=GN+(255,),width=4)
    for i,c in enumerate((RD,(255,190,60),GN)):bd.ellipse((24+i*34,20,46+i*34,42),fill=c)
    cmd='$ docker run -d \\\n  --name memos \\\n  -p 5230:5230 \\\n  ...';k=int(min(1,max(0,(tl-0.5)/1.5))*len(cmd))
    y=85
    for ln in cmd[:k].split('\n'):
        bd.text((28,y),ln.replace('\\\\','\\'),font=F(34,False) if False else F(34),fill=GN,anchor='lm');y+=52
    pst(im,box,CW//2,380,max(0.2,pop(tl,0.3,0.4)))
    if tl>2.0:
        q=pop(tl,2.0,0.35);pst(im,chip('localhost:5230',360,70,sz=36),CW//2,570,max(0.2,q))
    src(d,h);return im
# ---- 5 privacy
def c5(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,70,'SEN SEÇERSİN',OR,64,maxw=640)
    # lock
    lk=Image.new('RGBA',(130,150),(0,0,0,0));ld_=ImageDraw.Draw(lk);ld_.arc((25,5,105,85),180,360,fill=WH,width=14);ld_.rounded_rectangle((10,60,120,142),18,fill=OR+(255,));ld_.ellipse((55,85,75,105),fill=(20,20,30,255));ld_.rectangle((62,100,68,124),fill=(20,20,30,255))
    pst(im,lk,CW//2,200+bob(tl,0,6,1.6),max(0.2,pop(tl,0.0,0.4)))
    items=[('Gizli',0.5,CW//2-215,CY),('Aile ve arkadaş',1.2,CW//2,GN),('Herkese açık',1.9,CW//2+215,OR)]
    for nm,t0,x,col in items:
        q=pop(tl,t0,0.3)
        if q<=1e-3:continue
        pst(im,chip(nm,210,120,sz=30,outc=col),x,380+bob(tl,x,4,1.4),max(0.2,q))
    pst(im,ch('kalem',150),CW//2-250,545,max(0.2,pop(tl,2.2,0.4)));pst(im,ch('defter',150),CW//2+250,545,max(0.2,pop(tl,2.3,0.4)))
    src(d,h);return im
# ---- 6 clipper
def c6(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,70,'WEB CLIPPER',OR,64,maxw=640)
    items=[('wm_Google_Chrome_icon_February_2022.svg','Chrome',150,0.3),('wm_Firefox_logo_2019.svg','Firefox',390,0.9),('wm_Telegram.svg','Telegram botu',630,1.5)]
    for i,(f,nm,x,t0) in enumerate(items):
        p=pop(tl,t0,0.4)
        if p<=1e-3:continue
        tile=Image.new('RGBA',(210,210),(0,0,0,0));td=ImageDraw.Draw(tile);td.rounded_rectangle((0,0,209,209),38,fill=(245,245,250,255),outline=OR+(255,),width=5)
        lg=ld(IM+f,fitwh=(140,140));tile.paste(lg,((210-lg.width)//2,(210-lg.height)//2),lg)
        pst(im,tile,x,280+bob(tl,i*1.3,8,2.0),max(0.2,p))
        if p>0.8:ctext(d,430,nm,WH,38,maxw=220,x=x)
    if tl>2.0:
        q=pop(tl,2.0,0.35);pst(im,chip('Sayfa → Not',420,84,sz=44,fillc=OR+(255,),tc=(20,20,30),outc=OR),CW//2,540,max(0.2,q))
    src(d,h,'Kaynak: README, github.com/usememos/memos');return im
# ---- 7 MIT
def c7(tl):
    h=600;im=panel(h);d=ImageDraw.Draw(im)
    tile=Image.new('RGBA',(360,190),(0,0,0,0));td=ImageDraw.Draw(tile);td.rounded_rectangle((0,0,359,189),30,fill=(255,255,255,255))
    m=ld(IM+'wm_MIT_logo.svg',fitwh=(290,140));tile.paste(m,((360-m.width)//2,(190-m.height)//2),m)
    pst(im,tile,CW//2,230+bob(tl,0,5,1.8),max(0.2,pop(tl,0.2,0.4)))
    if tl>0.8:
        q=pop(tl,0.8,0.4);t=Image.new('RGBA',(700,150),(0,0,0,0));td=ImageDraw.Draw(t);td.text((350,75),'KODU AÇIK',font=fit(td,'KODU AÇIK',680,120),fill=OR,anchor='mm');pst(im,t,CW//2,440,max(0.2,q))
    gh=ld(IM+'wm_GitHub_Invertocat_Logo.svg',white=True,fitwh=(70,70));pst(im,gh,CW-90,70,max(0.2,pop(tl,1.3,0.3)))
    src(d,h);return im
# ---- 8 CTA
def c8(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,85,'LİNKİ İSTİYORSAN',WH,52,maxw=640)
    chipp=chip('+ Takip et',260,70,sz=36,fillc=OR+(255,),tc=(20,20,30));pst(im,chipp,CW//2,175,max(0.2,pop(tl,0.2,0.3)))
    bub=Image.new('RGBA',(640,260),(0,0,0,0));bd=ImageDraw.Draw(bub);bd.rounded_rectangle((6,6,634,210),50,fill=(255,255,255,255),outline=OR+(255,),width=6);bd.polygon([(90,205),(150,205),(70,255)],fill=(255,255,255,255))
    bd.text((320,108),'REPO',font=fit(bd,'REPO',560,170),fill=(20,20,30),anchor='mm')
    s=1+0.04*math.sin(tl*7);pst(im,bub,CW//2,390,max(0.2,pop(tl,0.5,0.4))*s)
    ctext(d,548,'yoruma yaz, DM gelsin',GR,32,b=False)
    src(d,h);return im
# ---- 9 loop
def c9(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,110,'NOTLARIN',WH,100,maxw=640);ctext(d,235,'SENDE KALSIN',OR,100,maxw=700)
    names=['defter','sunucu','kalem'];hs=[210,230,230]
    for i,n in enumerate(names):
        pst(im,ch(n,hs[i]),150+i*240,450+bob(tl,i*2,8,1.0),max(0.2,pop(tl,0.2+0.25*i,0.4)))
    src(d,h);return im
def cardlist():
    s=[a for a,b in S];e=[b for a,b in S];e[-1]=DUR
    fns=[c0,c1,c2,c3,c4,c5,c6,c7,c8,c9]
    return [(s[i],e[i],fns[i]) for i in range(10)]
