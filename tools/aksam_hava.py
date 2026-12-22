#!/usr/bin/env python3
"""İkizce Hizmet Merkezi — AKŞAM hava durumu Reels'i (19.30 Telegram onayı; İstanbul).

Biçim (kullanıcı onayı, 21 Aralık 2026): "bu gece -> yarın gün boyu", tek sürekli gökyüzü, akan saat ve
zaman çizgisi; 4 sahne: giriş / BU GECE / UYARI (ya da GÜNÜN NOTU) / YARIN GÜN BOYU (saat saat sıcaklık
eğrisi + değerlendirme + bilgi kutucukları). Ses: Microsoft Ahmet, TV hava durumu sunucusu tonu
(rate +6%, pitch +3Hz). Sonunda tools/kapanis.mp4 reklam kartı.

Veri: Open-Meteo ECMWF (İkizce + Malatya merkez). Meteoroloji (MGM / 13. Bölge) rakamları ve uyarısı
--duzelt JSON ile verilir (bkz. tools/AKSAM.md). Kullanım:
  python3 tools/aksam_hava.py --cikti /tmp/aksam [--duzelt duzelt.json] [--sadece-kare] [--tarih YYYY-MM-DD]
"""
import argparse, datetime as dt, json, math, os, subprocess, sys, time, urllib.request
from pathlib import Path
import numpy as np
import cairocffi as cairo
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gunluk as G
from gunluk import W, H, FPS, text, fit, rrect, cloud, ease, back, WHITE, RED2, NAVY2, GOLD, sayi

IKIZCE = (38.295, 38.197); MALATYA = (38.3552, 38.3095)
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
AYK = ["OCA", "ŞUB", "MAR", "NİS", "MAY", "HAZ", "TEM", "AĞU", "EYL", "EKİ", "KAS", "ARA"]

# ================================================================== veri
def _get(url):
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=40) as r: return json.load(r)
        except Exception:
            if k == 4: raise
            time.sleep(6 * (k + 1))

def fetch(day):
    end = day + dt.timedelta(days=2)
    base = ("https://api.open-meteo.com/v1/forecast?latitude=%s,%s&longitude=%s,%s&timezone=Europe%%2FIstanbul"
            "&start_date=%s&end_date=%s" % (IKIZCE[0], MALATYA[0], IKIZCE[1], MALATYA[1], day, end))
    e = _get(base + "&models=ecmwf_ifs025&hourly=temperature_2m,apparent_temperature,weather_code,precipitation,"
                    "snowfall,cloud_cover,wind_speed_10m&daily=sunrise,sunset")
    try:
        b = _get(base + "&hourly=precipitation_probability,visibility,weather_code")
    except Exception:
        b = None
    return e, b

def build(day, duzelt):
    e, b = fetch(day)
    def nz(x, d=0.0): return d if x is None else x
    P = {}
    for key, d, bb in (("ikizce", e[0], b[0] if b else None), ("malatya", e[1], b[1] if b else None)):
        h = d["hourly"]
        hr = lambda name, i: nz(h[name][i]) if i < len(h[name]) else 0.0
        night = range(21, 24 + 9); dayr = range(24 + 6, 24 + 22); full = range(21, 24 + 22)
        prob = [nz(bb["hourly"]["precipitation_probability"][i]) for i in dayr] if bb else [0]
        vis = [bb["hourly"]["visibility"][i] for i in range(24 + 4, 24 + 11)] if bb else []
        vis = [v for v in vis if v is not None]
        codes_n = [int(hr("weather_code", i)) for i in night]; codes_d = [int(hr("weather_code", i)) for i in dayr]
        P[key] = dict(
            gece_lo=round(min(hr("temperature_2m", i) for i in night)),
            gece_his=round(min(hr("apparent_temperature", i) for i in night)),
            yarin_hi=round(max(hr("temperature_2m", i) for i in dayr)),
            yarin_lo=round(min(hr("temperature_2m", i) for i in full)),
            yagis_mm=round(sum(hr("precipitation", i) for i in dayr), 1),
            gece_yagis_mm=round(sum(hr("precipitation", i) for i in night), 1),
            kar_cm=round(sum(hr("snowfall", i) for i in full), 1),
            ruzgar=round(max(hr("wind_speed_10m", i) for i in full)),
            bulut_gece=round(np.mean([hr("cloud_cover", i) for i in night])),
            bulut_gun=round(np.mean([hr("cloud_cover", i) for i in dayr])),
            olasilik=int(max(prob)), gorus_min=(min(vis) if vis else None),
            sis=any(c in (45, 48) for c in codes_n + codes_d[:4]) or (bool(vis) and min(vis) < 2000),
            kod_gece=max(codes_n, key=lambda c: (G.kind_of(c) in ("kar", "yagmur"), c)),
            kod_gun=max(codes_d, key=lambda c: (G.kind_of(c) in ("kar", "yagmur"), c)),
            aksam21=round(hr("temperature_2m", 24 + 21)),
        )
        if key == "ikizce":
            P["saatlik"] = dict(sicaklik=[nz(x) for x in h["temperature_2m"]], bulut=[nz(x) for x in h["cloud_cover"]],
                                yagis=[nz(x) for x in h["precipitation"]], kar=[nz(x) for x in h["snowfall"]],
                                kod=[int(nz(x)) for x in h["weather_code"]])
            def hh(s): t = dt.datetime.fromisoformat(s); return (t.date() - day).days * 24 + t.hour + t.minute / 60
            P["gunes"] = dict(dogus0=hh(d["daily"]["sunrise"][0]), batis0=hh(d["daily"]["sunset"][0]),
                              dogus1=hh(d["daily"]["sunrise"][1]), batis1=hh(d["daily"]["sunset"][1]))
    # MGM düzeltmeleri
    for k in ("ikizce", "malatya"):
        P[k].update((duzelt or {}).get(k, {}))
    P["uyari"] = (duzelt or {}).get("uyari")
    P["kaynak"] = (duzelt or {}).get("kaynak", "ECMWF hava modeli (Open-Meteo)")
    return P

def gok(kod, bulut, yagis=0, kar=0):
    k = G.kind_of(kod)
    if kar >= 0.3 or k == "kar": return "karli"
    if yagis >= 1 or k == "yagmur": return "yagmurlu"
    if k == "sis": return "sisli"
    if bulut >= 75: return "kapali"
    if bulut >= 30: return "parcali"
    return "acik"
GOK_TXT = {"acik": ("Açık", "açık"), "parcali": ("Parçalı bulutlu", "parçalı bulutlu"), "kapali": ("Bulutlu", "bulutlu"),
           "sisli": ("Sisli", "sisli"), "yagmurlu": ("Yağmurlu", "yağmurlu"), "karli": ("Karlı", "karlı")}

def baskin_kosul(P):
    """Bu gece (21.00) -> yarın akşam (21.00) saat saat: güneşli/açık, parçalı, bulutlu, sisli, yağmurlu, karlı.
    Yağış/kar en az 3 saat sürüyorsa o baskın sayılır; yoksa saat çoğunluğu (kullanıcı isteği, 22 Aralık 2026)."""
    sh = P["saatlik"]; say = {}
    for i in range(21, 46):
        if i >= len(sh["kod"]): break
        k = G.kind_of(int(sh["kod"][i])); cc = sh["bulut"][i] or 0
        if (sh["kar"][i] or 0) > 0 or k == "kar": kk = "karli"
        elif (sh["yagis"][i] or 0) >= 0.2 or k == "yagmur": kk = "yagmurlu"
        elif k == "sis": kk = "sisli"
        elif cc >= 75: kk = "kapali"
        elif cc >= 30: kk = "parcali"
        else: kk = "acik"
        say[kk] = say.get(kk, 0) + 1
    for kk in ("karli", "yagmurlu"):
        if say.get(kk, 0) >= 3: return kk, say
    return max(say, key=say.get), say

def derece(n):
    n = int(round(n)); return ("eksi " + sayi(-n)) if n < 0 else sayi(n)

