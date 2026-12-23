"""Hava bülteni (v3 stüdyo + konuşan sunucu klipleri + hareketli ekran sahneleri).
--klipler A_klasor:A_ses:kesim_sn,B_klasor:B_ses:kesim_sn  (şeffaf PNG kareleri, 24 fps)
--sahneler 'giris:0,gece:3.3,malatya:8.5,yarin:13.7,uyari:19,kapanis:25'   (sahne:başlangıç_sn)
--veri json: {"tarih":..,"ik_gece":..,"ik_yarin":..,"ma_yarin":..}"""
import argparse, json, os, glob, subprocess, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasarim2 as T2, tasarim3 as T3, sahneler as S
from playwright.sync_api import sync_playwright
FPS = 24
ap = argparse.ArgumentParser(); ap.add_argument('--klipler', required=True); ap.add_argument('--sahneler', required=True)
ap.add_argument('--veri', required=True); ap.add_argument('--tahmin', default='/tmp/tasarim'); ap.add_argument('--bant', required=True)
ap.add_argument('--cikti', required=True); ap.add_argument('--klip-yer', default='316,269,749'); a = ap.parse_args()
V, bugun = T2.veri(a.tahmin); vv = json.load(open(a.veri))
html = T3.sayfa(V, bugun, a.bant + '  •  ' + a.bant + '  •  ')
sc_html, sc_js = S.sahne_html(vv)
i0 = html.index('<div style="position:relative;height:860px'); i1 = html.index('\n<!-- sunucu -->')
html = html[:i0] + '<div id="sahneler" style="position:relative;height:860px;overflow:hidden">' + sc_html + '</div></div></div>' + html[i1:]
html = html.replace('<span class="a" style="font-size:46px;color:#1A5FB4;letter-spacing:1px">MALATYA BÖLGESİ</span>',
                    '<span class="a" id="eh" style="font-size:46px;color:#1A5FB4;letter-spacing:1px">HAVA DURUMU</span>')
L, Tp, Wd = a.klip_yer.split(',')
html = re.sub(r'<img id="sunucu" src="[^"]*" style="[^"]*">',
              f'<img id="sunucu" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" style="position:absolute;left:{L}px;top:{Tp}px;width:{Wd}px;transform:scaleX(-1);filter:drop-shadow(0 14px 24px rgba(0,0,0,.5))">', html, count=1)
html = html.replace('transform:scaleX(-1) scaleY(-1);opacity:.18', 'transform:scaleX(-1) scaleY(-1);opacity:0')
SC = [(x.split(':')[0], float(x.split(':')[1])) for x in a.sahneler.split(',')]
BAS = {'giris': 'HAVA DURUMU', 'gece': 'BU GECE', 'malatya': 'BU GECE', 'yarin': 'YARIN', 'uyari': 'METEOROLOJİ', 'kapanis': 'İKİZCE'}
js = '<style>.hl{outline:6px solid #FFD21F;outline-offset:6px;box-shadow:0 0 60px rgba(255,210,31,.6)!important}</style><script>' + sc_js + '''
const SC=%s, BAS=%s; const E=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-E(x),3), back=x=>{x=E(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const $=id=>document.getElementById(id);
window.kare=async function(t,src){
 const ek=$('ekran'); const pe=ease((t-.1)/.7); ek.style.transform=`rotateY(${16+(1-pe)*70}deg)`; ek.style.opacity=pe;
 const s=$('sunucu'); if(s.getAttribute('src')!==src){ s.src=src; await s.decode(); }
 document.querySelectorAll('.bl').forEach((b,i)=>{const p=back((t-.4-i*.12)/.45); b.style.transform=`scale(${p})`; b.style.opacity=Math.min(1,p*2)});
 const u=$('uyari'); u.style.transform=`translateX(${(1-ease((t-.5)/.5))*500}px)`;
 const bd=$('band'); bd.style.transform=`translateY(${(1-ease((t-.3)/.5))*120}px)`;
 const tk=$('tick'); tk.style.transform=`translateX(${-((t*170)%%(tk.scrollWidth/2))}px)`;
 let k=0; SC.forEach((x,i)=>{if(t>=x[1])k=i}); const ad=SC[k][0], us=t-SC[k][1];
 window.sahne(ad,us,t); $('eh').textContent=BAS[ad]||'';
 u.classList.toggle('hl', ad==='uyari'); u.style.filter = ad==='uyari' ? `brightness(${1+.25*Math.max(0,Math.sin(t*8))})` : '';
}</script>''' % (json.dumps(SC), json.dumps(BAS, ensure_ascii=False))
html = html.replace('</body>', js + '</body>')
work = a.cikti + '.d'; os.makedirs(work, exist_ok=True); [os.remove(f) for f in glob.glob(work + '/*.jpg')]
open(work + '/s.html', 'w', encoding='utf-8').write(html)
kareler, sesler = [], []
for k in a.klipler.split(','):
    d, ses, kes = k.split(':'); fs = sorted(glob.glob(d + '/*.png'))[:int(float(kes) * FPS)]
    kareler += fs; sesler.append((ses, len(fs) / FPS))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto('file://' + work + '/s.html'); pg.wait_for_timeout(300)
    for i, f in enumerate(kareler):
        pg.evaluate('([t,s])=>window.kare(t,s)', [i / FPS, 'file://' + f]); pg.screenshot(path=f'{work}/{i:05d}.jpg', type='jpeg', quality=92)
    b.close()
inp = sum([['-i', s] for s, _ in sesler], []); flt = ''.join(f'[{i}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS[s{i}];' for i, (_, d) in enumerate(sesler))
flt += ''.join(f'[s{i}]' for i in range(len(sesler))) + f'concat=n={len(sesler)}:v=0:a=1[a]'
subprocess.run(['ffmpeg', '-y', '-v', 'error', *inp, '-framerate', str(FPS), '-i', f'{work}/%05d.jpg', '-filter_complex', flt,
                '-map', f'{len(sesler)}:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', a.cikti], check=True)
print(a.cikti, len(kareler) / FPS)
