"""Reklam kartı (kapanis.mp4) üstünde tanıtılan hizmete animasyonlu işaret.
Kullanım: python3 kart_isaret.py CIKIS.mp4 [eczane|hava]   (varsayılan: eczane)"""
import math, subprocess, cairocffi as cairo, numpy as np, wave

import os, sys
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'kapanis.mp4')
OUT = os.path.abspath(sys.argv[1])
W, H, FPS = 1080, 1920, 30
DUR = 12.766
N = int(DUR * FPS) + 1
HIZMET = sys.argv[2] if len(sys.argv) > 2 else 'eczane'
# T0: işaret başlangıcı (hizmet seslendirmede anılmadan hemen önce); CX, CY, RX, RY: elips; BX, BY: rozet; OK: rozetten elipse ok
AYAR = {
    'eczane': dict(T0=7.35, CX=320, CY=911, RX=232, RY=50, BX=200, BY=1036,
                   OK=((292, 1008), (296, 995), (300, 985), (302, 972)), UC=(302, 970)),
    'hava':   dict(T0=6.50, CX=760, CY=849, RX=205, RY=48, BX=878, BY=1002,
                   OK=((912, 974), (918, 952), (921, 928), (917, 905)), UC=(916, 901)),
}[HIZMET]
T0 = AYAR['T0']
FADE0, FADE1 = 11.95, 12.6
CX, CY, RX, RY = AYAR['CX'], AYAR['CY'], AYAR['RX'], AYAR['RY']
RED = (0.86, 0.12, 0.17)
GOLD = (1.0, 0.81, 0.35)

def eout(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0., min(1., x)); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if t < T0: return s
    c = cairo.Context(s)
    e = t - T0
    fade = 1.0 if t < FADE0 else max(0., 1 - (t - FADE0) / (FADE1 - FADE0))
    # spot ışığı: hizmet listesinin geri kalanını hafif karart
    sa = eout(e / 0.4) * 0.45 * fade
    c.rectangle(90, 815, 900, 200)
    c.new_sub_path(); c.save(); c.translate(CX, CY); c.scale(RX + 6, RY + 10); c.arc_negative(0, 0, 1, 0, -2 * math.pi); c.restore()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgba(0.02, 0.04, 0.12, sa); c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    # çizilen kırmızı elips (el çizimi hissi, uçları üst üste biner)
    p = eout(e / 0.6)
    pulse = 1 + 0.025 * math.sin(e * 6) if e > 0.6 else 1
    for glow, width, a in ((1, 22, 0.25), (0, 9, 1.0)):
        c.save(); c.translate(CX, CY); c.rotate(-0.035); c.scale(RX * pulse, RY * pulse)
        c.arc(0, 0, 1, math.pi * 0.95, math.pi * 0.95 + p * 2.15 * math.pi); c.restore()
        c.set_line_width(width); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(*RED, a * fade); c.stroke()
    # parıltı halkası (bir kez)
    if 0.55 < e < 1.25:
        k = (e - 0.55) / 0.7
        c.save(); c.translate(CX, CY); c.scale(RX * (1 + 0.25 * k), RY * (1 + 0.9 * k)); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.7 * (1 - k) * fade); c.stroke()
    # rozet: "✓ BU PAYLAŞIM"
    if e > 0.45:
        sc = back((e - 0.45) / 0.45)
        bx, by = AYAR['BX'], AYAR['BY']
        c.save(); c.translate(bx, by); c.rotate(-0.06); c.scale(sc, sc)
        c.select_font_face('Montserrat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30)
        txt = 'BU PAYLAŞIM'
        tw = c.text_extents(txt)[4]; bw = tw + 76; bh = 50
        x0, y0 = -bw / 2, -bh / 2; r = 25
        c.new_path(); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.arc(x0 + bw - r, y0 + r, r, 1.5 * math.pi, 0)
        c.arc(x0 + bw - r, y0 + bh - r, r, 0, .5 * math.pi); c.arc(x0 + r, y0 + bh - r, r, .5 * math.pi, math.pi); c.close_path()
        c.set_source_rgba(*RED, fade); c.fill_preserve(); c.set_line_width(3); c.set_source_rgba(1, 1, 1, 0.9 * fade); c.stroke()
        # tik
        c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        tx = x0 + 20
        c.move_to(tx, 1); c.line_to(tx + 9, 10); c.line_to(tx + 25, -9); c.set_source_rgba(1, 1, 1, fade); c.stroke()
        c.move_to(x0 + 56, 10); c.show_text(txt)
        c.restore()
        # rozetten elipse küçük ok
        a2 = eout((e - 0.7) / 0.3) * fade
        if a2 > 0:
            (x0_, y0_), (x1_, y1_), (x2_, y2_), (x3_, y3_) = AYAR['OK']
            c.move_to(x0_, y0_); c.curve_to(x1_, y1_, x2_, y2_, x3_, y3_)
            c.set_line_width(5); c.set_source_rgba(1, 1, 1, a2); c.stroke()
            ux, uy = AYAR['UC']; ang = math.atan2(uy - y2_, ux - x2_)
            for d_ in (2.5, -2.5):
                c.move_to(ux, uy); c.line_to(ux - 14 * math.cos(ang + d_ * 0.25), uy - 14 * math.sin(ang + d_ * 0.25))
            c.stroke()
    # yanıp sönen kıvılcımlar
    if e > 0.6:
        for i, (ox, oy) in enumerate(((CX + RX + 20, CY - 40), (CX - RX - 10, CY - 45), (CX + RX - 30, CY + 52))):
            a = (0.5 + 0.5 * math.sin(e * 7 + i * 2.1)) * fade
            c.save(); c.translate(ox, oy); c.set_source_rgba(*GOLD, a)
            for ang in range(4):
                c.save(); c.rotate(ang * math.pi / 2); c.move_to(0, -16); c.line_to(4, 0); c.line_to(-4, 0); c.close_path(); c.fill(); c.restore()
            c.restore()
    return s

# efekt sesi: işaret çizilirken "vuş" + rozet çıkınca "ding"
sr = 48000
def ses():
    n = int(DUR * sr); a = np.zeros(n)
    i0 = int(T0 * sr); L = int(0.45 * sr); tt = np.arange(L) / sr
    noise = np.random.default_rng(1).standard_normal(L)
    env = np.sin(np.pi * tt / 0.45) ** 2
    sw = np.convolve(noise, np.ones(30) / 30, 'same') * env * 0.18
    a[i0:i0 + L] += sw
    i1 = int((T0 + 0.55) * sr); L2 = int(0.9 * sr); t2 = np.arange(L2) / sr
    ding = (np.sin(2 * np.pi * 1568 * t2) + 0.5 * np.sin(2 * np.pi * 2349 * t2)) * np.exp(-t2 * 6) * 0.22
    a[i1:i1 + L2] += ding
    a = np.clip(a, -1, 1)
    with wave.open(OUT+'.fx.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())
ses()

p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-i', SRC,
    '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
    '-i', OUT+'.fx.wav',
    '-filter_complex', '[0:v][1:v]overlay=0:0:shortest=1[v];[0:a][2:a]amix=inputs=2:duration=first:normalize=0[a]',
    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(N):
    s = frame(i / FPS); s.flush()
    p.stdin.write(bytes(s.get_data()))
p.stdin.close(); p.wait()
print('ok', OUT)
