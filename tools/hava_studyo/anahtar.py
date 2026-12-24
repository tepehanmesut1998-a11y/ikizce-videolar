# Canva yeşil fon klibi -> şeffaf PNG kareleri (oran + koyu piksel anahtarı). kullanım: anahtar.py klip.mp4 klasor kesim_sn
import sys, os, subprocess, numpy as np
from PIL import Image
src, out, kes = sys.argv[1], sys.argv[2], float(sys.argv[3]); os.makedirs(out, exist_ok=True)
W, H = 768, 1344
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-t', str(kes), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
i = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
    r, g, bl = a[..., 0], a[..., 1], a[..., 2]
    d = (g - np.maximum(r, bl)) / (g + 1)          # yeşillik oranı
    da = g - np.maximum(r, bl)
    al = 1 - np.clip((d - 0.03) / 0.09, 0, 1) * np.clip((da - 4) / 6, 0, 1)
    g2 = np.minimum(g, np.maximum(r, bl) * 1.04)   # yeşil taşmayı temizle
    rgba = np.dstack([r, g2, bl, al * 255]).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(f'{out}/{i:05d}.png', compress_level=1); i += 1
print(out, i)
