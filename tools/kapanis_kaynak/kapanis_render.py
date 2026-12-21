import json, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
MONT='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
_fc={}
def F(s,w='Bold'):
    k=(s,w)
    if k not in _fc:
        f=ImageFont.truetype(MONT,s); f.set_variation_by_name(w); _fc[k]=f
    return _fc[k]
def ease(x): x=max(0.,min(1.,x)); return x*x*(3-2*x)
def eout(x): x=max(0.,min(1.,x)); return 1-(1-x)**3
random.seed(7)
dur=json.load(open('sure.json')); GAP=0.55; LEAD=0.6
starts=[]; t=LEAD
for d in dur: starts.append(t); t+=d+GAP
ENDT=t; SON=json.load(open('son.json')); VS=ENDT+0.6; TOTAL=VS+SON['d']+1.4; N=int(TOTAL*FPS)
GOLD=(255,206,90); SOFT=(205,218,245)

def grad(top,bot,pw=1.6):
    y=np.linspace(0,1,H)[:,None,None]
    g=np.array(top)*(1-y**pw)+np.array(bot)*(y**pw)
    return Image.fromarray(np.repeat(g,W,axis=1).astype(np.uint8))
NIGHT=grad((4,7,22),(24,40,82)); DUSK=grad((40,30,80),(255,140,70),1.3)
SPACE=Image.new('RGB',(W,H),(2,3,10))
stars=[(random.randrange(W),int(random.random()**1.2*1500),random.choice([1,1,1,2,2,3]),random.randint(120,255),random.random()*6.28,random.uniform(1.5,4)) for i in range(420)]
sstars=[(random.randrange(W),random.randrange(H),random.choice([1,1,2]),random.randint(90,230)) for i in range(600)]
sd=ImageDraw.Draw(SPACE)
for x,y,r,b in sstars: sd.ellipse([x-r,y-r,x+r,y+r],fill=(b,b,b))

# İkizce silueti
sil=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(sil)
pts=[(0,1560)]+[(x,1560-80*math.sin(x/260)-40*math.sin(x/97+1)) for x in range(0,W+40,40)]+[(W,H),(0,H)]
d.polygon(pts,fill=(10,14,30,255))
for x in range(30,W,118):
    h=random.choice([150,190,230,170]); w=92; base=1640
    d.rectangle([x,base-h,x+w,H],fill=(6,9,20,255)); d.polygon([(x-6,base-h),(x+w/2,base-h-42),(x+w+6,base-h)],fill=(6,9,20,255))
    for r in range(3):
        for c in range(3):
            if random.random()<0.45: wx=x+12+c*26; wy=base-h+24+r*40; d.rectangle([wx,wy,wx+14,wy+20],fill=(255,205,110,230))
d.rectangle([0,1700,W,H],fill=(4,6,14,255))
HORIZON=1440

def glowdisc(R,col,glowcol,ga=170,gs=1.35):
    S=int(R*4); im=Image.new('RGBA',(S,S),(0,0,0,0))
    g=Image.new('L',(S,S),0); ImageDraw.Draw(g).ellipse([S/2-R*gs,S/2-R*gs,S/2+R*gs,S/2+R*gs],fill=ga)
    g=g.filter(ImageFilter.GaussianBlur(R*0.5)); im=Image.composite(Image.new('RGBA',(S,S),glowcol+(255,)),im,g)
    disc=Image.new('RGBA',(S,S),(0,0,0,0)); ImageDraw.Draw(disc).ellipse([S/2-R,S/2-R,S/2+R,S/2+R],fill=col+(255,))
    im.alpha_composite(disc); return im
def moon(R,tint=(250,246,232),crat=(212,208,196),glow=(255,240,200)):
    im=glowdisc(R,tint,glow); S=im.width; dd=ImageDraw.Draw(im); rnd=random.Random(3)
    for k in range(16):
        a=rnd.random()*6.28; rr=rnd.random()**0.7*R*0.75; cr=rnd.uniform(0.06,0.22)*R
        cx=S/2+math.cos(a)*rr; cy=S/2+math.sin(a)*rr; dd.ellipse([cx-cr,cy-cr,cx+cr,cy+cr],fill=crat+(255,))
    return im
