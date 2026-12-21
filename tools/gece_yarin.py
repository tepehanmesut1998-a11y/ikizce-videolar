#!/usr/bin/env python3
"""Bu gece -> yarın akşam: birbirine bağlı (tek gökyüzü, akan saat) hava durumu Reels'i.
21-22 Aralık 2026, İkizce + Malatya merkez. Kullanım: python3 tools/gece_yarin.py /tmp/gy
"""
import math, sys, subprocess, os
from pathlib import Path
import numpy as np
import cairocffi as cairo
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gunluk as G
from gunluk import W, H, FPS, text, fit, rrect, logo, cloud, ease, back, WHITE, RED2, DARK, NAVY2, GOLD

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/gy"); OUT.mkdir(parents=True, exist_ok=True)
WORK = OUT / "_is"; WORK.mkdir(exist_ok=True)

B = dict(date_short="21-22 ARA",
         ticker="BU GECE AÇIK VE AYAZ  •  GECE VE SABAH BUZLANMA, DON, PUS VE SİS UYARISI  •  YARIN SOĞUK AMA KURU, YAĞIŞ YOK  •  "
                "İKİZCE EN YÜKSEK 6°, MALATYA MERKEZ 8°  •  ")

LINES = [
    "İyi akşamlar, İkizce Hizmet Merkezi hava durumuna hoş geldiniz! Bu gece ve yarın, İkizce ve Malatya'da bizi neler bekliyor, birlikte bakalım.",
    "Bu gece gökyüzü açık, ancak ayaz kendini iyice hissettirecek. İkizce'de termometreler sıfır dereceyi gösterecek, hissedilen sıcaklık ise eksi üç. Malatya merkezde de sıfır derece bekleniyor.",
    "Ve önemli bir uyarı! Meteoroloji, gece ve sabah saatleri için buzlanma, don, pus ve yer yer sis uyarısında bulundu. Sürücülerimiz, lütfen yavaş ve dikkatli olun.",
    "Yarına gelince, güzel haber: yağış yok! Gün boyu parçalı bulutlu, soğuk ama kuru bir hava bizi bekliyor, rüzgâr da hafif esecek. İkizce'de sıcaklık sıfırdan altı dereceye kadar çıkacak, Malatya merkezde en yüksek sekiz derece. Akşam saatlerinde ise ayaz yeniden geri dönüyor. Sıkı giyinmeyi unutmayın, sıcak kalın!",
]
LEAD = [1.6, 0.4, 0.4, 0.4]
HOURS = [(19.0, 21.0), (21.0, 28.5), (28.5, 31.5), (31.5, 43.5)]   # 24+ = yarın

# ------------------------------------------------------------- gökyüzü (tek, sürekli)
SKY = [  # saat, üst renk, alt renk
    (18.0, (0.10, 0.12, 0.30), (0.80, 0.42, 0.35)),
    (20.0, (0.03, 0.05, 0.16), (0.10, 0.14, 0.32)),
    (29.5, (0.03, 0.05, 0.16), (0.10, 0.14, 0.32)),
    (31.0, (0.20, 0.26, 0.48), (0.92, 0.62, 0.50)),
    (33.0, (0.42, 0.56, 0.74), (0.80, 0.84, 0.88)),
    (36.0, (0.16, 0.45, 0.82), (0.62, 0.80, 0.95)),
    (39.5, (0.26, 0.38, 0.68), (0.95, 0.62, 0.42)),
    (41.0, (0.08, 0.10, 0.26), (0.45, 0.28, 0.40)),
    (42.5, (0.03, 0.05, 0.16), (0.10, 0.14, 0.32)),
    (48.0, (0.03, 0.05, 0.16), (0.10, 0.14, 0.32)),
]
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def sky_at(h):
    for (h0, t0, b0), (h1, t1, b1) in zip(SKY, SKY[1:]):
        if h0 <= h <= h1:
            k = (h - h0) / (h1 - h0); k = k * k * (3 - 2 * k)
            return lerp(t0, t1, k), lerp(b0, b1, k)
    return SKY[-1][1], SKY[-1][2]
def darkness(h):
    top, _ = sky_at(h); return max(0, min(1, 1 - sum(top) / 0.9))

RNG = np.random.default_rng(7)
STARS = RNG.random((140, 3))
HILLS = [(0.0, 1380), (0.18, 1330), (0.35, 1360), (0.55, 1300), (0.75, 1345), (1.0, 1320)]
BLD = [(60, 140, 200), (230, 120, 250), (380, 150, 210), (560, 130, 270), (720, 140, 230), (890, 150, 260)]
WIN = RNG.random((len(BLD), 40))
FOG = RNG.random((6, 2))

