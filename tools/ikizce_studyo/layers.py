import base64,time
from playwright.sync_api import sync_playwright
S=1.3
logo='data:image/jpeg;base64,'+base64.b64encode(open('repo/tools/kanal_logo.jpg','rb').read()).decode()
CSS='''*{box-sizing:border-box;margin:0}body{background:transparent;font-family:Inter,sans-serif;color:#fff}
.a{font-family:Anton;font-weight:400;line-height:1}.l{position:absolute;overflow:hidden}'''
cols=''.join(f'<rect x="{x}" y="0" width="{w}" height="1200" fill="#0E2150"/><rect x="{x+w}" y="0" width="5" height="1200" fill="#3E7BFF" opacity=".75"/>' for x,w in [(0,10),(18,10),(1040,10),(1058,14)])
floor=''.join(f'<path d="M540 900L{x} 1920" stroke="#1B3673" stroke-width="2"/>' for x in range(-900,2000,170))
BG=f'''<svg width=1080 height=1920 style="position:absolute"><defs>
<linearGradient id=g x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="#0B1B45"/><stop offset=1 stop-color="#081128"/></linearGradient>
<linearGradient id=f x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="#17306B"/><stop offset=1 stop-color="#081128"/></linearGradient>
<radialGradient id=r><stop offset=0 stop-color="#3E7BFF" stop-opacity=".55"/><stop offset=1 stop-color="#3E7BFF" stop-opacity="0"/></radialGradient></defs>
<rect width=1080 height=1920 fill="url(#g)"/>{cols}<rect y=1190 width=1080 height=730 fill="url(#f)"/><clipPath id=c><rect y=1190 width=1080 height=730 /></clipPath><g clip-path="url(#c)">{floor}</g><rect y=1187 width=1080 height=5 fill="#3E7BFF"/>
<ellipse cx=540 cy=1080 rx=620 ry=230 fill="url(#r)"/>
<rect x=26 y=201 width=1028 height=758 fill="#030814"/><rect x=32 y=207 width=1016 height=746 fill="#5C93FF"/><rect x=40 y=215 width=1000 height=730 fill="#0E2A52"/></svg>'''
def anchor(m,b):
    op=[3,9,17,26,33][m]; wd=[34,36,34,32,30][m]
    mouth=f'<path d="M{300-wd} 214Q300 {206} {300+wd} 214Q300 {216+op*1.25} {300-wd} 214Z" fill="#6B1F22"/>'+(f'<path d="M{300-wd+8} 213Q300 209 {300+wd-8} 213L{300+wd-12} {214+min(op*.3,7)}Q300 {216+min(op*.35,8)} {300-wd+12} {214+min(op*.3,7)}Z" fill="#fff"/>' if m else '')+f'<path d="M{300-wd} 214Q300 {206} {300+wd} 214" fill="none" stroke="#A65A4E" stroke-width="4" stroke-linecap="round"/><path d="M{300-wd+6} {217+op*.5}Q300 {219+op*1.35} {300+wd-6} {217+op*.5}" fill="none" stroke="#B9685A" stroke-width="4" stroke-linecap="round"/>'
    def eye(x): 
        return (f'<path d="M{x-17} 140Q{x} 148 {x+17} 140" stroke="#3A2418" stroke-width="4" fill="none" stroke-linecap="round"/>' if b else f'<path d="M{x-18} 140Q{x} 124 {x+18} 140Q{x} 151 {x-18} 140Z" fill="#fff"/><circle cx="{x}" cy="138.5" r="8.5" fill="#4A2D1B"/><circle cx="{x}" cy="138.5" r="4" fill="#150b06"/><circle cx="{x+3}" cy="135" r="2.3" fill="#fff"/><path d="M{x-19} 140Q{x} 122 {x+19} 140" stroke="#2A1810" stroke-width="4" fill="none" stroke-linecap="round"/>')
    return f'''<svg width=600 height=440 viewBox="0 0 600 440"><defs>
<linearGradient id=sk x1=0 x2=1><stop offset=0 stop-color="#F0C09A"/><stop offset=.6 stop-color="#E9B48C"/><stop offset=1 stop-color="#CF9268"/></linearGradient>
<linearGradient id=su x1=0 x2=1 y1=0 y2=1><stop offset=0 stop-color="#33415F"/><stop offset=1 stop-color="#161F36"/></linearGradient>
<linearGradient id=ti x1=0 x2=0 y1=0 y2=1><stop offset=0 stop-color="#E8252C"/><stop offset=1 stop-color="#A80F15"/></linearGradient></defs>
<path d="M52 440C56 350 92 318 160 300L245 270H355L440 300C508 318 544 350 548 440Z" fill="url(#su)"/>
<path d="M240 266L300 350L360 266L352 440H248Z" fill="#F7F9FD"/>
<path d="M254 215V276Q300 322 346 276V215Z" fill="#D29A71"/><path d="M254 240Q300 285 346 240V252Q300 300 254 252Z" fill="#B87D55" opacity=".6"/>
<path d="M248 262L300 312L262 340L232 278Z" fill="#fff" stroke="#D5DCEA" stroke-width="2"/><path d="M352 262L300 312L338 340L368 278Z" fill="#fff" stroke="#D5DCEA" stroke-width="2"/>
<path d="M284 312H316L323 334L312 345H288L277 334Z" fill="#C9161C"/><path d="M288 345H312L330 440H270Z" fill="url(#ti)"/>
<path d="M238 270L196 292L182 340L214 350L200 366L262 440H278Z" fill="#26324E"/><path d="M362 270L404 292L418 340L386 350L400 366L338 440H322Z" fill="#1C2640"/>
<path d="M238 270L278 440M362 270L322 440" stroke="#0E162A" stroke-width="3" fill="none"/><circle cx=214 cy=390 r=7 fill="#E8B04A"/>
<ellipse cx=205 cy=152 rx=15 ry=26 fill="#DDA47A"/><ellipse cx=395 cy=152 rx=15 ry=26 fill="#C58A60"/>
<path d="M207 120Q203 25 300 24Q397 25 393 120Q396 190 372 226Q340 262 300 264Q260 262 228 226Q204 190 207 120Z" fill="url(#sk)"/>
<path d="M211 172Q214 206 232 226Q262 260 300 262Q338 260 368 226Q386 206 389 172Q380 200 356 196Q330 184 300 190Q270 184 244 196Q220 200 211 172Z" fill="#8A6148" opacity=".09"/>
<path d="M200 138C184 60 214 4 300 0C392 -2 418 58 400 138Q394 130 391 108Q388 78 366 66Q318 80 262 62Q222 70 211 106Q207 130 200 138Z" fill="#2B1C14"/><path d="M226 44Q270 12 340 18Q300 24 262 50Z" fill="#4B3426" opacity=".7"/>
<path d="M238 117Q258 106 282 115" stroke="#2B1C14" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M318 115Q342 106 362 117" stroke="#2B1C14" stroke-width="8" fill="none" stroke-linecap="round"/>
{eye(260)}{eye(340)}<path d="M298 140Q292 170 286 180Q294 190 312 184" stroke="#B87D55" stroke-width="4" fill="none" stroke-linecap="round"/>{mouth}</svg>'''
DESK='''<svg width=1080 height=330><defs><linearGradient id=d x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="#1C3F8F"/><stop offset=1 stop-color="#0A1A42"/></linearGradient></defs>
<path d="M120 50Q540 -4 960 50L920 330H160Z" fill="url(#d)"/><path d="M80 40Q540 -26 1000 40L992 70Q540 6 88 70Z" fill="#E9F0FF"/><path d="M122 88Q540 26 958 88" fill="none" stroke="#FF3B42" stroke-width=7 />
<g transform="translate(700,2)"><path d="M0 8L120 14L112 26L-6 20Z" fill="#fff" stroke="#C5D0E6" stroke-width=2 /></g></svg>'''
L={}
def add(n,w,h,html): L[n]=(w,h,html)
add('bg',1080,1920,BG); add('desk',1080,330,DESK)
for m in range(5):
    for b in range(2): add(f'an{m}{b}',600,440,anchor(m,b))
