"""Hava stüdyosu videosu (örnek). --mod sabit: tek kare sunucu, hafif hareket + Ahmet sesi.
--mod konusan: sunucu klibi (şeffaf PNG kareleri, --klip klasörü) ileri-geri döngüyle.
Kullanım: python3 tools/hava_studyo/video.py --mod sabit --plan /tmp/hv/plan.json --cikti /tmp/hv/sabit.mp4"""
import argparse, json, os, glob, subprocess, datetime as dt, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasarim as T
from playwright.sync_api import sync_playwright
FPS = 24
ap = argparse.ArgumentParser(); ap.add_argument('--mod', default='sabit'); ap.add_argument('--plan', required=True)
ap.add_argument('--klip'); ap.add_argument('--cikti', required=True); ap.add_argument('--veri', default='/tmp/tasarim'); a = ap.parse_args()
P = json.load(open(a.plan)); IT = P['items']; DUR = P['total']
ik = T.ozet(T.met(38.295, 38.197, f'{a.veri}/ikizce.json')); ma = T.ozet(T.met(38.3552, 38.3095, f'{a.veri}/malatya.json'))
bugun = dt.datetime.now(dt.UTC).replace(tzinfo=None) + dt.timedelta(hours=3); bugun = bugun.replace(minute=0, second=0, microsecond=0)
bant = 'METEOROLOJİ UYARDI: BUZLANMA, DON VE SİS — SÜRÜCÜLER DİKKATLİ OLSUN  •  YARIN PARÇALI BULUTLU, EN YÜKSEK 7°  •  CUMA GÜNEŞLİ, 11°  •  CUMARTESİ YAĞMUR  •  @ikizce_hizmet_merkezi  •  '
html = T.sayfa(ik, ma, bugun, IT[0]['balon'], bant + bant)
# hangi cümlede hangi öğe vurgulanır
HL = [[], ['city', 'now'], ['mal'], ['band'], ['t0'], ['t1', 't2'], []]
js = '''<style>.hl{outline:6px solid #FFD21F;outline-offset:4px;box-shadow:0 0 50px rgba(255,210,31,.55)!important}
#tick{will-change:transform}</style><script>
const IT=%s, HL=%s, KLIP=%s;
function ease(x){x=Math.min(1,Math.max(0,x));return 1-Math.pow(1-x,3)}
function back(x){x=Math.min(1,Math.max(0,x));const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}
function giris(id,t0,t,dx,dy){const e=document.getElementById(id);if(!e)return;const p=ease((t-t0)/.55);
 e.style.opacity=p; e.style.transform=`translate(${(1-p)*dx}px,${(1-p)*dy}px)`}
window.kare=async function(t,src){
 giris('hdr',0,t,-500,0); giris('logo',.1,t,0,-120); giris('city',.25,t,600,0); giris('mal',.55,t,600,0); giris('bars',.4,t,600,0);
 giris('band',.2,t,0,120);
 const n=document.getElementById('now'); const pn=back((t-.45)/.6); n.style.transform=`scale(${pn})`; n.style.opacity=Math.min(1,pn*2);
 document.querySelectorAll('.bi').forEach((b,i)=>{b.style.transform=`scaleY(${ease((t-.7-i*.08)/.5)})`;b.style.transformOrigin='bottom'});
 for(let i=0;i<5;i++) giris('t'+i,.6+i*.08,t,0,260);
 let k=0; IT.forEach((x,i)=>{if(t>=x.t-.15)k=i});
 document.getElementById('bt').textContent=IT[k].balon;
 const bl=document.getElementById('balon'); const pb=back((t-(IT[k].t-.15))/.4); bl.style.transform=`scale(${.85+.15*pb})`; bl.style.transformOrigin='50%% 100%%';
 document.querySelectorAll('.hl').forEach(e=>e.classList.remove('hl'));
 if(t<IT[k].t+IT[k].dur+.2) (HL[k]||[]).forEach(id=>document.getElementById(id).classList.add('hl'));
 const tk=document.getElementById('tick'); tk.style.transform=`translateX(${-((t*170)%%(tk.scrollWidth/2))}px)`;
 const s=document.getElementById('sunucu');
 if(src){ if(s.getAttribute('src')!==src){s.src=src; await s.decode();} s.style.opacity=ease(t/.4); }
 else { const br=Math.sin(t*2*Math.PI/4.2); s.style.transformOrigin='50%% 100%%';
   s.style.transform=`translateY(${(1-ease(t/.6))*80+br*2}px) scale(${1+br*.006}) rotate(${Math.sin(t*2*Math.PI/7.3)*.5}deg)`; s.style.opacity=ease(t/.5); }
}</script>''' % (json.dumps(IT, ensure_ascii=False), json.dumps(HL), 'true' if a.mod == 'konusan' else 'false')
html = html.replace('</body>', js + '</body>')
if a.mod == 'konusan':  # klip kareleri ayrı dosya; img src'yi değiştireceğiz, boyut aynı kalsın
    html = html.replace('id="sunucu" src="', 'id="sunucu" data-x="').replace('left:-10px;bottom:890px;width:560px', 'left:-20px;bottom:890px;width:580px')
    html = html.replace('id="sunucu" data-x="', 'id="sunucu" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" data-x="')
work = a.cikti + '.d'; os.makedirs(work, exist_ok=True); [os.remove(f) for f in glob.glob(work + '/*.jpg')]
open(work + '/s.html', 'w', encoding='utf-8').write(html)
kl = sorted(glob.glob(os.path.join(a.klip, '*.png'))) if a.klip else []
N = int(DUR * FPS)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto('file://' + work + '/s.html'); pg.wait_for_timeout(300)
    for i in range(N):
        t = i / FPS; src = None
        if kl:
            m = len(kl); j = i % (2 * m - 2); j = j if j < m else 2 * m - 2 - j; src = 'file://' + kl[j]
        pg.evaluate('([t,s])=>window.kare(t,s)', [t, src])
        pg.screenshot(path=f'{work}/{i:05d}.jpg', type='jpeg', quality=92)
    b.close()
# ses: cümleler zamanlarına yerleştirilir
inp = []; flt = []
for k, x in enumerate(IT):
    inp += ['-i', x['file']]; flt.append(f'[{k}:a]adelay={int(x["t"]*1000)}|{int(x["t"]*1000)}[a{k}]')
flt.append(''.join(f'[a{k}]' for k in range(len(IT))) + f'amix=inputs={len(IT)}:normalize=0,apad,atrim=0:{N/FPS:.3f}[a]')
subprocess.run(['ffmpeg', '-y', '-v', 'error', *inp, '-framerate', str(FPS), '-i', f'{work}/%05d.jpg', '-filter_complex', ';'.join(flt),
                '-map', f'{len(IT)}:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', a.cikti], check=True)
print(a.cikti)
