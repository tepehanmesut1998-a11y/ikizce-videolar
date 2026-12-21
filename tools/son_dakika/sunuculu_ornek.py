import numpy as np, cv2, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json
W,H=1080,1920; FPS=30; B=60/140
PLAN=json.load(open('/home/claude/tts/plan.json'))
GAP=0.35
SC_START=[]; SENT=[]  # SENT: list of (start,end,sub,file,scene,idx)
t=0.0
for si,sc in enumerate(PLAN):
    t=math.ceil(t/B)*B  # align scene start to beat
    if si==0: t=B
    SC_START.append(t); t+=0.6
    for li,it in enumerate(sc):
        SENT.append((t,t+it['dur'],it['sub'],it['file'],si,li)); t+=it['dur']+GAP
    t+=0.3
DUR=t+0.4
def sstart(si,li): return [x[0] for x in SENT if x[4]==si and x[5]==li][0]
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
IB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
IXB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
IM='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
def F(p,s): return ImageFont.truetype(p,s)
RED=(220,30,38); YEL=(255,206,0); WHITE=(255,255,255); NAVY=(10,20,48); SOFT=(200,214,240)
CARD_IMG='/home/claude/ikizce-videolar/gorseller/ikizce-tanitim-whatsapp-v2.jpg'
OUT='/home/claude/v3_govde.mp4'
AUDIO='/home/claude/v3_mix.wav'

def layer(w,h): return Image.new('RGBA',(w,h),(0,0,0,0))
def to_np(im): return cv2.cvtColor(np.array(im),cv2.COLOR_RGBA2BGRA)
TMP=ImageDraw.Draw(layer(1,1))
def wrap(txt,font,maxw):
    lines=[];cur=''
    for wd in txt.split():
        c=(cur+' '+wd).strip()
        if TMP.textlength(c,font=font)<=maxw: cur=c
        else: lines.append(cur);cur=wd
    lines.append(cur); return lines

# ---------- background ----------
bg=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(bg)
for y in range(H):
    c=int(10+14*(1-abs(y-H*0.45)/(H*0.6)))
    d.line([(0,y),(W,y)],fill=(max(6,c-4),max(14,c+4),max(36,c+30)))
for x in range(0,W,60): d.line([(x,0),(x,H)],fill=(28,48,90))
for y in range(0,H,60): d.line([(0,y),(W,y)],fill=(28,48,90))
d.rounded_rectangle([60,60,170,170],22,fill=RED)
d.text((115,115),'İH',font=F(ANTON,66),fill=WHITE,anchor='mm')
d.text((195,78),'İKİZCE HİZMET MERKEZİ',font=F(IXB,46),fill=WHITE)
d.text((197,132),'@ikizce_hizmet_merkezi',font=F(IM,32),fill=(170,190,230))
BG=cv2.cvtColor(np.array(bg),cv2.COLOR_RGB2BGR)

band=layer(W,150); bd=ImageDraw.Draw(band)
bd.polygon([(0,0),(780,0),(730,150),(0,150)],fill=RED)
bd.text((60,75),'SON DAKİKA',font=F(ANTON,104),fill=WHITE,anchor='lm')
BAND=to_np(band)

def head(txt,size,fill):
    f=F(ANTON,size)
    while TMP.textlength(txt,font=f)>W-120: size-=4; f=F(ANTON,size)
    bb=TMP.textbbox((0,0),txt,font=f); im=layer(W,bb[3]-bb[1]+24)
    ImageDraw.Draw(im).text((60,12-bb[1]),txt,font=f,fill=fill); return to_np(im)
def para(txt,font,fill,maxw=W-120,lh=None):
    ls=wrap(txt,font,maxw); a,dd=font.getmetrics(); lh=lh or a+dd+8
    im=layer(W,lh*len(ls)+8); dr=ImageDraw.Draw(im)
    for i,l in enumerate(ls): dr.text((60,i*lh),l,font=font,fill=fill)
    return to_np(im)
def section(txt):
    f=F(ANTON,64); w=int(TMP.textlength(txt,font=f))+60
    im=layer(W,96); dr=ImageDraw.Draw(im)
    dr.rectangle([60,8,60+w,88],fill=YEL); dr.text((90,48),txt,font=f,fill=NAVY,anchor='lm')
    return to_np(im)

# ---- scene 1: title ----
S1=[head("VAN'DAN",170,WHITE),head("MALATYA'YA",170,WHITE),head('PEŞ PEŞE DEPREMLER',170,WHITE),
    head('UZMANLAR MALATYA İÇİN',170,YEL),head('NE DİYOR?',170,YEL)]

