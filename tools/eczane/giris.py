"""Giriş (~3.4 sn): büyük E tabelası yanıp söner + "NÖBETÇİ ECZANE" + bugünün tarihi + MALATYA.
Gün adı YOK (kullanıcı isteği, 22 Aralık 2026: "milletin kafası karışır").
Kullanım: python3 giris.py CIKTI.mp4 "22 ARALIK 2026" [--kare t ...]"""
import os, sys, subprocess, math, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.abspath(sys.argv[1]); D = os.path.dirname(OUT); TARIH = sys.argv[2]
KARE = [float(x) for x in sys.argv[sys.argv.index('--kare')+1:]] if '--kare' in sys.argv else []
W, H, FPS, SR = 1080, 1920, 30, 44100
DUR = 3.4
# tabela açık/kapalı deseni (neon çakması), 1.5 sn'den sonra sabit yanıp söner
FLK = [(0.15, 0.25), (0.35, 0.42), (0.55, 0.95), (1.05, 1.12), (1.2, 1.9), (2.05, 2.7), (2.85, 3.4)]
def on(t): return any(a <= t < b for a, b in FLK)

# ses: her yanışta neon cızırtısı + "tık", alttan hafif uğultu
n = int(DUR*SR); tt = np.arange(n)/SR; a = np.zeros(n)
a += np.sin(2*np.pi*55*tt)*0.03*np.clip(tt/0.3, 0, 1)
for s, e in FLK:
    i0 = int(s*SR); L = int(min(e-s, 0.3)*SR); tb = np.arange(L)/SR
    a[i0:i0+L] += np.sign(np.sin(2*np.pi*120*tb))*0.06*np.exp(-tb*8)
    Lc = int(0.03*SR); a[i0:i0+Lc] += np.random.default_rng(int(s*100)).normal(0, 0.25, Lc)*np.exp(-np.arange(Lc)/SR*120)
a *= np.clip((DUR-tt)/0.3, 0, 1)
st = np.tanh(np.stack([a, a], 1)*1.2)
with wave.open(f'{D}/giris.wav', 'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())

ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
IXB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F = ImageFont.truetype
def lay(txt, font, fill, h, box=None):
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if box:
        bb = d.textbbox((W//2, h//2), txt, font=font, anchor='mm'); p = 22
        d.rounded_rectangle((bb[0]-p, bb[1]-p+4, bb[2]+p, bb[3]+p-2), radius=(bb[3]-bb[1])//2+p, outline=box, width=4)
    d.text((W//2, h//2), txt, font=font, fill=fill, anchor='mm')
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)
def blit(fr, L, x, y, al=1.0):
    if al <= 0: return
    h, w_ = L.shape[:2]; y0, y1 = max(0, y), min(H, y+h); x0, x1 = max(0, x), min(W, x+w_)
    if y0 >= y1 or x0 >= x1: return
    S = L[y0-y:y1-y, x0-x:x1-x]; al_ = (S[..., 3:4].astype(np.float32)/255)*al
    fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1]*(1-al_) + S[..., :3]*al_).astype(np.uint8)
def ease(x): x = min(1, max(0, x)); return 1-(1-x)**3

yy = np.linspace(0, 1, H)[:, None, None]
BG = ((1-yy)*np.array([40, 18, 14]) + yy*np.array([55, 22, 20])).repeat(W, 1).astype(np.uint8)
def esign(lit, size=620):
    im = Image.new('RGBA', (size+80, size+80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 40
    if lit:
        d.rounded_rectangle((o, o, o+size, o+size), radius=size//6, fill=(228, 30, 40, 255), outline=(255, 120, 120, 255), width=14)
        d.text((o+size//2, o+size//2+10), 'E', font=F(ANTON, int(size*0.78)), fill=(255, 255, 255, 255), anchor='mm')
    else:
        d.rounded_rectangle((o, o, o+size, o+size), radius=size//6, fill=(70, 20, 28, 255), outline=(110, 40, 48, 255), width=14)
        d.text((o+size//2, o+size//2+10), 'E', font=F(ANTON, int(size*0.78)), fill=(120, 70, 75, 255), anchor='mm')
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)
E_ON, E_OFF = esign(True), esign(False)
ECX, ECY = W//2, 640
glow = np.zeros((H, W, 3), np.uint8)
cv2.rectangle(glow, (ECX-330, ECY-330), (ECX+330, ECY+330), (40, 30, 255), -1)
glow = cv2.GaussianBlur(glow, (0, 0), 90)
CHIP = lay("NÖBETÇİ ECZANE", F(IXB, 56), (255, 214, 70, 255), 120, box=(255, 214, 70, 255))
T1 = lay(TARIH, F(ANTON, 168), (255, 255, 255, 255), 230)
T3 = lay("MALATYA", F(IXB, 54), (200, 210, 235, 255), 90)

ff = None
if not KARE:
    ff = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-i', f'{D}/giris.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
        '-c:a','aac','-b:a','192k','-ar','44100','-shortest','-movflags','+faststart', OUT], stdin=subprocess.PIPE)
frames = [int(k*FPS) for k in KARE] if KARE else range(int(DUR*FPS))
for fi in frames:
    t = fi/FPS; fr = BG.copy(); lit = on(t)
    if lit: fr = cv2.addWeighted(fr, 1, glow, 0.9, 0)
    sc = 1 + (0.04*math.sin(t*8) if lit else 0)
    E = E_ON if lit else E_OFF
    Es = cv2.resize(E, None, fx=sc, fy=sc) if sc != 1 else E
    blit(fr, Es, ECX-Es.shape[1]//2, ECY-Es.shape[0]//2, ease(t/0.15))
    blit(fr, CHIP, 0, 1040, ease((t-0.5)/0.35))
    p = ease((t-0.8)/0.4); blit(fr, T1, 0, 1170+int(50*(1-p)), p)
    blit(fr, T3, 0, 1420, ease((t-1.2)/0.4))
    if t > DUR-0.25: fr = (fr*max(0, (DUR-t)/0.25)).astype(np.uint8)
    if KARE: cv2.imwrite(f'{D}/giris_{t:.2f}.jpg', fr)
    else: ff.stdin.write(fr.tobytes())
if ff: ff.stdin.close(); ff.wait()
print('DUR', DUR)
