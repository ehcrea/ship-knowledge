"""How it works: steps 5 and 6 of 'Propulsion and steering' (study plan 3.5): cavitation, what it does and how it is kept away.
The first four steps are written by hand in Main.dc.html; this puts its drawing, steps, labels and CSS between CAV markers. Run again to replace them."""
import math
import re
from lessonkit import P, N, CREAM, RUST, STEEL, labels, step_css, arrow

WATER, BRONZE, DARK = '#C8DBE4', '#C29A5B', '#8A6D3B'
# the bubbles on the suction side: x, y, radius; each one moves on to the place and size of the next
BUB = [(172, 190, 3), (212, 177, 6), (256, 167, 9), (303, 163, 12), (350, 167, 11), (394, 181, 8), (436, 199, 5), (470, 214, 1.5)]


def section():
    """Step 5: a cut through a blade, with the bubbles, and the pressures at which water boils."""
    o = ['<g class="cv5">']
    for y, b in ((95, -30), (130, -34), (330, 12), (365, 8)):
        o.append(f'<path class="flow" d="M30,{y + 20} C160,{y + b} 380,{y + b} 610,{y + 24}" fill="none" stroke="#2F6E92" stroke-width="3" stroke-linecap="round"></path>')
    o.append('<path d="M128,205 C150,120 330,110 500,212 C420,185 230,140 128,205 Z" fill="#FFFFFF" opacity=".55"></path>'
             f'<path d="M110,250 C130,170 320,165 580,262 C400,290 150,300 110,250 Z" fill="{BRONZE}" stroke="{N}" stroke-width="2.2"></path>')
    for i, (x, y, r) in enumerate(BUB[:-1]):
        x2, y2, r2 = BUB[i + 1]
        o.append(f'<g transform="translate({x} {y})"><circle class="cv-b" r="{r}" fill="#FFFFFF" stroke="#2F6E92" stroke-width="1.6" style="--x:{x2 - x}px;--y:{y2 - y}px;--s:{r2 / r:.2f}"></circle></g>')
    o.append('<g class="cv-hit" stroke="' + RUST + '" stroke-width="3" stroke-linecap="round">' + ''.join(
        f'<path d="M{474 + 9 * math.cos(a):.1f},{212 + 9 * math.sin(a):.1f} L{474 + 19 * math.cos(a):.1f},{212 + 19 * math.sin(a):.1f}"></path>' for a in [math.radians(d) for d in (-160, -115, -70, -25, 20)]) + '</g>')
    # boiling: a bar for the pressure, the temperature beside it
    o.append(f'<rect x="650" y="40" width="334" height="300" rx="10" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>')
    for y, w, c in ((128, 296, STEEL), (208, 100, STEEL), (288, 5, RUST)):
        o.append(f'<rect x="668" y="{y}" width="296" height="14" rx="3" fill="#E8EEF0"></rect><rect x="668" y="{y}" width="{w}" height="14" rx="{min(3, w / 2)}" fill="{c}"></rect>')
    return ''.join(o) + '</g>'


def prop(cx, cy, n, blade, cls, extra=''):
    b = ''.join(f'<g transform="rotate({360 / n * i:.1f})"><path d="{blade}" fill="{BRONZE}" stroke="{N}" stroke-width="2"></path>{extra}</g>' for i in range(n))
    return f'<g transform="translate({cx} {cy})"><g class="{cls}">{b}</g><circle r="19" fill="{DARK}" stroke="{N}" stroke-width="2"></circle></g>'


def pair():
    """Step 6: a small, heavily loaded propeller beside a large one that spreads the load."""
    pits = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#5A431C"></circle>' for x, y, r in ((6, -62, 2.4), (12, -70, 1.8), (3, -73, 2), (10, -56, 1.6)))
    foam = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" stroke="#2F6E92" stroke-width="1.3"></circle>' for x, y, r in ((-6, -101, 5), (4, -106, 6), (-17, -104, 4), (-28, -100, 3.4), (-39, -96, 2.6), (14, -97, 4)))
    return ('<g class="cv6">' + f'<path d="M500,60 V330" stroke="{STEEL}" stroke-width="1.5" stroke-dasharray="4 6"></path>'
            + prop(250, 196, 4, 'M-9,0 C-24,-40 -24,-82 -2,-100 C22,-84 24,-40 9,0 Z', 'cv-fast', pits + foam)
            + prop(750, 196, 5, 'M-11,0 C-62,-34 -58,-112 -30,-138 C26,-116 52,-52 11,0 Z', 'cv-slow') + '</g>')


