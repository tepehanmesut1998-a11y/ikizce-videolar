# Nöbetçi Eczane Duyurusu — her akşam 18.30, çalışma talimatı

Amaç: Malatya Eczacı Odası'nın sitesindeki o geceki nöbetçi eczane listesini, "duyuru tarzı" Reels videosuna
çevirip kullanıcının Telegram onayına göndermek. Instagram'a doğrudan hiçbir şey paylaşılmaz.
Kullanıcı isteği (21 Aralık 2026). Örnek video: `videolar/2026-12-21-nobetci-eczane-duyurusu.mp4`.

## 1. Listeyi al (TEK kaynak)
- Kaynak yalnızca: https://www.malatyaeczaciodasi.org.tr/nobetci-eczaneler  (başka siteden liste ALMA).
- WebFetch ile çek (tarayıcıdan bağlantı zaman aşımı verebiliyor; WebFetch genelde çalışıyor). Olmazsa 1 dk arayla en fazla 3 kez daha dene.
- Her eczane için: ad, bölge başlığı (ör. "MERKEZ", "ESKİ MALATYA"), adres, telefon. Sayfada ne yazıyorsa onu kullan; uydurma, tamamlama.
- Sayfada tarih yazmıyor. Liste alınamazsa video ÜRETME; Telegram'a düz metin gönder:
  `Bu akşam Eczacı Odası sitesine ulaşılamadı; nöbetçi eczane videosu hazırlanamadı.`

## 2. eczaneler.json
Örnek: `tools/eczane/ornek.json`. Alanlar:
- `tarih_ekran`: "22 ARALIK SALI" (İstanbul tarihi, büyük harf, Türkçe İ/Ş/Ğ)
- `uyari`: listedekilerin hepsi "24 SAAT AÇIK" ise `"HEPSİ 24 SAAT AÇIK  •  GİTMEDEN ÖNCE ARAYIN"`, değilse `"GİTMEDEN ÖNCE ARAYIP TEYİT EDİN"`
- `son_say` / `son_sub`: kapanış cümlesi (24 saat bilgisi yalnız sayfada yazıyorsa): "Hepsi yirmi dört saat açık. Gitmeden önce arayıp teyit edin." / "Hepsi 24 saat açık. Gitmeden önce arayıp teyit edin."
- `eczaneler`: her biri {ad, bolge, adres (ekran için kısa, ~60 karakter), tel ("0422 323 44 04" biçimi), okunus (seslendirme için kısa yer tarifi, rakamsız)}
  En fazla 8 eczane; kartlar sayıya göre otomatik küçülür.
- `tarih_giris` (isteğe bağlı): giriş ekranındaki tarih, ör. "22 ARALIK 2026". Yazılmazsa tarih_ekran'ın ilk iki kelimesi + yıl kullanılır. GÜN ADI YAZILMAZ.

## 3. Üret ve kontrol et — ŞABLON GÖRÜNÜMÜ (kullanıcı isteği, 23–24 Aralık 2026: "Bundan sonra böyle yapacaktık")
Beyaz zeminli afiş düzeni: büyük kırmızı E + "NÖBETÇİ ECZANELER", "BU GECE NÖBETTE" rozeti, numaralı 2 sütunlu kartlar,
altta "GİTMEDEN ÖNCE TELEFONLA ARAYIN" bandı. Ahmet sesi kartları sırayla okur + jenerik müziği, ardından "acil şifalar"
sahnesi, sonda "Sayfamızı takip edip beğenmeyi unutmayın!" kartı. Örnek: `videolar/2026-12-24-nobetci-eczane-duyurusu-v2.mp4`.
JSON'da her eczaneye `adres1` (mahalle/cadde/no) ve `tarif` (yer tarifi) de yazılır.
1. Kurulum: `pip install --break-system-packages edge-tts aiohttp opencv-python-headless numpy pillow cairocffi` (ffmpeg gerekli).
2. Kareler: `python3 tools/eczane/eczane_sablon.py /tmp/ecz/eczaneler.json /tmp/ecz/video.mp4 --sesli --kare 4 12 26` → `/tmp/ecz/eczane_tmp/still_*.jpg` dosyalarına Read ile bak (taşan yazı, yanlış numara).
3. Video: `python3 tools/eczane/eczane_sablon.py /tmp/ecz/eczaneler.json /tmp/ecz/video.mp4 --sesli --sifa` (~56 sn).

