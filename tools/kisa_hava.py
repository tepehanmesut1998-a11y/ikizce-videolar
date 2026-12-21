#!/usr/bin/env python3
"""İkizce Hizmet Merkezi — KISA hava durumu Reels'i (~15 sn, keşfet düzeni).

İlk saniyede haber (selamlama yok), gün boyu sıcaklık eğrisi, ~3 sn "Komşuna gönder" kapanışı.
  python3 tools/kisa_hava.py --tarih YYYY-MM-DD --cikti /tmp/kisa [--sadece-kare]
--tarih: havası anlatılan gün. Çizim ve veri aksam_hava.py / gunluk.py'den gelir.
"""
import argparse, datetime as dt, json, math, os, subprocess, sys
from pathlib import Path
import cairocffi as cairo
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gunluk as G, aksam_hava as A
from gunluk import W, H, FPS, text, fit, rrect, ease, back, WHITE, RED2, NAVY2, GOLD
LEAD = [0.15, 0.2, 0.15]

def der(n): return f"-{-n}°" if n < 0 else f"{n}°"

def metin(P, Pl):
    ik = P["ikizce"]; s = P["saatlik"]
    hi = ik["yarin_hi"]; his = P["sabah_his"]
    kar, yag = ik["kar_cm"] >= 0.3, ik["yagis_mm"] >= 0.5
    if kar: k = dict(ust="İKİZCE'DE BUGÜN", big="KAR", alt="KAR YAĞIŞI BEKLENİYOR", serit="KAYGAN YOLA DİKKAT", ses="İkizce'de bugün kar var! Yollarda kaygan zemine dikkat.")
    elif yag: k = dict(ust="İKİZCE'DE BUGÜN", big="YAĞMUR", alt="ŞEMSİYENİ AL", serit="ISLAK YOLA DİKKAT", ses="İkizce'de bugün yağmur var! Şemsiyeni almadan çıkma.")
    elif his <= 0: k = dict(ust="İKİZCE'DE BU SABAH", big=der(his), alt="HİSSEDİLEN SICAKLIK", serit="BUZLANMAYA DİKKAT",
                           ses=f"İkizce'de bu sabah hissedilen sıcaklık {A.derece(his)}! Yollarda buzlanmaya dikkat.")
    else: k = dict(ust="İKİZCE'DE BUGÜN", big=der(hi), alt="EN YÜKSEK SICAKLIK", serit="YAĞIŞ YOK", ses=f"İkizce'de bugün sıcaklık {A.derece(hi)} derece!")
    aks = " Akşam ayaz geri dönüyor." if P["aksam_his"] <= 0 else ""
    k["lines"] = [k["ses"], f"Öğleden sonra {A.derece(hi)} dereceyi görüyoruz, {'yağışa hazırlıklı olun' if kar or yag else 'yağış yok'}.{aks}",
                  "Komşuna gönder, hazırlıklı çıksın!"]
    return k