L = [(300, 60, 'middle', 5, .5, 'low'), (330, 322, 'middle', 5, 1, 'high'), (200, 112, 'middle', 5, 2, 'form'), (630, 182, 'end', 5, 3.5, 'burst'),
     (817, 74, 'middle', 5, 1, 'boil'), (668, 118, 'start', 5, 1.5, 'b1'), (668, 198, 'start', 5, 2.5, 'b2'), (668, 278, 'start', 5, 3.5, 'b3'), (320, 416, 'middle', 5, 1, 'sec'),
     (250, 44, 'middle', 6, .5, 'small'), (750, 32, 'middle', 6, .5, 'large'), (250, 362, 'middle', 6, 2, 'harm'), (250, 394, 'middle', 6, 3, 'pits'),
     (750, 376, 'middle', 6, 4, 'area'), (750, 408, 'middle', 6, 5, 'tips')]
SVG = (f'<g class="k5"><rect x="0" y="0" width="1000" height="440" fill="{WATER}"></rect>' + section() + pair()
       + labels('cv', L, {k: 'sm' for k in ('b1', 'b2', 'b3', 'sec')}) + '</g>')

S = '.an.an-prop'
CSS = (step_css(S, 6) + f'{S} .cv6{{opacity:0}}{S}.r6 .cv5{{opacity:0}}{S}.r6 .cv6{{opacity:1}}{S}.c6 .cv6{{animation:an-fade .9s ease-out both}}'
       f'{S}.c5 .cv-b{{animation:cv-go .7s linear infinite}}{S}.c5 .cv-hit{{animation:an-pulse .7s linear infinite}}'
       f'{S}.c6 .cv-fast{{animation:cv-turn 3s linear infinite}}{S}.c6 .cv-slow{{animation:cv-turn 9s linear infinite}}'
       '@keyframes cv-go{to{transform:translate(var(--x),var(--y)) scale(var(--s))}}@keyframes cv-turn{to{transform:rotate(360deg)}}')

STEPS = """
      [t('Cavitation'), t('Water boils when it is hot, but also when the pressure is low enough. At 15 °C that is about 1.7 kPa, a sixtieth of the air pressure. On the suction side of a fast, heavily loaded blade the pressure can fall that far. Bubbles of vapour form: cavitation. A moment later they reach higher pressure and collapse with a sharp blow.')],
      [t('Noise, shaking and pits'), t('The collapsing bubbles make noise, shake the stern and can knock pits in the blade. With very much cavitation the thrust falls too. So the load is spread: a large propeller that turns slowly, enough blade area, and swept-back tips. A propeller deep under water has more pressure around it, and that helps as well.')]"""

LABELS = ("cv_low: t('Suction side: low pressure'), cv_high: t('Pressure side: high pressure'), cv_form: t('Bubbles form'), cv_burst: t('They collapse'), "
          "cv_boil: t('When does water boil?'), cv_b1: t('At sea level, 101 kPa: at 100 °C'), cv_b2: t('On the highest mountain, 34 kPa: at 72 °C'), cv_b3: t('On the blade, 1.7 kPa: at 15 °C'), "
          "cv_sec: t('A cut through a propeller blade'), cv_small: t('Small and fast: a heavy load'), cv_large: t('Large and slow: the load is spread'), cv_harm: t('Noise and shaking'), "
          "cv_pits: t('Pits in the blades'), cv_area: t('More blade area'), cv_tips: t('Swept-back tips')")


def sub1(s, pat, rep):
    s, n = re.subn(pat, lambda m: rep(m), s, count=1, flags=re.S)
    assert n == 1, pat
    return s


if __name__ == '__main__':
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'<!--CAV-->.*?<!--end CAV-->', '', s, flags=re.S)
    s = re.sub(r'(\n    )?/\*CAV\*/.*?/\*end CAV\*/', '', s, flags=re.S)
    s = sub1(s, r'(\{\{an\.is\.propulsion\}\}.*?)(</svg>)', lambda m: m[1] + '<!--CAV-->' + SVG + '<!--end CAV-->' + m[2])
    s = sub1(s, r'(<style id="sklearn">.*?)(</style>)', lambda m: m[1] + '/*CAV*/' + CSS + '/*end CAV*/' + m[2])
    s = sub1(s, r"(\{ id: 'propulsion', cls: 'an-prop'.*?\)\])(\] \},)", lambda m: m[1] + '/*CAV*/,' + STEPS + '/*end CAV*/' + m[2])
    s = sub1(s, r'(function anLabels\(\)\{.*?)( \};\n\}\n)', lambda m: m[1] + '\n    /*CAV*/' + LABELS + ',/*end CAV*/' + m[2])
    s = sub1(s, r'(const LESSON_N = \{[^}]*?propulsion: )\d+', lambda m: m[1] + '6')
    open(P, 'w', encoding='utf-8').write(s)
    print('cavitation steps written')
