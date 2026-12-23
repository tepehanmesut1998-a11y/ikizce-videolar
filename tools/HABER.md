# İkizce Haber Bülteni — akşam son dakika videosu, çalışma talimatı

Zamanlanmış görev her akşam bu adımları izler. Amaç: halkın bilmesi gereken günün en önemli,
doğrulanmış gelişmesini dikkat çekici bir "İkizce Haber Bülteni" Reels videosuna çevirip
kullanıcının Telegram onayına göndermek. Instagram'a doğrudan hiçbir şey paylaşılmaz.

## 1. Haber seçimi (en önemli adım)
- Son 24 saatte olmuş, halkın haberdar olması gereken **tek** gelişmeyi seç. Öncelik sırası:
  1. Malatya / İkizce / Battalgazi yöresini doğrudan ilgilendirenler (afet, kesinti, yol kapanması, resmî duyuru, güvenlik uyarısı)
  2. Türkiye geneli can ve mal güvenliğini ilgilendirenler (deprem, sel, yangın, fırtına, salgın uyarısı)
  3. Vatandaşın cebini ve günlük hayatını doğrudan etkileyen resmî kararlar (tatil, okul, akaryakıt/elektrik/doğalgaz tarifesi, emekli/asgari ücret, trafik ve sınav duyuruları)
- Siyasi tartışma, magazin, suç ayrıntısı, kişileri hedef alan ya da doğrulanmamış haber SEÇME. Siyasi bir karar haberi gerekiyorsa yorumsuz, yalnız resmî bilgiyle ver.
- **Sağlam kaynak:** resmî kurumlar (AFAD, Kandilli, valilikler, bakanlıklar, MGM, Resmî Gazete, belediyeler) ve
  Anadolu Ajansı, TRT Haber, DHA, İHA. Her rakam ve iddia en az **iki** kaynakta ya da resmî açıklamada doğrulanmalı.
  Tek kaynaklı, "iddia edildi" türü bilgileri koyma. Can kaybı/yaralı sayılarını yalnız resmî açıklamadan ver ve saatini belirt.
- Kayda değer, doğrulanmış bir gelişme yoksa video üretme; 7. adımdaki "bugün bülten yok" mesajını gönder.

## 2. Metin (dikkat çekici ama doğru)
- (Kullanıcı isteği, 23 Aralık 2026) "İkizce Haber Bülteni sunar / hoş geldiniz" girişi ve "İkizce Haber Bülteni'ni izlediniz" kapanışı YOK; `giris` sahnesi kullanılmaz, video doğrudan haberle başlar.
- Manşet sahnesi `Son dakika.` ile başlar, en çarpıcı doğrulanmış bilgiyi ilk cümlede verir (ne, nerede, ne zaman).
- Kısa, akıcı cümleler; abartı, korku dili ve tahmin yok. Toplam konuşma 60–90 sn (6–8 sahne).
- `say` alanı seslendirme içindir: rakamları okunuşuyla yaz ("beş nokta yedi", "sıfır sıfır otuz altıda", "yüz on iki").
  `sub` alanı altyazıdır: rakamlı, düzgün imlalı yaz. İkisi aynı cümleler olmalı.
- Kapanış sahnesinin sözü her zaman şu cümleyle biter:
  `Sıcak gelişmelerden haberdar olmak için sayfamızı takip etmeyi unutmayın.`
- Ses: Microsoft Ahmet (tr-TR-AhmetNeural), normal hız ve ton (araç kendisi ayarlar).

## 3. bulten.json
Örnek: `tools/ornek_haber.json` (Van depremi bülteni). Alanlar:
- `tarih`: "20 ARALIK 2026 • PAZAR" (büyük harf, Türkçe İ/Ş/Ğ)
- `manset`: alt banttaki başlık, en fazla ~32 karakter, büyük harf
- `ticker`: kayan yazı için 3–5 kısa cümle
- `sahneler`: ilk `manset`, son `kapanis`. Aradaki türler (haberine uyanları seç, hepsi gerekmez):
  - `manset`: ust ("SON DAKİKA"), satir1, buyuk (çarpıcı kısa değer: "5,7", "%25", "YARIN"), satir2, bilgi ("YER • SAAT")
  - `kartlar`: baslik, kartlar [{etiket, deger, birim}] en fazla 3
  - `etiketler`: baslik, etiketler [en fazla 7 kısa ad; ilki vurgulu], isteğe bağlı sayac {deger, etiket, kaynak}
  - `liste`: baslik, isteğe bağlı kisi {unvan, ad} (resmî açıklama yapan), satirlar [{ikon: ok | ! | x | re | i, metin}] en fazla 3 (kişi yoksa 4)
  - `kutular`: baslik, kutular [en fazla 6 kısa ad], alt
  - `uyari`: baslik ("DİKKAT!"), satirlar [en fazla 3 kısa öneri] — yalnız resmî kurumların önerileri
  - `kapanis`: baslik (ör. "GEÇMİŞ OLSUN VAN", "TAKİPTE KALIN")
