"""İkizce Hava Stüdyosu v2 — boylu sunucu düzeni (sunucu solda ayakta, ortada büyük şehir kartı, sağda ilçe sekmeleri, altta bant).
Sunucu görseli: tools/hava_studyo/sunucu_boy.png (yoksa geçici olarak sunucu.png). Kullanım: python3 tools/hava_studyo/tasarim2.py --cikti /tmp/tasarim"""
import os, sys, json, base64, argparse, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasarim as T
from playwright.sync_api import sync_playwright
R = T.R
ILCE = [('İKİZCE', 'ikizce', 38.295, 38.197), ('MALATYA', 'malatya', 38.3552, 38.3095), ('BATTALGAZİ', 'battalgazi', 38.40, 38.36),
        ('YEŞİLYURT', 'yesilyurt', 38.30, 38.25), ('AKÇADAĞ', 'akcadag', 38.34, 37.97)]

def manzara():  # Malatya dağları, kayısı ağaçları, akşam göğü (özgün çizim)
    agac = ''.join(f'<g transform="translate({x} {y}) scale({s})"><rect x="-4" y="0" width="8" height="34" fill="#3B2A1E"/>'
                   f'<circle cx="0" cy="-6" r="26" fill="#2F6B3A"/><circle cx="-16" cy="4" r="18" fill="#2A5F33"/><circle cx="16" cy="4" r="18" fill="#357A41"/>'
                   + ''.join(f'<circle cx="{dx}" cy="{dy}" r="4" fill="#F29A2E"/>' for dx, dy in ((-10, -10), (8, -2), (-2, 8), (14, -14), (-18, 2))) + '</g>'
                   for x, y, s in ((90, 300, 1), (190, 318, .8), (560, 296, 1.1), (660, 314, .85), (420, 326, .7)))
    return f'''<svg viewBox="0 0 720 380" width="100%" height="100%" preserveAspectRatio="xMidYMid slice"><defs>
<linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1D3E78"/><stop offset=".55" stop-color="#E88A4B"/><stop offset="1" stop-color="#F7C98B"/></linearGradient></defs>
<rect width="720" height="380" fill="url(#sk)"/><circle cx="520" cy="190" r="46" fill="#FFE2A8" opacity=".9"/>
<path d="M0 230L90 160L170 210L260 130L360 200L450 150L560 220L640 170L720 210V380H0Z" fill="#5B4A6E"/>
<path d="M0 270L120 220L230 260L340 215L470 265L590 230L720 260V380H0Z" fill="#3E3352"/>
<path d="M0 320Q360 290 720 320V380H0Z" fill="#244A2C"/>{agac}</svg>'''

