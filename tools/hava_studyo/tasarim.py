"""İkizce Hava Stüdyosu — TV hava durumu düzeni (9:16), sunucu karakteri ile. Örnek kare üretir.
Kullanım: python3 tools/hava_studyo/tasarim.py --cikti /tmp/tasarim  (veri: MET Norway locationforecast)"""
import json, base64, argparse, datetime as dt, collections, urllib.request, os, re
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(R))
src = open(os.path.join(REPO, 'tools/ikizce_studyo/layers.py'), encoding='utf-8').read()
ns = {}; exec(src[src.index('def anchor'):src.index('DESK=')], ns); _anchor = ns['anchor']
def anchor(m, b):  # lacivert kravat (kullanıcı isteği)
    return (_anchor(m, b).replace('stop-color="#E8252C"', 'stop-color="#1E3F8C"').replace('stop-color="#A80F15"', 'stop-color="#0B1E4A"')
            .replace('fill="#C9161C"', 'fill="#173576"'))
SUNUCU = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(R, 'sunucu.png'), 'rb').read()).decode()  # kullanıcının kendi yüzüyle üretilmiş İkizce Gündem sunucusu
LOGO = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(REPO, 'tools/kanal_logo.jpg'), 'rb').read()).decode()
GUN = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']
AY = ['', 'Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']

def met(lat, lon, cache):
    if os.path.exists(cache): return json.load(open(cache))
    q = urllib.request.Request(f'https://api.met.no/weatherapi/locationforecast/2.0/complete?lat={lat}&lon={lon}',
                               headers={'User-Agent': 'ikizce-hava/1.0 github.com/tepehanmesut1998-a11y'})
    d = json.load(urllib.request.urlopen(q, timeout=40)); json.dump(d, open(cache, 'w')); return d

def ozet(d):
    saat, gun = [], collections.defaultdict(list)
    for x in d['properties']['timeseries']:
        t = dt.datetime.fromisoformat(x['time'].replace('Z', '+00:00')) + dt.timedelta(hours=3)
        i = x['data']['instant']['details']; s = (x['data'].get('next_1_hours') or x['data'].get('next_6_hours') or {}).get('summary', {}).get('symbol_code', '')
        saat.append((t.replace(tzinfo=None), i['air_temperature'], s)); gun[t.date()].append((t.hour, i['air_temperature'], s))
    return saat, gun

def tur(sym):
    s = sym or ''
    if 'snow' in s: return 'kar'
    if 'sleet' in s: return 'karla'
    if 'rain' in s: return 'yagmur'
    if 'fog' in s: return 'sis'
    if 'cloudy' == s.split('_')[0]: return 'bulut'
    if 'partly' in s: return 'parcali'
    return 'acik'

