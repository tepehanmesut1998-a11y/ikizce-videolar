import cairocffi as C, json, math, sys, subprocess, random
from math import pi,sin,cos
W,H,FPS=1080,1920,30
P=json.load(open('plan.json')); T=[s['start'] for s in P]+[P[-1]['end']]; DUR=T[-1]
SUB=[x for s in P for x in s['subs']]
def st(i,j): return P[i]['subs'][j][0]
GY=1430; SX=1300
# ---------- yardımcılar
def hx(c): return tuple(int(c[i:i+2],16)/255 for i in(1,3,5))
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def pr(t,a,d): return cl((t-a)/d)
def eo(x): return 1-(1-x)**3
def eio(x): return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def back(x): c=1.7; return 0 if x<=0 else 1+(c+1)*(x-1)**3+c*(x-1)**2
def mix(a,b,k): return tuple(p+(q-p)*k for p,q in zip(a,b))
def src(c,col,a=1): c.set_source_rgba(*(hx(col) if isinstance(col,str) else col),a)
def rr(c,x,y,w,h,r):
    r=min(r,w/2,h/2); c.new_path(); c.arc(x+w-r,y+r,r,-pi/2,0); c.arc(x+w-r,y+h-r,r,0,pi/2); c.arc(x+r,y+h-r,r,pi/2,pi); c.arc(x+r,y+r,r,pi,1.5*pi); c.close_path()
def box(c,x,y,w,h,r,col,a=1): 
    if w>0 and h>0: rr(c,x,y,w,h,r); src(c,col,a); c.fill()
def circ(c,x,y,r,col,a=1): 
    if r>0: c.new_path(); c.arc(x,y,r,0,2*pi); src(c,col,a); c.fill()
def poly(c,pts,col,a=1):
    c.new_path(); [c.line_to(*p) for p in pts]; c.close_path(); src(c,col,a); c.fill()
def line(c,pts,w,col,a=1):
    c.new_path(); [c.line_to(*p) for p in pts]; c.set_line_width(w); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); src(c,col,a); c.stroke()
def tw(c,s,z,f='MXBlack'): c.select_font_face(f); c.set_font_size(z); return c.text_extents(s)[4]
def txt(c,s,x,y,z,col='#ffffff',f='MXBlack',al=.5,a=1,sh=0,maxw=None):
    w=tw(c,s,z,f)
    if maxw and w>maxw: z*=maxw/w; w=tw(c,s,z,f)
    if sh:
        for d in (3,6): c.move_to(x-w*al,y+d); src(c,'#04102e',.28*a*sh); c.show_text(s)
    c.move_to(x-w*al,y); src(c,col,a); c.show_text(s)
class at:
    def __init__(s,c,x,y,k=1,rot=0): s.c,s.v=c,(x,y,k,rot)
    def __enter__(s): s.c.save(); s.c.translate(*s.v[:2]); s.c.rotate(s.v[3]); k=max(s.v[2],1e-3); s.c.scale(k,k)
    def __exit__(s,*a): s.c.restore()
def check(c,x,y,r,k=1,col='#1fb765'):
    if k<=0: return
    with at(c,x,y,k): circ(c,0,0,r*1.12,'#ffffff'); circ(c,0,0,r,col); line(c,[(-r*.42,r*.04),(-r*.1,r*.36),(r*.46,-r*.32)],r*.2,'#ffffff')
def pill(c,s,x,y,z,k,bg='#1fb765',fg='#ffffff',ic=True):
    if k<=0: return
    with at(c,x,y,k):
        w=tw(c,s,z); e=z*1.25 if ic else 0; W_=w+e+z*1.3; h=z*1.75
        box(c,-W_/2,-h/2+6,W_,h,h/2,'#04102e',.3); box(c,-W_/2,-h/2,W_,h,h/2,bg)
        txt(c,s,-W_/2+z*.65+e,z*.36,z,fg,al=0)
        if ic:
            q=-W_/2+z*.95; circ(c,q,0,z*.52,'#ffffff')
            line(c,[(q-z*.22,z*.02),(q-z*.05,z*.2),(q+z*.24,-z*.17)],z*.13,bg)
# ---------- kişi, otobüs, ağaç
def person(c,x,y,h,shirt,pants='#26335c',hair='#3a2618',ph=None,bag=None,scarf=False,coat=None,wave=0,flip=1):
    with at(c,x,y,h/100):
        c.scale(flip,1); s=0 if ph is None else sin(ph)*13; bob=0 if ph is None else abs(cos(ph))*2
        line(c,[(-5,-38),(-5-s,-3)],9,pants); line(c,[(5,-38),(5+s,-3)],9,pants)
        line(c,[(-5-s,-1),(1-s,-1)],7,'#1c1c2b'); line(c,[(5+s,-1),(11+s,-1)],7,'#1c1c2b')
        c.translate(0,-bob)
        if bag: box(c,-25,-70,17,29,7,bag)
        line(c,[(-11,-65),(-15-s*.6,-42)],7,coat or shirt)
        box(c,-14,-74,28,40,11,coat or shirt)
        if coat: poly(c,[(-5,-74),(5,-74),(0,-58)],shirt)
        if wave: 
            q=sin(wave)*6; line(c,[(11,-66),(24,-80),(27+q,-98)],7,coat or shirt); circ(c,27+q,-101,4.5,'#f3c5a0')
        else: line(c,[(11,-65),(15+s*.6,-42)],7,coat or shirt)
        circ(c,0,-86,13.5,'#f3c5a0')
        if scarf: 
            c.new_path(); c.arc(0,-86,16,pi*.62,pi*2.12); c.close_path(); src(c,scarf); c.fill(); circ(c,3,-85,10,'#f3c5a0')
        else: c.new_path(); c.arc(0,-88,14.5,pi*.95,pi*2.02); c.close_path(); src(c,hair); c.fill()
        circ(c,6,-86,1.6,'#2a1c14')
