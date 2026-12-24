// İkizce Cepte verileri. Yalnızca izin alınan kişilerin telefonu yazılır.
window.VERI = {
  guncelleme: "25 Aralık 2026",
  // durum: "acik" | "dikkat" | "buzlu". Yalnızca tarih bugünse sayfada görünür.
  rampa: { tarih: "", saat: "", durum: "" },
  ustalar: [
    { ad: "Fayansçı Yakup Usta", is: "Fayans, seramik, zemin", tel: "05346931644", wa: true },
    { ad: "Kornişçi Poyraz Usta", is: "Korniş montajı", tel: "05517996199" },
    { ad: "Ali Boyraz Usta", is: "Fitil değişimi, televizyon ve korniş montajı, pencere korkuluğu, inşaat sonrası temizlik", tel: "05446696574" }
  ],
  // { ad, is, tel, saat }
  esnaf: [],
  // Doğrulanan sorunlar. { ad, yer, basla: "YYYY-MM-DD", cozuldu: "" }. Kişi adı, daire no yazılmaz.
  sorunlar: [],
  // son: son başvuru günü (YYYY-MM-DD), geçince kendiliğinden kalkar
  ilanlar: [
    { ad: "Sağlık Bakanlığı: 36 temizlik görevlisi", is: "En az ilkokul mezunu, Malatya'da ikamet. Son başvuru 28 Aralık Pazartesi", link: "https://esube.iskur.gov.tr", son: "2026-12-28" }
  ]
};
