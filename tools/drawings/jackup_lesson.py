"""How it works: the jack-up rig lesson (an-jack). Writes its drawing and CSS into Main.dc.html.

Four steps: towed to the site, legs down to the seabed, preload and jack up, drilling.
Idempotent: replaces the drawing and the CSS it wrote before.
"""
import os
import re

_HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
N = '#0B2233'
SEA, SKY, SAND = '#C8DBE4', '#EEF3F5', '#D9C7A0'
WL, BED = 260, 405           # sea level and seabed
LEGS = (326, 560)            # leg centres
HX0, HX1, HY0, HY1 = 300, 700, 240, 276   # hull while afloat


def leg(cx):
    top, bot = 70, 385
    zig = ' '.join(f'L{cx + (12 if i % 2 else -12)},{y}' for i, y in enumerate(range(top + 16, bot, 16)))
    return (f'<rect x="{cx-12}" y="{top}" width="24" height="{bot-top}" fill="#DCE3E6"></rect>'
            f'<path d="M{cx-12},{top} {zig}" fill="none" stroke="{N}" stroke-width="1.2"></path>'
            f'<path d="M{cx-12},{top} V{bot} M{cx+12},{top} V{bot}" stroke="{N}" stroke-width="2.4"></path>'
            f'<rect x="{cx-14}" y="{top-6}" width="28" height="6" fill="#5B7380" stroke="{N}" stroke-width="1.2"></rect>'
            f'<polygon points="{cx-12},{bot-2} {cx+12},{bot-2} {cx+32},{bot+10} {cx+14},{BED} {cx-14},{BED} {cx-32},{bot+10}" fill="#8E9CA5" stroke="{N}" stroke-width="1.6"></polygon>')


