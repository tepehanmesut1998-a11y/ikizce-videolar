import asyncio, os, certifi, json, subprocess
ca=os.path.expanduser('~/.ccr/ca-bundle.crt'); certifi.where=lambda: ca
import edge_tts
t="Videoyu beğenin, paylaşın ve sayfamızı takip edin. İkizce Hizmet Merkezi: duyurular, hava durumu, nöbetçi eczane ve usta hizmetleri tek sayfada."
async def main():
    c=edge_tts.Communicate(t,'tr-TR-AhmetNeural',rate='+8%',boundary='WordBoundary'); w=[]
    with open('s5.mp3','wb') as f:
        async for ch in c.stream():
            if ch['type']=='audio': f.write(ch['data'])
            elif ch['type']=='WordBoundary': w.append((ch['offset']/1e7,(ch['offset']+ch['duration'])/1e7,ch['text']))
    return w
w=asyncio.run(main()); d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','s5.mp3']))
json.dump({'d':d,'w':w},open('son.json','w'),ensure_ascii=False); print(d,[(i,x[2]) for i,x in enumerate(w)])
