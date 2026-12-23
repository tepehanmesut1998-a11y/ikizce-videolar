import numpy as np,json,wave
from r import T,DUR,P,st,badge_t
SR=48000;N=int(DUR*SR);m=np.zeros(N);fx=np.zeros(N);v=np.zeros(N);rng=np.random.default_rng(3)
def add(b,t,x,g=1.):
    i=int(t*SR)
    if 0<=i<N: x=x[:N-i]; b[i:i+len(x)]+=x*g
tt=lambda d:np.arange(int(d*SR))/SR
def pluck(f,d=.7): t=tt(d); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*6)+.18*np.sin(6*np.pi*f*t)*np.exp(-t*12))*np.exp(-t*5.5)*np.minimum(1,t/.004)
def pad(f,d): t=tt(d); return sum(np.sin(2*np.pi*f*k*t)/k**1.7 for k in(1,1.003,2,3))*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.5)
def hz(n): return 440*2**((n-69)/12)
B=60/108; CH=[(48,[60,64,67,72]),(55,[59,62,67,71]),(57,[60,64,69,72]),(53,[60,65,69,72])]
b=0; O=1.2
while O+b*B<DUR:
    r,n=CH[int(b//4)%4]; t=O+b*B
    if b%4==0:
        for x in n[:3]: add(m,t,pad(hz(x),4*B+.3),.05)
    for j,q in enumerate((0,.5)): add(m,t+q*B,pluck(hz(n[[0,2,1,3,2,3,1,2][int((b%4)*2+j)]]+12)),.15)
    if b%2==0: add(m,t,pluck(hz(r),.9),.3)
    k=tt(.22)
    if b>=4: add(m,t,np.sin(2*np.pi*(48*k+9*(1-np.exp(-k*30))))*np.exp(-k*14),.42)
    h=tt(.06)
    if b>=4: add(m,t+B/2,np.diff(rng.standard_normal(len(h)+1))*np.exp(-h*75),.05)
    if b>=8 and b%2==1: h=tt(.12); add(m,t,np.diff(rng.standard_normal(len(h)+1))*np.exp(-h*35),.07)
    b+=1
def whoosh(d=.9):
    t=tt(d); x=rng.standard_normal(len(t)); x=np.convolve(x,np.ones(24)/24,'same'); return x*np.sin(np.pi*t/d)**2
def pop(f=600): t=tt(.13); return np.sin(2*np.pi*(f*t+f*2.2*t*t))*np.exp(-t*28)
def ding(f): t=tt(1.1); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*4)
def anons(f): t=tt(1.5); return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.exp(-t*3)*np.minimum(1,t/.006)
for i,f in enumerate((523.3,659.3,784)): add(fx,.03+i*.32,anons(f),.32)
for i in range(1,9): add(fx,T[i]-.5,whoosh(),.55)
for i in range(1,8): add(fx,badge_t(i),ding(1046),.13); add(fx,badge_t(i)+.09,ding(1568),.11)
for i,x in enumerate([st(2,2),st(2,3),st(3,1),st(3,1)+.65,st(3,2),st(3,2)+.7]): add(fx,x,pop(520+i*40),.25)
for i in range(5): add(fx,T[8]+.45+i*.22,pop(500+i*90),.25)
add(fx,st(8,2)-.1,pop(420),.35)
for j in range(16): add(fx,T[3]+.4+j*.075,ding(2093 if j%2 else 1976),.035)
for s in P:
    for u,q,a,z in s['aud']: x=np.frombuffer(wave.open(q).readframes(10**9),np.int16)/32768.; add(v,u,x[int(a):int(z)])
def sm(x,k=9600): z=np.cumsum(np.pad(x,(k//2+1,k//2))); return (z[k:]-z[:-k])[:N]/k
d=sm(np.where(sm(np.abs(v))>.006,.42,1.))
v*=.8/np.abs(v).max(); o=v+(m*.62)*d+fx*.8*np.sqrt(np.maximum(d,0))
f=int(.8*SR); o[-f:]*=np.linspace(1,0,f); o=np.tanh(o*1.15); o*=.93/np.abs(o).max()
w=wave.open('mix.wav','w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(o[:,None],2,1)*32767).astype(np.int16).tobytes())
