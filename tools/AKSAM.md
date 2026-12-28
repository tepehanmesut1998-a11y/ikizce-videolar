# Akşam hava durumu bülteni — çalışma talimatı (her gün 19.17 başlar, 19.30–19.45 civarı Telegram onayında; İstanbul)

## GEÇERLİ BİÇİM — KÂĞIT KESME ŞABLONU + SESLİ ANLATIM (kullanıcı onayı, 26 Aralık 2026: "Bundan sonra artık böyle yapacaz")
Referans video: `videolar/2026-12-26-aksam-hava-durumu-sablon.mp4`. Her akşam bunun aynısı, o günün verisiyle üretilir.
(24 Aralık'taki konuşan sunuculu stüdyo biçimi ve daha eski gökyüzü + kartlar biçimi ARTIK KULLANILMAZ; Canva klibi ÜRETİLMEZ.)

- EKRAN (dikey 1080x1920, kullanıcının gönderdiği hava durumu uygulaması şablonunun düzeni, özgün çizimler; stok görsel kullanılmaz):
  camgöbeği zemin; sol üstte konum işareti + "İkizce" (altında Battalgazi / Malatya) ve tarih + gün; sağ üstte •••;
  ortada büyük kâğıt kesme ikon (akşam: ay + bulutlar; kapalıda yalnız bulut, yağmurda damla, karda kar tanesi);
  altında durum yazısı; solda termometre + büyük sıcaklık + "Hissedilen" + "Bu gece en düşük" çipi;
  sağda gün doğumu, gün batımı, nem, rüzgâr, yön, basınç; altta 7 günlük şerit (yarından itibaren, ikon + en yüksek/en düşük + gün);
  en altta @ikizce_hizmet_merkezi; uyarı varsa kırmızı uyarı şeridi.
- SES: yalnızca anlatıcı sesi (sunucu görüntüsü yok), Zapier → Google AI Studio (Gemini) "generate audio",
  ses `Charon`, model `gemini-3.8-flash-tts` (günde 10 istek, dakikada 3). 429 olursa aynı sesle `gemini-2.5-flash-preview-tts`.
  10 cümle, her biri AYRI istek (s01…s10) — zamanlama cümle seslerinden çıkar. Müzik yok.
  (edge-tts / Ahmet sesi bu ortamda çalışmıyor: WebSocket proxy'den geçmiyor.)
- ANİMASYON SESLE BİRLİKTE: anlatıcı neyi söylerse o anda canlanır — "üç derece" derken sıcaklık sayar ve termometre dolar,
  "hissedilen" ile hissedilen gelir, gökyüzü söylenince ay doğar/bulutlar kayar; nem, rüzgâr+yön, basınç, gün doğumu/batımı
  söylendikçe sağdaki satırlar girer; "önümüzdeki günler" ile şerit gelir, anılan gün sarı çerçeveyle vurgulanır;
  "Malatya merkez" ile kart Malatya değerlerine döner; son cümlede uyarı şeridi.
- SONDA REKLAM KARTI YOK (kullanıcı, 28 Aralık 2026: "Sayfamızın reklam kartını siliyoruz kalıcı; onun yerine sesli sunucu
  'Sayfamızı takip edip beğenmeyi unutmayın' desin, bundan sonra da böyle olacak"). `tools/kapanis_hava.mp4` EKLENMEZ.
  Video `tools/hava_sablon/bulten_v2.py` ile üretilir: hareketli İkizce Hizmet Merkezi girişi + kart + video içinde animasyonlu
  takip/beğen kapanışı; anlatıcı 11. cümle olarak (s11.wav, aynı ses Charon) "Sayfamızı takip edip beğenmeyi unutmayın!" der. Süre ≈ 52 sn.
- YAYIN ADI HER ZAMAN YENİ: `videolar/YYYY-MM-DD-aksam-hava-durumu-sablon.mp4` (+ aynı adla `.png` kapak). Aynı gece yeniden üretilirse
  `-v2`, `-v3`; ASLA aynı linkin üzerine yazma.

## Adımlar
1. Kurulum: `pip install --break-system-packages soundfile numpy pillow` (ffmpeg, Playwright/Chromium hazır).
2. Meteoroloji kontrolü (WebSearch, bugünün ve yarının tarihiyle): "Malatya hava durumu <yarının tarihi>", "Meteoroloji 13. Bölge Malatya uyarı".
   Yalnızca MGM ya da MGM'ye dayandığını açıkça yazan kaynaklar. Bulduklarını `/tmp/duzelt.json` olarak yaz (biçim aşağıda).
   MGM uyarısı bulunamazsa `uyari` anahtarını koyma (araç gece en düşük ≤2° ise kendiliğinden "buzlanma, don riski" der, Meteoroloji'ye atfetmez).
   WebFetch'in "stored copy" notlu, eski tarihli sonucunu kullanma.
3. Veri + cümleler + açıklama: `python3 tools/hava_sablon/veri.py --cikti /tmp/sablon [--duzelt /tmp/duzelt.json]`
   → `veri.json`, `cumleler.json` (s01…s10), `aciklama.txt`. (Open-Meteo, olmazsa kendiliğinden MET Norway.) Cümleleri oku; tuhaf olan varsa düzelt.
4. Ses: her cümle için Zapier `google_ai_studio_gemini_generate_audio` (prompt = cümle aynen, voiceName `Charon`, model yukarıda);
   Ayrıca 11. istek: "Sayfamızı takip edip beğenmeyi unutmayın!" → `/tmp/sablon/ses/s11.wav` (ses.py bunu birleştirmez; bulten_v2.py --s11 ile alır).
   dakikada en fazla 3 istek → 3'erli gruplar, arada ~60 sn bekle. Dönen URL'yi `curl -o /tmp/sablon/ses/sNN.wav` ile indir (24 kHz WAV).
   Sonra `python3 tools/hava_sablon/ses.py /tmp/sablon/ses /tmp/sablon` → `anlatim.wav`, `zaman.json`.
5. Önce kareler: `python3 tools/hava_sablon/bulten_v2.py /tmp/sablon/veri.json /tmp/sablon/zaman.json /tmp/sablon/anlatim.wav /tmp/sablon/video.mp4 --s11 /tmp/sablon/ses/s11.wav --kare 1 6 24 33 40 47 50`
   → `/tmp/sablon/video.mp4.d/0000N.jpg`; Read ile bak: taşma, yanlış rakam, ikon-durum, sahne-konuşma uyumu ve sondaki takip/beğen sahnesi. Sonra `--kare` olmadan (~1,5 dk).
6. Reklam kartı EKLENMEZ (kapanış videonun içinde). Kapak: kartın tamamı göründüğü an, ör. `ffmpeg -ss 33 -i /tmp/sablon/video.mp4 -frames:v 1 /tmp/sablon/kapak.png` (Read ile bak).
7. Yayın: yeni adla commit + `git -c push.negotiate=true push origin main` (reddedilirse `git fetch --depth=50 origin main && git rebase origin/main`).
   GitHub Pages linkinde `content-type: video/mp4` ve boyut yereldekiyle aynı olana kadar 20 sn arayla bekle (en fazla 15 kez).
8. Taslak + onay: GUNLUK.md 5–6 (Zapier Storage `ikizce_draft` = {"videoUrl","caption"}; Telegram chat_id `7446510743`, HTML, önizleme açık;
   ilk satır `<a href="LINK">▶️ Videoyu izlemek için dokunun</a>`, `<b>🎬 ONAY BEKLİYOR — Instagram Reels (Akşam hava durumu)</b>`,
   "🖼 Kapak görseli: <a href=...png>kapak.png</a>", aciklama.txt'nin tamamı, `<i>✅ Onay'a basarsanız …</i>`; ✅ Onay / ❌ İptal düğmeleri).
9. Hata olursa Telegram'a düz metin: "Bu akşamki hava durumu bülteni hazırlanamadı: <kısa neden>" ve dur; yarım taslak bırakma.
   (Ses üretilemezse — iki model de 429 — de aynı; sessiz video ya da eski biçime kendiliğinden dönme.)

## duzelt.json biçimi
```json
{"malatya": {"gece_lo": 0, "yarin_hi": 8},
 "uyari": {"b1": "BUZLANMA  •  DON", "b2": "PUS VE YER YER SİS", "tur": "buz",
           "ses": "Meteoroloji, gece ve sabah saatleri için buzlanma, don, pus ve yer yer sis uyarısında bulundu.",
           "kaynak": "Meteoroloji 13. Bölge Müdürlüğü"},
 "kaynak": "Meteoroloji 13. Bölge Müdürlüğü (MGM), Open-Meteo hava modeli"}
```
MGM uyarısı yoksa `uyari` anahtarını koyma. İkizce için MGM ayrı değer vermez; İkizce model verisinden gelir.

---
## ESKİ BİÇİM (24–25 Aralık, artık kullanılmıyor) — konuşan sunuculu stüdyo
Kaynak dosyalar `tools/hava_studyo/` altında duruyor; yalnızca kullanıcı açıkça isterse kullanılır.
