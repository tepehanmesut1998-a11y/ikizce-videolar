"""AKŞAM hava durumu — konuşan sunucu (Canva klipleri) + stüdyo + konuşmaya göre hareketli ekran sahneleri.
Kullanıcı onayı (24 Aralık 2026): "Bundan sonra böyle yapacağız". Ayrıntı: tools/AKSAM.md.
Kullanım: python3 tools/hava_studyo/aksam_sunuculu.py --ayar /tmp/studyo/ayar.json --cikti /tmp/studyo/govde.mp4 [--kare 1 5 10]
ayar.json örneği: tools/hava_studyo/aksam_ayar_ornek.json"""
import argparse, json, os, glob, subprocess, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasarim2 as T2, tasarim3 as T3, sahneler as S
from playwright.sync_api import sync_playwright
FPS = 24
ap = argparse.ArgumentParser(); ap.add_argument('--ayar', required=True); ap.add_argument('--cikti', required=True)
ap.add_argument('--tahmin', default='/tmp/tasarim'); ap.add_argument('--kare', type=float, nargs='*'); a = ap.parse_args()
A = json.load(open(a.ayar))
KL = []; SES = []
for d, ses, kes in A['klipler']:
    fs = sorted(glob.glob(d + '/*.png'))[:int(float(kes) * FPS)]; KL += fs; SES.append((ses, len(fs) / FPS))
DUR = len(KL) / FPS
IT = [dict(balon='malatya', t=x[0], dur=x[1]) for x in A.get('malatya_vurgu', [])]
V, bugun = T2.veri(a.tahmin)
vv = dict(tarih=A['tarih'], ik_gece=A['ik_gece'], ik_yarin=A['ik_yarin'], ma_yarin=A['ma_yarin'])
html = T3.sayfa(V, bugun, A['bant'] * 2, uyari=A['uyari_bant'])
if not A.get('mgm_uyari'):  # MGM uyarısı doğrulanmadıysa uyarıyı Meteoroloji'ye atfetme
    html = html.replace('Uyarılar: Meteoroloji Genel Müdürlüğü', 'Uyarı: model verisine göre risk')
sc_html, sc_js = S.sahne_html(vv)
M = A['sahne']
def rep(old, new, n=1):
    global sc_html
    assert old in sc_html, old
    sc_html = sc_html.replace(old, new, n)
rep('font-size:30px">Parçalı bulutlu</div></div>\n<div class="sc" id="sc_malatya"', f'font-size:30px">{M["gece_gok"]}</div></div>\n<div class="sc" id="sc_malatya"')
rep('>Don ve buzlanma riski<', f'>{M["malatya_not"]}<')
rep('text-shadow:none">Parçalı bulutlu</div></div>', f'text-shadow:none">{M["yarin_gok"]}</div></div>')
rep('PUS • SİS<br>BUZLANMA • DON', M['uyari_baslik'])
rep('Sabah saatleri · Sürücüler dikkat', M['uyari_alt'])
if not M.get('sis'):
    sc_html = sc_html.replace('id="sis1" style="', 'id="sis1" style="display:none;').replace('id="sis2" style="', 'id="sis2" style="display:none;')
mg = int(A['ma_gece']); assert "const d=Math.round(1-2*p);" in sc_js
sc_js = sc_js.replace("const d=Math.round(1-2*p);", f"const d=Math.round({mg + 4}-4*p);")  # Malatya termometresi: {mg+4}° -> {mg}°
i0 = html.index('<div style="position:relative;height:860px'); i1 = html.index('\n<!-- sunucu -->')
html = html[:i0] + '<div id="sahneler" style="position:relative;height:860px;overflow:hidden">' + sc_html + '</div></div></div>' + html[i1:]
html = html.replace('<span class="a" style="font-size:46px;color:#1A5FB4;letter-spacing:1px">MALATYA BÖLGESİ</span>',
                    '<span class="a" id="eh" style="font-size:46px;color:#1A5FB4;letter-spacing:1px">HAVA DURUMU</span>')
