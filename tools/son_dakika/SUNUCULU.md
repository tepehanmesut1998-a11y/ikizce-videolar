# Sunuculu haber videosu — standart format (21 Aralık 2026'dan itibaren)

Kullanıcı bundan sonra yalnızca **haberin konusunu** yazacak, başka bir şey söylemeyecek.
Her haber, `videolar/2026-12-21-van-malatya-depremler-sunuculu.mp4` örneği gibi hazırlanır.

## Adımlar
1. **Araştırma:** Sağlam kaynaklar (AFAD, Kandilli, valilik, bakanlık, AA/TRT/DHA/İHA, büyük gazeteler).
   Rakamlar en az iki kaynakta veya resmî açıklamada doğrulanmalı. Uzmanlar ne diyor / ne öneriyor bölümü olur.
   Malatya / İkizce / TOKİ halkını ilgilendiren yön öne çıkarılır.
2. **Sahneler** (her sahne konuşmayla senkron):
   başlık → olayların zaman çizelgesi (tarih, saat, büyüklük/rakam) → bağlam/analiz →
   uzman kartları (en fazla 3) → öneriler (en fazla 4 madde + sarı uyarı satırı).
3. **Anlatım:** `anlatim_ahmet.py` (tr-TR-AhmetNeural, +%10 hız, sessizlik kırpılır).
   Açılış ve kapanış cümlesi YOK ("İkizce Haber Bülteni sunar / izlediniz" denmez; kullanıcı isteği, 23 Aralık 2026). Doğrudan haberle başla.
   Rakamlar `say` metninde okunuşuyla yazılır, altyazıda rakamla.
   Not: bu ortamda edge-tts için `ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')`
   ile `aiohttp.TCPConnector(ssl=ctx)` ve `proxy=HTTPS_PROXY` verilmeli (dosyada hazır).
4. **Ses karışımı:** `ses_karisim.py` → `muzik_uzun.py` ile "Son Dakika Haber Kanali Tarzi" müziği
   (140 BPM, sahne başlarında vuruş), konuşma sırasında müzik kısılır.
5. **Görüntü:** `sunuculu_ornek.py` şablonu (lacivert ızgara, radar, SON DAKİKA bandı, altyazı kutusu,
   CANLI kayan bant). Önce birkaç kare üret ve bak; taşan yazı olmasın.
6. **Kapanış:** `python3 tools/kapanis_ekle.py govde.mp4 cikti.mp4` — hareketli reklam kartı
   (deprem haberleri dahil, kullanıcının 21 Aralık 2026 isteği).
7. **Yayın ve onay:** `videolar/YYYY-MM-DD-KONU-sunuculu.mp4` olarak push → GitHub Pages linki →
   Zapier Storage `ikizce_draft` → Telegram onay mesajı (HABER.md 6–7. adımlar).
   Göndermeden önce `ikizce_draft`'ta başka bekleyen taslak varsa kullanıcıya söyle.

Toplam süre hedefi: haber kısmı 60–80 sn + kapanış 12 sn. Kısa, öz, abartısız.
