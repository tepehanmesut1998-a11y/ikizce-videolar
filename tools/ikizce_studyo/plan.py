import json,math
B=60/140
P=json.load(open('/home/claude/tts/plan.json'))
ST=[0.0]; V=[]; t=0.35
V.append((t,t+P[0][0]['dur'],P[0][0]['sub'],P[0][0]['file'],0,0)); t=5*B
for si,sc in enumerate(P[1:],1):
    t=math.ceil(t/B-1e-6)*B; ST.append(t); t+=0.3
    for li,it in enumerate(sc):
        V.append((t,t+it['dur'],it['sub'],it['file'],si,li)); t+=it['dur']+0.22
    t+=0.12
DUR=round((t+0.35)*30)/30
def vs(s,l): return [v[0] for v in V if v[4]==s and v[5]==l][0]