def bus(c,x,y,k,label,dist,col='#e8392f',night=0,door=0):
    with at(c,x,y,k):
        box(c,-300,-12,600,24,12,'#000000',.22)
        box(c,-300,-205,600,185,26,col); box(c,-300,-70,600,50,16,mix(hx(col),(0,0,0),.25))
        box(c,-300,-100,600,14,0,'#ffffff',.9)
        g='#ffe28a' if night>.5 else '#bfe6ff'
        for i in range(5):
            if i==3: continue
            box(c,-280+i*104,-180,92,70,9,g); poly(c,[(-270+i*104,-180),(-240+i*104,-180),(-262+i*104,-110),(-280+i*104,-110)],'#ffffff',.3)
            if i<3: circ(c,-234+i*104,-132,15,'#24335f',.55); box(c,-254+i*104,-120,40,10,5,'#24335f',.55)
        box(c,32,-180,92,152,8,'#1d2a55'); d=34*door
        box(c,36-d*.2,-176,40-d,144,5,g); box(c,80+d,-176,40-d,144,5,g)
        box(c,250,-180,50,82,12,g); circ(c,290,-52,11,'#fff3b0'); box(c,-300,-60,10,24,4,'#ff8a80')
        box(c,-150,-236,300,44,10,'#10172f'); txt(c,label,0,-204,28,'#ffc93c',maxw=280)
        for wx in(-190,190):
            circ(c,wx,-14,38,'#161a2b'); circ(c,wx,-14,19,'#aab4cc')
            for q in range(4): 
                a=dist/38+q*pi/2; line(c,[(wx,-14),(wx+cos(a)*17,-14+sin(a)*17)],4,'#5b678a')
def tree(c,x,s,t,col='#1f8f5a'):
    w=sin(t*1.3+x)*3
    with at(c,x,GY-1430,s):
        box(c,-7,-70,14,72,4,'#7a5136'); circ(c,w,-110,46,col); circ(c,-26+w,-86,33,col); circ(c,27+w,-84,33,mix(hx(col),(1,1,1),.1))
