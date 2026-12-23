"""Nöbetçi eczane — ŞABLON görünümü (kullanıcı isteği, 23 Aralık 2026).

--sesli: jenerik müziği + Ahmet sunucu sesi (kullanıcı isteği, 23 Aralık 2026 akşamı). Sunucu kartları sırayla
okur, okunan kart vurgulanır; kapanışta "Sayfamızı takip edip beğenmeyi unutmayın" seslendirilir. Şifa/reklam kartı yine YOK.

Beyaz zeminde kırmızı numaralı eczane kartları (2 sütun), üstte büyük E + "NÖBETÇİ ECZANELER" başlığı ve
"BU GECE NÖBETTE" rozeti, altta kırmızı uyarı bandı. Seslendirme, jenerik/fon müziği, şifa sahnesi ve reklam
kartı YOK. Sonda animasyonlu "Sayfamızı takip edip beğenmeyi unutmayın!" kartı.

Kullanım: python3 eczane_sablon.py eczaneler.json CIKTI.mp4 [--kare t1 t2 ...]
JSON: ornek.json ile aynı; her eczanede isteğe bağlı "adres1" (mahalle/cadde) ve "tarif" (yer tarifi).
Yoksa "adres" alanı " · " işaretinden bölünür.
"""
import os, sys, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
if len(sys.argv) < 3: sys.exit(__doc__)
CFG = json.load(open(sys.argv[1])); OUT = os.path.abspath(sys.argv[2])
KARE = [float(x) for x in sys.argv[sys.argv.index('--kare')+1:]] if '--kare' in sys.argv else []
SESLI = '--sesli' in sys.argv
D = os.path.join(os.path.dirname(OUT), 'eczane_tmp'); os.makedirs(D, exist_ok=True)
W, H, FPS = 1080, 1920, 30

ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
IXB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; IB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
ISB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; IM = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
RED = (214, 28, 38); DRED = (160, 14, 24); INK = (24, 26, 34); GRAY = (92, 96, 108); LIGHT = (243, 244, 247)
WHITE = (255, 255, 255); YEL = (255, 200, 0); NAVY = (12, 22, 52)

def TU(x): return x.replace('i', 'İ').replace('ı', 'I').upper()
def layer(w, h): return Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))
def np_(im): return np.array(im, dtype=np.uint8)  # RGBA
def ease(x): x = min(1, max(0, x)); return 1-(1-x)**3
def back(x):
    x = min(1, max(0, x)); c = 1.70158; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def blit(fr, lay, cx, cy, alpha=1.0, scale=1.0):
    """lay RGBA numpy, merkezi (cx, cy)."""
    if alpha <= 0.003 or scale <= 0.01: return
    if abs(scale-1) > 1e-3: lay = cv2.resize(lay, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = lay.shape[:2]; x, y = int(round(cx-w/2)), int(round(cy-h/2))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x+w), min(H, y+h)
    if x1 <= x0 or y1 <= y0: return
    l = lay[y0-y:y1-y, x0-x:x1-x]; a = l[:, :, 3:4].astype(np.float32)/255*alpha
    roi = fr[y0:y1, x0:x1].astype(np.float32); fr[y0:y1, x0:x1] = (roi*(1-a)+l[:, :, :3]*a).astype(np.uint8)

def wrap(d, txt, font, maxw, maxl=2):
    words = txt.split(); lines = []; cur = ''
    for w_ in words:
        c = (cur+' '+w_).strip()
        if d.textlength(c, font=font) <= maxw: cur = c
        else:
            if cur: lines.append(cur)
            cur = w_
    if cur: lines.append(cur)
    if len(lines) > maxl:
        lines = lines[:maxl]; s = lines[-1]
        while d.textlength(s+'…', font=font) > maxw: s = s[:-1]
        lines[-1] = s.rstrip(' ,·')+'…'
    return lines

def pin(d, x, y, s, col):
    r = s*0.42; d.ellipse([x-r, y-r, x+r, y+r], fill=col)
    d.polygon([(x-r*0.82, y+r*0.45), (x+r*0.82, y+r*0.45), (x, y+s*0.78)], fill=col)
    d.ellipse([x-r*0.42, y-r*0.42, x+r*0.42, y+r*0.42], fill=WHITE)
