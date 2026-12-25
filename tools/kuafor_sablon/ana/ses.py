s=open('/home/claude/ikizce-videolar/tools/hizmetler/ses.py').read()
s=s.replace("from r import T,DUR,P,st,badge_t","P=json.load(open('plan.json'));DUR=P[-1]['end']").replace('B=60/108','B=60/104')
a=s.index('for i,f in enumerate((523.3');b=s.index('for s in P:')
fx='''
for x in (1.6,3.1): add(fx,x,pop(520),.4)
for j in range(7):
    t=tt(.04); add(fx,2.3+j*.5,np.sin(2*np.pi*1500*t)*np.exp(-t*160),.16)
for q in P[1:]: add(fx,q['start']-.05,whoosh(.55),.4)
add(fx,6.25,ding(1046),.2); add(fx,6.35,ding(1568),.16)
for q in P[2:6]: add(fx,q['start']+.25,pop(760),.4)
for x in (16.6,19.3,19.85,20.55,21.3,23.15,29.6): add(fx,x,pop(680),.5)
add(fx,27.2,ding(1318),.22)
for i,f in enumerate((1046,1318,1568)): add(fx,29.65+i*.09,ding(f),.2); add(fx,41.45+i*.09,ding(f),.2)
add(fx,32.95,ding(1175),.16)
for x in (36.1,38.55,40.15): add(fx,x,whoosh(.4),.4); add(fx,x+.25,pop(600),.35)
'''
exec(s[:a]+fx+s[b:])
