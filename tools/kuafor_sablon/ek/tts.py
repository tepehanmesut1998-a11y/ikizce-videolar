import asyncio,ssl,os,json,subprocess,aiohttp,edge_tts,wave,numpy as np
# sahne -> cümleler; cümle = [(okunuş, altyazı), ...]
S=[
 [[("Peki, size ne göndereceğiz?","Peki size ne göndereceğiz?")],[("Üç şey: Site bağlantınız,","Üç şey: Site bağlantınız,"),("kurulum videonuz ve karekodunuz.","kurulum videonuz ve karekodunuz.")]],
 [[("Mesajdaki bağlantıya basılı tutun, kopyalayın.","Mesajdaki bağlantıya basılı tutun, kopyalayın.")]],
 [[("Instagram'da profilinizi açın,","Instagram'da profilinizi açın,"),("Profili düzenle'ye dokunun.","Profili düzenle'ye dokunun.")]],
 [[("Bağlantılar'a girin,","Bağlantılar'a girin,"),("Harici bağlantı ekle'yi seçin.","Harici bağlantı ekle'yi seçin.")]],
 [[("Adresi yapıştırın,","Adresi yapıştırın,"),("başlığa Online randevu yazın ve kaydedin.","başlığa \"Online randevu\" yazın ve kaydedin.")]],
 [[("Siteniz artık profilinizde.","Siteniz artık profilinizde.")],[("Müşteri dokunur, randevusunu seçer.","Müşteri dokunur, randevusunu seçer.")]],
 [[("Mesaj WhatsApp'ınıza gelir, siz onaylarsınız.","Mesaj WhatsApp'ınıza gelir, siz onaylarsınız.")]],
 [[("Karekodu da aynanıza asın.","Karekodu da aynanıza asın.")],[("Fiyatınız değişirse bize yazın, biz güncelleriz.","Fiyatınız değişirse bize yazın, biz güncelleriz.")]],
]
async def gen(text,path):
    ctx=ssl.create_default_context(cafile=os.path.expanduser('~/.ccr/ca-bundle.crt'))
    for k in range(4):
        try:
            c=edge_tts.Communicate(text,'tr-TR-AhmetNeural',rate='+5%',boundary='WordBoundary',connector=aiohttp.TCPConnector(ssl=ctx),proxy=os.environ.get('HTTPS_PROXY'))
            b=[]
            with open(path,'wb') as f:
                async for m in c.stream():
                    if m['type']=='audio': f.write(m['data'])
                    elif m['type']=='WordBoundary': b.append((m['offset']/1e7,m['text']))
            if os.path.getsize(path)>1000: return b
        except Exception as e: print('retry',repr(e)[:200])
    raise SystemExit('tts '+text)
async def main():
    t=0.0; plan=[]
    for si,sc in enumerate(S):
        st=t if si==0 else t; vs=t+(0.4); u=vs; subs=[];aud=[]
        for li,parts in enumerate(sc):
            p=f'tts/{si}_{li}.mp3'; b=await gen(' '.join(a for a,_ in parts),p); q=p[:-3]+'wav'
            subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-ar','48000','-ac','1',q],check=True)
            a=np.frombuffer(wave.open(q).readframes(10**9),np.int16).astype(float)/32768
            nz=np.where(abs(a)>0.008)[0]; i0=max(0,nz[0]-1200); i1=min(len(a),nz[-1]+3600); off=i0/48000; d=(i1-i0)/48000
            aud.append((u,q,i0,i1)); n=0; tot=len(b); words=sum(len(x.split()) for x,_ in parts); ts=[]
            for say,sub in parts:
                k=min(tot-1,round(n*tot/words)); ts.append(0 if n==0 else b[k][0]-off); n+=len(say.split())
            ts.append(d+0.15)
            for j,(say,sub) in enumerate(parts): subs.append((u+ts[j],u+ts[j+1],sub))
            u+=d+0.3
        t=u+(0.25 if si<len(S)-1 else 0.35)
        plan.append(dict(start=0 if si==0 else st,end=t,subs=subs,aud=aud))
        print(si,round(st,2),round(t,2),[ (round(x,2),z) for x,y,z in subs])
    json.dump(plan,open('plan.json','w'),ensure_ascii=False,default=float)
asyncio.run(main())