def phone_icon(d, x, y, s, col):
    d.ellipse([x-s/2, y-s/2, x+s/2, y+s/2], fill=col)
    d.text((x, y+1), '☎', font=F('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(s*0.6)), fill=WHITE, anchor='mm')

# ---------------- veri ----------------
ECZ = []
for e in CFG['eczaneler'][:8]:
    a1, tr = e.get('adres1'), e.get('tarif')
    if not a1:
        parts = [p.strip() for p in e['adres'].split('·')]
        a1 = parts[0]; tr = tr or ', '.join(parts[1:])
    ECZ.append(dict(ad=e['ad'], bolge=e['bolge'], a1=a1, tr=tr or '', tel=e['tel']))
NE = len(ECZ); HEPSI24 = 'HEPSİ 24' in CFG.get('uyari', '').upper()

# ---------------- statik katmanlar ----------------
# zemin: açık gri + üst/alt hafif kırmızı çapraz şerit
bg = Image.new('RGB', (W, H), LIGHT); bd = ImageDraw.Draw(bg)
for i in range(-4, 30):
    x = i*70; bd.polygon([(x, 0), (x+26, 0), (x-200+26, 200), (x-200, 200)], fill=(236, 237, 241))
BG = np.array(bg)

# E kutusu
def e_box(on=True):
    im = layer(250, 250); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 240, 240], 28, fill=RED if on else (120, 40, 46), outline=(255, 255, 255), width=6)
    d.text((125, 130), 'E', font=F(ANTON, 180), fill=WHITE if on else (200, 160, 165), anchor='mm')
    return np_(im)
E_ON, E_OFF = e_box(True), e_box(False)
def ttl(txt, size, col):
    f = F(ANTON, size); tmp = ImageDraw.Draw(layer(1, 1)); bb = tmp.textbbox((0, 0), txt, font=f)
    im = layer(bb[2]-bb[0]+10, bb[3]-bb[1]+10); ImageDraw.Draw(im).text((5-bb[0], 5-bb[1]), txt, font=f, fill=col)
    return np_(im)
T1 = ttl('NÖBETÇİ', 112, INK); T2 = ttl('ECZANELER', 112, RED)
def badge():
    im = layer(230, 230); d = ImageDraw.Draw(im)
    d.ellipse([8, 8, 222, 222], fill=RED, outline=WHITE, width=6)
    d.text((115, 72), 'BU GECE', font=F(IXB, 30), fill=WHITE, anchor='mm')
    d.text((115, 118), 'NÖBETTE', font=F(ANTON, 50), fill=WHITE, anchor='mm')
    d.rounded_rectangle([52, 150, 178, 186], 18, fill=WHITE)
    d.text((115, 168), '24 SAAT' if HEPSI24 else 'BU GECE', font=F(IXB, 22), fill=RED, anchor='mm')
    return np_(im.rotate(-8, resample=Image.BICUBIC))
BADGE = badge()
def sub_line():
    im = layer(W, 70); d = ImageDraw.Draw(im)
    txt = CFG['tarih_ekran'] + '  •  MALATYA'
    f = F(IXB, 34); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([W/2-tw/2-34, 6, W/2+tw/2+34, 64], 29, fill=INK)
    d.text((W/2, 35), txt, font=f, fill=WHITE, anchor='mm')
    return np_(im)
SUB = sub_line()

