import numpy as np, cv2, subprocess, math, sys
from PIL import ImageFile; ImageFile.LOAD_TRUNCATED_IMAGES=True
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; FPS=30; B=60/140
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
IB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
IXB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
IM='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
def F(p,s): return ImageFont.truetype(p,s)
RED=(220,30,38); YEL=(255,206,0); WHITE=(255,255,255); NAVY=(10,20,48)

# ---------- static background ----------
bg=Image.new('RGB',(W,H),NAVY)
d=ImageDraw.Draw(bg)
for y in range(H):  # vertical gradient
    c=int(10+14*(1-abs(y-H*0.45)/(H*0.6)))
    d.line([(0,y),(W,y)],fill=(max(6,c-4),max(14,c+4),max(36,c+30)))
for x in range(0,W,60): d.line([(x,0),(x,H)],fill=(28,48,90),width=1)
for y in range(0,H,60): d.line([(0,y),(W,y)],fill=(28,48,90),width=1)
# faint map blob (stylised land shape)
rng=np.random.default_rng(3)
pts=[(620+380*math.cos(a)*(0.8+0.25*rng.random()),620+230*math.sin(a)*(0.8+0.25*rng.random())) for a in np.linspace(0,2*math.pi,28,endpoint=False)]
ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
od.polygon(pts,fill=(40,70,125,70),outline=(70,110,180,140))
bg=Image.alpha_composite(bg.convert('RGBA'),ov)
d=ImageDraw.Draw(bg)
# header logo
d.rounded_rectangle([60,60,170,170],22,fill=RED)
d.text((115,115),'İH',font=F(ANTON,66),fill=WHITE,anchor='mm')
d.text((195,78),'İKİZCE HİZMET MERKEZİ',font=F(IXB,46),fill=WHITE)
d.text((197,132),'@ikizce_hizmet_merkezi',font=F(IM,32),fill=(170,190,230))
BG=cv2.cvtColor(np.array(bg.convert('RGB')),cv2.COLOR_RGB2BGR)
RADAR=(820,560)

def layer(w,h): return Image.new('RGBA',(w,h),(0,0,0,0))
def to_np(im): a=np.array(im); return cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)

# red band
band=layer(W,150); bd=ImageDraw.Draw(band)
bd.polygon([(0,0),(780,0),(730,150),(0,150)],fill=RED)
bd.text((60,75),'SON DAKİKA',font=F(ANTON,104),fill=WHITE,anchor='lm')
BAND=to_np(band)

def headlayer(txt,size,fill):
    f=F(ANTON,size); tmp=ImageDraw.Draw(layer(1,1))
    while tmp.textlength(txt,font=f)>W-120: size-=4; f=F(ANTON,size)
    bb=tmp.textbbox((0,0),txt,font=f); h=bb[3]-bb[1]
    im=layer(W,h+24); ImageDraw.Draw(im).text((60,12-bb[1]),txt,font=f,fill=fill)
    return to_np(im)
def textlayer(txt,font,fill,maxw=W-120,spacing=10,stroke=0):
    lines=[];words=txt.split();cur=''
    tmp=ImageDraw.Draw(layer(1,1))
    for wd in words:
        c=(cur+' '+wd).strip()
        if tmp.textlength(c,font=font)<=maxw: cur=c
        else: lines.append(cur); cur=wd
    lines.append(cur)
    asc,desc=font.getmetrics(); lh=asc+desc+spacing
    im=layer(W,lh*len(lines)+10); dd=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        dd.text((60,i*lh),l,font=font,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0))
    return to_np(im)

HEAD=[headlayer("İKİZCE'DE",120,WHITE),
      headlayer('ELEKTRİKLER KESİLDİ',120,WHITE),
      headlayer('ARIZA KAYDINI SAYFAMIZ OLUŞTURDU',120,YEL)]
#DESC=textlayer("İkizce Hizmet Merkezi olarak gerekli görüşmeler sağlandı:",F(IM,40),(215,225,245))

PHOTO=Image.open('/mnt/user-data/uploads/568476c5-image.jpg').convert('RGB')
def card(name,quote,thumb=False):
    im=layer(W,168); dd=ImageDraw.Draw(im)
    maxw=W-170
    dd.rounded_rectangle([50,0,W-50,160],18,fill=(255,255,255,235))
    dd.rectangle([50,0,64,160],fill=RED)
    if thumb:
        th=PHOTO.crop((360,195,720,425)).resize((176,112))
        dd.rounded_rectangle([W-330,10,W-60,150],14,fill=(236,238,244,255))
        im.paste(th,(W-283,38))
        dd.text((W-195,24),'21.31 • 186 GÖRÜŞMESİ',font=F(IB,20),fill=RED,anchor='mm')
        maxw=W-470
    dd.text((92,16),name,font=F(IXB,34),fill=RED)
    f=F(IB,35); words=quote.split(); lines=[];cur=''
    for wd in words:
        c=(cur+' '+wd).strip()
        if dd.textlength(c,font=f)<=maxw: cur=c
        else: lines.append(cur);cur=wd
    lines.append(cur)
    for i,l in enumerate(lines[:2]): dd.text((92,64+i*44),l,font=f,fill=NAVY)
    return to_np(im)
