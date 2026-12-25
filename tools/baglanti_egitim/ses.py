s=open('/home/claude/ikizce-videolar/tools/hizmetler/ses.py').read()
s=s.replace("from r import T,DUR,P,st,badge_t","P=json.load(open('plan.json'));DUR=P[-1]['end']").replace('B=60/108','B=60/100')
a=s.index('for i,f in enumerate((523.3');b=s.index('for s in P:')
fx='''
for x in (5.1,9.75,13.35,19.35,22.35,29.6,33.65): add(fx,x-.05,whoosh(.55),.4)
for x in (7.6,9.05,13.05,19.0,22.0,24.4,25.6,29.2,33.3): add(fx,x,pop(680),.5)
rk=np.random.default_rng(5)
for j in range(19):
    t=tt(.03); add(fx,25.9+j*1.5/19,rk.standard_normal(len(t))*np.exp(-t*220),.12)
add(fx,14.7,ding(1318),.2); t=tt(.35); add(fx,17.1,np.sin(2*np.pi*(190-90*t)*t)*np.exp(-t*7),.5)
for i,f in enumerate((1046,1318,1568)): add(fx,30.2+i*.09,ding(f),.2)
'''
exec(s[:a]+fx+s[b:])
