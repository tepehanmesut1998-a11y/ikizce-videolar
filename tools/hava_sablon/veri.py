"""Akşam hava durumu (kâğıt kesme şablonu) — veri + anlatım cümleleri + Instagram açıklaması.
Kullanım: python3 tools/hava_sablon/veri.py --cikti /tmp/sablon [--duzelt /tmp/duzelt.json]
Çıktı: veri.json (bulten.py için), cumleler.json (10 cümle, s01..s10 — her biri ayrı seslendirilir), aciklama.txt
Kaynak: Open-Meteo; hata/429 olursa MET Norway (api.met.no). Ayrıntı: tools/AKSAM.md"""
import argparse, json, os, sys, time, datetime as dt, urllib.request

IKIZCE = (38.295, 38.197); MALATYA = (38.3552, 38.3095)
GUN = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']
GKISA = ['Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt', 'Paz']
AY = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
YON = ['Kuzey', 'Kuzeydoğu', 'Doğu', 'Güneydoğu', 'Güney', 'Güneybatı', 'Batı', 'Kuzeybatı']
YONDAN = ['kuzeyden', 'kuzeydoğudan', 'doğudan', 'güneydoğudan', 'güneyden', 'güneybatıdan', 'batıdan', 'kuzeybatıdan']

def get(url):
    r = urllib.request.Request(url, headers={'User-Agent': 'ikizce-hizmet-merkezi/1.0 github.com/tepehanmesut1998-a11y'})
    return json.load(urllib.request.urlopen(r, timeout=40))

def tur(kod, hi=5):
    """WMO kodu -> ikon türü"""
    if kod in (0,): return 'acik'
    if kod in (1, 2): return 'azbulut'
    if kod == 3: return 'kapali'
    if kod in (45, 48): return 'sis'
    if kod in (66, 67, 68, 69) or (kod in (71, 73, 75, 77, 85, 86) and hi > 3): return 'karyagmur'
    if kod in (71, 73, 75, 77, 85, 86): return 'kar'
    if kod >= 95: return 'firtina'
    return 'yagmur'

DURUM = {'acik': 'Açık', 'azbulut': 'Az bulutlu', 'kapali': 'Bulutlu', 'sis': 'Sisli', 'karyagmur': 'Karla karışık yağmur',
         'kar': 'Karlı', 'firtina': 'Gök gürültülü sağanak', 'yagmur': 'Yağmurlu', 'parcali': 'Parçalı bulutlu'}
IFADE = {'acik': 'güneşli', 'azbulut': 'az bulutlu', 'kapali': 'bulutlu', 'sis': 'sisli', 'karyagmur': 'karla karışık yağmur bekleniyor',
         'kar': 'kar yağışı bekleniyor', 'firtina': 'gök gürültülü sağanak bekleniyor', 'yagmur': 'yer yer yağmurlu', 'parcali': 'parçalı bulutlu'}

