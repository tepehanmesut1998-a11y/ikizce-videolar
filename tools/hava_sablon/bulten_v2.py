"""26 Aralık v2 biçimi: hareketli İkizce Hizmet Merkezi girişi + kâğıt kesme kart + kart içinde animasyonlu takip/beğen kapanışı.
Kullanım: python3 bulten_v2.py veri.json zaman.json anlatim.wav cikti.mp4 --s11 s11.wav [--kare t1 t2 ...]
s11.wav = "Sayfamızı takip edip beğenmeyi unutmayın!" (Gemini, Charon). Reklam kartı (kapanis_hava.mp4) EKLENMEZ; kapanış videonun içinde."""
import json, sys, os, glob, subprocess, math, base64
import numpy as np, soundfile as sf
from playwright.sync_api import sync_playwright

V = json.load(open(sys.argv[1])); Z = json.load(open(sys.argv[2])); SES = sys.argv[3]; OUT = sys.argv[4]
KARE = [float(x) for x in sys.argv[sys.argv.index('--kare') + 1:]] if '--kare' in sys.argv else None
S11 = sys.argv[sys.argv.index('--s11') + 1]
FPS = 24
# ---------- ses: anlatım + kapanış cümlesi + efektler ----------
FS = 24000
a, fs = sf.read(SES); a = a.mean(1) if a.ndim > 1 else a
b, fs2 = sf.read(S11); b = b.mean(1) if b.ndim > 1 else b
if fs2 != FS: b = np.interp(np.arange(0, len(b) * FS / fs2) * fs2 / FS, np.arange(len(b)), b)
nz = np.where(np.abs(b) > 0.01)[0]; b = b[max(0, nz[0] - int(FS * .05)):nz[-1] + int(FS * .12)]
b = b / max(1e-6, np.abs(b).max()) * 0.89
S10E = Z['s10'] + Z['d']['s10']; OS = round(S10E + .45, 3); T11 = round(OS + 1.45, 3); D11 = len(b) / FS
END = round(max(OS + 7.2, T11 + D11 + 2.6), 3)
Z.update(os=OS, s11=T11, son=END); Z['d']['s11'] = round(D11, 3); IE = round(Z['s02'] - .3, 3); Z['ie'] = IE
y = np.zeros(int(END * FS) + FS); y[:len(a)] += a[:len(y)]; i0 = int(T11 * FS); y[i0:i0 + len(b)] += b
rng = np.random.default_rng(7)
def koy(x, t, g):
    i = int(t * FS); n = min(len(x), len(y) - i); y[i:i + n] += x[:n] * g
def chime():
    t = np.arange(int(FS * 1.6)) / FS
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * w for f, d, w in ((1318.5, 3.2, .5), (1975.5, 4.5, .35), (2637, 6, .2), (3951, 9, .1)))
def whoosh(L=.7):
    n = int(FS * L); x = rng.standard_normal(n); k = np.hanning(n) ** 1.5
    x = np.convolve(x, np.ones(9) / 9, 'same'); x = x - np.convolve(x, np.ones(60) / 60, 'same'); return x * k
def click():
    t = np.arange(int(FS * .05)) / FS; return (np.sin(2 * np.pi * 2900 * t) * .6 + rng.standard_normal(len(t)) * .4) * np.exp(-t * 140)
def pop():
    t = np.arange(int(FS * .12)) / FS; return np.sin(2 * np.pi * (500 + 900 * t / .12) * t) * np.exp(-t * 35)
koy(whoosh(.8), .02, .35); koy(chime(), .35, .22); koy(whoosh(.6), IE - .1, .28); koy(whoosh(.6), OS - .05, .3)
koy(click(), OS + 2.0, .45); koy(click(), OS + 3.35, .45); koy(pop(), OS + 3.4, .35); koy(chime(), OS + 4.6, .14)
y = y / max(1e-6, np.abs(y).max()) * 0.9
SES2 = OUT + '.wav'; sf.write(SES2, y, FS)
DUR = END
LOGO = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kanal_logo.jpg'), 'rb').read()).decode()

# ---------- kâğıt kesme ikonları (özgün SVG) ----------
def cloud(x, y, s, c1='#FFFFFF', c2='#E3EEF6', id_=''):
    return f'''<g transform="translate({x},{y}) scale({s})" {id_}>
<path d="M-70,30 Q-95,30 -95,5 Q-95,-22 -66,-24 Q-60,-62 -20,-62 Q12,-62 24,-36 Q36,-48 56,-44 Q86,-38 86,-6 Q104,0 104,20 Q104,42 78,42 L-62,42 Q-70,42 -70,30Z" fill="{c2}" transform="translate(10,10)"/>
<path d="M-70,30 Q-95,30 -95,5 Q-95,-22 -66,-24 Q-60,-62 -20,-62 Q12,-62 24,-36 Q36,-48 56,-44 Q86,-38 86,-6 Q104,0 104,20 Q104,42 78,42 L-62,42 Q-70,42 -70,30Z" fill="{c1}"/>
<path d="M-40,-30 Q-30,-52 -8,-50" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity=".9"/></g>'''

