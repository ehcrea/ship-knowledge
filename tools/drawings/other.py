"""Builds the remaining Chapter 3 vessel drawings (1000x340) as SVG strings."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, _HERE)
from offshore import frame, lattice, rails, windows, crane, boats  # noqa: E402
from cargo import hull, cut, prop, rudder, house, funnel, mast, anchor, windlass, engine, freefall  # noqa: E402
from detail import diesel, winch, genset, motor, pump, gas_turbine, batteries, console  # noqa: E402

STK = 'stroke="#0B2233"'


def masked(k, W, d, body, seabed=False):
    svg = frame(k, W, body, seabed)
    m = f'mask="url(#wm{k})"'
    svg = svg.replace(f'<rect x="0" y="{W}" width="1000" height="{340-W}" fill="#2F5468" opacity=".32"></rect>',
                      f'<rect x="0" y="{W}" width="1000" height="{340-W}" fill="#2F5468" opacity=".32" {m}></rect>')
    svg = svg.replace(f'<path d="M0 {W} Q', f'<path {m} d="M0 {W} Q')
    svg = svg.replace('</defs>', f'<mask id="wm{k}"><rect x="0" y="0" width="1000" height="340" fill="#FFFFFF"></rect><path d="{d}" fill="#000000"></path></mask></defs>', 1)
    assert svg.count(m) == 2, k
    return svg


def portholes(x1, x2, y, gap=18, r=3):
    return '<g fill="#1C3A4F">' + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}"></circle>' for x in range(x1, x2, gap)) + '</g>'


def balconies(x1, x2, y, w=14, gap=4):
    return '<g>' + ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="9" fill="#2F5468"></rect><rect x="{x}" y="{y+6}" width="{w}" height="3" fill="#C9D3DA"></rect>' for x in range(x1, x2 - w, w + gap)) + '</g>'


def tbox(x, y, w, h, fill='#F3F0E8', sw=1.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {STK} stroke-width="{sw}"></rect>'


# ---------- Cruise ship ----------
k = 'crs'
W = 244
d = ('M40 172 L900 172 Q940 172 958 192 Q966 232 952 254 Q984 264 962 284 Q925 296 866 294 '
     'L160 294 Q114 292 100 270 L52 248 Q38 222 40 172 Z')
cruise = masked(k, W, d, f'''
{hull(k, d, W, top='#F3F0E8', bottom='#7A2E1F', boot='#2F5468')}
<path d="M40 204 L958 204" stroke="#2F5468" stroke-width="4" clip-path="url(#hc{k})"></path>
{portholes(120, 900, 188)}{portholes(130, 880, 222)}
{tbox(56, 120, 860, 52)}
{tbox(70, 72, 820, 48)}
{tbox(120, 46, 700, 26)}
{balconies(240, 880, 80)}{balconies(240, 880, 100)}
<rect x="60" y="126" width="150" height="40" fill="#2F5468"></rect>
<g stroke="#C9D3DA" stroke-width="2">''' + ''.join(f'<line x1="{x}" y1="126" x2="{x}" y2="166"></line>' for x in range(78, 210, 18)) + f'''</g>
<rect x="76" y="78" width="150" height="10" fill="#2F5468"></rect><rect x="76" y="98" width="150" height="10" fill="#2F5468"></rect>
{boats(range(236, 780, 46), 150, 40)}
<rect x="230" y="144" width="560" height="4" fill="#4A5A66"></rect>
<rect x="430" y="40" width="130" height="8" rx="3" fill="#5FA8C8"></rect>
<g stroke="#4A5A66" stroke-width="1.5">''' + ''.join(f'<line x1="{x}" y1="38" x2="{x}" y2="46"></line>' for x in range(124, 820, 12)) + f'''</g>
<path d="M190 46 L198 6 L250 6 L258 46 Z" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<rect x="196" y="14" width="56" height="10" fill="#2F5468"></rect>
<rect x="200" y="0" width="46" height="6" fill="#0B2233"></rect>
<rect x="800" y="54" width="110" height="20" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
<rect x="808" y="58" width="94" height="10" fill="#0B2233"></rect>
<rect x="790" y="52" width="130" height="5" fill="#4A5A66"></rect>
{mast(850, 14, 52)}
<circle cx="850" cy="18" r="7" fill="#F3F0E8" {STK} stroke-width="1"></circle>
<path d="M470 256 L540 252 L540 262 L478 262 Z" fill="#4A5A66" {STK} stroke-width="1"></path>
<rect x="892" y="248" width="30" height="14" rx="7" fill="#4A5A66" {STK} stroke-width="1"></rect>
{anchor(930, 196)}
{prop(118, 276)}{rudder(72, 254, 40)}
''')

# ---------- Cattle ship ----------
k = 'ctl'
W = 232
d = ('M40 150 L860 150 L860 140 L948 136 Q962 200 948 232 Q985 250 965 274 Q930 292 870 290 '
     'L170 290 Q130 288 120 262 L62 232 Q44 200 40 150 Z')


def sheep(x, y):
    return (f'<ellipse cx="{x}" cy="{y}" rx="7" ry="5" fill="#F3F0E8" stroke="#4A5A66" stroke-width=".8"></ellipse>'
            f'<circle cx="{x+7}" cy="{y-2}" r="2.6" fill="#0B2233"></circle>'
            f'<g stroke="#0B2233" stroke-width="1.2"><line x1="{x-4}" y1="{y+4}" x2="{x-4}" y2="{y+8}"></line><line x1="{x+4}" y1="{y+4}" x2="{x+4}" y2="{y+8}"></line></g>')


pens = ''
for y in (74, 104, 134):
    pens += ''.join(sheep(x, y) for x in range(140, 760, 26))
for y in (174, 204, 234, 262):
    pens += ''.join(sheep(x, y) for x in range(150, 700, 26))
cattle = masked(k, W, d, f'''
{hull(k, d, W, top='#C9D3DA', bottom='#B8441A', boot='#1C3A4F')}
{tbox(120, 56, 660, 94, '#EDE6D6')}
<g fill="#4A5A66"><rect x="120" y="86" width="660" height="3"></rect><rect x="120" y="116" width="660" height="3"></rect></g>
<g stroke="#8E9CA5" stroke-width="1.5">''' + ''.join(f'<line x1="{x}" y1="56" x2="{x}" y2="150"></line>' for x in range(130, 780, 30)) + f'''</g>
{cut(k, 120, 156, 720, 130)}
<g fill="#4A5A66"><rect x="120" y="186" width="590" height="3"></rect><rect x="120" y="216" width="590" height="3"></rect><rect x="120" y="246" width="590" height="3"></rect></g>
{pens}
<rect x="130" y="274" width="570" height="6" fill="#4A5A66"></rect>
<g fill="#8E9CA5">''' + ''.join(f'<circle cx="{x}" cy="277" r="3"></circle>' for x in range(140, 700, 24)) + f'''</g>
<g fill="#C9A34E" {STK} stroke-width="1.5"><rect x="722" y="160" width="40" height="120" rx="14"></rect><rect x="774" y="160" width="40" height="120" rx="14"></rect></g>
<g fill="#C6BFAF" {STK} stroke-width="1"><rect x="190" y="40" width="30" height="16"></rect><rect x="370" y="40" width="30" height="16"></rect><rect x="550" y="40" width="30" height="16"></rect><rect x="700" y="40" width="30" height="16"></rect></g>
<g stroke="#4A5A66" stroke-width="1">''' + ''.join(f'<line x1="{x+3}" y1="{y}" x2="{x+27}" y2="{y}"></line>' for x in (190, 370, 550, 700) for y in (45, 50)) + f'''</g>
{engine(70, 228)}
{funnel(76, 30, 92, 150)}
{house(790, 96, 36, 150, [64, 82, 100, 118])}
{mast(866, 6, 36)}
{boats([800, 838], 140)}
{windlass(892, 140)}{anchor(924, 160)}
{prop(118, 268)}{rudder(72, 244, 44)}
''')

# ---------- Sailing yacht ----------
k = 'yht'
W = 258
d = 'M140 222 L860 214 Q884 214 892 218 L866 262 Q720 282 420 280 Q250 278 164 254 Z'
yacht = masked(k, W, d, f'''
<path d="M470 276 L540 276 L524 318 L488 318 Z" fill="#1C3A4F" {STK} stroke-width="1.5"></path>
<ellipse cx="506" cy="320" rx="38" ry="9" fill="#4A5A66" {STK} stroke-width="1.5"></ellipse>
<path d="M226 266 L252 266 L248 318 L230 316 Z" fill="#1C3A4F" {STK} stroke-width="1.5"></path>
{hull(k, d, W, top='#1C3A4F', bottom='#7A2E1F', boot='#F3F0E8')}
{cut(k, 300, 228, 330, 50)}
{diesel(320, 242, 40, 24, 'left')}
<line x1="318" y1="260" x2="286" y2="276" stroke="#4A5A66" stroke-width="3"></line>
<rect x="380" y="256" width="90" height="10" rx="3" fill="#C9A34E"></rect>
<rect x="490" y="244" width="40" height="22" fill="#8B5E3C"></rect>
<rect x="556" y="254" width="66" height="10" rx="3" fill="#C9A34E"></rect>
<g stroke="#4A5A66" stroke-width="1.5"><line x1="500" y1="8" x2="878" y2="214"></line><line x1="500" y1="8" x2="150" y2="222"></line></g>
<polygon points="497,16 497,196 306,204" fill="#F3F0E8" {STK} stroke-width="1.5"></polygon>
<g stroke="#C9D3DA" stroke-width="1"><line x1="497" y1="60" x2="460" y2="198"></line><line x1="497" y1="110" x2="400" y2="200"></line><line x1="497" y1="156" x2="350" y2="202"></line></g>
<polygon points="506,22 850,210 548,206" fill="#EDE6D6" {STK} stroke-width="1.5"></polygon>
<rect x="497" y="8" width="7" height="212" fill="#C6BFAF" {STK} stroke-width="1"></rect>
<line x1="500" y1="200" x2="300" y2="206" stroke="#0B2233" stroke-width="5"></line>
<path d="M420 216 L428 202 L634 200 L646 214 Z" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<g fill="#1C3A4F"><rect x="450" y="206" width="30" height="5"></rect><rect x="500" y="206" width="30" height="5"></rect><rect x="560" y="205" width="40" height="5"></rect></g>
<circle cx="292" cy="210" r="11" fill="none" stroke="#0B2233" stroke-width="2.5"></circle>
<line x1="292" y1="210" x2="292" y2="222" stroke="#0B2233" stroke-width="2"></line>
<g stroke="#8E9CA5" stroke-width="1.5" fill="none"><path d="M150 214 L420 210 M646 208 L880 206"></path></g>
{prop(282, 284, .55)}
''')

# ---------- Seagoing / escort tug ----------
k = 'tug'
W = 236
d = ('M120 196 L640 196 Q700 172 862 150 L874 150 Q892 222 862 262 Q822 292 700 292 '
     'L250 292 Q172 290 142 262 Q118 236 120 196 Z')
tug = masked(k, W, d, f'''
<path d="M400 184 Q260 186 150 190 Q60 210 0 262" fill="none" stroke="#C9A34E" stroke-width="4"></path>
<path d="M610 290 L760 290 L740 324 L640 322 Z" fill="#1C3A4F" {STK} stroke-width="1.5"></path>
<g fill="#4A5A66" {STK} stroke-width="1.5"><rect x="214" y="290" width="12" height="16"></rect><rect x="196" y="304" width="48" height="16" rx="7"></rect></g>
{hull(k, d, W, top='#1C3A4F', bottom='#7A2E1F')}
<path d="M120 200 L640 200 Q700 176 864 154" fill="none" stroke="#0B2233" stroke-width="12"></path>
<rect x="846" y="146" width="34" height="66" rx="12" fill="#0B2233"></rect>
{cut(k, 300, 212, 260, 74)}
{engine(330, 236)}{engine(450, 236)}
<rect x="520" y="130" width="200" height="56" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
{windows(528, 716, [146, 164])}
<rect x="560" y="96" width="140" height="34" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
<rect x="566" y="74" width="128" height="26" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
<rect x="572" y="80" width="116" height="14" fill="#0B2233"></rect>
<rect x="556" y="70" width="148" height="6" fill="#4A5A66"></rect>
<rect x="476" y="94" width="14" height="92" fill="#1C3A4F" {STK} stroke-width="1"></rect><rect x="494" y="94" width="14" height="92" fill="#1C3A4F" {STK} stroke-width="1"></rect>
<rect x="474" y="104" width="36" height="8" fill="#B8441A"></rect>
<line x1="630" y1="70" x2="630" y2="22" stroke="#0B2233" stroke-width="4"></line>
<rect x="604" y="40" width="52" height="8" fill="#4A5A66"></rect>
<g stroke="#B8441A" stroke-width="5" stroke-linecap="round"><line x1="610" y1="38" x2="590" y2="26"></line><line x1="650" y1="38" x2="672" y2="26"></line></g>
{winch(382, 158, 88, 38, 2, '#C9A34E')}
<path d="M232 196 L240 146 L280 146 L288 196" fill="none" stroke="#E2B13C" stroke-width="6"></path>
<rect x="150" y="186" width="18" height="10" fill="#4A5A66"></rect>
''')

# ---------- Icebreaker ----------
k = 'ice'
W = 232
d = ('M60 150 L800 150 L960 142 Q940 192 880 232 Q846 264 800 286 L170 288 '
     'Q120 286 100 262 L60 232 Q46 200 60 150 Z')
floes = ''.join(f'<path d="M{x} {y} l{w} -3 l6 6 l-{w+4} 4 Z" fill="#F3F0E8" stroke="#C9D3DA" stroke-width="1"></path>'
                for x, y, w in ((0, 232, 46), (70, 236, 30), (880, 236, 40), (930, 228, 60), (820, 246, 26), (960, 246, 36), (20, 246, 26)))
ice = masked(k, W, d, f'''
{hull(k, d, W, top='#B8441A', bottom='#7A2E1F', boot='#0B2233')}
<g clip-path="url(#hc{k})"><rect x="0" y="206" width="1000" height="44" fill="#8E9CA5" opacity=".9"></rect>
<g stroke="#4A5A66" stroke-width="1">''' + ''.join(f'<line x1="{x}" y1="206" x2="{x}" y2="250"></line>' for x in range(80, 960, 40)) + f'''</g></g>
{cut(k, 300, 160, 200, 120)}
{genset(306, 182, 92, 48)}{genset(402, 182, 92, 48)}{motor(352, 244, 86, 28)}
<rect x="52" y="160" width="22" height="40" rx="10" fill="#0B2233"></rect>
{tbox(520, 70, 250, 80)}
{windows(530, 766, [104, 122])}
<rect x="540" y="44" width="200" height="26" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
<rect x="546" y="50" width="188" height="12" fill="#0B2233"></rect>
<rect x="526" y="40" width="228" height="6" fill="#4A5A66"></rect>
{mast(700, 6, 40)}
<path d="M440 150 L450 70 L500 70 L508 150 Z" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<rect x="448" y="80" width="56" height="12" fill="#E2B13C"></rect>
{tbox(250, 104, 130, 46, '#F3F0E8')}
<rect x="70" y="132" width="176" height="6" fill="#4A5A66"></rect>
<g stroke="#4A5A66" stroke-width="3"><line x1="90" y1="138" x2="90" y2="150"></line><line x1="230" y1="138" x2="230" y2="150"></line></g>
<text x="150" y="128" fill="#E2B13C" font-family="Archivo, sans-serif" font-weight="800" font-size="12">H</text>
{crane(400, 112, 330, 60, 22)}
{boats([560, 610, 660], 142)}
{floes}
{prop(140, 270)}{rudder(80, 248, 40)}
''')

# ---------- Trailing suction hopper dredger ----------
k = 'dre'
W = 226
d = ('M40 150 L860 150 L860 140 L948 136 Q962 196 948 228 Q985 246 965 272 Q930 290 870 288 '
     'L170 288 Q130 286 120 262 L62 230 Q44 200 40 150 Z')
dredger = masked(k, W, d, f'''
{hull(k, d, W, top='#B8441A', bottom='#7A2E1F', boot='#0B2233')}
{cut(k, 70, 156, 690, 130)}
<rect x="300" y="160" width="440" height="122" fill="#9FC1CF"></rect>
<path d="M300 200 Q420 186 520 204 T740 196 L740 282 L300 282 Z" fill="#C9A34E"></path>
<rect x="514" y="160" width="12" height="122" fill="#4A5A66"></rect>
<g fill="#0B2233">''' + ''.join(f'<rect x="{x}" y="280" width="34" height="6"></rect>' for x in range(320, 720, 60)) + f'''</g>
<line x1="270" y1="214" x2="270" y2="160" stroke="#4A5A66" stroke-width="6"></line>
{pump(230, 196, 60, 84)}
{engine(110, 228)}
<g stroke="#4A5A66" stroke-width="7" fill="none" stroke-linecap="round"><path d="M640 186 L470 214 L300 318"></path></g>
<g stroke="#E2B13C" stroke-width="3" fill="none"><path d="M640 186 L470 214 L300 318"></path></g>
<path d="M270 314 L320 312 L330 326 L262 328 Z" fill="#E2B13C" {STK} stroke-width="1.5"></path>
<g fill="none" stroke="#E2B13C" stroke-width="6">
<path d="M620 150 L632 100 L660 100 L668 150"></path><path d="M452 150 L462 104 L488 104 L496 150"></path><path d="M290 150 L300 108 L326 108 L334 150"></path></g>
<g stroke="#4A5A66" stroke-width="2"><line x1="646" y1="100" x2="640" y2="186"></line><line x1="475" y1="104" x2="470" y2="214"></line></g>
<rect x="684" y="96" width="18" height="54" rx="6" fill="#8E9CA5" {STK} stroke-width="1.5"></rect>
<rect x="690" y="84" width="6" height="14" fill="#4A5A66"></rect>
{funnel(84, 34, 82, 150)}
{house(760, 110, 46, 150, [74, 92, 110, 128])}
{mast(860, 10, 46)}
{boats([770, 812], 140)}
<path d="M900 140 L912 112 L926 112" fill="none" stroke="#4A5A66" stroke-width="7"></path>
<path d="M928 108 Q968 40 1000 30" fill="none" stroke="#8B7B66" stroke-width="6" stroke-dasharray="3 6" stroke-linecap="round"></path>
{prop(118, 266)}{rudder(72, 242, 44)}
''', seabed=True)

# ---------- Cable laying ship ----------
k = 'cbl'
W = 230
d = ('M50 150 L860 150 L860 140 L948 136 Q962 198 948 230 Q985 248 965 274 Q930 292 870 290 '
     'L180 290 Q140 288 128 262 L70 232 Q48 200 50 150 Z')
coils = ''
for x in (340, 520):
    coils += f'<rect x="{x}" y="166" width="150" height="114" rx="4" fill="#EDE6D6" stroke="#4A5A66" stroke-width="2"></rect>'
    coils += '<g stroke="#2F5468" stroke-width="3">' + ''.join(f'<line x1="{x+6}" y1="{y}" x2="{x+144}" y2="{y}"></line>' for y in range(212, 280, 6)) + '</g>'
    coils += f'<path d="M{x+60} 280 L{x+75} 180 L{x+90} 280 Z" fill="#8E9CA5"></path>'
cable = masked(k, W, d, f'''
<path d="M60 162 Q52 270 0 322" fill="none" stroke="#0B2233" stroke-width="5"></path>
{hull(k, d, W, top='#F3F0E8', bottom='#7A2E1F', boot='#1C3A4F')}
<path d="M50 172 L948 168" stroke="#2F5468" stroke-width="5" clip-path="url(#hc{k})"></path>
{cut(k, 330, 160, 350, 126)}
{coils}
<path d="M445 212 Q470 150 430 140 L300 140 L150 140 L66 142" fill="none" stroke="#0B2233" stroke-width="4"></path>
<rect x="160" y="124" width="130" height="26" fill="#4A5A66" {STK} stroke-width="1.5"></rect>
<g fill="#8E9CA5">''' + ''.join(f'<circle cx="{x}" cy="137" r="7"></circle>' for x in range(172, 290, 18)) + f'''</g>
<circle cx="64" cy="146" r="24" fill="none" stroke="#E2B13C" stroke-width="7"></circle>
<circle cx="64" cy="146" r="5" fill="#0B2233"></circle>
<path d="M62 150 L84 54 L122 54 L106 150" fill="none" stroke="#E2B13C" stroke-width="6"></path>
{tbox(300, 104, 90, 46)}
<g fill="#1C3A4F"><rect x="310" y="114" width="16" height="10"></rect><rect x="334" y="114" width="16" height="10"></rect><rect x="358" y="114" width="16" height="10"></rect></g>
{crane(620, 110, 560, 60, 22)}
{house(720, 140, 50, 150, [76, 94, 112, 130])}
{mast(800, 8, 50)}
<g fill="#F3F0E8" {STK} stroke-width="1"><circle cx="780" cy="30" r="8"></circle><circle cx="822" cy="30" r="8"></circle></g>
{boats([730, 774], 140)}
<circle cx="950" cy="132" r="12" fill="none" stroke="#4A5A66" stroke-width="5"></circle>
<rect x="878" y="252" width="34" height="14" rx="7" fill="#4A5A66" {STK} stroke-width="1"></rect>
<g fill="#4A5A66" {STK} stroke-width="1.5"><rect x="196" y="288" width="12" height="14"></rect><rect x="180" y="300" width="44" height="16" rx="7"></rect></g>
{prop(130, 270)}{rudder(84, 248, 40)}
''', seabed=True)

# ---------- Frigate ----------
k = 'frg'
W = 236
d = ('M40 160 L560 160 L560 150 Q790 146 974 126 Q948 186 924 236 Q912 268 896 282 Q880 290 840 290 '
     'L170 290 Q116 288 98 264 L52 234 Q38 202 40 160 Z')
frig = masked(k, W, d, f'''
{hull(k, d, W, top='#8E9CA5', bottom='#5A2A22', boot='#0B2233')}
<ellipse cx="884" cy="288" rx="30" ry="13" fill="#4A5A66" {STK} stroke-width="1.5"></ellipse>
{cut(k, 280, 196, 330, 90)}
{gas_turbine(292, 206, 136, 62)}{gas_turbine(458, 206, 136, 62)}
<rect x="440" y="196" width="6" height="90" fill="#4A5A66"></rect>
<g fill="#A9B5BD" {STK} stroke-width="1.5"><rect x="150" y="96" width="130" height="64"></rect><rect x="280" y="104" width="320" height="56"></rect><rect x="600" y="84" width="90" height="66"></rect></g>
<rect x="608" y="96" width="74" height="12" fill="#0B2233"></rect>
<g fill="none" stroke="#F3F0E8" stroke-width="2"><circle cx="96" cy="158" r="0"></circle><path d="M56 158 H146"></path></g>
<path d="M60 156 H146" stroke="#E2B13C" stroke-width="2" stroke-dasharray="6 4"></path>
<path d="M330 104 L338 58 L384 58 L392 104 Z" fill="#8E9CA5" {STK} stroke-width="1.5"></path>
<rect x="336" y="52" width="50" height="8" fill="#0B2233"></rect>
<path d="M506 104 L518 38 H542 L554 104 Z" fill="#A9B5BD" {STK} stroke-width="1.5"></path><path d="M530 38 V104" stroke="#0B2233" stroke-opacity=".25"></path>
<circle cx="530" cy="26" r="16" fill="#F3F0E8" {STK} stroke-width="1.5"></circle>
<rect x="500" y="46" width="60" height="6" fill="#4A5A66"></rect>
<line x1="530" y1="10" x2="530" y2="0" stroke="#0B2233" stroke-width="3"></line>
<rect x="640" y="62" width="10" height="22" fill="#4A5A66"></rect><rect x="620" y="58" width="50" height="6" fill="#0B2233"></rect>
<path d="M200 96 L200 84 Q212 72 224 84 L224 96 Z" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<line x1="224" y1="88" x2="240" y2="88" stroke="#0B2233" stroke-width="3"></line>
<g fill="#4A5A66" {STK} stroke-width="1"><rect x="700" y="146" width="56" height="10"></rect></g>
<g stroke="#8E9CA5" stroke-width="1">''' + ''.join(f'<line x1="{x}" y1="146" x2="{x}" y2="156"></line>' for x in range(708, 756, 8)) + f'''</g>
<path d="M786 154 L790 136 Q806 128 822 136 L826 152 Z" fill="#A9B5BD" {STK} stroke-width="1.5"></path>
<line x1="822" y1="140" x2="872" y2="132" stroke="#0B2233" stroke-width="4"></line>
<g fill="#C6BFAF" {STK} stroke-width="1"><rect x="420" y="146" width="40" height="10" rx="4"></rect></g>
{prop(126, 270)}{rudder(80, 248, 40)}
''')

# ---------- Submarine (diesel-electric) ----------
k = 'sub'
W = 110
d = 'M70 200 Q130 158 290 150 L800 148 Q930 150 954 198 Q940 246 820 254 L290 252 Q130 244 70 200 Z'
sub = masked(k, W, d, f'''
{hull(k, d, W, top='#1E2B33', bottom='#1E2B33', boot='#1E2B33')}
<path d="M40 200 L110 200" stroke="#1E2B33" stroke-width="10"></path>
<path d="M78 150 L100 150 L112 200 L100 250 L78 250 L90 200 Z" fill="#1E2B33" {STK} stroke-width="1.5"></path>
<path d="M60 196 L120 196 L120 204 L60 204 Z" fill="#4A5A66"></path>
{prop(44, 200, 1.1)}
{cut(k, 140, 162, 790, 84, '#EDE6D6')}
<g fill="#4A5A66">''' + ''.join(f'<rect x="{x}" y="162" width="4" height="84"></rect>' for x in (300, 490, 640, 790)) + f'''</g>
{motor(168, 198, 52, 28)}
{genset(228, 186, 66, 44)}
{batteries(310, 194, 172, 38)}
<line x1="551" y1="150" x2="551" y2="186" stroke="#4A5A66" stroke-width="5"></line>{console(560, 190, 64, 34)}{console(498, 196, 44, 28)}
<g fill="#C9A34E" {STK} stroke-width="1"><rect x="652" y="178" width="120" height="10"></rect><rect x="652" y="200" width="120" height="10"></rect><rect x="652" y="222" width="120" height="10"></rect></g>
<g fill="#F3F0E8">''' + ''.join(f'<rect x="{x}" y="{y-5}" width="14" height="6" rx="2"></rect>' for x in (654, 714) for y in (178, 200, 222)) + f'''</g>
<g stroke="#4A5A66" stroke-width="2">''' + ''.join(f'<line x1="{x}" y1="172" x2="{x}" y2="234"></line>' for x in (650, 712, 774)) + f'''</g>
<g fill="#5A6B5A" {STK} stroke-width="1"><rect x="806" y="186" width="96" height="10" rx="5"></rect><rect x="806" y="206" width="90" height="10" rx="5"></rect></g>
<path d="M520 150 L526 92 Q560 84 596 92 L608 150 Z" fill="#1E2B33" {STK} stroke-width="1.5"></path>
<path d="M546 121 Q550 113 566 113 L598 118 Q600 121 596 123 L556 126 Q547 126 546 121 Z" fill="#33434D" {STK} stroke-width="1.2"></path>
<rect x="548" y="34" width="6" height="58" fill="#4A5A66" {STK} stroke-width="1"></rect><rect x="546" y="28" width="10" height="8" fill="#0B2233"></rect>
<rect x="576" y="54" width="8" height="38" fill="#4A5A66" {STK} stroke-width="1"></rect><rect x="572" y="46" width="16" height="10" fill="#0B2233"></rect>
<path d="M580 104 Q700 116 816 118" fill="none" stroke="#FFFFFF" stroke-opacity=".5" stroke-width="2"></path>
<g fill="#0B2233"><circle cx="948" cy="188" r="4"></circle><circle cx="948" cy="208" r="4"></circle></g>
<path d="M904 174 Q950 186 950 200 Q950 214 904 226" fill="none" stroke="#8E9CA5" stroke-width="3" stroke-dasharray="4 3"></path>
''')

OTHER_SVGS = {'cruise': cruise, 'cattle': cattle, 'yacht': yacht, 'tug': tug, 'icebreaker': ice,
              'dredger': dredger, 'cableship': cable, 'frigate': frig, 'submarine': sub}

if __name__ == '__main__':
    html = ('<html><body style="margin:0;background:#F3F0E8;zoom:.75">'
            + ''.join(f'<div style="position:relative;width:1000px;height:340px;margin:0 0 8px">{v}'
                      '<svg viewBox="0 0 1000 340" style="position:absolute;inset:0;width:100%;height:100%">'
                      + ''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="340" stroke="#f0f" stroke-opacity=".25"></line><text x="{x+2}" y="10" font-size="9" fill="#f0f">{x}</text>' for x in range(0, 1000, 100))
                      + ''.join(f'<line x1="0" y1="{y}" x2="1000" y2="{y}" stroke="#f0f" stroke-opacity=".25"></line><text x="2" y="{y-2}" font-size="9" fill="#f0f">{y}</text>' for y in range(0, 340, 50))
                      + '</svg></div>' for v in OTHER_SVGS.values()) + '</body></html>')
    open(os.path.join(_HERE, 'out', 'other-preview.html'), 'w').write(html)
    print('ok')