class Kisa:
    def __init__(s, P, Pl, K, tarih):
        s.V = A.Video(P, Pl); s.K, s.tarih = K, tarih
        s.saat = [(29.8, 33.0), (33.0, 44.5), (44.5, 45.5)]
    def pill(s, c, a=1):
        c.set_source_rgba(*NAVY2, 0.85 * a); rrect(c, 290, 352, 500, 74, 37); c.fill()
        text(c, s.tarih, W / 2, 402, fit(c, s.tarih, 38, 450), GOLD, align="center", alpha=a)
    def s0(s, c, lt, d, t):
        # ilk kareden itibaren okunur; yalnızca küçük bir büyüme var
        z = 1.05 - 0.05 * ease(lt / 0.35); K = s.K
        c.save(); c.translate(W / 2, 810); c.scale(z, z)
        c.set_source_rgba(*NAVY2, 0.86); rrect(c, -470, -330, 940, 660, 44); c.fill()
        c.set_source_rgb(*RED2); rrect(c, -470, -330, 940, 130, 44); c.fill(); c.rectangle(-470, -270, 940, 70); c.fill()
        text(c, K["ust"], 0, -238, fit(c, K["ust"], 74, 860), WHITE, align="center")
        text(c, K["big"], 0, 130, fit(c, K["big"], 330, 840), WHITE, align="center")
        text(c, K["alt"], 0, 265, fit(c, K["alt"], 58, 840), GOLD, align="center"); c.restore()
        e = back((lt - d * 0.5) / 0.4)
        if e > 0:
            c.save(); c.translate(W / 2, 1255); c.scale(e, e)
            c.set_source_rgb(*RED2); rrect(c, -470, -68, 940, 136, 30); c.fill()
            c.set_source_rgba(1, 1, 1, 0.4 + 0.6 * abs(math.sin(t * 5))); c.set_line_width(7); rrect(c, -470, -68, 940, 136, 30); c.stroke()
            text(c, "⚠ " + K["serit"], 0, 24, fit(c, "⚠ " + K["serit"], 64, 860), WHITE, align="center"); c.restore()
    def s2(s, c, lt, d, t):
        e = max(0.01, back((lt + 0.12) / 0.4))
        c.save(); c.translate(W / 2, 720); c.scale(e, e)
        c.set_source_rgba(*NAVY2, 0.88); rrect(c, -360, -190, 720, 380, 44); c.fill(); G.logo(c, 0, 0, 600); c.restore()
        p = 1 + 0.035 * math.sin(t * 9)
        c.save(); c.translate(W / 2, 1040); c.scale(p, p)
        c.set_source_rgb(*RED2); rrect(c, -460, -82, 920, 164, 82); c.fill()
        c.set_source_rgb(1, 1, 1); c.move_to(-395, -36); c.line_to(-295, 0); c.line_to(-395, 36); c.line_to(-376, 0); c.close_path(); c.fill()
        text(c, "KOMŞUNA GÖNDER", 60, 26, fit(c, "KOMŞUNA GÖNDER", 74, 680), WHITE, align="center"); c.restore()
        a = ease((lt - 0.25) / 0.3); c.set_source_rgba(*NAVY2, 0.85 * a); rrect(c, 110, 1170, W - 220, 170, 36); c.fill()
        text(c, "Her gün HAVA DURUMU için takip et", W / 2, 1235, fit(c, "Her gün HAVA DURUMU için takip et", 42, 800), WHITE, align="center", alpha=a)
        text(c, "@ikizce_hizmet_merkezi", W / 2, 1305, 46, GOLD, align="center", alpha=a)
    def draw(s, c, R, i, lt, d, t):
        h0, h1 = s.saat[i]; h = h0 + (h1 - h0) * min(1, lt / d / (0.8 if i == 1 else 1)); s.V.S.bg(c, h, t)
        if i == 0: s.s0(c, lt, d, t)
        elif i == 1:
            q = 9.0 / d      # aksam_hava "gün boyu" sahnesi, hızlandırılmış
            s.V.s3(c, lt * q + 0.4, 9.0, h, t)
        else: s.s2(c, lt, d, t)
        s.pill(c); R.chrome(c, t, bug=i != 2)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tarih", required=True); ap.add_argument("--cikti", default="/tmp/kisa")
    ap.add_argument("--sadece-kare", action="store_true"); a = ap.parse_args()
    gun = dt.date.fromisoformat(a.tarih); day = gun - dt.timedelta(days=1)
    OUT = Path(a.cikti); WORK = OUT / "_is"; WORK.mkdir(parents=True, exist_ok=True)
    onb = OUT / f"veri-{gun}.json"
    P = json.loads(onb.read_text()) if onb.exists() else A.build(day, None)
    ap_ = P.get("his")
    if ap_ is None:
        e = A._get("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s&timezone=Europe%%2FIstanbul&start_date=%s&end_date=%s"
                   "&models=ecmwf_ifs025&hourly=apparent_temperature" % (*A.IKIZCE, gun, gun))
        ap_ = P["his"] = e["hourly"]["apparent_temperature"]
    P["sabah_his"] = round(min(ap_[5:10])); P["aksam_his"] = round(min(ap_[18:23]))
    onb.write_text(json.dumps(P, ensure_ascii=False))
    ik = P["ikizce"]; sl = P["saatlik"]["sicaklik"][30:46]     # kutucuklar eğriyle aynı saatler (06-21)
    ik["yarin_lo"], ik["yarin_hi"] = round(min(sl)), round(max(sl))
    Pl = A.plan(day, P); K = metin(P, Pl)
    if Pl["gok_gun"] == "acik" and max(P["saatlik"]["bulut"][32:42]) >= 60: Pl["gok_gun"] = "parcali"   # günün bir bölümü bulutluysa "Açık" deme
    gad = f"{gun.day} {A.AYLAR[gun.month-1]} {G.GUNLER[gun.weekday()]}"
    tarih = gad.replace("i", "İ").replace("ı", "I").upper()
    A.header.__globals__["header"] = lambda c, title, lt, y=430: baslik(c, "BUGÜN GÜN BOYU", lt, y)
    G.LEAD = LEAD; G._tts = A._tts_sunucu; G.FX = G.FX.replace("equalizer=f=3000:t=q:w=1:g=2", "equalizer=f=3000:t=q:w=1:g=4")
    if a.sadece_kare: durs = [5.0, 5.2, 2.8]
    else:
        vd = G.voices(K["lines"], WORK); durs = [round((LEAD[i] + x + p) * FPS) / FPS for i, (x, p) in enumerate(zip(vd, (0.15, 0.25, 0.7)))]
        G.mix(durs, WORK, WORK / "mix.wav")
    ticker = f"{tarih}  •  İKİZCE EN YÜKSEK {ik['yarin_hi']}°, MALATYA MERKEZ {P['malatya']['yarin_hi']}°  •  " + ("YAĞIŞ YOK" if Pl["yag_val"] == "Yok" else Pl["hukum"]) + "  •  "
    R = G.Renderer(dict(date_short=f"{gun.day} {A.AYK[gun.month-1]}", ticker=ticker)); V = Kisa(P, Pl, K, tarih)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf); acc = 0; p = None
    if not a.sadece_kare:
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", str(WORK / "mix.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
            "-shortest", "-movflags", "+faststart", str(OUT / "video.mp4")], stdin=subprocess.PIPE)
    for i, d in enumerate(durs):
        for j, f in enumerate((0.0, 0.9)): V.draw(c, R, i, d * f, d, acc + d * f); surf.write_to_png(str(OUT / f"kare{i}{'ab'[j]}.png"))
        if p:
            for f in range(round(d * FPS)): V.draw(c, R, i, f / FPS, d, acc + f / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        acc += d
    if p: p.stdin.close(); assert p.wait() == 0
    print(json.dumps(dict(sure=round(acc, 1), lines=K["lines"], ikizce=[ik["yarin_lo"], ik["yarin_hi"]], merkez=P["malatya"]["yarin_hi"], his=[P["sabah_his"], P["aksam_his"]], yagis=Pl["yag_val"], gok=Pl["gok_gun"], kuyruk=Pl["kuyruk"]), ensure_ascii=False, indent=1))

baslik = A.header
if __name__ == "__main__": main()
