"""The Set sail! game (sail.js) goes into the page's script.

    python3 tools/game/sail.py

Puts sail.js, and the words of the page around it (sail_page.js), between /*sail*/ and /*end sail*/ right before the
study layer (/*STUDY*/), so running it again replaces it, and study.py and hull3d.py leave it where it is. The template (the section with <sail-view> and the buttons) and the
hooks in the component are in Main.dc.html itself.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..', '..', 'design', 'project', 'Main.dc.html')

js = '\n'.join(open(os.path.join(HERE, f), encoding='utf-8').read().strip() for f in ('sail.js', 'sail_page.js'))
s = open(P, encoding='utf-8').read()
s = re.sub(r'/\*sail\*/.*?/\*end sail\*/\n', '', s, flags=re.S)
anchor = '/*STUDY*/\n'
assert s.count(anchor) == 1
s = s.replace(anchor, '/*sail*/\n' + js + '\n/*end sail*/\n' + anchor)
open(P, 'w', encoding='utf-8').write(s)
print('installed sail.js,', len(js), 'chars')
