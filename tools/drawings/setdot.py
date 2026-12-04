import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import re, json, sys
P=os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
s=open(P,encoding='utf-8').read()
def block(sid):
    if sid=='capricorn': a=s.index('const SPOTS'); return a, s.index('const RUDDER')
    a=s.index("{ id: '%s'"%sid); b=s.find("{ id: '",a+5); return a, (b if b>0 else s.index('const FACES'))
SPOT=r"\[\s*%d,\s*(\d+),\s*(-?\d+),\s*(-?\d+),\s*(\d+),\s*(\d+),\s*([A-Z]+|'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")(?:,\s*(\[[^\]]*\]|'edge'))?\]"
def setdot(sid,n,dot):
    global s
    a,b=block(sid); seg=s[a:b]
    m=list(re.finditer(SPOT%n,seg))
    m=[x for x in m if not seg[max(0,x.start()-12):x.start()].count('views')]
    assert len(m)>=1,(sid,n)
    x=m[0]
    new=f"[{n},{x.group(1)},{x.group(2)},{x.group(3)},{x.group(4)},{x.group(5)},{x.group(6)},{json.dumps(dot)}]"
    seg=seg[:x.start()]+new+seg[x.end():]
    s=s[:a]+seg+s[b:]
for sid,n,dot in json.loads(sys.argv[1]): setdot(sid,n,dot)
open(P,'w',encoding='utf-8').write(s); print('ok')