assert 'id="eh"' in html
SC = [tuple(x) for x in A['sahneler']]
BAS = {'giris': 'HAVA DURUMU', 'gece': 'BU GECE', 'malatya': 'BU GECE', 'yarin': 'YARIN', 'uyari': 'DİKKAT', 'kapanis': 'İKİZCE'}
js = '<style>.hl{outline:6px solid #FFD21F;outline-offset:6px;box-shadow:0 0 60px rgba(255,210,31,.6)!important}</style><script>' + sc_js + '''
const SC=%s, BAS=%s, IT=%s; const E=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-E(x),3), back=x=>{x=E(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const $=id=>document.getElementById(id);
window.kare=async function(t,src){
 const ek=$('ekran'); const pe=ease((t-.1)/.7); ek.style.transform=`rotateY(${16+(1-pe)*70}deg)`; ek.style.opacity=pe;
 const s=$('sunucu'), br=Math.sin(t*2*Math.PI/4.2), sw=Math.sin(t*2*Math.PI/7.3);
 if(s.getAttribute('src')!==src){ s.src=src; await s.decode(); }
 const bl=document.querySelectorAll('.bl'); bl.forEach((b,i)=>{const p=back((t-.4-i*.12)/.45); b.style.transform=`scale(${p})`; b.style.opacity=Math.min(1,p*2)});
 const u=$('uyari'); u.style.transform=`translateX(${(1-ease((t-.5)/.5))*500}px)`;
 const bd=$('band'); bd.style.transform=`translateY(${(1-ease((t-.3)/.5))*120}px)`;
 const tk=$('tick'); tk.style.transform=`translateX(${-((t*170)%%(tk.scrollWidth/2))}px)`;
 let k=0; SC.forEach((x,i)=>{if(t>=x[1])k=i}); const ad=SC[k][0], us=t-SC[k][1];
 window.sahne(ad,us,t); $('eh').textContent=BAS[ad]||'';
 document.querySelectorAll('.hl').forEach(e=>e.classList.remove('hl'));
 u.classList.toggle('hl', ad==='uyari'); u.style.filter = ad==='uyari' ? `brightness(${1+.25*Math.max(0,Math.sin(t*8))})` : '';
 let j=-1; IT.forEach((x,i)=>{if(t>=x.t-.1&&t<=x.t+x.dur+.25)j=i});
 if(j>=0 && IT[j].balon==='ilceler'){ const it=IT[j], n=Math.min(3,1+Math.floor((t-it.t)/it.dur*3)); const b=bl[n]; if(b){b.classList.add('hl'); b.style.transform='scale(1.12)';} }
 if(j>=0 && IT[j].balon==='malatya' && bl[0]){ bl[0].classList.add('hl'); }
}</script>''' % (json.dumps(SC), json.dumps(BAS, ensure_ascii=False), json.dumps(IT, ensure_ascii=False))
SY = A.get('sunucu_yer', [362, 269, 749])  # sol, üst, genişlik (px); klip aynalanmaz, sunucu soldaki ekrana döner
html = re.sub(r'<img id="sunucu" src="[^"]*" style="[^"]*">',
  f'<img id="sunucu" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" style="position:absolute;left:{SY[0]}px;top:{SY[1]}px;width:{SY[2]}px;filter:drop-shadow(0 14px 24px rgba(0,0,0,.5))">', html, count=1)
assert 'R0lGODlhAQABAAAAACw=' in html
html = html.replace('transform:scaleX(-1) scaleY(-1);opacity:.18', 'transform:scaleX(-1) scaleY(-1);opacity:0')
html = html.replace('</body>', js + '</body>')
work = a.cikti + '.d'; os.makedirs(work, exist_ok=True); [os.remove(f) for f in glob.glob(work + '/*.jpg')]
open(work + '/s.html', 'w', encoding='utf-8').write(html)
zamanlar = a.kare if a.kare else [i / FPS for i in range(len(KL))]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto('file://' + work + '/s.html'); pg.wait_for_timeout(400)
    for i, t in enumerate(zamanlar):
        pg.evaluate('([t,f])=>window.kare(t,f)', [t, 'file://' + KL[min(len(KL)-1, int(round(t * FPS)))]]); pg.screenshot(path=f'{work}/{i:05d}.jpg', type='jpeg', quality=92)
    b.close()
print('sahneler', SC)
if a.kare: sys.exit()
inp = sum([['-i', x] for x, _ in SES], []); flt = ''.join(f'[{i}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS[s{i}];' for i, (_, d) in enumerate(SES))
flt += ''.join(f'[s{i}]' for i in range(len(SES))) + f'concat=n={len(SES)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[a]'
subprocess.run(['ffmpeg', '-y', '-v', 'error', *inp, '-framerate', str(FPS), '-i', f'{work}/%05d.jpg', '-filter_complex', flt,
                '-map', f'{len(SES)}:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', '-movflags', '+faststart', a.cikti], check=True)
print(a.cikti, DUR)
