# Günlük hava durumu bülteni — çalışma talimatı

Her sabah zamanlanmış görev bu adımları izler.

1. Kurulum: `pip install --break-system-packages cairocffi edge-tts soundfile numpy` (ffmpeg ve DejaVu fontları gerekli).
2. Üret: `python3 tools/gunluk.py --cikti /tmp/bulten` → `video.mp4`, `aciklama.txt`, `bulten.json`, `kare0..5.png`.
3. Kontrol: `kare*.png` dosyalarına bak; yazılar taşmamış, rakamlar `bulten.json` ile aynı olmalı.
4. Yayınla: videoyu `videolar/YYYY-MM-DD-hava-durumu.mp4` olarak commit edip `main`'e push et.
   GitHub Pages linki: `https://tepehanmesut1998-a11y.github.io/ikizce-videolar/videolar/YYYY-MM-DD-hava-durumu.mp4`
   `content-type: video/mp4` dönene kadar bekle (genelde 1–2 dk).
5. Taslak: Zapier Storage `ikizce_draft` anahtarına `{"videoUrl": "<link>", "caption": "<aciklama.txt>"}` (JSON) yaz.
6. Onay: Telegram (Zapier, chat_id `7446510743`) HTML biçimli, link önizlemesi açık mesaj:
   ilk satır `<a href="<link>">▶️ Videoyu izlemek için dokunun</a>`, sonra `<b>🎬 ONAY BEKLİYOR — Instagram Reels</b>`,
   açıklamanın tamamı, düğmeler: `✅ Onay` → `https://t.me/ikizcehizmet_bot?start=onay`, `❌ İptal` → `https://t.me/ikizcehizmet_bot?start=iptal`.

Onay'a basılınca "İkizce Telegram Onay ve Instagram Paylaşım" iş akışı videoyu Reels olarak paylaşır.
Instagram'a doğrudan hiçbir şey paylaşılmaz; paylaşım yalnızca kullanıcının Onay'ı ile olur.


## Kapanış (BÜTÜN videolar için zorunlu)
Kullanıcı isteği (21 Aralık 2026): bundan sonra **her videonun sonuna** sayfa tanıtım kapanışı eklenir.
`tools/kapanis.mp4` (~12,8 sn: ışıldayan çerçeve, sayfanın amacı: duyurular, hava durumu, nöbetçi eczane, noter, usta hizmetleri, zıplayan logo, beğen/yorum/paylaş/kaydet dokunuşları,
"Takip Et → Takip Ediliyor", Ahmet sesi, altyazı, efekt sesleri). `gunluk.py` ve `haber.py` bunu kendiliğinden ekler.
Bu araçlar dışında elle hazırlanan videolarda (ör. animasyonlu bilgi videoları) son adımda:
`python3 tools/kapanis_ekle.py video.mp4` çalıştırılır. Kapanışın kaynak kodu: `tools/kapanis_kaynak/`.
Instagram açıklamasının sonuna da `❤️ Beğen • 💬 Yorum yap • 📤 Paylaş • 🔖 Kaydet` satırı eklenir.
