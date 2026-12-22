"""Acil şifalar sahnesi (~7 sn, liste ile reklam kartı arasına girer): atan kalp + nabız çizgisi + yükselen kalpler.
Metin ve ses (kullanıcı isteği, 22 Aralık 2026): "İkizce Hizmet Merkezi olarak tüm hastalarımıza acil şifalar diliyoruz."
Kullanım: python3 sifa.py CIKTI.mp4 [--kare t ...]"""
import asyncio, ssl, os, sys, subprocess, math, wave
import numpy as np, cv2, aiohttp, edge_tts
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.abspath(sys.argv[1]); D = os.path.dirname(OUT)
KARE = [float(x) for x in sys.argv[sys.argv.index('--kare')+1:]] if '--kare' in sys.argv else []
W, H, FPS, SR = 1080, 1920, 30, 44100
SAY = "İkizce Hizmet Merkezi olarak, tüm hastalarımıza acil şifalar diliyoruz."

async def gen(p):
    ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
    for _ in range(4):
        try:
            await edge_tts.Communicate(SAY, 'tr-TR-AhmetNeural', rate='+5%', connector=aiohttp.TCPConnector(ssl=ctx),
                                       proxy=os.environ.get('HTTPS_PROXY')).save(p)
            if os.path.getsize(p) > 1000: return
        except Exception as e: print('retry', e)
    raise RuntimeError('tts')
mp3 = f'{D}/sifa.mp3'; vw = f'{D}/sifa_v.wav'
asyncio.run(gen(mp3))
subprocess.run(['ffmpeg','-y','-v','error','-i',mp3,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar',str(SR),'-ac','2',vw], check=True)
w = wave.open(vw); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2)/32768
VST = 1.3; DUR = VST + len(v)/SR + 1.6
n = int(DUR*SR); tt = np.arange(n)/SR
# yumuşak pad + kalp atışı
mus = np.zeros(n)
for f in (261.63, 329.63, 392.0, 523.25):
    mus += (np.sin(2*np.pi*f*tt) + 0.25*np.sin(2*np.pi*2*f*tt))*0.05
mus *= np.clip(tt/1.0, 0, 1)*np.clip((DUR-tt)/1.2, 0, 1)
BEATS = [b for b in np.arange(0.4, DUR-0.8, 0.85)]
for b in BEATS:
    for off, a in ((0, 1.0), (0.18, 0.7)):
        i0 = int((b+off)*SR); L = int(0.25*SR); tb = np.arange(L)/SR
        if i0+L < n: mus[i0:i0+L] += np.sin(2*np.pi*(55+40*np.exp(-tb*30))*tb)*np.exp(-tb*14)*0.35*a
voice = np.zeros((n, 2), np.float32); i = int(VST*SR); voice[i:i+len(v)] = v[:n-i]
duck = np.where(np.convolve(np.abs(voice).max(1), np.ones(9000)/9000, 'same') > 0.01, 0.55, 1.0)
mix = np.tanh((np.stack([mus, np.roll(mus, 600)], 1)*duck[:, None] + voice*1.15)*1.05)
with wave.open(f'{D}/sifa_mix.wav', 'w') as o:
    o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(mix, -1, 1)*32767).astype(np.int16).tobytes())

ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
IXB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; IM = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
F = ImageFont.truetype
def textlay(txt, font, fill, h, stroke=0):
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W//2, h//2), txt, font=font, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=(0, 0, 0, 160))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)
def blit(fr, lay, x, y, al=1.0):
    if al <= 0: return
    h, w_ = lay.shape[:2]; y0, y1 = max(0, y), min(H, y+h); x0, x1 = max(0, x), min(W, x+w_)
    if y0 >= y1 or x0 >= x1: return
    L = lay[y0-y:y1-y, x0-x:x1-x]; a = (L[..., 3:4].astype(np.float32)/255)*al
    fr[y0:y1, x0:x1] = (fr[y0:y1, x0:x1]*(1-a) + L[..., :3]*a).astype(np.uint8)
