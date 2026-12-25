s=open('/home/claude/ikizce-videolar/tools/hizmetler/ses.py').read()
s=s.replace("from r import T,DUR,P,st,badge_t","P=json.load(open('plan.json'));DUR=P[-1]['end']").replace('B=60/108','B=60/104')
a=s.index('for i,f in enumerate((523.3');b=s.index('for s in P:')
fx='''
for q in P[1:]: add(fx,q['start']-.05,whoosh(.55),.4)
add(fx,.55,pop(500),.4); add(fx,1.5,whoosh(.5),.4); add(fx,2.12,pop(760),.5)
for x in (6.15,7.25,10.55,12.3,13.35,16.35,17.9,18.95,22.45): add(fx,x,pop(680),.45)
for x in (13.55,19.12,22.75):
    for i,f in enumerate((1046,1318,1568)): add(fx,x+i*.08,ding(f),.17)
'''
exec(s[:a]+fx+s[b:])