CARDS=[card('186 ELEKTRİK ARIZA HATTI','Arıza kaydını sayfamız İkizce Hizmet Merkezi oluşturdu.',thumb=True),
       card('EDİNİLEN BİLGİ','Kesinti arıza kaynaklı, ekipler çalışmalarını sürdürüyor.'),
       card('ENERJİ NE ZAMAN GELECEK?','En kısa zamanda yeniden enerji verilmesi planlanıyor.')]
INFO=textlayer('Yer: İkizce  •  Saat: 21.31  •  Kaynak: 186 Elektrik Arıza Hattı',F(IB,30),(170,190,230))
WARN=textlayer('Elektrik gelmeden önce hassas cihazlarınızın fişini çekin.',F(IXB,36),YEL)

# ticker
tk=Image.new('RGBA',(W,92),(0,0,0,0)); td=ImageDraw.Draw(tk)
td.rectangle([0,0,W,92],fill=(5,10,28,240))
TK=to_np(tk)
msg='   Sıcak gelişmelerden haberdar olmak için sayfamızı takip etmeyi unutmayın • @ikizce_hizmet_merkezi   •'
ft=F(IB,36); mw=int(ImageDraw.Draw(layer(1,1)).textlength(msg,font=ft))
strip=layer(mw*3,92); sd=ImageDraw.Draw(strip)
for i in range(3): sd.text((i*mw,46),msg,font=ft,fill=WHITE,anchor='lm')
STRIP=to_np(strip)
live=layer(190,92); ld=ImageDraw.Draw(live)
ld.rectangle([0,0,190,92],fill=RED); ld.ellipse([22,36,42,56],fill=WHITE)
ld.text((112,46),'CANLI',font=F(ANTON,46),fill=WHITE,anchor='mm')
LIVE=to_np(live)

def blit(fr,lay,x,y,alpha=1.0):
    h,w=lay.shape[:2]
    x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or alpha<=0: return
    l=lay[y0-y:y1-y,x0-x:x1-x]
    a=(l[:,:,3:4].astype(np.float32)/255)*alpha
    roi=fr[y0:y1,x0:x1].astype(np.float32)
    fr[y0:y1,x0:x1]=(roi*(1-a)+l[:,:,:3]*a).astype(np.uint8)


import json
PLAN=json.load(open('/home/claude/tts/plan.json')); GAP=0.35
t=0.0; SC=[]; SENT=[]
for si,sc in enumerate(PLAN):
    t=math.ceil(t/B)*B
    if si==0: t=B
    SC.append(t); t+=0.6; row=[]
    for it in sc: row.append((t,t+it['dur'],it['sub'])); t+=it['dur']+GAP
    SENT.append(row); t+=0.3
