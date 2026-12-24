"""Builds the Chapter 3 cargo-ship drawings (1000x340) as SVG strings."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, _HERE)
from offshore import frame, lattice, rails, windows, crane, boats  # noqa: E402
from detail import diesel, pump, boiler, fridge_plant  # noqa: E402

STK = 'stroke="#0B2233"'


def hull(k, d, W, top='#1C3A4F', bottom='#7A2E1F', boot='#E9E4D6'):
    return (f'<path d="{d}" fill="{top}"></path>'
            f'<clipPath id="hc{k}"><path d="{d}"></path></clipPath>'
            f'<g clip-path="url(#hc{k})"><rect x="0" y="{W}" width="1000" height="{340-W}" fill="{bottom}"></rect>'
            f'<rect x="0" y="0" width="1000" height="340" fill="url(#pl{k})"></rect>'
            f'<rect x="0" y="{W-5}" width="1000" height="5" fill="{boot}"></rect></g>')


def masked(k, W, d, body):
    """frame() with the sea shading and wave line kept off the hull, so cutaways read clearly."""
    svg = frame(k, W, body)
    m = f'mask="url(#wm{k})"'
    svg = svg.replace(f'<rect x="0" y="{W}" width="1000" height="{340-W}" fill="#2F5468" opacity=".32"></rect>',
                      f'<rect x="0" y="{W}" width="1000" height="{340-W}" fill="#2F5468" opacity=".32" {m}></rect>')
    svg = svg.replace(f'<path d="M0 {W} Q', f'<path {m} d="M0 {W} Q')
    svg = svg.replace('</defs>', f'<mask id="wm{k}"><rect x="0" y="0" width="1000" height="340" fill="#FFFFFF"></rect><path d="{d}" fill="#000000"></path></mask></defs>', 1)
    assert svg.count(m) == 2, k
    return svg


def cut(k, x, y, w, h, fill='#EDE6D6'):
    """Cutaway panel, clipped to the hull, with a dashed edge."""
    return (f'<g clip-path="url(#hc{k})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"></rect></g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#0B2233" stroke-width="1.5" stroke-dasharray="5 4" clip-path="url(#hc{k})"></rect>')


def prop(cx, cy, s=1):
    return (f'<g fill="#C9A34E" {STK} stroke-width="1.5"><ellipse cx="{cx}" cy="{cy-13*s}" rx="{6*s}" ry="{13*s}"></ellipse>'
            f'<ellipse cx="{cx}" cy="{cy+13*s}" rx="{6*s}" ry="{13*s}"></ellipse></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{5*s}" fill="#4A5A66"></circle>')


def rudder(x, y, h=50):
    return (f'<line x1="{x+12}" y1="{y-14}" x2="{x+12}" y2="{y}" stroke="#4A5A66" stroke-width="4"></line>'
            f'<path d="M{x} {y} L{x+24} {y} L{x+26} {y+h} L{x+2} {y+h} Z" fill="#4A5A66" {STK} stroke-width="1.5"></path>')


def house(x, w, top, base, rows, fill='#F3F0E8'):
    win = windows(x + 8, x + w - 4, rows)
    return (f'<rect x="{x}" y="{top}" width="{w}" height="{base-top}" fill="{fill}" {STK} stroke-width="1.5"></rect>{win}'
            f'<rect x="{x-8}" y="{top}" width="{w+16}" height="6" fill="#4A5A66"></rect>'
            f'<rect x="{x+6}" y="{top+8}" width="{w-12}" height="9" fill="#0B2233"></rect>')


def funnel(x, w, top, base, band='#B8441A'):
    return (f'<path d="M{x} {base} L{x+w} {base} L{x+w-4} {top} L{x+6} {top} Z" fill="#1C3A4F" {STK} stroke-width="1.5"></path>'
            f'<rect x="{x+3}" y="{top+8}" width="{w-6}" height="10" fill="{band}"></rect>'
            f'<rect x="{x+5}" y="{top-4}" width="{w-10}" height="5" fill="#0B2233"></rect>')


def mast(x, top, base):
    return (f'<line x1="{x}" y1="{top}" x2="{x}" y2="{base}" stroke="#0B2233" stroke-width="3"></line>'
            f'<line x1="{x-10}" y1="{top+12}" x2="{x+10}" y2="{top+12}" stroke="#0B2233" stroke-width="2"></line>')


def anchor(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="6" fill="#0B2233"></circle>'
            f'<path d="M{x} {y+4} V{y+20} M{x-8} {y+14} Q{x} {y+24} {x+8} {y+14}" fill="none" stroke="#4A5A66" stroke-width="3"></path>')


def windlass(x, y):
    return (f'<rect x="{x}" y="{y-10}" width="26" height="10" fill="#4A5A66" {STK} stroke-width="1"></rect>'
            f'<circle cx="{x+13}" cy="{y-10}" r="5" fill="#8E9CA5" {STK} stroke-width="1"></circle>')


def engine(x, y):
    return (f'<line x1="{x+20}" y1="{y+30}" x2="{x-40}" y2="{y+30}" stroke="#4A5A66" stroke-width="4"></line>'
            + diesel(x, y - 10, 58, 54, 'left'))


def freefall(x, y):
    return (f'<path d="M{x} {y+30} L{x+20} {y+4} L{x+34} {y+14} L{x+14} {y+40} Z" fill="#E07B2A" {STK} stroke-width="1.5"></path>'
            f'<line x1="{x+6}" y1="{y+44}" x2="{x+40}" y2="{y+2}" stroke="#4A5A66" stroke-width="3"></line>')


# ---------- Bulk carrier ----------
k = 'blk'
W = 226
d = ('M50 140 L850 140 L850 128 L948 124 Q962 196 948 230 Q985 248 965 274 Q930 292 870 290 '
     'L180 290 Q140 288 128 262 L70 232 Q48 200 50 140 Z')
holds = ''
for i in range(7):
    x = 230 + i * 88
    holds += f'<path d="M{x+8} 266 Q{x+44} {196 + (i % 2) * 14} {x+80} 266 Z" fill="#8B7B66"></path>'
    holds += f'<rect x="{x+10}" y="122" width="68" height="18" fill="#C55A2A" {STK} stroke-width="1.5"></rect>'
    holds += f'<line x1="{x+44}" y1="122" x2="{x+44}" y2="140" stroke="#0B2233" stroke-width="1"></line>'
for i in range(8):
    holds += f'<rect x="{228 + i * 88}" y="146" width="4" height="120" fill="#4A5A66"></rect>'
bulk = masked(k, W, d, f'''
{hull(k, d, W)}
{cut(k, 70, 146, 778, 140)}
<rect x="230" y="266" width="616" height="20" fill="#7FB3C8"></rect>
{holds}
{engine(110, 220)}
<rect x="210" y="146" width="18" height="140" fill="#C6BFAF"></rect>
{rails(k, 50, 66, 140)}
{funnel(80, 36, 26, 52)}
{house(66, 104, 52, 140, [80, 98, 116])}
{mast(156, 22, 52)}
{freefall(26, 98)}
{windlass(872, 124)}{mast(930, 86, 124)}
{anchor(918, 150)}
{prop(116, 268)}{rudder(72, 244)}
<rect x="408" y="6" width="168" height="108" rx="6" fill="#FFFDF8" stroke="#4A5A66" stroke-width="1.5"></rect>
<text x="420" y="22" fill="#4A5A66" font-family="Archivo, sans-serif" font-weight="700" font-size="11">CROSS-SECTION</text>
<path d="M432 30 L552 30 L552 92 Q552 104 540 104 L444 104 Q432 104 432 92 Z" fill="#1C3A4F"></path>
<path d="M434 32 L468 32 L434 52 Z M550 32 L516 32 L550 52 Z" fill="#7FB3C8"></path>
<path d="M434 74 L434 96 L460 96 Z M550 74 L550 96 L524 96 Z" fill="#7FB3C8"></path>
<rect x="434" y="96" width="116" height="6" fill="#7FB3C8"></rect>
<path d="M468 32 L516 32 L550 52 L550 74 L524 96 L460 96 L434 74 L434 52 Z" fill="#EDE6D6"></path>
<path d="M462 96 Q492 56 522 96 Z" fill="#8B7B66"></path>
<rect x="470" y="22" width="44" height="10" fill="#C55A2A" {STK} stroke-width="1"></rect>
''')

# ---------- Crude oil tanker (VLCC) ----------
k = 'vlc'
W = 236
d = ('M50 160 L850 160 L850 150 L948 146 Q962 206 948 238 Q985 254 965 278 Q930 294 870 292 '
     'L180 292 Q140 290 128 266 L70 238 Q48 210 50 160 Z')
tanks = ''
for i in range(5):
    x = 236 + i * 122
    tanks += f'<rect x="{x}" y="186" width="118" height="82" fill="#5A4632"></rect>'
    tanks += f'<rect x="{x}" y="166" width="118" height="20" fill="#C6BFAF"></rect>'
for i in range(6):
    tanks += f'<rect x="{232 + i * 122}" y="166" width="4" height="102" fill="#4A5A66"></rect>'
catwalk = ''.join(f'<line x1="{x}" y1="140" x2="{x}" y2="160" stroke="#4A5A66" stroke-width="2"></line>' for x in range(200, 850, 40))
vlcc = masked(k, W, d, f'''
{hull(k, d, W)}
{cut(k, 70, 166, 776, 120)}
{tanks}
<rect x="232" y="268" width="614" height="18" fill="#7FB3C8"></rect>
<rect x="196" y="166" width="36" height="102" fill="#8A6E52"></rect>
<rect x="196" y="166" width="36" height="34" fill="#C6BFAF"></rect>
<rect x="174" y="166" width="22" height="120" fill="#D9D2C3"></rect>
<line x1="185" y1="236" x2="185" y2="166" stroke="#4A5A66" stroke-width="3"></line>
{pump(175, 224, 20, 50)}
{engine(100, 232)}
<g stroke="#8E9CA5" stroke-width="3"><line x1="190" y1="152" x2="846" y2="152"></line><line x1="190" y1="157" x2="846" y2="157"></line></g>
<rect x="190" y="136" width="660" height="4" fill="#4A5A66"></rect>
{catwalk}
<g fill="#B8441A" {STK} stroke-width="1"><rect x="496" y="132" width="8" height="28"></rect><rect x="512" y="132" width="8" height="28"></rect><rect x="528" y="132" width="8" height="28"></rect></g>
<rect x="490" y="128" width="52" height="6" fill="#4A5A66"></rect>
{crane(572, 112, 640, 70, 22)}
<line x1="232" y1="96" x2="232" y2="160" stroke="#4A5A66" stroke-width="5"></line>
<path d="M226 96 H238 L236 88 H228 Z" fill="#0B2233"></path>
{funnel(78, 36, 38, 64)}
{house(64, 100, 64, 160, [92, 110, 128])}
{mast(150, 34, 64)}
{freefall(28, 116)}
{windlass(872, 150)}{mast(932, 108, 150)}
{anchor(920, 170)}
{prop(116, 270)}{rudder(72, 248, 44)}
''')

# ---------- LNG carrier (spherical tanks) ----------
k = 'lng'
W = 228
d = ('M50 150 L850 150 L850 140 L948 136 Q962 200 948 232 Q985 250 965 276 Q930 292 870 290 '
     'L180 290 Q140 288 128 262 L70 232 Q48 204 50 150 Z')
spheres = ''
inner = ''
for i, cx in enumerate((300, 455, 610, 765)):
    spheres += f'<circle cx="{cx}" cy="168" r="66" fill="#EDE6D6" {STK} stroke-width="2"></circle>'
    spheres += f'<rect x="{cx-8}" y="92" width="16" height="12" fill="#4A5A66" {STK} stroke-width="1"></rect>'
    inner += (f'<clipPath id="lq{i}"><rect x="{cx-70}" y="196" width="140" height="60"></rect></clipPath>'
              f'<circle cx="{cx}" cy="168" r="66" fill="#E8C88A" {STK} stroke-width="2"></circle>'
              f'<circle cx="{cx}" cy="168" r="57" fill="#D7E6EE"></circle>'
              f'<circle cx="{cx}" cy="168" r="57" fill="#7FA9C0" clip-path="url(#lq{i})"></circle>'
              f'<line x1="{cx}" y1="112" x2="{cx}" y2="222" stroke="#4A5A66" stroke-width="2"></line>')
lngc = masked(k, W, d, f'''
{hull(k, d, W)}
{cut(k, 70, 156, 776, 130)}
<rect x="226" y="268" width="620" height="18" fill="#7FB3C8"></rect>
<g stroke="#4A5A66" stroke-width="4">''' + ''.join(f'<line x1="{x}" y1="156" x2="{x}" y2="268"></line>' for x in (222, 378, 533, 688, 843)) + f'''</g>
{engine(110, 226)}
{boiler(184, 206, 26, 34)}
<rect x="226" y="140" width="620" height="10" fill="#8E9CA5" {STK} stroke-width="1"></rect>
{spheres}
<g clip-path="url(#hc{k})"><g>{inner}</g></g>
<rect x="70" y="150" width="780" height="6" fill="#1C3A4F"></rect>
<g fill="#B8441A" {STK} stroke-width="1"><rect x="524" y="118" width="6" height="22"></rect><rect x="536" y="118" width="6" height="22"></rect></g>
<line x1="790" y1="62" x2="790" y2="110" stroke="#4A5A66" stroke-width="4"></line>
<path d="M784 62 H796 L794 54 H786 Z" fill="#0B2233"></path>
{funnel(80, 38, 24, 50, '#2F5468')}
{house(66, 104, 50, 150, [78, 96, 114, 132])}
{mast(156, 20, 50)}
{freefall(26, 104)}
{windlass(872, 140)}{mast(930, 100, 140)}
{anchor(920, 160)}
{prop(116, 266)}{rudder(72, 242, 46)}
<text x="430" y="210" fill="#FFFFFF" font-family="Archivo, sans-serif" font-weight="800" font-size="18" opacity="0">LNG</text>
''')

# ---------- Refrigerated ship (reefer) ----------
k = 'rfr'
W = 224
d = ('M50 140 L850 140 L850 128 L948 124 Q962 196 948 228 Q985 246 965 272 Q930 290 870 288 '
     'L180 288 Q140 286 128 260 L70 230 Q48 200 50 140 Z')
reef = ''
for i in range(4):
    x = 214 + i * 158
    reef += f'<rect x="{x}" y="146" width="150" height="122" fill="#EDE6D6"></rect>'
    for y in (176, 206, 236):
        reef += f'<rect x="{x}" y="{y}" width="150" height="3" fill="#4A5A66"></rect>'
    for y in (158, 188, 218, 248):
        for j in range(5):
            reef += f'<rect x="{x+8+j*28}" y="{y}" width="22" height="16" fill="{"#E2B13C" if (i+j+y//30) % 2 else "#7FA65A"}" stroke="#4A5A66" stroke-width=".8"></rect>'
    reef += f'<rect x="{x+142}" y="146" width="8" height="122" fill="#9FC1CF"></rect>'
    reef += f'<rect x="{x+30}" y="126" width="90" height="14" fill="#2F5468" {STK} stroke-width="1.5"></rect>'
    for j in range(2):
        for t in range(2):
            reef += f'<rect x="{x+28+j*48}" y="{112-t*14}" width="46" height="14" fill="#F3F0E8" {STK} stroke-width="1"></rect><rect x="{x+30+j*48}" y="{115-t*14}" width="8" height="8" fill="#4A5A66"></rect>'
    reef += f'<rect x="{x+128}" y="122" width="18" height="18" fill="#C6BFAF" {STK} stroke-width="1"></rect><g stroke="#4A5A66" stroke-width="1">' + ''.join(f'<line x1="{x+130}" y1="{yy}" x2="{x+144}" y2="{yy}"></line>' for yy in (126, 130, 134)) + '</g>'
reefer = masked(k, W, d, f'''
{hull(k, d, W, top='#F3F0E8', bottom='#7A2E1F', boot='#1C3A4F')}
<path d="M50 162 L948 158" stroke="#2F5468" stroke-width="5"></path>
{cut(k, 70, 146, 778, 138)}
{reef}
<rect x="214" y="268" width="634" height="16" fill="#7FB3C8"></rect>
<rect x="174" y="146" width="40" height="122" fill="#D9D2C3"></rect>
{fridge_plant(176, 168, 34, 96)}
{engine(100, 222)}
{crane(298, 86, 220, 36)}{crane(456, 86, 378, 36)}{crane(614, 86, 536, 36)}
{funnel(80, 36, 16, 40)}
{house(66, 104, 40, 140, [68, 86, 104, 122])}
{mast(156, 12, 40)}
{freefall(26, 98)}
{windlass(872, 124)}{mast(930, 84, 124)}
{anchor(918, 148)}
{prop(116, 264)}{rudder(72, 240, 46)}
''')

# ---------- Ro-Ro carrier ----------
k = 'rro'
W = 238
d = ('M44 96 L880 96 Q930 96 950 124 Q964 202 950 240 Q985 256 962 280 Q925 294 866 292 '
     'L170 292 Q130 290 118 266 L60 240 Q44 220 44 190 Z')


def truck(x, y, color):
    return (f'<rect x="{x}" y="{y}" width="64" height="22" fill="{color}" {STK} stroke-width="1"></rect>'
            f'<rect x="{x+66}" y="{y+6}" width="16" height="16" rx="2" fill="#F3F0E8" {STK} stroke-width="1"></rect>'
            f'<g fill="#0B2233"><circle cx="{x+10}" cy="{y+24}" r="4"></circle><circle cx="{x+54}" cy="{y+24}" r="4"></circle><circle cx="{x+74}" cy="{y+24}" r="4"></circle></g>')


def car(x, y, color):
    return (f'<path d="M{x} {y+10} L{x+4} {y+3} L{x+18} {y+3} L{x+24} {y+10} Z" fill="{color}" {STK} stroke-width=".8"></path>'
            f'<g fill="#0B2233"><circle cx="{x+6}" cy="{y+11}" r="2.2"></circle><circle cx="{x+18}" cy="{y+11}" r="2.2"></circle></g>')


cols = ['#B8441A', '#2F5468', '#E2B13C', '#7FA65A', '#C55A2A', '#8E9CA5']
deck_trucks = ''.join(truck(190 + i * 96, 68, cols[i % 6]) for i in range(6))
up_trucks = ''.join(truck(110 + i * 92, 160, cols[(i + 2) % 6]) for i in range(5))
cars_low = ''.join(car(96 + i * 30, 230, cols[(i * 5) % 6]) for i in range(24))
cars_hoist = ''.join(car(660 + i * 30, 132, cols[(i + 1) % 6]) for i in range(6)) + ''.join(car(660 + i * 30, 166, cols[(i + 3) % 6]) for i in range(6))
roro = masked(k, W, d, f'''
{hull(k, d, W, top='#F3F0E8', bottom='#7A2E1F', boot='#1C3A4F')}
<path d="M44 206 L955 206" stroke="#2F5468" stroke-width="6" clip-path="url(#hc{k})"></path>
{cut(k, 62, 102, 780, 184, '#EDE6D6')}
<g fill="#4A5A66"><rect x="62" y="186" width="780" height="4"></rect><rect x="62" y="248" width="780" height="4"></rect><rect x="650" y="148" width="192" height="4"></rect></g>
<g stroke="#4A5A66" stroke-width="2">''' + ''.join(f'<line x1="{x}" y1="148" x2="{x}" y2="186"></line>' for x in (650, 842)) + f'''</g>
<path d="M520 186 L600 102 L620 102 L540 186 Z" fill="#C6BFAF" {STK} stroke-width="1.5"></path>
{up_trucks}{cars_hoist}{cars_low}
<rect x="62" y="252" width="780" height="34" fill="#D9D2C3"></rect>
<rect x="300" y="258" width="120" height="22" fill="#7FB3C8" {STK} stroke-width="1"></rect>
<rect x="560" y="258" width="120" height="22" fill="#7FB3C8" {STK} stroke-width="1"></rect>
<path d="M420 269 H560" stroke="#2F5468" stroke-width="3" stroke-dasharray="6 4"></path>
{diesel(102, 254, 58, 28, 'left')}
<rect x="26" y="106" width="20" height="110" fill="#4A5A66" {STK} stroke-width="1.5"></rect>
<g stroke="#8E9CA5" stroke-width="2">''' + ''.join(f'<line x1="28" y1="{y}" x2="44" y2="{y}"></line>' for y in range(118, 214, 12)) + f'''</g>
{deck_trucks}
<g fill="#C6BFAF" {STK} stroke-width="1"><rect x="120" y="76" width="22" height="20"></rect><rect x="160" y="76" width="22" height="20"></rect></g>
<g stroke="#4A5A66" stroke-width="1">''' + ''.join(f'<line x1="{x+2}" y1="{y}" x2="{x+20}" y2="{y}"></line>' for x in (120, 160) for y in (82, 88)) + f'''</g>
{funnel(90, 26, 48, 96)}
{house(790, 110, 34, 96, [62, 78])}
{mast(880, 4, 34)}
{boats([800, 840], 84)}
<rect x="900" y="250" width="30" height="16" rx="8" fill="#4A5A66" {STK} stroke-width="1"></rect>
<g stroke="#0B2233" stroke-width="1"><line x1="905" y1="258" x2="925" y2="258"></line></g>
{prop(132, 272, .85)}{rudder(84, 252, 40)}
''')

# ---------- Semi-submersible heavy-lift ship ----------
k = 'hlt'
W = 236
d = ('M40 196 L800 196 L800 150 L950 146 Q966 212 950 246 Q984 258 962 280 Q926 292 870 290 '
     'L130 290 Q80 290 62 270 L40 240 Z')
legs = ''
for x in (250, 430, 610):
    legs += lattice(k, f'{x},14 {x+30},14 {x+30},150 {x},150')
tanks = ''.join(f'<rect x="{x}" y="206" width="104" height="76" fill="#9FC1CF" stroke="#4A5A66" stroke-width="2"></rect><rect x="{x}" y="246" width="104" height="36" fill="#7FA9C0"></rect>' for x in range(116, 740, 110))
heavy = masked(k, W, d, f'''
{hull(k, d, W, top='#E2B13C', bottom='#7A2E1F', boot='#0B2233')}
{cut(k, 100, 204, 700, 82)}
{tanks}
<rect x="48" y="104" width="46" height="92" fill="#E2B13C" {STK} stroke-width="2"></rect>
<rect x="54" y="96" width="34" height="10" fill="#4A5A66"></rect>
{legs}
<g fill="#4A5A66">''' + ''.join(f'<rect x="{x}" y="186" width="24" height="10"></rect>' for x in range(214, 690, 60)) + f'''</g>
<rect x="200" y="140" width="490" height="46" fill="#C6BFAF" {STK} stroke-width="2"></rect>
<rect x="200" y="140" width="490" height="10" fill="#8E9CA5"></rect>
<g fill="#4A5A66"><rect x="238" y="122" width="54" height="22"></rect><rect x="418" y="122" width="54" height="22"></rect><rect x="598" y="122" width="54" height="22"></rect></g>
<g stroke="#B8441A" stroke-width="4"><line x1="200" y1="160" x2="170" y2="196"></line><line x1="690" y1="160" x2="720" y2="196"></line></g>
<rect x="820" y="60" width="110" height="90" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
{windows(828, 926, [92, 110, 128])}
<rect x="812" y="60" width="126" height="6" fill="#4A5A66"></rect>
<rect x="826" y="68" width="98" height="9" fill="#0B2233"></rect>
{funnel(834, 26, 38, 60)}
{mast(910, 30, 60)}
{boats([830, 872], 140)}
{windlass(928, 146)}
{anchor(930, 168)}
<rect x="896" y="252" width="30" height="16" rx="8" fill="#4A5A66" {STK} stroke-width="1"></rect>
{prop(96, 272, .85)}{rudder(48, 252, 36)}
''')

CARGO_SVGS = {'bulk': bulk, 'vlcc': vlcc, 'lng': lngc, 'reefer': reefer, 'roro': roro, 'heavylift': heavy}

if __name__ == '__main__':
    import json
    print(json.dumps({k: len(v) for k, v in CARGO_SVGS.items()}))
