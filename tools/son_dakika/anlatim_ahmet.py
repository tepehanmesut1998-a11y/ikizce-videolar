import asyncio, ssl, os, json, subprocess, aiohttp, edge_tts
# scene -> list of (say, sub)
SCENES = [
 [("İkizce Haber Bülteni sunar.", "İkizce Haber Bülteni sunar."),
  ("Son dakika. Van'dan Malatya'ya peş peşe depremler.", "Son dakika: Van'dan Malatya'ya peş peşe depremler."),
  ("Uzmanlar Malatya için ne diyor, ne öneriyor?", "Uzmanlar Malatya için ne diyor, ne öneriyor?")],
 [("AFAD verilerine göre, on altı Aralık'ta Pütürge'de dört nokta yedi büyüklüğünde deprem oldu.", "AFAD verilerine göre 16 Aralık'ta Pütürge'de 4,7 büyüklüğünde deprem oldu."),
  ("Yirmi Aralık gecesi Van Muradiye'de beş nokta yedi, aynı gün Doğanşehir'de dört nokta iki büyüklüğünde sarsıntı kaydedildi.", "20 Aralık gecesi Van Muradiye'de 5,7, aynı gün Doğanşehir'de 4,2 büyüklüğünde sarsıntı kaydedildi."),
  ("Bugün saat on beş kırkta ise Muradiye, beş nokta dörtlük depremle yeniden sallandı.", "Bugün saat 15.40'ta ise Muradiye 5,4'lük depremle yeniden sallandı."),
  ("Van'daki ilk depremde beş kişi yaralandı.", "Van'daki ilk depremde 5 kişi yaralandı.")],
 [("Peki Van ile Malatya bağlantılı mı?", "Peki Van ile Malatya bağlantılı mı?"),
  ("İki bölge arasında yaklaşık beş yüz kilometre var.", "İki bölge arasında yaklaşık 500 kilometre var."),
  ("Van'daki depremler farklı bir fay sisteminde oldu. Uzmanlar Malatya'daki fayları ayrı değerlendiriyor.", "Van'daki depremler farklı bir fay sisteminde oldu. Uzmanlar Malatya'daki fayları ayrı değerlendiriyor.")],
 [("Profesör Doktor Osman Bektaş, küçük depremlerin büyük deprem tehlikesinin bittiği anlamına gelmediğini hatırlattı.", "Prof. Dr. Osman Bektaş, küçük depremlerin büyük deprem tehlikesinin bittiği anlamına gelmediğini hatırlattı."),
  ("Bektaş ve Profesör Doktor Şener Üşümezsoy, Pütürge Fayı'ndaki kırılmamış kesime dikkat çekiyor.", "Bektaş ve Prof. Dr. Şener Üşümezsoy, Pütürge Fayı'ndaki kırılmamış kesime dikkat çekiyor."),
  ("Profesör Doktor Hasan Sözbilir ise bölgedeki deprem etkinliğinin azalarak sürdüğünü söylüyor.", "Prof. Dr. Hasan Sözbilir ise bölgedeki deprem etkinliğinin azalarak sürdüğünü söylüyor.")],
 [("Uzmanların önerisi net.", "Uzmanların önerisi net:"),
  ("Hasarlı binalara girmeyin. Daha önce hasar almış binanızı yetkililere kontrol ettirin.", "Hasarlı binalara girmeyin. Daha önce hasar almış binanızı yetkililere kontrol ettirin."),
  ("Deprem çantanızı hazır tutun, bilgiyi AFAD ve Kandilli'den takip edin.", "Deprem çantanızı hazır tutun, bilgiyi AFAD ve Kandilli'den takip edin."),
  ("Depremin zamanı önceden bilinemez. Panik değil, hazırlık.", "Depremin zamanı önceden bilinemez. Panik değil, hazırlık!"),
  ("İkizce Haber Bülteni'ni izlediniz.", "İkizce Haber Bülteni'ni izlediniz.")],
]
OUT='/home/claude/tts'
async def gen(text, path):
    ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
    for _ in range(3):
        try:
            await edge_tts.Communicate(text,'tr-TR-AhmetNeural',rate='+10%',connector=aiohttp.TCPConnector(ssl=ctx),proxy=os.environ.get('HTTPS_PROXY')).save(path)
            if os.path.getsize(path)>1000: return
        except Exception as e: print('retry',e)
    raise RuntimeError(text)
def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
async def main():
    plan=[]
    for si,sc in enumerate(SCENES):
        items=[]
        for li,(say,sub) in enumerate(sc):
            p=f'{OUT}/s{si}_{li}.mp3'
            if not os.path.exists(p) or os.path.getsize(p)<1000: await gen(say,p)
            q=p.replace('.mp3','.wav')
            subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar','44100','-ac','2',q],check=True)
            items.append({'file':q,'sub':sub,'dur':dur(q)})
        plan.append(items)
    json.dump(plan,open(f'{OUT}/plan.json','w'),ensure_ascii=False,indent=1)
    for si,sc in enumerate(plan): print(si,[round(i['dur'],2) for i in sc])
asyncio.run(main())
