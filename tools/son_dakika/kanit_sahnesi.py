from PIL import ImageFile; ImageFile.LOAD_TRUNCATED_IMAGES=True
import numpy as np, cv2, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; FPS=30; DUR=5.0
ANTON='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
IB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; IXB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; IM='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F=ImageFont.truetype; RED=(220,30,38); YEL=(255,206,0); WHITE=(255,255,255); NAVY=(10,20,48)
bg=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(bg)
for y in range(H):
    c=int(10+14*(1-abs(y-H*0.45)/(H*0.6))); d.line([(0,y),(W,y)],fill=(max(6,c-4),max(14,c+4),max(36,c+30)))
for x in range(0,W,60): d.line([(x,0),(x,H)],fill=(28,48,90))
for y in range(0,H,60): d.line([(0,y),(W,y)],fill=(28,48,90))
d.rounded_rectangle([60,60,170,170],22,fill=RED); d.text((115,115),'İH',font=F(ANTON,66),fill=WHITE,anchor='mm')
d.text((195,78),'İKİZCE HİZMET MERKEZİ',font=F(IXB,46),fill=WHITE); d.text((197,132),'@ikizce_hizmet_merkezi',font=F(IM,32),fill=(170,190,230))
d.polygon([(0,225),(780,225),(730,375),(0,375)],fill=RED); d.text((60,300),'GÖRÜŞME KAYDI',font=F(ANTON,96),fill=WHITE,anchor='lm')
d.text((60,425),'186 Elektrik Arıza Hattı ile yapılan görüşme',font=F(IB,40),fill=YEL)
BG=np.array(bg)
ph=Image.open('/mnt/user-data/uploads/568476c5-image.jpg').convert('RGB').crop((0,0,1080,760))
pw=940; phh=int(760*pw/1080); ph=ph.resize((pw,phh))
card=Image.new('RGBA',(pw+40,phh+40),(0,0,0,0)); cd=ImageDraw.Draw(card)
cd.rounded_rectangle([0,0,pw+39,phh+39],36,fill=(20,20,24)); m=Image.new('L',(pw,phh),0); ImageDraw.Draw(m).rounded_rectangle([0,0,pw-1,phh-1],24,fill=255)
card.paste(ph,(20,20),m); CARD=np.array(card)
st=Image.new('RGBA',(W,200),(0,0,0,0)); sd=ImageDraw.Draw(st)
sd.text((W//2,40),'21.31  •  Süre 00:44  •  İkizce için arıza kaydı oluşturuldu',font=F(IB,32),fill=WHITE,anchor='mm')
sd.rounded_rectangle([W//2-200,90,W//2+200,170],16,outline=YEL,width=5); sd.text((W//2,130),'KAYIT ALINDI',font=F(ANTON,52),fill=YEL,anchor='mm')
STAMP=np.array(st)
def blit(fr,l,x,y,a=1.0):
    h,w=l.shape[:2]; al=l[:,:,3:4]/255*a; r=fr[y:y+h,x:x+w]; fr[y:y+h,x:x+w]=(r*(1-al)+l[:,:,:3]*al).astype(np.uint8)
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-',
 '-ss','1.7','-t','5','-i','/home/claude/ikizce-videolar/tools/son_dakika/Son Dakika Haber Kanali Tarzi.mp3',
 '-af','volume=0.8,afade=t=in:d=0.3,afade=t=out:st=4.2:d=0.8','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-ac','2','-shortest','kanit.mp4'],stdin=subprocess.PIPE)
import sys; only=[float(a) for a in sys.argv[1:]]
for fi in ([int(s*30) for s in only] or range(int(DUR*FPS))):
    t=fi/30; fr=BG.copy(); p=ease(t/0.5)
    s=0.9+0.1*p; c=cv2.resize(CARD,None,fx=s,fy=s); h,w=c.shape[:2]
    blit(fr,c,(W-w)//2,560+(CARD.shape[0]-h)//2+int(60*(1-p)),p)
    if t>1.2: blit(fr,STAMP,0,560+CARD.shape[0]+30,ease((t-1.2)/0.4))
    if t<0.15: fr=cv2.addWeighted(fr,0.6,np.full_like(fr,255),0.4,0)
    if t>DUR-0.6: fr=(fr*(1-(t-(DUR-0.6))/0.6)).astype(np.uint8)
    if only: Image.fromarray(fr).save(f'k_{t}.jpg')
    else: ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