### ESKİ düzen (artık KULLANILMAZ, yalnız kayıt için): eczane_video.py
1. Kareler: `python3 tools/eczane/eczane_video.py /tmp/ecz/eczaneler.json /tmp/ecz/video.mp4 --kare 3 14 30` → `/tmp/ecz/eczane_tmp/still_*.jpg` dosyalarına Read ile bak (taşan yazı, yanlış numara;
   bölge etiketi telefonla çakışırsa kısalt, ör. "Eski Malatya" → "E. Malatya"). `still_giris_*` ve `still_sifa_*` giriş ve şifa sahnelerini gösterir.
2. Video: aynı komut `--kare` olmadan. Çıktı ~62 sn. Eski sıra (22 Aralık 2026):
   a) GİRİŞ (`giris.py`, ~3.4 sn): büyük E tabelası yanıp söner, "NÖBETÇİ ECZANE" + "22 ARALIK 2026" + MALATYA. Gün adı YOK.
   b) Doğrudan LİSTE: Ahmet sesi listeyi okur, okunan kart parlar, altyazı, sakin fon müziği.
   c) ŞİFA sahnesi (`sifa.py`, ~7 sn): atan kalp + nabız çizgisi; yazı ve ses: "İkizce Hizmet Merkezi olarak tüm hastalarımıza acil şifalar diliyoruz."
   d) En sonda "NÖBETÇİ ECZANE" işaretli reklam kartı (tools/kapanis.mp4 + işaret).
   Hepsini eczane_video.py kendiliğinden birleştirir.

## 4. Yayınla
`videolar/YYYY-MM-DD-nobetci-eczane-duyurusu.mp4` olarak commit et (git user "tepehanmesut1998-a11y",
email "tepehanmesut1998-a11y@users.noreply.github.com"), `git -c push.negotiate=true push origin main`.
Link: `https://tepehanmesut1998-a11y.github.io/ikizce-videolar/videolar/DOSYA.mp4`; `curl -I` ile `content-type: video/mp4` dönene kadar 20 sn arayla en fazla 10 kez bak.

## 5. Açıklama, taslak, Telegram onayı
- Açıklama: `💊 NÖBETÇİ ECZANE DUYURUSU`, `📅 <Gün Ay Haftagünü> • Malatya`, boş satır, "Bu gece açık olan nöbetçi eczaneler:",
  her eczane `📍 Ad (Bölge) – adres ☎ telefon`, (hepsi 24 saat açıksa `Hepsi 24 saat açık.`), `⚠️ Gitmeden önce telefonla arayıp teyit edin.`, `Kaynak: Malatya Eczacı Odası`,
  boş satır, `🤲 İkizce Hizmet Merkezi olarak tüm hastalarımıza acil şifalar diliyoruz.`, boş satır,
  `📌 Bu videoyu kaydedin, ihtiyacı olana gönderin.`, `📢 Sıcak gelişmelerden haberdar olmak için sayfamızı takip etmeyi unutmayın!`,
  `İkizce Hizmet Merkezi`, `❤️ Beğen • 💬 Yorum yap • 📤 Paylaş • 🔖 Kaydet`, `#Malatya #NöbetçiEczane #İkizce #Battalgazi #Yeşilyurt`.
- Zapier Storage set_value: key `ikizce_draft`, value JSON `{"videoUrl": "<link>", "caption": "<açıklamanın tamamı>"}`.
- Zapier Telegram send_message, chat_id `7446510743`, format `html`, disable_link_preview false. Metin:
  `<a href="LINK">▶️ Videoyu izlemek için dokunun</a>`, boş satır, `<b>🎬 ONAY BEKLİYOR — Nöbetçi Eczane Duyurusu (Reels)</b>`,
  `<b>Konu:</b> <tarih> gecesi Malatya nöbetçi eczaneleri`, `<b>Kaynaklar:</b> Malatya Eczacı Odası`, boş satır, açıklamanın tamamı, boş satır,
  `<i>✅ Onay'a basarsanız video bu açıklamayla Instagram'da Reels olarak yayınlanır.</i>`.
  Düğmeler: `✅ Onay` → `https://t.me/ikizcehizmet_bot?start=onay`, `❌ İptal` → `https://t.me/ikizcehizmet_bot?start=iptal`.
- Bir adım başarısız olursa: `Bu akşamki nöbetçi eczane videosu hazırlanamadı: <kısa neden>` gönder ve dur.