def ease(x): x = min(1, max(0, x)); return 1-(1-x)**3

# arka plan: koyu lacivertten mora, bokeh
yy = np.linspace(0, 1, H)[:, None, None]
BG = ((1-yy)*np.array([60, 22, 18]) + yy*np.array([70, 20, 45])).repeat(W, 1).astype(np.float32)
rng = np.random.default_rng(7); bok = np.zeros((H, W, 3), np.float32)
for _ in range(40):
    c = (int(rng.integers(0, W)), int(rng.integers(0, H)))
    cv2.circle(bok, c, int(rng.integers(20, 70)), tuple(float(x) for x in rng.choice([[90, 60, 200], [180, 120, 90], [120, 80, 230]])), -1)
BG = np.clip(BG + cv2.GaussianBlur(bok, (0, 0), 25)*0.35, 0, 255).astype(np.uint8)

def heart_pts(cx, cy, s):
    t = np.linspace(0, 2*np.pi, 200)
    x = 16*np.sin(t)**3; y = -(13*np.cos(t) - 5*np.cos(2*t) - 2*np.cos(3*t) - np.cos(4*t))
    return np.stack([cx + x*s, cy + y*s], 1).astype(np.int32)
HCX, HCY = W//2, 560
def beat_scale(t):
    s = 0
    for b in BEATS:
        for off, a in ((0, 0.10), (0.18, 0.06)):
            d = t-(b+off)
            if 0 <= d < 0.35: s += a*math.exp(-d*12)
    return 1 + s

T1 = textlay("TÜM HASTALARIMIZA", F(IXB, 64), (235, 225, 255, 255), 110)
T2 = textlay("ACİL ŞİFALAR", F(ANTON, 170), (255, 255, 255, 255), 230, 2)
T3 = textlay("DİLİYORUZ", F(IXB, 78), (90, 215, 255, 255), 120)
T0 = textlay("İKİZCE HİZMET MERKEZİ OLARAK", F(IXB, 50), (255, 205, 90, 255), 90)
T5 = textlay("İkizce Hizmet Merkezi", F(IXB, 46), (255, 255, 255, 230), 80)
# yükselen kalpler
HP = [(rng.uniform(60, W-60), rng.uniform(0, DUR), rng.uniform(1.2, 3.0), rng.uniform(140, 260), rng.uniform(0, 6)) for _ in range(26)]

ff = None
if not KARE:
    ff = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-i', f'{D}/sifa_mix.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
        '-c:a','aac','-b:a','192k','-ar','44100','-shortest','-movflags','+faststart', OUT], stdin=subprocess.PIPE)
