# ikizce-videolar
İkizce hizmet merkezi videoları 


## Kapanış (BÜTÜN videolar için zorunlu)
Kullanıcı isteği (21 Aralık 2026): bundan sonra **her videonun sonuna** sayfa tanıtım kapanışı eklenir.
`tools/kapanis.mp4` (~12 sn: ışıldayan çerçeve, zıplayan logo, beğen/yorum/paylaş/kaydet dokunuşları,
"Takip Et → Takip Ediliyor", Ahmet sesi, altyazı, efekt sesleri). `gunluk.py` ve `haber.py` bunu kendiliğinden ekler.
Bu araçlar dışında elle hazırlanan videolarda (ör. animasyonlu bilgi videoları) son adımda:
`python3 tools/kapanis_ekle.py video.mp4` çalıştırılır. Kapanışın kaynak kodu: `tools/kapanis_kaynak/`.
Instagram açıklamasının sonuna da `❤️ Beğen • 💬 Yorum yap • 📤 Paylaş • 🔖 Kaydet` satırı eklenir.