# kartlar
COLS = 2 if NE > 1 else 1
ROWS = math.ceil(NE/COLS)
GX0, GX1, GY0, GY1 = 34, W-34, 505, 1500
GAP = 22
CW = (GX1-GX0-GAP*(COLS-1))/COLS
CH = min(330, (GY1-GY0-GAP*(ROWS-1))/ROWS)
SC = CH/330  # içerik ölçeği
def card(i, e, hl=False):
    cw, ch = int(CW), int(CH); pad = 14
    im = layer(cw+2*pad, ch+2*pad); d = ImageDraw.Draw(im); o = pad
    # gölge
    sh = layer(cw+2*pad, ch+2*pad); ImageDraw.Draw(sh).rounded_rectangle([o+2, o+8, o+cw-2, o+ch+4], 20, fill=(0, 0, 0, 60))
    sh = Image.fromarray(cv2.GaussianBlur(np.array(sh), (0, 0), 7)); im = Image.alpha_composite(im, sh); d = ImageDraw.Draw(im)
    d.rounded_rectangle([o, o, o+cw, o+ch], 20, fill=WHITE, outline=RED if hl else (220, 222, 228), width=5 if hl else 2)
    s = SC
    nb = int(84*s); d.rounded_rectangle([o, o, o+nb, o+nb], 18, fill=RED)
    d.rectangle([o+nb-18, o, o+nb, o+18], fill=RED); d.rectangle([o, o+nb-18, o+18, o+nb], fill=RED)
    d.text((o+nb/2, o+nb/2+2), str(i+1), font=F(ANTON, int(60*s)), fill=WHITE, anchor='mm')
    x = o+nb+16; maxw = o+cw-x-16
    fs = int(36*s); f = F(IXB, fs); ad = TU(e['ad'])
    while d.textlength(ad, font=f) > maxw and fs > 22: fs -= 1; f = F(IXB, fs)
    d.text((x, o+int(18*s)), ad, font=f, fill=RED)
    # bölge etiketi + 24 saat
    tf = F(IB, int(20*s)); y = o+int(60*s); xx = x
    for lab, bgc, fg in ((TU(e['bolge']), INK, WHITE),) + ((('24 SAAT AÇIK', (230, 246, 236), (20, 120, 60)),) if HEPSI24 else ()):
        tw = d.textlength(lab, font=tf); d.rounded_rectangle([xx, y, xx+tw+20, y+int(30*s)], 8, fill=bgc)
        d.text((xx+10, y+int(15*s)), lab, font=tf, fill=fg, anchor='lm'); xx += tw+30
    # adres
    yb = o+nb+int(18*s); fa = F(ISB, int(30*s))
    for ln in wrap(d, e['a1'], fa, cw-40, 2):
        d.text((o+22, yb), ln, font=fa, fill=INK); yb += int(38*s)
    # tarif
    yb += int(8*s); ft = F(IM, int(27*s))
    if e['tr']:
        pin(d, o+34, yb+int(13*s), int(30*s), RED)
        for ln in wrap(d, e['tr'], ft, cw-80, 2):
            d.text((o+60, yb), ln, font=ft, fill=GRAY); yb += int(35*s)
    # telefon
    yl = o+ch-int(78*s); d.line([o+20, yl, o+cw-20, yl], fill=(228, 229, 234), width=2)
    py = o+ch-int(38*s); phone_icon(d, o+50, py, int(52*s), RED)
    d.text((o+88, py+2), e['tel'], font=F(IXB, int(40*s)), fill=INK, anchor='lm')
    return np_(im)
CARDS = [card(i, e) for i, e in enumerate(ECZ)]
CARDS_HL = [card(i, e, True) for i, e in enumerate(ECZ)]
def card_center(i):
    r, c = divmod(i, COLS)
    n_in_row = min(COLS, NE-r*COLS)
    rowx0 = GX0 + (GX1-GX0 - (n_in_row*CW + (n_in_row-1)*GAP))/2
    return rowx0 + c*(CW+GAP) + CW/2, GY0 + r*(CH+GAP) + CH/2

# alt bant
def band():
    bh = 150; im = layer(W, bh); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, bh], fill=RED); d.polygon([(640, 0), (W, 0), (W, bh), (590, bh)], fill=DRED)
    d.ellipse([34, 33, 118, 117], fill=WHITE); d.text((76, 77), '!', font=F(ANTON, 64), fill=RED, anchor='mm')
    d.text((138, 44), 'GİTMEDEN ÖNCE', font=F(IXB, 32), fill=WHITE)
    d.text((138, 84), 'TELEFONLA ARAYIN', font=F(IXB, 32), fill=YEL)
    lg = Image.open(os.path.join(ROOT, 'logo.png')).convert('RGBA'); lg = lg.resize((int(693*112/512), 112), Image.LANCZOS)
    im.alpha_composite(lg, (668, 19))
    return np_(im)
BAND = band()
def note():
    im = layer(W, 50); d = ImageDraw.Draw(im)
    d.text((W/2, 25), '* Bilgiler Malatya Eczacı Odası\'ndan alınmıştır. Değişiklik gösterebilir.', font=F(IM, 24), fill=GRAY, anchor='mm')
    return np_(im)
