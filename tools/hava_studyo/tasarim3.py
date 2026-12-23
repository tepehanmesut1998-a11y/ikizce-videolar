"""İkizce Hava Stüdyosu v3 — gerçek stüdyo görünümü: kavisli ekran duvarı, yansımalı zemin, solda açılı büyük ekran,
ortada ayakta sunucu (sunucu_boy.png, aynalanmış), sağda yuvarlak ilçe balonları, altta uyarı etiketi + saatli bant.
Kullanım: python3 tools/hava_studyo/tasarim3.py --cikti /tmp/tasarim"""
import os, sys, base64, argparse, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasarim as T, tasarim2 as T2
from playwright.sync_api import sync_playwright
R = T.R
b64 = lambda f, m: f'data:{m};base64,' + base64.b64encode(open(os.path.join(R, f), 'rb').read()).decode()

def sayfa(V, bugun, bant, uyari='BUZLANMA • DON • SİS', saat='19.30'):
    ana = V['ikizce']; ys = ana['yarin']; SUN = b64('sunucu_boy.png', 'image/png')
    balon = ''.join(f'''<div class="bl" id="b_{k}"><div class="bn">{ad}</div><div class="bc"><div class="bt"><span class="a">{T.sayi(V[k]['yarin'][0])}°</span><span class="lo">/{T.sayi(V[k]['yarin'][1])}°</span></div>
<div class="bi">{T.ikon(V[k]['yarin'][2], 76)}</div></div></div>''' for ad, k, *_ in T2.ILCE if k != 'ikizce')
    gun = T.GUN[(bugun + dt.timedelta(days=1)).weekday()].upper()
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(file:///usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf)}}
*{{box-sizing:border-box;margin:0;padding:0}} body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;position:relative;background:#0A1630}}
.a{{font-family:Anton;font-weight:400}}
.bl{{width:150px;margin-bottom:18px;text-align:center}}
.bn{{font-family:Anton;font-size:26px;letter-spacing:.5px;color:#fff;text-shadow:0 2px 6px rgba(0,0,0,.7);margin-bottom:4px}}
.bc{{position:relative;width:150px;height:150px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#7EC8FF,#1F6FC4 55%,#0D3C7A);
border:4px solid rgba(255,255,255,.85);box-shadow:0 8px 20px rgba(0,0,0,.45),inset 0 -10px 20px rgba(0,0,0,.25);overflow:hidden}}
.bt{{position:absolute;left:0;right:0;top:18px;display:flex;align-items:baseline;justify-content:center;gap:2px}} .bt .a{{font-size:58px;line-height:1}} .bt .lo{{font-family:Anton;font-size:30px;opacity:.85}}
.bi{{position:absolute;left:37px;bottom:2px}}
</style></head><body>
<!-- arka duvar: kavisli ekran + ışık panelleri -->
<div style="position:absolute;left:0;top:0;width:1080px;height:1400px;background:linear-gradient(180deg,#0B1F45 0%,#123A78 40%,#0E2E63 75%,#0A1F45 100%)"></div>
<div style="position:absolute;left:-200px;top:120px;width:1480px;height:1180px;border-radius:50% 50% 0 0/14% 14% 0 0;
background:linear-gradient(180deg,rgba(120,190,255,.45),rgba(60,130,220,.25) 55%,rgba(20,60,130,.15));box-shadow:inset 0 0 120px rgba(150,210,255,.35)"></div>
<div style="position:absolute;left:0;top:120px;width:1080px;height:1180px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.06) 0 3px,transparent 3px 180px)"></div>
<div style="position:absolute;left:640px;top:60px;width:70px;height:1300px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(225,240,255,.85),rgba(255,255,255,0));filter:blur(2px)"></div>
<div style="position:absolute;left:860px;top:60px;width:40px;height:1300px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(200,225,255,.55),rgba(255,255,255,0))"></div>
<div style="position:absolute;left:0;top:0;width:1080px;height:140px;background:linear-gradient(180deg,#050C1C,rgba(5,12,28,0))"></div>
<!-- zemin -->
<div style="position:absolute;left:0;top:1300px;width:1080px;height:620px;background:linear-gradient(180deg,#3E5F8E 0%,#24406B 30%,#11264A 100%)"></div>
<div style="position:absolute;left:0;top:1300px;width:1080px;height:620px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.05) 0 2px,transparent 2px 120px);transform:perspective(500px) rotateX(55deg);transform-origin:top"></div>
<div style="position:absolute;left:0;top:1296px;width:1080px;height:8px;background:linear-gradient(90deg,transparent,rgba(220,240,255,.7),transparent)"></div>
<img src="{SUN}" style="position:absolute;left:500px;top:1530px;height:1060px;transform:scaleX(-1) scaleY(-1);opacity:.18;filter:blur(3px)">
<!-- sol: açılı büyük ekran -->
<div style="position:absolute;left:18px;top:300px;width:520px;height:1000px;perspective:1400px">
 <div id="ekran" style="position:absolute;inset:0;transform:rotateY(16deg);transform-origin:left center;background:linear-gradient(90deg,#E9EEF5,#C3CEDC);border-radius:26px 8px 8px 26px;
 box-shadow:0 20px 50px rgba(0,0,0,.5);padding:18px">
  <div style="height:86px;background:linear-gradient(#FFFFFF,#DCE5F0);display:flex;align-items:center;justify-content:center;border-radius:10px 10px 0 0">
   <span class="a" style="font-size:46px;color:#1A5FB4;letter-spacing:1px">MALATYA BÖLGESİ</span></div>
  <div style="position:relative;height:860px;overflow:hidden;background:linear-gradient(180deg,#16336A 0%,#1D3E78 50%,#9A6A70 80%)">
   <div style="position:absolute;left:-60px;bottom:0;width:470px;height:520px;-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 45%)">{T2.manzara()}</div>
   <div style="position:absolute;right:0;top:0;width:150px;height:100%;background:linear-gradient(180deg,rgba(255,255,255,.92),rgba(220,232,246,.9));display:flex;flex-direction:column;align-items:center;padding-top:30px">
    <div style="font-size:24px;font-weight:800;color:#1A5FB4">{gun}</div>
    <div style="margin-top:10px">{T.ikon(ys[2], 130)}</div>
    <div class="a" style="font-size:150px;line-height:1;color:#1A5FB4;margin-top:6px">{T.sayi(ys[0])}</div>
    <div class="a" style="font-size:96px;line-height:1;color:#3E7FD0">{T.sayi(ys[1])}</div>
    </div>
   <div class="a" id="sehir" style="position:absolute;left:24px;bottom:60px;font-size:104px;line-height:1;transform:rotate(-7deg) skewX(-6deg);
   background:linear-gradient(180deg,#9FD8FF,#2F86E8 60%,#1A5FB4);-webkit-background-clip:text;color:transparent;
   filter:drop-shadow(0 0 0 #fff) drop-shadow(3px 3px 0 #fff) drop-shadow(-2px -2px 0 #fff) drop-shadow(0 8px 12px rgba(0,0,0,.6))">İKİZCE</div>
  </div></div></div>
<!-- sunucu -->
<img id="sunucu" src="{SUN}" style="position:absolute;left:478px;bottom:{1920-1532}px;height:1060px;transform:scaleX(-1);filter:drop-shadow(0 14px 24px rgba(0,0,0,.5))">
<!-- sağ: ilçe balonları -->
<div id="balonlar" style="position:absolute;left:916px;top:300px">{balon}</div>
<!-- logo + başlık -->
<img src="{T.LOGO}" style="position:absolute;left:30px;top:70px;width:180px;border-radius:16px;box-shadow:0 6px 20px rgba(0,0,0,.5)">
<div class="a" style="position:absolute;right:30px;top:96px;background:linear-gradient(#FFA032,#E9640C);font-size:40px;padding:6px 20px 2px">HAVA DURUMU</div>
<!-- uyarı etiketi -->
<div id="uyari" style="position:absolute;right:0;top:1486px;height:70px;display:flex;align-items:center;background:linear-gradient(90deg,#B8121A,#E8202A);padding:6px 26px 0 22px;box-shadow:0 6px 16px rgba(0,0,0,.4)">
 <span style="font-size:36px;margin-right:12px">⚠️</span><span class="a" style="font-size:40px">{uyari}</span></div>
<!-- alt bant -->
<div id="band" style="position:absolute;left:0;top:1560px;width:1080px;height:84px;background:linear-gradient(#FFFFFF,#D8DEE8);color:#0B1E3F;display:flex;align-items:center;overflow:hidden">
 <div class="a" style="background:#0B1E3F;color:#fff;height:100%;display:flex;align-items:center;padding:6px 20px 0;font-size:40px;flex:none;z-index:2">{saat}</div>
 <div class="a" style="background:#E8202A;color:#fff;height:100%;display:flex;align-items:center;padding:6px 20px 0;font-size:40px;flex:none;z-index:2">İKİZCE</div>
 <div class="a" id="tick" style="white-space:nowrap;font-size:40px;padding:6px 0 0 24px">{bant}</div></div>
<div style="position:absolute;left:30px;top:1656px;font-size:22px;opacity:.6">Veri: MET Norway (ECMWF tabanlı) · Uyarılar: Meteoroloji Genel Müdürlüğü · Sunucu yapay zekâ ile hazırlanmıştır</div>
</body></html>'''

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--cikti', default='/tmp/tasarim'); a = ap.parse_args()
    V, bugun = T2.veri(a.cikti)
    html = sayfa(V, bugun, 'MALATYA: YARIN PARÇALI BULUTLU, EN YÜKSEK 6°  •  CUMA GÜNEŞLİ VE ILIK  •  CUMARTESİ YAĞMUR  •  @ikizce_hizmet_merkezi')
    open(f'{a.cikti}/tasarim3.html', 'w', encoding='utf-8').write(html)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto('file://' + f'{a.cikti}/tasarim3.html'); pg.wait_for_timeout(400); pg.screenshot(path=f'{a.cikti}/tasarim3.png'); b.close()
    print(f'{a.cikti}/tasarim3.png')