MOON=moon(300); MOONO=moon(300,(255,178,96),(228,150,80),(255,150,70))
SUN=glowdisc(120,(255,220,140),(255,150,60),220,1.8)
# Dünya
def earth(R):
    S=R*3; im=Image.new('RGBA',(S,S),(0,0,0,0))
    g=Image.new('L',(S,S),0); ImageDraw.Draw(g).ellipse([S/2-R*1.12,S/2-R*1.12,S/2+R*1.12,S/2+R*1.12],fill=200)
    g=g.filter(ImageFilter.GaussianBlur(R*0.12)); im=Image.composite(Image.new('RGBA',(S,S),(90,160,255,255)),im,g)
    body=Image.new('RGBA',(S,S),(0,0,0,0)); bd=ImageDraw.Draw(body); bd.ellipse([S/2-R,S/2-R,S/2+R,S/2+R],fill=(30,90,190,255))
    rnd=random.Random(11)
    for k in range(26):
        cx=S/2+rnd.uniform(-R,R)*0.8; cy=S/2+rnd.uniform(-R,R)*0.8; a=rnd.uniform(0.08,0.3)*R; b=a*rnd.uniform(0.5,1.2)
        bd.ellipse([cx-a,cy-b,cx+a,cy+b],fill=rnd.choice([(60,140,70,255),(90,150,70,255),(150,130,80,255)]))
    for k in range(14):
        cx=S/2+rnd.uniform(-R,R)*0.85; cy=S/2+rnd.uniform(-R,R)*0.85; a=rnd.uniform(0.1,0.35)*R
        bd.ellipse([cx-a,cy-a*0.3,cx+a,cy+a*0.3],fill=(255,255,255,140))
    mask=Image.new('L',(S,S),0); ImageDraw.Draw(mask).ellipse([S/2-R,S/2-R,S/2+R,S/2+R],fill=255)
    body.putalpha(Image.composite(body.getchannel('A'),Image.new('L',(S,S),0),mask))
    sh=Image.new('L',(S,S),0); ImageDraw.Draw(sh).ellipse([S/2-R*0.6,S/2-R*1.3,S/2+R*1.9,S/2+R*1.3],fill=170)
    sh=sh.filter(ImageFilter.GaussianBlur(R*0.25)); sh=Image.composite(sh,Image.new('L',(S,S),0),mask)
    dark=Image.new('RGBA',(S,S),(0,0,10,255)); dark.putalpha(sh)
    body.alpha_composite(dark); im.alpha_composite(body); return im
EARTH=earth(190)

def txt(s,size,w='Black',fill=(255,255,255),maxw=980):
    while F(size,w).getlength(s)>maxw: size-=2
    f=F(size,w); l,t_,r,b=f.getbbox(s); pad=24
    im=Image.new('RGBA',(r-l+pad*2,b-t_+pad*2),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((pad-l,pad-t_+4),s,font=f,fill=(0,0,0,200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); ImageDraw.Draw(im).text((pad-l,pad-t_),s,font=f,fill=fill); return im
def put(fr,spr,cx,y,a=1.0,scale=1.0):
    if a<=0: return
    if scale!=1.0: spr=spr.resize((max(1,int(spr.width*scale)),max(1,int(spr.height*scale))),Image.BILINEAR)
    if a<1: spr=spr.copy(); spr.putalpha(spr.getchannel('A').point(lambda v:int(v*a)))
    fr.alpha_composite(spr,(int(cx-spr.width/2),int(y-spr.height/2)))
def pop(fr,spr,cx,y,lt,t0,tend=None):
    p=(lt-t0)/0.35
    if p<=0: return
    a=min(1,p); sc=1.0+0.35*(1-eout(p))
    if tend is not None: a*=1-ease((lt-tend)/0.3)
    put(fr,spr,cx,y,a,sc)
def moonput(fr,spr,cx,cy,R):
    s=int(R*4); m=spr.resize((s,s),Image.BILINEAR); fr.alpha_composite(m,(int(cx-s/2),int(cy-s/2)))
def skystars(fr,t,a=1.0):
    d=ImageDraw.Draw(fr)
    for (x,y,r,b,ph,sp) in stars:
        al=int(b*a*(0.55+0.45*math.sin(ph+t*sp)))
        if al<8: continue
        if r>1: d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255,al))
        else: d.point((x,y),fill=(255,255,255,al))