NOTE = note()
def handle():
    im = layer(W, 50); d = ImageDraw.Draw(im)
    d.text((W/2, 25), '@ikizce_hizmet_merkezi', font=F(IXB, 30), fill=RED, anchor='mm')
    return np_(im)
HANDLE = handle()

# ---------------- ses + zaman çizelgesi ----------------
SR = 44100; T_STEP = 0.35; GAPV = 0.35
def dur_(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
if SESLI:
    import asyncio, ssl, wave, aiohttp, edge_tts
    SIRA = ['Birinci', 'İkinci', 'Üçüncü', 'Dördüncü', 'Beşinci', 'Altıncı', 'Yedinci', 'Sekizinci']
    SEG = ["Duyuru. Bu gece Malatya'da açık olan nöbetçi eczaneler şunlardır."]
    for i, e in enumerate(CFG['eczaneler'][:8]): SEG.append(f"{SIRA[i]}: {e['ad']}. {e['okunus']}.")
    SEG.append(CFG.get('son_say', 'Gitmeden önce arayıp teyit edin.'))
    SEG.append('Sayfamızı takip edip beğenmeyi unutmayın!')
    async def gen(text, path):
        ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
        for _ in range(4):
            try:
                await edge_tts.Communicate(text, 'tr-TR-AhmetNeural', rate='+10%', connector=aiohttp.TCPConnector(ssl=ctx),
                                           proxy=os.environ.get('HTTPS_PROXY')).save(path)
                if os.path.getsize(path) > 1000: return
            except Exception as ex: print('tekrar', ex)
        raise RuntimeError('ses üretilemedi: '+text)
    async def tts():
        out = []
        for i, txt in enumerate(SEG):
            p = f'{D}/v{i}.mp3'; await gen(txt, p); q = p.replace('.mp3', '.wav')
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                            '-ar', str(SR), '-ac', '2', q], check=True)
            out.append((q, dur_(q)))
        return out
    VO = asyncio.run(tts())
    T_CARD0 = 2.6; t = 2.4; STARTS = []
    for q, d in VO[:-1]: STARTS.append((t, d)); t += d + GAPV
    HLW = [(STARTS[i+1][0]-0.15, STARTS[i+1][0]+STARTS[i+1][1]+GAPV-0.15) for i in range(NE)]
    BANDW = (STARTS[-1][0]-0.15, STARTS[-1][0]+STARTS[-1][1]+0.4)
    T_ALL = T_CARD0 + NE*T_STEP + 0.4
    LIST_END = t + 0.4
    OV_AT = 0.9; OUT_LEN = max(5.5, OV_AT + VO[-1][1] + 1.4)
else:
    T_CARD0 = 1.5; HL = 2.4
    T_ALL = T_CARD0 + NE*T_STEP + 0.4; T_HL0 = T_ALL + 0.3
    HLW = [(T_HL0+i*HL, T_HL0+(i+1)*HL) for i in range(NE)]; BANDW = (-1, -1)
    LIST_END = T_HL0 + NE*HL + 1.0; OUT_LEN = 5.5
DUR = LIST_END + OUT_LEN

