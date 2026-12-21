#!/usr/bin/env python3
"""İkizce Haber Bülteni — son dakika haber videosu üreticisi.

Kullanım:  python3 tools/haber.py bulten.json --cikti /tmp/haber
Çıktı:     video.mp4 (1080x1920 Reels, Ahmet sesi, altyazılı), kare*.jpg (kontrol kareleri), plan.json

bulten.json biçimi için tools/HABER.md dosyasına bakın.
Gerekenler: ffmpeg, pip: edge-tts numpy opencv-python-headless pillow
"""
ETIKET = 'SON DAKİKA'  # bülten JSON'undaki 'etiket' alanıyla değişir (ör. 'GÜNDEM')
import argparse, asyncio, json, math, os, subprocess, sys, wave
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
NAVY = (14, 42, 82); NAVY_D = (8, 26, 54); NAVY_L = (28, 64, 118)
GOLD = (236, 179, 72); RED = (214, 35, 42); WHITE = (255, 255, 255)
SOFT = (200, 215, 240)
MONT = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_fc = {}


def F(size, w='Bold'):
    k = (size, w)
    if k not in _fc:
        if os.path.exists(MONT):
            f = ImageFont.truetype(MONT, size)
            f.set_variation_by_name(w)
        else:
            f = ImageFont.truetype(DEJAVU, size)
        _fc[k] = f
    return _fc[k]


def fit(txt, size, maxw, w='Black'):
    while size > 20 and F(size, w).getlength(txt) > maxw:
        size -= 2
    return size


def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


def back(t):
    t = max(0.0, min(1.0, t)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def rgba(w, h):
    return Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))


def to_np(im):
    return np.asarray(im.convert('RGBA'), dtype=np.uint8)


def blend(dst, spr, x, y, a=1.0):
    if a <= 0.003:
        return
    x, y = int(round(x)), int(round(y)); h, w = spr.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
    al = s[..., 3:4].astype(np.uint16)
    if a < 1:
        al = (al * int(a * 256)) >> 8
    d = dst[y0:y1, x0:x1]
    d[:] = ((s[..., :3].astype(np.uint16) * al + d.astype(np.uint16) * (255 - al)) // 255).astype(np.uint8)


def text_sprite(txt, size, w='Bold', fill=WHITE, shadow=True):
    f = F(size, w); l, t, r, b = f.getbbox(txt); pad = 14
    im = rgba(r - l + pad * 2, b - t + pad * 2)
    if shadow:
        sh = rgba(*im.size)
        ImageDraw.Draw(sh).text((pad - l + 3, pad - t + 6), txt, font=f, fill=(0, 0, 0, 160))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=fill)
    return to_np(im)


def rrect(w, h, r, fill, outline=None, width=0):
    im = rgba(w, h)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, int(w) - 1, int(h) - 1), r, fill=fill, outline=outline, width=width)
    return im