# ---- scene 2: timeline ----
def row(date,place,mag,col):
    im=layer(W,190); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle([60,0,W-60,172],20,fill=(255,255,255,236))
    dr.rounded_rectangle([82,20,272,152],16,fill=col)
    dr.text((177,86),mag,font=F(ANTON,96),fill=WHITE,anchor='mm')
    dr.text((305,30),place,font=F(IXB,52),fill=NAVY)
    dr.text((305,100),date,font=F(IB,38),fill=(80,90,120))
    return to_np(im)
VANC=(30,30,190)  # red for Van (BGR not used here; PIL RGB)
S2T=section('SON 6 GÜNDE NELER OLDU?')
S2=[row('16 Aralık • 13.45','Pütürge (Malatya)','4,7',(232,120,20)),
    row('20 Aralık • 00.36','Muradiye (Van)','5,7',RED),
    row('20 Aralık • 16.06','Doğanşehir (Malatya)','4,2',(232,120,20)),
    row('21 Aralık • 15.40','Muradiye (Van)','5,4',RED)]
S2N=para("Van'daki 5,7'lik depremde 5 kişi yaralandı. Malatya'da olumsuz durum bildirilmedi.  Kaynak: AFAD",F(IB,38),SOFT)

# ---- scene 3: connection ----
S3T=section('VAN İLE MALATYA BAĞLANTILI MI?')
m=layer(W,560); dr=ImageDraw.Draw(m)
dr.rounded_rectangle([60,0,W-60,550],24,fill=(255,255,255,26),outline=(90,130,200,180),width=2)
pm,pv=(270,300),(790,230)
for k in range(0,520,24): dr.line([(pm[0]+k,pm[1]+(pv[1]-pm[1])*k/520),(pm[0]+k+12,pm[1]+(pv[1]-pm[1])*(k+12)/520)],fill=(200,214,240),width=4)
for p,c,lab,sub in [(pm,(232,120,20),'MALATYA','Doğu Anadolu|Fay Zonu'),(pv,RED,'VAN','Van Gölü|çevresi faylar')]:
    dr.ellipse([p[0]-32,p[1]-32,p[0]+32,p[1]+32],fill=c,outline=WHITE,width=5)
    dr.text((p[0],p[1]-70),lab,font=F(ANTON,72),fill=WHITE,anchor='mb')
    [dr.text((p[0],p[1]+56+j*40),sl,font=F(IB,32),fill=SOFT,anchor='mt') for j,sl in enumerate(sub.split('|'))]
dr.text((540,480),'≈ 500 km',font=F(ANTON,70),fill=YEL,anchor='mm')
S3M=to_np(m)
S3P=para("Van'daki depremler farklı bir fay sisteminde oldu. Uzmanlar Malatya'daki fayları Van'dan ayrı değerlendiriyor.",F(IB,48),WHITE)

# ---- scene 4: experts ----
def card(name,quote):
    f=F(IB,40); ls=wrap(quote,f,W-190)[:3]; h=78+52*len(ls)+18
    im=layer(W,h+6); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle([50,0,W-50,h],18,fill=(255,255,255,236)); dr.rectangle([50,0,64,h],fill=RED)
    dr.text((92,18),name,font=F(IXB,38),fill=RED)
    for i,l in enumerate(ls): dr.text((92,72+i*52),l,font=f,fill=NAVY)
    return to_np(im)
S4T=section('UZMANLAR MALATYA İÇİN NE DİYOR?')
S4=[card('Prof. Dr. Osman Bektaş','Küçük depremler, büyük deprem tehlikesinin bittiği anlamına gelmez.'),
    card('Prof. Dr. Bektaş ve Prof. Dr. Üşümezsoy','Pütürge Fayı\'ndaki kırılmamış kesime dikkat edilmeli.'),
    card('Prof. Dr. Hasan Sözbilir','Bölgedeki deprem etkinliği azalarak devam ediyor.')]

