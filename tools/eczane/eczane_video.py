"""Nöbetçi eczane bülteni: Ahmet sesi listeyi okurken okunan eczane kartı öne çıkar."""
import asyncio, ssl, os, json, subprocess, math, sys, wave
import numpy as np, cv2, aiohttp, edge_tts
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 3: sys.exit('Kullanım: python3 eczane_video.py eczaneler.json CIKTI.mp4 [--kare t1 t2 ...]')
CFG = json.load(open(sys.argv[1])); OUTFILE = os.path.abspath(sys.argv[2])
KARE = [float(x) for x in sys.argv[sys.argv.index('--kare')+1:]] if '--kare' in sys.argv else []
D = os.path.join(os.path.dirname(OUTFILE), 'eczane_tmp'); os.makedirs(D, exist_ok=True)
W, H, FPS = 1080, 1920, 30
ECZ = [(e['ad'], e['bolge'].upper(), e['adres'], e['tel']) for e in CFG['eczaneler']]
SIRA = ['Birinci','İkinci','Üçüncü','Dördüncü','Beşinci','Altıncı','Yedinci','Sekizinci']
SEG = [("Duyuru. Bu gece Malatya'da açık olan nöbetçi eczaneler şunlardır.",
        "Duyuru: Bu gece Malatya'da açık olan nöbetçi eczaneler şunlardır.", -1)]
for i, e in enumerate(CFG['eczaneler']):
    SEG.append((f"{SIRA[i]}: {e['ad']}. {e['okunus']}.", f"{i+1}. {e['ad']}: {e['okunus']}.", i))
SEG.append((CFG.get('son_say', "Gitmeden önce arayıp teyit edin."), CFG.get('son_sub', "Gitmeden önce arayıp teyit edin."), len(ECZ)))
NE = len(ECZ)

# ---------------- ses ----------------
async def gen(text, path):
    ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
    for _ in range(4):
        try:
            await edge_tts.Communicate(text, 'tr-TR-AhmetNeural', rate='+12%', connector=aiohttp.TCPConnector(ssl=ctx),
                                       proxy=os.environ.get('HTTPS_PROXY')).save(path)
            if os.path.getsize(path) > 1000: return
        except Exception as e: print('retry', e)
    raise RuntimeError(text)
def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
async def tts():
    out = []
    for i, (say, sub, a) in enumerate(SEG):
        p = f'{D}/s{i}.mp3'
        await gen(say, p)
        q = p.replace('.mp3', '.wav')
        subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar','44100','-ac','2',q], check=True)
        out.append((q, dur(q)))
    return out
VO = asyncio.run(tts())

B = 60/140; GAP = 0.35
t = 1.6; PL = []
for (q, d), (say, sub, a) in zip(VO, SEG):
    PL.append((t, d, q, sub, a)); t += d + GAP
DUR = t + 0.8
hit_beats = []
SR = 44100
def calm(dur):
    n=int(dur*SR); tt=np.arange(n)/SR; out=np.zeros(n)
    chords=[(220.0,261.63,329.63),(174.61,220.0,261.63),(196.0,246.94,293.66),(164.81,207.65,246.94)]
    L=4.0
    for ci in range(int(dur/L)+1):
        i0=int(ci*L*SR); i1=min(n,int((ci+1)*L*SR)+int(1.5*SR))
        if i0>=n: break
        tl=np.arange(i1-i0)/SR; env=np.minimum(1,tl/1.2)*np.exp(-np.maximum(0,tl-L)*3)
        for f in chords[ci%4]:
            out[i0:i1]+=(np.sin(2*np.pi*f*tl)+0.3*np.sin(2*np.pi*f*2*tl+0.5))*env*0.08
        for j,f in enumerate(chords[ci%4]+(chords[ci%4][0]*2,)):
            k0=i0+int(j*0.5*SR); Lb=int(1.6*SR)
            if k0+Lb>n: continue
            tb=np.arange(Lb)/SR; out[k0:k0+Lb]+=np.sin(2*np.pi*f*2*tb)*np.exp(-tb*3.5)*0.06
    out*=np.clip(tt/1.5,0,1)*np.clip((dur-tt)/1.5,0,1)
    # neon cızırtısı (tabela yanarken)
    for t0,l in ((0.25,0.12),(0.55,0.08),(0.8,0.35)):
        i0=int(t0*SR); Lb=int(l*SR); tb=np.arange(Lb)/SR
        out[i0:i0+Lb]+=np.sign(np.sin(2*np.pi*100*tb))*0.04*np.exp(-tb*4)
    return np.stack([out,np.roll(out,int(0.015*SR))],1).astype(np.float32)