TX={k:txt(*v) for k,v in {
 'bugece':('BU GECE',160,'Black',GOLD),'enuzun':('YILIN EN UZUN GECESİ',72,'Black'),'tarih':('21 ARALIK 2026',44,'Bold',SOFT),
 'malatya':('MALATYA',50,'Bold',SOFT),'saat':('14,5',150,'Black',GOLD),'saatlik':('SAAT GECE',54,'Black'),
 'yarin':('YARINDAN İTİBAREN',50,'Bold',SOFT),'uzuyor':('GÜNLER UZUYOR',76,'Black',GOLD),
 'surpriz':('AMA ASIL SÜRPRİZ...',70,'Black'),'tarih2':('24 ARALIK • 04.28',70,'Black',GOLD),'dolunay':('DOLUNAY',140,'Black'),
 'since':("2018'DEN BU YANA",64,'Black',GOLD),'enyakin':("DÜNYA'YA EN YAKIN",80,'Black'),'dolunay2':('DOLUNAY',120,'Black'),
 'dunya':('DÜNYA',40,'Bold',SOFT),'ay':('AY',40,'Bold',SOFT),
 'carsamba':('ÇARŞAMBA GECESİ',74,'Black',GOLD),'bakin':('GÖKYÜZÜNE BAKIN',88,'Black'),'paylas1':('BU ANI SEVDİKLERİNİZLE',56,'Bold',SOFT),'paylas2':('PAYLAŞIN',96,'Black',GOLD),
 'handle':('@ikizce_hizmet_merkezi',58,'Black',GOLD),'takip':('Gökyüzü olaylarını kaçırmamak için takip edin',38,'Bold',SOFT)}.items()}
logo=Image.open('/home/claude/ikizce-videolar/tools/logo.png').convert('RGBA'); logo=logo.resize((300,int(300*logo.height/logo.width)))

def ring(frac,R=300,wd=46):
    S=2*(R+wd)+20; k=2; im=Image.new('RGBA',(S*k,S*k),(0,0,0,0)); d=ImageDraw.Draw(im)
    bb=[k*(S/2-R),k*(S/2-R),k*(S/2+R),k*(S/2+R)]
    d.ellipse(bb,outline=(255,255,255,40),width=wd*k)
    night=14.5/24*360; day=360-night
    # gece (lacivert-mor) önce dolar, sonra gündüz (altın)
    a1=min(frac,night/360)*360
    if a1>0.5: d.arc(bb,-90,-90+a1,fill=(110,120,255,255),width=wd*k)
    if frac>night/360: d.arc(bb,-90+night,-90+night+(frac-night/360)*360,fill=GOLD+(255,),width=wd*k)
    return im.resize((S,S),Image.LANCZOS)


KW=json.load(open('kelime.json'))
CH=[[("Bu gece,",0),("yılın en uzun gecesi.",2)],
 [("Malatya'da gece yaklaşık",0),("14,5 saat sürecek.",3),("Yarından itibaren",8),("günler uzamaya başlıyor.",10)],
 [("Ama asıl sürpriz",0),("birkaç gün sonra.",3),("24 Aralık sabaha karşı",6),("Ay, dolunay olacak.",11)],
 [("Bu dolunay,",0),("2018'den bu yana",2),("Dünya'ya en yakın dolunay.",8),("Aramızda yalnızca",12),("356 bin kilometre olacak.",14)],
 [("Çarşamba gecesi",0),("başınızı kaldırıp gökyüzüne bakın.",2),("Ve bu anı",6),("sevdiklerinizle paylaşın.",9)]]
def capspr(s):
    f=F(60,'ExtraBold'); l,t_,r,b=f.getbbox(s); px,py=34,22
    w_=r-l+px*2; h_=b-t_+py*2
    im=Image.new('RGBA',(w_,h_),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w_-1,h_-1],radius=22,fill=(0,0,0,175))
    d.text((px-l,py-t_),s,font=f,fill=(255,255,255)); return im
CAPS=[]
SONCH=[('Videoyu beğenin,',0),('paylaşın',2),('ve sayfamızı takip edin.',3),('İkizce Hizmet Merkezi:',7),('duyurular, hava durumu,',10),('nöbetçi eczane',13),('ve usta hizmetleri tek sayfada.',15)]
for i,ch in enumerate(CH):
    ws=KW[i]
    for j,(txt_,wi) in enumerate(ch):
        a=starts[i]+ws[wi][0]
        e=starts[i]+(ws[ch[j+1][1]][0] if j+1<len(ch) else ws[-1][1]+0.35)
        CAPS.append((a,e,capspr(txt_)))
