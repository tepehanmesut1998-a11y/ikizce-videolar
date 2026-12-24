"""İş ilanı görseli (1080x1350). Kullanım: python3 tools/is_ilani/ilan_gorsel.py ilan.json cikti.jpg
JSON biçimi: ornek.json (1-3 ilan)."""
import sys, json, html, pathlib, base64
from playwright.sync_api import sync_playwright
d = json.load(open(sys.argv[1], encoding='utf-8')); I = d['ilanlar']; assert 1 <= len(I) <= 3
e = html.escape
logo = base64.b64encode((pathlib.Path(__file__).parent.parent / 'logo.png').read_bytes()).decode()
k = {1: 1.5, 2: 1.2, 3: 1}[len(I)]
cards = ''.join(f"<div class=o><h2>{e(i['baslik'])}</h2><p>{e(i['sart'])}</p><p><b>Başvuru:</b> {e(i['basvuru'])}</p><span>Son başvuru: {e(i['son'])}</span></div>" for i in I)
H = f"""<html lang=tr><meta charset=utf-8><style>*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1350px;background:#0c1d3f;color:#fff;font-family:Poppins;padding:60px 70px;display:flex;flex-direction:column;justify-content:space-between}}
.top{{display:flex;align-items:center;gap:24px}}.top img{{width:120px}}.top b{{font-size:34px;display:block;line-height:1.2}}.top span{{font-size:27px;color:#c5d0e6}}
h1{{font-size:76px;line-height:1.1}}h1 i{{font-style:normal;color:#ffc82e}}.t{{font-size:32px;color:#c5d0e6;margin-top:8px}}
.o{{background:#fff;color:#0c1d3f;border-radius:20px;padding:{22*k}px 30px;margin-top:20px}}.o h2{{font-size:{36*k}px;line-height:1.2}}.o p{{font-size:{27*k}px;line-height:1.35;margin-top:{6*k}px}}
.o span{{display:inline-block;background:#ffc82e;font-weight:700;font-size:{27*k}px;border-radius:10px;padding:4px 16px;margin-top:{10*k}px}}
.f{{font-size:36px;font-weight:700;text-align:center;color:#ffc82e}}</style><body>
<div class=top><img src="data:image/png;base64,{logo}"><div><b>İKİZCE HİZMET MERKEZİ</b><span>@ikizce_hizmet_merkezi</span></div></div>
<div><h1>Malatya <i>iş ilanları</i></h1><div class=t>{e(d['tarih'])}</div></div><div>{cards}</div>
<div class=f>İş arayan bir yakınına gönder!</div></body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if pathlib.Path('/usr/bin/google-chrome').exists() else None, args=['--no-sandbox'])
    g = b.new_page(viewport={'width':1080,'height':1350}); g.set_content(H); g.wait_for_timeout(500)
    h = g.evaluate('document.body.scrollHeight'); g.screenshot(path=sys.argv[2], type='jpeg', quality=94); b.close()
print('TASMA: metni kisalt' if h > 1350 else 'TAMAM', h)
