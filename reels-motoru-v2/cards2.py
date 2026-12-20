import math
from PIL import Image,ImageDraw
import cards as C
from cards import F,OR,WH,GR,CY,GN,RD,CW,eo,back,panel,ctext,fit,S,WD
IM='/home/claude/work/v2/img/';BL='/home/claude/work/v2/blend/'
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
BB={'robo':(182,98,455,564),'kutu':(157,170,472,514),'kus':(165,124,482,516)}
def ch(name,h):return ld(BL+name+'.png',box=BB[name],fitwh=(900,h))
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
def src(d,h,txt='Kaynak: github.com/different-ai/openwork'):
    d.text((CW//2,h-38),txt,font=F(24,False),fill=GR,anchor='mm')
def pop(tl,t0,dur=0.32):return back((tl-t0)/dur)
def bob(tl,k=0,a=6,f=1.6):return a*math.sin(tl*2*math.pi/f*1.0+k)
# ---- 0 hook
def c0(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    p=pop(tl,0.0,0.4);lg=ld(IM+'av_118544361.png',circle=True,fitwh=(170,170))
    pst(im,lg,CW//2,125+bob(tl),max(0.3,p))
    ctext(d,300,"COWORK'ÜN",WH,80);ctext(d,405,'ÜCRETSİZ',OR,125,maxw=640);ctext(d,505,'ALTERNATİFİ',WH,76)
    k=eo((tl-0.8)/0.4)
    if k>0:d.line((90,450+8,90+(CW-180)*k,450+8),fill=GN,width=8) if False else None
    src(d,h);return im
# ---- 1 stars
def c1(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    gh=ld(IM+'wm_GitHub_Invertocat_Logo.svg',white=True,fitwh=(110,110));pst(im,gh,110,100,max(0.3,pop(tl,0.0)))
    ctext(d,100,'OPENWORK',OR,96,maxw=520,x=470)
    v=24.8*eo((tl-0.5)/1.5);ctext(d,215,'★ %.1fK'%v,WH,110,maxw=640)
    pal=ld(IM+'palette.png',box=(380,40,1980,1000),cover=(600,250))
    p=pop(tl,0.9,0.4)
    if p>1e-3:
        fr=Image.new('RGBA',(pal.width+12,pal.height+12),OR+(255,));fr.paste(pal,(6,6));pst(im,fr,CW//2,425+(1-eo((tl-0.9)/0.4))*40,max(0.2,p))
    src(d,h);return im
# ---- 2 OS balloons
def c2(tl):
    h=600;im=panel(h);d=ImageDraw.Draw(im)
    items=[('wm_MacOS_logo_2017.svg','macOS',150,0.3,(245,245,250)),('wm_Windows_logo_-_2021.svg','Windows',390,0.95,(245,245,250)),('wm_Tux.svg','Linux',630,1.55,(245,245,250))]
    for i,(f,nm,x,t0,col) in enumerate(items):
        p=pop(tl,t0,0.4)
        if p<=1e-3:continue
        y=235+bob(tl,i*1.3,10,2.2)
        bal=Image.new('RGBA',(240,300),(0,0,0,0));bd=ImageDraw.Draw(bal)
        for a in (-1,0,1):bd.line((120+a*45,215,120,285),fill=(200,200,210),width=3)
        bd.ellipse((10,10,230,230),fill=(250,250,252,255),outline=OR+(255,),width=8)
        lg=ld(IM+f,fitwh=(130,130)) if f!='wm_MacOS_logo_2017.svg' else ld(IM+f,fitwh=(130,130))
        if f=='wm_Windows_logo_-_2021.svg':
            a=lg.split()[3];lg2=Image.new('RGBA',lg.size,(0,120,215,255));lg2.putalpha(a);lg=lg2
        bal.paste(lg,((240-lg.width)//2,120-lg.height//2),lg)
        pst(im,bal,x,y,max(0.2,p))
        if p>0.8:ctext(d,500,nm,WH,44,maxw=220,x=x)
    src(d,h,'Kaynak: README, github.com/different-ai/openwork');return im
# ---- 3 OpenCode
def c3(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,70,'ALTINDA',GR,40);ctext(d,170,'OPENCODE',OR,120,maxw=650)
    shot=ld(IM+'settings.png',box=(640,690,2220,1250),cover=(690,244))
    shot=shot.copy();sd=ImageDraw.Draw(shot)
    pul=3+3*math.sin(tl*7);sd.rounded_rectangle((8,6,330,60),12,outline=OR+(255,),width=int(5+pul))
    p=pop(tl,0.35,0.4)
    if p>1e-3:
        fr=Image.new('RGBA',(shot.width+12,shot.height+12),OR+(255,));fr.paste(shot,(6,6));pst(im,fr,CW//2,375+(1-eo((tl-0.35)/0.4))*30,max(0.2,p))
    if tl>1.9:
        q=pop(tl,1.9,0.35);bx=Image.new('RGBA',(520,84),(0,0,0,0));bd=ImageDraw.Draw(bx);bd.rounded_rectangle((0,0,519,83),30,fill=OR+(255,));bd.text((260,42),'İSTEDİĞİN MODEL',font=fit(bd,'İSTEDİĞİN MODEL',470,44),fill=(20,20,30),anchor='mm');pst(im,bx,CW//2,545,max(0.2,q))
    src(d,h);return im
# ---- 4 models
def c4(tl):
    h=660;im=panel(h);d=ImageDraw.Draw(im)
    pk=ld(IM+'model-picker.png',box=(150,60,1000,1230),fitwh=(380,520))
    p=pop(tl,0.0,0.4)
    if p>1e-3:
        fr=Image.new('RGBA',(pk.width+10,pk.height+10),OR+(255,));fr.paste(pk,(5,5));pst(im,fr,235,h//2-8,max(0.2,p))
    chips=[('Claude','claude',wt('claude',4),'wm_Claude_AI_symbol.svg'),('GPT','gpt',wt('gpt',4),None),('Gemini','gemini',wt('gemini',4),'wm_Google_Gemini_icon_2025.svg'),('Llama','llama',wt('llama',4),None)]
    for i,(nm,_,t0,lg) in enumerate(chips):
        q=pop(tl,t0,0.3)
        if q<=1e-3:continue
        cy=120+i*125
        c=Image.new('RGBA',(280,108),(0,0,0,0));cd=ImageDraw.Draw(c)
        cd.rounded_rectangle((0,0,279,107),32,fill=(30,34,58,255),outline=OR+(255,),width=4)
        x0=24
        if lg:
            l=ld(IM+lg,fitwh=(58,58));c.paste(l,(24,25),l);x0=98
        else:
            cd.ellipse((24,27,82,81),fill=(60,66,100,255));cd.text((53,54),nm[0],font=F(34),fill=WH,anchor='mm');x0=98
        cd.text((x0,54),nm,font=fit(cd,nm,170,42),fill=WH,anchor='lm')
        pst(im,c,590,cy+30,max(0.2,q))
    if tl>wt('llama',4)+0.3:
        ctext(d,h-70,'kendi bilgisayarında bile',GR,30,b=False,x=590,maxw=300)
    src(d,h);return im
# ---- 5 migrate cowork -> openwork
def c5(tl):
    h=620;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,60,'TAŞI',OR,60)
    ku=ch('kutu',230);ro=ch('robo',270)
    pst(im,ku,150,330+bob(tl,0,6,1.4),max(0.2,pop(tl,0.0,0.4)));pst(im,ro,630,310+bob(tl,1,6,1.4),max(0.2,pop(tl,0.1,0.4)))
    ctext(d,480,'Cowork',GR,40,maxw=200,x=150);ctext(d,480,'Openwork',OR,40,maxw=220,x=630)
    tiles=[('BECERİ',0.5),('EKLENTİ',1.2),('MCP',1.9)]
    for nm,t0 in tiles:
        u=(tl-t0)/1.0
        if u<0 or u>1.05:continue
        u=min(1,u);x=150+(630-150)*eo(u);y=330-150*math.sin(math.pi*u)
        t=Image.new('RGBA',(190,64),(0,0,0,0));td=ImageDraw.Draw(t);td.rounded_rectangle((0,0,189,63),20,fill=(255,255,255,255),outline=OR+(255,),width=4);td.text((95,32),nm,font=fit(td,nm,160,34),fill=(20,20,30),anchor='mm')
        pst(im,t,x,y,1.0-0.25*u)
    src(d,h,'Kaynak: README, github.com/different-ai/openwork');return im
# ---- 6 share team
def c6(tl):
    h=620;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,65,'EKİBİNLE PAYLAŞ',OR,58,maxw=640)
    pos=[(CW//2,200),(170,420),(610,420)];names=['robo','kutu','kus'];hs=[210,190,200]
    for a,b in ((0,1),(1,2),(2,0)):
        d.line((*pos[a],*pos[b]),fill=(70,76,120),width=5)
        u=(tl*0.8+a*0.33)%1;x=pos[a][0]+(pos[b][0]-pos[a][0])*u;y=pos[a][1]+(pos[b][1]-pos[a][1])*u
        d.ellipse((x-12,y-12,x+12,y+12),fill=OR if a%2 else CY)
    for i,(x,y) in enumerate(pos):
        pst(im,ch(names[i],hs[i]),x,y+bob(tl,i*2,6,1.5),max(0.2,pop(tl,0.2+0.35*i,0.4)))
    for nm,x,t0 in (('Beceriler',200,0.9),('MCP sunucuları',560,wt('mcp',6) if False else 1.7)):
        q=pop(tl,t0,0.3)
        if q<=1e-3:continue
        t=Image.new('RGBA',(300,70),(0,0,0,0));td=ImageDraw.Draw(t);td.rounded_rectangle((0,0,299,69),24,fill=(30,34,58,255),outline=OR+(255,),width=4);td.text((150,35),nm,font=fit(td,nm,260,34),fill=WH,anchor='mm')
        pst(im,t,x+10 if x<300 else x-10,560,max(0.2,q))
    return im
# ---- 7 MIT
def c7(tl):
    h=600;im=panel(h);d=ImageDraw.Draw(im)
    
    tile=Image.new('RGBA',(360,190),(0,0,0,0));td=ImageDraw.Draw(tile);td.rounded_rectangle((0,0,359,189),30,fill=(255,255,255,255))
    m=ld(IM+'wm_MIT_logo.svg',fitwh=(290,140));tile.paste(m,((360-m.width)//2,(190-m.height)//2),m)
    pst(im,tile,CW//2,230+bob(tl,0,5,1.8),max(0.2,pop(tl,0.2,0.4)))
    if tl>0.9:
        q=pop(tl,0.9,0.4);t=Image.new('RGBA',(700,150),(0,0,0,0));td=ImageDraw.Draw(t);td.text((350,75),'KODU AÇIK',font=fit(td,'KODU AÇIK',680,120),fill=OR,anchor='mm');pst(im,t,CW//2,440,max(0.2,q))
    gh=ld(IM+'wm_GitHub_Invertocat_Logo.svg',white=True,fitwh=(70,70));pst(im,gh,CW-90,70,max(0.2,pop(tl,1.3,0.3)))
    src(d,h,'Kaynak: README, github.com/different-ai/openwork');return im
# ---- 8 five people
def c8(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    p=pop(tl,0.0,0.4)
    t=Image.new('RGBA',(300,330),(0,0,0,0));td=ImageDraw.Draw(t);td.text((150,165),'5',font=F(330),fill=OR,anchor='mm');pst(im,t,190,195,max(0.2,p))
    ctext(d,135,'KİŞİYE',WH,84,maxw=380,x=585);ctext(d,235,'KADAR',WH,84,maxw=380,x=585)
    names=['robo','kutu','kus','robo','kutu']
    for i,n in enumerate(names):
        q=pop(tl,0.2+0.15*i,0.3)
        if q>1e-3:pst(im,ch(n,140),95+i*148,400+bob(tl,i,4,1.2),max(0.2,q))
    if tl>0.9:
        q=pop(tl,0.9,0.3);t=Image.new('RGBA',(700,130),(0,0,0,0));td=ImageDraw.Draw(t);td.text((350,65),'ÜCRETSİZ',font=fit(td,'ÜCRETSİZ',680,110),fill=GN,anchor='mm',stroke_width=0);pst(im,t,CW//2,560,max(0.2,q))
    return im
# ---- 9 send
def c9(tl):
    h=640;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,100,'COWORK KULLANAN',GR,44,maxw=600,b=False);ctext(d,200,'BİRİNE',WH,100,maxw=400,x=280);ctext(d,320,'GÖNDER',OR,100,maxw=440,x=290)
    ku=ch('kus',230);pst(im,ku,640,330+bob(tl,0,8,0.9),max(0.2,pop(tl,0.1,0.4)))
    u=(tl*0.9)%1.3
    x=60+u*640;y=500-60*math.sin(min(1,u/1.1)*math.pi)
    pl=Image.new('RGBA',(120,90),(0,0,0,0));pd=ImageDraw.Draw(pl);pd.polygon([(0,45),(120,5),(75,85),(55,55),(40,70),(45,50)],fill=(255,255,255,255));pd.polygon([(0,45),(120,5),(45,50)],fill=OR+(255,))
    pst(im,pl,x,y,0.7,min(1,max(0,1.3-u)),rot=-8)
    tw=wt('ücretsiz',9)
    if tl>tw:
        q=pop(tl,tw,0.35);t=Image.new('RGBA',(740,130),(0,0,0,0));td=ImageDraw.Draw(t);td.text((370,65),'BU ÜCRETSİZ',font=fit(td,'BU ÜCRETSİZ',720,100),fill=GN,anchor='mm');pst(im,t,CW//2,565,max(0.2,q*(1+0.04*math.sin(tl*9))))
    return im
def cardlist():
    s=[a for a,b in S];e=[b for a,b in S];e[-1]=DUR
    fns=[c0,c1,c2,c3,c4,c5,c6,c7,c8,c9]
    return [(s[i],e[i],fns[i]) for i in range(10)]