def derrick(cx, base, top):
    o = [f'<rect x="{cx-34}" y="{base-6}" width="68" height="6" fill="#5B7380" stroke="{N}" stroke-width="1.2"></rect>',
         f'<polygon points="{cx-25},{base-6} {cx+25},{base-6} {cx+6},{top} {cx-6},{top}" fill="none" stroke="{N}" stroke-width="2.2"></polygon>']
    br = []
    n = 6
    for i in range(n):
        ya, yb = base - 6 - (base - 6 - top) * i / n, base - 6 - (base - 6 - top) * (i + 1) / n
        wa, wb = 25 - 19 * i / n, 25 - 19 * (i + 1) / n
        br.append(f'M{cx-wa:.1f},{ya:.1f} L{cx+wb:.1f},{yb:.1f} M{cx+wa:.1f},{ya:.1f} L{cx-wb:.1f},{yb:.1f}')
    o.append(f'<path d="{" ".join(br)}" stroke="{N}" stroke-width="1" fill="none"></path>')
    o.append(f'<rect x="{cx-10}" y="{top-7}" width="20" height="7" fill="#B8441A" stroke="{N}" stroke-width="1.2"></rect>')
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         f'<rect x="0" y="{WL}" width="1000" height="{BED-WL}" fill="{SEA}"></rect>',
         f'<path d="M0,{WL} ' + ' '.join(f'q12,-5 24,0 t24,0' for _ in range(21)) + f'" fill="none" stroke="#8FB2C4" stroke-width="2"></path>']
    # ---- the rig (slides in under tow in step 1)
    o.append('<g class="j-rig">')
    o.append('<g class="j-legs">' + ''.join(leg(cx) for cx in LEGS) + '</g>')
    o.append('<g class="j-hull">')
    o.append(f'<path d="M{HX0},{HY0} L{HX1},{HY0} L{HX1},{HY1} L{HX0+18},{HY1} L{HX0},{HY0+18} Z" fill="#FFFDF8" stroke="{N}" stroke-width="2.5"></path>')
    o.append(f'<rect x="380" y="262" width="140" height="11" fill="none" stroke="#9FB3BF" stroke-width="1"></rect>'
             f'<rect class="j-tank" x="380" y="262" width="140" height="11" fill="#4A86A8"></rect>')
    for cx in LEGS:   # jacking units: rack-and-pinion houses round each leg
        o.append(f'<rect class="j-jack" x="{cx-20}" y="{HY0-24}" width="40" height="24" fill="#5B7380" stroke="{N}" stroke-width="1.5"></rect>'
                 f'<path d="M{cx-12},{HY0-24} V{HY0} M{cx+12},{HY0-24} V{HY0}" stroke="#E2B13C" stroke-width="2.4" stroke-dasharray="3 2"></path>')
    # accommodation with helideck, crane
    o.append(f'<rect x="352" y="196" width="88" height="44" fill="#FFFDF8" stroke="{N}" stroke-width="2"></rect>'
             + ''.join(f'<rect x="{360+k*16}" y="{y}" width="9" height="7" fill="#9FB3BF"></rect>' for k in range(5) for y in (204, 222))
             + f'<rect x="344" y="189" width="104" height="7" fill="#5E7F6A" stroke="{N}" stroke-width="1.4"></rect>'
             f'<path d="M344,189 l-8,-6 M448,189 l8,-6" stroke="{N}" stroke-width="1"></path>')
    o.append(f'<rect x="466" y="214" width="10" height="26" fill="#5B7380" stroke="{N}" stroke-width="1.2"></rect>'
             f'<path d="M471,216 L530,158" stroke="{N}" stroke-width="7" stroke-linecap="round"></path><path d="M471,216 L530,158" stroke="#E2B13C" stroke-width="4" stroke-linecap="round"></path>'
             f'<path d="M530,158 V184" stroke="{N}" stroke-width="1"></path><path d="M526,184 h8 l-2,5 h-4 Z" fill="{N}"></path>')
    # cantilever with the derrick: skids out over the stern in step 4
    o.append('<g class="j-cant">'
             f'<rect x="520" y="226" width="200" height="14" fill="#8E9CA5" stroke="{N}" stroke-width="1.5"></rect>'
             + derrick(670, 226, 96) + '</g>')
    o.append('</g>')   # hull
    # tug and towline
    o.append('<g class="j-tug">'
             f'<path d="M196,258 Q248,272 300,258" fill="none" stroke="{N}" stroke-width="1.6"></path>'
             f'<path d="M196,256 L120,256 Q104,256 100,262 L114,272 L192,272 Z" fill="#B8441A" stroke="{N}" stroke-width="1.8"></path>'
             f'<rect x="132" y="238" width="28" height="18" fill="#FFFDF8" stroke="{N}" stroke-width="1.5"></rect>'
             f'<rect x="166" y="243" width="8" height="13" fill="#0B2233"></rect></g>')
    o.append('</g>')   # rig
    # a big swell passes under the jacked-up hull
    o.append(f'<path class="j-swell" d="M-260,{WL} Q-200,{WL-34} -140,{WL} Z" fill="{SEA}" stroke="#8FB2C4" stroke-width="2"></path>')
    # seabed, then the well and drill string in it
    o.append(f'<rect x="0" y="{BED}" width="1000" height="{440-BED}" fill="{SAND}"></rect><path d="M0,{BED} H1000" stroke="#8E7A50" stroke-width="1.5"></path>')
    o.append('<g class="j-drill">'
             f'<rect x="764" y="160" width="12" height="{BED-160}" fill="#8E9CA5" stroke="{N}" stroke-width="1"></rect>'
             f'<rect x="765" y="{BED}" width="10" height="28" fill="#5B4A2E"></rect>'
             f'<path class="j-str" pathLength="100" d="M770,140 V430" stroke="#B8441A" stroke-width="2.5" fill="none"></path>'
             f'<path class="j-spin" d="M770,140 V430" stroke="#FFFDF8" stroke-width="1.4" stroke-dasharray="4 6" fill="none"></path>'
             f'<path class="j-bit" d="M763,428 h14 l-7,9 Z" fill="#B8441A" stroke="{N}" stroke-width="1"></path></g>')
    # labels: each shows only while its step is on
    L = [  # (x, y, anchor, step, delay, key)
        (160, 228, 'middle', 1, 3.5, 'tug'), (306, 44, 'end', 1, 3.5, 'legsUp'), (500, 318, 'middle', 1, 3.5, 'afloat'),
        (706, 124, 'start', 1, 3.5, 'derrick'),
        (304, 200, 'end', 2, 4, 'legsDown'), (296, 232, 'end', 2, 1, 'jacking'), (284, 392, 'end', 2, 5, 'spud'),
        (272, 233, 'end', 3, 6, 'airGap'), (584, 300, 'start', 3, 6, 'jackedUp'),
        (990, 182, 'end', 4, 1.5, 'cantilever'), (806, 72, 'start', 4, 1.5, 'derrick'), (786, 330, 'start', 4, 4, 'drillString'),
        (786, 430, 'start', 4, 5, 'well')]
    for x, y, a, st, d, k in L:
        o.append(f'<text x="{x}" y="{y}" text-anchor="{a}" class="o{st}{' j-fit' if k in ('cantilever', 'legsUp') else ''}" style="--d: {d}s">{{{{an.l.j_{k}}}}}</text>')
    o.append(f'<path class="o3" style="--d: 6s" d="M286,200 V256 M281,206 L286,198 L291,206 M281,250 L286,258 L291,250" fill="none" stroke="{N}" stroke-width="1.6"></path>')
    o.append(f'<text x="500" y="330" text-anchor="middle" class="j-pre">{{{{an.l.j_preload}}}}</text>')
    o.append(f'<text x="30" y="430" class="sm">{{{{an.l.seabed}}}}</text>')
    return ('<svg class="{{an.cls}}" viewBox="0 0 1000 440" role="img" aria-label="{{an.title}}" style="display: block; width: 100%; height: auto">'
            + ''.join(o) + '</svg>')


