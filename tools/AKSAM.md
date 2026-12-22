# Akşam hava durumu bülteni — çalışma talimatı (her gün 19.17 başlar, 19.30 civarı Telegram onayında; İstanbul)

Kullanıcı isteği (21 Aralık 2026): hava durumu bundan sonra her gün bu saatte, bu biçimde hazırlanıp
Telegram onayına gönderilir. Biçim: "bu gece → yarın gün boyu", tek sürekli gökyüzü + akan saat,
TV hava durumu sunucusu tonunda Ahmet sesi ("İyi akşamlar, İkizce Hizmet Merkezi hava durumuna hoş geldiniz!"),
sonunda reklam kartı: "HAVA DURUMU" kırmızı elips + "BU PAYLAŞIM" rozetiyle animasyonlu işaretli sürüm
(tools/kapanis_hava.mp4; yoksa `python3 tools/eczane/kart_isaret.py tools/kapanis_hava.mp4 hava` ile üretilir, aksam_hava.py bunu kendisi yapar). Yarın sabah / öğle / akşam diye BÖLÜNMEZ; yarın tek bir
"gün boyu" analizidir (kullanıcı böyle istedi).

## ONAYLANMIŞ BİÇİM — DEĞİŞTİRME (kullanıcı onayı, 22 Aralık 2026: "Şimdi oldu, bundan sonra böyle yapacağız")
Referans video: `videolar/2026-12-22-aksam-hava-durumu-kapak.mp4`, referans kapak: `videolar/2026-12-22-aksam-hava-durumu-kapak.png`.
Her akşam bu videonun aynısı, yalnızca o günün verisiyle üretilir. `aksam_hava.py` bunları varsayılan olarak yapar:

- SÜRE: kapanış kartı dahil ~50 sn (kısa, yoğun seslendirme; dar sahne araları). 50 sn'yi geçerse yayınlamadan seslendirmeyi kısalt.
  Eski uzun sürüm yalnızca `--uzun` ile (kullanılmaz).
- GİRİŞ = KAPAK: ilk karede eksiksiz görünür (Instagram kapağı ilk kare): logo; baskın koşulun büyük hareketli simgesi
  (yanında ay); büyük kırmızı "HAVA DURUMU" başlığı; "BU GECE VE YARIN"; "BU GECE <gün ay gün-adı>" ve "YARIN <...>" kartları;
  📍 İkizce, 📍 Malatya merkez. Sonra yalnızca hafif hareket (yıldız, bulut, dönen güneş ışınları, başlıkta ışıltı, iğneler).
  Betik kapağı ayrıca `kapak.png` olarak yazar.
- BASKIN KOŞUL: bu gece 21.00 → yarın 21.00 saat saat incelenir (açık / parçalı / bulutlu / sisli / yağmurlu / karlı;
  yağış ya da kar ≥3 saatse o baskın). Kapaktaki büyük simge ve gökyüzü buna göre çizilir.
- SAHNELER (değişmez): BU GECE (iki şehir kartı) → UYARI / GÜNÜN NOTU → YARIN GÜN BOYU (sıcaklık eğrisi + kutucuklar);
  kartlarda koşula göre hareketli simgeler (ay + yıldız, dönen güneş, süzülen bulut, yağmur/kar, sis).
- SONDA reklam kartı (kapanis_hava.mp4).
- Yayında kapak.png de videoyla aynı adla (`.png`) commit edilir ve Telegram mesajında
  "🖼 Kapak görseli: <a href=...>kapak.png</a>" satırı (ONAY BEKLİYOR başlığının altında) verilir.

1. Kurulum: `pip install --break-system-packages cairocffi edge-tts soundfile numpy pillow` (ffmpeg + DejaVu gerekli).
2. Meteoroloji kontrolü (WebSearch, bugünün ve yarının tarihiyle):
   - "Malatya hava durumu <yarının tarihi>", "Meteoroloji 13. Bölge Malatya uyarı", gerekirse "Malatya kar/buzlanma/sağanak uyarısı".
   - Malatya merkez için MGM'nin yarınki en düşük / en yüksek değerini ve geçerli uyarıyı (buzlanma, don, sis, kar,
     kuvvetli yağış, rüzgâr, sıcak) bul. Yalnızca MGM ya da MGM'ye dayandığını açıkça yazan haber kaynaklarını kullan
     (AA, TRT Haber, DHA, İHA, yerel gazeteler "Meteoroloji 13. Bölge Müdürlüğü'ne göre" diyorsa).
   - Bulduklarını `/tmp/duzelt.json` olarak yaz. Hiçbir şey bulamazsan dosya yazma; betik ECMWF verisiyle ve kendi
     uyarı kurallarıyla çalışır.
   ```json
   {"malatya": {"gece_lo": 0, "yarin_hi": 8},
    "uyari": {"b1": "BUZLANMA  •  DON", "b2": "PUS VE YER YER SİS", "tur": "buz",
              "ses": "Meteoroloji, gece ve sabah saatleri için buzlanma, don, pus ve yer yer sis uyarısında bulundu. Sürücülerimiz, lütfen yavaş ve dikkatli olun.",
              "kaynak": "Meteoroloji 13. Bölge Müdürlüğü"},
    "kaynak": "Meteoroloji 13. Bölge Müdürlüğü (MGM), ECMWF"}
   ```
   `tur`: buz | kar | yagmur | ruzgar | sicak. `b1`/`b2` BÜYÜK HARF, kısa. MGM uyarısı yoksa `uyari` anahtarını hiç koyma.
   İkizce için MGM ayrı değer vermez; İkizce rakamları ECMWF'den gelir, değiştirme.
3. Önce kareler: `python3 tools/aksam_hava.py --cikti /tmp/aksam --duzelt /tmp/duzelt.json --sadece-kare`
   → `kare0a..kare3b.png`, `veri.json`, `aciklama.txt`. Karelere Read ile bak: yazı taşması, çakışma, yanlış rakam olmamalı.
   Seslendirme metni çıktıda yazar; MGM rakamlarıyla çelişki varsa düzelt.
4. Video: aynı komutu `--sadece-kare` olmadan çalıştır (~3–4 dk) → `/tmp/aksam/video.mp4` (sonunda reklam kartı var).
5. Yayın: `videolar/YYYY-MM-DD-aksam-hava-durumu.mp4` (bugünün İstanbul tarihi) ve `/tmp/aksam/kapak.png` →
   `videolar/YYYY-MM-DD-aksam-hava-durumu.png` olarak commit + `git -c push.negotiate=true push origin main`
   (reddedilirse `git fetch --depth=50 origin main && git rebase origin/main` sonra tekrar push).
   GitHub Pages linkinde `content-type: video/mp4` ve dosya boyutu yereldekiyle aynı olana kadar 20 sn arayla bekle (en fazla 15 kez).
6. Taslak + onay: GUNLUK.md'nin 5. ve 6. adımları (Zapier Storage `ikizce_draft`, Telegram chat_id `7446510743`, HTML mesaj,
   ilk satır video linki, `<b>🎬 ONAY BEKLİYOR — Instagram Reels (Akşam hava durumu)</b>`, aciklama.txt'nin tamamı, ✅ Onay / ❌ İptal düğmeleri).
7. Hata olursa Telegram'a düz metin: "Bu akşamki hava durumu bülteni hazırlanamadı: <kısa neden>" ve dur.
