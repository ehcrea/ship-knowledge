"""Builds the offshore-unit drawings (1000x340) as SVG strings."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, _HERE)
from detail import jackhouse, process_module  # noqa: E402
from mirror import turn  # noqa: E402

def frame(k, W, body, seabed=False):
    waves = ' '.join(f'Q{x+10} {W-4} {x+20} {W} T{x+40} {W}' for x in range(0, 1000, 40))
    bed = f'<path d="M0 322 Q200 314 420 320 T1000 318 L1000 340 L0 340 Z" fill="#B7A88C"></path>' if seabed else ''
    return f'''<svg viewBox="0 0 1000 340" width="100%" height="100%" aria-hidden="true" style="position: absolute; inset: 0">
<defs>
<linearGradient id="sky{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9DAE3"></stop><stop offset="1" stop-color="#EEF3F2"></stop></linearGradient>
<linearGradient id="sea{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F93A6"></stop><stop offset="1" stop-color="#2F5468"></stop></linearGradient>
<pattern id="lt{k}" width="14" height="14" patternUnits="userSpaceOnUse"><path d="M0 0 L14 14 M14 0 L0 14 M0 0.5 H14" stroke="#0B2233" stroke-width="1.3" fill="none"></path></pattern>
<pattern id="rl{k}" width="10" height="8" patternUnits="userSpaceOnUse"><path d="M0 0.75 H10 M0 4 H10 M0.75 0 V8" stroke="#0B2233" stroke-opacity=".7" stroke-width="1.2" fill="none"></path></pattern>
<pattern id="pl{k}" width="64" height="14" patternUnits="userSpaceOnUse"><path d="M0 13.5 H64 M63.5 0 V14" stroke="#000" stroke-opacity=".18" stroke-width="1" fill="none"></path></pattern>
</defs>
<rect x="0" y="0" width="1000" height="{W}" fill="url(#sky{k})"></rect>
<path d="M0 60 Q60 52 120 58 Q170 48 230 56" fill="none" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="6" stroke-linecap="round"></path>
<path d="M640 30 Q700 22 760 28 Q800 20 860 27" fill="none" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="5" stroke-linecap="round"></path>
<rect x="0" y="{W}" width="1000" height="{340-W}" fill="url(#sea{k})"></rect>
{bed}
{body}
<rect x="0" y="{W}" width="1000" height="{340-W}" fill="#2F5468" opacity=".32"></rect>
<path d="M0 {W} {waves}" fill="none" stroke="#FFFFFF" stroke-opacity=".75" stroke-width="2"></path>
</svg>'''

def lattice(k, pts):
    """Tapered lattice tower: pts is a polygon 'x,y x,y ...'."""
    return (f'<polygon points="{pts}" fill="url(#lt{k})"></polygon>'
            f'<polygon points="{pts}" fill="none" stroke="#0B2233" stroke-width="3"></polygon>')

def rails(k, x1, x2, y):
    return f'<rect x="{x1}" y="{y-8}" width="{x2-x1}" height="8" fill="url(#rl{k})"></rect>'

def windows(x1, x2, ys, w=10, gap=6, fill="#1C3A4F"):
    out = []
    for y in ys:
        out += [f'<rect x="{x}" y="{y}" width="{w}" height="7" fill="{fill}"></rect>' for x in range(x1, x2 - w, w + gap)]
    return '<g>' + ''.join(out) + '</g>'

def helideck(x, y, w, k):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="6" fill="#4A5A66"></rect>'
            f'<path d="M{x+10} {y+6} L{x+w//2} {y+26} L{x+w-10} {y+6}" fill="none" stroke="#4A5A66" stroke-width="3"></path>'
            f'<text x="{x+w//2-6}" y="{y-2}" fill="#E2B13C" font-family="Archivo, sans-serif" font-weight="800" font-size="12">H</text>')

def crane(px, py, tx, ty, house=24, color="#E2B13C"):
    return (f'<rect x="{px-6}" y="{py}" width="12" height="40" fill="#4A5A66"></rect>'
            f'<rect x="{px-house//2}" y="{py-14}" width="{house}" height="16" fill="{color}" stroke="#0B2233" stroke-width="1.5"></rect>'
            f'<line x1="{px}" y1="{py-8}" x2="{tx}" y2="{ty}" stroke="#0B2233" stroke-width="5"></line>'
            f'<line x1="{px}" y1="{py-8}" x2="{tx}" y2="{ty}" stroke="{color}" stroke-width="2.5"></line>'
            f'<line x1="{tx}" y1="{ty}" x2="{tx}" y2="{ty+40}" stroke="#4A5A66" stroke-width="1.5"></line>')

def boats(xs, y, w=34, fill="#E07B2A"):
    from detail import lifeboat
    return ''.join(lifeboat(x, y - w * .4 + 12, w, davit=False) for x in xs)

def ship_hull(k, d, W):
    return (f'<path d="{d}" fill="#1C3A4F"></path>'
            f'<clipPath id="hc{k}"><path d="{d}"></path></clipPath>'
            f'<g clip-path="url(#hc{k})"><rect x="0" y="{W}" width="1000" height="{340-W}" fill="#7A2E1F"></rect>'
            f'<rect x="0" y="0" width="1000" height="340" fill="url(#pl{k})"></rect><rect x="0" y="{W-5}" width="1000" height="5" fill="#E9E4D6"></rect></g>')

# ---------- Jack-up rig ----------
k = 'jku'
legs = ''
for x, shade in ((300, 1), (560, 1)):   # the two legs aft stand side by side, the third in the bow
    legs += f'<g opacity="{shade}">' + lattice(k, f'{x},40 {x+34},40 {x+34},318 {x},318') + f'<path d="M{x-14} 318 L{x+48} 318 L{x+34} 330 L{x} 330 Z" fill="#4A5A66"></path></g>'
jackup = frame(k, 250, f'''
{legs}
<rect x="250" y="170" width="520" height="38" fill="#D9D2C3" stroke="#0B2233" stroke-width="2"></rect>
<rect x="250" y="190" width="520" height="18" fill="#8E9CA5"></rect>
{jackhouse(290, 140, 54, 76)}{jackhouse(550, 140, 54, 76)}
<rect x="148" y="152" width="170" height="20" fill="#E2B13C" stroke="#0B2233" stroke-width="2"></rect>
<line x1="210" y1="172" x2="210" y2="320" stroke="#4A5A66" stroke-width="4"></line>
{lattice(k, '176,138 244,138 222,34 198,34')}
<rect x="156" y="136" width="110" height="10" fill="#B8441A" stroke="#0B2233" stroke-width="2"></rect>
<rect x="186" y="78" width="50" height="5" fill="#B8441A"></rect>
<rect x="198" y="26" width="24" height="10" fill="#4A5A66"></rect>
<path d="M196 28 L210 8 L224 28" fill="none" stroke="#0B2233" stroke-width="3"></path>
<rect x="380" y="150" width="140" height="20" fill="#C6BFAF" stroke="#0B2233" stroke-width="1.5"></rect>
<g fill="#E9E4D6" stroke="#4A5A66"><circle cx="396" cy="160" r="7"></circle><circle cx="412" cy="160" r="7"></circle><circle cx="428" cy="160" r="7"></circle></g>
{crane(470, 130, 400, 66)}
<rect x="610" y="108" width="140" height="62" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
{windows(618, 746, [118, 134, 150])}
{rails(k, 610, 750, 108)}
{boats([618, 660], 162)}
{helideck(746, 102, 110, k)}
''', seabed=True)

# ---------- Drill ship ----------
k = 'dsh'
W = 232
hull = 'M40 150 L880 150 L880 138 L958 134 Q972 200 955 232 Q990 252 968 276 Q935 292 880 288 L130 288 Q86 284 74 256 L40 210 Z'
drillship = frame(k, W, f'''
{ship_hull(k, hull, W)}
{rails(k, 40, 820, 150)}
<rect x="96" y="96" width="80" height="54" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
{windows(102, 172, [106, 122])}
<rect x="120" y="70" width="30" height="26" fill="#0B2233"></rect>
<rect x="440" y="124" width="130" height="20" fill="#E2B13C" stroke="#0B2233" stroke-width="2"></rect>
{lattice(k, '462,124 548,124 522,14 488,14')}
<rect x="490" y="6" width="30" height="10" fill="#4A5A66"></rect>
<rect x="476" y="70" width="58" height="5" fill="#B8441A"></rect>
<g stroke="#8E9CA5" stroke-width="6"><line x1="600" y1="130" x2="790" y2="130"></line><line x1="600" y1="138" x2="790" y2="138"></line><line x1="600" y1="146" x2="790" y2="146"></line></g>
<g stroke="#4A5A66" stroke-width="3"><line x1="600" y1="122" x2="600" y2="150"></line><line x1="700" y1="122" x2="700" y2="150"></line><line x1="790" y1="122" x2="790" y2="150"></line></g>
{crane(300, 110, 220, 40)}
<rect x="820" y="72" width="110" height="78" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
{windows(828, 926, [84, 102, 120])}
{boats([828, 870], 140)}
{helideck(840, 60, 120, k)}
<line x1="505" y1="150" x2="505" y2="330" stroke="#4A5A66" stroke-width="5"></line>
''')

# ---------- Semi-submersible drilling unit ----------
k = 'ssb'
semisub = frame(k, 228, f'''
<rect x="150" y="268" width="700" height="34" rx="16" fill="#E2B13C" stroke="#0B2233" stroke-width="2"></rect>
<rect x="116" y="262" width="44" height="44" rx="10" fill="#D49A2A" stroke="#0B2233" stroke-width="2"></rect>
<rect x="216" y="140" width="80" height="132" rx="12" fill="#E2B13C" stroke="#0B2233" stroke-width="2"></rect>
<rect x="704" y="140" width="80" height="132" rx="12" fill="#E2B13C" stroke="#0B2233" stroke-width="2"></rect>
<rect x="208" y="222" width="96" height="26" rx="8" fill="#D49A2A" stroke="#0B2233" stroke-width="2"></rect>
<rect x="696" y="222" width="96" height="26" rx="8" fill="#D49A2A" stroke="#0B2233" stroke-width="2"></rect>
<rect x="296" y="210" width="408" height="12" fill="#C9A34E" stroke="#0B2233" stroke-width="1.5"></rect>
<g stroke="#C9A34E" stroke-width="9"><line x1="296" y1="150" x2="500" y2="212"></line><line x1="704" y1="150" x2="500" y2="212"></line></g>
<g stroke="#0B2233" stroke-width="1.5" fill="none"><line x1="296" y1="145" x2="500" y2="207"></line><line x1="296" y1="155" x2="500" y2="217"></line><line x1="704" y1="145" x2="500" y2="207"></line><line x1="704" y1="155" x2="500" y2="217"></line></g>
<g fill="#4A5A66"><path d="M196 176 L214 170 L214 196 L196 190 Z"></path><path d="M804 176 L786 170 L786 196 L804 190 Z"></path></g>
<rect x="180" y="98" width="640" height="44" fill="#8E9CA5" stroke="#0B2233" stroke-width="2"></rect>
<rect x="180" y="98" width="640" height="10" fill="#C6BFAF"></rect>
<g fill="#0B2233"><rect x="178" y="118" width="26" height="22"></rect><rect x="796" y="118" width="26" height="22"></rect></g>
<rect x="430" y="90" width="140" height="10" fill="#B8441A" stroke="#0B2233" stroke-width="2"></rect>
{lattice(k, '456,90 544,90 516,4 484,4')}
{crane(240, 84, 150, 20)}
{crane(760, 84, 860, 24)}
<rect x="584" y="60" width="96" height="38" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
{windows(592, 676, [66])}
{boats([700, 740], 82)}
{boats([640], 82, 30, "#B8441A")}
{rails(k, 180, 420, 98)}
<line x1="500" y1="142" x2="500" y2="330" stroke="#4A5A66" stroke-width="4"></line>
''')

# ---------- Semi-submersible crane vessel ----------
k = 'scv'
cranevessel = frame(k, 226, f'''
<rect x="110" y="270" width="780" height="34" rx="16" fill="#B8441A" stroke="#0B2233" stroke-width="2"></rect>
<g fill="#B8441A" stroke="#0B2233" stroke-width="2"><rect x="150" y="170" width="90" height="104" rx="10"></rect><rect x="460" y="170" width="80" height="104" rx="10"></rect><rect x="760" y="170" width="90" height="104" rx="10"></rect></g>
<rect x="120" y="132" width="760" height="44" fill="#F3F0E8" stroke="#0B2233" stroke-width="2"></rect>
<rect x="120" y="160" width="760" height="16" fill="#B8441A"></rect>
{lattice(k, '196,132 236,132 232,8 200,8')}
<rect x="190" y="2" width="52" height="8" fill="#4A5A66"></rect>
<rect x="270" y="88" width="130" height="44" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
{windows(276, 396, [96, 112])}
{helideck(262, 82, 92, k)}
{boats([300, 340], 124)}
<g stroke="#8E9CA5" stroke-width="5"><line x1="420" y1="116" x2="560" y2="116"></line><line x1="420" y1="123" x2="560" y2="123"></line><line x1="420" y1="130" x2="560" y2="130"></line></g>
<rect x="610" y="94" width="80" height="38" fill="#F3F0E8" stroke="#0B2233" stroke-width="2"></rect>
<text x="624" y="120" fill="#B8441A" font-family="Archivo, sans-serif" font-weight="800" font-size="14">3000t</text>
<line x1="650" y1="96" x2="560" y2="6" stroke="#0B2233" stroke-width="7"></line>
<line x1="650" y1="96" x2="560" y2="6" stroke="#B8441A" stroke-width="3"></line>
<rect x="760" y="84" width="96" height="48" fill="#F3F0E8" stroke="#0B2233" stroke-width="2"></rect>
<text x="776" y="114" fill="#B8441A" font-family="Archivo, sans-serif" font-weight="800" font-size="15">4000t</text>
<path d="M772 84 L808 50 L844 84" fill="none" stroke="#0B2233" stroke-width="4"></path>
<line x1="808" y1="84" x2="930" y2="4" stroke="#0B2233" stroke-width="8"></line>
<line x1="808" y1="84" x2="930" y2="4" stroke="#B8441A" stroke-width="3.5"></line>
<line x1="930" y1="4" x2="930" y2="60" stroke="#4A5A66" stroke-width="2"></line>
<line x1="808" y1="50" x2="930" y2="4" stroke="#0B2233" stroke-width="1.5"></line>
<rect x="520" y="234" width="300" height="18" fill="#4A5A66" stroke="#0B2233" stroke-width="2"></rect>
<rect x="560" y="218" width="80" height="16" fill="#C6BFAF"></rect><rect x="660" y="222" width="60" height="12" fill="#C6BFAF"></rect>
<path d="M850 230 L960 230 Q968 244 956 254 L858 254 Z" fill="#1C3A4F"></path>
<rect x="870" y="214" width="34" height="16" fill="#F3F0E8"></rect><rect x="896" y="206" width="10" height="10" fill="#0B2233"></rect>
''')

# ---------- FPSO with shuttle tanker ----------
k = 'fps'
W = 222
fhull = 'M40 140 L700 140 L700 214 Q702 252 670 268 L110 268 Q70 266 54 232 Q40 196 40 140 Z'
shull = 'M790 176 L990 176 L990 220 Q990 250 960 256 L820 256 Q796 252 790 230 Z'
# drawn with the bow on the left and then turned round, so that she looks to the right like every other ship
fpso = turn(frame(k, W, f'''
<g stroke="#4A5A66" stroke-width="2.5" fill="none"><path d="M120 250 Q100 300 40 334"></path><path d="M124 250 Q130 300 170 334"></path><path d="M118 250 Q80 290 0 320"></path></g>
{ship_hull(k, fhull, W)}
{ship_hull(k + 'b', shull, W)}
<rect x="104" y="120" width="40" height="20" fill="#4A5A66" stroke="#0B2233" stroke-width="2"></rect>
<rect x="110" y="140" width="28" height="110" fill="#8E9CA5" opacity=".7"></rect>
<line x1="124" y1="120" x2="124" y2="96" stroke="#0B2233" stroke-width="3"></line>
{lattice(k, '196,140 214,140 152,20 138,24')}
<path d="M145 20 Q154 4 142 -2 Q138 8 130 2 Q130 16 140 22 Z" fill="#E07B2A"></path>
{process_module(270, 104, 70, 36, 0)}{process_module(346, 92, 60, 48, 1)}{process_module(412, 106, 70, 34, 0)}{process_module(488, 96, 70, 44, 1)}
<g stroke="#E2B13C" stroke-width="3" fill="none"><path d="M270 128 H558"></path><path d="M306 106 V92 H520 V100"></path></g>
<rect x="580" y="72" width="100" height="68" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
{windows(586, 676, [82, 98, 114])}
{helideck(586, 64, 96, k)}
{boats([590, 632], 130)}
<path d="M700 160 Q752 226 800 178" fill="none" stroke="#0B2233" stroke-width="5"></path>
<path d="M700 160 Q752 226 800 178" fill="none" stroke="#E07B2A" stroke-width="2"></path>
<rect x="930" y="132" width="52" height="44" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
{windows(936, 978, [140, 154])}
<rect x="944" y="116" width="18" height="16" fill="#0B2233"></rect>
<line x1="800" y1="170" x2="920" y2="170" stroke="#4A5A66" stroke-width="3"></line>
'''))

# ---------- Pipelay vessel (reel-lay / J-lay) ----------
k = 'ply'
W = 232
phull = 'M40 150 L880 150 L880 138 L958 134 Q972 200 955 232 Q990 252 968 276 Q935 292 880 288 L130 288 Q86 284 74 256 L40 210 Z'
pipelay = frame(k, W, f'''
<line x1="106" y1="150" x2="70" y2="336" stroke="#4A5A66" stroke-width="5"></line>
{ship_hull(k, phull, W)}
{rails(k, 40, 760, 150)}
{lattice(k, '80,150 130,150 160,6 128,0')}
<circle cx="148" cy="18" r="18" fill="none" stroke="#0B2233" stroke-width="5"></circle>
<g><circle cx="250" cy="102" r="44" fill="#C9A34E" stroke="#0B2233" stroke-width="4"></circle><circle cx="250" cy="102" r="30" fill="none" stroke="#8C6E2A" stroke-width="3"></circle><circle cx="250" cy="102" r="8" fill="#0B2233"></circle>
<circle cx="360" cy="102" r="44" fill="#C9A34E" stroke="#0B2233" stroke-width="4"></circle><circle cx="360" cy="102" r="30" fill="none" stroke="#8C6E2A" stroke-width="3"></circle><circle cx="360" cy="102" r="8" fill="#0B2233"></circle></g>
<g fill="#4A5A66"><path d="M222 150 L250 102 L278 150 Z"></path><path d="M332 150 L360 102 L388 150 Z"></path></g>
<g stroke="#8E9CA5" stroke-width="6"><line x1="470" y1="128" x2="690" y2="128"></line><line x1="470" y1="136" x2="690" y2="136"></line><line x1="470" y1="144" x2="690" y2="144"></line></g>
<g stroke="#4A5A66" stroke-width="3"><line x1="470" y1="120" x2="470" y2="150"></line><line x1="580" y1="120" x2="580" y2="150"></line><line x1="690" y1="120" x2="690" y2="150"></line></g>
{crane(720, 110, 830, 30, 30)}
<rect x="780" y="70" width="140" height="80" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
{windows(788, 916, [82, 100, 118])}
{boats([790, 834], 140)}
{helideck(860, 60, 110, k)}
''')

OFFSHORE_SVGS = {'jackup': jackup, 'drillship': drillship, 'semisub': semisub, 'cranevessel': cranevessel, 'fpso': fpso, 'pipelay': pipelay}