def win(i,s=0): return random.Random(i*77+s).random()
def block(c,x,w,h,seed,night,k=1,body='#cfdaf2',acc='#8fa3d6'):
    if night<.9: night=0
    if k<=0: return
    H_=h*k; c.save(); c.rectangle(x-w/2-12,-H_-30,w+24,H_+30); c.clip(); c.translate(0,h-H_)
    b=mix(hx(body),hx('#3a4a80'),night*.72); ac=mix(hx(acc),hx('#2a3566'),night*.6)
    box(c,x-w/2,-h,w,h,3,b); box(c,x-w*.12,-h,w*.24,h,0,ac); box(c,x-w/2-6,-h-9,w+12,12,3,ac)
    n=int(h//62); cs=(-.36,0,.36)
    for r in range(n-1):
        for ci,cc in enumerate(cs):
            lit=win(seed*100+r*5+ci)<.62
            col=mix(hx('#ffc94d') if lit else hx('#7f92c8'),hx('#ffd362') if lit else hx('#22305f'),night)
            box(c,x+w*cc-w*.075,-h+26+r*62,w*.15,32,3,col)
    box(c,x-15,-44,30,44,3,mix(hx('#3f63a8'),hx('#1b2346'),night)); c.restore()
# ---------- gökyüzü
SK=[(0,'#04081e','#0a1440','#1d2f74'),(DUR,'#04081e','#0a1440','#1d2f74')]
def sky(t):
    for a,b in zip(SK,SK[1:]):
        if t<=b[0]: k=(t-a[0])/(b[0]-a[0]); return [mix(hx(p),hx(q),k) for p,q in zip(a[1:],b[1:])]
    return [hx(x) for x in SK[-1][1:]]
def nite(t): return 1.0
R=random.Random(5); STARS=[(R.random()*W,R.random()*1000,R.random()*2.2+.8,R.random()*6) for _ in range(120)]
CLD=[(R.random()*1700,760+R.random()*200,.6+R.random()*.7) for _ in range(6)]
def cam(t):
    x=0
    for i in range(1,9): x+=SX*eio(pr(t,T[i]-.5,1.0))
    return x
# ---------- sahneler (yerel: x=0 orta, y=0 zemin)
def s0(c,t,n):
    for i,(x,w,h) in enumerate([(-450,170,440),(-255,170,560),(-55,180,500),(150,180,620),(350,170,480),(520,150,400)]):
        block(c,x,w,h,i,.35*(1-pr(t,0,3)),back(pr(t,-.55+i*.17,.75)))
    for x in(-350,-150,55,255,445): tree(c,x,.8*back(pr(t,.9+abs(x)/900,.5)),t)
    k=back(pr(t,1.35,.6)); y=-570-abs(sin(t*3))*22
    if k>0:
        with at(c,350,y,k):
            c.new_path(); c.arc(0,-60,56,pi*.83,pi*2.17); c.line_to(0,40); c.close_path(); src(c,'#e8392f'); c.fill(); circ(c,0,-60,34,'#ffffff')
            line(c,[(-20,-54),(0,-76),(20,-54)],8,'#f2b23a'); box(c,-13,-57,26,18,2,'#17306b')
def s1(c,t,n):
    for i,(x,w,h) in enumerate([(-430,150,330),(-250,150,400),(330,160,420),(505,140,340)]): block(c,x,w,h,i+20,0)
    tree(c,-340,.9,t); tree(c,230,.9,t); tree(c,415,.8,t)
    # tabela + km sayacı
    k=back(pr(t,st(1,0)-.25,.55))
    if k>0:
        with at(c,0,0,1):
            box(c,-150,-300*k,18,300*k,4,'#8b96ad'); box(c,132,-300*k,18,300*k,4,'#8b96ad')
        with at(c,0,-430,k):
            box(c,-290,-150,580,300,30,'#ffffff'); box(c,-278,-138,556,276,22,'#0b62b8')
            v=42.4*eo(pr(t,st(1,1),1.7)); txt(c,f'{v:.1f}'.replace('.',','),0,45,170,maxw=510); txt(c,'KİLOMETRE YOL',0,108,42,'#ffd45c')
def s2(c,t,n):
    for i,(x,w,h) in enumerate([(-460,140,300),(-300,140,370),(480,150,340)]): block(c,x,w,h,i+30,0)
    tree(c,-385,.9,t); tree(c,385,.9,t)
    # durak
    box(c,150,-215,250,14,6,'#17306b'); box(c,165,-205,220,205,4,'#d8efff',.55); box(c,150,-205,10,205,3,'#17306b'); box(c,390,-205,10,205,3,'#17306b'); box(c,185,-62,170,12,5,'#17306b')
    box(c,430,-290,8,290,3,'#5a6682'); box(c,398,-330,72,62,10,'#0b62b8'); txt(c,'D',434,-286,44)
    b=pr(t,T[2]+1.9,.9)
    if b<1:
        for j,(sh,bg) in enumerate([('#f2873a',None),('#7a5bd6','#2b9c78')]): person(c,225+j*75-150*b*0,0,150,sh,ph=None,bag=bg,wave=t*9 if t<T[2]+1.8 and j==0 else 0)
    for q,(d,l,ts) in enumerate([('1 EYLÜL','2. BÖLGE 6. ETAP',st(2,2)),('21 EYLÜL','ÜNİVERSİTE KAMPÜSÜ',st(2,3))]):
        k=back(pr(t,ts,.5))
        if k>0:
            with at(c,0,-640+q*150,k):
                box(c,-400,-58,800,122,26,'#04102e',.25); box(c,-400,-62,800,120,26,'#ffffff'); box(c,-400,-62,250,120,26,'#e8392f'); box(c,-190,-62,40,120,0,'#e8392f')
                txt(c,d,-275,15,40,maxw=215); txt(c,l,130,16,46,'#17306b',maxw=480)
def bus2(c,t,X):
    a=eo(pr(t,T[2]+.1,1.7)); z=pr(t,T[3]-1.0,1.0)**2; x=-1000+920*a+1300*z
    d=pr(t,T[2]+1.75,.3)*(1-pr(t,T[2]+2.9,.3)); bus(c,X+x,GY+122,1.05,'2İ  İKİZCE TOKİ',x,door=d)
    a=pr(t,T[2]+3.0,3.6)
    if 0<a<1: bus(c,X+950-1900*a,GY+58,.62,'2C',-1900*a,'#1f7fd6')
def isik(c):
    for r_,a_ in((560,.05),(430,.07),(310,.09)): circ(c,0,-300,r_,'#6f8cff',a_)
def s3(c,t,n):
    isik(c)
    tree(c,-480,1,t); tree(c,480,1,t)
    box(c,-400,-330,800,330,8,'#ffe9c7'); box(c,-400,-345,800,26,6,'#d9603b'); box(c,-140,-430,280,430,8,'#fff6e6'); poly(c,[(-165,-430),(0,-515),(165,-430)],'#d9603b')
    for r in range(2):
        for x in(-350,-260,195,285): 
            box(c,x,-285+r*130,65,80,6,'#ffc94d'); box(c,x+30,-285+r*130,5,80,0,'#ffffff')
    box(c,-60,-130,120,130,8,'#8a4b2d'); box(c,-52,-122,48,122,4,'#5a9fd6'); box(c,4,-122,48,122,4,'#5a9fd6')
    box(c,-125,-195,250,46,8,'#17306b'); txt(c,'İKİZCE OKULLARI',0,-163,26,maxw=230)
    # zil
    s=sin(t*26)*.45*cl(1-pr(t,T[3]+2.6,.6)) if t>T[3]+.4 else 0
    circ(c,0,-355,52,'#17306b')
    with at(c,0,-392,1,s):
        c.new_path(); c.move_to(-30,60); c.curve_to(-24,40,-26,10,0,8); c.curve_to(26,10,24,40,30,60); c.close_path(); src(c,'#ffc93c'); c.fill(); circ(c,0,64,8,'#e39a1c')
    if abs(s)>.02:
        for q in(1,-1):
            for e in range(2): c.new_path(); c.arc(0,-355,70+e*20,-.4+(pi if q<0 else 0),.4+(pi if q<0 else 0)); c.set_line_width(6); src(c,'#ffc93c',.8-.3*e); c.stroke()
    # bayrak
    box(c,-446,-520,8,520,3,'#c9d2e3')
    c.new_path(); c.move_to(-438,-515)
    for i in range(13): c.line_to(-438+i*11,-515+sin(t*5-i*.5)*i*.45)
    for i in range(12,-1,-1): c.line_to(-438+i*11,-427+sin(t*5-i*.5)*i*.45)
    c.close_path(); src(c,'#e30a17'); c.fill()
    o=sin(t*5-2.5)*2.2; circ(c,-390,-471+o,22,'#ffffff'); circ(c,-384.5,-471+o,17.6,'#e30a17')
    c.new_path()
    for i in range(10): 
        r=11 if i%2==0 else 4.2; a=pi+i*pi/5; c.line_to(-357+r*cos(a),-471+o+r*sin(a))
    c.close_path(); src(c,'#ffffff'); c.fill()
    cols=[('#f2873a','#2f7de0'),('#7a5bd6','#ffc93c'),('#19a08a','#e8392f'),('#e64f7e','#3bb36b')]
    for j,(a,b) in enumerate(cols):
        q=pr(t,T[3]+.5+j*.35,3.6); d=-1 if j%2 else 1; x=(-620+560*q)*d
        if q<1: person(c,x,10,125+j*7,a,ph=t*11+j,bag=b,flip=d)
def chips(c,t):
    for i,(s,ts) in enumerate([('ANAOKULU',st(3,1)),('İLKOKUL',st(3,1)+.65),('ORTAOKUL',st(3,2)),('LİSE',st(3,2)+.7)]):
        k=back(pr(t,ts,.45))
        if k>0:
            with at(c,W/2+(-215 if i%2==0 else 215),735+(i//2)*105,k):
                box(c,-200,-36,400,84,24,'#04102e',.25); box(c,-200,-42,400,84,24,'#ffffff'); check(c,-152,0,25); txt(c,s,30,15,40,'#17306b',maxw=280)
def s4(c,t,n):
    isik(c)
    for x in(-490,490): tree(c,x,1,t)
    box(c,-380,-400,760,400,10,'#f7fbff'); box(c,-400,-418,800,30,8,'#19a08a'); box(c,-380,-60,760,60,0,'#d6e6f2')
    for r in range(2):
        for x in(-340,-235,155,260): box(c,x,-300+r*125,80,82,8,'#ffc94d'); box(c,x+36,-300+r*125,6,82,0,'#ffffff')
    d=26*pr(t,T[4]+.9,.5); box(c,-100,-215,200,215,6,'#0f6e62'); box(c,-92-d,-207,90-d*.4,207,4,'#bdeafc',.9); box(c,2+d*1.4,-207,90-d*.4,207,4,'#bdeafc',.9)
    box(c,-300,-372,600,62,12,'#0f6e62'); txt(c,'AİLE SAĞLIĞI MERKEZİ',0,-329,40,maxw=560)
    b=1+.13*max(0,sin((t-T[4])*2*pi*1.15))**6
    with at(c,0,-540,b*back(pr(t,T[4]+.35,.6))):
        circ(c,0,0,104,'#ffffff'); c.new_path(); c.move_to(0,62); c.curve_to(-92,2,-66,-66,-24,-60); c.curve_to(-8,-58,0,-44,0,-34); c.curve_to(0,-44,8,-58,24,-60); c.curve_to(66,-66,92,2,0,62); c.close_path(); src(c,'#e8415a'); c.fill()
        e=[(-60,0),(-28,0),(-16,-24),(2,26),(14,-8),(22,0),(60,0)]; q=((t-T[4])*1.15)%1*7; m=int(q); pts=e[:m+1]
        if m<6: a,z=e[m],e[m+1]; pts=pts+[(a[0]+(z[0]-a[0])*(q-m),a[1]+(z[1]-a[1])*(q-m))]
        if len(pts)>1: line(c,pts,8,'#ffffff')
    q=eo(pr(t,T[4]+1.2,2.2)); mv=q<.98
    person(c,-560+390*q,12,165,'#b85c9e',scarf='#f0a33c',ph=t*9 if mv else None); person(c,-640+390*q,12,105,'#2f7de0',ph=t*12 if mv else None)
    person(c,175,12,175,'#7fd3c4',coat='#ffffff',wave=t*8 if t>T[4]+1 else 0,flip=-1)
def s5(c,t,n):
    isik(c)
    block(c,-440,160,470,51,0); block(c,440,160,520,52,0); tree(c,-335,.95,t); tree(c,335,.95,t)
    box(c,-285,-400,570,400,8,'#fdf3e3'); box(c,-300,-416,600,26,6,'#b93a34')
    bl=.55+.45*(sin(t*5)>-.2)
    box(c,-270,-375,540,84,12,'#c71f2d'); txt(c,'ECZANE',30,-309,62)
    box(c,-255,-364,62,62,8,'#ffffff'); txt(c,'E',-224,-313,52,'#c71f2d')
    for i in range(7): poly(c,[(-285+i*81.4,-280),(-285+(i+1)*81.4,-280),(-285+(i+1)*81.4,-236),(-285+i*81.4,-236)],'#ffffff' if i%2 else '#c71f2d'); circ(c,-285+(i+.5)*81.4,-236,40.7*.98 if 0 else 24,'#ffffff' if i%2 else '#c71f2d')
    box(c,-255,-205,310,165,8,'#bfe6ff')
    for r in range(2):
        box(c,-240,-135+r*70,280,7,2,'#8a5a3a')
        for j in range(9): 
            k=eo(pr(t,T[5]+.45+j*.06+r*.2,.35)); hh=(26+win(j+r*20)*22)*k; box(c,-234+j*31,-135+r*70-hh,22,hh,4,['#e8415a','#2f9fd6','#3bb36b','#f2b23a','#7a5bd6'][(j+r)%5])
    box(c,85,-205,165,205,6,'#7c2622'); o=62*eo(pr(t,T[5]+.8,.6)); box(c,93+o,-197,149-o,197,3,'#d7f1ff',.9)
    # yanan E
    with at(c,300,-520,back(pr(t,T[5]+.3,.6))):
        for q in range(4): circ(c,0,0,95+q*26*bl,'#ff2b3a',.13*bl)
        box(c,-76,-76,152,152,22,'#ffffff'); box(c,-66,-66,132,132,16,'#e3132a' if bl>.8 else '#8f1020'); txt(c,'E',0,41,116)
        box(c,-6,76,12,45,0,'#8b96ad')
    person(c,165,8,160,'#5a8fd0',coat='#ffffff',wave=t*8)
    q=eo(pr(t,T[5]+1.,1.8)); person(c,-520+430*q,14,165,'#e28a2e',ph=t*9 if q<.98 else None)
def s6(c,t,n):
    for r_,a_ in((560,.05),(430,.07),(310,.09)): circ(c,0,-330,r_,'#8fa8ff',a_)
    for x in(-500,500): tree(c,x,1,t,'#2a6f58')
    b=hx('#dfe6f7'); dk=hx('#5573c4'); lit='#ffcf66'
    for x in(-405,405):
        box(c,x-24,-600,48,600,4,b); box(c,x-38,-430,76,18,5,dk); box(c,x-32,-412,64,40,2,b); poly(c,[(x-30,-600),(x+30,-600),(x,-720)],dk); line(c,[(x,-720),(x,-748)],4,'#f2b23a'); 
        for yy in(-540,-330,-220): box(c,x-7,yy,14,34,7,lit)
        for q in range(5): circ(c,x-30+q*15,-433,3.5,lit)
    box(c,-330,-250,660,250,6,b); box(c,-345,-264,690,20,5,dk)
    for x in(-190,190): c.new_path(); c.arc(x,-262,86,pi,2*pi); c.close_path(); src(c,mix(dk,(1,1,1),.07)); c.fill()
    box(c,-165,-330,330,70,8,b); c.new_path(); c.arc(0,-325,165,pi,2*pi); c.close_path(); src(c,dk); c.fill()
    c.new_path(); c.arc(-20,-345,120,pi*1.08,pi*1.45); c.set_line_width(10); src(c,'#ffffff',.22); c.stroke()
    line(c,[(0,-490),(0,-530)],5,'#f2b23a'); circ(c,3,-548,15,'#f2b23a'); 
    circ(c,10,-550,12,mix(*[sky(t)[i] for i in(1,2)],.35))
    for i in range(6): box(c,-140+i*50,-318,26,44,13,lit)
    for x in(-265,-175,175,265): box(c,x-24,-190,48,110,24,lit)
    box(c,-80,-190,160,190,80,'#8a5436'); box(c,-62,-168,124,168,62,'#ffdf94')
    for i,(x0,sh) in enumerate([(-620,'#3f5f9f'),(-740,'#5a7a4a'),(640,'#7a4a5a')]):
        q=eo(pr(t,T[6]+.2+i*.2,3)); d=1 if x0<0 else -1; person(c,x0+(-x0-70*d)*q*.92,14,155,sh,ph=t*7+i if q<.97 else None,flip=d)
def birds(c,t):
    for i in range(7):
        x=-80+(t-T[6])*210+i*58+(i%3)*20; y=640+(i%3)*42+sin(t+i)*14; f=sin(t*11+i)*13; line(c,[(x-20,y-f),(x,y),(x+20,y-f)],5,'#c9d6ff',.7)
def dash(c,on,col='#8fd3ff'): c.set_dash([16,10] if on else []); c.set_line_width(5); src(c,col); c.set_line_cap(C.LINE_CAP_BUTT)
def s7(c,t,n):
    c.new_path()
    for i in range(-14,15): c.move_to(i*60,0); c.line_to(i*60,-700)
    for i in range(12): c.move_to(-840,-i*60); c.line_to(840,-i*60)
    c.set_line_width(1.5); src(c,'#6fb6ff',.13); c.stroke()
    def reveal(x,k): c.save(); c.rectangle(x-175,-430*k,350,440*k); c.clip()
    for i,(x,l1,l2) in enumerate([(-350,'SEMT','PAZARI'),(0,'GENÇLİK','MERKEZİ'),(350,'','MARKET')]):
        ts=[st(7,1)-.1,st(7,1)+.75,st(7,1)+1.75][i]; k=eo(pr(t,ts,.9))
        if k<=0: continue
        reveal(x,k); c.translate(x,0); col=['#7ee0a8','#8fd3ff','#ffc46b'][i]
        if i==0:
            for q in(-1,0,1): poly(c,[(q*100-48,-150),(q*100,-205),(q*100+48,-150)],col,.22)
            dash(c,1,col); c.new_path()
            for q in(-1,0,1): c.move_to(q*100-48,-150); c.line_to(q*100,-205); c.line_to(q*100+48,-150); c.close_path(); c.rectangle(q*100-42,-70,84,70); c.move_to(q*100-42,-150); c.line_to(q*100-42,-70); c.move_to(q*100+42,-150); c.line_to(q*100+42,-70)
            c.stroke(); c.set_dash([])
            for q in(-1,0,1):
                for e in range(3): circ(c,q*100-24+e*24,-82-abs(sin(t*3+e+q))*5,11,['#ff8a5c','#ffd45c','#7ee0a8'][(e+q)%3])
        elif i==1:
            box(c,-140,-230,280,230,8,col,.14); dash(c,1,col); rr(c,-140,-230,280,230,8); c.stroke(); c.new_path(); c.rectangle(-30,-90,60,90); 
            for q in(-110,-20,70): c.rectangle(q,-195,45,50)
            c.stroke(); c.set_dash([]); c.translate(-85,0); y=-26-abs(sin(t*4))*48; circ(c,0,y,24,'#ff9f43'); c.new_path(); c.arc(0,y,24,0,2*pi); c.move_to(-24,y); c.line_to(24,y); c.move_to(0,y-24); c.line_to(0,y+24); c.set_line_width(3); src(c,'#7a3d10'); c.stroke(); c.translate(85,0)
        else:
            box(c,-140,-190,280,190,8,col,.14); dash(c,1,col); rr(c,-140,-190,280,190,8); c.stroke(); c.new_path(); c.rectangle(-110,-130,120,90); c.rectangle(40,-130,70,130); c.stroke(); c.set_dash([])
            w=sin(t*2)*18
            line(c,[(-62+w,-262),(-44+w,-262),(-28+w,-216),(34+w,-216),(46+w,-250),(-40+w,-250)],7,col); circ(c,-20+w,-203,8,col); circ(c,26+w,-203,8,col)
        c.restore()
        a=pr(t,ts+.25,.3); y=-335
        if l1: txt(c,l1,x,y-46,44,a=a,sh=1,maxw=310)
        txt(c,l2,x,y,44,a=a,sh=1,maxw=310)
    # vinç
    k=eo(pr(t,T[7]+.2,.8)); x=505; c.save(); c.translate(x,0)
    line(c,[(0,0),(0,-560*k)],14,'#f2b23a'); 
    if k>.95: 
        line(c,[(60,-560),(-230,-560)],12,'#f2b23a'); line(c,[(0,-620),(-230,-560)],4,'#f2b23a'); line(c,[(0,-620),(60,-560)],4,'#f2b23a'); line(c,[(0,-560),(0,-620)],10,'#f2b23a'); hy=-500+sin(t*1.5)*20; line(c,[(-170,-560),(-170,hy)],4,'#dfe8ff'); box(c,-200,hy,60,34,4,'#ff9f43')
    c.restore()
def s8(c,t,n):
    for i,(x,w,h) in enumerate([(-470,150,350),(-300,165,450),(-110,165,390),(80,170,480),(275,165,400),(455,160,460)]): block(c,x,w,h,i+80,1)
    for x in(-385,-205,-15,178,365): tree(c,x,.75,t,'#1d5a50')
def ikon(c,i):
    if i==0: 
        box(c,-34,-28,68,50,10,'#e8392f'); [box(c,-27+j*19,-20,15,18,3,'#dff2ff') for j in range(3)]; circ(c,-18,23,9,'#17306b'); circ(c,18,23,9,'#17306b')
    if i==1: poly(c,[(-44,-8),(0,-28),(44,-8),(0,12)],'#17306b'); box(c,-24,2,48,24,8,'#17306b'); line(c,[(36,-6),(36,20)],5,'#f2b23a')
    if i==2: c.new_path(); c.move_to(0,32); c.curve_to(-52,-2,-34,-36,-12,-32); c.curve_to(-4,-30,0,-22,0,-18); c.curve_to(0,-22,4,-30,12,-32); c.curve_to(34,-36,52,-2,0,32); src(c,'#e8415a'); c.fill()
    if i==3: box(c,-32,-32,64,64,10,'#e3132a'); txt(c,'E',0,20,56)
    if i==4: 
        c.new_path(); c.arc(-6,4,27,pi,2*pi); c.close_path(); src(c,'#2d8a78'); c.fill(); box(c,-33,4,54,24,3,'#2d8a78'); box(c,27,-26,10,54,3,'#2d8a78'); poly(c,[(24,-26),(40,-26),(32,-42)],'#2d8a78')
def son(c,t):
    for i in range(5):
        t0=T[8]+.45+i*.22; k=back(pr(t,t0,.5)); a=-pi/2+(i-2)*.52; x=W/2+cos(a)*430; y=1080+sin(a)*330+sin(t*2+i)*6
        if k>0:
            with at(c,x,y,k): circ(c,0,8,72,'#000000',.25); circ(c,0,0,72,'#ffffff'); ikon(c,i)
            check(c,x+50,y-50,25,back(pr(t,t0+.3,.4)))
    k=back(pr(t,st(8,2)-.1,.5))
    if k>0:
        b=1+.03*sin(t*7)
        with at(c,W/2,985,k*b):
            box(c,-235,-75,470,150,44,'#ffc93c'); poly(c,[(-90,70),(-20,70),(-95,125)],'#ffc93c'); txt(c,'YORUMLARA',0,-8,56,'#17306b'); txt(c,'YAZIN',0,50,56,'#17306b')
SC=[s0,s1,s2,s3,s4,s5,s6,s7,s8]
TT=[(None,None,None,0,None),('YOLLAR','İMAR VE BAĞLANTI YOLLARI','TAMAMLANDI',1,'Kaynak: Ulaştırma Bakanı Uraloğlu, Şubat 2026'),('ULAŞIM','2İ VE 2C HATLARI','HİZMETTE',1,'Kaynak: MOTAŞ, Eylül 2026'),
 ('EĞİTİM','OKULLAR AÇIK','HİZMETTE',0,'Kaynak: MEB, Malatya İl Millî Eğitim Müdürlüğü'),('SAĞLIK','AİLE SAĞLIĞI MERKEZİ','HİZMETE SUNULDU',2,'Kaynak: İl Sağlık Müdürü açıklaması, Kasım 2026'),
 ('ECZANE','BÖLGEDE ECZANE VAR','HİZMETTE',1,'Kaynak: Malatya Eczacı Odası, Ocak 2026'),('İBADET','İKİZCE TOKİ CAMİİ','İBADETE AÇIK',0,'Kaynak: İLKHA, Aralık 2025'),('SIRADA NE VAR?','PLANLANAN HİZMETLER','ÇALIŞMALAR SÜRÜYOR',2,'Kaynak: Yeşilyurt Belediye Başkanı Geçit, Aralık 2026'),(None,None,None,0,None)]
LOGO=C.ImageSurface.create_from_png('/home/claude/repo/tools/logo.png'); LK=170/LOGO.get_width()
def badge_t(i): return st(i,TT[i][3])+(.55 if i==6 else .15 if i!=1 else 1.75)
def baslik(c,t,i,a):
    if i==0:
        for q,(s,z,col) in enumerate([("İKİZCE'DE",108,'#ffffff'),('HANGİ HİZMETLER',98,'#ffcf4a'),('BAŞLADI?',128,'#ffffff')]): txt(c,s,W/2,385+q*122,z,col,a=a,sh=1,maxw=960)
        if a>.5:
            with at(c,W/2,725,1+.04*sin(t*8)):
                box(c,-190,-44,380,96,48,'#04102e',.3); box(c,-190,-50,380,96,48,'#e8392f'); txt(c,'DUYURU',52,17,48)
                poly(c,[(-150,-12),(-128,-12),(-100,-32),(-100,28),(-128,8),(-150,8)],'#ffffff')
                for e in range(2): c.new_path(); c.arc(-98,-2,16+e*13,-.8,.8); c.set_line_width(5); src(c,'#ffffff',.5+.5*sin(t*8-e*1.5)); c.stroke()
    elif i==8:
        txt(c,'SİZİN ETABINIZDA',W/2,370,76,'#ffcf4a',a=a,sh=1,maxw=960); txt(c,'HANGİ HİZMET',W/2,470,98,a=a,sh=1,maxw=960); txt(c,'BAŞLADI?',W/2,575,112,a=a,sh=1)
    else:
        e,b,p,_,k=TT[i]; q=eo(pr(t,T[i]+.1,.5)); dx=(1-q)*160
        txt(c,e,W/2+dx,370,64,'#ffcf4a',a=a*q,sh=1); txt(c,b,W/2-dx,462,88,a=a*q,sh=1,maxw=980)
        if a>.5: pill(c,p,W/2,545,42,back(pr(t,badge_t(i),.45)),'#e98a17' if i==7 else '#1fb765',ic=i!=7)
        txt(c,k,W/2,628,28,f='MXSemi',a=.92*a*q,sh=.8,maxw=980)
def frame(c,t):
    n=nite(t); a,b,d=sky(t); g=C.LinearGradient(0,0,0,GY); g.add_color_stop_rgb(0,*a); g.add_color_stop_rgb(.55,*b); g.add_color_stop_rgb(1,*d); c.set_source(g); c.paint()
    X=cam(t)
    s=cl((n-.5)*2)+cl(.4-t/4)*.6
    if s>0:
        for x,y,r,p in STARS: circ(c,x,y,r,'#ffffff',s*(.55+.45*sin(t*2+p)))
    # güneş / ay
    q=cl(t/T[7]); sx=170+q*760; sy=1330-sin(q*pi*.98)*620+ (300*pr(t,T[6]-.5,3)); 
    if False:
        for r,al in((250,.07),(170,.12),(110,.2)): circ(c,sx,sy,r,'#fff0b8',al)
        circ(c,sx,sy,70,mix(hx('#fff3c0'),hx('#ff9a4a'),pr(t,T[6]-1,2)))
    if True: my=900-160*eo(pr(t,T[7]+.2,3)); my=820; al=0; circ(c,920,my-60,95,'#fff6d8',.12*al); circ(c,920,my-60,58,'#fff6d8',al); circ(c,902,my-75,11,'#e2d6b0',al*.7); circ(c,938,my-48,8,'#e2d6b0',al*.7)
    if n<.9:
        for x,y,s_ in CLD:
            xx=(x-X*.12+t*14)%1700-300; al=.75*(1-n)*.8
            c.new_path()
            for dx,dy,r in((-60,0,38),(0,-20,54),(62,0,40),(0,8,44)): c.new_sub_path(); c.arc(xx+dx*s_,y+dy*s_,r*s_,0,2*pi)
            src(c,mix((1,1,1),d,.25),al); c.fill()
    # karlı dağlar
    for f,yb,am,col,sn in((.08,1150,190,'#6f83b8',1),(.18,1270,110,'#4f7f7a',0)):
        cc=mix(mix(hx(col),d,.35),hx('#141f4d'),n*.8); ox=X*f
        pts=[(x,yb-am*(.5+.5*sin((x+ox)*.0061+f*9))*(.7+.3*sin((x+ox)*.017))) for x in range(-20,1121,20)]
        poly(c,pts+[(1120,GY),(-20,GY)],cc)
        if sn:
            c.new_path(); [c.line_to(*p_) for p_ in pts]
            for i,(px,py) in list(enumerate(pts))[::-1]: c.line_to(px,py+max(0,(yb-60-py))*.38+(8 if i%2 else -6)*(py<yb-70))
            c.close_path(); src(c,mix((1,1,1),hx('#7f90cc'),n*.7),.85); c.fill()
    # uzak TOKİ blokları
    ox=X*.42; i0=int(ox//150)-1
    for i in range(i0,i0+10):
        h=150+win(i,3)*150; x=i*150-ox; cc=mix(mix(hx('#dfe3ee'),d,.35),hx('#1a285c'),n*.85); box(c,x,GY-h-40,112,h+60,2,cc)
        for r in range(int(h//38)):
            for q_ in range(3): box(c,x+16+q_*32,GY-h-22+r*38,15,18,1,mix(hx('#9fb6d6'),hx('#ffd362') if win(i*31+r*3+q_)<.5 else hx('#24356c'),n),.9)
    # zemin
    box(c,0,GY-14,W,40,0,mix(hx('#7fbf74'),hx('#20406a'),n*.85)); box(c,0,GY+18,W,22,0,mix(hx('#cfd5de'),hx('#48578a'),n*.8))
    for i,f in enumerate(SC):
        x=W/2+i*SX-X
        if abs(x)<1180: c.save(); c.translate(x,GY); c.rectangle(-SX/2,-900,SX,960); c.clip(); f(c,t,n); c.restore()
    # yol
    rx=W if t>T[1]+3 else W*1.15*eio(pr(t,T[1]+.5,2.6)) if t>T[1] else 0
    soil=mix(hx('#b98d5f'),hx('#4a3c55'),n*.8); asp=mix(hx('#474f63'),hx('#1b2242'),n*.7)
    box(c,0,GY+40,W,125,0,soil if t<T[1]+3 else asp)
    if t<T[1]+3:
        for i in range(30): circ(c,(i*97-X)%1160-40,GY+60+(i*37)%90,5+i%4,mix(soil,(0,0,0),.15))
        box(c,0,GY+40,rx,125,0,asp)
    lim=rx if t<T[1]+3 else W+99
    for i in range(int(X//130)-1,int(X//130)+10):
        x=i*130-X
        if x+70<lim: box(c,x,GY+98,70,9,4,'#ffd45c' if n<.5 else '#e8c65a')
    if T[1]+.45<t<T[1]+3.1: # silindir
        with at(c,rx+20,GY+150,1.05):
            box(c,-150,-95,130,62,10,'#f2b23a'); box(c,-140,-170,90,80,8,'#f2b23a'); box(c,-130,-160,70,48,6,'#bfe6ff'); circ(c,-95,-134,12,'#24335f'); line(c,[(-25,-60),(20,-42)],12,'#8a5a10'); circ(c,30,-42,44,'#5c667f'); circ(c,30,-42,12,'#c9d2e3'); a_=rx/44; line(c,[(30+cos(a_)*34,-42+sin(a_)*34),(30-cos(a_)*34,-42-sin(a_)*34)],5,'#c9d2e3'); circ(c,-115,-30,30,'#161a2b'); circ(c,-115,-30,12,'#c9d2e3')
    if t<T[3]+.6 and t>T[2]-.1: bus2(c,t,W/2+2*SX-X)
    for i in range(4,9): # sahneler arası otobüs
        q=pr(t,T[i]-1.0,2.0)
        if 0<q<1: wx=(i-1)*SX-1000+(SX+2000)*q; bus(c,W/2+wx-X,GY+128,1.0,'2İ  İKİZCE TOKİ' if i%2 else '2C  İKİZCE',wx,'#e8392f' if i%2 else '#1f7fd6',n)
    # alt şerit
    g=C.LinearGradient(0,GY+165,0,H); u=mix(hx('#17306b'),hx('#060c26'),.25+n*.75); g.add_color_stop_rgb(0,*u); g.add_color_stop_rgb(1,*mix(u,(0,0,.02),.6)); c.set_source(g); c.rectangle(0,GY+165,W,H); c.fill(); box(c,0,GY+162,W,10,0,mix(hx('#cfd5de'),hx('#48578a'),n*.8))
    if T[6]-.2<t<T[7]-.4: birds(c,t)
    # üst karartma + logo
    g=C.LinearGradient(0,0,0,700); g.add_color_stop_rgba(0,.01,.05,.2,.5); g.add_color_stop_rgba(.75,.01,.05,.2,.28); g.add_color_stop_rgba(1,.01,.05,.2,0); c.set_source(g); c.rectangle(0,0,W,700); c.fill()
    with at(c,W/2-85,128,LK): c.set_source_surface(LOGO,0,0); c.get_source().set_filter(C.FILTER_BEST); c.paint()
    for i in range(9):
        a=(1 if i==0 else pr(t,T[i]-.05,.25))*(1 if i==8 else 1-pr(t,T[i+1]-.35,.25))
        if a>0: baslik(c,t,i,a)
        if a>0 and i==3: chips(c,t) if a>.6 else None
        if a>0 and i==8: son(c,t)
    # ilerleme noktaları
    for i in range(1,7): 
        on=t>T[i]; box(c,W/2-150+(i-1)*52,1790,40,8,4,'#ffcf4a' if on else '#ffffff',1 if on else .25)
    for a,b_,s in SUB:
        if a<=t<b_:
            z=46; w=tw(c,s,z,'MXSemi')
            if w>880: 
                ws=s.split(); m=min(range(1,len(ws)),key=lambda j:abs(len(' '.join(ws[:j]))-len(' '.join(ws[j:])))); L=[' '.join(ws[:m]),' '.join(ws[m:])]
            else: L=[s]
            w=max(tw(c,l,z,'MXSemi') for l in L); h=len(L)*60+30; box(c,W/2-w/2-32,1690-h/2,w+64,h,18,'#02061a',.86)
            for j,l in enumerate(L): txt(c,l,W/2,1690-h/2+61+j*60,z,f='MXSemi')
def render(t):
    s=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(s); frame(c,t); return s
if __name__=='__main__':
    if sys.argv[1]=='s':
        from PIL import Image
        ts=[float(x) for x in sys.argv[2:]]; im=Image.new('RGB',(480*min(5,len(ts)),853*((len(ts)+4)//5)))
        for i,t in enumerate(ts): 
            s=render(t); im.paste(Image.frombuffer('RGB',(W,H),bytes(s.get_data()),'raw','BGRX',s.get_stride(),1).resize((480,853)),(480*(i%5),853*(i//5)))
        im.save('k.jpg',quality=88)
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','1','t_'+o],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(render(f/FPS).get_data())
        p.stdin.close(); assert p.wait()==0; import os; os.replace('t_'+o,o)