def sun(x, y, s, id_=''):
    rays = ''.join(f'<path d="M0,-118 Q16,-96 0,-74 Q-16,-96 0,-118Z" fill="url(#gRay)" transform="rotate({a})"/>' for a in range(0, 360, 30))
    return f'''<g transform="translate({x},{y}) scale({s})" {id_}><g class="rays">{rays}</g>
<circle r="72" fill="#E9A21C" transform="translate(5,6)"/><circle r="72" fill="url(#gSun)"/>
<path d="M-40,-40 A58,58 0 0 1 20,-56" stroke="#FFE7A0" stroke-width="8" fill="none" stroke-linecap="round"/></g>'''

def moon(x, y, s, id_=''):
    return f'''<g transform="translate({x},{y}) scale({s})" {id_}>
<path d="M30,-80 A85,85 0 1 0 80,40 A68,68 0 1 1 30,-80Z" fill="#D8B54A" transform="translate(6,7)"/>
<path d="M30,-80 A85,85 0 1 0 80,40 A68,68 0 1 1 30,-80Z" fill="url(#gMoon)"/>
</g>'''

def drops(x, y, s, n=4, cls='drop'):
    return ''.join(f'<path class="{cls}" d="M0,-14 Q10,2 0,10 Q-10,2 0,-14Z" fill="#3E8EDB" transform="translate({x + (i - (n - 1) / 2) * 36 * s},{y + (i % 2) * 18 * s}) scale({s * 1.5})"/>' for i in range(n))

def flakes(x, y, s, n=3, cls='flake'):
    f = '<g stroke="#FFFFFF" stroke-width="3" stroke-linecap="round">' + ''.join(f'<line x1="0" y1="-11" x2="0" y2="11" transform="rotate({a})"/>' for a in (0, 60, 120)) + '</g>'
    return ''.join(f'<g class="{cls}" transform="translate({x + (i - (n - 1) / 2) * 40 * s},{y + (i % 2) * 20 * s}) scale({s * 1.4})">{f}</g>' for i in range(n))

def ikon(tur, W=220):
    """küçük gün ikonları (viewBox 0 0 220 180)"""
    if tur == 'acik': body = sun(110, 90, .62)
    elif tur == 'azbulut': body = sun(130, 70, .45) + cloud(95, 110, .62)
    elif tur == 'kapali': body = cloud(125, 70, .55, '#DCE7F0', '#B9CAD8') + cloud(95, 105, .68)
    elif tur == 'yagmur': body = cloud(110, 75, .72, '#5C8FD6', '#3F6FB8') + drops(110, 145, .8, 4)
    elif tur == 'karyagmur': body = cloud(110, 75, .72, '#CFE4F6', '#A9C6E2') + drops(92, 145, .75, 2) + flakes(140, 145, .8, 2)
    elif tur == 'kar': body = cloud(110, 75, .72, '#CFE4F6', '#A9C6E2') + flakes(110, 145, .85, 3)
    elif tur == 'parcali': body = sun(140, 65, .45) + cloud(95, 110, .66) + cloud(160, 120, .4, '#F1F6FA', '#D5E2EC')
    elif tur == 'sis': body = ''.join(f'<rect x="{30 + (i % 2) * 20}" y="{50 + i * 26}" width="{150 - (i % 2) * 30}" height="14" rx="7" fill="#fff" opacity="{.95 - i * .12}"/>' for i in range(4))
    elif tur == 'firtina': body = cloud(110, 75, .72, '#4C78C2', '#34589A') + '<path d="M118,120 L96,152 L112,152 L100,180 L132,142 L116,142 L126,120Z" fill="#FFC21F"/>' + drops(110, 145, .7, 2)
    else: body = cloud(110, 90, .7)
    return f'<svg viewBox="0 0 220 180" width="{W}" style="overflow:visible;filter:drop-shadow(0 8px 6px rgba(0,60,110,.28))">{body}</svg>'

DEFS = '''<svg width="0" height="0" style="position:absolute"><defs>
<radialGradient id="gSun" cx=".35" cy=".35"><stop offset="0" stop-color="#FFD866"/><stop offset="1" stop-color="#F6B42B"/></radialGradient>
<linearGradient id="gRay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFC943"/><stop offset="1" stop-color="#F29E1F"/></linearGradient>
<radialGradient id="gMoon" cx=".3" cy=".3"><stop offset="0" stop-color="#FFF4C4"/><stop offset="1" stop-color="#F4D677"/></radialGradient>
</defs></svg>'''