add('logo',1000,730,f'<img src="{logo}" style="width:760px;position:absolute;left:120px;top:40px">')
def party(tag,who,sub,ok):
    c='#17A35B' if ok else '#E01F27'
    return f'<div style="height:172px;display:flex;align-items:center;background:#fff;color:#0A1630;border-left:18px solid {c}"><div style="flex:1;padding-left:28px"><div class=a style="font-size:74px">{who}</div><div style="font-size:34px;font-weight:700;color:#4A5878;margin-top:8px">{sub}</div></div><div class=a style="background:{c};color:#fff;font-size:50px;width:300px;height:100%;display:flex;align-items:center;justify-content:center">{tag}</div></div>'
add('ph',1000,120,'<div class=a style="font-size:66px;text-align:center;padding-top:26px;color:#FFD21F">3. TOPLANTIYA KİM KATILDI?</div>')
add('p0',940,172,party('KATILDI','HÜKÜMET','Bakanlık temsilcileri',1)); add('p1',940,172,party('KATILDI','TİSK','İşveren temsilcisi',1)); add('p2',940,172,party('KATILMADI','TÜRK-İŞ','İşçi temsilcisi',0))
add('wage',1000,212,'<div style="height:212px;background:#D7141A;text-align:center;padding-top:14px"><div class=a style="font-size:46px">ŞU ANKİ ASGARİ ÜCRET (NET)</div><div class=a style="font-size:122px;color:#FFD21F;margin-top:4px">28.075,50 TL</div></div>')
add('lh',1000,70,'<div class=a style="font-size:44px;text-align:center;padding-top:14px">2027 İÇİN KİM NE İSTİYOR?</div>')
for i,(a,s,b,k) in enumerate([('TÜRK-İŞ','işçi','46.000 TL',1),('DİSK','işçi','EN AZ 65.000 TL',1),('ASKON','iş dünyası','YAKLAŞIK %30 ZAM',1),('HAK-İŞ','işçi','RAKAM AÇIKLAMADI',0),('TİSK','işveren','RAKAM AÇIKLAMADI',0),('HÜKÜMET','','RAKAM AÇIKLAMADI',0)]):
    add(f'r{i}',960,68,f'<div style="height:68px;display:flex;align-items:center;justify-content:space-between;padding:0 26px;background:{"#fff" if k else "#1B3E78"};color:{"#0A1630" if k else "#fff"}"><div style="display:flex;align-items:baseline;gap:16px"><span class=a style="font-size:44px">{a}</span><span style="font-size:28px;font-weight:600;opacity:.75">{s}</span></div><span class=a style="font-size:{48 if k else 38}px;color:{"#C81017" if k else "#C9D8F5"}">{b}</span></div>')