def wrap(words, f, maxw):
    lines, cur = [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if f.getlength(t) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------- logo & background ----------------
def load_logo():
    p = os.path.join(HERE, 'kanal_logo.jpg')
    im = Image.open(p).convert('RGB').resize((1080, 1080))
    a = np.asarray(im).astype(np.int32)
    dist = np.sqrt(((a - np.array(NAVY)) ** 2).sum(-1))
    return Image.fromarray(np.dstack([np.asarray(im), np.clip((dist - 12) * 6, 0, 255).astype(np.uint8)]), 'RGBA')


LOGO_A = load_logo()
LOGO_NP = np.asarray(LOGO_A)


def background():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    g = 0.55 * y + 0.25 * x
    base = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        base[..., i] = NAVY_L[i] * (1 - g) + NAVY_D[i] * g
    base[((x * W + y * H * 0.6) % 260) < 3] += 10
    rr = np.sqrt((x - 0.85) ** 2 + ((y - 0.15) * H / W) ** 2)
    base += (np.clip(0.6 - rr, 0, 1) * 60)[..., None] * np.array([0.6, 0.8, 1.0])
    return np.clip(base, 0, 255).astype(np.uint8)


BG = background()
CX = W // 2
LT_Y = 1440
SUB_Y = 1250


class Chrome:
    def __init__(self, tarih, manset, ticker):
        im = rgba(W, 200); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 190), fill=NAVY_D + (235,))
        d.rectangle((0, 186, W, 192), fill=GOLD + (255,))
        im.alpha_composite(LOGO_A.crop((150, 280, 930, 830)).resize((234, 165), Image.LANCZOS), (30, 12))
        d.text((W - 40, 58), 'İKİZCE HABER', font=F(46, 'Black'), fill=GOLD, anchor='rm')
        d.text((W - 40, 120), tarih, font=F(fit(tarih, 30, 560, 'SemiBold'), 'SemiBold'), fill=WHITE, anchor='rm')
        self.top = to_np(im)
        im = rgba(W, 190); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 96), fill=GOLD + (255,))
        d.rectangle((0, 96, W, 190), fill=NAVY_D + (245,))
        d.text((CX, 48), manset, font=F(fit(manset, 50, 1000), 'Black'), fill=NAVY_D, anchor='mm')
        self.lt = to_np(im)
        txt = '   ' + '  •  '.join([ETIKET] + ticker + ['İkizce Hizmet Merkezi']) + '  •  '
        f = F(38, 'SemiBold'); l, t, r, b = f.getbbox(txt)
        im = rgba(r - l, 94); ImageDraw.Draw(im).text((-l, 47), txt, font=f, fill=WHITE, anchor='lm')
        a = to_np(im); self.tick_w = a.shape[1]; self.tick = np.concatenate([a, a, a], 1)
        tag = rrect(250, 94, 0, RED + (255,))
        ImageDraw.Draw(tag).text((125, 47), ETIKET, font=F(fit(ETIKET, 34, 220), 'Black'), fill=WHITE, anchor='mm')
        self.tag = to_np(tag)

    def draw(self, fr, gt):
        blend(fr, self.top, 0, 0)
        blend(fr, self.lt, 0, LT_Y)
        off = int(gt * 150) % self.tick_w
        blend(fr, self.tick[:, off:off + W - 250], 250, LT_Y + 96)
        blend(fr, self.tag, 0, LT_Y + 96)


def wipe(fr, t):
    if t > 0.45:
        return
    p = t / 0.45; x = -400 + p * (W + 800)
    pts = np.array([[x, 200], [x + 160, 200], [x - 340, 1440], [x - 500, 1440]], np.int32)
    cv2.fillPoly(fr, [pts], GOLD, lineType=cv2.LINE_AA)
    cv2.fillPoly(fr, [pts + np.array([190, 0])], WHITE, lineType=cv2.LINE_AA)