def plan(day, P, kisa=False):
    ik, ma = P["ikizce"], P["malatya"]
    y = day + dt.timedelta(days=1)
    gg = gok(ik["kod_gece"], ik["bulut_gece"], ik["gece_yagis_mm"], ik["kar_cm"])
    gy = gok(ik["kod_gun"], ik["bulut_gun"], ik["yagis_mm"], ik["kar_cm"])
    baskin, say = baskin_kosul(P)
    # --- uyarı (MGM verilmişse o, yoksa veriden)
    u = P.get("uyari")
    if not u:
        if ik["kar_cm"] >= 1 or ma["kar_cm"] >= 1:
            u = dict(b1="KAR YAĞIŞI", b2="YOLLARDA KAYGAN ZEMİN", tur="kar",
                     ses="Kar yağışı bekleniyor! Sürücülerimiz kış lastiği ve zincir bulundursun, yayalar kaygan zemine dikkat etsin.")
        elif max(ik["yagis_mm"], ma["yagis_mm"]) >= 10:
            u = dict(b1="KUVVETLİ YAĞIŞ", b2="SEL VE SU BASKINI RİSKİ", tur="yagmur",
                     ses="Kuvvetli yağış bekleniyor! Su baskınlarına karşı dikkatli olun, şemsiyenizi yanınıza almayı unutmayın.")
        elif max(ik["ruzgar"], ma["ruzgar"]) >= 40:
            u = dict(b1="KUVVETLİ RÜZGÂR", b2="ÇATI UÇMASINA DİKKAT", tur="ruzgar",
                     ses="Rüzgâr kuvvetli esecek! Çatı uçması ve devrilmelere karşı dikkatli olun.")
        elif min(ik["gece_lo"], ma["gece_lo"]) <= 0:
            sis = ik["sis"] or ma["sis"]
            u = dict(b1="BUZLANMA  •  DON", b2="PUS VE YER YER SİS" if sis else "GECE VE SABAH AYAZ", tur="buz",
                     ses="Gece ve sabah saatlerinde buzlanma ve don bekleniyor" + (", yer yer pus ve sis de görülebilir" if sis else "") +
                         ". Sürücülerimiz, lütfen yavaş ve dikkatli olun.")
        elif max(ik["yarin_hi"], ma["yarin_hi"]) >= 35:
            u = dict(b1="AŞIRI SICAK", b2="ÖĞLE SAATLERİNE DİKKAT", tur="sicak",
                     ses="Sıcaklar bastırıyor! Öğle saatlerinde doğrudan güneşten kaçının, bol su için.")
    if u: u.setdefault("tur", "buz")
    tavsiye = {"kar": [("Sürücüler", "Zincir, kış lastiği"), ("Yayalar", "Kaygan zemine dikkat")],
               "yagmur": [("Sürücüler", "Islak yola dikkat"), ("Herkes", "Şemsiyenizi alın")],
               "ruzgar": [("Dikkat", "Çatı ve tabelalar"), ("Herkes", "Ağaç altında durmayın")],
               "buz": [("Sürücüler", "Yavaş, takip mesafeli"), ("Yayalar", "Kaygan zemine dikkat")],
               "sicak": [("Öğle saatleri", "Güneşe çıkmayın"), ("Herkes", "Bol su için")]}
    if u: u["kutular"] = u.get("kutular") or tavsiye.get(u["tur"], tavsiye["buz"])
    # --- yarın değerlendirmesi
    kuru = ik["yagis_mm"] < 0.5 and ik["kar_cm"] < 0.3
    hi = ik["yarin_hi"]
    if gy == "karli": hukum = "KARLI BİR GÜN"
    elif gy == "yagmurlu": hukum = "YAĞIŞLI BİR GÜN"
    elif hi <= 8: hukum = "SOĞUK AMA KURU BİR GÜN"
    elif hi <= 16: hukum = "SERİN VE KURU BİR GÜN"
    elif hi <= 26: hukum = "ILIK VE GÜZEL BİR GÜN" if gy in ("acik", "parcali") else "ILIK BİR GÜN"
    else: hukum = "SICAK BİR GÜN"
    if ik["kar_cm"] >= 0.3: yag_val = f"{ik['kar_cm']:g} cm kar"
    elif not kuru: yag_val = f"%{ik['olasilik']}" if ik["olasilik"] else f"{ik['yagis_mm']:g} mm"
    else: yag_val = "Yok"
    rz = max(ik["ruzgar"], ma["ruzgar"]); rz_val = "Hafif" if rz < 20 else ("Orta" if rz < 40 else "Kuvvetli")
    if ik["aksam21"] <= 1: kuyruk = ("Hava kararınca ayaz geri dönüyor", "Akşam saatlerinde ise ayaz yeniden geri dönüyor.")
    elif gy in ("yagmurlu", "karli"): kuyruk = ("Akşam saatlerinde yağışa dikkat", "Akşam saatlerinde yağışlara karşı hazırlıklı olun.")
    elif hi - ik["aksam21"] >= 6: kuyruk = ("Akşam serinliğine dikkat", "Akşam saatlerinde ise hava belirgin şekilde serinliyor.")
    else: kuyruk = ("Akşam hava sakin", "Akşam saatlerinde hava sakin seyredecek.")
    kapanis = "Sıkı giyinmeyi unutmayın, sıcak kalın!" if hi <= 12 else ("Bol su için, serin kalın!" if hi >= 30 else "Hepinize güzel bir gün dileriz!")

    gece_ses = {"acik": "Bu gece gökyüzü açık", "parcali": "Bu gece gökyüzü parçalı bulutlu", "kapali": "Bu gece gökyüzü bulutlu",
                "sisli": "Bu gece yer yer sis var", "yagmurlu": "Bu gece yağmur bekleniyor", "karli": "Bu gece kar yağışı bekleniyor"}[gg]
    if ik["gece_lo"] <= 1 and gg in ("acik", "parcali"): gece_ses += ", ancak ayaz kendini iyice hissettirecek"
    gun_ses = {"acik": "Gün boyu açık ve güneşli", "parcali": "Gün boyu parçalı bulutlu", "kapali": "Gün boyu bulutlu",
               "sisli": "Sisle başlayan", "yagmurlu": "Gün boyu yağışlı", "karli": "Gün boyu karlı"}[gy]
    rz_ses = {"Hafif": "rüzgâr da hafif esecek", "Orta": "rüzgâr orta kuvvette esecek", "Kuvvetli": "rüzgâr kuvvetli esecek"}[rz_val]
    acilis = "güzel haber: yağış yok!" if kuru else ("dikkat, kar yağışı var!" if gy == "karli" else "şemsiyeleri hazırlayın, yağış var!")
    lines = [
        f"İyi akşamlar, İkizce Hizmet Merkezi hava durumuna hoş geldiniz! Bu gece, {day.day} {AYLAR[day.month-1]} {GUNLER[day.weekday()]}, "
        f"ve yarın, {y.day} {AYLAR[y.month-1]} {GUNLER[y.weekday()]}; İkizce ve Malatya merkezde hava nasıl olacak, birlikte bakalım. "
        + {"acik": "Genel tabloda açık bir gökyüzü hâkim.", "parcali": "Genel tabloda parçalı bulutlu bir hava hâkim.",
           "kapali": "Genel tabloda bulutlu bir hava hâkim.", "sisli": "Genel tabloda sisli bir hava hâkim.",
           "yagmurlu": "Genel tabloda yağışlı bir hava hâkim.", "karli": "Genel tabloda karlı bir hava hâkim."}[baskin],
        f"{gece_ses}. İkizce'de termometreler {derece(ik['gece_lo'])} dereceyi gösterecek, hissedilen sıcaklık ise {derece(ik['gece_his'])}. "
        + (f"Malatya merkezde de {derece(ma['gece_lo'])} derece bekleniyor." if ma["gece_lo"] == ik["gece_lo"] else f"Malatya merkezde ise {derece(ma['gece_lo'])} derece bekleniyor."),
        ("Ve önemli bir uyarı! " + (u["ses"] if not u["ses"].startswith("Meteoroloji") else u["ses"])) if u else
        ("Bu gece ve yarın için Meteoroloji'den kayda değer bir uyarı yok. Yine de sabah ve akşam serinliğine dikkat edin." if hi <= 18 else
         "Bu gece ve yarın için Meteoroloji'den kayda değer bir uyarı yok, hava sakin seyredecek."),
        f"Yarına gelince, {acilis} {gun_ses} bir hava bizi bekliyor, {rz_ses}. "
        f"İkizce'de sıcaklık {derece(ik['yarin_lo'])} dereceden {derece(hi)} dereceye kadar çıkacak, Malatya merkezde en yüksek {derece(ma['yarin_hi'])} derece. "
        f"{kuyruk[1]} {kapanis}",
    ]
    if kisa:  # ~50 sn'lik sürüm (kapanış kartı dahil): kısa, yoğun seslendirme
        tav = {"buz": "Sürücüler, yavaş ve dikkatli olun!", "kar": "Sürücüler, zincir ve kış lastiğini unutmayın!",
               "yagmur": "Şemsiyenizi yanınıza alın!", "ruzgar": "Çatı ve tabelalara dikkat!", "sicak": "Öğle güneşinden kaçının!"}
        if u:
            par = [G.tr_lower(x.strip()) for x in u["b1"].split("•")]
            if u.get("b2"): ad = ", ".join(par) + (", " if " VE " in u["b2"] else " ve ") + G.tr_lower(u["b2"])
            else: ad = ", ".join(par[:-1]) + " ve " + par[-1] if len(par) > 1 else par[0]
        gk = {"acik": "açık", "parcali": "parçalı bulutlu", "kapali": "bulutlu", "sisli": "sisli", "yagmurlu": "yağmurlu", "karli": "karlı"}
        lines = [
            f"İyi akşamlar! Bu gece {day.day} {AYLAR[day.month-1]} {GUNLER[day.weekday()]}, yarın {y.day} {AYLAR[y.month-1]} {GUNLER[y.weekday()]}. "
            "İkizce ve Malatya merkez.",
            f"Bu gece gökyüzü {gk[gg]}" + (" ve ayazlı" if ik["gece_lo"] <= 1 and gg in ("acik", "parcali") else "") +
            f". İkizce'de {derece(ik['gece_lo'])} derece, hissedilen {derece(ik['gece_his'])}. Malatya merkezde {derece(ma['gece_lo'])}.",
            (f"Meteoroloji'den {ad} uyarısı var. {tav.get(u['tur'], tav['buz'])}" if u else "Meteoroloji'den kayda değer bir uyarı yok."),
            f"Yarın {'yağış yok, ' if kuru else ''}{GOK_TXT[gy][1]}. İkizce'de {derece(ik['yarin_lo'])} ile {derece(hi)} derece arası, "
            f"Malatya merkezde en yüksek {derece(ma['yarin_hi'])}. " + ("Sıkı giyinin!" if hi <= 12 else ("Bol su için!" if hi >= 30 else "İyi günler!")),
        ]
    tarih_txt = f"{day.day} {AYLAR[day.month-1]} akşamı  →  {y.day} {AYLAR[y.month-1]} akşamı"
    ds = f"{day.day}-{y.day} {AYK[y.month-1]}" if day.month == y.month else f"{day.day} {AYK[day.month-1]}-{y.day} {AYK[y.month-1]}"
    gece_k = {"acik": "AÇIK", "parcali": "PARÇALI BULUTLU", "kapali": "BULUTLU", "sisli": "SİSLİ", "yagmurlu": "YAĞMURLU", "karli": "KARLI"}
    ticker = (f"BU GECE {gece_k[gg]}" + (" VE AYAZ" if ik["gece_lo"] <= 0 else "") + "  •  "
              + (f"{u['b1'].replace('  •  ', ', ')} UYARISI  •  " if u else "")
              + f"YARIN {hukum.replace(' BİR GÜN', '')}  •  İKİZCE EN YÜKSEK {hi}°, MALATYA MERKEZ {ma['yarin_hi']}°  •  ")
    em = {"acik": "🌌", "parcali": "⛅", "kapali": "☁️", "sisli": "🌫️", "yagmurlu": "🌧️", "karli": "❄️"}
    caption = (f"🌙 Bu gece ve yarın İkizce ve Malatya'da hava nasıl olacak?\n\n"
               f"{em[gg]} Bu gece: {GOK_TXT[gg][0]}. İkizce'de {ik['gece_lo']}°, hissedilen {ik['gece_his']}°. Malatya merkezde {ma['gece_lo']}°.\n\n"
               + (f"⚠️ Uyarı: {G.tr_cap(u['b1'].replace('  •  ', ', '))}"
                  + (f", {G.tr_lower(u['b2'])}" if u.get('b2') else "") + f". {u['kutular'][0][0]}: {G.tr_lower(u['kutular'][0][1])}; {G.tr_lower(u['kutular'][1][0])}: {G.tr_lower(u['kutular'][1][1])}.\n\n" if u else "")
               + f"📊 Yarın gün boyu: {G.tr_cap(hukum)}! {GOK_TXT[gy][0]}, yağış: {yag_val.lower()}, rüzgâr {rz_val.lower()}. "
               f"İkizce'de sıcaklık {ik['yarin_lo']}°'den {hi}°'ye çıkacak, Malatya merkezde en yüksek {ma['yarin_hi']}°. {kuyruk[0]}.\n\n"
               f"Kaynak: {P['kaynak']}\n\n❤️ Beğen • 💬 Yorum yap • 📤 Paylaş • 🔖 Kaydet\n\n"
               "#İkizce #Malatya #İkizceHizmetMerkezi #havadurumu #malatyahavadurumu")
    giris = dict(gece=f"{day.day} {AYLAR[day.month-1]} {GUNLER[day.weekday()]}", yarin=f"{y.day} {AYLAR[y.month-1]} {GUNLER[y.weekday()]}")
    return dict(baskin=baskin, saat_sayim=say, giris=giris, lines=lines, uyari=u, hi_=hi, hukum=hukum, yag_val=yag_val, rz_val=rz_val, gok_gece=gg, gok_gun=gy, kuyruk=kuyruk[0],
                tarih_txt=tarih_txt, date_short=ds, ticker=ticker, caption=caption, ik=ik, ma=ma)