J = '.an.an-jack'
CSS = ''.join([
    f'{J} .o1,{J} .o2,{J} .o3,{J} .o4,{J} .j-pre{{opacity:0}}',
    # phone: labels are drawn larger; this one sits between the conductor and the frame edge
    f'@media (max-width:600px){{{J} text.j-fit{{font-size:19px}}}}',
    ''.join(f'{J}.c{k} .o{k}{{animation:an-fade .9s ease-out var(--d,0s) both}}' for k in range(1, 5)),
    # step 1: towed in
    f'{J}.c1 .j-rig{{animation:j-tow 5s ease-out both}}@keyframes j-tow{{from{{transform:translateX(420px)}}to{{transform:none}}}}',
    f'{J} .j-legs{{transform:translateY(-121px)}}',
    # step 2: tug lets go, legs go down
    f'{J}.r2 .j-tug{{opacity:0}}{J}.c2 .j-tug{{animation:j-off 3s ease-in both}}@keyframes j-off{{from{{transform:none;opacity:1}}to{{transform:translateX(-260px);opacity:0}}}}',
    f'{J}.r2 .j-legs{{transform:none}}{J}.c2 .j-legs{{animation:j-down 4s 1.5s ease-in-out both}}@keyframes j-down{{from{{transform:translateY(-121px)}}to{{transform:none}}}}',
    f'{J}.c2 .j-jack,{J}.c3 .j-jack{{animation:an-pulse 1s ease-in-out infinite}}',
    # step 3: preload, then jack the hull up
    f'{J} .j-tank{{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(0)}}',
    f'{J}.c3 .j-tank{{animation:j-tank 8s linear both}}@keyframes j-tank{{0%,8%{{transform:scaleY(0)}}28%,38%{{transform:scaleY(1)}}46%,100%{{transform:scaleY(0)}}}}',
    f'{J}.r3 .j-legs{{transform:translateY(6px)}}{J}.c3 .j-legs{{animation:j-press 8s ease-in-out both}}@keyframes j-press{{0%,8%{{transform:none}}30%,100%{{transform:translateY(6px)}}}}',
    f'{J}.r3 .j-hull{{transform:translateY(-80px)}}{J}.c3 .j-hull{{animation:j-up 8s ease-in-out both}}@keyframes j-up{{0%,46%{{transform:none}}100%{{transform:translateY(-80px)}}}}',
    f'{J}.c3 .j-pre{{animation:j-pre 8s linear both}}@keyframes j-pre{{0%{{opacity:0}}6%,40%{{opacity:1}}46%,100%{{opacity:0}}}}',
    f'{J} .j-swell{{opacity:0}}{J}.r3 .j-swell{{opacity:1;animation:j-swell 7s linear infinite}}{J}.c3 .j-swell{{animation:j-swell 7s 6s linear infinite backwards}}'
    f'@keyframes j-swell{{from{{transform:none}}to{{transform:translateX(1520px)}}}}',
    # step 4: cantilever out, drill down
    f'{J}.r4 .j-cant{{transform:translateX(100px)}}{J}.c4 .j-cant{{animation:j-skid 3s ease-in-out both}}@keyframes j-skid{{from{{transform:none}}to{{transform:translateX(100px)}}}}',
    f'{J} .j-drill{{opacity:0}}{J}.r4 .j-drill{{opacity:1}}{J}.c4 .j-drill{{animation:an-fade .6s 2.8s both}}',
    f'{J} .j-str{{stroke-dasharray:100;stroke-dashoffset:0}}{J}.c4 .j-str{{animation:an-draw 2.4s 3.2s ease-out both}}',
    f'{J}.r4 .j-spin{{animation:an-flow .6s linear infinite}}',
    f'{J}.c4 .j-bit{{animation:j-bit 2.4s 3.2s ease-out both}}@keyframes j-bit{{from{{transform:translateY(-290px)}}to{{transform:none}}}}',
])

s = open(P, encoding='utf-8').read()
block = '<sc-if value="{{an.is.jackup}}" hint-placeholder-val="{{ false }}">\n' + svg() + '\n</sc-if>'
s = re.sub(r'\n<sc-if value="\{\{an\.is\.jackup\}\}".*?</sc-if>', '', s, flags=re.S)
m = re.search(r'<sc-if value="\{\{an\.is\.stability\}\}".*?</sc-if>', s, re.S)
s = s[:m.end()] + '\n' + block + s[m.end():]
s = re.sub(r'/\*jack\*/.*?/\*end jack\*/', '', s, flags=re.S)
i = s.index('<style id="sklearn">')
j = s.index('</style>', i)
s = s[:j] + '/*jack*/' + CSS + '/*end jack*/' + s[j:]
open(P, 'w', encoding='utf-8').write(s)
print('jack-up lesson written')
