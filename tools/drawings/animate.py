"""Add gentle motion to the drawings: spinning props (end views), sweeping radars,
waving ensigns, luffing sails, flowing water jets. Idempotent: safe to run again."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import re

P = os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
s = open(P, encoding='utf-8').read()

# ensign staff foot on the stern deck of each side view (measured in the browser)
FLAGS = {
    'capricorn': (51, 120), 'container': (48, 142), 'ferry': (44, 175), 'tanker': (50, 152), 'ahts': (48, 159),
    'fishing': (68, 170), 'drillship': (48, 142), 'fpso': (54, 140), 'pipelay': (48, 142), 'bulk': (58, 140),
    'vlcc': (58, 160), 'lng': (58, 150), 'reefer': (60, 140), 'roro': (34, 106), 'heavylift': (48, 103),
    'cruise': (52, 172), 'cattle': (61, 150), 'yacht': (159, 222), 'tug': (129, 196), 'icebreaker': (64, 150),
    'dredger': (59, 150), 'cableship': (92, 150), 'frigate': (54, 160), 'carrier': (69, 112), 'pctc': (56, 60),
    'lpg': (57, 149), 'fastcat': (72, 196), 'research': (44, 176), 'wtiv': (68, 150), 'pilotboat': (104, 170),
    'sarboat': (86, 180), 'motoryacht': (64, 172), 'fireboat': (91, 176), 'pushboat': (73, 200),
}

CSS = ('@keyframes skspin{to{transform:rotate(360deg)}}@keyframes skspinr{to{transform:rotate(-360deg)}}'
       '@keyframes skradar{0%,100%{transform:scaleX(1)}25%,75%{transform:scaleX(.12)}50%{transform:scaleX(-1)}}'
       '@keyframes skflag{0%,100%{transform:skewY(0deg) scaleX(1)}30%{transform:skewY(-6deg) scaleX(.94)}65%{transform:skewY(4deg) scaleX(.98)}}'
       '@keyframes skripple{0%,100%{transform:translateY(0)}50%{transform:translateY(1.2px)}}'
       '@keyframes sksail{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.975)}}'
       '@keyframes skjib{0%,100%{transform:scale(1)}50%{transform:scale(.985)}}'
       '@keyframes skflow{to{stroke-dashoffset:-40}}@keyframes skblade{from{transform:scaleY(1)}to{transform:scaleY(-1)}}'
       '.sk-prop{animation:skspin 2.4s linear infinite}.sk-prop.ccw{animation-name:skspinr}'
       '.sk-radar{transform-box:fill-box;transform-origin:50% 50%;animation:skradar 3.2s linear infinite}'
       '.sk-flag{animation:skflag 2.2s ease-in-out infinite}.sk-flag path+path{animation:skripple 1.1s ease-in-out infinite}'
       '.sk-sail{animation:sksail 3.4s ease-in-out infinite}.sk-jib{animation:skjib 2.9s ease-in-out infinite}'
       '.sk-flow{animation:skflow 1s linear infinite}.sk-sprop{animation:skblade .45s ease-in-out infinite alternate}'
       # top views (topkit.py): waves, wake, propellers, radars, cranes, lights, helideck
       '.sk-tw{animation:sktw 5s ease-in-out infinite alternate}@keyframes sktw{from{transform:translateX(0);opacity:.6}to{transform:translateX(-26px);opacity:1}}'
       '.sk-twake{animation:sktwake .9s linear infinite}@keyframes sktwake{to{stroke-dashoffset:24}}'
       '.sk-tprop{animation:sktprop .4s linear infinite}@keyframes sktprop{to{stroke-dashoffset:-7}}'
       '.sk-tradar{transform-box:view-box;animation:skspin 3s linear infinite}'
       '.sk-slew{transform-box:view-box;animation:skslew 9s ease-in-out infinite}.sk-slew.rev{animation-name:skslewr}'
       '@keyframes skslew{0%,12%,100%{transform:rotate(0)}45%,62%{transform:rotate(22deg)}}@keyframes skslewr{0%,12%,100%{transform:rotate(0)}45%,62%{transform:rotate(-22deg)}}'
       '.sk-tl .sk-halo,.sk-eh{transform-box:fill-box;transform-origin:50% 50%;animation:sktglow 2s ease-in-out infinite}.sk-tl.mast .sk-halo,.sk-eh.mast{animation:sktblink 1.6s steps(1,end) infinite}'
       '@keyframes sktglow{0%,100%{opacity:.5;transform:scale(.8)}50%{opacity:1;transform:scale(1.25)}}@keyframes sktblink{0%{opacity:1}55%{opacity:.1}}'
       '.sk-hl{animation:skhl 1.2s ease-in-out infinite}@keyframes skhl{0%,100%{opacity:.25}50%{opacity:1}}'
       # front and rear views (endkit.py): clouds, exhaust, crane hooks
       '.sk-cloud{animation:skcloud 18s ease-in-out infinite alternate}@keyframes skcloud{to{transform:translateX(40px)}}'
       '.sk-smoke{animation:sksmoke 3.6s ease-out infinite;opacity:0}@keyframes sksmoke{0%{transform:translateY(0) scale(.6);opacity:0}15%{opacity:.7}100%{transform:translate(10px,-30px) scale(2.2);opacity:0}}'
       '.sk-hook{transform-box:view-box;animation:skhook 3.4s ease-in-out infinite}@keyframes skhook{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}'
       '@media (prefers-reduced-motion:reduce){.sk-prop,.sk-sprop,.sk-radar,.sk-flag,.sk-flag path,.sk-sail,.sk-jib,.sk-flow,'
       '.sk-tw,.sk-twake,.sk-tprop,.sk-tradar,.sk-slew,.sk-tl .sk-halo,.sk-eh,.sk-hl,.sk-cloud,.sk-hook{animation:none}.sk-smoke{animation:none;opacity:0}}')

# ---- reset earlier runs
s = re.sub(r'<style id="skanim">.*?</style>', '', s, flags=re.S)
s = re.sub(r'<g class="sk-prop[^"]*" style="[^"]*">(.*?)</g><!--/p-->', r'\1', s, flags=re.S)
s = re.sub(r'<(polygon|path) class="sk-(?:sail|jib)" style="transform-origin:[^"]*" ', r'<\1 ', s)
s = s.replace(' class="sk-radar"', '').replace(' class="sk-sail"', '').replace(' class="sk-jib"', '').replace(' class="sk-flow"', '')

# ---- CSS next to the other drawing animations
anchor = '@keyframes skwave'
assert s.count(anchor) == 1
i = s.rfind('<style', 0, s.index(anchor))
s = s[:i] + f'<style id="skanim">{CSS}</style>' + s[i:]

# ---- propellers in the end views: group the blades and spin them about the hub
BLADE = r'<ellipse cx="([\d.]+)" cy="[\d.]+" rx="[\d.]+" ry="[\d.]+" fill="#C9A34E" stroke="#7A5E22" stroke-width=".9" transform="rotate\([-\d.]+ [\d.]+ ([\d.]+)\)"></ellipse>'
n_prop = 0


def wrap_props(m):
    global n_prop
    first = re.match(BLADE, m.group(0))
    cx, cy = float(first.group(1)), float(first.group(2))
    n_prop += 1
    ccw = ' ccw' if cx < 500 else ''
    return f'<g class="sk-prop{ccw}" style="transform-origin:{cx:g}px {cy:g}px">{m.group(0)}</g><!--/p-->'


s = re.sub(f'(?:{BLADE})+', wrap_props, s)

# ---- radar scanners (the long white bars on the masts)
s, n_radar = re.subn(r'<rect (x="[\d.]+" y="[\d.]+" width="(?:1[6-9]|[2-3]\d|4[0-4])(?:\.\d+)?" height="4" rx="2" fill="#F3F0E8")', r'<rect class="sk-radar" \1', s)

# ---- sailing yacht: mainsail and genoa luff gently
side = re.search(r'(<sc-if value="\{\{is\.yacht\}\}"[^>]*>\s*)(<svg.*?</svg>)', s, re.S)
y = side.group(2)
y = y.replace('<polygon points="497,16 497,196 306,204"', '<polygon class="sk-sail" style="transform-origin:497px 110px" points="497,16 497,196 306,204"', 1)
y = y.replace('<polygon points="506,22 850,210 548,206"', '<polygon class="sk-jib" style="transform-origin:678px 116px" points="506,22 850,210 548,206"', 1)
s = s[:side.start(2)] + y + s[side.end(2):]
n_sail = 0
for k, origin in (('yachtF', '500px 120px'), ('yachtR', '500px 120px')):
    m = re.search(r'(<sc-if value="\{\{is\.%s\}\}"[^>]*>\s*)(<svg.*?</svg>)' % k, s, re.S)
    v = m.group(2)
    v, c1 = re.subn(r'<path (d="M500 18 Q526 120)', rf'<path class="sk-sail" style="transform-origin:{origin}" \1', v, count=1)
    v, c2 = re.subn(r'<path (d="M500 24 Q456 130)', rf'<path class="sk-jib" style="transform-origin:{origin}" \1', v, count=1)
    n_sail += c1 + c2
    s = s[:m.start(2)] + v + s[m.end(2):]

# ---- water from the fireboat monitors and the dredger's rainbow
s, n_flow = re.subn(r'<path ((?:d="[^"]*" )fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity="\.85" stroke-dasharray="14 6")', r'<path class="sk-flow" \1', s)
s, n_flow2 = re.subn(r'<path ((?:d="[^"]*" )fill="none" stroke="#9C8C70" stroke-width="5" stroke-dasharray="6 4")', r'<path class="sk-flow" \1', s)


# ---- propellers in the side views (blades found in the browser: bronze shapes at the stern, below the waterline)
def E(cx, cy, rx, ry):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"></ellipse>'


def PB(x, y, h):  # the curved two-blade profile of the Chapter 1 ships
    return [f'<path d="M{x:.1f} {y:.1f} C', f'<path d="M{x:.1f} {y:.1f} C']


STD = lambda x, y: [E(x, y - 13, 6, 13), E(x, y + 13, 6, 13)]
SPROPS = {
    'capricorn': [((98, 244), 'M98.0 244.0 C')], 'container': [((98, 254), 'M98.0 254.0 C')], 'ferry': [((100, 262), 'M100.0 262.0 C')],
    'tanker': [((98, 252), 'M98.0 252.0 C')], 'ahts': [((91, 254), 'M91.0 254.0 C')], 'fishing': [((105, 269), 'M105.0 269.0 C')],
    'bulk': [((116, 268), STD(116, 268))], 'vlcc': [((116, 270), STD(116, 270))], 'lng': [((116, 266), STD(116, 266))],
    'reefer': [((116, 264), STD(116, 264))], 'cattle': [((118, 268), STD(118, 268))], 'icebreaker': [((140, 270), STD(140, 270))],
    'dredger': [((118, 266), STD(118, 266))], 'cableship': [((130, 270), STD(130, 270)), ((190.6, 308), [E(190.6, 304.4, 2, 3.6), E(190.6, 311.6, 2, 3.6)])],
    'frigate': [((126, 270), STD(126, 270))], 'pctc': [((132, 268), STD(132, 268))], 'lpg': [((132, 262), STD(132, 262))],
    'research': [((132, 262), STD(132, 262))], 'cruise': [((118, 276), STD(118, 276))],
    'carrier': [((132, 268), STD(132, 268)), ((176, 270), [E(176, 258.3, 5.4, '11.700000000000001'), E(176, 281.7, 5.4, '11.700000000000001')])],
    'roro': [((132, 272), [E(132, 260.95, 5.1, '11.049999999999999'), E(132, 283.05, 5.1, '11.049999999999999')])],
    'heavylift': [((96, 272), [E(96, 260.95, 5.1, '11.049999999999999'), E(96, 283.05, 5.1, '11.049999999999999')])],
    'submarine': [((44, 200), [E(44, 185.7, '6.6000000000000005', 14.3), E(44, 214.3, '6.6000000000000005', 14.3)])],
    'yacht': [((279, 286), ['<path d="M278 286 Q270 276 276 270 Q282 276 280 286 Z"', '<path d="M278 286 Q270 296 276 302 Q282 296 280 286 Z"'])],
    'tug': [((207.5, 312), [E(207.5, 308.4, 2, 3.6), E(207.5, 315.6, 2, 3.6)])],
    'wtiv': [((x, 284), [E(x, 278.15, 2.7, '5.8500000000000005'), E(x, 289.85, 2.7, '5.8500000000000005')]) for x in (162, 242)],
    'pilotboat': [((150, 252), [E(150, 242.9, '4.199999999999999', 9.1), E(150, 261.1, '4.199999999999999', 9.1)])],
    'fireboat': [((150, 254), [E(150, 244.9, '4.199999999999999', 9.1), E(150, 263.1, '4.199999999999999', 9.1)])],
    'motoryacht': [((200, 268), [E(200, 260.85, '3.3000000000000003', 7.15), E(200, 275.15, '3.3000000000000003', 7.15)])],
    'pushboat': [((130, 252), [E(130, 244.85, '3.3000000000000003', 7.15), E(130, 259.15, '3.3000000000000003', 7.15)])],
}
# S2: vessels from ships2.py (written by it)
FLAGS.update({"psv": [58, 146], "minehunter": [70, 150], "coaster": [52, 140], "tallship": [80, 184], "dsv": [58, 158], "seismic": [630, 152], "ctv": [100, 196], "errv": [58, 158], "hopper": [232, 140]})
SPROPS.update({"psv": [[[134, 304], ["<ellipse cx=\"134\" cy=\"296.85\" rx=\"3.3000000000000003\" ry=\"7.15\"></ellipse>", "<ellipse cx=\"134\" cy=\"311.15\" rx=\"3.3000000000000003\" ry=\"7.15\"></ellipse>"]], [[196, 304], ["<ellipse cx=\"196\" cy=\"296.85\" rx=\"3.3000000000000003\" ry=\"7.15\"></ellipse>", "<ellipse cx=\"196\" cy=\"311.15\" rx=\"3.3000000000000003\" ry=\"7.15\"></ellipse>"]]], "minehunter": [[[150, 262], ["<ellipse cx=\"150\" cy=\"252.9\" rx=\"4.199999999999999\" ry=\"9.1\"></ellipse>", "<ellipse cx=\"150\" cy=\"271.1\" rx=\"4.199999999999999\" ry=\"9.1\"></ellipse>"]]], "coaster": [[[126, 264], ["<ellipse cx=\"126\" cy=\"251\" rx=\"6\" ry=\"13\"></ellipse>", "<ellipse cx=\"126\" cy=\"277\" rx=\"6\" ry=\"13\"></ellipse>"]]], "tallship": [[[162, 270], ["<ellipse cx=\"162\" cy=\"260.9\" rx=\"4.199999999999999\" ry=\"9.1\"></ellipse>", "<ellipse cx=\"162\" cy=\"279.1\" rx=\"4.199999999999999\" ry=\"9.1\"></ellipse>"]]], "dsv": [[[134, 304], ["<ellipse cx=\"134\" cy=\"296.85\" rx=\"3.3000000000000003\" ry=\"7.15\"></ellipse>", "<ellipse cx=\"134\" cy=\"311.15\" rx=\"3.3000000000000003\" ry=\"7.15\"></ellipse>"]], [[196, 304], ["<ellipse cx=\"196\" cy=\"296.85\" rx=\"3.3000000000000003\" ry=\"7.15\"></ellipse>", "<ellipse cx=\"196\" cy=\"311.15\" rx=\"3.3000000000000003\" ry=\"7.15\"></ellipse>"]]], "seismic": [[[290, 264], ["<ellipse cx=\"290\" cy=\"253.6\" rx=\"4.800000000000001\" ry=\"10.4\"></ellipse>", "<ellipse cx=\"290\" cy=\"274.4\" rx=\"4.800000000000001\" ry=\"10.4\"></ellipse>"]]], "errv": [[[132, 268], ["<ellipse cx=\"132\" cy=\"255\" rx=\"6\" ry=\"13\"></ellipse>", "<ellipse cx=\"132\" cy=\"281\" rx=\"6\" ry=\"13\"></ellipse>"]]], "hopper": [[[124, 258], ["<ellipse cx=\"124\" cy=\"245\" rx=\"6\" ry=\"13\"></ellipse>", "<ellipse cx=\"124\" cy=\"271\" rx=\"6\" ry=\"13\"></ellipse>"]]]})
# end S2
s = re.sub(r' class="sk-sprop" style="transform-origin:[^"]*"', '', s)
n_sprop = 0
for sid, props in SPROPS.items():
    m = re.search(r'(<sc-if value="\{\{is\.%s\}\}"[^>]*>\s*)(<svg.*?</svg>)' % sid, s, re.S)
    v = m.group(2)
    for (hx, hy), els in props:
        if isinstance(els, str):   # both blades of a curved profile start with the same move-to
            pre = '<path d="' + els
            assert v.count(pre) == 2, (sid, v.count(pre))
            els = [pre]
        tag_attr = f' class="sk-sprop" style="transform-origin:{hx:g}px {hy:g}px"'
        for e in els:
            head = e.split('>')[0] if e.endswith('</ellipse>') else e
            cnt = v.count(head)
            assert cnt >= 1, (sid, head)
            tag = head.split(' ')[0]
            v = v.replace(head, tag + tag_attr + head[len(tag):])
            n_sprop += cnt
    s = s[:m.start(2)] + v + s[m.end(2):]

# the cruise ship's stern thruster is seen end-on: spin it
m = re.search(r'(<sc-if value="\{\{is\.cruise\}\}"[^>]*>\s*)(<svg.*?</svg>)', s, re.S)
v = m.group(2)
blades = ''.join(f'<ellipse cx="184" cy="259.9" rx="2.7" ry="4.0" fill="#C9A34E" stroke="#7A5E22" stroke-width=".8" transform="rotate({a} 184 264)"></ellipse>' for a in (20, 110, 200, 290))
if '<g class="sk-prop" style="transform-origin:184px 264px">' not in v:
    assert v.count(blades) == 1
    v = v.replace(blades, f'<g class="sk-prop" style="transform-origin:184px 264px">{blades}</g><!--/p-->')
s = s[:m.start(2)] + v + s[m.end(2):]

# ---- ensigns on the side views
def flag(x, y):
    top = y - 32
    return (f'<g class="sk-flag-staff"><g class="sk-flag" style="transform-origin:{x}px {top}px">'
            f'<path d="M{x} {top} C{x-8} {top-2} {x-16} {top+3} {x-26} {top+1} L{x-26} {top+16} C{x-16} {top+18} {x-8} {top+13} {x} {top+15} Z" fill="#1C3A4F" stroke="#0B2233" stroke-width=".8"></path>'
            f'<path d="M{x} {top+5} C{x-8} {top+3} {x-16} {top+8} {x-26} {top+6} L{x-26} {top+10} C{x-16} {top+12} {x-8} {top+7} {x} {top+9} Z" fill="#E07B2A"></path>'
            f'</g><line x1="{x}" y1="{y}" x2="{x}" y2="{top-3}" stroke="#4A5A66" stroke-width="1.8"></line><circle cx="{x}" cy="{top-3}" r="1.8" fill="#C9A34E"></circle></g>')


s = re.sub(r'<g class="sk-flag-staff">.*?</circle></g>', '', s, flags=re.S)
for sid, (x, y0) in FLAGS.items():
    m = re.search(r'(<sc-if value="\{\{is\.%s\}\}"[^>]*>\s*)(<svg.*?)(</svg>)' % sid, s, re.S)
    assert m, sid
    s = s[:m.start(3)] + flag(x, y0) + s[m.start(3):]

# ---- navigation lights in the front and rear views: a glowing halo behind each
s = re.sub(r'<circle class="sk-halo sk-eh[^"]*"[^>]*></circle>', '', s)
n_light = 0


def halos(v):
    global n_light

    def halo(cx, cy, color, kind=''):
        global n_light
        n_light += 1
        return f'<circle class="sk-halo sk-eh{kind}" cx="{cx:g}" cy="{cy:g}" r="9" fill="{color}" fill-opacity=".4" pointer-events="none"></circle>'
    v = re.sub(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="3.4" fill="(#3FA36B|#D0453A)"',
               lambda m: halo(float(m.group(1)), float(m.group(2)), m.group(3)) + m.group(0), v)
    v = re.sub(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="[\d.]+" fill="#FFF6C9"',
               lambda m: halo(float(m.group(1)), float(m.group(2)), '#FFF6C9', ' mast') + m.group(0), v)
    v = re.sub(r'<path d="M([\d.]+) ([\d.]+) h12 l-2 -(\d+) h-8 Z" fill="#FFF6C9"',
               lambda m: halo(float(m.group(1)) + 6, float(m.group(2)) - float(m.group(3)) / 2, '#FFF6C9', ' mast') + m.group(0), v)
    return v


s = re.sub(r'(<sc-if value="\{\{is\.\w+[FR]\}\}"[^>]*>\s*)(<svg.*?</svg>)', lambda m: m.group(1) + halos(m.group(2)), s, flags=re.S)

open(P, 'w', encoding='utf-8').write(s)
print('end-view lights', n_light)
print(f'side blades {n_sprop}, props {n_prop}, radars {n_radar}, sails {n_sail}+2, flows {n_flow}+{n_flow2}, flags {len(FLAGS)}')
