import re
s=open('/home/claude/ikizce-videolar/tools/hizmetler/ses.py').read()
s=s.replace("from r import T,DUR,P,st,badge_t","P=json.load(open('plan.json'));DUR=P[-1]['end']")
a=s.index('for i,f in enumerate((523.3');b=s.index('for s in P:')
fx='''
for j in range(4): add(fx,.15+j*.5,pop(430+j*60),.4)
add(fx,3.05,whoosh(1.),.8); add(fx,3.95,ding(1046),.2); add(fx,4.05,ding(1568),.16)
for x in (7.95,11.5,15.45,16.45,17.15,19.35,P[6]['start']): add(fx,x,whoosh(.6),.4)
for x in (7.7,9.6,12.1,14.1,20.1,22.65): add(fx,x,pop(700),.5)
rk=np.random.default_rng(5)
def key(): t=tt(.03); return rk.standard_normal(len(t))*np.exp(-t*220)
for x,n,d in ((12.2,6,.8),(20.5,16,.8),(21.45,14,.8)):
    for j in range(n): add(fx,x+j*d/n,key(),.12)
for x in (14.3,14.72):
    t=tt(.28); add(fx,x,(np.sin(2*np.pi*440*t)+np.sin(2*np.pi*480*t))*np.minimum(1,t/.02)*np.minimum(1,(.28-t)/.03),.14)
add(fx,22.8,pop(520),.5); add(fx,23.35,whoosh(.7),.9); add(fx,23.75,ding(1318),.18); U=[x[0] for x in P[6]['subs']]
for x in (U[1]+1.,U[2]+1.75,U[3]+1.): add(fx,x,pop(700),.6); add(fx,x+.25,whoosh(.55),.45)
add(fx,U[2]+.5,ding(1318),.2); add(fx,U[3]+1.5,ding(1046),.22); add(fx,U[3]+1.6,ding(1568),.18)
'''
exec(s[:a]+fx+s[b:])
