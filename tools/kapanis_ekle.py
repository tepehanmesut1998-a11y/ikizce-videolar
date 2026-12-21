#!/usr/bin/env python3
"""Her videonun sonuna İkizce Hizmet Merkezi tanıtım kapanışını (tools/kapanis.mp4) ekler.

Kullanım:  python3 tools/kapanis_ekle.py GIRIS.mp4 [CIKIS.mp4]
CIKIS verilmezse GIRIS dosyasının üzerine yazılır.

Kapanış (~12 sn): ışıldayan çerçeve, zıplayan logo, beğen / yorum / paylaş / kaydet
dokunuşları, "Takip Et -> Takip Ediliyor" animasyonu, Ahmet sesi, altyazı ve efekt sesleri.
Kullanıcının isteği (21 Aralık 2026): bundan sonra BÜTÜN videoların sonuna eklenir.
"""
import os, subprocess, sys, tempfile

KAPANIS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kapanis.mp4')


def ses_var_mi(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    return bool(out)


def ekle(giris, cikis=None):
    cikis = cikis or giris
    if not os.path.exists(KAPANIS):
        raise FileNotFoundError(KAPANIS)
    fd, tmp = tempfile.mkstemp(suffix='.mp4', dir=os.path.dirname(os.path.abspath(cikis)) or '.')
    os.close(fd)
    norm_v = 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p'
    norm_a = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo'
    args = ['ffmpeg', '-y', '-v', 'error', '-i', giris, '-i', KAPANIS]
    if ses_var_mi(giris):
        fc = (f'[0:v]{norm_v}[v0];[0:a]{norm_a}[a0];[1:v]{norm_v}[v1];[1:a]{norm_a}[a1];'
              '[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]')
    else:
        args += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
        sure = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                              '-of', 'csv=p=0', giris]))
        fc = (f'[0:v]{norm_v}[v0];[2:a]{norm_a},atrim=0:{sure:.3f}[a0];[1:v]{norm_v}[v1];[1:a]{norm_a}[a1];'
              '[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]')
    args += ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast',
             '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', tmp]
    subprocess.run(args, check=True)
    os.replace(tmp, cikis)
    return cikis


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print('kapanış eklendi:', ekle(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
