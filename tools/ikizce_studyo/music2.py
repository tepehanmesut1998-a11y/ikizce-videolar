import numpy as np, wave
import sys
SR=44100; DUR=float(sys.argv[1]); BPM=140; B=60/BPM
n=int(SR*DUR); t=np.arange(n)/SR
out=np.zeros(n)
rng=np.random.default_rng(7)

def saw(f,tt): return 2*((tt*f)%1)-1
def lp(x,a):  # one-pole lowpass
    y=np.empty_like(x); s=0.0
    for i in range(len(x)):
        s+=a*(x[i]-s); y[i]=s
    return y

# tense string ostinato: 16th-note staccato, D minor / Bb / Gm / A pattern
roots=[146.83,116.54,98.00,110.00]  # D3 Bb2 G2 A2
chords={146.83:[1,1.189,1.498],116.54:[1,1.26,1.498],98.00:[1,1.189,1.498],110.00:[1,1.26,1.498]}
step=B/4
strings=np.zeros(n)
k=0; tt0=0.0
while tt0<DUR-0.3:
    bar=int(tt0/(4*B))%4; r=roots[bar]
    L=int(step*0.8*SR); i0=int(tt0*SR)
    if i0+L>n: break
    tl=np.arange(L)/SR
    env=np.minimum(1,tl/0.008)*np.exp(-tl*9)
    acc=1.0 if k%4==0 else 0.65
    s=sum(saw(r*m*2,tl)+0.5*saw(r*m*2*1.003,tl) for m in chords[r])
    strings[i0:i0+L]+=s*env*acc
    k+=1; tt0+=step
strings=lp(strings,0.18)*0.11
# rising tension pad
pad=(saw(73.42,t)+saw(73.42*1.005,t)+saw(110,t))*np.clip(t/DUR,0,1)**1.5
pad=lp(pad,0.03)*0.08
# tick-tock clock every 8th
tick=np.zeros(n)
for j in range(int(DUR/(B/2))):
    i0=int(j*B/2*SR); L=int(0.03*SR)
    if i0+L>n: break
    tl=np.arange(L)/SR
    f=2400 if j%2==0 else 1800
    tick[i0:i0+L]+=np.sin(2*np.pi*f*tl)*np.exp(-tl*220)
tick*=0.12
# hits on given beats
hits=np.zeros(n)
hit_beats=[int(x) for x in sys.argv[3].split(",")]
for hb in hit_beats:
    i0=int(hb*B*SR); L=int(1.4*SR)
    if i0>=n: continue
    L=min(L,n-i0); tl=np.arange(L)/SR
    f=90*np.exp(-tl*6)+38
    boom=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tl*3.2)
    nz=rng.standard_normal(L)*np.exp(-tl*18)*0.5
    hits[i0:i0+L]+=boom+lp(nz,0.25)
hits*=0.55
# kick on beats
kick=np.zeros(n)
for j in range(int(DUR/B)):
    if j%4 in (0,2):
        i0=int(j*B*SR); L=int(0.25*SR)
        if i0+L>n: break
        tl=np.arange(L)/SR
        f=120*np.exp(-tl*30)+45
        kick[i0:i0+L]+=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tl*14)
kick*=0.35
mix=strings+pad+tick+hits+kick
# fade out last 1.2 s
fo=np.clip((DUR-t)/2.0,0,1); mix*=fo
mix=np.tanh(mix*1.4)/np.tanh(1.4)
mix=mix/np.max(np.abs(mix))*0.92
st=np.stack([mix,np.roll(mix,int(0.012*SR))*0.96],1)
with wave.open(sys.argv[2],'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok', [round(h*B,3) for h in hit_beats])