def frost_amount(h):  # gece ve sabah buz
    if h < 22: return max(0, (h - 19) / 3) * 0.6
    if h < 33: return 0.6 + min(0.4, (h - 22) / 8 * 0.4)
    if h < 36: return 1.0 - (h - 33) / 3
    if h > 41: return min(0.6, (h - 41) / 2 * 0.6)
    return 0
def fog_amount(h):
    if 29 <= h <= 34.5: return math.sin((h - 29) / 5.5 * math.pi) ** 0.7
    return 0

def scene_bg(c, h, t):
    top, bot = sky_at(h)
    g = cairo.LinearGradient(0, 0, 0, 1400); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.paint()
    dk = darkness(h)
    if dk > 0.05:
        for sx, sy, ss in STARS:
            tw = 0.5 + 0.5 * math.sin(t * (2 + ss * 3) + sx * 20)
            c.set_source_rgba(1, 1, 1, dk * (0.25 + 0.6 * ss) * tw); c.arc(sx * W, sy * 1150, 1 + ss * 2.2, 0, 2 * math.pi); c.fill()
    # güneş: 07:30-16:45 arası yay
    if 31.3 < h < 40.9:
        k = (h - 31.3) / (40.9 - 31.3); x = 80 + k * (W - 160); y = 1250 - math.sin(k * math.pi) * 820
        for r, a in [(190, 0.07), (120, 0.12)]:
            c.set_source_rgba(1, 0.85, 0.5, a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1.0, 0.86, 0.45); c.arc(x, y, 70, 0, 2 * math.pi); c.fill()
    # ay: gece boyunca yay (19 -> 31)
    for (a0, a1) in [(18.5, 31.5), (41.5, 55.0)]:
        if a0 < h < a1:
            k = (h - a0) / (a1 - a0); x = 120 + k * (W - 240); y = 1150 - math.sin(k * math.pi) * 760
            al = min(1, (h - a0) / 1.0, (a1 - h) / 1.0) * max(dk, 0.3)
            c.set_source_rgba(0.95, 0.95, 1, 0.08 * al); c.arc(x, y, 150, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0.97, 0.96, 0.9, al); c.arc(x, y, 62, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0.82, 0.82, 0.8, al * 0.6)
            for dx, dy, r in [(-18, -12, 12), (15, 10, 9), (5, -25, 6)]: c.arc(x + dx, y + dy, r, 0, 2 * math.pi); c.fill()
    # bulutlar: gündüz parçalı bulutlu
    cl = max(0, min(1, (h - 31) / 2)) * max(0, min(1, (42 - h) / 2))
    if cl > 0:
        for i, (cx, cy, s) in enumerate([(200, 520, 120), (760, 430, 150), (520, 700, 100), (950, 760, 90)]):
            x = (cx + t * (14 + i * 5)) % (W + 400) - 200
            cloud(c, x, cy, s, (0.95, 0.96, 0.99), 0.85 * cl)
    # tepeler + TOKİ silüeti
    hill_col = lerp((0.30, 0.36, 0.30), (0.05, 0.07, 0.12), dk)
    c.set_source_rgb(*lerp(hill_col, (0.6, 0.65, 0.7), 0.25)); c.move_to(0, H)
    for fx, y in HILLS: c.line_to(fx * W, y - 20)
    c.line_to(W, H); c.close_path(); c.fill()
    bcol = lerp((0.36, 0.40, 0.48), (0.04, 0.05, 0.10), dk)
    for j, (x, w, hh) in enumerate(BLD):
        hh = hh * 0.5; y0 = 1480 - hh; c.set_source_rgb(*bcol); c.rectangle(x, y0, w, hh + 600); c.fill()
        for r in range(int(hh // 34)):
            for q in range(int(w // 32)):
                v = WIN[j][(r * 5 + q) % 40]
                on = dk * (v > 0.35) * (0.6 + 0.4 * math.sin(t * 0.3 + v * 30) ** 2)
                if on > 0.05:
                    c.set_source_rgba(1, 0.82, 0.45, on); c.rectangle(x + 10 + q * 32, y0 + 14 + r * 34, 16, 18); c.fill()
    c.set_source_rgb(*lerp((0.42, 0.46, 0.40), (0.06, 0.08, 0.12), dk)); c.rectangle(0, 1480, W, H - 1480); c.fill()
    # kırağı / buz
    fr = frost_amount(h)
    if fr > 0:
        c.set_source_rgba(0.85, 0.93, 1, 0.55 * fr); c.rectangle(0, 1480, W, 14); c.fill()
        for i in range(60):
            x = (i * 97.3) % W; y = 1488 + (i * 13) % 40
            c.set_source_rgba(1, 1, 1, fr * (0.4 + 0.4 * math.sin(t * 3 + i))); c.arc(x, y, 2.5, 0, 2 * math.pi); c.fill()
    # pus / sis
    fg = fog_amount(h)
    if fg > 0:
        for i, (fx, fy) in enumerate(FOG):
            y = 1050 + fy * 420; x = (fx * W + t * (25 + i * 8)) % (W + 900) - 450
            g = cairo.RadialGradient(x, y, 0, x, y, 520)
            g.add_color_stop_rgba(0, 0.9, 0.92, 0.95, 0.55 * fg); g.add_color_stop_rgba(1, 0.9, 0.92, 0.95, 0)
            c.save(); c.scale(1, 0.35); c.set_source(g)
            g2 = cairo.RadialGradient(x, y / 0.35, 0, x, y / 0.35, 520)
            g2.add_color_stop_rgba(0, 0.9, 0.92, 0.95, 0.55 * fg); g2.add_color_stop_rgba(1, 0.9, 0.92, 0.95, 0)
            c.set_source(g2); c.paint(); c.restore()
        c.set_source_rgba(0.88, 0.9, 0.93, 0.18 * fg); c.paint()

# ------------------------------------------------------------- bağlayıcı zaman çizelgesi
STOPS = [("BU GECE", 21.0), ("YARIN GÜN BOYU", 31.5)]
def timeline(c, h, a=1):
    y = 362; x0, x1 = 80, W - 80
    def X(hh): return x0 + (hh - 20) / (43 - 20) * (x1 - x0)
    c.set_source_rgba(*NAVY2, 0.82 * a); rrect(c, 40, y - 30, W - 80, 128, 26); c.fill()
    c.set_source_rgba(1, 1, 1, 0.25 * a); c.set_line_width(6); c.move_to(x0, y + 10); c.line_to(x1, y + 10); c.stroke()
    hx = X(max(20, min(43, h)))
    g = cairo.LinearGradient(x0, 0, hx, 0); g.add_color_stop_rgba(0, *GOLD, a); g.add_color_stop_rgba(1, 1, 0.4, 0.3, a)
    c.set_source(g); c.move_to(x0, y + 10); c.line_to(hx, y + 10); c.stroke()
    for name, sh in STOPS:
        x = X(sh); act = h >= sh - 0.3
        c.set_source_rgba(*(GOLD if act else (0.7, 0.72, 0.78)), a); c.arc(x, y + 10, 11, 0, 2 * math.pi); c.fill()
        text(c, name, x, y + 64, 30, WHITE if act else (0.7, 0.72, 0.78), align="center", alpha=a)
    # akan saat
    hh = int(h) % 24; mm = int((h % 1) * 60) // 10 * 10
    c.set_source_rgba(1, 1, 1, a); c.arc(hx, y + 10, 17, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*RED2, a); c.arc(hx, y + 10, 10, 0, 2 * math.pi); c.fill()
    lbl = f"{hh:02d}:{mm:02d}"; bx = max(110, min(W - 110, hx))
    c.set_source_rgba(*RED2, a); rrect(c, bx - 70, y - 72, 140, 50, 12); c.fill()
    text(c, lbl, bx, y - 34, 34, WHITE, align="center", alpha=a)

# ------------------------------------------------------------- kartlar
def card(c, x, y, w, hgt, a=1, col=NAVY2, al=0.84):
    c.set_source_rgba(*col, al * a); rrect(c, x, y, w, hgt, 28); c.fill()
def header(c, title, lt, y=430):
    e = ease(lt / 0.45); c.save(); c.translate((1 - e) * -1000, 0)
    c.set_source_rgb(*RED2); c.rectangle(0, y, 720, 100); c.fill(); c.set_source_rgb(1, 1, 1); c.rectangle(720, y, 24, 100); c.fill()
    text(c, title, 60, y + 70, fit(c, title, 62, 640), WHITE); c.restore()

def city_card(c, lt, delay, y, name, big, sub, sub2=None):
    e = back((lt - delay) / 0.55); a = ease((lt - delay) / 0.35)
    if a <= 0: return
    c.save(); c.translate((1 - e) * 700, 0)
    card(c, 60, y, W - 120, 280, a)
    c.set_source_rgba(*GOLD, a); c.rectangle(60, y + 30, 10, 220); c.fill()
    text(c, name, 110, y + 80, 44, GOLD, alpha=a)
    text(c, big, 110, y + 220, 140, WHITE, alpha=a)
    text(c, sub, W - 110, y + 160, fit(c, sub, 42, 480), WHITE, align="right", alpha=a)
    if sub2: text(c, sub2, W - 110, y + 225, fit(c, sub2, 36, 480), (0.75, 0.82, 0.95), bold=False, align="right", alpha=a)
    c.restore()

def s0(c, lt, d, h, t):
    e = back(lt / 0.7); a = ease(lt / 0.4)
    c.save(); c.translate(W / 2, 700); c.scale(max(0.01, e), max(0.01, e))
    c.set_source_rgba(*NAVY2, 0.8 * a); rrect(c, -330, -170, 660, 340, 40); c.fill(); logo(c, 0, 0, 560, a); c.restore()
    for i, (s, size, col, y) in enumerate([("HAVA DURUMU", 92, WHITE, 1010), ("BU GECE VE YARIN", 70, GOLD, 1100)]):
        ei = ease((lt - 0.4 - i * 0.25) / 0.5)
        if ei > 0:
            c.save(); c.translate(0, (1 - ei) * 60)
            if i == 0:
                c.set_source_rgba(*RED2, ei); c.rectangle(90, y - 82, W - 180, 108); c.fill()
            text(c, s, W / 2, y, fit(c, s, size, W - 220), col, align="center", alpha=ei); c.restore()
    ei = ease((lt - 1.1) / 0.5)
    if ei > 0:
        text(c, "İkizce  •  Malatya merkez", W / 2, 1180, 46, WHITE, align="center", alpha=ei)
        text(c, "21 Aralık akşamı  →  22 Aralık akşamı", W / 2, 1240, 38, (0.85, 0.88, 0.95), bold=False, align="center", alpha=ei)

def s1(c, lt, d, h, t):
    header(c, "BU GECE", lt)
    city_card(c, lt, 0.5, 580, "İKİZCE", "0°", "Hissedilen -3°", "Açık, ayazlı")
    city_card(c, lt, 2.6, 900, "MALATYA MERKEZ", "0°", "Hissedilen -3°", "Açık / az bulutlu")

def s2(c, lt, d, h, t):
    header(c, "YARIN İÇİN UYARI", lt)
    e = back((lt - 0.4) / 0.6); a = ease((lt - 0.4) / 0.3)
    if a > 0:
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        c.save(); c.translate(W / 2, 760); c.scale(max(0.01, e), max(0.01, e))
        c.set_source_rgba(*RED2, 0.92 * a); rrect(c, -480, -160, 960, 320, 30); c.fill()
        c.set_source_rgba(1, 1, 1, (0.4 + 0.6 * pulse) * a); c.set_line_width(8); rrect(c, -480, -160, 960, 320, 30); c.stroke()
        text(c, "⚠  DİKKAT", 0, -60, 64, WHITE, align="center", alpha=a)
        text(c, "BUZLANMA  •  DON", 0, 40, 58, WHITE, align="center", alpha=a)
        text(c, "PUS VE YER YER SİS", 0, 115, 50, (1, 0.9, 0.6), align="center", alpha=a)
        c.restore()
    for i, (who, what) in enumerate([("Sürücüler", "Yavaş, takip mesafeli"), ("Yayalar", "Kaygan zemine dikkat")]):
        ei = ease((lt - 2.4 - i * 0.5) / 0.45)
        if ei <= 0: continue
        y = 980 + i * 150
        c.save(); c.translate((1 - ei) * -800, 0)
        card(c, 60, y, W - 120, 120, ei)
        text(c, who, 110, y + 78, 44, GOLD, alpha=ei); text(c, what, W - 110, y + 78, fit(c, what, 42, 560), WHITE, align="right", alpha=ei)
        c.restore()
    a2 = ease((lt - 1.0) / 0.4)
    card(c, 170, 1245, W - 340, 66, a2, al=0.8)
    text(c, "Kaynak: Meteoroloji 13. Bölge Müdürlüğü", W / 2, 1290, 30, WHITE, bold=False, align="center", alpha=a2 * 0.9)

def chip(c, x, y, w, label, val, a):
    card(c, x, y, w, 130, a)
    text(c, label, x + w / 2, y + 50, 30, (0.75, 0.82, 0.95), bold=False, align="center", alpha=a)
    text(c, val, x + w / 2, y + 104, 42, WHITE, align="center", alpha=a)

CURVE = [(30, 0), (33, 1), (36, 4), (39, 6), (40.5, 5), (42, 2), (45, 1)]   # İkizce, yumuşatılmış eğri
def curve_v(h):
    if h <= CURVE[0][0]: return CURVE[0][1]
    for (h0, v0), (h1, v1) in zip(CURVE, CURVE[1:]):
        if h <= h1:
            k = (h - h0) / (h1 - h0); k = k * k * (3 - 2 * k); return v0 + (v1 - v0) * k
    return CURVE[-1][1]

def s3(c, lt, d, h, t):
    header(c, "YARIN GÜN BOYU", lt)
    a = ease((lt - 0.4) / 0.4)
    if a > 0:
        c.set_source_rgba(*GOLD, a); rrect(c, 60, 555, W - 120, 84, 42); c.fill()
        text(c, "SOĞUK AMA KURU BİR GÜN", W / 2, 612, 46, NAVY2, align="center", alpha=a)
    # saat saat sıcaklık eğrisi (gökyüzündeki saatle birlikte çizilir)
    a = ease((lt - 0.8) / 0.4)
    if a > 0:
        gx, gy, gw, gh = 60, 660, W - 120, 330
        card(c, gx, gy, gw, gh, a)
        text(c, "İKİZCE  •  SICAKLIK", gx + 40, gy + 55, 34, GOLD, alpha=a)
        px0, px1, py0, py1 = gx + 70, gx + gw - 50, gy + 280, gy + 100   # 0° -> py0, 8° -> py1
        X = lambda hh: px0 + (hh - 30) / 15 * (px1 - px0)
        Y = lambda v: py0 + (py1 - py0) * v / 8
        c.set_line_width(2)
        for v in (0, 4, 8):
            c.set_source_rgba(1, 1, 1, 0.15 * a); c.move_to(px0, Y(v)); c.line_to(px1, Y(v)); c.stroke()
            text(c, f"{v}°", px0 - 15, Y(v) + 10, 26, (0.75, 0.8, 0.9), bold=False, align="right", alpha=a)
        for hh, lb in [(30, "06"), (33, "09"), (36, "12"), (39, "15"), (42, "18"), (45, "21")]:
            text(c, lb, X(hh), gy + gh - 12, 24, (0.75, 0.8, 0.9), bold=False, align="center", alpha=a)
        hn = max(30, min(45, h))
        g = cairo.LinearGradient(0, py1, 0, py0); g.add_color_stop_rgba(0, 1, 0.55, 0.3, 0.45 * a); g.add_color_stop_rgba(1, 0.3, 0.6, 1, 0.08 * a)
        c.move_to(X(30), py0); hh = 30
        while hh <= hn: c.line_to(X(hh), Y(curve_v(hh))); hh += 0.25
        c.line_to(X(hn), Y(curve_v(hn))); c.line_to(X(hn), py0); c.close_path(); c.set_source(g); c.fill()
        c.set_line_width(7); c.set_line_cap(1); c.set_source_rgba(1, 0.75, 0.35, a); hh = 30
        c.move_to(X(30), Y(0))
        while hh <= hn: c.line_to(X(hh), Y(curve_v(hh))); hh += 0.25
        c.line_to(X(hn), Y(curve_v(hn))); c.stroke()
        v = curve_v(hn)
        c.set_source_rgba(1, 1, 1, a); c.arc(X(hn), Y(v), 13, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*RED2, a); c.arc(X(hn), Y(v), 7, 0, 2 * math.pi); c.fill()
        if hn >= 39.2:
            text(c, "6°", X(39), Y(6) - 22, 40, WHITE, align="center", alpha=a)
        text(c, "0°", X(30) + 30, Y(0) - 18, 34, WHITE, alpha=a)
    cw = (W - 120 - 40) / 3
    rows = [[("En düşük", "0°"), ("En yüksek", "6°"), ("Merkez en yük.", "8°")],
            [("Yağış", "Yok"), ("Rüzgâr", "Hafif"), ("Gökyüzü", "Parçalı")]]
    for r, row in enumerate(rows):
        for i, (l, val) in enumerate(row):
            ai = ease((lt - 3.0 - r * 2.0 - i * 0.2) / 0.4)
            if ai > 0:
                x, y = 60 + i * (cw + 20), 1010 + r * 140
                card(c, x, y, cw, 122, ai)
                text(c, l, x + cw / 2, y + 46, fit(c, l, 30, cw - 30), (0.75, 0.82, 0.95), bold=False, align="center", alpha=ai)
                text(c, val, x + cw / 2, y + 100, 44, WHITE, align="center", alpha=ai)
    ai = ease((lt - (d - 3.2)) / 0.5)
    if ai > 0:
        c.set_source_rgba(*NAVY2, 0.9 * ai); rrect(c, 60, 555, W - 120, 84, 42); c.fill()
        text(c, "Hava kararınca ayaz geri dönüyor", W / 2, 610, 40, GOLD, align="center", alpha=ai)

SCENES = [s0, s1, s2, s3]

def draw(c, R, i, lt, d, t):
    h0, h1 = HOURS[i]; k = lt / d; h = h0 + (h1 - h0) * (k * k * (3 - 2 * k))
    scene_bg(c, h, t)
    timeline(c, h, 1 if i else ease((lt - 1.5) / 0.5))
    c.save(); c.translate(0, 40); SCENES[i](c, lt, d, h, t); c.restore()
    R.chrome(c, t, bug=i != 0)
    # sahne geçişlerinde beyaz parlama (bağlayıcı)
    if i and lt < 0.25:
        c.set_source_rgba(1, 1, 1, 0.35 * (1 - lt / 0.25)); c.paint()

async def _tts_heyecan(text, out):
    import certifi
    ca = "/root/.ccr/ca-bundle.crt"
    if os.path.exists(ca): certifi.where = lambda: ca
    import edge_tts
    await edge_tts.Communicate(text, "tr-TR-AhmetNeural", rate="+6%", pitch="+3Hz", volume="+8%").save(out)

def main():
    G.LEAD = LEAD
    G._tts = _tts_heyecan   # kullanıcı isteği: daha heyecanlı sunucu
    G.FX = G.FX.replace("equalizer=f=3000:t=q:w=1:g=2", "equalizer=f=3000:t=q:w=1:g=4")
    if "--ses" in sys.argv:
        vd = G.voices(LINES, WORK)
        durs = [round((LEAD[i] + x + 0.6) * FPS) / FPS for i, x in enumerate(vd)]
        durs[-1] = round((durs[-1] + 1.2) * FPS) / FPS
        G.mix(durs, WORK, WORK / "mix.wav"); print(durs); return
    if "--kare" in sys.argv:
        durs = [6.5, 9, 7, 16]
    else:
        vd = G.voices(LINES, WORK)
        durs = [round((LEAD[i] + x + 0.6) * FPS) / FPS for i, x in enumerate(vd)]
        durs[-1] = round((durs[-1] + 1.2) * FPS) / FPS
        G.mix(durs, WORK, WORK / "mix.wav")
    R = G.Renderer(B)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(surf)
    acc = 0; files = []
    for i, d in enumerate(durs):
        draw(c, R, i, d * 0.75, d, acc + d * 0.75); surf.write_to_png(str(OUT / f"kare{i}.png"))
        if "--kare" in sys.argv: acc += d; continue
        tmp, fn = WORK / f"s{i}.tmp.mp4", WORK / f"s{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
        for f in range(int(round(d * FPS))):
            lt = f / FPS; draw(c, R, i, lt, d, acc + lt); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); assert p.wait() == 0; os.rename(tmp, fn); files.append(fn); acc += d
    if "--ses" in sys.argv:
        vd = G.voices(LINES, WORK)
        durs = [round((LEAD[i] + x + 0.6) * FPS) / FPS for i, x in enumerate(vd)]
        durs[-1] = round((durs[-1] + 1.2) * FPS) / FPS
        G.mix(durs, WORK, WORK / "mix.wav"); print(durs); return
    if "--kare" in sys.argv: return
    (WORK / "list.txt").write_text("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", WORK / "list.txt", "-c", "copy", WORK / "v.mp4"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", WORK / "v.mp4", "-i", WORK / "mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(OUT / "video.mp4")], check=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("kapanis_ekle.py")), str(OUT / "video.mp4")], check=True)
    print("bitti", sum(durs))

if __name__ == "__main__":
    main()
