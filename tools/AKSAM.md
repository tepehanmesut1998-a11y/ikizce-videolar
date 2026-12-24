# Akşam hava durumu bülteni — çalışma talimatı (her gün 19.17 başlar, 19.30 civarı Telegram onayında; İstanbul)

## GEÇERLİ BİÇİM — KONUŞAN SUNUCULU STÜDYO (kullanıcı onayı, 24 Aralık 2026: "Bundan sonra unutma böyle yapacaz")
Referans video: `videolar/2026-12-24-aksam-hava-durumu-sunuculu.mp4`. Her akşam bunun aynısı, o günün verisiyle üretilir.
(22 Aralık'taki gökyüzü + kartlar biçimi ve sabit/nefes alan sunucu ARTIK KULLANILMAZ.)

- STÜDYO: `tools/hava_studyo/tasarim3.py` (logo, HAVA DURUMU, solda kavisli ekran, sağda ilçe rozetleri Malatya/Battalgazi/Yeşilyurt/Akçadağ,
  kırmızı uyarı şeridi, 19.30 + İKİZCE kayan bant, alt not "Sunucu yapay zekâ ile hazırlanmıştır").
- SUNUCU: 23 Aralık karakteri (kullanıcının kendi karakteri; lacivert takım, beyaz gömlek, lacivert kravat), baştan ayağa, KONUŞAN Canva klibi.
  Sunucu SABİT DURMAZ: konuşurken arada soldaki hava durumu ekranına dönüp bakar ve sağ eliyle gösterir, sonra yeniden kameraya döner;
  habere göre el kol hareketi ve duygu (uyarıda ciddi, iyi haberde güler yüzlü). Klip AYNALANMAZ (ekran kadrajın solunda tarif edilir).
- EKRAN: konuşmaya göre değişen hareketli sahneler (`sahneler.py`): giriş → BU GECE (ay, yıldız, bulut, İkizce gece °) →
  MALATYA (termometre gece en düşüğe iner, kar/buz) → YARIN (güneş, İkizce ve Malatya en yüksek kartları) → DİKKAT (uyarı kutusu, buzlu yol)
  → kapanış (İYİ AKŞAMLAR). Malatya anıldığında sağdaki Malatya rozeti sarı çerçeveyle vurgulanır.
- SES: Canva klibinin kendi sesi (genç erkek, Türkçe, TV hava durumu sunucusu tonu). Müzik yok.
- SONDA reklam kartı: `tools/kapanis_hava.mp4` ("HAVA DURUMU" işaretli).
- Süre: sunucu bölümü ~25 sn + reklam kartı ~13 sn ≈ 38 sn.
- YAYIN ADI HER ZAMAN YENİ: `videolar/YYYY-MM-DD-aksam-hava-durumu-sunuculu.mp4` (+ aynı adla `.png` kapak). Aynı gece yeniden üretilirse
  `-v2`, `-v3` ekle; ASLA aynı linke üzerine yazma (Telegram eski videoyu önbellekten gösteriyor — 24 Aralık'ta yaşandı).
- Karakter fotoğrafı/kareleri depoya KONMAZ (yalnızca bitmiş video). Canva referansı: asset_id `MAHeqZtzNts`.

## Adımlar
1. Kurulum: `pip install --break-system-packages cairocffi edge-tts soundfile numpy pillow` (ffmpeg, Playwright/Chromium hazır).
2. Meteoroloji kontrolü (WebSearch, bugünün ve yarının tarihiyle): "Malatya hava durumu <yarının tarihi>", "Meteoroloji 13. Bölge Malatya uyarı".
   Yalnızca MGM ya da MGM'ye dayandığını açıkça yazan kaynaklar (AA, TRT Haber, DHA, İHA, "Meteoroloji 13. Bölge Müdürlüğü'ne göre" diyen yerel gazeteler).
   Bulduklarını `/tmp/duzelt.json` olarak yaz (biçim aşağıda). MGM uyarısı bulunamazsa uyarıyı "Meteoroloji uyardı" diye SUNMA; "… riski" de.
3. Rakamlar ve açıklama: `python3 tools/aksam_hava.py --cikti /tmp/aksam [--duzelt /tmp/duzelt.json] --sadece-kare`
   → `/tmp/aksam/veri.json` (P.ikizce / P.malatya: gece_lo, gece_his, yarin_hi, yarin_lo, kod_gece, kar_cm …) ve `aciklama.txt`.
   Open-Meteo 429 / "Daily API request limit exceeded" verirse: `python3 tools/aksam_metno.py` aynı argümanlarla (MET Norway verisi);
   o zaman duzelt.json'a `"kaynak": "MET Norway (met.no) hava modeli"` yaz. İlçe değerleri: `tools/hava_studyo/tasarim2.py` `veri('/tmp/tasarim')` (met.no).
   Açıklamayı (`/tmp/studyo/aciklama.txt`) sunucunun söylediklerine uydur; ilçeler satırı ve "Kaynak:" satırı olsun, sonda
   `❤️ Beğen • 💬 Yorum yap • 📤 Paylaş • 🔖 Kaydet` ve hashtag'ler.
4. Canva klipleri (2 adet, `create-video`, engine h3max, 9:16, 15 sn, 768p, guide `generic`): şablon `tools/hava_studyo/canva_klip_sablonu.json`
   (`ortak` + `klip_A_storyboard` / `klip_B_storyboard`; `<…>` yerlerine o günün cümlelerini yaz). Kurallar: saniyede ≤3 kelime, klip başına
   ≤36 kelime, son söz en geç 12. saniyede biter; yalnızca doğrulanmış rakamlar `verified_claims`'e. İki işi aynı anda başlat, ~60 sn sonra durum sor.
   - Klip A: "İyi akşamlar, İkizce hava durumuna hoş geldiniz!" → bu gece İkizce (ekrana dönerek) → Malatya gece.
   - Klip B: yarın gökyüzü (ekrana dönerek) → İkizce / Malatya en yüksek (kameraya) → uyarı ya da günün notu (ekranı gösterip kameraya döner).
5. İndir (`download_url`, /tmp/klip/A.mp4, B.mp4), karelere bak (fps=1/1.5 tile) — karakter aynı mı, ekrana sola dönüyor mu.
   Söz aralıkları: `ffmpeg -i A.mp4 -af silencedetect=n=-32dB:d=0.18 -f null -`. Kesim: son sözden ~0,5 sn sonra (A ~12,9, B ~12,6).
6. Yeşil fon: `python3 tools/hava_studyo/anahtar.py /tmp/klip/A.mp4 /tmp/klip/Ak 12.9` (B için de). Bir kareyi kırmızı zeminde kontrol et.
7. Ayar: `tools/hava_studyo/aksam_ayar_ornek.json`'ı `/tmp/studyo/ayar.json`'a kopyala, o günün değerleriyle doldur:
   tarih, ik_gece, ik_yarin, ma_yarin, ma_gece, bant, uyari_bant, mgm_uyari (MGM uyarısı doğrulandıysa true), sahne metinleri,
   klipler, sahneler (silencedetect'e göre: gece = A'da 2. cümle başı, malatya = A'da 3. cümle, yarin = A kesimi, uyari = A kesimi + B'de 3. cümle,
   kapanis = B'de son sözün bitişi), malatya_vurgu.
8. Önce kareler: `python3 tools/hava_studyo/aksam_sunuculu.py --ayar /tmp/studyo/ayar.json --cikti /tmp/studyo/govde.mp4 --kare 1 5 10 14 20 23 25`
   → `/tmp/studyo/govde.mp4.d/0000N.jpg`; taşma, yanlış rakam, sahne/konuşma uyumsuzluğu olmamalı. Sonra `--kare` olmadan (~3 dk).
9. Reklam kartı: `python3 -c "import sys; sys.path.insert(0,'tools'); import kapanis_ekle as K; K.KAPANIS='tools/kapanis_hava.mp4'; K.ekle('/tmp/studyo/govde.mp4','/tmp/studyo/video.mp4')"`
   Kapak: `ffmpeg -ss 1 -i /tmp/studyo/govde.mp4 -frames:v 1 /tmp/studyo/kapak.png`.
10. Yayın: yeni adla commit + `git -c push.negotiate=true push origin main` (reddedilirse `git fetch --depth=50 origin main && git rebase origin/main`).
    GitHub Pages linkinde `content-type: video/mp4` ve boyut yereldekiyle aynı olana kadar 20 sn arayla bekle (en fazla 15 kez).
11. Taslak + onay: GUNLUK.md 5–6 (Zapier Storage `ikizce_draft` = {"videoUrl","caption"}; Telegram chat_id `7446510743`, HTML, önizleme açık;
    ilk satır `<a href="LINK">▶️ Videoyu izlemek için dokunun</a>`, `<b>🎬 ONAY BEKLİYOR — Instagram Reels (Akşam hava durumu)</b>`,
    "🖼 Kapak görseli: <a href=...png>kapak.png</a>", aciklama.txt'nin tamamı, `<i>✅ Onay'a basarsanız …</i>`; ✅ Onay / ❌ İptal düğmeleri).
12. Hata olursa Telegram'a düz metin: "Bu akşamki hava durumu bülteni hazırlanamadı: <kısa neden>" ve dur; yarım taslak bırakma.
    (Canva klibi üretilemezse de aynı; sunucusuz eski biçime kendiliğinden dönme.)

## duzelt.json biçimi
```json
{"malatya": {"gece_lo": 0, "yarin_hi": 8},
 "uyari": {"b1": "BUZLANMA  •  DON", "b2": "PUS VE YER YER SİS", "tur": "buz",
           "ses": "Meteoroloji, gece ve sabah saatleri için buzlanma, don, pus ve yer yer sis uyarısında bulundu.",
           "kaynak": "Meteoroloji 13. Bölge Müdürlüğü"},
 "kaynak": "Meteoroloji 13. Bölge Müdürlüğü (MGM), ECMWF"}
```
`tur`: buz | kar | yagmur | ruzgar | sicak. MGM uyarısı yoksa `uyari` anahtarını koyma. İkizce için MGM ayrı değer vermez; İkizce model verisinden gelir.