for j,(txt_,wi) in enumerate(SONCH):
    a=VS+SON['w'][wi][0]; e=VS+(SON['w'][SONCH[j+1][1]][0] if j+1<len(SONCH) else SON['w'][-1][1]+0.5)
    CAPS.append((a,e,capspr(txt_)))

random.seed(5); SPARK=[(random.uniform(90,W-90),random.uniform(0,1100),random.uniform(0.5,1.5),random.random()*6.28,random.uniform(5,11)) for _ in range(26)]
SW=SON['w']; tw=lambda i: VS+SW[i][0]
RED=(237,73,86)
def heart(sz,col,outline=None):
    k=4; S=sz*k; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im)
    pts=[]
    for i in range(200):
        a=2*math.pi*i/200; x=16*math.sin(a)**3; y=13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)
        pts.append((S/2+x*S/36,S/2-y*S/36+S*0.04))
    if outline: d.line(pts+[pts[0]],fill=outline,width=int(S*0.07),joint='curve')
    else: d.polygon(pts,fill=col)
    return im.resize((sz,sz),Image.LANCZOS)
def bubble(sz,col):
    k=4; S=sz*k; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); w_=int(S*0.07)
    d.ellipse([S*0.08,S*0.1,S*0.92,S*0.86],outline=col,width=w_); d.polygon([(S*0.18,S*0.7),(S*0.1,S*0.95),(S*0.4,S*0.82)],fill=col)
    return im.resize((sz,sz),Image.LANCZOS)
def plane(sz,col):
    k=4; S=sz*k; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); w_=int(S*0.07)
    p=[(S*0.08,S*0.42),(S*0.92,S*0.1),(S*0.62,S*0.92),(S*0.46,S*0.56)]
    d.line(p+[p[0]],fill=col,width=w_,joint='curve'); d.line([(S*0.46,S*0.56),(S*0.92,S*0.1)],fill=col,width=w_)
    return im.resize((sz,sz),Image.LANCZOS)
def bookmark(sz,col):
    k=4; S=sz*k; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); w_=int(S*0.07)
    p=[(S*0.22,S*0.08),(S*0.78,S*0.08),(S*0.78,S*0.92),(S*0.5,S*0.68),(S*0.22,S*0.92)]
    d.line(p+[p[0]],fill=col,width=w_,joint='curve'); return im.resize((sz,sz),Image.LANCZOS)
WH=(255,255,255,255)
IC={'h0':heart(120,None,WH),'h1':heart(120,RED+(255,)),'c':bubble(120,WH),'s0':plane(120,WH),'s1':plane(120,GOLD+(255,)),'b':bookmark(120,WH)}
LB={k:txt(v,34,'ExtraBold',SOFT) for k,v in {'h':'BEĞEN','c':'YORUM','s':'PAYLAŞ','b':'KAYDET'}.items()}
def button(label,bg,fg,check=False):
    f=F(54,'Black'); l,t_,r,b=f.getbbox(label); px=60; extra=70 if True else 0
    w_=int(r-l+px*2+extra); h_=120; k=2
    im=Image.new('RGBA',(w_*k,h_*k),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w_*k-1,h_*k-1],radius=60*k,fill=bg)
    cx=px*k+10; cy=h_*k/2
    if check: d.line([(cx-18,cy),(cx,cy+20),(cx+34,cy-24)],fill=fg,width=12,joint='curve')
    else: d.line([(cx-22,cy),(cx+26,cy)],fill=fg,width=12); d.line([(cx+2,cy-24),(cx+2,cy+24)],fill=fg,width=12)
    im=im.resize((w_,h_),Image.LANCZOS); ImageDraw.Draw(im).text((px+extra-l,(h_-(b-t_))/2-t_),label,font=f,fill=fg); return im
BT0=button('TAKİP ET',RED+(255,),(255,255,255)); BT1=button('TAKİP EDİLİYOR',(60,70,95,255),(255,255,255),True)
NAME=txt('İKİZCE HİZMET MERKEZİ',66,'Black'); HANDLE=TX['handle']
SERV=[txt('DUYURULAR',40,'ExtraBold',GOLD),txt('HAVA DURUMU',40,'ExtraBold',GOLD),txt('NÖBETÇİ ECZANE',40,'ExtraBold',GOLD),txt('NOTER',40,'ExtraBold',GOLD),txt('USTA HİZMETLERİ',40,'ExtraBold',GOLD)]
def ripple(fr,x,y,lt):
    if not (0<=lt<0.6): return
    d=ImageDraw.Draw(fr); r=30+110*eout(lt/0.6); a=int(220*(1-lt/0.6))
    d.ellipse([x-r,y-r,x+r,y+r],outline=(255,255,255,a),width=6)
    if lt<0.25: d.ellipse([x-26,y-26,x+26,y+26],fill=(255,255,255,int(160*(1-lt/0.25))))
