import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import re, json
P=os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
s=open(P,encoding='utf-8').read()
J=json.load(open(os.path.join(_HERE, 'out', 'more.json')))
# drop earlier insertion
for sid in J['svgs']:
    s=re.sub(r'\n<sc-if value="\{\{is\.%s\}\}" hint-placeholder-val="\{\{ false \}\}">\n<svg.*?</svg>\n</sc-if>'%sid,'',s,flags=re.S)
s=re.sub(r"\n/\*more\*/.*?/\*endmore\*/",'',s,flags=re.S)
last=list(re.finditer(r'<sc-if value="\{\{is\.\w+\}\}"[^>]*>\s*<svg.*?</svg>\s*</sc-if>',s,re.S))[-1]
s=s[:last.end()]+''.join(f'\n<sc-if value="{{{{is.{k}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{v}\n</sc-if>' for k,v in J['svgs'].items())+s[last.end():]
i=s.index('\nconst FACES'); j=s.rindex('\n];',0,i)
s=s[:j]+'\n/*more*/'+J['js']+'/*endmore*/'+s[j:]
if 'shipsF' not in s:
    s=s.replace("shipsE: list.filter((x) => x.group === 'work') }","shipsE: list.filter((x) => x.group === 'work'), shipsF: list.filter((x) => x.group === 'small') }",1)
    a='<div role="group" aria-label="Offshore units from Chapter 3"'
    k=s.index(a); e=s.index('</sc-for>\n</div>',k)+len('</sc-for>\n</div>')
    s=s[:e]+'''
<div role="group" aria-label="Small craft" style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center">
<span style="width: 120px; font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: #4A5A66">Small craft</span>
<sc-for list="{{shipsF}}" as="sh" hint-placeholder-count="5">
<button onClick="{{sh.pick}}" aria-pressed="{{sh.on}}" style="{{sh.style}}">{{sh.label}}</button>
</sc-for>
</div>'''+s[e:]
open(P,'w',encoding='utf-8').write(s); print('ok')
