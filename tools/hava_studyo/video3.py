"""Hava stüdyosu v3 videosu: tasarim3 düzeni + Ahmet sesi, sabit (nefes alan) boylu sunucu.
Kullanım: python3 tools/hava_studyo/video3.py --plan /tmp/hv3/plan.json --cikti /tmp/hv3/video.mp4"""
import argparse, json, os, glob, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasarim2 as T2, tasarim3 as T3
from playwright.sync_api import sync_playwright
FPS = 24
ap = argparse.ArgumentParser(); ap.add_argument('--plan', required=True); ap.add_argument('--cikti', required=True)
ap.add_argument('--veri', default='/tmp/tasarim'); ap.add_argument('--klip'); ap.add_argument('--ses')
ap.add_argument('--klip-yer', default='316,269,749')  # sol,üst,genişlik (px)
a = ap.parse_args()
P = json.load(open(a.plan)); IT = P['items']; DUR = P['total']
V, bugun = T2.veri(a.veri)
bant = 'MALATYA: YARIN PARÇALI BULUTLU, EN YÜKSEK 6°  •  CUMA GÜNEŞLİ VE ILIK, 11°  •  CUMARTESİ YAĞMUR  •  @ikizce_hizmet_merkezi  •  '
html = T3.sayfa(V, bugun, bant * 2)
ROLE = [x['balon'] for x in IT]  # tts'te 2. alan rol adı
js = '''<style>.hl{outline:6px solid #FFD21F;outline-offset:6px;box-shadow:0 0 60px rgba(255,210,31,.6)!important}</style><script>
const IT=%s, ROLE=%s, KLIP=%s;
const E=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-E(x),3), back=x=>{x=E(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const $=id=>document.getElementById(id);
window.kare=async function(t,src){
 const ek=$('ekran'); const pe=ease((t-.15)/.8); ek.style.transform=`rotateY(${16+(1-pe)*70}deg)`; ek.style.opacity=pe;
 const s=$('sunucu'), br=Math.sin(t*2*Math.PI/4.2), sw=Math.sin(t*2*Math.PI/7.3);
 if(src){ if(s.getAttribute('src')!==src){ s.src=src; await s.decode(); } s.style.opacity=1; s.style.transform='scaleX(-1)'; }
 else { s.style.transformOrigin='50%% 100%%'; s.style.opacity=ease(t/.5);
 s.style.transform=`scaleX(-1) translateX(${(1-ease(t/.7))*-160}px) translateY(${br*2}px) scale(${1+br*.005}) rotate(${sw*.45}deg)`; }
 const bl=document.querySelectorAll('.bl'); bl.forEach((b,i)=>{const p=back((t-.5-i*.12)/.45); b.style.transform=`scale(${p})`; b.style.opacity=Math.min(1,p*2)});
 const u=$('uyari'); u.style.transform=`translateX(${(1-ease((t-.6)/.5))*500}px)`;
 const bd=$('band'); bd.style.transform=`translateY(${(1-ease((t-.3)/.5))*120}px)`;
 const tk=$('tick'); tk.style.transform=`translateX(${-((t*170)%%(tk.scrollWidth/2))}px)`;
 document.querySelectorAll('.hl').forEach(e=>e.classList.remove('hl'));
 let k=-1; IT.forEach((x,i)=>{if(t>=x.t-.1&&t<=x.t+x.dur+.25)k=i});
 if(k<0) return; const r=ROLE[k], it=IT[k];
 if(r=='ikizce') ek.classList.add('hl');
 if(r=='uyari') { u.classList.add('hl'); u.style.filter=`brightness(${1+.25*Math.max(0,Math.sin(t*8))})`; } else u.style.filter='';
 if(r=='bant') bd.classList.add('hl');
 if(r=='ilceler'){ const j=Math.min(3,Math.floor((t-it.t)/it.dur*4)); if(j>=0){ const b=bl[j]; b.classList.add('hl'); b.style.transform='scale(1.12)'; } }
}</script>''' % (json.dumps(IT, ensure_ascii=False), json.dumps(ROLE), 'true' if a.klip else 'false')
html = html.replace('</body>', js + '</body>')
if a.klip:
    L, Tp, Wd = a.klip_yer.split(',')
    html = html.replace('<img id="sunucu" src="', '<img id="sunucu" data-x="', 1)
    html = html.replace('data-x="', f'src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" style="position:absolute;left:{L}px;top:{Tp}px;width:{Wd}px;filter:drop-shadow(0 14px 24px rgba(0,0,0,.5))" data-x="', 1)
    import re as _re
    html = _re.sub(r'(<img id="sunucu" src="data:image/gif[^>]*?data-x="[^"]*") style="[^"]*"', r'\1', html, count=1)
    html = html.replace('transform:scaleX(-1) scaleY(-1);opacity:.18', 'transform:scaleX(-1) scaleY(-1);opacity:0')  # yansıma tek kare olduğu için gizle
work = a.cikti + '.d'; os.makedirs(work, exist_ok=True); [os.remove(f) for f in glob.glob(work + '/*.jpg')]
open(work + '/s.html', 'w', encoding='utf-8').write(html)
N = int(DUR * FPS)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto('file://' + work + '/s.html'); pg.wait_for_timeout(300)
    kl = sorted(glob.glob(os.path.join(a.klip, '*.png'))) if a.klip else []
    if kl: N = len(kl)
    for i in range(N):
        pg.evaluate('([t,s])=>window.kare(t,s)', [i / FPS, ('file://' + kl[i]) if kl else None]); pg.screenshot(path=f'{work}/{i:05d}.jpg', type='jpeg', quality=92)
    b.close()
if a.ses:
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{work}/%05d.jpg', '-i', a.ses, '-map', '0:v', '-map', '1:a', '-shortest',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', a.cikti], check=True)
    print(a.cikti); sys.exit()
inp, flt = [], []
for k, x in enumerate(IT):
    inp += ['-i', x['file']]; ms = int(x['t'] * 1000); flt.append(f'[{k}:a]adelay={ms}|{ms}[a{k}]')
flt.append(''.join(f'[a{k}]' for k in range(len(IT))) + f'amix=inputs={len(IT)}:normalize=0,apad,atrim=0:{N/FPS:.3f}[a]')
subprocess.run(['ffmpeg', '-y', '-v', 'error', *inp, '-framerate', str(FPS), '-i', f'{work}/%05d.jpg', '-filter_complex', ';'.join(flt),
                '-map', f'{len(IT)}:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', a.cikti], check=True)
print(a.cikti)