def build_audio():
    n = int((DUR+0.5)*SR); tt = np.arange(n)/SR; mus = np.zeros(n)
    def tone(t0, f, L, amp, dec=3.0, harm=(1, 0.35, 0.12)):
        i0 = int(t0*SR); m = min(int(L*SR), n-i0)
        if m <= 0: return
        tb = np.arange(m)/SR; env = np.minimum(1, tb/0.008)*np.exp(-tb*dec)
        mus[i0:i0+m] += sum(h*np.sin(2*np.pi*f*(k+1)*tb) for k, h in enumerate(harm))*env*amp
    # JENERİK: yükselen arpej + parlak akor + vuruşlar (0-2.6 sn)
    for j, f in enumerate([523.25, 659.25, 783.99, 1046.5, 1318.5]): tone(0.15+j*0.11, f, 1.2, 0.16, 4)
    for f in (261.63, 329.63, 392.0, 523.25, 659.25): tone(0.75, f, 2.4, 0.11, 1.4)
    for k0 in (0.15, 0.75, 1.35, 1.6):
        i0 = int(k0*SR); m = int(0.25*SR); tb = np.arange(m)/SR
        mus[i0:i0+m] += np.sin(2*np.pi*(55+90*np.exp(-tb*30))*tb)*np.exp(-tb*14)*0.45
    sw = (tt > 0.6) & (tt < 2.6); mus[sw] += np.random.default_rng(1).normal(0, 1, sw.sum())*0.015*np.sin(np.pi*(tt[sw]-0.6)/2)
    # sakin fon (2.2 sn'den sona)
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]
    L = 4.0; base = 2.2; bed = np.zeros(n)
    for ci in range(int((DUR-base)/L)+2):
        i0 = int((base+ci*L)*SR); i1 = min(n, i0+int((L+1.5)*SR))
        if i0 >= n: break
        tl = np.arange(i1-i0)/SR; env = np.minimum(1, tl/1.2)*np.exp(-np.maximum(0, tl-L)*3)
        for f in chords[ci % 4]: bed[i0:i1] += (np.sin(2*np.pi*f*tl)+0.3*np.sin(2*np.pi*f*2*tl+0.5))*env*0.07
        for j, f in enumerate(chords[ci % 4]+(chords[ci % 4][0]*2,)):
            k0 = i0+int(j*0.5*SR); Lb = int(1.6*SR)
            if k0+Lb > n: continue
            tb = np.arange(Lb)/SR; bed[k0:k0+Lb] += np.sin(2*np.pi*f*2*tb)*np.exp(-tb*3.5)*0.05
    mus += bed*np.clip((tt-base)/1.0, 0, 1)
    # kapanış: dokunuş "pop" + kalp "ding"
    tone(LIST_END+1.6, 880, 0.3, 0.2, 18); tone(LIST_END+2.6, 1174.7, 1.0, 0.16, 5); tone(LIST_END+2.6, 1760, 0.8, 0.08, 6)
    mus *= np.clip((DUR-tt)/1.2, 0, 1)
    def rd(p):
        w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768; return a.reshape(-1, w.getnchannels())[:, 0]
    voice = np.zeros(n)
    for (q, d), st in zip(VO, [s_[0] for s_ in STARTS]+[LIST_END+OV_AT]):
        v = rd(q); i = int(st*SR); m = max(0, min(len(v), n-i)); voice[i:i+m] += v[:m]
    k = int(0.25*SR); env = np.convolve(np.abs(voice), np.ones(k)/k, 'same')
    duck = np.convolve(np.where(env > 0.008, 0.45, 1.0), np.ones(k)/k, 'same')
    mix = np.tanh((mus*duck + voice*1.15)*1.05)
    st = np.stack([mix, np.roll(mix, int(0.012*SR))], 1)
    with wave.open(f'{D}/sablon_mix.wav', 'w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1)*32767).astype(np.int16).tobytes())

def list_frame(t):
    fr = BG.copy()
    # E kutusu: düşerek gelir, sonra arada bir neon gibi söner
    pe = back((t-0.1)/0.55)
    blink = (t > 1.2) and ((t-1.2) % 2.2 < 0.08 or 0.16 < (t-1.2) % 2.2 < 0.22)
    blit(fr, E_OFF if blink else E_ON, 178, 270-int(260*(1-ease((t-0.1)/0.55))), min(1, (t-0.1)/0.2), 0.8+0.2*pe)
    # başlık
    p1, p2 = ease((t-0.35)/0.45), ease((t-0.55)/0.45)
    blit(fr, T1, 318+T1.shape[1]/2+int(400*(1-p1)), 215, p1)
    blit(fr, T2, 318+T2.shape[1]/2+int(400*(1-p2)), 345, p2)
    # rozet: zıplar, sonra hafifçe sallanır
    pb = back((t-0.9)/0.5); wob = 1+0.04*math.sin(t*5) if t > 1.5 else 1
    blit(fr, BADGE, 930, 150, min(1, max(0, (t-0.9)/0.2)), max(0.01, pb*wob*0.78))
    blit(fr, SUB, W/2, 458, ease((t-1.1)/0.4))
    # kartlar
    hl_i = next((i for i, (a, b) in enumerate(HLW) if a <= t < b), -1)
    for i in range(NE):
        tc = T_CARD0 + i*T_STEP; p = ease((t-tc)/0.45)
        if p <= 0: continue
        cx, cy = card_center(i)
        if i == hl_i:
            k = t-HLW[i][0]; L_ = HLW[i][1]-HLW[i][0]; s = 1+0.035*ease(k/0.3)*(1-ease((k-L_+0.3)/0.3))
            blit(fr, CARDS_HL[i], cx, cy, 1, s)
            # telefon simgesinin çevresinde dalga
            px, py = cx-CW/2+50, cy+CH/2-38*SC
            for j in range(2):
                ph = ((k*1.3)+j*0.5) % 1; r = int(30*SC+40*ph)
                ov = fr.copy(); cv2.circle(ov, (int(px), int(py)), r, RED, 4, cv2.LINE_AA)
                cv2.addWeighted(ov, 0.7*(1-ph), fr, 1-0.7*(1-ph), 0, fr)
        else:
            blit(fr, CARDS[i], cx, cy+int(80*(1-p)), p, 0.9+0.1*p)
    pb2 = ease((t-T_ALL+0.3)/0.5)
    bs = 1+0.03*math.sin((t-BANDW[0])*7) if BANDW[0] <= t < BANDW[1] else 1
    blit(fr, BAND, W/2, 1590+int(200*(1-pb2)), pb2, bs)
    blit(fr, NOTE, W/2, 1698, ease((t-T_ALL)/0.5))
    blit(fr, HANDLE, W/2, 1746, ease((t-T_ALL-0.2)/0.5))
    return fr

# ---------------- kapanış: takip et + beğen ----------------
ybg = np.linspace(0, 1, H)[:, None, None]
OBG = ((1-ybg)*np.array([16, 26, 60]) + ybg*np.array([120, 16, 30])).repeat(W, 1).astype(np.uint8)
LOGO = Image.open(os.path.join(ROOT, 'logo.png')).convert('RGBA'); LOGO = np_(LOGO.resize((520, int(512*520/693)), Image.LANCZOS))
def btn(txt, bgc, fg, w=470):
    im = layer(w, 110); d = ImageDraw.Draw(im); d.rounded_rectangle([5, 5, w-5, 105], 50, fill=bgc)
    d.text((w/2, 56), txt, font=F(IXB, 42), fill=fg, anchor='mm'); return np_(im)
B_FOLLOW = btn('+ Takip Et', RED, WHITE); B_DONE = btn('✓ Takip Ediliyor', (235, 236, 240), INK)
def heart(fill):
    im = layer(240, 220); d = ImageDraw.Draw(im); pts = []
    for k in range(200):
        a = 2*math.pi*k/200; x = 16*math.sin(a)**3; y = 13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)
        pts.append((120+x*6.6, 100-y*6.6))
    if fill: d.polygon(pts, fill=(237, 30, 60))
    else: d.line(pts+[pts[0]], fill=WHITE, width=12, joint='curve')
    return np_(im)