def burst(fr,x,y,lt):
    if not (0<=lt<0.7): return
    d=ImageDraw.Draw(fr)
    for i in range(10):
        a=2*math.pi*i/10; r1=70+90*eout(lt/0.7); r2=r1+26; al=int(255*(1-lt/0.7))
        d.line([(x+math.cos(a)*r1,y+math.sin(a)*r1),(x+math.cos(a)*r2,y+math.sin(a)*r2)],fill=RED+(al,) if i%2 else GOLD+(al,),width=7)
def endcard(fr,t):
    e=t-ENDT
    # yarı saydam panel
    pa=eout(e/0.45)
    if pa>0:
        pn=Image.new('RGBA',(W,H),(0,0,0,0)); pd=ImageDraw.Draw(pn)
        y0=965-535*pa; y1=965+535*pa
        glow=0.5+0.5*math.sin(t*4.0)
        pd.rounded_rectangle([60,y0,W-60,y1],radius=50,fill=(8,12,30,int(205*pa)))
        for k_,wd in ((0,16),(1,8)):
            pd.rounded_rectangle([60-k_*6,y0-k_*6,W-60+k_*6,y1+k_*6],radius=50+k_*6,outline=(255,206,90,int((60+120*glow)*pa/(1+k_*2))),width=wd if k_ else 4)
        # çerçevede dolaşan ışık
        per=2*(W-120)+2*(y1-y0); pos=(t*900)%per
        def pt(p):
            if p<W-120: return (60+p,y0)
            p-=W-120
            if p<y1-y0: return (W-60,y0+p)
            p-=y1-y0
            if p<W-120: return (W-60-p,y1)
            return (60,y1-(p-(W-120)))
        for k_ in range(14):
            x_,y_=pt((pos-k_*14)%per); r_=10-k_*0.6
            pd.ellipse([x_-r_,y_-r_,x_+r_,y_+r_],fill=(255,236,170,int(230*(1-k_/14)*pa)))
        fr.alpha_composite(pn)
    # parıltılar
    d_=ImageDraw.Draw(fr)
    for (sx,sy,sp,ph,sz) in SPARK:
        if e<0.3: break
        yy=(sy-(e*sp*60))%1100+420; al=0.5+0.5*math.sin(ph+e*5)
        if al<0.15: continue
        r_=sz*al; c_=(255,226,140,int(255*al))
        d_.line([(sx-r_*2.2,yy),(sx+r_*2.2,yy)],fill=c_,width=3); d_.line([(sx,yy-r_*2.2),(sx,yy+r_*2.2)],fill=c_,width=3)
    # logo zıplama + parlama
    if e>=0.2:
        b_=1+0.06*math.sin(max(0,e-0.6)*3.2) if e>0.6 else 1+0.4*(1-eout((e-0.2)/0.4))
        put(fr,logo,W/2,590,min(1,(e-0.2)/0.3),b_)
    pop(fr,HANDLE,W/2,590+logo.height/2+60,e,0.5)
    if 0.5<e<0.9: flashx=1
    # hizmetler (2x2)
    for i,sp in enumerate(SERV):
        x=W/2+((-220 if i%2==0 else 220) if i<4 else 0); y=850+(i//2)*62
        pop(fr,sp,x,y,t,tw(10)+i*0.22)
    # ikonlar
    xs=[200,413,626,839]; yI=1120
    keys=[('h0','h'),('c','c'),('s0','s'),('b','b')]
    for i,(ik,lk) in enumerate(keys):
        t0=ENDT+0.6+i*0.12
        icon=IC[ik]
        if ik=='h0' and t>=tw(1)+0.15: icon=IC['h1']
        if ik=='s0' and t>=tw(2)+0.15: icon=IC['s1']
        sc=1.0
        if ik=='h0' and 0<=t-tw(1)-0.15<0.35: sc=1+0.35*math.sin(math.pi*(t-tw(1)-0.15)/0.35)
        if ik=='s0' and 0<=t-tw(2)-0.15<0.35: sc=1+0.3*math.sin(math.pi*(t-tw(2)-0.15)/0.35)
        if t>=t0: put(fr,icon,xs[i],yI,min(1,(t-t0)/0.3),sc*(1+0.3*(1-eout((t-t0)/0.35))))
        if t>=t0+0.1: put(fr,LB[lk],xs[i],yI+95,min(1,(t-t0-0.1)/0.3))
    ripple(fr,xs[0],yI,t-tw(1)); burst(fr,xs[0],yI,t-tw(1)-0.15)
    ripple(fr,xs[2],yI,t-tw(2))
    # takip butonu
    bt=BT1 if t>=tw(5)+0.15 else BT0
    if t>=ENDT+1.0:
        sc=1+0.05*math.sin((t)*6) if t<tw(5) else (1+0.2*math.sin(math.pi*min(1,(t-tw(5)-0.15)/0.35)) if t-tw(5)-0.15<0.35 and t>=tw(5)+0.15 else 1)
        put(fr,bt,W/2,1360,min(1,(t-ENDT-1.0)/0.3),sc)
    ripple(fr,W/2,1360,t-tw(5))

KAP=True
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','kap_v.mp4'],stdin=subprocess.PIPE)
S0,S1,S2,S3,S4=starts; checks={}
for fi in range(int(ENDT*FPS),N):
    t=fi/FPS; flash=0
    if t<S1-0.3:   # 1: gün batımı -> gece
        lt=t; p=ease((lt-0.2)/2.2)
        fr=Image.blend(DUSK,NIGHT,p).convert('RGBA'); skystars(fr,t,p)
        sy=1150+420*eout((lt)/2.4); put(fr,SUN,W/2,sy,1-ease((lt-1.6)/0.8))
        fr.alpha_composite(sil)
        pop(fr,TX['bugece'],W/2,620,lt,0.9); pop(fr,TX['enuzun'],W/2,780,lt,1.4); pop(fr,TX['tarih'],W/2,870,lt,1.8)
    elif t<S2-0.3:  # 2: 24 saat halkası
        lt=t-(S1-0.3); fr=NIGHT.convert('RGBA'); skystars(fr,t); fr.alpha_composite(sil)
        frac=eout((lt-0.3)/2.6)
        rg=ring(frac); put(fr,rg,W/2,820,min(1,lt/0.3))
        pop(fr,TX['malatya'],W/2,350,lt,0.1); pop(fr,TX['saat'],W/2,780,lt,1.0); pop(fr,TX['saatlik'],W/2,890,lt,1.3)
        pop(fr,TX['yarin'],W/2,1250,lt,3.6); pop(fr,TX['uzuyor'],W/2,1330,lt,3.9)
    elif t<S3-0.3:  # 3: AY DOĞUŞU
        lt=t-(S2-0.3); fr=NIGHT.convert('RGBA'); skystars(fr,t)
        rise=eout((lt-0.6)/5.0); my=HORIZON+250-rise*830; R=260-40*rise
        col=Image.blend(MOONO.convert('RGB'),MOON.convert('RGB'),rise).convert('RGBA'); col.putalpha(Image.blend(MOONO.getchannel('A').convert('L'),MOON.getchannel('A').convert('L'),rise))
        moonput(fr,col,W/2,my,R); fr.alpha_composite(sil)
        pop(fr,TX['surpriz'],W/2,300,lt,0.1,3.0)
        pop(fr,TX['tarih2'],W/2,250,lt,3.2); pop(fr,TX['dolunay'],W/2,380,lt,3.5)
        if 3.5<lt<3.9: flash=1-(lt-3.5)/0.4
    elif t<S4-0.3:  # 4: UZAY – Dünya'ya yaklaşma
        lt=t-(S3-0.3); fr=SPACE.convert('RGBA')
        ex,ey=W/2,1060; put(fr,EARTH,ex,ey)
        # yörünge elipsi
        d=ImageDraw.Draw(fr); cx0,cy0,a,b=ex,ey-330,470,620
        d.ellipse([cx0-a,cy0-b,cx0+a,cy0+b],outline=(255,255,255,60),width=3)
        p=ease((lt-0.6)/4.2); ang=math.radians(-90+150*p)  # yukarıdan (uzak) aşağı-yana
        ang=math.radians(-90)+p*math.radians(160)
        mx=cx0+a*math.sin(p*math.pi*0.0)  # placeholder
        th=math.radians(-90)*(1-p)+math.radians(52)*p
        mx=cx0+a*math.cos(th); my=cy0+b*math.sin(th)
        dist=math.hypot(mx-ex,my-ey)
        R=46+26*p; moonput(fr,MOON,mx,my,R)
        # mesafe çizgisi
        d.line([(ex,ey),(mx,my)],fill=GOLD+(200,),width=4)
        km=int(406000-(406000-356740)*p); km=round(km/10)*10 if p<1 else 356740
        num=txt(f"{km:,}".replace(',','.')+' km',84,'Black',GOLD)
        put(fr,num,W/2,1430,min(1,lt/0.4),1.0+0.12*(p>=1 and lt<6.0))
        put(fr,TX['dunya'],ex,ey+250); put(fr,TX['ay'],mx,my-R*1.6-10)
        pop(fr,TX['since'],W/2,200,lt,0.3); pop(fr,TX['enyakin'],W/2,290,lt,0.7); pop(fr,TX['dolunay2'],W/2,400,lt,5.0)
        if 4.8<lt<5.2: flash=0.7*(1-(lt-4.8)/0.4)
    else:  # 5: dev dolunay + kapanış
        lt=t-(S4-0.3); fr=NIGHT.convert('RGBA'); skystars(fr,t)
        pulse=1+0.03*math.sin(lt*2.2)
        if t<ENDT: R=(200+80*eout(lt/2.0))*pulse; my=820
        else:
            q=ease((t-ENDT)/1.0); R=(280-185*q)*pulse; my=820-560*q
        if not KAP: moonput(fr,MOON,W/2,my,R)
        fr.alpha_composite(sil)
        if t<ENDT:
            pop(fr,TX['carsamba'],W/2,260,lt,0.1,ENDT-(S4-0.3)-0.3); pop(fr,TX['bakin'],W/2,360,lt,0.5,ENDT-(S4-0.3)-0.3)
            pop(fr,TX['paylas1'],W/2,1240,lt,3.4,ENDT-(S4-0.3)-0.3); pop(fr,TX['paylas2'],W/2,1320,lt,3.7,ENDT-(S4-0.3)-0.3)
        else:
            e=t-ENDT; endcard(fr,t)
    # sahne geçişlerinde kısa siyah dip
    for s in (S1,S2,S3,S4):
        dd=abs(t-(s-0.3))
        if dd<0.18: fr=Image.blend(fr.convert('RGB'),Image.new('RGB',(W,H)),0.85*(1-dd/0.18)).convert('RGBA')
    for (ca,ce,sp) in CAPS:
        if ca-0.05<=t<ce:
            p=eout((t-ca)/0.18); put(fr,sp,W/2,1660+int(18*(1-p)),min(1,p*1.2))
    out=fr.convert('RGB')
    if flash>0: out=Image.blend(out,Image.new('RGB',(W,H),(255,255,255)),0.6*flash)
    fi_=ease((t-ENDT)/0.3)
    if fi_<1: out=Image.blend(Image.new('RGB',(W,H)),out,fi_)
    fo=ease((t-(TOTAL-0.7))/0.7)
    if fo>0: out=Image.blend(out,Image.new('RGB',(W,H)),fo)
    for nm,tt in (('a',1.9),('b',S1+3.0),('c',S1+6.5),('d',S2+1.5),('e',S2+5.0),('f',S3+2.5),('g',S3+6.5),('h',S4+4.0),('i',ENDT+0.9),('j',VS+1.0),('k',VS+3.0),('l',VS+7.0),('m',TOTAL-0.9)):
        if fi==int(tt*FPS): out.save(f'kap_{nm}.jpg',quality=85)
    ff.stdin.write(out.tobytes())
ff.stdin.close(); ff.wait()
json.dump({'starts':starts,'total':TOTAL,'vs':VS,'sfx':{'whoosh':[ENDT],'pop':[ENDT+0.2,ENDT+0.5]+[ENDT+0.6+i*0.12 for i in range(4)]+[ENDT+1.0]+[tw(10)+i*0.25 for i in range(4)],'like':[tw(1)+0.12],'share':[tw(2)+0.12],'follow':[tw(5)+0.12]}},open('zaman_kap.json','w')); print('ok',TOTAL)
