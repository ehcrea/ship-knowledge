import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import re, json
P=os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
s=open(P,encoding='utf-8').read()
J=json.load(open(os.path.join(_HERE, 'out', 'views.json')))
J2=json.load(open(os.path.join(_HERE, 'out', 'views2.json')))
J['svgs'].update(J2['svgs']); J['data'].update(J2['data'])
VF=json.load(open(os.path.join(_HERE, 'viewfix.json')))
for sid,faces in J['data'].items():
    for face,spots in faces.items():
        for sp in spots:
            k=f'{sid}|{face}|{sp[0]}'
            if k in VF: sp[6]=VF[k]
# remove earlier insertions
s=re.sub(r'\n<sc-if value="\{\{is\.\w+[FR]\}\}" hint-placeholder-val="\{\{ false \}\}">\n<svg class="sk-turn".*?</svg>\n</sc-if>','',s,flags=re.S)
s=re.sub(r' /\*views\*/.*?/\*end\*/','',s,flags=re.S)
# drawings: after the last ship drawing block
last=list(re.finditer(r'<sc-if value="\{\{is\.\w+\}\}"[^>]*>\s*<svg.*?</svg>\s*</sc-if>',s,re.S))[-1]
blocks=''.join(f'\n<sc-if value="{{{{is.{k}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{v}\n</sc-if>' for k,v in J['svgs'].items())
s=s[:last.end()]+blocks+s[last.end():]
# data
for sid,faces in J['data'].items():
    a="{ id: '%s',"%sid
    assert s.count(a)==1
    s=s.replace(a,a+' /*views*/views: '+json.dumps(faces,ensure_ascii=False,separators=(',',':'))+',/*end*/')
open(P,'w',encoding='utf-8').write(s); print('ok',list(J['svgs']))