DUR=t+0.4
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
T_BAND=SC[1]; T_HEAD=[SC[1]+0.6,SC[1]+1.0,SENT[1][1][0]]; T_UL=SENT[1][1][0]+0.4
T_CARD=[SENT[1][1][0]+1.5,SENT[2][0][0],SENT[2][1][0]]
T_K0=0.0; T_K1=SC[1]; T_INFO=SC[3]; T_WARN=SENT[3][0][0]; T_STAMP=SENT[0][2][0]+2.5
hits=SC
# kanit full frame
from PIL import ImageFile
kb=Image.new('RGB',(W,H),NAVY); kd=ImageDraw.Draw(kb)
kb=Image.fromarray(cv2.cvtColor(BG,cv2.COLOR_BGR2RGB)); kd=ImageDraw.Draw(kb)
kd.rectangle([0,225,W,600],fill=NAVY)
for x in range(0,W,60): kd.line([(x,225),(x,600)],fill=(28,48,90))
for y_ in range(240,601,60): kd.line([(0,y_),(W,y_)],fill=(28,48,90))
kd.polygon([(0,225),(780,225),(730,375),(0,375)],fill=RED); kd.text((60,300),'ARIZA KAYDI',font=F(ANTON,96),fill=WHITE,anchor='lm')
kd.multiline_text((60,400),'İkizce Hizmet Merkezi olarak oluşan elektrik\nkesintisi için 186 ile görüşme sağlayıp\narıza kaydı oluşturduk.',font=F(IXB,40),fill=YEL,spacing=12)
ph=PHOTO.crop((0,0,1080,760)); pw=940; phh=int(760*pw/1080); ph=ph.resize((pw,phh))
kd.rounded_rectangle([(W-pw)//2-20,590,(W+pw)//2+19,590+phh+39],36,fill=(20,20,24))
m=Image.new('L',(pw,phh),0); ImageDraw.Draw(m).rounded_rectangle([0,0,pw-1,phh-1],24,fill=255)
kb.paste(ph,((W-pw)//2,610),m)
yy=590+phh+40+30
kd.text((W//2,yy+30),'21.31  •  186 Elektrik Arıza Hattı  •  Süre 00:44',font=F(IB,32),fill=WHITE,anchor='mm')
KBASE=cv2.cvtColor(np.array(kb),cv2.COLOR_RGB2BGR)
st=layer(W,110); sd=ImageDraw.Draw(st)
sd.rounded_rectangle([60,10,W-60,95],16,fill=RED,outline=YEL,width=5); sd.text((W//2,52),'KAYDI İKİZCE HİZMET MERKEZİ OLUŞTURDU',font=F(ANTON,50),fill=WHITE,anchor='mm')
STAMP=to_np(st); STAMP_Y=yy+70
# subtitles
SUBF=F(IB,40)
def sublayer(txt):
    tmp=ImageDraw.Draw(layer(1,1)); words=txt.split(); lines=[];cur=''
    for wd in words:
        c=(cur+' '+wd).strip()
        if tmp.textlength(c,font=SUBF)<=W-160: cur=c
        else: lines.append(cur);cur=wd
    lines.append(cur); lines=lines[:3]; h=len(lines)*52+30
    im=layer(W,h); dd=ImageDraw.Draw(im)
    dd.rounded_rectangle([40,0,W-40,h],18,fill=(0,0,0,190))
    for i,l in enumerate(lines): dd.text((W//2,15+i*52+26),l,font=SUBF,fill=WHITE,anchor='mm')
    return to_np(im)
SUBS=[(a,b,sublayer(x)) for row in SENT for (a,b,x) in row]
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-i','/home/claude/v3_mix.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k','-ar','48000','-shortest','-movflags','+faststart','/home/claude/govde_sunuculu.mp4'],stdin=subprocess.PIPE)
only=[float(a) for a in sys.argv[1:]]
frames=[int(s*FPS) for s in only] if only else range(int(DUR*FPS))
for fi in frames:
    t=fi/FPS; fr=BG.copy()
    for k in range(3):
        ph_=((t*0.9+k/3)%1); r=int(30+260*ph_); a=(1-ph_)
        ov=fr.copy(); cv2.circle(ov,RADAR,r,(60,60,235),3,cv2.LINE_AA); cv2.addWeighted(ov,a*0.7,fr,1-a*0.7,0,fr)
    blink=0.55+0.45*(1 if (t*2.4)%1<0.6 else 0)
    ov=fr.copy(); cv2.circle(ov,RADAR,20,(40,40,235),-1,cv2.LINE_AA); cv2.addWeighted(ov,blink,fr,1-blink,0,fr)
    if t>=T_BAND: p=ease((t-T_BAND)/0.3); blit(fr,BAND,int(-W+W*p),225)
    y=400
    for tt,L in zip(T_HEAD,HEAD):
        if t>=tt: p=ease((t-tt)/0.3); blit(fr,L,0,y+int(40*(1-p)),p)
        y+=L.shape[0]+6
    if t>=T_UL: p=ease((t-T_UL)/0.35); cv2.rectangle(fr,(60,y+8),(60+int(700*p),y+22),(38,30,220),-1)
    y+=50
    for tt,C in zip(T_CARD,CARDS):
        if t>=tt: p=ease((t-tt)/0.35); blit(fr,C,int(200*(1-p)),y,p)
        y+=C.shape[0]+4
    if t>=T_INFO: p=ease((t-T_INFO)/0.4); blit(fr,INFO,0,y+4,p)
    y+=INFO.shape[0]+2
    if t>=T_WARN: p=ease((t-T_WARN)/0.4); blit(fr,WARN,0,y,p)
    # kanit overlay
    ka=0
    if T_K0<=t<T_K1: ka=1-ease((t-(T_K1-0.35))/0.35) if t>T_K1-0.35 else 1.0
    if ka>0:
        kf=KBASE.copy()
        if t>=T_STAMP: blit(kf,STAMP,0,STAMP_Y,ease((t-T_STAMP)/0.3))
        fr=cv2.addWeighted(kf,ka,fr,1-ka,0)
    for a_,b_,S in SUBS:
        if a_-0.05<=t<b_+0.3: blit(fr,S,0,1795-S.shape[0]-16)
    blit(fr,TK,0,H-112); off=int((t*170)%mw); blit(fr,STRIP,190-off,H-112); blit(fr,LIVE,0,H-112)
    if 0<=t-T_BAND<0.35:
        a=(1-(t-T_BAND)/0.35)*22; M=np.float32([[1,0,a*math.sin(t*90)],[0,1,a*math.cos(t*70)]])
        fr=cv2.warpAffine(fr,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    for h in hits:
        if 0<=t-h<0.18: a=0.55*(1-(t-h)/0.18); fr=cv2.addWeighted(fr,1-a,np.full_like(fr,255),a,0)
    if t>DUR-0.6: a=min(1,(t-(DUR-0.6))/0.6); fr=(fr*(1-a)).astype(np.uint8)
    if only: print(t,'y_end',y); cv2.imwrite(f'/home/claude/sv_{t:.1f}.jpg',fr)
    else: ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