hm=time.strftime('%H.%M',time.gmtime(time.time()+3*3600))
add('res',1000,730,f'<div style="text-align:center;padding-top:60px"><div class=a style="font-size:80px">3. TOPLANTI</div><div class=a style="font-size:118px;color:#FFD21F;margin-top:44px">KARAR AÇIKLANMADI</div><div style="font-size:38px;font-weight:700;margin-top:26px">22 Aralık, saat {hm} itibarıyla</div><div style="background:#D7141A;margin:52px 40px 0;padding:26px 0 30px"><div style="font-size:38px;font-weight:700">Beklenen son tarih</div><div class=a style="font-size:92px;margin-top:12px">31 ARALIK</div></div></div>')
add('fol',1000,730,f'<div style="text-align:center"><img src="{logo}" style="width:560px;margin-top:-90px"><div class=a style="font-size:60px;margin-top:-60px">KARARI İLK SİZ ÖĞRENİN</div><div style="font-size:42px;font-weight:800;margin-top:18px;color:#FFD21F">@ikizce_hizmet_merkezi</div></div>')
add('btn',520,120,'<div class=a style="height:120px;border-radius:26px;background:#0095F6;font-size:70px;display:flex;align-items:center;justify-content:center">TAKİP ET</div>')
add('hd',1080,90,f'<div style="position:absolute;left:40px;display:flex;background:#fff;color:#0A1630;align-items:center"><div class=a style="width:76px;height:76px;background:#D7141A;color:#fff;font-size:46px;display:flex;align-items:center;justify-content:center">İH</div><div class=a style="padding:0 20px;font-size:36px">İKİZCE HİZMET MERKEZİ</div></div><div style="position:absolute;right:40px;display:flex;background:#0A1630;height:76px;align-items:center"><div style="padding:0 18px;font-size:30px;font-weight:700">22.12.2026</div><div class=a style="background:#D7141A;height:76px;display:flex;align-items:center;padding:0 18px;font-size:40px">{hm}</div></div>')
add('tag',1080,84,'<div style="display:flex;align-items:flex-end;height:84px"><div class=a style="background:#D7141A;font-size:62px;height:84px;padding:8px 34px 0 40px">SON DAKİKA</div><div class=a style="background:#FFD21F;color:#0A1630;font-size:38px;height:62px;padding:11px 24px 0">ŞU ANKİ ÜCRET: NET 28.075,50 TL</div></div>')
for i,(h) in enumerate(['ASGARİ ÜCRETTE 3. TOPLANTI','TÜRK-İŞ MASADA YOK','KİM NE İSTİYOR?','KARAR HENÜZ AÇIKLANMADI','KARAR ÇIKINCA BURADAYIZ'],1):
    add(f'h{i}',1080,128,f'<div class=a style="height:128px;background:#fff;color:{"#C81017" if i in(2,4) else "#0A1630"};font-size:84px;padding:18px 0 0 40px;white-space:nowrap">{h}</div>')
