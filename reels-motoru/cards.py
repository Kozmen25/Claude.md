import json,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
TM=json.load(open('timing.json'));S=TM['sent'];WD=TM['words'];DUR=TM['dur']
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';FR='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
_fc={}
def F(sz,b=True):
    k=(sz,b)
    if k not in _fc:_fc[k]=ImageFont.truetype(FB if b else FR,sz)
    return _fc[k]
OR=(255,106,43);WH=(245,245,250);GR=(150,150,165);CY=(80,220,255);GN=(90,230,140);RD=(255,80,80)
CW=780
def eo(x):x=min(1,max(0,x));return 1-(1-x)**3
def back(x):
    x=min(1,max(0,x));c=1.70158;return 1+(c+1)*(x-1)**3+c*(x-1)**2
_pan={}
def panel(h):
    if h in _pan:return _pan[h].copy()
    im=Image.new('RGBA',(CW,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((12,12,CW-12,h-12),34,fill=(14,14,24,232))
    g=Image.new('RGBA',(CW,h),(0,0,0,0));gd=ImageDraw.Draw(g);gd.rounded_rectangle((12,12,CW-12,h-12),34,outline=OR+(255,),width=10)
    g=g.filter(ImageFilter.GaussianBlur(9));im=Image.alpha_composite(im,g)
    d=ImageDraw.Draw(im);d.rounded_rectangle((12,12,CW-12,h-12),34,outline=OR+(255,),width=5)
    _pan[h]=im;return im.copy()
def fit(d,txt,maxw,sz,b=True):
    while sz>20 and d.textlength(txt,font=F(sz,b))>maxw:sz-=2
    return F(sz,b)
def ctext(d,y,txt,fill,sz,maxw=CW-80,b=True,x=CW//2):
    f=fit(d,txt,maxw,sz,b);d.text((x,y),txt,font=f,fill=fill,anchor='mm');return f
def folder(d,x,y,s,col=OR):
    d.rounded_rectangle((x,y-s*.08,x+s*.45,y+s*.1),s*.05,fill=col)
    d.rounded_rectangle((x,y,x+s,y+s*.7),s*.09,fill=col)
    d.rounded_rectangle((x+s*.06,y+s*.12,x+s*.94,y+s*.64),s*.06,fill=tuple(int(v*.78) for v in col))
def sc_img(base,scale,alpha):
    return base
def pt(tl,t0):return tl-t0
def src(d,h):
    d.text((CW//2,h-42),'Kaynak: support.claude.com',font=F(24,False),fill=GR,anchor='mm')
def wtime(word):
    for w,a,b,si in WD:
        if w.strip(',.:').lower()==word:return a
    return None
TICKS=[]   # (abs time) for tick sfx
def card_A(tl):
    h=520;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,150,'AYNI TALİMATI',WH,84);ctext(d,255,'YAZMAYI',WH,100)
    ctext(d,385,'BIRAK',OR,150,maxw=600)
    k=eo((tl-0.9)/0.35)
    if k>0:d.line((70,150,70+(CW-140)*k,150),fill=RD,width=10)
    return im
def card_B(tl):
    h=560;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,70,'HER SOHBETTE BAŞTAN?',OR,46)
    for i in range(3):
        p=back((tl-0.25-i*0.45)/0.3)
        if p<=1e-3:continue
        y=150+i*105;w=int(560*min(1,p));x0=(CW-560)//2+(60 if i%2 else 0)
        d.rounded_rectangle((x0,y,x0+w,y+82),24,fill=(40,44,70))
        if p>0.8:d.text((x0+28,y+41),'Aynı talimat. Yine.',font=F(34),fill=WH,anchor='lm')
    if tl>1.9:ctext(d,490,'zaman böyle gidiyor',GR,34,b=False)
    return im
def card_C(tl):
    h=480;im=panel(h);d=ImageDraw.Draw(im)
    p=back(tl/0.4);s=int(190*max(0.05,p));folder(d,CW//2-s//2,150-s//3,s)
    ctext(d,340,'PROJE AÇ',WH,110);ctext(d,425,"Claude'da yeni proje",GR,36,b=False)
    return im
def card_D(tl,t0):
    h=560;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,75,'PROJE TALİMATI',OR,56)
    ctext(d,150,'bir kere yaz',GR,38,b=False)
    items=[('ROL','rolü',CY),('TON','tonu',GN),('FORMAT','formatı',(255,200,60))]
    for i,(lab,w,col) in enumerate(items):
        ta=wtime(w);ta=(ta if ta else t0+2.5+i)-t0-0.1
        p=back((tl-ta)/0.3)
        y=230+i*110;x0=(CW-520)//2
        if p<=1e-3:
            d.rounded_rectangle((x0,y,x0+520,y+88),26,outline=(70,74,100),width=4);continue
        wd=int(520*min(1,p))
        d.rounded_rectangle((x0,y,x0+wd,y+88),26,fill=col)
        if p>0.8:d.text((CW//2,y+44),lab,font=F(54),fill=(15,15,25),anchor='mm')
    return im
def card_E(tl):
    h=560;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,75,'HER SOHBET',OR,60);ctext(d,150,'talimatı otomatik kullanır',WH,40)
    for i in range(3):
        p=back((tl-0.4-i*0.5)/0.3)
        if p<=1e-3:continue
        y=215+i*90;x0=110
        d.rounded_rectangle((x0,y,CW-110,y+72),22,fill=(34,38,62))
        d.text((x0+30,y+36),f'Sohbet {i+1}',font=F(36),fill=WH,anchor='lm')
        if p>0.7:d.text((CW-150,y+36),'✓',font=F(48),fill=GN,anchor='mm')
    src(d,h);return im
def card_F(tl):
    h=480;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,80,'DOSYALARINI',WH,60);ctext(d,150,'YÜKLE',OR,80)
    for i,(n,col) in enumerate([('PDF',RD),('DOCX',CY),('TXT',GN)]):
        p=eo((tl-0.2-i*0.2)/0.3)
        if p<=1e-3:continue
        x0=100+i*205;y=250+int((1-p)*80)
        d.rounded_rectangle((x0,y,x0+170,y+170),22,fill=(34,38,62),outline=col,width=5)
        d.text((x0+85,y+85),n,font=F(40),fill=col,anchor='mm')
    return im
def card_G(tl,dur):
    h=560;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,75,'BİLGİ ALANI',WH,56);ctext(d,140,'dolmaya yaklaşınca',GR,38,b=False)
    f=min(1,tl/2.4);x0,x1,y=90,CW-90,235
    d.rounded_rectangle((x0,y,x1,y+60),26,fill=(34,38,62))
    wv=int((x1-x0)*f*0.92)
    if wv>20:d.rounded_rectangle((x0,y,x0+wv,y+60),26,fill=(255,160,60) if f>0.8 else OR)
    if tl>2.6:
        p=eo((tl-2.6)/0.4)
        d.rounded_rectangle((x0+(x1-x0)*0.92-8,y-8,x1,y+68),30,outline=GN,width=6)
        ctext(d,350,'ÜCRETLİ PLAN',GN,60);ctext(d,420,'Claude kapasiteyi',WH,38);ctext(d,465,'kendisi genişletir',WH,38)
    src(d,h);return im
def card_H1(tl):
    h=560;im=panel(h);d=ImageDraw.Draw(im)
    d.polygon([(CW//2,60),(CW//2-70,180),(CW//2+70,180)],fill=(255,200,60));d.text((CW//2,142),'!',font=F(64),fill=(15,15,25),anchor='mm')
    ctext(d,250,'Proje adı + açıklaması',WH,48)
    d.ellipse((CW//2-95,310,CW//2+95,400),outline=GR,width=8);d.ellipse((CW//2-22,335,CW//2+22,375),fill=GR)
    k=eo((tl-0.8)/0.3)
    if k>0:d.line((CW//2-110,415,CW//2-110+220*k,300+(415-300)*(1-k)),fill=RD,width=11)
    ctext(d,462,'Claude görmez',RD,60);src(d,h);return im
def card_H2(tl):
    h=440;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,95,'KURALI',WH,70);ctext(d,185,'TALİMAT KUTUSUNA',OR,62);ctext(d,285,'YAZ',WH,110)
    return im
def card_H3(tl):
    h=560;im=panel(h);d=ImageDraw.Draw(im)
    ctext(d,70,'ÜCRETSİZ HESAP',WH,54);ctext(d,160,'en fazla',GR,40,b=False)
    for i in range(5):
        p=back((tl-0.5-i*0.35)/0.3)
        if p>1e-3:
            s=int(110*max(0.05,p));cx=CW//2+(i-2)*135;folder(d,cx-s//2,330-s//2,s,OR if i<5 else GR)
    p=back((tl-0.5)/0.3)
    ctext(d,455,'5 PROJE',OR,84);src(d,h);return im
_bust=None
def card_I(tl):
    global _bust
    h=620;im=panel(h);d=ImageDraw.Draw(im)
    if _bust is None:
        b=Image.open('kitT/buyuk_isaret_3d.png').convert('RGBA');bb=b.getbbox();b=b.crop(bb);b.thumbnail((330,520),Image.LANCZOS);_bust=b
    p=back(tl/0.45);b=_bust.resize((max(4,int(_bust.width*p)),max(4,int(_bust.height*p))),Image.LANCZOS)
    im.alpha_composite(b,(40+(_bust.width-b.width)//2,h-40-b.height))
    ctext(d,170,'BİRİNE',WH,92,maxw=340,x=565);ctext(d,275,'GÖNDER',OR,92,maxw=340,x=565)
    if tl>2.2:
        ctext(d,430,'Talimatı bir',GR,36,maxw=340,x=565,b=False);ctext(d,480,'kere yaz.',WH,56,maxw=340,x=565)
    return im
# card timeline: (start,end,fn,height_guess)
def cardlist():
    s=[a for a,b in S];e=[b for a,b in S]
    return [(s[0],e[0],lambda tl:card_A(tl)),(s[1],e[1],card_B),(s[2],e[2],card_C),(s[3],e[3],lambda tl:card_D(tl,s[3])),(s[4],e[4],card_E),(s[5],e[5],card_F),(s[6],e[6],lambda tl:card_G(tl,e[6]-s[6])),(s[7],e[7],card_H1),(s[8],e[8],card_H2),(s[9],e[9],card_H3),(s[10],e[11],card_I)]
