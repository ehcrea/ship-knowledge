"""Ship structure: the 3D model of the midship section (hull3d.js) goes into the page's script.

    python3 tools/drawings/hull3d.py

Puts hull3d.js between /*H3D*/ and /*end H3D*/ before the Component class, so running it again replaces it.
The page's template and render values (the Section / 3D model switch, the canvas, peel slider and zoom)
are in Main.dc.html itself.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '..', 'design', 'project', 'Main.dc.html')

js = open(os.path.join(HERE, 'hull3d.js'), encoding='utf-8').read().strip()
js = js.replace('/*SHIPS3D*/', open(os.path.join(HERE, 'ships3d.js'), encoding='utf-8').read().rstrip())   # the container ship, the tug and the yacht
assert 'function container()' in js
s = open(P, encoding='utf-8').read()
s = re.sub(r'/\*H3D\*/.*?/\*end H3D\*/\n', '', s, flags=re.S)
anchor = 'class Component extends DCLogic {'
assert s.count(anchor) == 1
s = s.replace(anchor, '/*H3D*/\n' + js + '\n/*end H3D*/\n' + anchor)
open(P, 'w', encoding='utf-8').write(s)
print('installed hull3d.js,', len(js), 'chars')