def sayfa(V, bugun, bant, saat='19.30'):
    ana = V['ikizce']; ys = ana['yarin']
    GOK = 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(R, 'gok.jpg'), 'rb').read()).decode()
    sun = os.path.join(R, 'sunucu_boy.png'); gecici = not os.path.exists(sun)
    SUN = 'data:image/png;base64,' + base64.b64encode(open(sun if not gecici else os.path.join(R, 'sunucu.png'), 'rb').read()).decode()
    sekme = ''.join(f'''<div class="sk{' on' if k == 'ikizce' else ''}" id="s_{k}"><span>{ad}</span><b>{T.sayi(V[k]['yarin'][0])}°</b></div>''' for ad, k, *_ in ILCE)
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(file:///usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf)}}
*{{box-sizing:border-box;margin:0;padding:0}} body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;position:relative;
background:#0C1A30}} .gok{{position:absolute;left:0;top:0;width:1080px;height:900px}}
.a{{font-family:Anton;font-weight:400}}
.bulut{{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.85),rgba(255,255,255,0));filter:blur(2px)}}
.sk{{width:236px;height:86px;margin-bottom:12px;display:flex;align-items:center;justify-content:space-between;padding:0 16px;
background:linear-gradient(180deg,#4A5568 0%,#262F3E 48%,#161D29 52%,#222B3A 100%);border:2px solid #9AA7B8;border-left:8px solid #E8EEF6;box-shadow:0 6px 16px rgba(0,0,0,.4)}}
.sk span{{font-family:Anton;font-size:30px;letter-spacing:.5px}} .sk b{{font-family:Anton;font-weight:400;font-size:40px;color:#FFFFFF}} .sk span{{color:#E6ECF4}}
.gk{{width:188px;box-shadow:0 8px 20px rgba(0,0,0,.45)}} .gh{{height:52px;background:linear-gradient(#FFFFFF,#C9CFD8);color:#0B1E3F;font-weight:800;font-size:26px;display:flex;align-items:center;justify-content:center}}
.gb{{height:220px;background:linear-gradient(#0E2C57,#081A36);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}}
.sk.on{{background:linear-gradient(180deg,#FFB13D 0%,#E9640C 50%,#D85A08 52%,#F07A12 100%);border-color:#FFD9A8;border-left-color:#fff}} .sk.on b{{color:#fff}}
</style></head><body>
<img class="gok" src="{GOK}"><div style="position:absolute;left:0;top:700px;width:1080px;height:1220px;background:linear-gradient(180deg,rgba(12,26,48,0) 0,#0C1A30 200px,#08121F 100%)"></div>
<div style="position:absolute;left:0;top:1380px;width:1080px;height:200px;background:radial-gradient(ellipse 520px 90px at 30% 100%,rgba(170,200,240,.28),transparent)"></div>
<div style="position:absolute;left:0;top:520px;width:1080px;height:1400px;background:repeating-linear-gradient(90deg,rgba(160,200,255,.035) 0 2px,transparent 2px 120px)"></div>
<!-- kanal logosu -->
<img src="{T.LOGO}" style="position:absolute;left:34px;top:60px;width:190px;border-radius:16px;box-shadow:0 6px 20px rgba(0,0,0,.45)">
<div class="a" style="position:absolute;right:34px;top:84px;background:linear-gradient(#FFA032,#E9640C);font-size:40px;padding:6px 20px 2px">HAVA DURUMU</div>
<!-- şehir başlığı -->
<div class="a" id="baslik" style="position:absolute;left:470px;top:300px;width:340px;text-align:center;font-size:84px;letter-spacing:6px;
background:linear-gradient(180deg,#FFFFFF 0%,#E6ECF4 45%,#9AA7B8 55%,#F4F7FB 100%);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 3px 0 #1B2A44) drop-shadow(0 6px 12px rgba(0,0,0,.6))">İKİZCE</div>
<div style="position:absolute;left:480px;top:410px;width:320px;height:5px;background:linear-gradient(90deg,transparent,#E8EEF6,transparent)"></div>
<!-- büyük kart -->
<div id="kart" style="position:absolute;left:470px;top:450px;width:340px;height:560px;background:linear-gradient(180deg,#2A3A55 0%,#0F1C33 18%,#0A1528 100%);
border:4px solid #C9D3E0;border-radius:6px;outline:2px solid #1A2638;box-shadow:0 14px 40px rgba(0,0,0,.55)">
 <div style="font-size:26px;font-weight:800;text-align:center;margin-top:18px;color:#BFD6F5">YARIN · {T.GUN[(bugun+dt.timedelta(days=1)).weekday()].upper()}</div>
 <div style="display:flex;align-items:center;justify-content:center;gap:10px;margin-top:6px">
  <div class="a" style="font-size:112px;line-height:1">{T.sayi(ys[0])}</div><div class="a" style="font-size:64px;opacity:.85">/{T.sayi(ys[1])}</div>
  <div style="width:104px;height:104px;border-radius:50%;background:radial-gradient(circle at 40% 35%,#2D5FA8,#0E2A57);border:3px solid #3FC6FF;display:flex;align-items:center;justify-content:center;margin-left:8px">{T.ikon(ys[2], 86)}</div></div>
 <div style="position:absolute;left:16px;right:16px;top:220px;height:320px;overflow:hidden;border:2px solid rgba(255,255,255,.25)">{manzara()}
  <div style="position:absolute;left:0;right:0;bottom:0;background:rgba(5,15,35,.75);text-align:center;font-size:26px;font-weight:800;padding:8px 0">İKİZCE · MALATYA</div></div></div>
<!-- ilçe sekmeleri -->
<div id="sekmeler" style="position:absolute;left:830px;top:450px">{sekme}</div>
<div style="position:absolute;left:830px;top:952px;width:230px;font-size:22px;line-height:1.3;opacity:.75">Yarınki en yüksek sıcaklıklar</div>
<!-- uyarı -->
<div id="uyari" style="position:absolute;left:470px;top:1050px;width:590px;height:110px;background:linear-gradient(90deg,#B8121A,#E8202A);display:flex;align-items:center;padding:0 24px;gap:18px;box-shadow:0 8px 24px rgba(0,0,0,.45)">
 <div style="font-size:56px">⚠️</div><div><div class="a" style="font-size:40px">BUZLANMA • DON • SİS</div><div style="font-size:24px;font-weight:700;opacity:.9">Meteoroloji · gece ve sabah</div></div></div>
<div class="a" style="position:absolute;left:470px;top:1196px;background:linear-gradient(#FFA032,#E9640C);font-size:32px;padding:4px 16px 0">SONRAKİ GÜNLER · İKİZCE</div>
<div id="gunler" style="position:absolute;left:470px;top:1250px;display:flex;gap:12px">{''.join(f'<div class="gk" id="g{i}"><div class="gh">{g}</div><div class="gb">{T.ikon(t, 104)}<div><span class="a" style="font-size:60px">{T.sayi(h)}</span><span style="font-size:32px;font-weight:700;opacity:.85">/{T.sayi(l)}°</span></div></div></div>' for i, (g, h, l, t) in enumerate(ana['sonra']))}</div>
<!-- sunucu (ayakta, solda) -->
<img id="sunucu" src="{SUN}" style="position:absolute;left:{-150 if gecici else -6}px;bottom:{1920-1566}px;{'width:620px' if gecici else 'height:1200px'};filter:drop-shadow(0 12px 30px rgba(0,0,0,.55))">
{'<div style="position:absolute;left:30px;top:1490px;font-size:20px;background:rgba(0,0,0,.5);padding:4px 10px">geçici sunucu görseli — boylu görsel gelince değişecek</div>' if gecici else ''}
<!-- alt bant -->
<div id="band" style="position:absolute;left:0;top:1560px;width:1080px;height:84px;background:linear-gradient(#FFFFFF,#D8DEE8);color:#0B1E3F;display:flex;align-items:center;overflow:hidden;box-shadow:0 -6px 20px rgba(0,0,0,.4)">
 <div class="a" style="background:#0B1E3F;color:#fff;height:100%;display:flex;align-items:center;padding:6px 20px 0;font-size:40px;flex:none;z-index:2">{saat}</div>
 <div class="a" style="background:#E8202A;color:#fff;height:100%;display:flex;align-items:center;padding:6px 20px 0;font-size:40px;flex:none;z-index:2">İKİZCE</div>
 <div class="a" id="tick" style="white-space:nowrap;font-size:40px;padding:6px 0 0 24px">{bant}</div></div>
<div style="position:absolute;left:30px;top:1656px;font-size:22px;opacity:.6">Veri: MET Norway (ECMWF tabanlı) · Uyarılar: Meteoroloji Genel Müdürlüğü · Sunucu yapay zekâ ile hazırlanmıştır</div>
</body></html>'''

def veri(klasor):
    bugun = (dt.datetime.now(dt.UTC).replace(tzinfo=None) + dt.timedelta(hours=3)).replace(minute=0, second=0, microsecond=0)
    V = {}
    for ad, k, la, lo in ILCE:
        saat, gun = T.ozet(T.met(la, lo, f'{klasor}/{k}.json'))
        g = gun[bugun.date() + dt.timedelta(days=1)]
        s = [x[2] for x in g if x[0] in (12, 13, 14, 15)] or [g[len(g)//2][2]]
        V[k] = dict(yarin=(max(x[1] for x in g), min(x[1] for x in g), T.tur(s[0])))
        if k == 'ikizce':
            V[k]['sonra'] = []
            for d in (2, 3, 4):
                gg = gun[bugun.date() + dt.timedelta(days=d)]; ss = [x[2] for x in gg if x[0] in (12, 13, 14, 15)] or [gg[len(gg)//2][2]]
                V[k]['sonra'].append((T.GUN[(bugun + dt.timedelta(days=d)).weekday()], max(x[1] for x in gg), min(x[1] for x in gg), T.tur(ss[0])))
    return V, bugun

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--cikti', default='/tmp/tasarim'); a = ap.parse_args()
    V, bugun = veri(a.cikti)
    html = sayfa(V, bugun, 'MALATYA: YARIN PARÇALI BULUTLU, EN YÜKSEK 6°  •  CUMA GÜNEŞLİ VE ILIK  •  CUMARTESİ YAĞMUR  •  @ikizce_hizmet_merkezi')
    open(f'{a.cikti}/tasarim2.html', 'w', encoding='utf-8').write(html)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto('file://' + f'{a.cikti}/tasarim2.html'); pg.wait_for_timeout(400); pg.screenshot(path=f'{a.cikti}/tasarim2.png'); b.close()
    print(json.dumps(V, ensure_ascii=False))
