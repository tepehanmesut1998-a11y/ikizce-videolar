import sys,math,subprocess,numpy as np,cv2,glob,os
from plan import *
cv2.setNumThreads(1)
S=1.3;W,H=1080,1920
env=np.load('env.npy')
I={os.path.basename(f)[:-4]:cv2.imread(f,-1) for f in glob.glob('w/*.png')}
tkw=float(open('w/tkw').read())
bg=I['bg'][:,:,:3]; PW,PH=bg.shape[1],bg.shape[0]
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def back(x): x=min(1,max(0,x)); c=1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def blit(fr,l,x,y,a=1.,clip=None):
    X0,Y0,X1,Y1=clip or (0,0,fr.shape[1],fr.shape[0]); x,y=round(x),round(y); h,w=l.shape[:2]
    x0,y0,x1,y1=max(X0,x),max(Y0,y),min(X1,x+w),min(Y1,y+h)
    if x1<=x0 or y1<=y0 or a<=0: return
    s=l[y0-y:y1-y,x0-x:x1-x]; r=fr[y0:y1,x0:x1]
    if l.shape[2]==3 and a>=1: r[:]=s; return
    if l.shape[2]==3: r[:]=cv2.addWeighted(s,a,r,1-a,0); return
    al=cv2.cvtColor(cv2.convertScaleAbs(s[:,:,3],alpha=a),cv2.COLOR_GRAY2BGR); 
    r[:]=cv2.add(cv2.multiply(s[:,:,:3],al,scale=1/255),cv2.multiply(r,255-al,scale=1/255))
for k in list(I):
    if I[k].shape[2]==4 and I[k][:,:,3].min()==255: I[k]=I[k][:,:,:3].copy()
WALL=tuple(round(v*S) for v in (40,215,1040,945))
def wb(pl,n,x,y,a=1.): blit(pl,I[n],(40+x)*S,(215+y)*S,a,WALL)
rt=lambda i:[vs(3,1),vs(3,1)+1.5,vs(3,1)+2.9,vs(3,2)-.25,vs(3,2),vs(3,2)+.25][i]
def zoom(t):
    # yakın plan <-> geniş plan
    k=[(0,1.30),(ST[2]-.25,1.36),(ST[2]+.45,1.0),(ST[5]-.1,1.0),(ST[5]+.6,1.0),(DUR,1.05)]
    for (a,u),(b,v) in zip(k,k[1:]):
        if a<=t<=b: p=(t-a)/(b-a); p=p*p*(3-2*p) if b-a<1 else p; return u+(v-u)*p
    return 1.05
