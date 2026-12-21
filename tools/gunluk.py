#!/usr/bin/env python3
"""İkizce Hizmet Merkezi — günlük hava durumu bülteni (Reels, 1080x1920).

Kullanım:  python3 tools/gunluk.py [--tarih YYYY-MM-DD] [--altyazi] [--cikti KLASOR]

1. Open-Meteo'dan İkizce ve Malatya merkez hava verisini çeker.
2. Bülten metnini kurallarla yazar (Türkçe, sayılar yazıyla).
3. Microsoft "Ahmet" sesiyle seslendirir (edge-tts), haber jeneriğiyle karıştırır.
4. TV haber kanalı tasarımında videoyu çizer ve MP4 olarak kaydeder.
5. Çıktı klasörüne: video.mp4, aciklama.txt (Instagram metni), bulten.json, kontrol karelerini yazar.

Gerekenler: ffmpeg, DejaVu fontları, pip: cairocffi edge-tts soundfile numpy
"""
import argparse, asyncio, datetime as dt, json, math, os, subprocess, sys, urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf
import cairocffi as cairo

HERE = Path(__file__).resolve().parent
W, H, FPS, SR = 1080, 1920, 30, 44100
FONT = "DejaVu Sans"

IKIZCE = (38.295, 38.197)
MALATYA = (38.3552, 38.3095)

# ----------------------------------------------------------------- veri
def fetch(lat, lon):
    url = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s"
           "&current=temperature_2m,weather_code"
           "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code"
           "&timezone=Europe%%2FIstanbul&forecast_days=8") % (lat, lon)
    import time
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception:
            if attempt == 3: raise
            time.sleep(5 * (attempt + 1))

def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()

def tr_cap(s):
    s = tr_lower(s)
    return (s[:1].replace("i", "İ").replace("ı", "I").upper() + s[1:]) if s else s

def kind_of(code):
    if code in (0,): return "acik"
    if code in (1, 2): return "parcali"
    if code in (45, 48): return "sis"
    if code in (71, 73, 75, 77, 85, 86): return "kar"
    if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99): return "yagmur"
    return "bulutlu"

def cond_text(code):
    return {
        0: "AÇIK", 1: "AZ BULUTLU", 2: "PARÇALI BULUTLU", 3: "KAPALI", 45: "SİSLİ", 48: "KIRAĞILI SİS",
        51: "ÇİSENTİ", 53: "ÇİSENTİ", 55: "YOĞUN ÇİSENTİ", 56: "DONDURUCU ÇİSENTİ", 57: "DONDURUCU ÇİSENTİ",
        61: "HAFİF YAĞMUR", 63: "YAĞMURLU", 65: "KUVVETLİ YAĞMUR", 66: "DONDURUCU YAĞMUR", 67: "DONDURUCU YAĞMUR",
        71: "HAFİF KAR", 73: "KARLI", 75: "YOĞUN KAR", 77: "KAR TANESİ", 80: "SAĞANAK", 81: "SAĞANAK",
        82: "KUVVETLİ SAĞANAK", 85: "KAR SAĞANAĞI", 86: "YOĞUN KAR SAĞANAĞI", 95: "GÖK GÜRÜLTÜLÜ",
        96: "DOLU RİSKİ", 99: "DOLU RİSKİ",
    }.get(code, "BULUTLU")

BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli"]
def sayi(n):
    n = int(round(n))
    if n == 0: return "sıfır"
    s = "eksi " if n < 0 else ""
    n = abs(n)
    return s + " ".join(x for x in (ONLAR[n // 10], BIRLER[n % 10]) if x)

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
GUN_KISA = ["PZT", "SAL", "ÇAR", "PER", "CUM", "CMT", "PAZ"]

def build_bulletin(day: dt.date):
    ik, ma = fetch(*IKIZCE), fetch(*MALATYA)
    def today(d):
        i = d["daily"]["time"].index(day.isoformat())
        return i, dict(
            temp=round(d["current"]["temperature_2m"]), code=d["current"]["weather_code"],
            hi=round(d["daily"]["temperature_2m_max"][i]), lo=round(d["daily"]["temperature_2m_min"][i]),
            rain=int(d["daily"]["precipitation_probability_max"][i] or 0), dcode=d["daily"]["weather_code"][i],
        )
    i_ik, t_ik = today(ik)
    i_ma, t_ma = today(ma)
    # Bülten sabah hazırlandığı için şu anki sıcaklık yerine günün kodu daha anlamlı: durum metni günün kodundan.
    for t in (t_ik, t_ma):
        t["cond"] = cond_text(t["dcode"]); t["kind"] = kind_of(t["dcode"])
    week = []
    for j in range(i_ma + 1, min(i_ma + 7, len(ma["daily"]["time"]))):
        d = dt.date.fromisoformat(ma["daily"]["time"][j])
        week.append([GUN_KISA[d.weekday()], kind_of(ma["daily"]["weather_code"][j]),
                     round(ma["daily"]["temperature_2m_max"][j]), round(ma["daily"]["temperature_2m_min"][j])])
    trend_hi = [w[2] for w in week]
    warmest = max(week, key=lambda w: w[2]); coldest = min(week, key=lambda w: w[3])

    # günün uyarısı
    k = t_ik["kind"]; lo = min(t_ik["lo"], t_ma["lo"]); hi = max(t_ik["hi"], t_ma["hi"]); rain = max(t_ik["rain"], t_ma["rain"])
    if k == "kar":
        warn = ("UYARI", "Kar yağışı", "⚠  BUGÜN", "KAR YAĞIŞI BEKLENİYOR",
                [("Sürücüler", "Zincir ve kış lastiği"), ("Yayalar", "Kaygan zemine dikkat"), ("Herkes", "Sıkı giyinin")],
                "Uyarı. Bugün kar yağışı bekleniyor. Sürücülerin kış lastiği ve zincir bulundurması, yayaların kaygan zemine dikkat etmesi önemle rica ediliyor.")
    elif t_ik["dcode"] in (56, 57, 66, 67):
        warn = ("UYARI", "Dondurucu yağmur", "⚠  DİKKAT", "DONDURUCU YAĞMUR",
                [("Sürücüler", "Yollar buz tutabilir"), ("Yayalar", "Kaygan zemine dikkat"), ("Herkes", "Gereksiz yolculuktan kaçının")],
                "Uyarı. Dondurucu yağmur nedeniyle yollar buz tutabilir. Sürücülerin ve yayaların çok dikkatli olması önemle rica ediliyor.")
    elif lo <= 0:
        warn = ("UYARI", "Buzlanma ve don", "⚠  SABAH SAATLERİNDE", "BUZLANMA VE DON",
                [("Sürücüler", "Yavaş ve takip mesafeli"), ("Yayalar", "Kaygan zemine dikkat"), ("Herkes", "Sıkı giyinin")],
                "Uyarı. Sabah ve gece saatlerinde buzlanma ve don bekleniyor. Sürücülerin dikkatli olması önemle rica ediliyor.")
    elif rain >= 50 or k == "yagmur":
        warn = ("UYARI", "Yağış bekleniyor", "☂  BUGÜN", "YAĞMUR BEKLENİYOR",
                [("Çıkmadan önce", "Şemsiyenizi alın"), ("Sürücüler", "Islak yola dikkat"), ("Herkes", "Su birikintilerinden uzak durun")],
                f"Uyarı. Bugün yağış ihtimali yüzde {sayi(rain)}. Dışarı çıkarken şemsiyenizi almayı unutmayın, sürücüler ıslak yola dikkat etsin.")
    elif hi >= 33:
        warn = ("UYARI", "Sıcak hava", "☀  ÖĞLE SAATLERİNDE", "YÜKSEK SICAKLIK",
                [("Öğle saatleri", "Güneşe çıkmayın"), ("Herkes", "Bol su için"), ("Yaşlılar ve çocuklar", "Serin yerde kalın")],
                f"Uyarı. Sıcaklık {sayi(hi)} dereceye kadar çıkacak. Öğle saatlerinde doğrudan güneşten kaçının, bol su için.")
    elif k == "sis":
        warn = ("UYARI", "Sis", "⚠  SABAH SAATLERİNDE", "SİS VE GÖRÜŞ AZALMASI",
                [("Sürücüler", "Sis farlarını yakın"), ("Sürücüler", "Takip mesafesini artırın"), ("Herkes", "Dikkatli olun")],
                "Uyarı. Sabah saatlerinde sis nedeniyle görüş mesafesi düşebilir. Sürücülerin farlarını yakması ve takip mesafesini artırması önemle rica ediliyor.")
    else:
        warn = ("GÜNÜN NOTU", "Hava güzel", "☀  BUGÜN", "HAVA YÜRÜYÜŞE UYGUN",
                [("Sabah", "Serin, ince bir mont alın"), ("Öğle", "Açık havanın tadını çıkarın"), ("Akşam", "Sıcaklık yeniden düşecek")],
                "Bugün hava açık havada vakit geçirmeye uygun. Sabah ve akşam saatlerinde serinlik olacağını unutmayın.")

    # haftalık yorum
    if trend_hi and trend_hi[-1] - trend_hi[0] >= 3: trend = "Hava ısınıyor"; trend_line = "hafta boyunca sıcaklıklar kademeli olarak artacak"
    elif trend_hi and trend_hi[0] - trend_hi[-1] >= 3: trend = "Hava soğuyor"; trend_line = "hafta boyunca sıcaklıklar düşecek"
    else: trend = "Sıcaklıklar dengeli"; trend_line = "hafta boyunca sıcaklıklarda büyük bir değişiklik beklenmiyor"
    gunad = {k2: v for k2, v in zip(GUN_KISA, GUNLER)}

    def kosul(t):
        return tr_lower(t["cond"])
    def yagis(t):
        return "Yağış beklenmiyor." if t["rain"] < 10 else f"Yağış ihtimali, yüzde {sayi(t['rain'])}."
    lines = [
        "İyi günler. İkizce Hizmet Merkezi hava durumu bültenine hoş geldiniz.",
        f"İkizce'den başlayalım. Bugün hava {kosul(t_ik)}. Gün içinde en yüksek {sayi(t_ik['hi'])}, en düşük {sayi(t_ik['lo'])} derece bekleniyor. {yagis(t_ik)}",
        f"Malatya merkezde hava {kosul(t_ma)}. En yüksek sıcaklık {sayi(t_ma['hi'])}, en düşük {sayi(t_ma['lo'])} derece olacak.",
        warn[5],
        f"Malatya'da {trend_line}. En sıcak gün {gunad[warmest[0]]}, termometreler {sayi(warmest[2])} dereceyi gösterecek.",
        "Nöbetçi eczane, noter ve tüm duyurular için İkizce Hizmet Merkezi'ni takip edin. İyi günler dileriz.",
    ]
    date_label = f"{day.day} {AYLAR[day.month-1]} {day.year} {GUNLER[day.weekday()]}"
    ticker = (f"   ●   İKİZCE {t_ik['hi']}° / {t_ik['lo']}°   ●   MALATYA {t_ma['hi']}° / {t_ma['lo']}°   ●   "
              f"{warn[3]}   ●   NÖBETÇİ ECZANE VE NOTER BİLGİLERİ SAYFAMIZDA")
    caption = (f"🌤 İkizce ve Malatya Hava Durumu | {day.day} {AYLAR[day.month-1]} {day.year}\n\n"
               f"📍 İkizce: {tr_cap(t_ik['cond'])}. En yüksek {t_ik['hi']}°, en düşük {t_ik['lo']}°. Yağış ihtimali %{t_ik['rain']}.\n"
               f"📍 Malatya merkez: {tr_cap(t_ma['cond'])}. En yüksek {t_ma['hi']}°, en düşük {t_ma['lo']}°.\n\n"
               f"⚠️ {tr_cap(warn[3])}: {warn[4][0][0]} — {warn[4][0][1].lower()}.\n\n"
               f"📅 Haftalık: {trend}. En sıcak gün {gunad[warmest[0]]} ({warmest[2]}°), en soğuk gece {gunad[coldest[0]]} ({coldest[3]}°).\n\n"
               "Nöbetçi eczane, noter ve tüm duyurular için takipte kalın.\n\n"
               "#İkizce #Malatya #İkizceHizmetMerkezi #havadurumu #malatyahavadurumu")
    return dict(date=day.isoformat(), date_label=date_label, date_short=day.strftime("%d.%m.%Y"),
                ikizce=t_ik, malatya=t_ma, week=week, trend=trend, warn=dict(title=warn[0], sub=warn[1], b1=warn[2], b2=warn[3], items=warn[4]),
                lines=lines, ticker=ticker, caption=caption)

# ----------------------------------------------------------------- ses
async def _tts(text, out):
    import ssl, certifi
    ca = "/root/.ccr/ca-bundle.crt"
    if os.path.exists(ca): certifi.where = lambda: ca
    import edge_tts
    await edge_tts.Communicate(text, "tr-TR-AhmetNeural", rate="+5%", pitch="-6Hz").save(out)

FX = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
      "equalizer=f=120:t=q:w=1:g=3,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:makeup=3,"
      "aecho=0.8:0.5:25|40:0.08|0.05,loudnorm=I=-16")

def voices(lines, work):
    durs = []
    for i, t in enumerate(lines):
        raw, wav = work / f"raw{i}.mp3", work / f"v{i}.wav"
        asyncio.run(_tts(t, str(raw)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", FX, "-ar", str(SR), "-ac", "1", wav], check=True)
        durs.append(sf.info(str(wav)).duration)
    return durs

BASE = [4.5, 7.0, 7.0, 6.0, 6.5, 5.0]
LEAD = [2.0, 0.5, 0.5, 0.5, 0.5, 0.9]

def scene_durs(vd):
    d = [round(max(b, l + x + 0.7) * FPS) / FPS for b, l, x in zip(BASE, LEAD, vd)]
    d[-1] = round((d[-1] + 1.5) * FPS) / FPS
    return d

def mix(durs, work, out):
    T = sum(durs); N = int(T * SR); t = np.arange(N) / SR
    lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")
    saw = lambda f, tt: 2 * ((f * tt) % 1) - 1
    bed = np.zeros(N, np.float32)
    chords = [[220, 261.63, 329.63], [174.61, 220, 261.63], [130.81, 196, 261.63], [196, 246.94, 293.66]]
    for k in range(int(T // 4) + 1):
        a, b = int(k * 4 * SR), min(N, int((k + 1) * 4 * SR))
        if a >= N: break
        tt = t[a:b] - k * 4; env = np.minimum(1, tt / 0.8) * np.minimum(1, (4 - tt) / 0.8)
        for f in chords[k % 4]: bed[a:b] += (np.sin(2*np.pi*f*tt) + 0.3*np.sin(4*np.pi*f*tt)) * env * 0.05
    for k in range(int(T / 0.5)):
        a = int(k * 0.5 * SR); L = int(0.12 * SR); tt = np.arange(L) / SR
        if a + L > N: break
        bed[a:a+L] += np.sin(2*np.pi*(90 - 200*tt)*tt) * np.exp(-tt*30) * (0.22 if k % 2 == 0 else 0.1)
    def stinger(at, notes, length, gain):
        a = int(at * SR); L = min(int(length * SR), N - a); tt = np.arange(L) / SR
        env = np.minimum(1, tt / 0.01) * np.exp(-tt * 2.2)
        s = sum(saw(f, tt) + 0.5 * saw(f * 1.005, tt) for f in notes)
        bed[a:a+L] += (lp(s, 6) * env * gain / len(notes) + np.sin(2*np.pi*(55 - 20*tt)*tt) * np.exp(-tt*4) * 0.5).astype(np.float32)
    stinger(0.0, [440, 659.25], 0.25, 0.25); stinger(0.18, [440, 659.25], 0.25, 0.25)
    stinger(0.36, [220, 329.63, 440, 554.37, 659.25], 1.6, 0.45)
    acc = 0
    for d in durs[:-1]:
        acc += d; a = int((acc - 0.25) * SR); L = int(0.5 * SR)
        bed[a:a+L] += lp(np.random.default_rng(int(acc * 10)).standard_normal(L) * np.hanning(L), 25) * 0.5
    stinger(T - 1.8, [220, 329.63, 440, 659.25], 1.8, 0.45)
    fl = int(0.4 * SR); bed[-fl:] *= np.linspace(1, 0, fl)
    voice = np.zeros(N, np.float32); acc = 0
    for i, d in enumerate(durs):
        x, _ = sf.read(str(work / f"v{i}.wav"), dtype="float32"); a = int((acc + LEAD[i]) * SR)
        voice[a:a+len(x)] += x[:N-a]; acc += d
    voice /= np.abs(voice).max() + 1e-9
    env = np.clip(lp((np.abs(voice) > 0.03).astype(np.float32), int(0.3 * SR)) * 3, 0, 1)
    m = voice * 0.9 + bed * (1 - 0.65 * env) * 0.7
    sf.write(str(out), m / (np.abs(m).max() / 0.95), SR)

# ----------------------------------------------------------------- çizim
NAVY = (0.055, 0.165, 0.32); NAVY2 = (0.03, 0.09, 0.19); GOLD = (0.90, 0.69, 0.29); WHITE = (1, 1, 1)
RED2 = (0.78, 0.06, 0.12); DARK = (0.11, 0.12, 0.15); GREY = (0.42, 0.45, 0.5); PAPER = (0.97, 0.97, 0.98); BLUE = (0.1, 0.38, 0.75)
LOGO = cairo.ImageSurface.create_from_png(str(HERE / "logo.png")); LW, LH = LOGO.get_width(), LOGO.get_height()

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c1 = 1.70158; return 1 + (c1 + 1) * (t - 1) ** 3 + c1 * (t - 1) ** 2
def text(c, s, x, y, size, color=WHITE, bold=True, align="left", alpha=1):
    c.select_font_face(FONT, 0, 1 if bold else 0); c.set_font_size(size)
    xb, yb, ew, eh, xa, ya = c.text_extents(s)
    if align == "center": x -= ew / 2 + xb
    elif align == "right": x -= ew + xb
    c.set_source_rgba(*color, alpha); c.move_to(x, y); c.show_text(s)
def fit(c, s, size, maxw):
    c.select_font_face(FONT, 0, 1);
    while size > 20:
        c.set_font_size(size)
        if c.text_extents(s)[4] <= maxw: return size
        size -= 2
    return size
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def logo(c, cx, cy, w, a=1):
    s = w / LW; c.save(); c.translate(cx - w/2, cy - LH*s/2); c.scale(s, s); c.set_source_surface(LOGO, 0, 0); c.paint_with_alpha(a); c.restore()
def cloud(c, x, y, s, col=(0.92, 0.94, 0.98), a=1):
    c.set_source_rgba(*col, a)
    for dx, dy, r in [(-0.5, 0.1, 0.38), (0, -0.15, 0.5), (0.5, 0.1, 0.38)]: c.arc(x+dx*s, y+dy*s, r*s, 0, 2*math.pi); c.fill()
    rrect(c, x-0.85*s, y, 1.7*s, 0.48*s, 0.24*s); c.fill()
def sun(c, x, y, s, rot=0):
    c.set_source_rgb(*GOLD); c.arc(x, y, s*0.45, 0, 2*math.pi); c.fill(); c.set_line_width(s*0.1); c.set_line_cap(1)
    for i in range(8):
        an = rot + i*math.pi/4
        c.move_to(x+math.cos(an)*s*0.62, y+math.sin(an)*s*0.62); c.line_to(x+math.cos(an)*s*0.85, y+math.sin(an)*s*0.85)
    c.stroke()
def drops(c, x, y, s, t, snow=False):
    for i in range(3):
        dx = (i - 1) * 0.45 * s; ph = ((t * 1.2 + i * 0.33) % 1)
        yy = y + 0.55 * s + ph * 0.45 * s
        if snow:
            c.set_source_rgba(1, 1, 1, 1 - ph); c.arc(x + dx, yy, 0.09 * s, 0, 2*math.pi); c.fill()
        else:
            c.set_source_rgba(0.35, 0.65, 1, 1 - ph); c.set_line_width(0.08 * s); c.set_line_cap(1)
            c.move_to(x + dx, yy); c.line_to(x + dx - 0.08*s, yy + 0.2*s); c.stroke()
def icon(c, kind, x, y, s, t=0, dark=False):
    c1, c2 = ((0.62, 0.66, 0.74), (0.45, 0.5, 0.6)) if dark else ((0.68, 0.74, 0.85), (0.92, 0.94, 0.98))
    if kind == "acik": sun(c, x, y, s, t*0.5)
    elif kind == "parcali": sun(c, x-0.35*s, y-0.3*s, s*0.8, t*0.5); cloud(c, x+0.15*s, y+0.1*s, s*0.75, c2)
    elif kind == "sis":
        cloud(c, x, y-0.1*s, s*0.8, c1)
        c.set_source_rgba(*c2, 1); c.set_line_width(0.1*s); c.set_line_cap(1)
        for k in range(2): c.move_to(x-0.8*s, y+0.55*s+k*0.22*s); c.line_to(x+0.8*s, y+0.55*s+k*0.22*s); c.stroke()
    else:
        cloud(c, x-0.25*s, y-0.15*s, s*0.6, c1); cloud(c, x+0.15*s, y+0.1*s, s*0.8, c2)
        if kind == "yagmur": drops(c, x + 0.1*s, y, s, t)
        if kind == "kar": drops(c, x + 0.1*s, y, s, t, snow=True)

FLAKES = np.random.default_rng(3).random((90, 4))
def background(c, t, snow):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.04, 0.12, 0.26); g.add_color_stop_rgb(0.55, *NAVY); g.add_color_stop_rgb(1, *NAVY2)
    c.set_source(g); c.paint()
    c.save(); c.translate(W*0.85, -200)
    for i in range(10):
        an = t*0.05 + i*math.pi/10
        c.set_source_rgba(1, 1, 1, 0.022); c.move_to(0, 0)
        c.line_to(math.cos(an)*2600, math.sin(an)*2600); c.line_to(math.cos(an+0.08)*2600, math.sin(an+0.08)*2600); c.close_path(); c.fill()
    c.restore()
    if snow:
        for fx, fy, fs, fp in FLAKES:
            x = (fx*W + math.sin(t*0.8 + fp*6)*25) % W; y = (fy*H + t*(60 + fs*90)) % H
            c.set_source_rgba(1, 1, 1, 0.2 + fs*0.35); c.arc(x, y, 2 + fs*4, 0, 2*math.pi); c.fill()

class Renderer:
    def __init__(s, b): s.b = b
    def chrome(s, c, t, bug=True):
        if bug:
            c.set_source_rgba(*NAVY2, 0.88); rrect(c, 40, 110, 300, 150, 18); c.fill(); logo(c, 190, 185, 250)
        c.set_source_rgb(1, 1, 1); c.rectangle(W-400, 130, 350, 64); c.fill()
        c.set_source_rgb(*RED2); c.rectangle(W-400, 130, 140, 64); c.fill()
        c.set_source_rgba(1, 1, 1, 0.35+0.65*(0.5+0.5*math.sin(t*5))); c.arc(W-375, 162, 9, 0, 2*math.pi); c.fill()
        text(c, "CANLI", W-358, 174, 28, WHITE); text(c, s.b["date_short"], W-155, 174, 30, DARK, align="center")
        y0 = H - 430
        c.set_source_rgb(*RED2); c.rectangle(0, y0, 300, 96); c.fill()
        text(c, "HAVA", 150, y0+44, 34, WHITE, align="center"); text(c, "DURUMU", 150, y0+82, 34, WHITE, align="center")
        c.set_source_rgb(*PAPER); c.rectangle(300, y0, W-300, 96); c.fill()
        c.save(); c.rectangle(300, y0, W-300, 96); c.clip()
        c.select_font_face(FONT, 0, 1); c.set_font_size(38); tw = c.text_extents(s.b["ticker"])[4]
        off = (t*180) % tw
        for k in range(3): text(c, s.b["ticker"], 310 - off + k*tw, y0+62, 38, DARK)
        c.restore()
        c.set_source_rgb(*DARK); c.rectangle(0, y0+96, W, 58); c.fill(); c.set_source_rgb(*RED2); c.rectangle(0, y0+96, W, 5); c.fill()
        text(c, "İKİZCE HİZMET MERKEZİ", 50, y0+140, 28, WHITE)
        text(c, "@ikizce_hizmet_merkezi", W-50, y0+140, 26, (0.8, 0.82, 0.86), bold=False, align="right")
    def header(s, c, title, sub, lt, y=330):
        e = ease(lt/0.45); c.save(); c.translate((1-e)*-900, 0)
        c.set_source_rgb(*RED2); c.rectangle(0, y, 760, 104); c.fill(); c.set_source_rgb(1, 1, 1); c.rectangle(760, y, 26, 104); c.fill()
        text(c, title, 60, y+72, fit(c, title, 60, 680), WHITE); c.restore()
        e2 = ease((lt-0.25)/0.45); c.save(); c.translate((1-e2)*-900, 0)
        fs = fit(c, sub, 30, W-120); c.set_font_size(fs); bw = min(W, max(620, c.text_extents(sub)[4] + 120))
        c.set_source_rgb(*PAPER); c.rectangle(0, y+104, bw, 56); c.fill(); text(c, sub, 60, y+142, fs, DARK); c.restore()
    def city(s, c, lt, t, name, sub, d):
        s.header(c, name, sub, lt); e = ease((lt-0.4)/0.55)
        c.save(); c.translate(0, (1-e)*120)
        c.set_source_rgba(*PAPER, e); rrect(c, 60, 540, W-120, 440, 24); c.fill()
        icon(c, d["kind"], 290, 720, 150*e + 1, t, dark=True)
        text(c, f"{d['temp']}°", 960, 820, 250, DARK, align="right", alpha=e)
        c.set_source_rgba(*RED2, e); c.rectangle(60, 900, W-120, 80); c.fill()
        text(c, d["cond"], W/2, 956, fit(c, d["cond"], 50, W-200), WHITE, align="center", alpha=e)
        c.restore()
        for i, (lab, val, col) in enumerate([("EN YÜKSEK", f"{d['hi']}°", RED2), ("EN DÜŞÜK", f"{d['lo']}°", BLUE), ("YAĞIŞ", f"%{d['rain']}", DARK)]):
            ei = ease((lt-0.9-i*0.18)/0.45); x = 60 + i*330
            c.save(); c.translate(0, (1-ei)*80)
            c.set_source_rgba(*PAPER, ei); rrect(c, x, 1010, 300, 200, 20); c.fill()
            c.set_source_rgba(*col, ei); c.rectangle(x, 1010, 300, 12); c.fill()
            text(c, lab, x+150, 1075, 30, GREY, align="center", alpha=ei); text(c, val, x+150, 1170, 80, col, align="center", alpha=ei)
            c.restore()
    def s0(s, c, lt, t):
        for k, (col, dl) in enumerate([(RED2, 0.0), (PAPER, 0.12), (RED2, 0.24)]):
            p = ease((lt-dl)/0.6); q = ease((lt-0.9-dl)/0.5)
            c.set_source_rgb(*col); c.rectangle(-W + 2*W*p, 820 + k*70, W*(1-q), 60); c.fill()
        logo(c, W/2, 680, 760*max(0.01, back((lt-0.6)/0.8)), ease((lt-0.6)/0.5))
        e2 = ease((lt-1.2)/0.5)
        c.set_source_rgba(*RED2, e2); c.rectangle(W/2-380, 1060, 760, 110); c.fill()
        text(c, "HAVA DURUMU", W/2, 1138, 70, WHITE, align="center", alpha=e2)
        c.set_source_rgba(*PAPER, e2); c.rectangle(W/2-380, 1170, 760, 64); c.fill()
        text(c, s.b["date_label"].upper(), W/2, 1214, fit(c, s.b["date_label"].upper(), 32, 720), DARK, align="center", alpha=e2)
    def s1(s, c, lt, t): s.city(c, lt, t, "İKİZCE", "Yeşilyurt / Malatya  •  Bugün", s.b["ikizce"])
    def s2(s, c, lt, t): s.city(c, lt, t, "MALATYA", "Merkez  •  Bugün", s.b["malatya"])
    def s3(s, c, lt, t):
        w = s.b["warn"]; s.header(c, w["title"], w["sub"], lt)
        pulse = 0.5 + 0.5*math.sin(t*6); e = ease((lt-0.4)/0.5)
        c.set_source_rgba(*RED2, e); rrect(c, 60, 540, W-120, 160, 22); c.fill()
        c.set_source_rgba(1, 1, 1, (0.3+0.7*pulse)*e); c.set_line_width(6); rrect(c, 60, 540, W-120, 160, 22); c.stroke()
        text(c, w["b1"], W/2, 610, fit(c, w["b1"], 50, W-180), WHITE, align="center", alpha=e)
        text(c, w["b2"], W/2, 672, fit(c, w["b2"], 50, W-180), WHITE, align="center", alpha=e)
        for i, (a, bb) in enumerate(w["items"]):
            ei = ease((lt-0.9-i*0.4)/0.45); y = 730 + i*190
            c.save(); c.translate((1-ei)*-500, 0)
            c.set_source_rgba(*PAPER, ei); rrect(c, 60, y, W-120, 165, 20); c.fill()
            c.set_source_rgba(*RED2, ei); c.rectangle(60, y, 16, 165); c.fill()
            text(c, a, 120, y+68, 38, GREY, alpha=ei); text(c, bb, 120, y+130, fit(c, bb, 52, W-220), DARK, alpha=ei)
            c.restore()
    def s4(s, c, lt, t):
        s.header(c, "MALATYA", "Haftalık tahmin  •  " + s.b["trend"], lt)
        for i, (d, k, hi, lo) in enumerate(s.b["week"][:6]):
            ei = ease((lt-0.5-i*0.16)/0.45); y = 520 + i*132
            c.save(); c.translate((1-ei)*600, 0)
            c.set_source_rgba(*PAPER, ei); c.rectangle(60, y, W-120, 118); c.fill()
            c.set_source_rgba(*RED2, ei); c.rectangle(60, y, 170, 118); c.fill()
            text(c, d, 145, y+78, 50, WHITE, align="center", alpha=ei)
            c.set_source_rgba(*NAVY, ei); c.arc(380, y+59, 54, 0, 2*math.pi); c.fill(); icon(c, k, 384, y+64, 44, t)
            text(c, f"{hi}°", 760, y+82, 60, RED2, align="right", alpha=ei); text(c, f"{lo}°", 960, y+82, 60, BLUE, align="right", alpha=ei)
            c.restore()
    def s5(s, c, lt, t):
        logo(c, W/2, 600, 560*max(0.01, back(lt/0.8)), ease(lt/0.4))
        for i, x in enumerate(["Nöbetçi eczane & noter", "Yerel duyurular", "Usta ve hizmet ihtiyaçları"]):
            ei = ease((lt-0.6-i*0.3)/0.5); y = 860 + i*112
            c.set_source_rgba(*PAPER, ei); c.rectangle(140, y, W-280, 94); c.fill()
            c.set_source_rgba(*RED2, ei); c.rectangle(140, y, 14, 94); c.fill()
            text(c, x, W/2, y+62, 42, DARK, align="center", alpha=ei)
        e2 = ease((lt-1.8)/0.6)
        c.set_source_rgba(*RED2, e2); c.rectangle(140, 1220, W-280, 100); c.fill()
        text(c, "TAKİP EDİN", W/2, 1290, 54, WHITE, align="center", alpha=e2)
    def draw(s, c, i, lt, t):
        snow = s.b["ikizce"]["kind"] in ("kar",) or s.b["ikizce"]["lo"] <= 0
        background(c, t, snow)
        [s.s0, s.s1, s.s2, s.s3, s.s4, s.s5][i](c, lt, t)
        s.chrome(c, t, bug=i not in (0, 5))

def render(b, durs, work, out, stills_dir):
    R = Renderer(b); surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    files, acc = [], 0
    for i, d in enumerate(durs):
        # kontrol karesi: sahnenin ortasından
        R.draw(c, i, d * 0.7, acc + d * 0.7); surf.write_to_png(str(stills_dir / f"kare{i}.png"))
        tmp, fn = work / f"s{i}.tmp.mp4", work / f"s{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
        for f in range(int(round(d * FPS))):
            lt = f / FPS; R.draw(c, i, lt, acc + lt); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); assert p.wait() == 0; os.rename(tmp, fn); files.append(fn); acc += d
    (work / "list.txt").write_text("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", work / "list.txt", "-c", "copy", work / "video.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", work / "video.mp4", "-i", work / "mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarih", default=dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date().isoformat())
    ap.add_argument("--cikti", default="cikti")
    a = ap.parse_args()
    day = dt.date.fromisoformat(a.tarih)
    out = Path(a.cikti); out.mkdir(parents=True, exist_ok=True); work = out / "_is"; work.mkdir(exist_ok=True)
    b = build_bulletin(day)
    vd = voices(b["lines"], work); durs = scene_durs(vd)
    mix(durs, work, work / "mix.wav")
    render(b, durs, work, out / "video.mp4", out)
    # Kullanıcı isteği: bütün videoların sonuna sayfa tanıtım kapanışı
    subprocess.run([sys.executable, str(Path(__file__).with_name("kapanis_ekle.py")), str(out / "video.mp4")], check=True)
    (out / "aciklama.txt").write_text(b["caption"], encoding="utf-8")
    (out / "bulten.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(dict(video=str(out / "video.mp4"), sure=round(sum(durs), 1), tarih=b["date"]), ensure_ascii=False))

if __name__ == "__main__":
    main()
