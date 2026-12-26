"""Cümle seslerini (s01.wav … s10.wav) birleştirir; zaman çizelgesini çıkarır.
Kullanım: python3 tools/hava_sablon/ses.py /tmp/sablon/ses /tmp/sablon
Çıktı: anlatim.wav, zaman.json {"s01": başlangıç sn, …, "p": {"s02": [parça başlangıçları, cümle içi sn]}, "d": {süreler}, "son": toplam}"""
import json, sys, re, subprocess, numpy as np, soundfile as sf

src, out = sys.argv[1], sys.argv[2]
FS = 24000; t = 0.6; parts = [np.zeros(int(FS * .6))]; Z = {'p': {}, 'd': {}}
for i in range(1, 11):
    k = f's{i:02d}'; f = f'{src}/{k}.wav'
    x, fs = sf.read(f)
    if x.ndim > 1: x = x.mean(1)
    if fs != FS:
        x = np.interp(np.arange(0, len(x) * FS / fs) * fs / FS, np.arange(len(x)), x)
    nz = np.where(np.abs(x) > 0.01)[0]  # baştaki/sondaki sessizliği kırp
    if len(nz): x = x[max(0, nz[0] - int(FS * .05)):nz[-1] + int(FS * .12)]
    tmp = f'{src}/_{k}.wav'; sf.write(tmp, x, FS)
    log = subprocess.run(['ffmpeg', '-i', tmp, '-af', 'silencedetect=n=-40dB:d=0.22', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ends = [float(v) for v in re.findall(r'silence_end: ([0-9.]+)', log)]
    Z[k] = round(t, 3); Z['p'][k] = [0.0] + [round(e, 3) for e in ends if 0.3 < e < len(x) / FS - 0.3]; Z['d'][k] = round(len(x) / FS, 3)
    parts.append(x); t += len(x) / FS
    parts.append(np.zeros(int(FS * .35))); t += .35
parts.append(np.zeros(int(FS * .9))); t += .9
y = np.concatenate(parts); y = y / max(1e-6, np.abs(y).max()) * 0.89
sf.write(f'{out}/anlatim.wav', y, FS); Z['son'] = round(len(y) / FS, 3)
json.dump(Z, open(f'{out}/zaman.json', 'w'), indent=1); print(json.dumps(Z))
