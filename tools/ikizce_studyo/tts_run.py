import asyncio, ssl, os, json, subprocess, aiohttp, edge_tts
# scene -> list of (say, sub)
SCENES = [
 [("Son dakika!","Son dakika!")],
 [("Asgari Ücret Tespit Komisyonu bugün üçüncü kez toplandı.","Asgari Ücret Tespit Komisyonu bugün üçüncü kez toplandı.")],
 [("Hükümet ve işveren temsilcisi Tisk masadaydı.","Hükümet ve işveren temsilcisi TİSK masadaydı."),
  ("Türk İş ise, komisyonun yapısını adil bulmadığı için katılmadı.","TÜRK-İŞ ise komisyonun yapısını adil bulmadığı için katılmadı.")],
 [("Şu anki asgari ücret, net yirmi sekiz bin yetmiş beş lira.","Şu anki asgari ücret net 28.075 lira."),
  ("Türk İş kırk altı bin, Disk en az altmış beş bin lira istiyor.","TÜRK-İŞ 46 bin, DİSK en az 65 bin lira istiyor."),
  ("Hükümet ve Tisk henüz rakam açıklamadı.","Hükümet ve TİSK henüz rakam açıklamadı.")],
 [("Peki sonuç? Şu ana kadar açıklanan bir karar yok.","Peki sonuç? Şu ana kadar açıklanan bir karar yok.")],
 [("Karar çıktığı an, son dakika haberiyle karşınızda olacağız.","Karar çıktığı an son dakika haberiyle karşınızda olacağız."),
  ("Kaçırmamak için sayfamızı şimdi takip edin!","Kaçırmamak için sayfamızı şimdi takip edin!")],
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