# ================================================================== çizim
RNG = np.random.default_rng(7)
STARS = RNG.random((140, 3)); FOG = RNG.random((6, 2)); DROPS = RNG.random((160, 3))
HILLS = [(0.0, 1380), (0.18, 1330), (0.35, 1360), (0.55, 1300), (0.75, 1345), (1.0, 1320)]
BLD = [(60, 140, 200), (230, 120, 250), (380, 150, 210), (560, 130, 270), (720, 140, 230), (890, 150, 260)]
WIN = RNG.random((len(BLD), 40))
NIGHT = ((0.03, 0.05, 0.16), (0.10, 0.14, 0.32)); DUSK = ((0.10, 0.12, 0.30), (0.80, 0.42, 0.35))
DAWN = ((0.20, 0.26, 0.48), (0.92, 0.62, 0.50)); MORN = ((0.42, 0.56, 0.74), (0.80, 0.84, 0.88))
NOON = ((0.16, 0.45, 0.82), (0.62, 0.80, 0.95)); GOLDH = ((0.26, 0.38, 0.68), (0.95, 0.62, 0.42))
DAYC = ((0.20, 0.48, 0.82), (0.66, 0.82, 0.95))

def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))

class Sahne:
    def __init__(s, P, Pl):
        s.P, s.Pl = P, Pl; g = P["gunes"]
        s.sr0, s.ss0, s.sr1, s.ss1 = g["dogus0"], g["batis0"], g["dogus1"] + 24 - 24, g["batis1"]
        sr1, ss1, ss0 = s.sr1, s.ss1, s.ss0
        k = [(ss0 - 2.0, DAYC), (ss0 - 0.3, GOLDH), (ss0 + 0.5, DUSK), (ss0 + 1.6, NIGHT), (sr1 - 1.2, NIGHT), (sr1 + 0.2, DAWN),
             (sr1 + 1.8, MORN), ((sr1 + ss1) / 2, NOON), (ss1 - 0.8, GOLDH), (ss1 + 0.4, DUSK), (ss1 + 1.6, NIGHT), (80, NIGHT)]
        s.SKY = sorted(k, key=lambda x: x[0])
        sh = P["saatlik"]; s.T, s.C, s.R, s.S, s.K = sh["sicaklik"], sh["bulut"], sh["yagis"], sh["kar"], sh["kod"]
        s.HOURS = [(19.0, 21.0), (21.0, sr1 - 3.0), (sr1 - 3.0, sr1), (sr1, 43.5)]
        s.STOPS = [("BU GECE", 21.0), ("YARIN GÜN BOYU", sr1)]
        u = Pl["uyari"]; s.sis = bool(u and "SİS" in (u.get("b1", "") + u.get("b2", ""))) or P["ikizce"]["sis"]
    def at(s, arr, h):
        i = int(max(0, min(len(arr) - 2, math.floor(h)))); k = max(0, min(1, h - i)); return arr[i] * (1 - k) + arr[i + 1] * k
    def sky_at(s, h):
        for (h0, c0), (h1, c1) in zip(s.SKY, s.SKY[1:]):
            if h0 <= h <= h1:
                k = (h - h0) / max(1e-6, h1 - h0); k = k * k * (3 - 2 * k)
                return lerp(c0[0], c1[0], k), lerp(c0[1], c1[1], k)
        return NIGHT
    def bg(s, c, h, t):
        top, bot = s.sky_at(h); dk0 = max(0, min(1, 1 - sum(top) / 0.9))
        cc = s.at(s.C, h) / 100; grey = 0.55 * max(0, cc - 0.55) / 0.45
        top = lerp(top, (0.38, 0.40, 0.45) if dk0 < 0.5 else (0.08, 0.09, 0.12), grey); bot = lerp(bot, (0.55, 0.57, 0.6) if dk0 < 0.5 else (0.12, 0.13, 0.16), grey)
        g = cairo.LinearGradient(0, 0, 0, 1400); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.paint()
        dk = max(0, min(1, 1 - sum(top) / 0.9)); clear = 1 - min(1, cc * 1.1)
        if dk > 0.05 and clear > 0.05:
            for sx, sy, ss in STARS:
                tw = 0.5 + 0.5 * math.sin(t * (2 + ss * 3) + sx * 20)
                c.set_source_rgba(1, 1, 1, dk * clear * (0.25 + 0.6 * ss) * tw); c.arc(sx * W, sy * 1150, 1 + ss * 2.2, 0, 2 * math.pi); c.fill()
        if s.sr1 - 0.2 < h < s.ss1 + 0.2:
            k = (h - s.sr1 + 0.2) / (s.ss1 - s.sr1 + 0.4); x = 80 + k * (W - 160); y = 1250 - math.sin(k * math.pi) * 820
            a = max(0.25, clear)
            for r, al in [(190, 0.07), (120, 0.12)]:
                c.set_source_rgba(1, 0.85, 0.5, al * a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(1.0, 0.86, 0.45, a); c.arc(x, y, 70, 0, 2 * math.pi); c.fill()
        for (a0, a1) in [(s.ss0 + 0.3, s.sr1 + 0.5), (s.ss1 + 0.5, s.ss1 + 13)]:
            if a0 < h < a1:
                k = (h - a0) / (a1 - a0); x = 120 + k * (W - 240); y = 1150 - math.sin(k * math.pi) * 760
                al = min(1, (h - a0) / 1.0, (a1 - h) / 1.0) * max(dk, 0.3) * max(0.15, clear)
                c.set_source_rgba(0.95, 0.95, 1, 0.08 * al); c.arc(x, y, 150, 0, 2 * math.pi); c.fill()
                c.set_source_rgba(0.97, 0.96, 0.9, al); c.arc(x, y, 62, 0, 2 * math.pi); c.fill()
                c.set_source_rgba(0.82, 0.82, 0.8, al * 0.6)
                for dx, dy, r in [(-18, -12, 12), (15, 10, 9), (5, -25, 6)]: c.arc(x + dx, y + dy, r, 0, 2 * math.pi); c.fill()
        # bulutlar: saatlik bulutluluğa göre
        n = int(round(cc * 7))
        if n > 0:
            col = lerp((0.95, 0.96, 0.99), (0.55, 0.58, 0.65), max(dk, grey))
            spots = [(200, 520, 120), (760, 430, 150), (520, 700, 100), (950, 760, 90), (80, 300, 140), (640, 250, 130), (380, 420, 110)]
            for i, (cx, cy, sc) in enumerate(spots[:n]):
                x = (cx + t * (14 + i * 5)) % (W + 400) - 200
                cloud(c, x, cy, sc, col, 0.85 if dk < 0.5 else 0.6)
        # tepeler + TOKİ silüeti
        c.set_source_rgb(*lerp(lerp((0.30, 0.36, 0.30), (0.05, 0.07, 0.12), dk), (0.6, 0.65, 0.7), 0.25)); c.move_to(0, H)
        for fx, y in HILLS: c.line_to(fx * W, y - 20)
        c.line_to(W, H); c.close_path(); c.fill()
        bcol = lerp((0.36, 0.40, 0.48), (0.04, 0.05, 0.10), dk)
        snowy = s.at(s.S, h) > 0 or sum(s.S[int(max(0, h - 12)):int(h) + 1]) >= 0.5
        for j, (x, w, hh) in enumerate(BLD):
            hh = hh * 0.5; y0 = 1480 - hh; c.set_source_rgb(*bcol); c.rectangle(x, y0, w, hh + 600); c.fill()
            if snowy: c.set_source_rgba(0.95, 0.97, 1, 0.9); c.rectangle(x - 4, y0 - 8, w + 8, 10); c.fill()
            for r in range(int(hh // 34)):
                for q in range(int(w // 32)):
                    v = WIN[j][(r * 5 + q) % 40]; on = dk * (v > 0.35) * (0.6 + 0.4 * math.sin(t * 0.3 + v * 30) ** 2)
                    if on > 0.05: c.set_source_rgba(1, 0.82, 0.45, on); c.rectangle(x + 10 + q * 32, y0 + 14 + r * 34, 16, 18); c.fill()
        ground = (0.9, 0.93, 0.97) if snowy else (0.42, 0.46, 0.40)
        c.set_source_rgb(*lerp(ground, (0.06, 0.08, 0.12) if not snowy else (0.45, 0.5, 0.6), dk)); c.rectangle(0, 1480, W, H - 1480); c.fill()
        tmp = s.at(s.T, h); fr = max(0, min(1, (1.5 - tmp) / 2))
        if fr > 0 and not snowy:
            c.set_source_rgba(0.85, 0.93, 1, 0.55 * fr); c.rectangle(0, 1480, W, 14); c.fill()
            for i in range(60):
                x = (i * 97.3) % W; y = 1488 + (i * 13) % 40
                c.set_source_rgba(1, 1, 1, fr * (0.4 + 0.4 * math.sin(t * 3 + i))); c.arc(x, y, 2.5, 0, 2 * math.pi); c.fill()
        # yağış
        pr = s.at(s.R, h); kar = s.at(s.S, h) > 0 or (pr > 0 and tmp < 1)
        if pr > 0.05:
            n = int(min(160, 40 + pr * 60))
            for fx, fy, fs in DROPS[:n]:
                if kar:
                    x = (fx * W + math.sin(t * 0.8 + fs * 6) * 25) % W; y = (fy * 1500 + t * (60 + fs * 90)) % 1500
                    c.set_source_rgba(1, 1, 1, 0.35 + fs * 0.4); c.arc(x, y, 2.5 + fs * 4, 0, 2 * math.pi); c.fill()
                else:
                    x = (fx * W - t * 60) % W; y = (fy * 1500 + t * (900 + fs * 500)) % 1500
                    c.set_source_rgba(0.75, 0.85, 1, 0.35 + fs * 0.3); c.set_line_width(2.5); c.move_to(x, y); c.line_to(x - 8, y + 34); c.stroke()
        # pus / sis
        fg = 0
        if s.sis and s.sr1 - 5 <= h <= s.sr1 + 2.5: fg = math.sin((h - (s.sr1 - 5)) / 7.5 * math.pi) ** 0.7
        if G.kind_of(int(s.at(s.K, h))) == "sis": fg = max(fg, 0.8)
        if fg > 0:
            for i, (fx, fy) in enumerate(FOG):
                y = 1050 + fy * 420; x = (fx * W + t * (25 + i * 8)) % (W + 900) - 450
                c.save(); c.scale(1, 0.35)
                g2 = cairo.RadialGradient(x, y / 0.35, 0, x, y / 0.35, 520)
                g2.add_color_stop_rgba(0, 0.9, 0.92, 0.95, 0.55 * fg); g2.add_color_stop_rgba(1, 0.9, 0.92, 0.95, 0)
                c.set_source(g2); c.paint(); c.restore()
            c.set_source_rgba(0.88, 0.9, 0.93, 0.18 * fg); c.paint()

    def timeline(s, c, h, a=1):
        y = 362; x0, x1 = 80, W - 80
        X = lambda hh: x0 + (hh - 20) / (43 - 20) * (x1 - x0)
        c.set_source_rgba(*NAVY2, 0.82 * a); rrect(c, 40, y - 30, W - 80, 128, 26); c.fill()
        c.set_source_rgba(1, 1, 1, 0.25 * a); c.set_line_width(6); c.move_to(x0, y + 10); c.line_to(x1, y + 10); c.stroke()
        hx = X(max(20, min(43, h)))
        g = cairo.LinearGradient(x0, 0, hx, 0); g.add_color_stop_rgba(0, *GOLD, a); g.add_color_stop_rgba(1, 1, 0.4, 0.3, a)
        c.set_source(g); c.move_to(x0, y + 10); c.line_to(hx, y + 10); c.stroke()
        for name, sh in s.STOPS:
            x = X(sh); act = h >= sh - 0.3
            c.set_source_rgba(*(GOLD if act else (0.7, 0.72, 0.78)), a); c.arc(x, y + 10, 11, 0, 2 * math.pi); c.fill()
            text(c, name, max(130, min(W - 170, x)), y + 64, 30, WHITE if act else (0.7, 0.72, 0.78), align="center", alpha=a)
        hh = int(h) % 24; mm = int((h % 1) * 60) // 10 * 10
        c.set_source_rgba(1, 1, 1, a); c.arc(hx, y + 10, 17, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*RED2, a); c.arc(hx, y + 10, 10, 0, 2 * math.pi); c.fill()
        bx = max(110, min(W - 110, hx))
        c.set_source_rgba(*RED2, a); rrect(c, bx - 70, y - 72, 140, 50, 12); c.fill()
        text(c, f"{hh:02d}:{mm:02d}", bx, y - 34, 34, WHITE, align="center", alpha=a)

def moon(c, x, y, r, t, a=1):
    for rr, al in [(r * 2.4, 0.06), (r * 1.6, 0.1)]:
        c.set_source_rgba(0.9, 0.92, 1, al * a * (0.8 + 0.2 * math.sin(t * 2))); c.arc(x, y, rr, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.97, 0.96, 0.88, a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.82, 0.82, 0.78, 0.6 * a)
    for dx, dy, q in [(-0.3, -0.2, 0.2), (0.25, 0.18, 0.15), (0.08, -0.42, 0.1)]: c.arc(x + dx * r, y + dy * r, q * r, 0, 2 * math.pi); c.fill()

def anim_icon(c, kind, x, y, s, t, night=False, a=1):
    """Koşula göre hareketli simge: güneş ışınları döner/nabız, ay parlar + yıldız kırpar, bulut süzülür, yağmur/kar düşer, sis dalgalanır."""
    c.save(); c.push_group()
    bob = math.sin(t * 2.2) * 0.05 * s
    if kind in ("acik", "parcali"):
        if night:
            moon(c, x - (0.2 * s if kind == "parcali" else 0), y - 0.15 * s + bob, 0.42 * s, t)
            for i in range(4):
                tw = 0.5 + 0.5 * math.sin(t * 4 + i * 1.7); sx = x + math.cos(i * 1.9) * 0.95 * s; sy = y + math.sin(i * 1.9) * 0.7 * s - 0.2 * s
                c.set_source_rgba(1, 1, 1, tw); c.arc(sx, sy, 0.05 * s + tw * 0.03 * s, 0, 2 * math.pi); c.fill()
        else:
            sc = 1 + 0.06 * math.sin(t * 3)
            G.sun(c, x - (0.3 * s if kind == "parcali" else 0), y - (0.25 * s if kind == "parcali" else 0), s * sc * (0.85 if kind == "parcali" else 1.1), t * 0.8)
        if kind == "parcali":
            G.cloud(c, x + 0.2 * s + math.sin(t * 0.9) * 0.18 * s, y + 0.15 * s, s * 0.72, (0.62, 0.66, 0.76) if night else (0.95, 0.96, 0.99))
    elif kind == "sisli":
        G.cloud(c, x + math.sin(t) * 0.1 * s, y - 0.15 * s, s * 0.8, (0.7, 0.74, 0.82))
        c.set_line_width(0.1 * s); c.set_line_cap(1)
        for k in range(3):
            dx = math.sin(t * 1.5 + k) * 0.2 * s
            c.set_source_rgba(0.85, 0.88, 0.93, 0.9 - k * 0.2); c.move_to(x - 0.8 * s + dx, y + 0.5 * s + k * 0.22 * s); c.line_to(x + 0.8 * s + dx, y + 0.5 * s + k * 0.22 * s); c.stroke()
    else:
        dark = night or kind != "kapali"
        G.cloud(c, x - 0.25 * s + math.sin(t * 0.8) * 0.08 * s, y - 0.15 * s + bob, s * 0.6, (0.6, 0.64, 0.72) if dark else (0.75, 0.8, 0.9))
        G.cloud(c, x + 0.15 * s - math.sin(t * 0.8) * 0.08 * s, y + 0.1 * s, s * 0.8, (0.48, 0.52, 0.62) if dark else (0.92, 0.94, 0.98))
        if kind in ("yagmurlu", "karli"):
            for i in range(5):
                ph = (t * (0.9 if kind == "karli" else 1.6) + i * 0.21) % 1; dx = (i - 2) * 0.28 * s; yy = y + 0.45 * s + ph * 0.6 * s
                if kind == "karli":
                    c.set_source_rgba(1, 1, 1, 1 - ph); c.arc(x + dx + math.sin(t * 3 + i) * 0.05 * s, yy, 0.07 * s, 0, 2 * math.pi); c.fill()
                else:
                    c.set_source_rgba(0.45, 0.72, 1, 1 - ph); c.set_line_width(0.07 * s); c.set_line_cap(1); c.move_to(x + dx, yy); c.line_to(x + dx - 0.07 * s, yy + 0.2 * s); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def intro_bg(c, k, t, kosul, gok_cismi=True):
    """Giriş şablonu arka planı: baskın koşula göre bu gece -> yarın gökyüzü (k: 0..1 ilerleme)."""
    if k < 0.45: top, bot = NIGHT
    elif k < 0.62: kk = (k - 0.45) / 0.17; top, bot = lerp(NIGHT[0], DAWN[0], kk), lerp(NIGHT[1], DAWN[1], kk)
    else: kk = min(1, (k - 0.62) / 0.25); top, bot = lerp(DAWN[0], NOON[0], kk), lerp(DAWN[1], NOON[1], kk)
    grey = {"kapali": 0.45, "yagmurlu": 0.6, "karli": 0.5, "sisli": 0.4}.get(kosul, 0)
    dk = max(0, min(1, 1 - sum(top) / 0.9))
    top = lerp(top, (0.38, 0.40, 0.45) if dk < 0.5 else (0.08, 0.09, 0.12), grey); bot = lerp(bot, (0.6, 0.62, 0.66) if dk < 0.5 else (0.13, 0.14, 0.17), grey)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.paint()
    clear = {"acik": 1, "parcali": 0.7}.get(kosul, 0.15)
    if dk > 0.05:
        for sx, sy, ss in STARS:
            tw = 0.5 + 0.5 * math.sin(t * (2 + ss * 3) + sx * 20)
            c.set_source_rgba(1, 1, 1, dk * clear * (0.3 + 0.6 * ss) * tw); c.arc(sx * W, sy * 1000, 1 + ss * 2.4, 0, 2 * math.pi); c.fill()
    # ay batar, güneş doğar
    km = min(1, k / 0.58); am = max(0, 1 - max(0, k - 0.45) / 0.12) * max(0.25, clear)
    if am > 0 and gok_cismi: moon(c, 170 + km * 760, 500 + km * km * 380, 70, t, am)
    if k > 0.42 and gok_cismi:
        ks = min(1, (k - 0.42) / 0.5); sx = 140 + ks * 520; sy = 1050 - math.sin(ks * math.pi / 2) * 470
        asun = max(0.25, clear) * min(1, (k - 0.42) / 0.1)
        for r, al in [(260, 0.06), (170, 0.12)]: c.set_source_rgba(1, 0.85, 0.5, al * asun); c.arc(sx, sy, r, 0, 2 * math.pi); c.fill()
        c.push_group(); G.sun(c, sx, sy, 190 * (1 + 0.05 * math.sin(t * 3)), t * 0.6); c.pop_group_to_source(); c.paint_with_alpha(asun)
    n = {"acik": 1, "parcali": 4, "kapali": 7, "sisli": 3, "yagmurlu": 7, "karli": 7}[kosul]
    col = lerp((0.96, 0.97, 1.0), (0.5, 0.53, 0.6), max(dk * 0.8, grey))
    spots = [(200, 560, 130), (760, 460, 160), (520, 760, 110), (950, 800, 100), (80, 330, 150), (640, 270, 140), (380, 430, 120)]
    for i, (cx, cy, sc) in enumerate(spots[:n]):
        G.cloud(c, (cx + t * (22 + i * 7)) % (W + 400) - 200, cy, sc, col, 0.9 if dk < 0.5 else 0.7)
    # tepeler + silüet
    c.set_source_rgb(*lerp((0.30, 0.36, 0.30), (0.05, 0.07, 0.12), dk)); c.move_to(0, H)
    for fx, yy in HILLS: c.line_to(fx * W, yy + 120)
    c.line_to(W, H); c.close_path(); c.fill()
    snowy = kosul == "karli"
    for j, (x, w, hh) in enumerate(BLD):
        hh = hh * 0.5; y0 = 1600 - hh; c.set_source_rgb(*lerp((0.36, 0.40, 0.48), (0.04, 0.05, 0.10), dk)); c.rectangle(x, y0, w, hh + 400); c.fill()
        if snowy: c.set_source_rgba(0.95, 0.97, 1, 0.9); c.rectangle(x - 4, y0 - 8, w + 8, 10); c.fill()
        for r in range(int(hh // 34)):
            for q in range(int(w // 32)):
                v = WIN[j][(r * 5 + q) % 40]; on = dk * (v > 0.35)
                if on > 0.05: c.set_source_rgba(1, 0.82, 0.45, on); c.rectangle(x + 10 + q * 32, y0 + 14 + r * 34, 16, 18); c.fill()
    c.set_source_rgb(*lerp((0.9, 0.93, 0.97) if snowy else (0.42, 0.46, 0.40), (0.06, 0.08, 0.12), dk * (0.5 if snowy else 1))); c.rectangle(0, 1600, W, H - 1600); c.fill()
    if kosul in ("yagmurlu", "karli"):
        for fx, fy, fs in DROPS:
            if kosul == "karli":
                x = (fx * W + math.sin(t * 0.8 + fs * 6) * 25) % W; y = (fy * H + t * (70 + fs * 100)) % H
                c.set_source_rgba(1, 1, 1, 0.4 + fs * 0.4); c.arc(x, y, 2.5 + fs * 4.5, 0, 2 * math.pi); c.fill()
            else:
                x = (fx * W - t * 60) % W; y = (fy * H + t * (1000 + fs * 500)) % H
                c.set_source_rgba(0.75, 0.85, 1, 0.35 + fs * 0.3); c.set_line_width(2.5); c.move_to(x, y); c.line_to(x - 8, y + 36); c.stroke()
    if kosul == "sisli":
        for i, (fx, fy) in enumerate(FOG):
            y = 1150 + fy * 420; x = (fx * W + t * (30 + i * 8)) % (W + 900) - 450
            c.save(); c.scale(1, 0.35); g2 = cairo.RadialGradient(x, y / 0.35, 0, x, y / 0.35, 560)
            g2.add_color_stop_rgba(0, 0.9, 0.92, 0.95, 0.6); g2.add_color_stop_rgba(1, 0.9, 0.92, 0.95, 0); c.set_source(g2); c.paint(); c.restore()

def pin(c, x, y, s, col, a=1):
    c.set_source_rgba(*col, a); c.arc(x, y, s * 0.5, math.pi, 0); c.line_to(x, y + s * 0.95); c.close_path(); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.arc(x, y, s * 0.2, 0, 2 * math.pi); c.fill()

def card(c, x, y, w, hgt, a=1, col=NAVY2, al=0.84):
    c.set_source_rgba(*col, al * a); rrect(c, x, y, w, hgt, 28); c.fill()
def header(c, title, lt, y=430):
    e = ease(lt / 0.45); c.save(); c.translate((1 - e) * -1000, 0)
    c.set_source_rgb(*RED2); c.rectangle(0, y, 720, 100); c.fill(); c.set_source_rgb(1, 1, 1); c.rectangle(720, y, 24, 100); c.fill()
    text(c, title, 60, y + 70, fit(c, title, 62, 640), WHITE); c.restore()
def city_card(c, lt, delay, y, name, big, sub, sub2=None, kind=None, t=0, night=False):
    e = back((lt - delay) / 0.55); a = ease((lt - delay) / 0.35)
    if a <= 0: return
    c.save(); c.translate((1 - e) * 700, 0)
    card(c, 60, y, W - 120, 280, a)
    c.set_source_rgba(*GOLD, a); c.rectangle(60, y + 30, 10, 220); c.fill()
    text(c, name, 110, y + 80, 44, GOLD, alpha=a)
    text(c, big, 110, y + 220, 140, WHITE, alpha=a)
    text(c, sub, W - 110, y + 160, fit(c, sub, 42, 480), WHITE, align="right", alpha=a)
    if sub2: text(c, sub2, W - 110, y + 225, fit(c, sub2, 36, 480), (0.75, 0.82, 0.95), bold=False, align="right", alpha=a)
    if kind: anim_icon(c, kind, 510, y + 150, 95, t, night=night, a=a)
    c.restore()
def chip(c, x, y, w, label, val, a):
    card(c, x, y, w, 122, a)
    text(c, label, x + w / 2, y + 46, fit(c, label, 30, w - 30), (0.75, 0.82, 0.95), bold=False, align="center", alpha=a)
    text(c, val, x + w / 2, y + 100, fit(c, val, 44, w - 24), WHITE, align="center", alpha=a)

class Video:
    def __init__(s, P, Pl): s.P, s.Pl, s.S = P, Pl, Sahne(P, Pl)
    def s0(s, c, lt, d, h, t):
        """GİRİŞ = KAPAK (kullanıcı isteği, 22 Aralık 2026): ilk karede eksiksiz görünür (Instagram kapağı ilk kare),
        hava durumu olduğu ilk bakışta belli: büyük HAVA DURUMU başlığı + baskın koşulun büyük hareketli simgesi,
        tarihler ve bölge adları. Sonra yalnızca hafif hareket (gökyüzü, yıldız, bulut, simge, ışıltı)."""
        Pl = s.Pl; kos = Pl["baskin"]
        intro_bg(c, min(1, lt / d) * 0.75, t, kos, gok_cismi=False)
        # logo
        c.set_source_rgba(*NAVY2, 0.85); rrect(c, W / 2 - 210, 235, 420, 200, 30); c.fill(); G.logo(c, W / 2, 335, 350)
        # büyük hareketli simge (gece ayı + koşul)
        c.set_source_rgba(1, 1, 1, 0.10 + 0.04 * math.sin(t * 2)); c.arc(W / 2, 680, 180, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.07); c.arc(W / 2, 680, 220, 0, 2 * math.pi); c.fill()
        moon(c, W / 2 - 175, 565, 46, t, 0.95)
        anim_icon(c, kos, W / 2 + 15, 690, 170, t, night=False)
        # HAVA DURUMU başlığı
        y = 900; c.set_source_rgb(*RED2); c.rectangle(50, y, W - 100, 150); c.fill()
        sw = (t * 420) % (W + 600) - 300
        c.save(); c.rectangle(50, y, W - 100, 150); c.clip()
        g = cairo.LinearGradient(sw - 120, 0, sw + 120, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.22); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g); c.paint(); c.restore()
        c.set_source_rgb(1, 1, 1); c.rectangle(50, y + 150, W - 100, 8); c.fill()
        text(c, "HAVA DURUMU", W / 2, y + 112, fit(c, "HAVA DURUMU", 118, W - 160), WHITE, align="center")
        c.set_source_rgba(*NAVY2, 0.9); rrect(c, 170, y + 175, W - 340, 84, 42); c.fill()
        text(c, "BU GECE VE YARIN", W / 2, y + 234, fit(c, "BU GECE VE YARIN", 54, W - 400), GOLD, align="center")
        # tarihler
        for i, (lab, val) in enumerate([("BU GECE", Pl["giris"]["gece"]), ("YARIN", Pl["giris"]["yarin"])]):
            yy = 1190 + i * 125
            card(c, 60, yy, W - 120, 110, 1, al=0.88)
            c.set_source_rgba(*(GOLD if i == 0 else RED2), 1); rrect(c, 60, yy, 240, 110, 28); c.fill()
            text(c, lab, 180, yy + 72, fit(c, lab, 42, 210), NAVY2 if i == 0 else WHITE, align="center")
            text(c, val, 335, yy + 76, fit(c, val, 52, W - 120 - 300), WHITE)
        # bölgeler
        for i, (nm, x, w) in enumerate([("İKİZCE", 60, 370), ("MALATYA MERKEZ", 450, 570)]):
            yy = 1455
            c.set_source_rgba(1, 1, 1, 0.95); rrect(c, x, yy, w, 100, 50); c.fill()
            pin(c, x + 58, yy + 34 + math.sin(t * 4 + i) * 5, 44, RED2)
            text(c, nm, x + 100, yy + 67, fit(c, nm, 44, w - 130), NAVY2)
    def s1(s, c, lt, d, h, t):
        ik, ma = s.P["ikizce"], s.P["malatya"]
        gg = GOK_TXT[s.Pl["gok_gece"]][0] + (", ayazlı" if ik["gece_lo"] <= 0 and s.Pl["gok_gece"] in ("acik", "parcali") else "")
        header(c, "BU GECE", lt)
        a = ease((lt - 0.3) / 0.4)
        if a > 0: anim_icon(c, s.Pl["gok_gece"], 900, 500, 95, t, night=True, a=a)
        city_card(c, lt, 0.5, 580, "İKİZCE", f"{ik['gece_lo']}°", f"Hissedilen {ik['gece_his']}°", gg, kind=s.Pl["gok_gece"], t=t, night=True)
        city_card(c, lt, 2.6, 900, "MALATYA MERKEZ", f"{ma['gece_lo']}°", f"Hissedilen {ma['gece_his']}°",
                  GOK_TXT[gok(ma['kod_gece'], ma['bulut_gece'], ma['gece_yagis_mm'], ma['kar_cm'])][0],
                  kind=gok(ma['kod_gece'], ma['bulut_gece'], ma['gece_yagis_mm'], ma['kar_cm']), t=t, night=True)
    def s2(s, c, lt, d, h, t):
        u = s.Pl["uyari"]
        header(c, "YARIN İÇİN UYARI" if u else "GÜNÜN NOTU", lt)
        e = back((lt - 0.4) / 0.6); a = ease((lt - 0.4) / 0.3)
        if a > 0:
            pulse = 0.5 + 0.5 * math.sin(t * 6)
            c.save(); c.translate(W / 2, 760); c.scale(max(0.01, e), max(0.01, e))
            col = RED2 if u else NAVY2
            c.set_source_rgba(*col, 0.92 * a); rrect(c, -480, -160, 960, 320, 30); c.fill()
            c.set_source_rgba(1, 1, 1, ((0.4 + 0.6 * pulse) if u else 0.5) * a); c.set_line_width(8); rrect(c, -480, -160, 960, 320, 30); c.stroke()
            if u:
                text(c, "⚠  DİKKAT", 0, -60, 64, WHITE, align="center", alpha=a)
                text(c, u["b1"], 0, 40, fit(c, u["b1"], 58, 880), WHITE, align="center", alpha=a)
                if u.get("b2"): text(c, u["b2"], 0, 115, fit(c, u["b2"], 50, 880), (1, 0.9, 0.6), align="center", alpha=a)
            else:
                text(c, "UYARI YOK", 0, -40, 72, GOLD, align="center", alpha=a)
                nt = "Sabah ve akşam serinliğine dikkat" if s.Pl["hi_"] <= 18 else "Hava sakin seyredecek"
                text(c, nt, 0, 60, fit(c, nt, 44, 880), WHITE, align="center", alpha=a)
            c.restore()
        if u:
            for i, (who, what) in enumerate(u["kutular"][:2]):
                ei = ease((lt - 2.4 - i * 0.5) / 0.45)
                if ei <= 0: continue
                y = 980 + i * 150
                c.save(); c.translate((1 - ei) * -800, 0); card(c, 60, y, W - 120, 120, ei)
                text(c, who, 110, y + 78, fit(c, who, 44, 360), GOLD, alpha=ei); text(c, what, W - 110, y + 78, fit(c, what, 42, 540), WHITE, align="right", alpha=ei)
                c.restore()
        a2 = ease((lt - 1.0) / 0.4); kay = "Kaynak: " + (u.get("kaynak", s.P["kaynak"]) if u else s.P["kaynak"])
        card(c, 130, 1245, W - 260, 66, a2, al=0.8)
        text(c, kay, W / 2, 1290, fit(c, kay, 30, W - 300), WHITE, bold=False, align="center", alpha=a2 * 0.9)
    def s3(s, c, lt, d, h, t):
        ik, ma, Pl, S = s.P["ikizce"], s.P["malatya"], s.Pl, s.S
        header(c, "YARIN GÜN BOYU", lt)
        ai = ease((lt - 0.3) / 0.4)
        if ai > 0: anim_icon(c, Pl["gok_gun"], 905, 495, 100, t, night=False, a=ai)
        a = ease((lt - 0.4) / 0.4) * (1 - ease((lt - (d - 3.2)) / 0.5))
        if a > 0:
            c.set_source_rgba(*GOLD, a); rrect(c, 60, 555, W - 120, 84, 42); c.fill()
            text(c, Pl["hukum"], W / 2, 612, fit(c, Pl["hukum"], 46, W - 180), NAVY2, align="center", alpha=a)
        a = ease((lt - 0.8) / 0.4)
        if a > 0:
            gx, gy, gw, gh = 60, 660, W - 120, 330
            card(c, gx, gy, gw, gh, a)
            text(c, "İKİZCE  •  SICAKLIK", gx + 40, gy + 55, 34, GOLD, alpha=a)
            seri = [S.T[i] for i in range(30, 46)]
            vmin = math.floor(min(seri)) - 1; vmax = math.ceil(max(seri)) + 1
            step = max(1, math.ceil((vmax - vmin) / 2)); vmax = vmin + 2 * step
            px0, px1, py0, py1 = gx + 90, gx + gw - 50, gy + 280, gy + 100
            X = lambda hh: px0 + (hh - 30) / 15 * (px1 - px0); Y = lambda v: py0 + (py1 - py0) * (v - vmin) / (vmax - vmin)
            c.set_line_width(2)
            for v in (vmin, vmin + step, vmax):
                c.set_source_rgba(1, 1, 1, 0.15 * a); c.move_to(px0, Y(v)); c.line_to(px1, Y(v)); c.stroke()
                text(c, f"{v}°", px0 - 15, Y(v) + 10, 26, (0.75, 0.8, 0.9), bold=False, align="right", alpha=a)
            for hh, lb in [(30, "06"), (33, "09"), (36, "12"), (39, "15"), (42, "18"), (45, "21")]:
                text(c, lb, X(hh), gy + gh - 12, 24, (0.75, 0.8, 0.9), bold=False, align="center", alpha=a)
            hn = max(30, min(45, h)); cv = lambda hh: S.at(S.T, hh)
            pts = []; hh = 30
            while hh <= hn: pts.append((X(hh), Y(cv(hh)))); hh += 0.25
            pts.append((X(hn), Y(cv(hn))))
            g = cairo.LinearGradient(0, py1, 0, py0); g.add_color_stop_rgba(0, 1, 0.55, 0.3, 0.45 * a); g.add_color_stop_rgba(1, 0.3, 0.6, 1, 0.08 * a)
            c.move_to(X(30), py0)
            for p in pts: c.line_to(*p)
            c.line_to(X(hn), py0); c.close_path(); c.set_source(g); c.fill()
            c.set_line_width(7); c.set_line_cap(1); c.set_source_rgba(1, 0.75, 0.35, a); c.move_to(*pts[0])
            for p in pts[1:]: c.line_to(*p)
            c.stroke()
            c.set_source_rgba(1, 1, 1, a); c.arc(*pts[-1], 13, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(*RED2, a); c.arc(*pts[-1], 7, 0, 2 * math.pi); c.fill()
            imax = max(range(30, 46), key=lambda i: S.T[i])
            if hn >= imax: text(c, f"{round(S.T[imax])}°", X(imax), Y(S.T[imax]) - 22, 40, WHITE, align="center", alpha=a)
        cw = (W - 120 - 40) / 3
        rows = [[("En düşük", f"{ik['yarin_lo']}°"), ("En yüksek", f"{ik['yarin_hi']}°"), ("Merkez en yük.", f"{ma['yarin_hi']}°")],
                [("Yağış", Pl["yag_val"]), ("Rüzgâr", Pl["rz_val"]), ("Gökyüzü", GOK_TXT[Pl["gok_gun"]][0].split()[0])]]
        for r, row in enumerate(rows):
            for i, (l, val) in enumerate(row):
                ai = ease((lt - 3.0 - r * 2.0 - i * 0.2) / 0.4)
                if ai > 0: chip(c, 60 + i * (cw + 20), 1010 + r * 140, cw, l, val, ai)
        ai = ease((lt - (d - 3.2)) / 0.5)
        if ai > 0:
            c.set_source_rgba(*NAVY2, 0.9 * ai); rrect(c, 60, 555, W - 120, 84, 42); c.fill()
            text(c, Pl["kuyruk"], W / 2, 610, fit(c, Pl["kuyruk"], 40, W - 180), GOLD, align="center", alpha=ai)
    def draw(s, c, R, i, lt, d, t):
        h0, h1 = s.S.HOURS[i]; k = lt / d; h = h0 + (h1 - h0) * (k * k * (3 - 2 * k))
        if i == 0:
            s.s0(c, lt, d, h, t)
            if lt > d - 0.35: c.set_source_rgba(1, 1, 1, 0.5 * ease((lt - (d - 0.35)) / 0.35)); c.paint()
            return
        s.S.bg(c, h, t)
        s.S.timeline(c, h, 1)
        c.save(); c.translate(0, 40); [s.s0, s.s1, s.s2, s.s3][i](c, lt, d, h, t); c.restore()
        R.chrome(c, t, bug=True)
        if i and lt < 0.25: c.set_source_rgba(1, 1, 1, 0.35 * (1 - lt / 0.25)); c.paint()

async def _tts_sunucu(text_, out):
    import certifi
    ca = "/root/.ccr/ca-bundle.crt"
    if os.path.exists(ca): certifi.where = lambda: ca
    import edge_tts
    await edge_tts.Communicate(text_, "tr-TR-AhmetNeural", rate=RATE[0], pitch="+3Hz", volume="+8%").save(out)

LEAD = [1.6, 0.4, 0.4, 0.4]; RATE = ["+6%"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cikti", default="/tmp/aksam"); ap.add_argument("--duzelt")
    ap.add_argument("--tarih", default=dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date().isoformat())
    ap.add_argument("--sadece-kare", action="store_true")
    ap.add_argument("--kisa", action="store_true", default=True, help="~50 sn (kapanış dahil) kısa sürüm — VARSAYILAN (kullanıcı isteği, 22 Aralık 2026)")
    ap.add_argument("--uzun", dest="kisa", action="store_false", help="eski ~75-80 sn uzun sürüm")
    a = ap.parse_args()
    day = dt.date.fromisoformat(a.tarih); OUT = Path(a.cikti); OUT.mkdir(parents=True, exist_ok=True)
    WORK = OUT / "_is"; WORK.mkdir(exist_ok=True)
    duz = json.load(open(a.duzelt, encoding="utf-8")) if a.duzelt else None
    P = build(day, duz); Pl = plan(day, P, kisa=a.kisa)
    (OUT / "veri.json").write_text(json.dumps(dict(P={k: v for k, v in P.items() if k != "saatlik"}, plan=Pl), ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "aciklama.txt").write_text(Pl["caption"], encoding="utf-8")
    if a.kisa: LEAD[:] = [1.2, 0.3, 0.3, 0.3]; RATE[0] = "+10%"
    V = Video(P, Pl); G.LEAD = LEAD; G._tts = _tts_sunucu
    G.FX = G.FX.replace("equalizer=f=3000:t=q:w=1:g=2", "equalizer=f=3000:t=q:w=1:g=4")
    if a.sadece_kare:
        durs = [11.5, 14.0, 12.8, 25.0]
    else:
        vd = G.voices(Pl["lines"], WORK)
        pad, son = (0.3, 0.6) if a.kisa else (0.6, 1.2)
        durs = [round((LEAD[i] + x + pad) * FPS) / FPS for i, x in enumerate(vd)]
        durs[-1] = round((durs[-1] + son) * FPS) / FPS
        G.mix(durs, WORK, WORK / "mix.wav")
    R = G.Renderer(dict(date_short=Pl["date_short"], ticker=Pl["ticker"]))
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    V.draw(c, R, 0, 0.0, durs[0], 0.0); surf.write_to_png(str(OUT / "kapak.png"))  # kapak = ilk kare
    acc = 0; files = []
    for i, d in enumerate(durs):
        for j, frac in enumerate((0.5, 0.85)):
            V.draw(c, R, i, d * frac, d, acc + d * frac); surf.write_to_png(str(OUT / f"kare{i}{'ab'[j]}.png"))
        if a.sadece_kare: acc += d; continue
        tmp, fn = WORK / f"s{i}.tmp.mp4", WORK / f"s{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
        for f in range(int(round(d * FPS))):
            lt = f / FPS; V.draw(c, R, i, lt, d, acc + lt); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); assert p.wait() == 0; os.rename(tmp, fn); files.append(fn); acc += d
    if a.sadece_kare:
        print(json.dumps(dict(lines=Pl["lines"]), ensure_ascii=False, indent=1)); return
    (WORK / "list.txt").write_text("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", WORK / "list.txt", "-c", "copy", WORK / "v.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", WORK / "v.mp4", "-i", WORK / "mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(OUT / "video.mp4")], check=True)
    # reklam kartı: "HAVA DURUMU" animasyonlu işaretli sürüm (kullanıcı isteği, 21 Aralık 2026)
    import kapanis_ekle as K
    kh = Path(__file__).with_name("kapanis_hava.mp4")
    if not kh.exists():
        subprocess.run([sys.executable, str(Path(__file__).parent / "eczane" / "kart_isaret.py"), str(kh), "hava"], check=True)
    K.KAPANIS = str(kh); K.ekle(str(OUT / "video.mp4"))
    print(json.dumps(dict(video=str(OUT / "video.mp4"), sure=round(sum(durs) + 12.8, 1)), ensure_ascii=False))

if __name__ == "__main__":
    main()