def ikon(k, w=150, gece=False):
    sun = ('<circle cx="62" cy="52" r="30" fill="url(#gs)"/>' + ''.join(
        f'<rect x="60" y="6" width="4" height="12" rx="2" fill="#FFC83A" transform="rotate({a} 62 52)"/>' for a in range(0, 360, 30))) if not gece else \
        '<path d="M70 22a30 30 0 1 0 22 46a24 24 0 1 1 -22 -46z" fill="url(#gm)"/>'
    cloud = lambda x, y, s, c='url(#gc)': f'<g transform="translate({x} {y}) scale({s})"><path d="M20 60h80a22 22 0 0 0 0-44a30 30 0 0 0-56-8a22 22 0 0 0-24 52z" fill="{c}"/></g>'
    drops = lambda c: ''.join(f'<path d="M{40+i*16} 88l-6 16" stroke="{c}" stroke-width="5" stroke-linecap="round"/>' for i in range(5))
    flakes = ''.join(f'<circle cx="{48+i*20}" cy="{104+(i%2)*10}" r="6" fill="#fff"/>' for i in range(4))
    body = {'acik': sun, 'parcali': sun + cloud(20, 28, .95), 'bulut': cloud(0, 10, 1.05, '#9AA6B8') + cloud(22, 26, 1.0),
            'yagmur': cloud(10, 4, 1.05, '#8C98AA') + drops('#5FB4FF'), 'karla': cloud(10, 4, 1.05, '#8C98AA') + drops('#5FB4FF')[:len(drops('#5FB4FF'))//2] + flakes,
            'kar': cloud(10, 4, 1.05, '#9AA6B8') + flakes, 'sis': cloud(16, 0, .95) + ''.join(f'<rect x="18" y="{82+i*13}" width="110" height="6" rx="3" fill="#D6DEEA" opacity=".8"/>' for i in range(3))}[k]
    return f'''<svg width="{w}" height="{w*0.82:.0f}" viewBox="0 0 150 123"><defs>
<radialGradient id="gs" cx=".4" cy=".35"><stop offset="0" stop-color="#FFF4B0"/><stop offset=".55" stop-color="#FFC531"/><stop offset="1" stop-color="#E88A0C"/></radialGradient>
<radialGradient id="gm" cx=".4" cy=".35"><stop offset="0" stop-color="#FFFBE6"/><stop offset="1" stop-color="#D9D2A8"/></radialGradient>
<linearGradient id="gc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C9D3E2"/></linearGradient></defs>{body}</svg>'''

def sayi(v): return f'{round(v):d}'.replace('-', '−')

def sayfa(ik, ma, bugun, balon, bant):
    saat, gun = ik; m_saat, m_gun = ma
    gece = [x for x in saat if bugun.replace(hour=21) <= x[0] <= bugun.replace(hour=21) + dt.timedelta(hours=12) and x[0].hour % 2 == 1][:6]
    simdi = gece[0]
    lo = min(x[1] for x in gece); hi = max(x[1] for x in gece)
    bars = ''.join(f'<div class="bar"><i class="bi" style="height:{24+76*(x[1]-lo)/max(hi-lo,1):.0f}%"></i><b>{sayi(x[1])}°</b></div>' for x in gece)
    gunler = sorted(gun)[1:6]
    tiles = ''
    for i, g in enumerate(gunler):
        v = gun[g]; s = [a[2] for a in v if a[0] in (12, 13, 14, 15)] or [v[len(v)//2][2]]
        hafta = g.weekday() >= 5
        tiles += f'''<div class="tile" id="t{i}"><div class="th{' we' if hafta else ''}">{GUN[g.weekday()]}</div><div class="tb">{ikon(tur(s[0]), 140)}
<div class="tt"><span class="a">{sayi(max(a[1] for a in v))}</span><span class="lo">/{sayi(min(a[1] for a in v))}</span><sup>°C</sup></div></div></div>'''
    mg = [x for x in m_saat if bugun.replace(hour=21) <= x[0] <= bugun.replace(hour=21) + dt.timedelta(hours=12)]
    m_y = m_gun[sorted(m_gun)[1]]
    tarih = f'{bugun.day} {AY[bugun.month]} {GUN[bugun.weekday()]}'
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(file:///usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf)}}
*{{box-sizing:border-box;margin:0;padding:0}} body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;position:relative;
background:radial-gradient(ellipse 900px 700px at 30% 42%,#1F5D93 0%,#0E3460 45%,#071A35 100%)}}
.a{{font-family:Anton;font-weight:400;letter-spacing:.5px}}
.shard{{position:absolute;background:linear-gradient(135deg,rgba(120,200,255,.20),rgba(120,200,255,0));}}
.card{{position:absolute;background:linear-gradient(180deg,rgba(8,28,58,.92),rgba(5,18,40,.92));border:2px solid rgba(160,200,255,.35);box-shadow:0 10px 40px rgba(0,0,0,.45)}}
.bar{{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;position:relative;background:linear-gradient(#5A6478,#3A4356);margin:0 5px}}
.bar i{{display:block;background:linear-gradient(#E8202A,#A50D14);width:100%}}
.bar b{{position:absolute;top:8px;width:100%;text-align:center;font-size:30px;font-weight:800;text-shadow:0 2px 4px #000}}
.tile{{width:184px;box-shadow:0 8px 24px rgba(0,0,0,.5)}}
.th{{height:62px;background:linear-gradient(#FFFFFF,#C9CFD8);color:#0B1E3F;font-weight:800;font-size:29px;display:flex;align-items:center;justify-content:center}}
.th.we{{background:linear-gradient(#FFA032,#E9640C);color:#fff}}
.tb{{height:250px;background:linear-gradient(#0E2C57,#081A36);display:flex;flex-direction:column;align-items:center;padding-top:16px}}
.tt{{margin-top:6px;display:flex;align-items:baseline}} .tt .a{{font-size:76px}} .tt .lo{{font-size:42px;font-weight:700;opacity:.9}} .tt sup{{font-size:22px;font-weight:700;margin-left:2px;align-self:flex-start;margin-top:14px}}
@keyframes k{{from{{transform:translateX(0)}}to{{transform:translateX(-50%)}}}}
</style></head><body>
<div class="shard" style="left:-200px;top:180px;width:900px;height:120px;transform:rotate(-28deg)"></div>
<div class="shard" style="left:420px;top:-60px;width:180px;height:1400px;transform:rotate(22deg);opacity:.7"></div>
<div class="shard" style="left:700px;top:900px;width:900px;height:90px;transform:rotate(-34deg);opacity:.6"></div>
<div style="position:absolute;left:0;top:1060px;width:1080px;height:860px;background:linear-gradient(180deg,rgba(4,14,32,0),rgba(4,14,32,.85) 30%)"></div>
<div style="position:absolute;left:40px;top:258px;width:240px;height:6px;background:#3FC6FF;opacity:.8"></div>
<!-- üst başlık -->
<div style="position:absolute;left:40px;top:120px;display:flex;align-items:stretch;height:84px">
 <div class="a" id="hdr" style="background:linear-gradient(#FFA032,#E9640C);font-size:54px;padding:6px 26px 0">HAVA DURUMU</div>
 <div style="background:#fff;color:#0B1E3F;font-weight:800;font-size:30px;padding:0 22px;display:flex;align-items:center">{tarih}</div></div>
<img id="logo" src="{LOGO}" style="position:absolute;right:34px;top:70px;width:210px;border-radius:18px;box-shadow:0 6px 20px rgba(0,0,0,.5)">
<!-- şehir kartı -->
<div class="card" id="city" style="left:560px;top:330px;width:480px;height:270px;padding:24px 26px">
 <div class="a" style="font-size:64px;line-height:1">İKİZCE</div>
 <div style="font-size:32px;font-weight:600;margin-top:8px;opacity:.9">Bu gece · 21.00</div>
 <div style="position:absolute;left:14px;top:118px">{ikon(tur(simdi[2]), 180, gece=True)}</div></div>
<div id="now" style="position:absolute;left:830px;top:290px;width:210px;height:270px;background:linear-gradient(160deg,#FFB13D,#F07A12);box-shadow:0 10px 30px rgba(0,0,0,.45);text-align:center">
 <div style="position:absolute;right:20px;top:14px;font-size:44px;font-weight:800">°C</div>
 <div class="a" style="font-size:150px;line-height:1;margin-top:40px">{sayi(simdi[1])}</div>
 <div style="font-size:32px;font-weight:700;margin-top:4px">Şu an</div></div>
<!-- saatlik sıcaklık -->
<div class="card" id="bars" style="left:560px;top:620px;width:480px;height:290px;padding:18px 20px">
 <div style="font-size:34px;font-weight:800">Sıcaklık <span style="font-weight:500;opacity:.8;font-size:28px">· bu gece</span></div>
 <div style="display:flex;align-items:flex-end;height:170px;margin-top:14px">{bars}</div>
 <div style="display:flex;justify-content:space-between;font-size:28px;font-weight:800;margin-top:8px"><span>{gece[0][0]:%H.%M}</span><span>{gece[-1][0]:%H.%M}</span></div></div>
<!-- Malatya merkez -->
<div class="card" id="mal" style="left:560px;top:930px;width:480px;height:180px;padding:16px 22px">
 <div style="font-size:32px;font-weight:800">📍 Malatya merkez</div><div style="display:flex;align-items:baseline;gap:14px;margin-top:14px">
 <div style="font-size:28px;opacity:.85">Bu gece</div><div class="a" style="font-size:64px">{sayi(min(x[1] for x in mg))}°</div>
 <div style="font-size:28px;opacity:.85;margin-left:26px">Yarın</div><div class="a" style="font-size:64px;color:#FFB13D">{sayi(max(a[1] for a in m_y))}°</div></div></div>
<!-- sunucu -->
<img id="sunucu" src="{SUNUCU}" style="position:absolute;left:-10px;bottom:{1920-1030}px;width:560px;filter:drop-shadow(0 10px 30px rgba(0,0,0,.5))">
<div style="position:absolute;left:0px;top:1026px;width:540px;height:90px;background:linear-gradient(90deg,#0B2A55,#123B73);border-top:5px solid #E8202A"></div>
<div id="balon" style="position:absolute;left:40px;top:300px;width:480px;background:linear-gradient(#FFFFFF,#DDE3EC);color:#0B1E3F;font-size:34px;font-weight:800;line-height:1.18;padding:16px 22px;box-shadow:0 8px 20px rgba(0,0,0,.45)"><span id="bt">{balon}</span>
 <div style="position:absolute;left:220px;bottom:-22px;border:12px solid transparent;border-top:12px solid #DDE3EC"></div></div>
<div class="a" style="position:absolute;left:40px;top:1044px;font-size:40px">İKİZCE GÜNDEM <span style="color:#FFB13D">·</span> <span style="font-family:Inter;font-weight:700;font-size:28px">Hava durumu</span></div>
<!-- günler -->
<div class="a" style="position:absolute;left:40px;top:1150px;background:linear-gradient(#FFA032,#E9640C);font-size:40px;padding:6px 22px 2px">ÖNÜMÜZDEKİ GÜNLER · İKİZCE</div>
<div style="position:absolute;left:40px;top:1222px;display:flex;gap:10px">{tiles}</div>
<!-- kayan bant -->
<div id="band" style="position:absolute;left:0;top:1560px;width:1080px;height:78px;background:linear-gradient(#FFFFFF,#D8DEE8);color:#0B1E3F;display:flex;align-items:center;overflow:hidden">
 <div class="a" style="background:#E8202A;color:#fff;height:100%;display:flex;align-items:center;padding:6px 22px 0;font-size:38px;flex:none;z-index:2">İKİZCE</div>
 <div class="a" id="tick" style="white-space:nowrap;font-size:40px;padding:6px 0 0 24px">{bant}</div></div>
<div style="position:absolute;left:40px;top:1652px;font-size:22px;opacity:.6">Veri: MET Norway (ECMWF tabanlı) · Uyarılar: Meteoroloji Genel Müdürlüğü · Sunucu yapay zekâ ile hazırlanmıştır</div>
</body></html>'''

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--cikti', default='/tmp/tasarim'); a = ap.parse_args()
    os.makedirs(a.cikti, exist_ok=True)
    ik = ozet(met(38.295, 38.197, f'{a.cikti}/ikizce.json')); ma = ozet(met(38.3552, 38.3095, f'{a.cikti}/malatya.json'))
    bugun = (dt.datetime.now(dt.UTC).replace(tzinfo=None) + dt.timedelta(hours=3)).replace(minute=0, second=0, microsecond=0)
    html = sayfa(ik, ma, bugun, 'Gece ayaz, sabah buzlanma ve sis',
                 'METEOROLOJİ UYARDI: BUZLANMA, DON VE SİS — SÜRÜCÜLER DİKKATLİ OLSUN  •  CUMA GÜNEŞLİ VE ILIK')
    open(f'{a.cikti}/tasarim.html', 'w', encoding='utf-8').write(html)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto('file://' + f'{a.cikti}/tasarim.html'); pg.wait_for_timeout(400); pg.screenshot(path=f'{a.cikti}/tasarim.png'); b.close()
    print(f'{a.cikti}/tasarim.png')
