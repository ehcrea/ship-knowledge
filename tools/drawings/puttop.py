"""Put the top views (out/top.json) into Main.dc.html: the drawings and a 'top' entry in each ship's views."""
import os, re, json
_HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
s = open(P, encoding='utf-8').read()
J = json.load(open(os.path.join(_HERE, 'out', 'top.json')))

# remove earlier insertions
s = re.sub(r'\n<sc-if value="\{\{is\.\w+T\}\}" hint-placeholder-val="\{\{ false \}\}">\n<svg class="sk-turn".*?</svg>\n</sc-if>', '', s, flags=re.S)
# drawings: after the last end view
last = list(re.finditer(r'<sc-if value="\{\{is\.\w+[FR]\}\}"[^>]*>\s*<svg.*?</svg>\s*</sc-if>', s, re.S))[-1]
blocks = ''.join(f'\n<sc-if value="{{{{is.{k}}}}}" hint-placeholder-val="{{{{ false }}}}">\n{v}\n</sc-if>' for k, v in J['svgs'].items())
s = s[:last.end()] + blocks + s[last.end():]
# data
for sid, spots in J['data'].items():
    m = re.search(r"\{ id: '%s', /\*views\*/views: (.*?),/\*end\*/" % sid, s, re.S)
    assert m, sid
    views = json.loads(m.group(1))
    views['top'] = spots
    s = s[:m.start(1)] + json.dumps(views, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
open(P, 'w', encoding='utf-8').write(s)
print('ok', len(J['svgs']), 'top views')