mus=calm(DUR)

def rd(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
    return a.reshape(-1, w.getnchannels())
n = len(mus); voice = np.zeros((n, 2), np.float32)
for st, d, q, sub, a in PL:
    v = rd(q); i = int(st*SR); L = max(0, min(len(v), n-i)); voice[i:i+L] += v[:L]
env = np.abs(voice).max(1); k = int(0.25*SR)
env = np.convolve(env, np.ones(k)/k, 'same'); duck = np.where(env > 0.01, 0.55, 1.0)
duck = np.convolve(duck, np.ones(k)/k, 'same')
mix = np.tanh((mus*duck[:, None] + voice*1.15)*1.05)
with wave.open(f'{D}/mix.wav', 'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes())
VENV = np.abs(voice).max(1)  # ses dalgası animasyonu için

# ---------------- görüntü ----------------
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
IB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'; IXB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
IM = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
def F(p, s): return ImageFont.truetype(p, s)
RED = (225,28,40); YEL = (255,206,0); WHITE = (255,255,255); NAVY = (10,20,48)
def layer(w, h): return Image.new('RGBA', (w, h), (0,0,0,0))
def to_np(im): return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)

# gece arka planı + bokeh + şehir silueti
yy_ = np.linspace(0,1,H)[:,None]
top = np.array([30,12,8]); bot = np.array([70,30,18])   # BGR koyu lacivert
BGf = (top*(1-yy_)+bot*yy_)[:,None,:].repeat(W,1).astype(np.float32)[:,:,0,:] if False else np.repeat(((top*(1-yy_)+bot*yy_))[:,None,:],W,1)
BG = BGf.astype(np.uint8)
rng = np.random.default_rng(5)
bok = np.zeros((H//4, W//4, 3), np.uint8)
for _ in range(28):
    x, y = rng.integers(0, W//4), rng.integers(0, H//4); r = int(rng.integers(4, 14))
    col = [(60,60,200),(60,140,230),(200,160,90)][rng.integers(0,3)]
    cv2.circle(bok, (int(x), int(y)), r, col, -1, cv2.LINE_AA)
bok = cv2.GaussianBlur(bok, (0,0), 5); bok = cv2.resize(bok, (W, H))
BG = cv2.addWeighted(BG, 1, bok, 0.18, 0)
sil = Image.new('RGBA', (W,H), (0,0,0,0)); sd = ImageDraw.Draw(sil); r2 = np.random.default_rng(9)
for x in range(0, W, 95):
    h = int(r2.integers(120, 260)); sd.rectangle([x, H-h, x+88, H], fill=(6,9,20,255))
    for rr in range(4):
        for cc in range(3):
            if r2.random() < 0.35: wx = x+12+cc*26; wy = H-h+20+rr*40; sd.rectangle([wx,wy,wx+13,wy+18], fill=(255,205,110,200))
BG = cv2.cvtColor(np.array(Image.alpha_composite(Image.fromarray(cv2.cvtColor(BG, cv2.COLOR_BGR2RGB)).convert('RGBA'), sil).convert('RGB')), cv2.COLOR_RGB2BGR)
hd = Image.fromarray(cv2.cvtColor(BG, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(hd)
d.rounded_rectangle([60,60,150,150], 20, fill=RED); d.text((105,105), 'İH', font=F(ANTON,54), fill=WHITE, anchor='mm')
d.text((172,70), 'İKİZCE HİZMET MERKEZİ', font=F(IXB,38), fill=WHITE)
d.text((174,116), '@ikizce_hizmet_merkezi', font=F(IM,28), fill=(170,190,230))
BG = cv2.cvtColor(np.array(hd), cv2.COLOR_RGB2BGR)

# Neon E tabelası
ES = 230; ECX, ECY = 540, 390
def esign(on):
    im = layer(ES+120, ES+120); dd = ImageDraw.Draw(im); o = 60
    if on:
        dd.rounded_rectangle([o,o,o+ES,o+ES], 40, fill=RED, outline=(255,120,120), width=6)
        dd.text((o+ES/2, o+ES/2+4), 'E', font=F(ANTON,190), fill=WHITE, anchor='mm')
    else:
        dd.rounded_rectangle([o,o,o+ES,o+ES], 40, fill=(70,18,24), outline=(110,40,45), width=6)
        dd.text((o+ES/2, o+ES/2+4), 'E', font=F(ANTON,190), fill=(120,90,95), anchor='mm')
    return to_np(im)
E_ON, E_OFF = esign(True), esign(False)
glow = np.zeros((H, W, 3), np.uint8); cv2.rectangle(glow, (ECX-ES//2-10, ECY-ES//2-10), (ECX+ES//2+10, ECY+ES//2+10), (40,30,235), -1)
glow = cv2.resize(cv2.GaussianBlur(cv2.resize(glow, (W//4, H//4)), (0,0), 18), (W, H))
def e_level(t):
    # açılış titremesi, sonra ritmik yanıp sönme (1.6 sn'de bir kısa sönüş)
    if t < 1.0: return 1.0 if (0.25 < t < 0.37) or (0.55 < t < 0.63) or t > 0.8 else 0.0
    ph = (t-1.0) % 1.6
    if ph < 0.12 or 0.2 < ph < 0.26: return 0.0
    return 1.0

def ctext(txt, font, fill, h):
    im = layer(W, h); ImageDraw.Draw(im).text((W/2, h/2), txt, font=font, fill=fill, anchor='mm'); return to_np(im)
chip = layer(W, 54); cd = ImageDraw.Draw(chip); cw = cd.textlength('DUYURU', font=F(IXB,30))+56
cd.rounded_rectangle([W/2-cw/2, 2, W/2+cw/2, 52], 26, outline=YEL, width=3); cd.text((W/2, 27), 'DUYURU', font=F(IXB,30), fill=YEL, anchor='mm')
CHIP = to_np(chip)
TITLE = ctext('BU GECE NÖBETÇİ ECZANELER', F(ANTON, 76), WHITE, 100)
DATE = ctext(CFG['tarih_ekran']+'  •  MALATYA', F(IB, 32), (190,205,235), 48)

CH = 160
SC = min(1.0, 830/(NE*(CH+6)))
def card(i, e, state):
    ad, bolge, adres, tel = e
    im = layer(W, CH); dd = ImageDraw.Draw(im)
    if state == 'act':
        dd.rounded_rectangle([50,0,W-50,CH-10], 22, fill=(255,255,255,250))
    else:
        dd.rounded_rectangle([50,0,W-50,CH-10], 22, fill=(20,30,60,225), outline=(90,110,160,140), width=2)
    tc = RED if state == 'act' else WHITE; pc = NAVY if state == 'act' else YEL; ac = (70,80,110) if state == 'act' else (180,195,225)
    cx, cy = 128, (CH-10)//2
    if state == 'done':
        dd.ellipse([cx-38,cy-38,cx+38,cy+38], fill=(40,160,90)); dd.line([(cx-15,cy+1),(cx-4,cy+12),(cx+16,cy-12)], fill=WHITE, width=8)
    else:
        dd.rounded_rectangle([cx-38,cy-38,cx+38,cy+38], 14, fill=RED); dd.text((cx, cy+2), 'E', font=F(ANTON,54), fill=WHITE, anchor='mm')
    dd.text((190,20), ad, font=F(IXB,40), fill=tc)
    nw = dd.textlength(ad, font=F(IXB,40)); tf = F(IB,20); tw = dd.textlength(bolge, font=tf)
    dd.rounded_rectangle([202+nw,29,202+nw+tw+20,59], 8, fill=(255,206,0) if state=='act' else (255,206,0,60)); dd.text((212+nw,44), bolge, font=tf, fill=NAVY if state=='act' else YEL, anchor='lm')
    dd.text((W-80,44), tel, font=F(IXB,34), fill=pc, anchor='rm')
    f = F(IM,26); a2 = adres
    while dd.textlength(a2, font=f) > W-275: a2 = a2[:-2]
    dd.text((190,94), a2, font=f, fill=ac)
    return to_np(im)
CARDS = {s: [cv2.resize(card(i, e, s), None, fx=SC, fy=SC) if SC < 1 else card(i, e, s) for i, e in enumerate(ECZ)] for s in ('norm', 'act', 'done')}
CX0 = int(W*(1-SC)/2)
CY0 = 815
def card_y(i): return CY0 + int(i*(CH+6)*SC)

def sublayer(txt):
    f = F(IB, 34); tmp = ImageDraw.Draw(layer(1,1)); words = txt.split(); lines = []; cur = ''
    for wd in words:
        c = (cur+' '+wd).strip()
        if tmp.textlength(c, font=f) <= W-200: cur = c
        else: lines.append(cur); cur = wd
    lines.append(cur); lh = 46; h = lh*len(lines)+26
    im = layer(W, h); dd = ImageDraw.Draw(im); wmax = max(tmp.textlength(l, font=f) for l in lines)
    dd.rounded_rectangle([W/2-wmax/2-28, 0, W/2+wmax/2+28, h], 16, fill=(0,0,0,190))
    for j, l in enumerate(lines): dd.text((W/2, 13+j*lh+lh/2), l, font=f, fill=WHITE, anchor='mm')
    return to_np(im)
SUBS = [sublayer(p[3]) for p in PL]
WARN = ctext(CFG.get('uyari','GİTMEDEN ÖNCE ARAYIP TEYİT EDİN'), F(IXB,32), YEL, 50)
foot = layer(W, 70); fd = ImageDraw.Draw(foot); fd.rectangle([0,0,W,70], fill=(5,8,20,230)); fd.rectangle([0,0,W,4], fill=RED)
fd.text((W/2, 37), 'Kaydedin, ihtiyacı olana gönderin  •  @ikizce_hizmet_merkezi', font=F(IB,28), fill=(210,220,240), anchor='mm')
FOOT = to_np(foot)

def blit(fr, lay, x, y, alpha=1.0):
    h, w = lay.shape[:2]; x0, y0 = max(0,x), max(0,y); x1, y1 = min(W,x+w), min(H,y+h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return
    l = lay[y0-y:y1-y, x0-x:x1-x]; a = (l[:,:,3:4].astype(np.float32)/255)*alpha
    roi = fr[y0:y1, x0:x1].astype(np.float32); fr[y0:y1, x0:x1] = (roi*(1-a)+l[:,:,:3]*a).astype(np.uint8)
def ease(x): x = min(1, max(0, x)); return 1-(1-x)**3

T_CARD = [PL[0][0] + 1.2 + i*0.3 for i in range(NE)]
def active(t):
    for st, d, q, sub, a in PL:
        if st - 0.15 <= t < st + d + GAP - 0.15: return a, st
    return None, None

ff = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-i', f'{D}/mix.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart', f'{D}/govde.mp4'], stdin=subprocess.PIPE)
only = KARE
frames = [int(s*FPS) for s in only] if only else range(int(DUR*FPS))
for fi in frames:
    t = fi/FPS; fr = BG.copy()
    lv = e_level(t); breathe = 0.75+0.25*math.sin(t*3)
    if lv > 0: fr = cv2.addWeighted(fr, 1, glow, 0.85*breathe, 0)
    Ei = E_ON if lv > 0 else E_OFF
    sc = 1 + 0.03*math.sin(t*3) if lv > 0 else 1
    Es = cv2.resize(Ei, None, fx=sc, fy=sc) if sc != 1 else Ei
    blit(fr, Es, ECX-Es.shape[1]//2, ECY-Es.shape[0]//2, ease(t/0.3))
    blit(fr, CHIP, 0, 560, ease((t-0.9)/0.4))
    blit(fr, TITLE, 0, 622+int(30*(1-ease((t-1.1)/0.4))), ease((t-1.1)/0.4))
    blit(fr, DATE, 0, 732, ease((t-1.4)/0.4))
    act, ast = active(t)
    read = {a for st, d, q, s_, a in PL if 0 <= a < NE and t >= st+d+GAP-0.15}
    for i in range(NE):
        if t < T_CARD[i]: continue
        p = ease((t-T_CARD[i])/0.4); yy = card_y(i)+int(60*(1-p))
        st_ = 'act' if act == i else ('done' if i in read else 'norm')
        al = p*(0.45 if (act is not None and 0 <= act < NE and act != i) else 1.0)
        C = CARDS[st_][i]
        if act == i:
            g = ease((t-ast+0.15)/0.3); s2 = 1+0.04*g
            Cs = cv2.resize(C, None, fx=s2, fy=s2, interpolation=cv2.INTER_LINEAR)
            ox = CX0-(Cs.shape[1]-C.shape[1])//2; oy = yy-(Cs.shape[0]-C.shape[0])//2
            pul = 0.5+0.5*math.sin(t*6); gl = fr.copy()
            cv2.rectangle(gl, (ox+44, oy-6), (ox+Cs.shape[1]-44, oy+Cs.shape[0]-4), (60,40,235), 7, cv2.LINE_AA)
            cv2.addWeighted(gl, 0.45+0.45*pul, fr, 0.55-0.45*pul, 0, fr)
            blit(fr, Cs, ox, oy, al)
            # aktif kartın E'si yanıp söner
            cx, cy = ox+int(128*s2*SC), oy+int((CH-10)//2*s2*SC)
            if (t*2.5) % 1 < 0.5:
                cv2.rectangle(fr, (cx-40, cy-40), (cx+40, cy+40), (40,30,235), 4, cv2.LINE_AA)
        else:
            blit(fr, C, CX0, yy, al)
    if act == NE:
        st6 = [p for p in PL if p[4] == NE][0][0]; p = ease((t-st6)/0.4)
        blit(fr, WARN, 0, card_y(NE)+4+int(20*(1-p)), p)
    for j, (st, d, q, sub, a) in enumerate(PL):
        if st-0.1 <= t < st+d+0.25:
            blit(fr, SUBS[j], 0, 1840-SUBS[j].shape[0]-14, ease((t-st+0.1)/0.2))
    blit(fr, FOOT, 0, H-70)
    if t > DUR-0.8: fr = (fr*(1-min(1,(t-(DUR-0.8))/0.8))).astype(np.uint8)
    if only: cv2.imwrite(f'{D}/still_{t:.1f}.jpg', fr)
    else: ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
print('DUR', DUR, [(round(p[0],1), round(p[1],1)) for p in PL])

# Sıra (kullanıcı isteği, 22 Aralık 2026): GİRİŞ (yanıp sönen büyük E + tarih, gün adı yok) -> doğrudan LİSTE
# (gövdenin ilk 1.4 sn'lik tabela açılışı kesilir) -> ACİL ŞİFALAR sahnesi -> işaretli REKLAM KARTI.
import datetime, zoneinfo
YIL = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Istanbul')).year
TARIH_GIRIS = CFG.get('tarih_giris') or ' '.join(CFG['tarih_ekran'].split()[:2] + [str(YIL)])
if KARE:
    subprocess.run(['python3', os.path.join(HERE, 'giris.py'), f'{D}/giris.mp4', TARIH_GIRIS, '--kare', '2.5'], check=True)
    subprocess.run(['python3', os.path.join(HERE, 'sifa.py'), f'{D}/sifa.mp4', '--kare', '5.0'], check=True)
    for f in ('giris_2.50.jpg', 'sifa_5.0.jpg'): os.replace(f'{D}/{f}', f'{D}/still_{f}')
else:
    subprocess.run(['python3', os.path.join(HERE, 'giris.py'), f'{D}/giris.mp4', TARIH_GIRIS], check=True)
    subprocess.run(['python3', os.path.join(HERE, 'sifa.py'), f'{D}/sifa.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.4', '-i', f'{D}/govde.mp4', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-af', 'afade=t=in:d=0.3', f'{D}/govde_kes.mp4'], check=True)
    kart = f'{D}/kart.mp4'
    subprocess.run(['python3', os.path.join(HERE, 'kart_isaret.py'), kart], check=True)
    sys.path.insert(0, os.path.dirname(HERE)); import kapanis_ekle as k
    k.KAPANIS = f'{D}/govde_kes.mp4'; k.ekle(f'{D}/giris.mp4', f'{D}/p1.mp4')
    k.KAPANIS = f'{D}/sifa.mp4'; k.ekle(f'{D}/p1.mp4', f'{D}/p2.mp4')
    k.KAPANIS = kart; k.ekle(f'{D}/p2.mp4', OUTFILE); print('video:', OUTFILE)
