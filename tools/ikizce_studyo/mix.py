from plan import *
import subprocess,numpy as np,wave
SR=44100
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return a.reshape(-1,w.getnchannels())
subprocess.run(['python3','music2.py',str(DUR),'music.wav',','.join(str(round(x/B)) for x in ST)],check=True)
m=rd('music.wav'); n=len(m); v=np.zeros((n,2),np.float32)
for a,_,_,f,_,_ in V:
    x=rd(f); i=int(a*SR); x=x[:n-i]; v[i:i+len(x)]+=x
k=int(.25*SR); c=np.cumsum(np.r_[np.zeros(k),np.abs(v).max(1),np.zeros(k)]); 
env=(c[k:k+n]-c[:n])/k; env=np.maximum(env,(c[2*k-1:2*k-1+n]-c[k-1:k-1+n])/k)
d=np.where(env>.01,.15,.42); c=np.cumsum(np.r_[np.full(k,d[0]),d]); d=(c[k:]-c[:n])/k
x=np.tanh((m*d[:,None]+v*1.15)*1.1)
w=wave.open('mix.wav','w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
F=int(DUR*30)+1; e=np.array([np.sqrt((v[int(i*SR/30):int((i+1)*SR/30)]**2).mean() if int(i*SR/30)<n else 0) for i in range(F)])
np.save('env.npy',np.nan_to_num(e/np.percentile(e[e>.005],92)))
print(DUR,[round(s,2) for s in ST])