# büyük orta ikon: gece az bulutlu (ay + bulutlar); Malatya'da parçalı bulutlu (ay + daha çok bulut)
BUYUK = f'''<svg viewBox="0 0 600 460" width="600" style="overflow:visible;filter:drop-shadow(0 22px 18px rgba(0,60,110,.30))">
<g id="bMoon">{moon(360, 170, 1.25)}</g>
<g id="bStars" fill="#FFFFFF">{''.join(f'<path class="st" d="M0,-12 L3,-3 12,0 3,3 0,12 -3,3 -12,0 -3,-3Z" transform="translate({x},{y})"/>' for x, y in ((520, 60), (560, 250), (90, 220), (40, 120)))}</g>
<g id="bC1">{cloud(250, 300, 1.55)}</g>
<g id="bC2">{cloud(430, 330, 1.05, '#F1F6FA', '#D5E2EC')}</g>
<g id="bC3" opacity="0">{cloud(140, 210, .9, '#E8F0F6', '#C9D8E5')}</g>
<g id="bRain" opacity="0">{drops(260, 400, 1.6, 5, 'bdrop')}</g><g id="bSnow" opacity="0">{flakes(260, 400, 1.7, 5, 'bflake')}</g></svg>'''

def detay(svg, ad, deger, i):
    return f'''<div class="dt" id="dt{i}"><div class="di">{svg}</div><div class="dv"><span class="dk">{ad}</span><span class="dd" id="dd{i}">{deger}</span></div></div>'''

IC = {  # sade çizgi simgeleri
 'dogus': '<svg viewBox="0 0 60 60"><path d="M8 44h44M14 44a16 16 0 0 1 32 0M30 8v12M24 14l6-6 6 6M12 26l5 4M48 26l-5 4" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/></svg>',
 'batis': '<svg viewBox="0 0 60 60"><path d="M8 40h44M14 40a16 16 0 0 1 32 0M30 46v10M24 50l6 6 6-6M12 22l5 4M48 22l-5 4M30 6v8" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/></svg>',
 'nem': '<svg viewBox="0 0 60 60"><path d="M30 8Q46 28 46 38a16 16 0 0 1-32 0Q14 28 30 8Z" stroke="#fff" stroke-width="4" fill="none"/></svg>',
 'ruzgar': '<svg viewBox="0 0 60 60"><path d="M6 24h32a7 7 0 1 0-7-7M6 34h42a7 7 0 1 1-7 7M6 44h22" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/></svg>',
 'yon': '<svg viewBox="0 0 60 60"><circle cx="30" cy="30" r="22" stroke="#fff" stroke-width="4" fill="none"/><path id="yonok" d="M30 14l7 20-7-5-7 5z" fill="#fff"/></svg>',
 'basinc': '<svg viewBox="0 0 60 60"><path d="M30 52V10M18 22l12-12 12 12" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/></svg>',
}

I = V['ikizce']
gunler = ''.join(f'''<div class="gn" id="gn{k}"><div class="gi" id="gi{k}">{ikon(g["tur"], 150)}</div>
<div class="gt"><span id="gh{k}">{g["hi"]}°</span><small id="gl{k}">/{g["lo"]}°</small></div><div class="ga">{g["ad"]}</div><div class="gd">{g["tarih"]}</div></div>''' for k, g in enumerate(I['gunler']))
gunler_m = json.dumps([[ikon(g['tur'], 150), g['hi'], g['lo']] for g in V['malatya']['gunler']], ensure_ascii=False)

