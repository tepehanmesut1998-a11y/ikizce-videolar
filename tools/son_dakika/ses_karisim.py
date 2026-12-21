import json, math, subprocess, numpy as np, wave
B=60/140; GAP=0.35
PLAN=json.load(open('/home/claude/tts/plan.json'))
t=0.0; starts=[]; place=[]
for si,sc in enumerate(PLAN):
    t=math.ceil(t/B)*B
    if si==0: t=B
    starts.append(t); t+=0.6
    for it in sc: place.append((t,it['file'])); t+=it['dur']+GAP
    t+=0.3
DUR=t+0.4
beats=','.join(str(round(x/B)) for x in starts)
subprocess.run(['python3','/home/claude/music2.py',str(DUR),'/home/claude/v3_music.wav',beats],check=True)
SR=44100
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return a.reshape(-1,w.getnchannels())
mus=rd('/home/claude/v3_music.wav'); n=len(mus)
voice=np.zeros((n,2),np.float32)
for st,f in place:
    v=rd(f); i=int(st*SR); voice[i:i+len(v)]+=v[:max(0,min(len(v),n-i))]
# duck music under voice
env=np.abs(voice).max(1); k=int(0.25*SR)
env=np.convolve(env,np.ones(k)/k,'same'); duck=np.where(env>0.01,0.18,0.42)
duck=np.convolve(duck,np.ones(k)/k,'same')
mix=mus*duck[:,None]+voice*1.15
mix=np.tanh(mix*1.1)
w=wave.open('/home/claude/v3_mix.wav','w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print('ok',DUR)