H_EMPTY, H_FULL = heart(False), heart(True)
def txtl(t_, f, col, w=W, h=80):
    im = layer(w, h); ImageDraw.Draw(im).text((w/2, h/2), t_, font=f, fill=col, anchor='mm'); return np_(im)
L1 = txtl('Sayfamızı takip edip', F(IXB, 58), WHITE)
L2 = txtl('beğenmeyi unutmayın!', F(IXB, 58), YEL)
HAND = txtl('@ikizce_hizmet_merkezi', F(IB, 36), (220, 226, 240))
rng = np.random.default_rng(3); PART = [(rng.uniform(0, 2*math.pi), rng.uniform(160, 300), rng.integers(8, 16)) for _ in range(16)]

def outro_frame(t):
    fr = OBG.copy()
    blit(fr, LOGO, W/2, 540, ease(t/0.4), 0.6+0.4*back(t/0.6))
    blit(fr, HAND, W/2, 780, ease((t-0.3)/0.4))
    # takip et düğmesi; 1.6 sn'de dokunuş
    pf = back((t-0.5)/0.5); tap = 1.6
    b = B_DONE if t >= tap+0.12 else B_FOLLOW
    s = pf*(0.92 if tap <= t < tap+0.12 else 1)
    blit(fr, b, W/2, 950, min(1, max(0, (t-0.5)/0.2)), max(0.01, s))
    if tap-0.25 <= t < tap+0.5:
        ph = (t-tap+0.25)/0.75; ov = fr.copy()
        cv2.circle(ov, (W//2+140, 970), int(20+70*ph), (255, 255, 255), 5, cv2.LINE_AA)
        cv2.circle(ov, (W//2+140, 970), 22, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.8*(1-ph), fr, 1-0.8*(1-ph), 0, fr)
    # kalp: 2.6 sn'de dolar, patlama
    th = 2.6; ph_ = ease((t-1.0)/0.4)
    if t < th: blit(fr, H_EMPTY, W/2, 1190, ph_)
    else:
        k = t-th; s = 1+0.35*math.exp(-k*5)*math.sin(k*18) if k < 1 else 1
        blit(fr, H_FULL, W/2, 1190, 1, s)
        if k < 0.8:
            for a, r, sz in PART:
                rr = r*ease(k/0.6); x = int(W/2+rr*math.cos(a)); y = int(1190+rr*math.sin(a))
                ov = fr.copy(); cv2.circle(ov, (x, y), int(sz), (237, 30, 60), -1, cv2.LINE_AA)
                cv2.addWeighted(ov, 1-k/0.8, fr, k/0.8, 0, fr)
    blit(fr, L1, W/2, 1420+int(50*(1-ease((t-1.2)/0.5))), ease((t-1.2)/0.5))
    blit(fr, L2, W/2, 1505+int(50*(1-ease((t-1.45)/0.5))), ease((t-1.45)/0.5), 1+0.03*math.sin(t*6) if t > 2 else 1)
    return fr

def frame(t):
    if t < LIST_END:
        fr = list_frame(t)
        if t > LIST_END-0.35: fr = (fr*(1-(t-(LIST_END-0.35))/0.35)).astype(np.uint8)
        return fr
    to = t-LIST_END; fr = outro_frame(to)
    if t > DUR-0.5: fr = (fr*max(0, (DUR-t)/0.5)).astype(np.uint8)
    return fr

if KARE:
    for s in KARE:
        cv2.imwrite(f'{D}/still_{s:.1f}.jpg', cv2.cvtColor(frame(s), cv2.COLOR_RGB2BGR))
    print('kareler:', D, 'DUR', round(DUR, 1), 'LIST_END', round(LIST_END, 1)); sys.exit()

if SESLI: build_audio(); AIN = ['-i', f'{D}/sablon_mix.wav']
else: AIN = ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       *AIN, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                       '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for fi in range(int(DUR*FPS)):
    ff.stdin.write(np.ascontiguousarray(frame(fi/FPS)).tobytes())
ff.stdin.close(); ff.wait(); print('video:', OUT, 'DUR', round(DUR, 1))

# --sifa: liste ile takip-beğen kapanışı arasına "acil şifalar" sahnesi (sifa.py) girer (kullanıcı isteği, 23 Aralık 2026)
if '--sifa' in sys.argv:
    tmp = OUT+'.govde.mp4'; os.replace(OUT, tmp); sf = f'{D}/sifa.mp4'
    subprocess.run(['python3', os.path.join(HERE, 'sifa.py'), sf], check=True)
    nv = 'scale=1080:1920,setsar=1,fps=30,format=yuv420p'; na = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo'
    fc = (f'[0:v]trim=0:{LIST_END:.3f},setpts=PTS-STARTPTS,{nv}[v0];[0:a]atrim=0:{LIST_END:.3f},asetpts=PTS-STARTPTS,{na},afade=t=out:st={LIST_END-0.4:.3f}:d=0.4[a0];'
          f'[1:v]{nv}[v1];[1:a]{na}[a1];'
          f'[0:v]trim=start={LIST_END:.3f},setpts=PTS-STARTPTS,{nv}[v2];[0:a]atrim=start={LIST_END:.3f},asetpts=PTS-STARTPTS,{na},afade=t=in:d=0.3[a2];'
          '[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', sf, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', OUT], check=True)
    os.remove(tmp); print('şifa eklendi:', OUT)