# ---- scene 5: advice ----
S5T=section('NE ÖNERİYORLAR?')
def tick(txt):
    f=F(IXB,46); ls=wrap(txt,f,W-250); h=max(130,36+58*len(ls)+28)
    im=layer(W,h+8); dr=ImageDraw.Draw(im)
    dr.rounded_rectangle([60,0,W-60,h],18,fill=(255,255,255,30),outline=(255,206,0,200),width=3)
    dr.ellipse([88,h//2-34,156,h//2+34],fill=YEL); dr.text((122,h//2+2),'✓',font=F('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',44),fill=NAVY,anchor='mm')
    y0=(h-58*len(ls))//2
    for i,l in enumerate(ls): dr.text((185,y0+i*58),l,font=f,fill=WHITE)
    return to_np(im)
S5=[tick('Hasarlı binalara girmeyin.'),
    tick('Daha önce hasar almış binanızı yetkililere yeniden kontrol ettirin.'),
    tick('Deprem çantanızı ve aile toplanma noktanızı hazır tutun.'),
    tick('Bilgiyi AFAD ve Kandilli\'den takip edin, söylentilere itibar etmeyin.')]
S5W=para('Depremin zamanı önceden bilinemez. Panik değil, hazırlık!',F(IXB,50),YEL)

# ticker
tk=layer(W,92); ImageDraw.Draw(tk).rectangle([0,0,W,92],fill=(5,10,28,240)); TK=to_np(tk)
msg='   Sıcak gelişmelerden haberdar olmak için sayfamızı takip etmeyi unutmayın • @ikizce_hizmet_merkezi   •'
ft=F(IB,36); mw=int(TMP.textlength(msg,font=ft))
st=layer(mw*3,92); sd=ImageDraw.Draw(st)
for i in range(3): sd.text((i*mw,46),msg,font=ft,fill=WHITE,anchor='lm')
STRIP=to_np(st)
lv=layer(190,92); ld=ImageDraw.Draw(lv); ld.rectangle([0,0,190,92],fill=RED); ld.ellipse([22,36,42,56],fill=WHITE)
ld.text((112,46),'CANLI',font=F(ANTON,46),fill=WHITE,anchor='mm'); LIVE=to_np(lv)

SUBF=F(IB,40)
SUBS={}
for (a,b_,sub,_,_,_) in SENT:
    ls=wrap(sub,SUBF,W-140)[:3]; h=len(ls)*52+28
    im=layer(W,h); dr=ImageDraw.Draw(im); dr.rounded_rectangle([40,0,W-40,h],14,fill=(0,0,0,185))
    for i,l in enumerate(ls): dr.text((W//2,14+i*52+26),l,font=SUBF,fill=WHITE,anchor='mm')
    SUBS[a]=to_np(im)
# promo card scene
ci=Image.open(CARD_IMG).convert('RGB')
bgc=ci.resize((int(1920*ci.width/ci.height),1920)).crop((0,0,W,H)) if False else ci.resize((1536,1920))
bgc=bgc.crop((228,0,228+W,H)).filter(ImageFilter.GaussianBlur(40))
bgc=np.array(bgc).astype(np.float32)*0.45
CARD_BG=cv2.cvtColor(bgc.astype(np.uint8),cv2.COLOR_RGB2BGR)
CARD=cv2.cvtColor(np.array(ci),cv2.COLOR_RGB2BGR)  # 1080x1350

def blit(fr,lay,x,y,alpha=1.0):
    h,w=lay.shape[:2]
    x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or alpha<=0: return
    l=lay[y0-y:y1-y,x0-x:x1-x]; a=(l[:,:,3:4].astype(np.float32)/255)*alpha
    roi=fr[y0:y1,x0:x1].astype(np.float32)
    fr[y0:y1,x0:x1]=(roi*(1-a)+l[:,:,:3]*a).astype(np.uint8)
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3

beats=lambda n:n*B
HITS=SC_START[:]
S1_0,S2_0,S3_0,S4_0,S5_0=HITS; S6_0=DUR+10
def scene_alpha(t,t0,t1):  # fade in/out of a scene's content
    return min(ease((t-t0)/0.25), 1 if t<t1-0.25 else max(0,(t1-t)/0.25))

ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-i',AUDIO,'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest',
    '-movflags','+faststart',OUT],stdin=subprocess.PIPE) if len(sys.argv)==1 else None
only=[float(a) for a in sys.argv[1:]]
frames=[int(s*FPS) for s in only] if only else range(int(DUR*FPS))
TOP=400
AREA=1600-TOP
def top(total): return TOP+max(0,(AREA-total)//2)
T1=top(sum(L.shape[0]+6 for L in S1)+30)
T2=top(S2T.shape[0]+16+sum(r.shape[0] for r in S2)+10+S2N.shape[0])
T3=top(S3T.shape[0]+20+S3M.shape[0]+20+S3P.shape[0])
T4=top(S4T.shape[0]+14+sum(c.shape[0]+10 for c in S4))
T5=top(S5T.shape[0]+16+sum(c.shape[0]+12 for c in S5)+10+S5W.shape[0])
print('tops',T1,T2,T3,T4,T5)
for fi in frames:
    t=fi/FPS
    if t<S6_0:
        fr=BG.copy()
        # radar dot top-right
        R=(930,300)
        for k in range(3):
            ph=((t*0.9+k/3)%1); ov=fr.copy(); cv2.circle(ov,R,int(20+140*ph),(60,60,235),3,cv2.LINE_AA)
            cv2.addWeighted(ov,(1-ph)*0.7,fr,1-(1-ph)*0.7,0,fr)
        cv2.circle(fr,R,16,(40,40,235),-1,cv2.LINE_AA)
        if t>=S1_0: blit(fr,BAND,int(-W+W*ease((t-S1_0)/0.3)),225)
        # scene 1
        if t<S2_0:
            y=T1
            for i,L in enumerate(S1):
                tt=sstart(0,1)+0.35*i if i<3 else sstart(0,2)+0.4*(i-3)
                if t>=tt: p=ease((t-tt)/0.3); blit(fr,L,0,y+int(40*(1-p)),p*scene_alpha(t,0,S2_0))
                y+=L.shape[0]+6
            if t>=sstart(0,2)+0.8: cv2.rectangle(fr,(60,y+8),(60+int(760*ease((t-sstart(0,2)-0.8)/0.4)),y+22),(38,30,220),-1)
        elif t<S3_0:
            a=scene_alpha(t,S2_0,S3_0); y=T2
            blit(fr,S2T,0,y,a); y+=S2T.shape[0]+16
            for i,R_ in enumerate(S2):
                tt=[sstart(1,0),sstart(1,1),sstart(1,1)+2.6,sstart(1,2)][i]
                if t>=tt: p=ease((t-tt)/0.3); blit(fr,R_,int(220*(1-p)),y,p*a)
                y+=R_.shape[0]
            if t>=sstart(1,3): blit(fr,S2N,0,y+10,ease((t-sstart(1,3))/0.4)*a)
        elif t<S4_0:
            a=scene_alpha(t,S3_0,S4_0); y=T3
            blit(fr,S3T,0,y,a); y+=S3T.shape[0]+20
            p=ease((t-sstart(2,1))/0.5); blit(fr,S3M,0,y+int(30*(1-p)),p*a); y+=S3M.shape[0]+20
            if t>=sstart(2,2): blit(fr,S3P,0,y,ease((t-sstart(2,2))/0.4)*a)
        elif t<S5_0:
            a=scene_alpha(t,S4_0,S5_0); y=T4
            blit(fr,S4T,0,y,a); y+=S4T.shape[0]+14
            for i,C in enumerate(S4):
                tt=sstart(3,i)
                if t>=tt: p=ease((t-tt)/0.35); blit(fr,C,int(200*(1-p)),y,p*a)
                y+=C.shape[0]+10
        else:
            a=scene_alpha(t,S5_0,DUR+1); y=T5
            blit(fr,S5T,0,y,a); y+=S5T.shape[0]+16
            for i,C in enumerate(S5):
                tt=[sstart(4,1),sstart(4,1)+1.6,sstart(4,2),sstart(4,2)+1.9][i]
                if t>=tt: p=ease((t-tt)/0.35); blit(fr,C,0,y+int(40*(1-p)),p*a)
                y+=C.shape[0]+12
            if t>=sstart(4,3): blit(fr,S5W,0,y+10,ease((t-sstart(4,3))/0.4)*a)
        for (a0,b0,_,_,_,_) in SENT:
            if a0<=t<b0+GAP*0.8: L=SUBS[a0]; blit(fr,L,0,1796-L.shape[0],1.0); break
        blit(fr,TK,0,H-112); off=int((t*170)%mw); blit(fr,STRIP,190-off,H-112); blit(fr,LIVE,0,H-112)
        if 0<=t-S1_0<0.35:
            s=(1-(t-S1_0)/0.35)*22
            fr=cv2.warpAffine(fr,np.float32([[1,0,s*math.sin(t*90)],[0,1,s*math.cos(t*70)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    else:
        u=t-S6_0; fr=CARD_BG.copy()
        z=1.0+0.035*min(1,u/(DUR-S6_0)); cw,ch=int(1080*z*0.96),int(1350*z*0.96)
        cimg=cv2.resize(CARD,(cw,ch),interpolation=cv2.INTER_AREA)
        p=ease(u/0.5); x=(W-cw)//2; y=(H-ch)//2+int(120*(1-p))
        y0=max(0,y); x0=max(0,x)
        sub=cimg[y0-y:min(ch,H-y),x0-x:min(cw,W-x)]
        roi=fr[y0:y0+sub.shape[0],x0:x0+sub.shape[1]]
        fr[y0:y0+sub.shape[0],x0:x0+sub.shape[1]]=cv2.addWeighted(sub,p,roi,1-p,0)
    for h in HITS:
        if 0<=t-h<0.18: a=0.55*(1-(t-h)/0.18); fr=cv2.addWeighted(fr,1-a,np.full_like(fr,255),a,0)
    if t>DUR-0.4: fr=(fr*max(0,(DUR-t)/0.4)).astype(np.uint8)
    if only: cv2.imwrite(f'/home/claude/s3_{t:.1f}.jpg',fr)
    else: ff.stdin.write(fr.tobytes())
if ff: ff.stdin.close(); ff.wait()

print('DUR',DUR,'starts',[round(x,2) for x in SC_START],'beats',[round(x/B) for x in SC_START])