def sayi(n):
    n = int(round(n))
    if n < 0: return 'eksi ' + sayi(-n)
    if n == 0: return 'sıfır'
    b = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz']
    o = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan']
    s = []
    if n >= 1000: s.append('bin' if n // 1000 == 1 else b[n // 1000] + ' bin'); n %= 1000
    if n >= 100: s.append('yüz' if n // 100 == 1 else b[n // 100] + ' yüz'); n %= 100
    if n >= 10: s.append(o[n // 10]); n %= 10
    if n: s.append(b[n])
    return ' '.join(s)

def saat(hhmm):
    h, m = map(int, hhmm.split(':')); return sayi(h) + (' ' + ('sıfır ' + sayi(m) if m < 10 else sayi(m)) if m else '')

def openmeteo():
    u = ("https://api.open-meteo.com/v1/forecast?latitude=%s,%s&longitude=%s,%s&timezone=Europe%%2FIstanbul"
         "&current=temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,wind_direction_10m,pressure_msl,weather_code"
         "&daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset&hourly=temperature_2m&forecast_days=8"
         % (IKIZCE[0], MALATYA[0], IKIZCE[1], MALATYA[1]))
    out = []
    for d in get(u):
        c, dl, h = d['current'], d['daily'], d['hourly']
        now = c['time'][:13]; i0 = h['time'].index(now + ':00') if now + ':00' in h['time'] else 0
        yarin9 = dl['time'][1] + 'T09:00'; i1 = h['time'].index(yarin9) if yarin9 in h['time'] else i0 + 14
        out.append(dict(simdi=c['temperature_2m'], his=c['apparent_temperature'], nem=c['relative_humidity_2m'], ruzgar=c['wind_speed_10m'],
            yon=c['wind_direction_10m'], basinc=c['pressure_msl'], kod=c['weather_code'], gece_lo=min(h['temperature_2m'][i0:i1 + 1]),
            gunler=[dict(tarih=dl['time'][k], kod=dl['weather_code'][k], hi=dl['temperature_2m_max'][k], lo=dl['temperature_2m_min'][k]) for k in range(1, 8)],
            dogus=dl['sunrise'][1][-5:], batis=dl['sunset'][1][-5:]))
    return out, 'Open-Meteo hava modeli (ECMWF/DWD verileri)'

def metno():
    def sym(s):
        s = s or ''
        for k, v in (('thunder', 95), ('sleet', 68), ('snow', 73), ('rain', 61), ('fog', 45), ('cloudy', 3), ('partlycloudy', 2), ('fair', 1), ('clearsky', 0)):
            if k in s: return v
        return 3
    out = []
    for la, lo in (IKIZCE, MALATYA):
        ts = get(f"https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={la}&lon={lo}")['properties']['timeseries']
        loc = [(dt.datetime.fromisoformat(t['time'].replace('Z', '+00:00')) + dt.timedelta(hours=3), t) for t in ts]
        t0, c = loc[0]; d0 = c['data']['instant']['details']
        bugun = t0.date(); gun = {}
        for tt, t in loc:
            gun.setdefault(tt.date(), []).append((tt.hour, t['data']['instant']['details']['air_temperature'],
                (t['data'].get('next_1_hours') or t['data'].get('next_6_hours') or {}).get('summary', {}).get('symbol_code')))
        gl = []
        for k in range(1, 8):
            g = gun.get(bugun + dt.timedelta(days=k)) or gl[-1]['_g']
            ogle = [x[2] for x in g if 11 <= x[0] <= 15 and x[2]] or [x[2] for x in g if x[2]]
            gl.append(dict(tarih=str(bugun + dt.timedelta(days=k)), kod=sym(ogle[0] if ogle else None), hi=max(x[1] for x in g), lo=min(x[1] for x in g), _g=g))
        gece = [x[1] for tt, t in loc for x in [(0, t['data']['instant']['details']['air_temperature'])] if tt <= dt.datetime.combine(bugun + dt.timedelta(days=1), dt.time(9), tt.tzinfo)]
        s = get(f"https://api.met.no/weatherapi/sunrise/3.0/sun?lat={la}&lon={lo}&date={bugun + dt.timedelta(days=1)}&offset=+03:00")['properties']
        v = d0.get('wind_speed', 0) * 3.6
        his = d0['air_temperature'] if v < 5 else 13.12 + .6215 * d0['air_temperature'] - 11.37 * v ** .16 + .3965 * d0['air_temperature'] * v ** .16
        out.append(dict(simdi=d0['air_temperature'], his=his, nem=d0.get('relative_humidity', 80), ruzgar=v, yon=d0.get('wind_from_direction', 0),
            basinc=d0.get('air_pressure_at_sea_level', 1013), kod=sym((c['data'].get('next_1_hours') or {}).get('summary', {}).get('symbol_code')),
            gece_lo=min(gece), gunler=[{k: x[k] for k in x if k != '_g'} for x in gl], dogus=s['sunrise']['time'][11:16], batis=s['sunset']['time'][11:16]))
    return out, 'MET Norway (met.no) hava modeli'

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cikti', default='/tmp/sablon'); ap.add_argument('--duzelt'); a = ap.parse_args()
    os.makedirs(a.cikti, exist_ok=True)
    veri = None
    for f in (openmeteo, openmeteo, metno, metno):
        try: veri, kaynak = f(); break
        except Exception as e: print('[veri]', f.__name__, 'hata:', e, file=sys.stderr); time.sleep(5)
    if not veri: sys.exit('Hava verisi alınamadı (Open-Meteo ve MET Norway)')
    D = json.load(open(a.duzelt)) if a.duzelt and os.path.exists(a.duzelt) else {}
    ik, ma = veri
    for k, v in D.get('malatya', {}).items():  # MGM düzeltmeleri: gece_lo, yarin_hi, yarin_lo
        if k == 'gece_lo': ma['gece_lo'] = v
        if k == 'yarin_hi': ma['gunler'][0]['hi'] = v
        if k == 'yarin_lo': ma['gunler'][0]['lo'] = v
    if D.get('kaynak'): kaynak = D['kaynak']
    R = round
    simdi = dt.datetime.now(dt.UTC).replace(tzinfo=None) + dt.timedelta(hours=3)
    def kart(x, ad, alt):
        t = tur(x['kod'], x['simdi']); t = 'parcali' if x['kod'] == 2 else t
        gl = []
        for g in x['gunler']:
            d = dt.date.fromisoformat(g['tarih']); gl.append(dict(ad=GKISA[d.weekday()], uzun=GUN[d.weekday()], tarih=f"{d.day} {AY[d.month - 1][:3]}",
                tur=tur(g['kod'], g['hi']), hi=R(g['hi']), lo=R(g['lo'])))
        yi = int((x['yon'] % 360) / 45 + .5) % 8
        return dict(ad=ad, alt=alt, simdi=R(x['simdi']), his=R(x['his']), gece_lo=R(x['gece_lo']), tur=t, durum=DURUM[t], nem=R(x['nem']), ruzgar=R(x['ruzgar']),
                    yon=YON[yi], yondan=YONDAN[yi], yon_derece=R(x['yon']), basinc=R(x['basinc']), gunler=gl)
    I, M = kart(ik, 'İkizce', 'Battalgazi / Malatya'), kart(ma, 'Malatya', 'Merkez')
    uy = D.get('uyari')
    don = min(I['gece_lo'], M['gece_lo']) <= 2
    if uy: banner, cum10 = '⚠️ ' + uy['b1'] + (' • ' + uy['b2'] if uy.get('b2') else ''), uy['ses'] + ' İyi akşamlar!'
    elif don: banner, cum10 = '⚠️ GECE VE SABAH BUZLANMA, DON RİSKİ', 'Gece ve sabah saatlerinde buzlanma ve don riskine dikkat. İyi akşamlar!'
    else: banner, cum10 = '', 'Sıcak tutan giysileri unutmayın. İyi akşamlar!'
    G = I['gunler']
    def ifade(g): return IFADE[g['tur']]
    if G[2]['tur'] == G[3]['tur']: c7 = f"{G[2]['uzun']} ve {G[3]['uzun'].lower()} {ifade(G[2])}."
    else: c7 = f"{G[2]['uzun']} {ifade(G[2])}, {G[3]['uzun'].lower()} {ifade(G[3])}."
    son = G[4:7]
    if son[0]['tur'] == son[1]['tur'] == son[2]['tur']: c8 = f"{son[0]['uzun']}, {son[1]['uzun'].lower()} ve {son[2]['uzun'].lower()} {ifade(son[0])}."
    elif son[1]['tur'] == son[2]['tur']: c8 = f"{son[0]['uzun']} {ifade(son[0])}, {son[1]['uzun'].lower()} ve {son[2]['uzun'].lower()} {ifade(son[1])}."
    else: c8 = f"{son[0]['uzun']} {ifade(son[0])}, {son[1]['uzun'].lower()} {ifade(son[1])}, {son[2]['uzun'].lower()} {ifade(son[2])}."
    enlo = min(g['lo'] for g in son)
    if enlo <= 0: c8 += f" Geceler {sayi(enlo)} dereceye kadar soğuyor."
    yarin_if = {'karyagmur': 'karla karışık yağmurlu', 'kar': 'karlı', 'firtina': 'sağanaklı', 'yagmur': 'yağmurlu'}.get(G[0]['tur'], ifade(G[0]))
    c6_2 = ifade(G[1]).replace('yer yer yağmurlu', 'yağmurlu')
    C = {
     's01': 'İyi akşamlar! İkizce Hizmet Merkezi ile hava durumu.',
     's02': f"Şu an İkizce'de hava {sayi(I['simdi'])} derece, hissedilen {sayi(I['his'])}. Gökyüzü {I['durum'].lower()}.",
     's03': f"Nem yüzde {sayi(I['nem'])}. " + (f"Rüzgâr {I['yondan']}, saatte {sayi(I['ruzgar'])} kilometre hızla esiyor." if I['ruzgar'] >= 2 else 'Rüzgâr neredeyse durgun.')
            + f" Basınç {sayi(I['basinc'])} milibar.",
     's04': f"Yarın gün doğumu saat {saat(ik['dogus'])}, gün batımı saat {saat(ik['batis'])}.",
     's05': f"Bu gece sıcaklık {sayi(I['gece_lo'])} dereceye kadar düşecek. Şimdi önümüzdeki günlere bakalım.",
     's06': f"Yarın {yarin_if}, en yüksek {sayi(G[0]['hi'])} derece. {G[1]['uzun']} {c6_2}.",
     's07': c7, 's08': c8,
     's09': f"Malatya merkezde şu an {sayi(M['simdi'])} derece, yarın en yüksek {sayi(M['gunler'][0]['hi'])} derece.",
     's10': cum10}
    V = dict(tarih=f"{simdi.day} {AY[simdi.month - 1]}", gun=GUN[simdi.weekday()], dogus=ik['dogus'], batis=ik['batis'], ikizce=I, malatya=M, uyari=banner)
    json.dump(V, open(f'{a.cikti}/veri.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(C, open(f'{a.cikti}/cumleler.json', 'w'), ensure_ascii=False, indent=1)
    gun_txt = ' • '.join(f"{g['uzun']} {DURUM[g['tur']].lower()}, {g['hi']}°/{g['lo']}°" for g in G)
    ac = (f"🌙 Bu akşam İkizce ve Malatya'da hava nasıl?\n\n"
          f"🌡 Şu an İkizce'de {I['simdi']}°, hissedilen {I['his']}°. Gökyüzü {I['durum'].lower()}. Bu gece en düşük {I['gece_lo']}°.\n"
          f"💧 Nem %{I['nem']} • 🌬 Rüzgâr {I['yondan']} {I['ruzgar']} km/s • Basınç {I['basinc']} mb\n"
          f"🌅 Yarın gün doğumu {ik['dogus']}, gün batımı {ik['batis']}\n\n"
          f"📅 Önümüzdeki günler (İkizce, en yüksek/en düşük):\n{gun_txt}\n\n"
          f"🏙 Malatya merkez: şu an {M['simdi']}°, hissedilen {M['his']}°; yarın en yüksek {M['gunler'][0]['hi']}°, bu gece en düşük {M['gece_lo']}°\n\n"
          + (f"⚠️ {'Meteoroloji uyarısı' if uy else 'Dikkat'}: {(uy['ses'] if uy else 'Gece ve sabah saatlerinde buzlanma ve don riski var. Sürücüler yavaş ve takip mesafeli; yayalar kaygan zemine dikkat.')}\n\n" if banner else '')
          + f"Kaynak: {kaynak}\n\n❤️ Beğen • 💬 Yorum yap • 📤 Paylaş • 🔖 Kaydet\n\n#İkizce #Malatya #İkizceHizmetMerkezi #havadurumu #malatyahavadurumu\n")
    open(f'{a.cikti}/aciklama.txt', 'w').write(ac)
    print(json.dumps(C, ensure_ascii=False, indent=1)); print(ac)

if __name__ == '__main__':
    main()
