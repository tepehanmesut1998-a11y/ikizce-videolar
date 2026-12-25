s=open('/home/claude/ikizce-videolar/tools/hizmetler/ses.py').read()
s=s.replace("from r import T,DUR,P,st,badge_t","P=json.load(open('plan.json'));DUR=P[-1]['end']").replace('B=60/108','B=60/104')
a=s.index('for i,f in enumerate((523.3');b=s.index('for s in P:')
fx='''
for i,f in enumerate((784,988,1318)): add(fx,.05+i*.1,ding(f),.18)
'''
exec(s[:a]+fx+s[b:])