def sub_chunks(text, chrome):
    f = F(50, 'Bold'); lines = wrap(text.split(), f, 880)
    out = []
    for i in range(0, len(lines), 2):
        ch = lines[i:i + 2]; lh = 66
        im = rgba(W, lh * len(ch) + 40); d = ImageDraw.Draw(im)
        bw = int(max(f.getlength(l) for l in ch)) + 60
        d.rounded_rectangle(((W - bw) // 2, 0, (W + bw) // 2, im.size[1]), 18, fill=(0, 0, 0, 175))
        for j, l in enumerate(ch):
            d.text((CX, 20 + lh * j + lh // 2), l, font=f, fill=WHITE, anchor='mm')
        out.append((to_np(im), sum(len(l) for l in ch)))
    return out


# ---------------- animation helpers ----------------
def slide(fr, spr, x, y, t, t0, dur=0.45, dx=-140, dy=0):
    p = ease((t - t0) / dur)
    blend(fr, spr, x + dx * (1 - p), y + dy * (1 - p), p)


def pop(fr, spr, cx, cy, t, t0, dur=0.4):
    if t < t0:
        return
    s = max(0.05, back((t - t0) / dur)); h, w = spr.shape[:2]
    sp = spr if abs(s - 1) < 0.01 else cv2.resize(spr, (max(1, int(w * s)), max(1, int(h * s))))
    blend(fr, sp, cx - sp.shape[1] / 2, cy - sp.shape[0] / 2, min(1, (t - t0) / 0.2))


def title_sprite(txt):
    size = fit(txt, 58, 900)
    f = F(size, 'Black'); im = rgba(f.getlength(txt) + 80, 100); d = ImageDraw.Draw(im)
    d.rectangle((0, 10, 14, 90), fill=RED)
    d.text((40, 50), txt, font=f, fill=GOLD, anchor='lm')
    return to_np(im)


def times(n, lead, vd, a=0.08, b=0.75):
    if n <= 0:
        return []
    return [lead + vd * (a + (b - a) * i / max(1, n - 1)) if n > 1 else lead + vd * a for i in range(n)]


def light_lines(fr, t, speed=900):
    for i in range(6):
        y = 300 + i * 260; x = (t * speed + i * 400) % (W + 1200) - 600
        cv2.line(fr, (int(x), y), (int(x) + 500, y - 120), (120, 100, 70), 3, cv2.LINE_AA)


# ---------------- scene types ----------------
def sc_giris(S, lead, vd, dur):
    line = to_np(rrect(700, 10, 5, RED + (255,)))
    sub = text_sprite('HABER BÜLTENİ', 92, 'Black', GOLD)
    pill = rrect(400, 84, 42, RED + (255,))
    ImageDraw.Draw(pill).text((215, 42), ETIKET, font=F(fit(ETIKET, 44, 340), 'Black'), fill=WHITE, anchor='mm')
    pill = to_np(pill)

    def draw(fr, t, gt):
        light_lines(fr, t)
        p = ease(t / 1.0); s = 0.55 + 0.4 * p
        lg = cv2.resize(LOGO_NP, (int(1080 * s), int(1080 * s)), interpolation=cv2.INTER_AREA)
        blend(fr, lg, CX - lg.shape[1] / 2, 700 - lg.shape[0] / 2, p)
        lw = int(700 * ease((t - 0.9) / 0.5))
        if lw > 2:
            blend(fr, line[:, :lw], CX - 350, 1170, 1)
        slide(fr, sub, CX - sub.shape[1] / 2, 1200, t, 1.1, dx=0, dy=80)
        if t > 1.4 and int(t * 3) % 2 == 0:
            pop(fr, pill, CX, 300, t, 1.4)
    return draw, False


def sc_manset(S, lead, vd, dur):
    ust = S.get('ust', 'SON DAKİKA')
    banner = rrect(640, 120, 14, RED + (255,))
    ImageDraw.Draw(banner).text((320, 60), ust, font=F(fit(ust, 70, 600), 'Black'), fill=WHITE, anchor='mm')
    banner = to_np(banner)
    l1 = text_sprite(S.get('satir1', ''), fit(S.get('satir1', ''), 120, 940), 'Black') if S.get('satir1') else None
    big = S.get('buyuk', '')
    l2 = text_sprite(big, fit(big, 260, 960), 'Black', GOLD) if big else None
    l3 = text_sprite(S.get('satir2', ''), fit(S.get('satir2', ''), 70, 960), 'Black') if S.get('satir2') else None
    info = None
    if S.get('bilgi'):
        info = rrect(940, 90, 45, (255, 255, 255, 40))
        ImageDraw.Draw(info).text((470, 45), S['bilgi'], font=F(fit(S['bilgi'], 40, 880, 'Bold'), 'Bold'), fill=WHITE, anchor='mm')
        info = to_np(info)
    noise = np.random.default_rng(3).normal(0, 1, 4000)

    def draw(fr, t, gt):
        for k in range(4):
            ph = ((t * 0.7 + k / 4) % 1); r = int(120 + ph * 520); a = (1 - ph) * 0.5
            ov = fr.copy(); cv2.circle(ov, (CX, 780), r, GOLD, 5, cv2.LINE_AA)
            cv2.addWeighted(ov, a, fr, 1 - a, 0, fr)
        shake = int(6 * math.sin(t * 40)) if 0.2 < t < 0.7 else 0
        slide(fr, banner, CX - 320 + shake, 250, t, 0.15, dx=-700)
        if l1 is not None:
            slide(fr, l1, CX - l1.shape[1] / 2, 400, t, 0.45, dx=0, dy=60)
        if l2 is not None:
            pop(fr, l2, CX, 790, t, 0.75, dur=0.5)
        if l3 is not None:
            slide(fr, l3, CX - l3.shape[1] / 2, 950, t, 1.05, dx=0, dy=60)
        if info is not None:
            slide(fr, info, CX - 470, 1080, t, 1.4, dx=0, dy=40)
        xs = np.arange(60, 960)
        env = np.exp(-((((xs + t * 240) % 1400) - 500) / 90.0) ** 2) * 55 + 6
        ys = 1205 + noise[(xs + int(t * 240)) % 4000] * env * 0.5
        if S.get('sismograf', True):
            cv2.polylines(fr, [np.stack([xs, ys], 1).astype(np.int32)], False, (255, 120, 120), 3, cv2.LINE_AA)
        if t < 0.3:  # red flash
            a = (0.3 - t) / 0.3 * 0.55
            fr[:] = (fr * (1 - a) + np.array(RED) * a).astype(np.uint8)
    return draw, True


ACCENTS = [GOLD, (90, 170, 255), RED, (40, 170, 90)]


def stat_card(label, value, unit, accent):
    im = rrect(920, 230, 26, (255, 255, 255, 28), outline=(255, 255, 255, 60), width=2); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 18, 229), 9, fill=accent)
    d.text((60, 62), label, font=F(fit(label, 38, 820, 'Bold'), 'Bold'), fill=SOFT, anchor='lm')
    vs = fit(value, 110, 700 - (F(50, 'Bold').getlength(unit) if unit else 0))
    d.text((60, 158), value, font=F(vs, 'Black'), fill=WHITE, anchor='lm')
    if unit:
        d.text((60 + F(vs, 'Black').getlength(value) + 20, 172), unit, font=F(50, 'Bold'), fill=accent, anchor='lm')
    return to_np(im)


def sc_kartlar(S, lead, vd, dur):
    ttl = title_sprite(S.get('baslik', ''))
    cards = [stat_card(c.get('etiket', ''), str(c.get('deger', '')), c.get('birim', ''), ACCENTS[i % 4])
             for i, c in enumerate(S.get('kartlar', [])[:3])]
    st = times(len(cards), lead, vd)

    def draw(fr, t, gt):
        slide(fr, ttl, 60, 250, t, 0.15)
        for i, c in enumerate(cards):
            slide(fr, c, 80, 400 + i * 270, t, st[i], dx=-1100)
    return draw, True


def chip(txt, hl=False):
    f = F(fit(txt, 52, 400), 'Black'); w = int(f.getlength(txt)) + 90
    im = rrect(w, 110, 55, (GOLD + (255,)) if hl else (255, 255, 255, 235))
    ImageDraw.Draw(im).text((w // 2, 55), txt, font=f, fill=NAVY_D, anchor='mm')
    return to_np(im)


def sc_etiketler(S, lead, vd, dur):
    ttl = title_sprite(S.get('baslik', ''))
    names = S.get('etiketler', [])[:7]
    chips = [chip(n, i == 0) for i, n in enumerate(names)]
    pos = [(CX, 470)] + [((300 if j % 2 == 0 else 780), 620 + (j // 2) * 150) for j in range(6)]
    sayac = S.get('sayac')
    st = times(len(chips), lead, vd, 0.05, 0.45)
    t0 = lead + vd * 0.55
    lab = src = None
    if sayac:
        lab = text_sprite(sayac.get('etiket', ''), fit(sayac.get('etiket', ''), 64, 940), 'Black')
        src = text_sprite(sayac.get('kaynak', ''), 36, 'SemiBold', SOFT) if sayac.get('kaynak') else None
    base_y = 640 + ((len(names) - 1 + 1) // 2) * 150 - 150 if len(names) > 1 else 560
    nums = {}

    def draw(fr, t, gt):
        slide(fr, ttl, 60, 250, t, 0.15)
        for i, c in enumerate(chips):
            pop(fr, c, pos[i][0], pos[i][1], t, st[i])
        if sayac and t >= t0:
            val = sayac.get('deger', 0)
            try:
                v = float(str(val).replace(',', '.')); isnum = True
            except ValueError:
                isnum = False
            if isnum and v == int(v):
                n = str(int(round(v * ease((t - t0) / 1.4))))
            else:
                n = str(val)
            if n not in nums:
                nums[n] = text_sprite(n, fit(n, 230, 940), 'Black', GOLD)
            sp = nums[n]; a = min(1, (t - t0) / 0.3)
            y = min(base_y + 80, 860)
            blend(fr, sp, CX - sp.shape[1] / 2, y, a)
            blend(fr, lab, CX - lab.shape[1] / 2, y + 240, a)
            if src is not None:
                blend(fr, src, CX - src.shape[1] / 2, y + 325, a)
    return draw, True


ICON_COL = {'ok': (40, 170, 90), '!': (235, 140, 30), 're': (60, 130, 230), 'i': (60, 130, 230), 'x': RED}


def row(icon, txt):
    im = rrect(940, 170, 24, (255, 255, 255, 30)); d = ImageDraw.Draw(im)
    d.ellipse((30, 30, 140, 140), fill=ICON_COL.get(icon, (60, 130, 230)))
    if icon == 'ok':
        d.line([(58, 88), (78, 110), (114, 62)], fill=WHITE, width=12, joint='curve')
    elif icon == '!':
        d.text((85, 85), '!', font=F(80, 'Black'), fill=WHITE, anchor='mm')
    elif icon == 'x':
        d.line([(62, 62), (108, 108)], fill=WHITE, width=12); d.line([(108, 62), (62, 108)], fill=WHITE, width=12)
    elif icon == 're':
        d.arc((55, 55, 115, 115), 40, 330, fill=WHITE, width=10)
        d.polygon([(112, 60), (120, 88), (94, 80)], fill=WHITE)
    else:
        d.text((85, 85), 'i', font=F(80, 'Black'), fill=WHITE, anchor='mm')
    size = 44
    while True:
        f = F(size, 'Bold'); lines = wrap(txt.split(), f, 740)
        if len(lines) <= 2 or size <= 32:
            break
        size -= 2
    for i, l in enumerate(lines[:2]):
        d.text((170, 85 + (i - (min(2, len(lines)) - 1) / 2) * (size + 12)), l, font=f, fill=WHITE, anchor='lm')
    return to_np(im)


def sc_liste(S, lead, vd, dur):
    ttl = title_sprite(S.get('baslik', ''))
    who = None
    if S.get('kisi'):
        k = S['kisi']; who = rrect(940, 150, 24, GOLD + (255,)); d = ImageDraw.Draw(who)
        d.text((40, 50), k.get('unvan', ''), font=F(fit(k.get('unvan', ''), 36, 860, 'Bold'), 'Bold'), fill=NAVY_D, anchor='lm')
        d.text((40, 105), k.get('ad', ''), font=F(fit(k.get('ad', ''), 60, 860), 'Black'), fill=NAVY_D, anchor='lm')
        who = to_np(who)
    rows = [row(r.get('ikon', 'i'), r.get('metin', '')) for r in S.get('satirlar', [])[:4 if who is None else 3]]
    y0 = 590 if who is not None else 400
    st = times(len(rows), lead, vd, 0.12, 0.78)

    def draw(fr, t, gt):
        slide(fr, ttl, 60, 250, t, 0.15)
        if who is not None:
            slide(fr, who, 70, 390, t, 0.5, dx=0, dy=60)
        for i, r in enumerate(rows):
            slide(fr, r, 70, y0 + i * 200, t, st[i], dx=1100)
    return draw, True


KUTU_COL = [(240, 130, 30), (40, 90, 200), (40, 120, 70), RED, RED, GOLD]


def sc_kutular(S, lead, vd, dur):
    ttl = title_sprite(S.get('baslik', ''))
    sp = []
    for i, txt in enumerate(S.get('kutular', [])[:6]):
        im = rrect(440, 150, 24, (255, 255, 255, 235)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 20, 149), 10, fill=KUTU_COL[i % 6])
        d.text((230, 75), txt, font=F(fit(txt, 50, 380), 'Black'), fill=NAVY_D, anchor='mm')
        sp.append(to_np(im))
    alt = text_sprite(S['alt'], fit(S['alt'], 60, 940), 'Black', GOLD) if S.get('alt') else None
    st = times(len(sp), lead, vd, 0.05, 0.6)

    def draw(fr, t, gt):
        slide(fr, ttl, 60, 250, t, 0.15)
        for i, s in enumerate(sp):
            x = 70 if i % 2 == 0 else 570; y = 420 + (i // 2) * 200
            pop(fr, s, x + 220, y + 75, t, st[i])
        if alt is not None:
            blend(fr, alt, CX - alt.shape[1] / 2, 420 + ((len(sp) + 1) // 2) * 200 + 40, ease((t - (lead + vd * 0.7)) / 0.4))
    return draw, True


def sc_uyari(S, lead, vd, dur):
    hz = rgba(W + 200, 130); d = ImageDraw.Draw(hz)
    d.rectangle((0, 0, W + 200, 130), fill=(250, 200, 30))
    for x in range(0, W + 400, 90):
        d.polygon([(x, 0), (x + 45, 0), (x - 85, 130), (x - 130, 130)], fill=(20, 20, 20))
    hz = to_np(hz)
    head = text_sprite(S.get('baslik', 'DİKKAT!'), fit(S.get('baslik', 'DİKKAT!'), 130, 940), 'Black', (250, 200, 30))
    tri = rgba(220, 200); d = ImageDraw.Draw(tri)
    d.polygon([(110, 10), (210, 190), (10, 190)], fill=(250, 200, 30))
    d.text((110, 125), '!', font=F(110, 'Black'), fill=(20, 20, 20), anchor='mm')
    tri = to_np(tri)
    sp = []
    for l in S.get('satirlar', [])[:3]:
        im = rrect(940, 130, 20, (0, 0, 0, 110)); dd = ImageDraw.Draw(im)
        dd.rectangle((0, 0, 14, 129), fill=(250, 200, 30))
        dd.text((50, 65), l, font=F(fit(l, 52, 860, 'Bold'), 'Bold'), fill=WHITE, anchor='lm')
        sp.append(to_np(im))
    st = times(len(sp), lead, vd, 0.12, 0.65)

    def draw(fr, t, gt):
        blend(fr, hz, -(int(t * 120) % 90), 215)
        s = 1 + 0.06 * math.sin(t * 8)
        tr = cv2.resize(tri, (int(220 * s), int(200 * s)))
        blend(fr, tr, CX - tr.shape[1] / 2, 440 - tr.shape[0] / 2, ease(t / 0.4))
        pop(fr, head, CX, 640, t, 0.3)
        for i, s_ in enumerate(sp):
            slide(fr, s_, 70, 760 + i * 160, t, st[i], dx=-1100)
    return draw, True


def sc_kapanis(S, lead, vd, dur):
    l1t = S.get('baslik', 'TAKİPTE KALIN')
    l1 = text_sprite(l1t, fit(l1t, 84, 960), 'Black', GOLD)
    l2 = text_sprite('Sıcak gelişmelerden haberdar olmak için', 40, 'SemiBold')
    l3 = text_sprite('@ikizce_hizmet_merkezi', 46, 'Bold', SOFT)
    btn = rrect(560, 120, 60, RED + (255,))
    ImageDraw.Draw(btn).text((280, 60), 'TAKİP ET', font=F(62, 'Black'), fill=WHITE, anchor='mm')
    btn = to_np(btn)
    tb = lead + vd * 0.3

    def draw(fr, t, gt):
        light_lines(fr, t, 700)
        p = ease(t / 0.8); s = 0.7 + 0.15 * p
        lg = cv2.resize(LOGO_NP, (int(1080 * s), int(1080 * s)), interpolation=cv2.INTER_AREA)
        blend(fr, lg, CX - lg.shape[1] / 2, 600 - lg.shape[0] / 2, p)
        slide(fr, l1, CX - l1.shape[1] / 2, 1010, t, 0.5, dx=0, dy=60)
        slide(fr, l2, CX - l2.shape[1] / 2, 1120, t, tb - 0.4, dx=0, dy=40)
        if t > tb:
            pul = 1 + 0.05 * math.sin((t - tb) * 7)
            pop(fr, cv2.resize(btn, (int(560 * pul), int(120 * pul))), CX, 1260, t, tb)
        slide(fr, l3, CX - l3.shape[1] / 2, 1360, t, tb + 0.4, dx=0, dy=40)
        if t > dur - 0.7:
            a = ease((t - (dur - 0.7)) / 0.7)
            fr[:] = (fr * (1 - a) + np.array(NAVY_D) * a).astype(np.uint8)
    return draw, False


SCENES = {'giris': sc_giris, 'manset': sc_manset, 'kartlar': sc_kartlar, 'etiketler': sc_etiketler,
          'liste': sc_liste, 'kutular': sc_kutular, 'uyari': sc_uyari, 'kapanis': sc_kapanis}


# ---------------- voice ----------------
def tts(items, outdir):
    try:
        import certifi
        ca = os.path.expanduser('~/.ccr/ca-bundle.crt')
        if os.path.exists(ca):
            certifi.where = lambda: ca
    except ImportError:
        pass
    import edge_tts
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')

    async def one(text, path):
        kw = {'proxy': proxy} if proxy else {}
        for attempt in range(3):
            try:
                await edge_tts.Communicate(text, 'tr-TR-AhmetNeural', **kw).save(path)
                if os.path.getsize(path) > 1000:
                    return
            except Exception as e:
                print('ses hatası, tekrar:', e, file=sys.stderr)
                await asyncio.sleep(3)
        raise RuntimeError('Ahmet sesi üretilemedi')

    async def run():
        for text, path in items:
            await one(text, path)
    asyncio.run(run())


def adur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def pcm(path, sr):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(sr), '-'])
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def make_audio(plan, out, total):
    SR = 48000; N = int(total * SR) + SR; t = np.arange(N) / SR
    voice = np.zeros(N, np.float32)
    for p in plan:
        v = pcm(p['ses'], SR); st = int((p['g0'] + p['lead']) * SR)
        voice[st:st + len(v)] += v[:max(0, N - st)] * 1.15
    music = np.zeros(N, np.float32); rng = np.random.default_rng(1)
    beat = 60 / 112; bar = beat * 4
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
    for i, ch in enumerate(chords * 40):
        s0 = i * bar * 2
        if s0 > total:
            break
        a = int(s0 * SR); b = min(N, int((s0 + bar * 2) * SR)); tt = t[a:b] - s0
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (bar * 2 - tt) / 0.6)
        music[a:b] += 0.05 * env * sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) for f in ch)
    for kk in range(int(total / beat)):
        a = int(kk * beat * SR); L = int(0.25 * SR)
        if a + L >= N:
            break
        tt = np.arange(L) / SR
        music[a:a + L] += 0.35 * np.sin(2 * np.pi * (50 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
        o = int((kk * beat + beat / 2) * SR); L2 = int(0.05 * SR)
        if o + L2 < N:
            music[o:o + L2] += 0.04 * rng.normal(0, 1, L2) * np.exp(-np.arange(L2) / SR * 80)
    HL = int(2.5 * SR); ht = np.arange(HL) / SR
    hit = sum(np.sin(2 * np.pi * f * ht) for f in [110, 220, 261.63, 329.63, 440]) * np.exp(-ht * 2.2) * 0.12
    hit += np.sin(2 * np.pi * 45 * ht) * np.exp(-ht * 6) * 0.5
    L = int(1.2 * SR); tt = np.arange(L) / SR
    music[:L] += np.convolve(rng.normal(0, 1, L) * (tt / 1.2) ** 2 * 0.15, np.ones(30) / 30, 'same')
    for at in [1.2, total - 3.0]:
        a = int(at * SR); music[a:a + HL] += hit[:max(0, min(HL, N - a))]
    # whoosh on every scene change + extra hit on headline
    WL = int(0.5 * SR); wt = np.arange(WL) / SR
    whoosh = np.convolve(rng.normal(0, 1, WL), np.ones(40) / 40, 'same') * np.sin(np.pi * wt / 0.5) ** 2 * 0.35
    for p in plan[1:]:
        a = int(max(0, p['g0'] - 0.2) * SR); music[a:a + WL] += whoosh[:max(0, min(WL, N - a))]
        if p['tur'] == 'manset':
            a = int(p['g0'] * SR); music[a:a + HL] += hit[:max(0, min(HL, N - a))] * 0.8
    k = int(0.15 * SR)
    duck = 1 - 0.65 * np.clip(np.convolve(np.abs(voice), np.ones(k) / k, 'same') / 0.04, 0, 1)
    mix = voice + music * duck * 0.8
    end = int(total * SR); fo = int(1.5 * SR)
    mix = mix[:end]; mix[end - fo:end] *= np.linspace(1, 0, fo)
    mix /= max(1e-6, np.abs(mix).max() / 0.95)
    with wave.open(out, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('json'); ap.add_argument('--cikti', default='/tmp/haber')
    ap.add_argument('--sadece-kare', action='store_true', help='video kodlamadan yalnız kontrol karelerini çiz')
    a = ap.parse_args()
    B = json.load(open(a.json, encoding='utf-8'))
    out = a.cikti; os.makedirs(os.path.join(out, 'ses'), exist_ok=True); os.makedirs(os.path.join(out, 'parca'), exist_ok=True)
    sc = B['sahneler']
    assert sc[0]['tur'] == 'giris' and sc[-1]['tur'] == 'kapanis', 'ilk sahne giris, son sahne kapanis olmalı'
    items = [(s['say'], os.path.join(out, 'ses', f'{i:02d}.mp3')) for i, s in enumerate(sc)]
    tts([it for it in items if not os.path.exists(it[1])], out)
    global ETIKET; ETIKET = B.get('etiket', 'SON DAKİKA')
    chrome = Chrome(B.get('tarih', ''), B['manset'], B.get('ticker', []))
    plan, g = [], 0.0
    for i, s in enumerate(sc):
        vd = adur(items[i][1])
        lead = 1.3 if s['tur'] == 'giris' else 0.45
        tail = 2.2 if s['tur'] == 'kapanis' else 0.55
        n = int(round((lead + vd + tail) * FPS))
        plan.append(dict(tur=s['tur'], ses=items[i][1], vd=vd, lead=lead, n=n, g0=g)); g += n / FPS
    json.dump(plan, open(os.path.join(out, 'plan.json'), 'w'), indent=1)

    def make(i):
        s, p = sc[i], plan[i]
        draw, has_chrome = SCENES[s['tur']](s, p['lead'], p['vd'], p['n'] / FPS)
        subs = sub_chunks(s.get('sub', s['say']), has_chrome); tot = sum(c for _, c in subs) or 1
        wins, acc = [], 0
        for spr, c in subs:
            a0 = p['lead'] + p['vd'] * acc / tot; acc += c
            wins.append((a0, p['lead'] + p['vd'] * acc / tot, spr))

        def frame(k):
            t = k / FPS; gt = p['g0'] + t; fr = BG.copy()
            draw(fr, t, gt)
            if has_chrome:
                chrome.draw(fr, gt); wipe(fr, t)
            for a0, b0, spr in wins:
                if a0 - 0.05 <= t < b0 + 0.1:
                    blend(fr, spr, 0, SUB_Y + (0 if has_chrome else 330) + (spr.shape[0] < 120) * 33, min(1, (t - a0 + 0.05) / 0.12))
                    break
            return fr
        return frame

    # control stills: late in each scene, when everything is on screen
    for i in range(len(sc)):
        f = make(i)
        Image.fromarray(f(int(plan[i]['n'] * 0.85))).save(os.path.join(out, f'kare{i}.jpg'), quality=88)
    if a.sadece_kare:
        print('kareler hazır:', out); return
    lst = []
    for i in range(len(sc)):
        f = make(i); tmp = os.path.join(out, 'parca', f'{i:02d}.tmp.mp4'); fin = os.path.join(out, 'parca', f'{i:02d}.mp4')
        pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for k in range(plan[i]['n']):
            pr.stdin.write(f(k).tobytes())
        pr.stdin.close()
        if pr.wait() != 0:
            raise RuntimeError('ffmpeg hata verdi')
        os.replace(tmp, fin); lst.append(fin); print('sahne', i, sc[i]['tur'], 'tamam', flush=True)
    with open(os.path.join(out, 'liste.txt'), 'w') as fh:
        fh.write(''.join(f"file '{p}'\n" for p in lst))
    total = g
    make_audio(plan, os.path.join(out, 'mix.wav'), total)
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(out, 'liste.txt'), '-c', 'copy', os.path.join(out, 'sessiz.mp4')])
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(out, 'sessiz.mp4'), '-i', os.path.join(out, 'mix.wav'),
                           '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest',
                           '-movflags', '+faststart', os.path.join(out, 'video.mp4')])
    # Kullanıcı isteği: bütün videoların sonuna sayfa tanıtım kapanışı
    subprocess.check_call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kapanis_ekle.py'), os.path.join(out, 'video.mp4')])
    total += 12.1
    print('video hazır:', os.path.join(out, 'video.mp4'), f'{total:.1f} sn')


if __name__ == '__main__':
    main()
