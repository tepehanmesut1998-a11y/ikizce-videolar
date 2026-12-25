s=open('/home/claude/ikizce-videolar/tools/hizmetler/ses.py').read()
s=s.replace("from r import T,DUR,P,st,badge_t","P=json.load(open('plan.json'));DUR=P[-1]['end']").replace('B=60/108','B=60/104')
a=s.index('for i,f in enumerate((523.3');b=s.index('for s in P:')
fx='''
for q in P[1:]: add(fx,q['start']-.05,whoosh(.55),.4)
for x in (2.35,4.1,5.0): add(fx,x,whoosh(.4),.4); add(fx,x+.25,pop(600),.35)
for x in (7.9,9.2,13.45,15.6,17.75,19.25,20.1,22.4,25.3,26.55,26.9,27.25,27.65): add(fx,x,pop(680),.45)
rk=np.random.default_rng(5)
for j in range(14): t=tt(.03); add(fx,20.3+j/14,rk.standard_normal(len(t))*np.exp(-t*220),.12)
for i,f in enumerate((1046,1318,1568)): add(fx,23.0+i*.09,ding(f),.2); add(fx,36.1+i*.09,ding(f),.2)
add(fx,28.45,ding(1318),.22); add(fx,30.55,pop(560),.45); add(fx,32.6,pop(500),.45); add(fx,34.2,pop(520),.4); add(fx,35.8,pop(760),.4)
'''
exec(s[:a]+fx+s[b:])