def scene(t): return max(i for i,s in enumerate(ST) if t>=s-1e-6)
INTRO_END=ST[1]
smooth=[0]*len(env)
for i in range(len(env)): smooth[i]=.45*(smooth[i-1] if i else 0)+.55*env[min(i+1,len(env)-1)]
def studio(t,fi):
    pl=bg.copy(); s=max(1,scene(t)); u=t-ST[s]
    if s==1: wb(pl,'logo',0,0)
    if s==2:
        if u<.3: wb(pl,'logo',0,0,1-u/.3)
        wb(pl,'ph',0,0,ease(u/.4))
        for i,tt in enumerate([vs(2,0),vs(2,0)+1.0,vs(2,1)]):
            p=ease((t-tt)/.35); wb(pl,f'p{i}',30+(1-p)*1000,130+i*194,min(1,p*1.5))
        if t>vs(2,1)+.2 and int((t-vs(2,1))*5)%2==0 and t<vs(2,1)+1.6:
            x,y=(40+30)*S,(215+130+388)*S; cv2.rectangle(pl,(int(x),int(y)),(int(x+940*S),int(y+172*S)),(31,210,255),10)
    if s==3:
        p=back(u/.45); wb(pl,'wage',0,-212*(1-p)); wb(pl,'lh',0,212,ease((u-.5)/.4))
        for i in range(6):
            p=ease((t-rt(i))/.3); wb(pl,f'r{i}',20+(1-p)*1000,286+i*73,min(1,p*1.5))
    if s==4: wb(pl,'res',0,0,ease(u/.3))
    if s==5:
        wb(pl,'fol',0,0,ease(u/.35)); z=1+.05*math.sin(t*7); b=I['btn']; b=cv2.resize(b,None,fx=z,fy=z)
        blit(pl,b,540*S-b.shape[1]/2,(215+645)*S-b.shape[0]/2,back((u-.3)/.4),WALL)
    e=smooth[min(fi,len(smooth)-1)]; m=0 if e<.12 else 1 if e<.35 else 2 if e<.65 else 3 if e<.95 else 4
    b=1 if (t+.9)%3.3<.13 else 0
    bob=2.2*math.sin(t*2.1)+min(e,1)*2.5; sw=3*math.sin(t*.9)
    blit(pl,I[f'an{m}{b}'],(240+sw)*S,(962+bob)*S); blit(pl,I['desk'],0,1325*S)
    z=zoom(t); fx,fy=540,1190
    M=np.float32([[z/S,0,fx-fx*z],[0,z/S,fy-fy*z]])
    return cv2.warpAffine(pl,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def lower(fr,t):
    s=max(1,scene(t)); u=t-ST[s]; p0=ease((t-ST[1]-.1)/.4); dx=-W*(1-p0)
    blit(fr,I['hd'],0,112-220*(1-p0))
    y=1392; blit(fr,I['tag'],dx,y)
    if s>1 and u<.3: blit(fr,I[f'h{s-1}'],0,y+84)
    blit(fr,I[f'h{s}'],dx if s==1 else W*(1-ease(u/.3)),y+84)
    cur=[i for i,v in enumerate(V) if v[4]>0 and v[0]-.12<=t]; blit(fr,I['s%d'%cur[-1]] if cur else I['sx'],dx,y+212)
    if t>ST[1]+.3:
        o=(t*150)%tkw; blit(fr,I['tk'],-o+210,y+348); blit(fr,I['live'],0,y+348)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
r=np.sqrt(((xx-540)/900)**2+((yy-880)/1200)**2); base=np.clip(1.15-r*.8,.15,1)
RAD=(base[...,None]*np.float32([22,16,205])).clip(0,255).astype(np.uint8)
def intro(t):
    fr=RAD.copy(); ov=fr.copy()
    for k in range(14):  # dönen ışın demetleri
        a=k*math.tau/14+t*.9; pts=np.int32([[540,880],[540+2200*math.cos(a),880+2200*math.sin(a)],[540+2200*math.cos(a+.2),880+2200*math.sin(a+.2)]]); cv2.fillPoly(ov,[pts],(60,50,255),cv2.LINE_AA)
    fr=cv2.addWeighted(ov,.4,fr,.6,0)
    for y in (330,1420):
        for k in range(-1,9):
            x=int(k*160+((t*420)%160)*(1 if y==330 else -1)); cv2.fillPoly(fr,[np.int32([[x,y],[x+80,y],[x+30,y+44],[x-50,y+44]])],(31,210,255),cv2.LINE_AA)
    def slam(n,t0,cy,z0):
        u=t-t0
        if u<0: return
        z=1+(z0-1)*(1-ease(u/.28)); z*=1+.012*max(0,u-.28)+.03*math.exp(-6*max(0,(u-.28)))*math.sin(30*u)
        l=cv2.resize(I[n],None,fx=z,fy=z); blit(fr,l,540-l.shape[1]/2,cy-l.shape[0]/2,min(1,.75+u/.1))
    slam('i1',-.05,690,1.9); slam('i2',B-.12,1160,2.3); slam('i3',2.5*B,1590,1.8)
    sh=max((1-(t-h)/.35) if 0<=t-h<.35 else 0 for h in (0.12,B+.1,2.5*B+.15))
    if sh>0: fr=cv2.warpAffine(fr,np.float32([[1,0,24*sh*math.sin(t*95)],[0,1,24*sh*math.cos(t*80)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    for h in (.12,B+.1):
        if 0<=t-h<.14: a=.6*(1-(t-h)/.14); fr=cv2.addWeighted(fr,1-a,np.full_like(fr,255),a,0)
    return fr
def frame(fi):
    t=fi/30; wipe=(t-(INTRO_END-.3))/.4
    if wipe<=0: return intro(t)
    fr=studio(t,fi); lower(fr,t)
    if wipe<1:  # perde ikiye ayrılır
        i=intro(t); p=wipe*wipe; d=int(p*560)
        if d<540: fr[:,:540-d]=i[:,d:540]; fr[:,540+d:]=i[:,540:W-d]
        cv2.rectangle(fr,(540-d-8,0),(540-d,H),(255,255,255),-1); cv2.rectangle(fr,(540+d,0),(540+d+8,H),(255,255,255),-1)
    for h in ST[2:]:
        if 0<=t-h<.15: a=.35*(1-(t-h)/.15); fr=cv2.addWeighted(fr,1-a,np.full_like(fr,255),a,0)
    if t>DUR-.3: fr=cv2.convertScaleAbs(fr,alpha=max(0,(DUR-t)/.3))
    return fr
if __name__=='__main__':
    if sys.argv[1]=='k':
        ims=[cv2.resize(frame(int(float(a)*30)),(540,960),interpolation=cv2.INTER_AREA) for a in sys.argv[2:]]
        while len(ims)%4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite('sheet.jpg',np.vstack([np.hstack(ims[i:i+4]) for i in range(0,len(ims),4)]))
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        ff=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 19 -threads 1 -pix_fmt yuv420p -video_track_timescale 15360 {o}'.split(),stdin=subprocess.PIPE)
        for f in range(a,b): ff.stdin.write(frame(f).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())