G3 = I['gunler'][:3]
_AY = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
AYT = lambda s: {a[:3]: a for a in _AY}[s.split()[1]]
SNOW = ''.join(f'<div class="sn" style="left:{(i * 137) % 1060 + 10}px;top:-30px;font-size:{18 + (i % 4) * 6}px;opacity:{.5 + (i % 3) * .2}">✦</div>' for i in range(34))
INTRO = f'''<div id="intro" style="position:absolute;inset:0">{SNOW}
<img id="ilogo" src="{LOGO}" style="position:absolute;left:400px;top:120px;width:280px;height:280px;border-radius:56px;box-shadow:0 18px 30px rgba(0,40,90,.35)">
<svg viewBox="0 0 1080 700" width="1080" style="position:absolute;left:0;top:380px;overflow:visible;filter:drop-shadow(0 20px 16px rgba(0,60,110,.28))">
<g id="imoon">{moon(560, 250, 1.1)}</g><g id="ic1">{cloud(470, 400, 1.35)}</g><g id="ic2">{cloud(760, 420, .9, '#F1F6FA', '#D5E2EC')}</g></svg>
<div id="it1" style="position:absolute;left:0;right:0;top:960px;text-align:center;font-size:56px;font-weight:800;letter-spacing:6px;color:#FFD34D">İKİZCE HİZMET MERKEZİ</div>
<div id="it2" style="position:absolute;left:0;right:0;top:1040px;text-align:center;font-size:122px;font-weight:900;letter-spacing:0;white-space:nowrap;text-shadow:0 8px 0 rgba(0,70,130,.25)">HAVA DURUMU</div>
<div id="ipill" style="position:absolute;left:290px;width:500px;top:1250px;height:104px;border-radius:52px;background:#fff;color:#1192CF;font-size:46px;font-weight:800;display:flex;align-items:center;justify-content:center">BU GECE VE YARIN</div>
<div id="idate" style="position:absolute;left:0;right:0;top:1400px;text-align:center;font-size:42px;font-weight:600">{V["tarih"]} {V["gun"]} • {G3[0]["tarih"].split()[0]} {AYT(G3[0]["tarih"])} {G3[0]["uzun"]}</div>
<div style="position:absolute;left:0;right:0;top:1500px;display:flex;justify-content:center;gap:70px">{''.join(f'<div class="iic">{ikon(g["tur"], 170)}</div>' for g in G3)}</div></div>'''
HEART = '<svg viewBox="0 0 60 60" width="96"><path id="oheart" d="M30 52S6 37 6 21a12 12 0 0 1 24-5 12 12 0 0 1 24 5c0 16-24 31-24 31z" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/></svg>'
OB = [(HEART, 'Beğen'), ('<svg viewBox="0 0 60 60" width="96"><path d="M30 8c13 0 24 8 24 19s-11 19-24 19c-3 0-6 0-9-1L9 52l3-11C8 37 6 32 6 27 6 16 17 8 30 8z" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/></svg>', 'Yorum'),
      ('<svg viewBox="0 0 60 60" width="96"><path d="M54 8L6 26l20 8 8 20zM26 34l28-26" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/></svg>', 'Paylaş'),
      ('<svg viewBox="0 0 60 60" width="96"><path d="M16 6h28v48L30 42 16 54z" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/></svg>', 'Kaydet')]
HAND = '<svg viewBox="0 0 100 130" width="130"><path d="M38 8c6 0 10 4 10 10v38l4-2c5-2 10 0 12 4l4-1c5-1 9 1 11 5l3-1c6-1 11 3 11 9v22c0 18-12 30-30 30H50c-10 0-17-5-22-13L10 82c-3-5-2-10 2-13s10-2 13 2l3 4V18c0-6 4-10 10-10z" fill="#FFC83D" stroke="#C98A0B" stroke-width="4"/></svg>'
OUTRO = f'''<div id="outro" style="position:absolute;inset:0;display:none">
<div id="opanel" style="position:absolute;left:90px;top:230px;width:900px;height:430px;border-radius:44px;background:rgba(255,255,255,.16);box-shadow:0 12px 0 rgba(0,70,130,.18)">
<div style="position:absolute;left:45px;top:40px;width:250px;height:250px;border-radius:50%;border:10px solid #FFD34D;overflow:hidden;background:#0F2A54"><img src="{LOGO}" style="width:100%;height:100%;transform:scale(1.25)"></div>
<div style="position:absolute;left:320px;top:80px;font-size:50px;font-weight:800;white-space:nowrap">İkizce Hizmet Merkezi</div>
<div style="position:absolute;left:320px;top:148px;font-size:36px;font-weight:500;opacity:.92">@ikizce_hizmet_merkezi</div>
<div id="obtn" style="position:absolute;left:320px;top:225px;width:520px;height:110px;border-radius:55px;font-size:50px;font-weight:800;display:flex;align-items:center;justify-content:center">+ Takip Et</div></div>
<div id="otx1" style="position:absolute;left:0;right:0;top:770px;text-align:center;font-size:80px;font-weight:900;white-space:nowrap;text-shadow:0 6px 0 rgba(0,70,130,.3)">Sayfamızı takip edip</div>
<div id="otx2" style="position:absolute;left:0;right:0;top:870px;text-align:center;font-size:80px;font-weight:900;white-space:nowrap;color:#FFD966;text-shadow:0 6px 0 rgba(0,70,130,.3)">beğenmeyi unutmayın!</div>
{''.join(f'<div id="ob{i}" style="position:absolute;left:{135 + i * 220}px;top:1060px;width:150px;text-align:center"><div style="width:150px;height:150px;border-radius:36px;background:rgba(255,255,255,.16);display:flex;align-items:center;justify-content:center">{sv}</div><div style="font-size:34px;font-weight:700;margin-top:20px">{ad}</div></div>' for i, (sv, ad) in enumerate(OB))}
{''.join(f'<div class="fh" style="position:absolute;left:{170 + i * 18}px;top:1060px;font-size:{40 + (i % 3) * 14}px;color:{["#FF5C7A", "#FF8FA3", "#FFD34D"][i % 3]};opacity:0">&#10084;</div>' for i in range(6))}
<div id="ohand" style="position:absolute;left:860px;top:640px;opacity:0;filter:drop-shadow(0 8px 6px rgba(0,0,0,.25))">{HAND}</div>
<div id="oiyi" style="position:absolute;left:0;right:0;top:1500px;text-align:center;font-size:92px;font-weight:900;letter-spacing:3px">İYİ AKŞAMLAR</div>
<div id="omoon" style="position:absolute;left:390px;top:1630px;width:300px"><svg viewBox="0 0 600 420" width="300" style="overflow:visible;filter:drop-shadow(0 12px 10px rgba(0,60,110,.28))">{moon(350, 170, 1.1)}{cloud(250, 300, 1.4)}{cloud(430, 320, .95, '#F1F6FA', '#D5E2EC')}</svg></div></div>'''