from plan import V
for i,v in enumerate(V): add(f's{i}',1080,136,f'<div style="height:136px;background:#12295E;display:flex;align-items:center;padding:0 40px;font-size:42px;line-height:1.28;font-weight:700">{v[2]}</div>')
add('sx',1080,136,'<div style="height:136px;background:#12295E"></div>')
T='Sıcak gelişmelerden haberdar olmak için sayfamızı takip etmeyi unutmayın &nbsp;•&nbsp; @ikizce_hizmet_merkezi &nbsp;•&nbsp; Kaynak: AA, CNBC-e, bianet &nbsp;•&nbsp; '
add('tk',4200,68,f'<div style="background:#050B1A;height:68px;font-size:32px;font-weight:600;white-space:nowrap;padding-top:14px"><span id=q>{T}</span>{T}{T}</div>')
add('live',210,68,'<div class=a style="background:#D7141A;height:68px;font-size:40px;padding:12px 0 0 34px;display:flex;gap:12px"><span style="width:18px;height:18px;border-radius:9px;background:#fff;margin-top:13px"></span>CANLI</div>')
add('i1',1080,560,'<div class=a style="font-size:560px;line-height:1.02;text-align:center;margin-top:-6px;transform:scaleX(1.12);text-shadow:0 14px 0 #5E060A">SON</div>')
add('i2',1080,440,'<div class=a style="font-size:390px;text-align:center;white-space:nowrap;margin-top:18px;color:#FFD21F;text-shadow:0 12px 0 #5E060A">DAKİKA</div>')
add('i3',1080,150,'<div style="text-align:center;padding-top:10px"><span class=a style="display:inline-block;background:#fff;color:#C81017;font-size:92px;padding:14px 44px 20px">ASGARİ ÜCRET</span></div>')
with sync_playwright() as p:
    b=p.chromium.launch(); import json
    for sc,names in ((S,[n for n in L if n in('bg','desk','logo','ph','p0','p1','p2','wage','lh','res','fol','btn') or n[0]=='r' or n[:2]=='an']),(1,[n for n in L if n in('hd','tag','sx','tk','live','i1','i2','i3') or (n[0] in 'hs' and n[1:].isdigit())])):
        pg=b.new_context(device_scale_factor=sc,viewport={'width':4200,'height':1920}).new_page()
        for n in names:
            w,h,x=L[n]; pg.set_content(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><div id=x class=l style="width:{w}px;height:{h}px">{x}</div>'); pg.evaluate('document.fonts.ready')
            if n=='tk': open('w/tkw','w').write(str(pg.evaluate('q.getBoundingClientRect().width')))
            over=pg.evaluate('(()=>{const e=document.getElementById("x");return [e.scrollWidth,e.scrollHeight]})()')
            if n not in('tk','logo','i1','i2') and (over[0]>w+1 or over[1]>h+2): print('TASMA',n,over,w,h)
            pg.screenshot(path=f'w/{n}.png',omit_background=True,clip=dict(x=0,y=0,width=w,height=h))
