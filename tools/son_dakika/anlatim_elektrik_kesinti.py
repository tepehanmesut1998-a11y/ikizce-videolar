import asyncio, ssl, os, json, subprocess, aiohttp, edge_tts
# scene -> list of (say, sub)
SCENES = [
 [("İkizce Haber Bülteni sunar.","İkizce Haber Bülteni sunar."),
  ("Son dakika.","Son dakika!"),
  ("İkizce Hizmet Merkezi olarak, oluşan elektrik kesintisi için yüz seksen altı ile görüşme sağlayıp arıza kaydı oluşturduk.","İkizce Hizmet Merkezi olarak oluşan elektrik kesintisi için 186 ile görüşme sağlayıp arıza kaydı oluşturduk.")],
 [("İkizce'de elektrikler kesildi.","İkizce'de elektrikler kesildi."),
  ("Arıza kaydı, sayfamız İkizce Hizmet Merkezi tarafından oluşturuldu.","Arıza kaydı, sayfamız İkizce Hizmet Merkezi tarafından oluşturuldu.")],
 [("Edinilen bilgiye göre, kesinti arıza kaynaklı olup ekipler çalışmalarını sürdürüyor.","Edinilen bilgiye göre kesinti arıza kaynaklı olup ekipler çalışmalarını sürdürüyor."),
  ("En kısa zamanda yeniden enerji verilmesi planlanıyor.","En kısa zamanda yeniden enerji verilmesi planlanıyor.")],
 [("Elektrik gelmeden önce hassas cihazlarınızın fişini çekin.","Elektrik gelmeden önce hassas cihazlarınızın fişini çekin."),
  ("Kesinti uzarsa siz de yüz seksen altıyı arayabilirsiniz.","Kesinti uzarsa siz de 186'yı arayabilirsiniz."),
  ("Sıcak gelişmelerden haberdar olmak için sayfamızı takip etmeyi unutmayın.","Sıcak gelişmelerden haberdar olmak için sayfamızı takip etmeyi unutmayın."),
  ("İkizce Haber Bülteni'ni izlediniz.","İkizce Haber Bülteni'ni izlediniz.")],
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