frames = [int(k*FPS) for k in KARE] if KARE else range(int(DUR*FPS))
for fi in frames:
    t = fi/FPS; fr = BG.copy()
    # küçük kalpler
    over = fr.copy()
    for x0, t0, sz, sp, ph in HP:
        age = (t - t0) % DUR; y = H + 60 - age*sp
        if y < -60: continue
        cv2.fillPoly(over, [heart_pts(int(x0 + 25*math.sin(age*1.5+ph)), int(y), sz)], (110, 80, 235), cv2.LINE_AA)
    fr = cv2.addWeighted(over, 0.35, fr, 0.65, 0)
    # büyük kalp: parıltı + gövde
    ap = ease(t/0.6); sc = beat_scale(t)*(0.6+0.4*ap)
    gl = np.zeros_like(fr); cv2.fillPoly(gl, [heart_pts(HCX, HCY, 15*sc)], (60, 40, 255), cv2.LINE_AA)
    gl = cv2.GaussianBlur(gl, (0, 0), 40); fr = cv2.addWeighted(fr, 1, gl, 0.9*ap*(sc-0.6), 0)
    hl = fr.copy()
    cv2.fillPoly(hl, [heart_pts(HCX, HCY, 13*sc)], (55, 40, 225), cv2.LINE_AA)
    cv2.ellipse(hl, (HCX-int(95*sc), HCY-int(95*sc)), (int(38*sc), int(22*sc)), -35, 0, 360, (140, 130, 255), -1, cv2.LINE_AA)
    fr = cv2.addWeighted(hl, ap, fr, 1-ap, 0)
    # beyaz artı (sağlık işareti) kalbin üstünde
    if ap > 0:
        a = int(34*sc); b = int(11*sc); c = (HCX, HCY+int(5*sc)); pl = fr.copy()
        cv2.rectangle(pl, (c[0]-b, c[1]-a), (c[0]+b, c[1]+a), (255, 255, 255), -1)
        cv2.rectangle(pl, (c[0]-a, c[1]-b), (c[0]+a, c[1]+b), (255, 255, 255), -1)
        fr = cv2.addWeighted(pl, ap, fr, 1-ap, 0)
    # nabız çizgisi soldan sağa çizilir
    ey = 880; xs = np.arange(0, W, 3); ys = np.full(len(xs), float(ey))
    for k, x in enumerate(xs):
        u = (x - W/2)/W
        if -0.06 < u < -0.02: ys[k] = ey - 18*math.sin((u+0.06)/0.04*math.pi)
        elif -0.015 < u < 0.0: ys[k] = ey + 220*(u+0.015)
        elif 0.0 <= u < 0.02: ys[k] = ey + 3.3 - 150*u*10 if u < 0.01 else ey - 13 + 2300*(u-0.01)
        elif 0.03 < u < 0.08: ys[k] = ey - 26*math.sin((u-0.03)/0.05*math.pi)
    head = int(len(xs)*min(1, max(0, (t-0.3)/1.6)))
    if head > 1:
        pts = np.stack([xs[:head], ys[:head]], 1).astype(np.int32)
        g2 = np.zeros_like(fr); cv2.polylines(g2, [pts], False, (120, 255, 140), 14, cv2.LINE_AA)
        fr = cv2.add(fr, (cv2.GaussianBlur(g2, (0, 0), 10)*0.6).astype(np.uint8))
        cv2.polylines(fr, [pts], False, (170, 255, 190), 5, cv2.LINE_AA)
        cv2.circle(fr, tuple(pts[-1]), 10, (230, 255, 235), -1, cv2.LINE_AA)
    # yazılar
    for lay, y, t0 in ((T0, 960, 1.0), (T1, 1050, 1.6), (T2, 1140, 2.3), (T3, 1380, 3.0)):
        p = ease((t-t0)/0.5); blit(fr, lay, 0, y+int(40*(1-p)), p)
    if t > 1.35:  # ACİL ŞİFALAR parıltısı
        sh = fr.copy(); x = int(-300 + ((t-1.6)%3.0)/1.0*1700)
        cv2.line(sh, (x, 1150), (x+120, 1360), (255, 255, 255), 60, cv2.LINE_AA)
        m = np.zeros((H, W), np.uint8); m[1140:1370] = (T2[:, :, 3] > 0).astype(np.uint8)*255
        sh = cv2.GaussianBlur(sh, (0, 0), 8); fr = np.where(m[..., None] > 0, cv2.addWeighted(fr, 0.65, sh, 0.35, 0), fr)
    cv2.line(fr, (0, H-110), (W, H-110), (60, 40, 230), 4)
    blit(fr, T5, 0, H-95, ease((t-0.5)/0.6))
    if t < 0.35: fr = (fr*(t/0.35)).astype(np.uint8)
    if t > DUR-0.5: fr = (fr*max(0, (DUR-t)/0.5)).astype(np.uint8)
    if KARE: cv2.imwrite(f'{D}/sifa_{t:.1f}.jpg', fr)
    else: ff.stdin.write(fr.tobytes())
if ff: ff.stdin.close(); ff.wait()
print('DUR', DUR)
