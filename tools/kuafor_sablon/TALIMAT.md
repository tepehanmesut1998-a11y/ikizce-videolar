# Kuaför / berber sayfası şablonu

Kullanıcı bir kuaför sayfası attığında iki şey hazırlanır: örnek site ve yaklaşık 140 saniyelik video.

## Site
- Erkek: `ornek/berber/index.html`, kadın: `ornek/salon/index.html`. İşletmeye göre betikteki `S` bölümü (hizmet, fiyat, saat, randevu, ödül, whatsapp, harita), başlık, adres ve renk değişir.
- Bölümler: karşılama, ödüller, modeller ("Bu modeli istiyorum"), fiyat ve randevu, damat (kadında gelin) bölümü, adres ve saatler.
- Randevu yalnızca istek gönderir, işletme onaylar. Dolu saat bilinmez, aksi söylenmez.

## Video akışı (dikey, 1080x1920, 30 fps, Ahmet sesi, altyazı)
1. Müşteri cevap bekliyor  2. Siteniz karşılar  3. Ödüller  4. Modeller  5. Fiyat, gün, saat  6. Damat ve adres  7. Tek dokunuşla onay  8. Bugün / Sitenizle
9. Ek bölüm: ne göndereceğiz (bağlantı, kurulum videosu, karekod), boş profilde ekleme adımları, müşterinin kullanımı, onay, karekod ve güncelleme
10. Ana ekrana ekleme: tarayıcıda aç, Android, iPhone, tek dokunuşla açılır (`ana-ekran/`)
11. Gizlilik: şifre istemeyiz, siz onaylarsınız, gizli kalanlar, mesaj size gelir, müşterinin numarası, ayrılınca silme, sitenin altındaki metin (`gizlilik/`)
12. Üç adımda siteniz hazır, "Beğenmezseniz ücret yok"
- `ana/` = 1-8 ve 12, `ek/` = 9. Her ikisinde sayfa `site/` altında, örnek site `site/berber/` olarak durur (`ek/plan.json` orada `planb.json` adıyla). Sıra: tts.py, plan.json'u site/ içine kopyala, ses.py, film.py. `ek/parca.py BAS SON CIKTI` ana filmi parça parça çizer (0-1065 ve 1065-1312), araya `ek` filmi girer, ffmpeg concat `-c copy`. Metin değişirse plan.json zamanları ve html içindeki saniyeler birlikte güncellenir.
- Seslendirme, html içindeki sabit saniyelere bağlıdır. Metin aynıysa ses yeniden üretilmez.

## Kurallar
- İşletme kabul etmeden adı, fotoğrafı, logosu kullanılmaz; "Usta Makas" gibi uydurma isim ve "örnek" yazısı kalır.
- Kabul edince kendi adı, gerçek fiyatları ve gerçek ödülleri konur. Uydurma ödül, yorum, kazanç rakamı yazılmaz.
- Müşteri fotoğrafı için izin gerekir. Müşteri bilgisi ve onaysız taslak bu herkese açık depoya konmaz.
- Her sitenin altında "© YIL İŞLETME ADI. Tüm hakları saklıdır." ve açılan "Gizlilik ve haklar" bölümü bulunur (örnek sitelerde hazır). Gerçek müşteride "(örnek işletme)" silinir, site sahibinin onayladığı resmî ad ve iletişim yazılır. Siteye form, sayaç, harita gibi veri toplayan bir şey eklenirse metin de değişir.
- Müşteri siteleri bu depoda durmaz: her müşteriye ayrı gizli depo, yayın Cloudflare Pages.
- Her sitede `uygulama.webmanifest` ve `ikon-180/192/512.png` bulunur; müşteride kendi adı ve logosu konur, yoksa ana ekranda çirkin görünür.
- Berber sitesinin görünümü (25 Aralık 2026): koyu yeşil zemin, pirinç vurgu, bordo damat bölümü, Bodoni başlık, kemerli ayna içinde portreler. Kullanıcı "profesyonel, şık, yakışıklı" istedi. Gerçek müşteride portrelerin yerine kendi fotoğrafları konur.
- Instagram mesajı için kısa sürüm 55 saniyedir (60 saniyeyi geçmesin): ana 0-1065. kare, `ek` 0-196, `gizlilik` 81-231, ana 1065-1312. `parca.py SAYFA.html BAS SON CIKTI.mp4` her bölümü çizer. Kullanıcı uzun videoyu Instagram'dan atamadı, müşteriye bu gider.
- Üç video hâlinde gönderilir, hepsi 60 saniyenin altında: **tanıtım** 55 sn (yukarıda), **kurulum** 58,5 sn (`giris` 0-96, `ek` 197-1129, `ana-ekran` 0-727), **gizlilik** 35 sn (`gizlilik` 0-1055). Sayfa dosyaları plan.json'u kendi adıyla ister (planb/plang/planh/plani.json).

## İsme özel ürün satan sayfalar
- Örnek: `ornek/isimlik/` (uydurma ad "Harf Atölyesi"). Müşteri adını yazar, yazı duvarda canlı görünür. Ürün, malzeme, yazı biçimi, adet, ödeme seçer, sipariş WhatsApp mesajı olur. İşletme bilgileri betikteki `S` bölümünde.
- Gerçek müşteride ürünler, fiyatlar, kargo, yazı biçimleri ve fotoğraflar işletmeden alınır.
- Tanıtım videosu (49 sn): `tools/isimlik_tanitim/`. Sıra: tts.py, plan.json ve `ornek/isimlik` site/ içine, ses.py, parca.py film.html 0 1464 v.mp4.

## Güvenlik (bütün sitelerde ZORUNLU, kullanıcı 27 Aralık 2026'da istedi)
1. `<meta charset>` hemen ardına: `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'">` ve `<meta name="referrer" content="no-referrer">`.
2. Betik sayfanın içinde değil `uygulama.js` dosyasında durur, `onclick="..."` gibi satır içi olay kullanılmaz. Yazı tipi, resim ve simge sitenin kendi klasöründen gelir. Dış sayaç, harita, video ya da yazı tipi eklenmez. Mutlaka gerekiyorsa kurala yalnızca o adres eklenir ve gizlilik metni değişir.
3. Üyelik, ödeme, şifre alanı yok. Yazılanlar saklanmaz, yalnızca WhatsApp mesajı olur. Kullanıcının yazdığı metin sayfaya `textContent` ile ya da kaçışlanarak konur.
4. İzin alınmayan telefon, isim, fotoğraf yazılmaz. Müşteri dosyaları bu herkese açık depoya konmaz.
5. Yayından önce denenir: hata yok, düğmeler ve WhatsApp mesajı çalışıyor, `fetch('https://example.com')` engelleniyor, yayındaki dosya yereldekiyle aynı.
6. Müşteriye "kopyalanamaz" ya da "yüzde yüz güvenli" denmez.
- Film çekiminde sitenin `v*/site/` içindeki kopyasından bu kural satırı çıkarılır, çünkü film betiği `eval` kullanır.