HTML = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:M;src:url(file:///usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:M,DejaVu Sans,sans-serif;color:#fff;
background:linear-gradient(180deg,#1AB3E4 0%,#12A6DC 55%,#0F98D2 100%);position:relative}}
.lay{{position:absolute;border-radius:50%;background:rgba(255,255,255,.06)}}
#top{{position:absolute;left:70px;top:90px}}
#city{{font-size:96px;font-weight:700;letter-spacing:1px;display:flex;align-items:center;gap:26px;white-space:nowrap}}
#city svg{{width:56px}}
#sub{{font-size:40px;font-weight:500;opacity:.9;margin:6px 0 0 84px}}
#date{{font-size:46px;font-weight:500;margin:34px 0 0 84px;line-height:1.25}}
#dots{{position:absolute;right:70px;top:120px;font-size:60px;letter-spacing:6px;font-weight:700}}
#big{{position:absolute;left:240px;top:330px;width:600px}}
#cond{{position:absolute;left:0;right:0;top:820px;text-align:center;font-size:52px;font-weight:500}}
#tempbox{{position:absolute;left:60px;top:930px;width:520px}}
#tline{{display:flex;align-items:flex-start;gap:14px}}
#thermo{{width:64px;height:190px;position:relative;margin-top:22px}}
#temp{{font-size:210px;font-weight:600;line-height:1}}
#feel{{font-size:44px;font-weight:500;margin:6px 0 0 82px}}
#gece{{display:inline-block;white-space:nowrap;margin:22px 0 0 60px;padding:12px 24px;border-radius:40px;background:rgba(10,60,120,.28);font-size:32px;font-weight:600}}
#det{{position:absolute;left:600px;top:930px;width:440px}}
.dt{{display:flex;align-items:center;gap:22px;height:66px;margin-bottom:6px}}
.di{{width:58px;height:58px;flex:none}} .di svg{{width:58px;height:58px}}
.dv{{display:flex;flex-direction:column;line-height:1.05}} .dk{{font-size:24px;opacity:.8;font-weight:500}} .dd{{font-size:40px;font-weight:600}}
#strip{{position:absolute;left:30px;right:30px;top:1370px;height:400px;background:rgba(255,255,255,.13);border-radius:28px;display:flex;justify-content:space-around;align-items:center;padding:0 10px}}
.gn{{width:138px;text-align:center;border-radius:22px;padding:14px 0;position:relative}}
.gn.hl{{background:rgba(255,255,255,.22);box-shadow:0 0 0 4px #FFD34D}}
.gi{{height:140px;display:flex;align-items:center;justify-content:center}}
.gt{{font-size:46px;font-weight:600;margin-top:8px}} .gt small{{font-size:28px;opacity:.85;font-weight:500}}
.ga{{font-size:32px;font-weight:500;margin-top:6px}} .gd{{font-size:22px;opacity:.75}}
#uyari{{position:absolute;left:60px;right:60px;top:1800px;height:84px;border-radius:20px;background:#E63A2E;box-shadow:0 10px 0 #A8231B;
display:flex;align-items:center;justify-content:center;gap:18px;font-size:38px;font-weight:700;letter-spacing:.5px}}
#foot{{position:absolute;left:0;right:0;top:1806px;text-align:center;font-size:30px;font-weight:600;opacity:.85}}
#obtn{{background:#fff;color:#1192CF;box-shadow:0 8px 0 rgba(0,70,130,.2)}} #obtn.on{{background:#0E1A3E;color:#fff}}
.sn{{position:absolute;color:#fff}}
#logo{{position:absolute;right:66px;top:96px;height:110px;opacity:0}}
</style></head><body>{DEFS}
<div class="lay" style="width:900px;height:900px;left:-420px;top:-380px"></div>
<div class="lay" style="width:700px;height:700px;right:-330px;top:520px"></div>
<div class="lay" style="width:1200px;height:1200px;left:-200px;top:1450px;background:rgba(255,255,255,.04)"></div>
<div id="card" style="position:absolute;left:0;top:0;width:1080px;height:1920px">
<div id="top"><div id="city"><svg viewBox="0 0 40 56"><path d="M20 2C9 2 2 10 2 20c0 13 18 34 18 34s18-21 18-34C38 10 31 2 20 2zm0 26a8 8 0 1 1 0-16 8 8 0 0 1 0 16z" fill="#fff"/></svg><span id="cityname">{I["ad"]}</span></div>
<div id="sub"><span id="subname">{I["alt"]}</span></div>
<div id="date">{V["tarih"]}<br>{V["gun"]}</div></div>
<div id="dots">•••</div>
<div id="big">{BUYUK}</div>
<div id="cond"><span id="condt">{I["durum"]}</span></div>
<div id="tempbox"><div id="tline">
<svg id="thermo" viewBox="0 0 64 190"><rect x="20" y="6" width="24" height="140" rx="12" fill="#fff"/><circle cx="32" cy="160" r="26" fill="#fff"/>
<rect id="tmerc" x="26" y="100" width="12" height="60" rx="6" fill="#E0322B"/><circle cx="32" cy="160" r="19" fill="#E0322B"/></svg>
<div id="temp">{I["simdi"]}°</div></div>
<div id="feel">Hissedilen <span id="feelv">{I["his"]}°</span></div>
<div id="gece">🌙 Bu gece en düşük {I["gece_lo"]}°</div></div>
<div id="det">
{detay(IC["dogus"], "Gün doğumu", V["dogus"], 0)}{detay(IC["batis"], "Gün batımı", V["batis"], 1)}
{detay(IC["nem"], "Nem", "%" + str(I["nem"]), 2)}{detay(IC["ruzgar"], "Rüzgâr", str(I["ruzgar"]) + " km/s", 3)}
{detay(IC["yon"], "Yön", I["yon"], 4)}{detay(IC["basinc"], "Basınç", str(I["basinc"]) + " mb", 5)}</div>
<div id="strip">{gunler}</div>
<div id="foot">@ikizce_hizmet_merkezi</div>
<div id="uyari" style="{'' if V.get('uyari') else 'display:none'}">{V.get('uyari', '')}</div></div>
{INTRO}{OUTRO}
<script>
const V_UY={json.dumps(bool(V.get('uyari')))}, Z={json.dumps(Z)}, M={json.dumps(V["malatya"], ensure_ascii=False)}, GM={gunler_m}, IK={json.dumps(I, ensure_ascii=False)};
const E=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-E(x),3), back=x=>{{x=E(x);const c=1.6;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}};
const $=id=>document.getElementById(id);
function pop(el,p){{el.style.opacity=Math.min(1,p*1.6);el.style.transform=`scale(${{.4+.6*back(p)}})`}}
function slide(el,p,dx,dy){{const q=ease(p);el.style.opacity=q;el.style.transform=`translate(${{(1-q)*dx}}px,${{(1-q)*dy}}px)`}}
const P=(k,i,f)=>{{const p=(Z.p||{{}})[k]||[];return Z[k]+(p[i]!==undefined?p[i]:f*((Z.d||{{}})[k]||3))}};
const GR=x=>['yagmur','firtina','karyagmur'].includes(x), GS=x=>['kar','karyagmur'].includes(x), MOON=x=>['acik','azbulut','parcali','kapali'].includes(x), C3=x=>['parcali','kapali','yagmur','kar','karyagmur','firtina','sis'].includes(x);
window.kare=function(t){{
 const s=k=>Z[k];
 // giriş
 slide($('top'),(t-Z.ie-0.05)/.7,-160,0); slide($('dots'),(t-Z.ie-.2)/.6,80,0);
 // giriş katmanı
 const it=t; $('intro').style.opacity=1-E((t-Z.ie+.25)/.45); $('intro').style.display=t>Z.ie+.3?'none':'block';
 pop($('ilogo'),(it-.05)/.5); $('imoon').style.transform=`translateY(${{(1-ease((it-.3)/.8))*160}}px)`; $('imoon').style.opacity=E((it-.3)/.4);
 $('ic1').style.transform=`translateX(${{(1-ease((it-.6)/.8))*-560+Math.sin(it)*6}}px)`; $('ic2').style.transform=`translateX(${{(1-ease((it-.7)/.8))*560}}px)`;
 slide($('it1'),(it-1.0)/.5,0,40); pop($('it2'),(it-1.2)/.5); pop($('ipill'),(it-1.55)/.5); slide($('idate'),(it-1.8)/.5,0,30);
 document.querySelectorAll('.iic').forEach((e,i)=>pop(e,(it-2.0-i*.15)/.45));
 document.querySelectorAll('.sn').forEach((e,i)=>{{const sp=.08+(i%5)*.02;const yy=((it*sp+i*.137)%1);e.style.transform=`translate(${{Math.sin(it*1.3+i)*14}}px,${{yy*1920}}px)`}});
 // kapanış katmanı
 const o=t-Z.os; $('card').style.opacity=1-E(o/.45); $('outro').style.display=o>0?'block':'none';
 if(o>0){{ slide($('opanel'),o/.6,0,-300); pop($('otx1'),(o-.5)/.5); pop($('otx2'),(o-.8)/.5);
  [0,1,2,3].forEach(i=>pop($('ob'+i),(o-1.0-i*.12)/.45));
  const fol=o>=2.0; $('obtn').classList.toggle('on',fol); $('obtn').innerHTML=fol?'&#10003; Takip Ediliyor':'+ Takip Et';
  $('obtn').style.transform=`scale(${{o>=1.9&&o<2.15?.92:1}})`;
  const liked=o>=3.35; $('oheart').setAttribute('fill',liked?'#F0364F':'none'); $('ob0').style.transform=`scale(${{liked&&o<3.8?1+.25*Math.sin((o-3.35)/.45*Math.PI):1}})`;
  // el: önce Takip Et düğmesine, sonra Beğen'e
  let hx,hy; const A=[860,640],B=[700,540],C=[240,1190];
  if(o<2.2){{const q=ease((o-1.2)/.6);hx=A[0]+(B[0]-A[0])*q;hy=A[1]+(B[1]-A[1])*q+(o>1.85&&o<2.05?18:0)}}
  else{{const q=ease((o-2.5)/.7);hx=B[0]+(C[0]-B[0])*q;hy=B[1]+(C[1]-B[1])*q+(o>3.2&&o<3.4?18:0)}}
  const hand=$('ohand'); hand.style.left=hx+'px'; hand.style.top=hy+'px'; hand.style.opacity=E((o-1.2)/.3)*(1-E((o-4.0)/.4));
  document.querySelectorAll('.fh').forEach((e,i)=>{{const p=(o-3.4-i*.12)/1.2; e.style.opacity=p>0&&p<1?1-p:0; e.style.transform=`translate(${{Math.sin(i*2.1)*60*p}}px,${{-260*p}}px) scale(${{.6+.6*p}})`}});
  pop($('oiyi'),(o-4.6)/.5); pop($('omoon'),(o-5.0)/.6); $('omoon').style.translate=`0px ${{Math.sin(o*2)*6}}px`;
 }}
 slide($('foot'),(t-Z.ie-.4)/.6,0,40);
 // şu an: sıcaklık sayarak, termometre dolar
 const malT=s('s09');
 const isM=t>=malT+0.05; const mp=ease((t-malT-0.05)/.6);
 const T0=IK.simdi, T1=M.simdi, F0=IK.his, F1=M.his;
 let tp=ease((t-s('s02'))/1.4); let tv=Math.round(T0*tp);
 if(isM){{tv=Math.round(T0+(T1-T0)*mp)}}
 slide($('tempbox'),(t-s('s02')+.1)/.6,-140,0);
 $('temp').textContent=tv+'°';
 const merc=60+Math.max(0,tv+2)*9*(isM?1:tp/Math.max(tp,1e-3)); $('tmerc').setAttribute('y',160-merc); $('tmerc').setAttribute('height',merc);
 const fp=(t-P('s02',1,.45))/.5; $('feel').style.opacity=E(fp); $('feel').style.transform=`translateY(${{(1-ease(fp))*30}}px)`;
 $('feelv').textContent=(isM?Math.round(F0+(F1-F0)*mp):F0)+'°';
 // büyük ikon: bulutlar kayar, ay doğar
 const ip=(t-P('s02',2,.72)+.2); const TU=isM?M.tur:IK.tur;
 const bm=$('bMoon'); bm.style.transform=`translate(0px,${{(1-ease(ip/.9))*140}}px)`; bm.style.opacity=E(ip/.5)*(MOON(TU)?1:0);
 $('bC1').style.transform=`translate(${{(1-ease((ip-.15)/.9))*-520+Math.sin(t*.8)*8}}px,0)`; $('bC1').style.opacity=E((ip-.15)/.4)*(TU==='acik'?0:1);
 $('bC2').style.transform=`translate(${{(1-ease((ip-.3)/.9))*520+Math.sin(t*.6+1)*10}}px,0)`; $('bC2').style.opacity=E((ip-.3)/.4)*(TU==='acik'?0:1);
 document.querySelectorAll('.st').forEach((e,i)=>{{e.style.opacity=E((ip-.5-i*.12)/.3)*(.55+.45*Math.sin(t*3+i*1.7))}});
 const c3=(C3(TU)?1:0)*(isM&&!C3(IK.tur)?mp:E((ip-.4)/.4)); $('bC3').style.opacity=c3; $('bC3').style.transform=`translate(${{(1-Math.max(c3,.001))*-300}}px,0)`;
 $('bRain').style.opacity=GR(TU)?E((ip-.8)/.4):0; $('bSnow').style.opacity=GS(TU)?E((ip-.8)/.4):0;
 document.querySelectorAll('.bdrop,.bflake').forEach((d,i)=>{{const y=((t*1.3+i*.37)%1); d.style.translate=`0px ${{y*60}}px`; d.style.opacity=1-y}});
 const cp=(ip-.2)/.5; $('cond').style.opacity=E(cp); $('cond').style.transform=`translateY(${{(1-ease(cp))*30}}px)`;
 // detaylar: nem, rüzgâr+yön, basınç, gün doğumu, gün batımı
 const D=[P('s04',0,0),P('s04',1,.5),P('s03',0,0),P('s03',1,.2),P('s03',1,.2)+.25,P('s03',2,.72)];
 D.forEach((d,i)=>{{const e=$('dt'+i);const p=(t-d)/.55;e.style.opacity=E(p*1.5);e.style.transform=`translateX(${{(1-ease(p))*160}}px)`;
   const on=t>=d&&t<d+1.6; e.querySelector('.di').style.transform=`scale(${{on?1+.18*Math.sin(Math.min(1,(t-d)/1.6)*Math.PI):1}})`}});
 $('yonok').setAttribute('transform',`rotate(${{IK.yon_derece}} 30 30)`);
 // bu gece çipi
 pop($('gece'),(t-s('s05'))/.5);
 // 7 gün şeridi
 const stp=(t-P('s05',1,.6)+.1)/.7; $('strip').style.opacity=E(stp*1.4); $('strip').style.transform=`translateY(${{(1-ease(stp))*420}}px)`;
 const G=[P('s06',0,0),P('s06',1,.45),P('s07',0,0),P('s07',1,.5),P('s08',0,0),s('s08')+((Z.d||{{}}).s08||4.5)*.25,s('s08')+((Z.d||{{}}).s08||4.5)*.45];
 G.forEach((g,i)=>{{const e=$('gn'+i);const p=(t-g)/.5;pop(e,p);e.classList.toggle('hl',t>=g&&t<(G[i+1]||g+1.4)&&t<g+3);
   const ic=$('gi'+i); ic.style.transform=`translateY(${{Math.sin(t*2.2+i)*5}}px)`;}});
 document.querySelectorAll('.drop').forEach((d,i)=>{{d.style.opacity=.5+.5*Math.abs(Math.sin(t*3+i))}});
 // Malatya'ya geçiş
 const city=$('cityname'); const want=isM?M.ad:IK.ad; if(city.textContent!==want){{city.textContent=want;$('subname').textContent=isM?M.alt:IK.alt;$('condt').textContent=isM?M.durum:IK.durum;
   $('dd2').textContent='%'+(isM?M.nem:IK.nem); $('dd3').textContent=(isM?M.ruzgar:IK.ruzgar)+' km/s'; $('dd4').textContent=isM?M.yon:IK.yon; $('dd5').textContent=(isM?M.basinc:IK.basinc)+' mb';
   for(let i=0;i<7;i++){{const src=isM?GM[i]:[null,IK.gunler[i].hi,IK.gunler[i].lo]; if(isM)$('gi'+i).innerHTML=GM[i][0]; $('gh'+i).textContent=src[1]+'°'; $('gl'+i).textContent='/'+src[2]+'°';}}
   $('gece').style.visibility=isM?'hidden':'visible';}}
 const fl=isM?Math.abs(Math.cos(Math.min(1,(t-malT)/.5)*Math.PI)):1; $('city').style.transform=`scaleY(${{fl}})`;
 $('strip').querySelectorAll('.gn').forEach(e=>{{if(isM&&t<malT+.6)e.style.transform=`rotateY(${{(1-ease((t-malT)/.6))*180}}deg)`}});
 if(isM){{const hp=t>=malT+((Z.d||{{}}).s09||3.8)*.5&&t<malT+((Z.d||{{}}).s09||3.8); $('gn0').classList.toggle('hl',hp)}}
 // uyarı + kapanış
 const up=(t-s('s10'))/.6; const u=$('uyari'); u.style.opacity=E(up*1.5); u.style.transform=`translateY(${{(1-ease(up))*200}}px) scale(${{t>s('s10')?1+.03*Math.sin((t-s('s10'))*7):1}})`;
 $('foot').style.visibility=(t>=s('s10')&&V_UY)?'hidden':'visible';
}};
</script></body></html>'''

work = OUT + '.d'; os.makedirs(work, exist_ok=True)
[os.remove(f) for f in glob.glob(work + '/*.jpg')]
open(work + '/s.html', 'w', encoding='utf-8').write(HTML)
ts = KARE if KARE else [i / FPS for i in range(int(DUR * FPS))]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto('file://' + work + '/s.html'); pg.wait_for_timeout(500)
    for i, t in enumerate(ts):
        pg.evaluate(f'kare({t})'); pg.screenshot(path=f'{work}/{i:05d}.jpg', type='jpeg', quality=90)
    b.close()
if not KARE:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{work}/%05d.jpg', '-i', SES2,
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                    '-ar', '44100', '-ac', '2', '-shortest', OUT], check=True)
    print(OUT, len(ts) / FPS); json.dump(Z, open(OUT + '.zaman.json', 'w'))