- Her sahnede `say` ve `sub` zorunlu. Ekrandaki yazılar, sözdeki bilgilerle aynı olmalı.

## 4. Üret ve kontrol et
1. Kurulum: `pip install --break-system-packages edge-tts opencv-python-headless numpy pillow` (ffmpeg gerekli).
2. Önce kareler: `python3 tools/haber.py /tmp/haber/bulten.json --cikti /tmp/haber --sadece-kare`
   `kare0.jpg … kareN.jpg` dosyalarına Read ile bak: taşan/kesilen yazı, boş kutu, yanlış rakam varsa JSON'u düzelt.
3. Video: aynı komut `--sadece-kare` olmadan → `/tmp/haber/video.mp4` (sesler önbellekten kullanılır; `say` değiştirdiysen `/tmp/haber/ses` klasörünü sil).

## 5. Yayınla
`videolar/YYYY-MM-DD-haber-KISA-KONU.mp4` (İstanbul tarihi, konu küçük harf, Türkçe karaktersiz, tireli: `2026-12-20-haber-van-deprem.mp4`)
olarak commit et; git user.name "tepehanmesut1998-a11y", user.email "tepehanmesut1998-a11y@users.noreply.github.com";
`git -c push.negotiate=true push origin main`. Link: `https://tepehanmesut1998-a11y.github.io/ikizce-videolar/videolar/DOSYA.mp4`.
`curl -I` ile `content-type: video/mp4` dönene kadar 20 sn arayla en fazla 10 kez bak.

## 6. Açıklama ve taslak
- Açıklama (Instagram): ilk satır `🎙️ İKİZCE HABER BÜLTENİ SUNAR`, sonra `🔴 MANŞET`, ardından haberin emojili kısa paragrafları
  (📍 yer, 🔁/📊 rakamlar, 🏚️/📌 son durum, ⚠️ resmî uyarı), sonda
  `📢 Sıcak gelişmelerden haberdar olmak için sayfamızı takip etmeyi unutmayın!`, `İkizce Hizmet Merkezi`, ilgili hashtag'ler + `#İkizce #Malatya #SonDakika`.
- Zapier "Storage by Zapier" set_value: key `ikizce_draft`, value JSON `{"videoUrl": "<link>", "caption": "<açıklamanın tamamı>"}`.
  (Sabah hava bülteni de aynı anahtarı kullanır; akşam taslağı onu değiştirir.)

## 7. Telegram onayı
Zapier Telegram send_message, chat_id `7446510743`, format `html`, disable_link_preview false. Metin:
`<a href="LINK">▶️ Videoyu izlemek için dokunun</a>`, boş satır, `<b>🎬 ONAY BEKLİYOR — İkizce Haber Bülteni (Reels)</b>`,
`<b>Konu:</b> …`, `<b>Kaynaklar:</b> …` (kullandığın kurum/ajans adları), boş satır, açıklamanın tamamı, boş satır,
`<i>✅ Onay'a basarsanız video bu açıklamayla Instagram'da Reels olarak yayınlanır.</i>`.
Düğmeler: `✅ Onay` → `https://t.me/ikizcehizmet_bot?start=onay`, `❌ İptal` → `https://t.me/ikizcehizmet_bot?start=iptal`.

Bülten yoksa düz metin: `Bu akşam halkı yakından ilgilendiren, doğrulanmış bir son dakika gelişmesi bulunamadı; haber bülteni hazırlanmadı.`
Bir adım başarısız olursa: `Bu akşamki haber bülteni hazırlanamadı: <kısa neden>` yaz ve dur; yarım taslak bırakma.


## Kapanış (BÜTÜN videolar için zorunlu)
Kullanıcı isteği (21 Aralık 2026): bundan sonra **her videonun sonuna** sayfa tanıtım kapanışı eklenir.
`tools/kapanis.mp4` (~12 sn: ışıldayan çerçeve, zıplayan logo, beğen/yorum/paylaş/kaydet dokunuşları,
"Takip Et → Takip Ediliyor", Ahmet sesi, altyazı, efekt sesleri). `gunluk.py` ve `haber.py` bunu kendiliğinden ekler.
Bu araçlar dışında elle hazırlanan videolarda (ör. animasyonlu bilgi videoları) son adımda:
`python3 tools/kapanis_ekle.py video.mp4` çalıştırılır. Kapanışın kaynak kodu: `tools/kapanis_kaynak/`.
Instagram açıklamasının sonuna da `❤️ Beğen • 💬 Yorum yap • 📤 Paylaş • 🔖 Kaydet` satırı eklenir.
