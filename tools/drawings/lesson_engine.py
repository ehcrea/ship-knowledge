"""How it works: a ship's engine (an-engine). Engine to propeller, one cylinder, compression, power, changing the air, fuel, heat, starting, watching.

Piston, connecting rod and crank move as in a real crosshead engine: see at(). The cylinder is drawn wider than it is.
The numbers that the drawings, texts and tests share (CRANK, AIR) are checked in tools/tests/engine.test.mjs.
"""
import math
from lessonkit import N, SKY, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, labels, step_css, arrow, wrap_svg, install

RED, AIRC, GAS, IRON, IRON2, OIL = '#C0412A', '#9CCBE3', '#8C8479', '#C9D2D7', '#9FB0B9', '#5A4632'
CRANK = (376, 44, 104, 150)     # centre of the crankshaft (y), crank radius, connecting rod, piston crown to crosshead (drawing units; 44 is 1.2 m)
AIR = (4, 160, 50, 1.35)        # bar at the start and end of compression, temperature at the start (°C), exponent
TOP = 60                        # underside of the cylinder cover
PORT = (146, 164)               # top and bottom of the ports


def at(th):
    """Crank angle in degrees after top: y of the piston crown, y of the crosshead, angle of the connecting rod."""
    cy, r, l, p = CRANK
    a = math.radians(th)
    h = cy - r * math.cos(a) - math.sqrt(l * l - (r * math.sin(a)) ** 2)
    return h - p, h, -math.degrees(math.asin(r * math.sin(a) / l))


def bg(c=SKY):
    return f'<rect width="1000" height="440" fill="{c}"></rect>'


def rect(x, y, w, h, fill, sw=2.4, rx=0, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{N}" stroke-width="{sw}" {extra}></rect>'


def line(d, c, w, extra=''):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}></path>'


def pipe(d, c, w=16, cls='eg-flow'):
    """A pipe with something flowing through it."""
    return line(d, N, w + 4) + line(d, c, w) + line(d, '#FFFFFF', 3, f'class="{cls}" stroke-dasharray="6 16" stroke-opacity=".85"')


def moving(k, th):
    """Styles of piston, connecting rod and crank of scene k, at rest at crank angle th."""
    _, h, a = at(th)
    return (f'class="eg-p{k}" style="transform:translate(0px,{h:.2f}px)"', f'class="eg-r{k}" style="transform:translate(0px,{h:.2f}px) rotate({a:.2f}deg)"',
            f'class="eg-k{k}" style="transform:translate(0px,{CRANK[0]}px) rotate({th}deg)"')


def engine(k, th, valve, gas, extra=''):
    """One cylinder of a crosshead two-stroke, standing around x = 0. gas: what fills the cylinder; valve: how far the exhaust valve is open."""
    cy, r, l, p = CRANK
    P, R, K = moving(k, th)
    o = [f'<clipPath id="egc{k}"><rect x="-38" y="{TOP}" width="76" height="152"></rect></clipPath>',
         rect(-92, 212, 184, 224, '#E6ECEF', 2.6, 8),                                  # crankcase
         rect(-76, 132, 152, 74, AIRC, 2.4, 6),                                        # air box around the ports
         rect(-50, TOP, 100, 150, IRON2), f'<g clip-path="url(#egc{k})"><rect x="-38" y="{TOP}" width="76" height="152" fill="#F4F7F8"></rect>{gas}',
         f'<g {P}><rect x="-38" y="{-p}" width="76" height="190" fill="#F4F7F8"></rect></g></g>',
         f'<rect x="-50" y="{PORT[0]}" width="12" height="{PORT[1] - PORT[0]}" fill="{AIRC}"></rect><rect x="38" y="{PORT[0]}" width="12" height="{PORT[1] - PORT[0]}" fill="{AIRC}"></rect>',
         rect(-58, TOP - 20, 116, 20, IRON2, 2.4, 3), rect(-26, 14, 52, 28, IRON, 2.4, 4),   # cover and the housing of the exhaust valve
         f'<path d="M-14 {TOP} V44 M14 {TOP} V44" stroke="{N}" stroke-width="2"></path>',
         f'<g class="eg-v{k}" style="transform:translate(0px,{valve}px)"><path d="M0 6 V{TOP}" stroke="{N}" stroke-width="5"></path><path d="M-17 {TOP + 5} L-6 {TOP - 5} H6 L17 {TOP + 5} Z" fill="{STEEL}" stroke="{N}" stroke-width="1.8"></path></g>',
         ''.join(f'<path d="M{s * 34} {TOP - 24} L{s * 30} {TOP + 4}" stroke="{ORANGE}" stroke-width="7" stroke-linecap="round"></path>' for s in (-1, 1)),   # fuel injectors
         rect(-13, 206, 26, 14, IRON2, 2, 2),                                          # gland around the piston rod
         f'<path d="M-24 226 V330 M24 226 V330" stroke="{GREY}" stroke-width="5"></path>',   # guides
         f'<g {K}><circle r="26" fill="{IRON2}" stroke="{N}" stroke-width="2.2"></circle><path d="M-13 {-r} H13 L18 10 L15 34 H-15 L-18 10 Z" fill="{STEEL}" stroke="{N}" stroke-width="2.2" stroke-linejoin="round"></path><circle r="11" fill="{CREAM}" stroke="{N}" stroke-width="2.2"></circle></g>',
         f'<g {R}><path d="M-7 0 L-9 {l} H9 L7 0 Z" fill="{YELLOW}" stroke="{N}" stroke-width="2.2"></path><circle cy="{l}" r="13" fill="{YELLOW}" stroke="{N}" stroke-width="2.2"></circle><circle cy="{l}" r="5" fill="{N}"></circle></g>',
         f'<g {P}><path d="M-6 {-p + 28} H6 V0 H-6 Z" fill="{IRON}" stroke="{N}" stroke-width="2"></path><rect x="-37" y="{-p}" width="74" height="30" rx="4" fill="{RUST}" stroke="{N}" stroke-width="2.4"></rect><path d="M-37 {-p + 9} H37 M-37 {-p + 16} H37" stroke="{N}" stroke-width="1.6"></path>'
         f'<rect x="-22" y="-12" width="44" height="24" rx="3" fill="{GREEN}" stroke="{N}" stroke-width="2.2"></rect><circle r="5" fill="{N}"></circle></g>', extra]
    return ''.join(o)


def fill(c, op=1, cls='', extra=''):
    return f'<rect x="-38" y="{TOP}" width="76" height="152" fill="{c}" fill-opacity="{op}" class="{cls}" {extra}></rect>'


def frames(k, a, b, hold=80, n=16):
    """Keyframes for scene k from crank angle a to b, then a pause until 100%."""
    o = {'p': '', 'r': '', 'k': ''}
    for i in range(n + 1):
        th = a + (b - a) * i / n
        _, h, ang = at(th)
        pc = f'{hold * i / n:.1f}%' + (',to' if i == n else '')
        o['p'] += f'{pc}{{transform:translate(0px,{h:.1f}px)}}'
        o['r'] += f'{pc}{{transform:translate(0px,{h:.1f}px) rotate({ang:.1f}deg)}}'
        o['k'] += f'{pc}{{transform:translate(0px,{CRANK[0]}px) rotate({th:.1f}deg)}}'
    return ''.join(f'@keyframes eg-{q}{k}{{{v}}}' for q, v in o.items())


def screw(cx, cy, k=1.0, cls='eg-prop'):
    """The propeller from behind: four blades."""
    b = ''.join(f'<path d="M0 0 C-26 -18 -24 -62 4 -70 C24 -56 20 -20 0 0 Z" transform="rotate({i * 90})" fill="{YELLOW}" stroke="{N}" stroke-width="2.4"></path>' for i in range(4))
    return f'<g transform="translate({cx} {cy}) scale({k})"><g class="{cls}">{b}<circle r="13" fill="{IRON2}" stroke="{N}" stroke-width="2.4"></circle></g></g>'


def s1():
    o = [bg(), f'<path d="M0 250 H1000 V440 H0 Z" fill="{SEA}"></path>',
         f'<path d="M58 66 H1000 V424 H330 Q250 420 226 352 L196 318 H150 Q92 300 58 66 Z" fill="#FFFFFF" stroke="{N}" stroke-width="3"></path>',
         f'<path d="M124 288 L88 296 V400 L128 404 Z" fill="{RUST}" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M330 372 H1000 V424 H330 Z" fill="{IRON}" stroke="{N}" stroke-width="2"></path>']
    o.append(rect(168, 331, 392, 18, IRON, 2.4) + line('M176 340 H556', STEEL, 3, 'class="eg-turn" stroke-dasharray="10 12"'))
    o.append(rect(176, 324, 56, 32, IRON2, 2.2, 3) + rect(330, 322, 26, 50, IRON2, 2.2, 3))
    o.append(rect(452, 312, 58, 60, GREEN, 2.6, 5) + f'<path d="M481 306 V378" stroke="{N}" stroke-width="7"></path>')
    o.append('<g class="eg-side"><path d="M160 340 C146 316 148 286 158 270 C172 286 172 318 160 340 C174 364 172 394 162 410 C148 394 146 364 160 340 Z" fill="%s" stroke="%s" stroke-width="2.4"></path></g>' % (YELLOW, N))
    o.append(rect(560, 236, 350, 136, '#7FA08B', 2.8, 6) + rect(576, 168, 318, 70, '#94B29F', 2.6, 5))
    o += [rect(588 + i * 51, 138, 38, 34, IRON2, 2.2, 4) + f'<path class="eg-tap" style="animation-delay:{-i * .27:.2f}s" d="M{607 + i * 51} 138 V126" stroke="{N}" stroke-width="7" stroke-linecap="round"></path>' + rect(590 + i * 51, 262, 34, 84, '#E6ECEF', 2, 4) for i in range(6)]
    o.append('<g class="eg-push">' + arrow(530, 292, 640, 292, '', RED, 7, 18).replace('<g>', '<g>') + '</g>')
    return ''.join(o)


def person(x, y):
    """A person of about 1.75 m on the scale of the engine: 64 units."""
    return f'<g transform="translate({x} {y})" fill="{STEEL}" stroke="{N}" stroke-width="1.6"><circle cx="0" cy="-57" r="7"></circle><path d="M-9 -48 H9 L8 -24 H5 L5 0 H-5 L-5 -24 H-8 Z"></path></g>'


def s2():
    c, h, _ = at(75)
    cy, r, l, p = CRANK
    xp, yp = 250 + r * math.sin(math.radians(75)), cy - r * math.cos(math.radians(75))
    o = [bg(), f'<path d="M0 436 H1000" stroke="{N}" stroke-width="3"></path>', person(90, 435), f'<g transform="translate(250 0)">' + engine(2, 75, 0, fill('#F3C9A5')) + '</g>']
    for (x, y), ty in zip(((252, 12), (288, c + 14), (256, (c + h) / 2 + 26), (272, h), ((250 + xp) / 2 + 8, (h + yp) / 2), (262, cy + 6)), (34, 104, 174, 244, 314, 384)):
        o.append(line(f'M{x:.0f} {y:.0f} L440 {ty} H462', N, 1.8) + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4.500" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></circle>')
    return ''.join(o)


def s3():
    o = [bg(), '<g transform="translate(250 0)">' + engine(3, 352, 0, fill(AIRC) + fill(ORANGE, .75, 'eg-heat')) + '</g>', arrow(130, 190, 130, 110, 'eg-bobu', RED, 7, 18)]
    for i, (w, c) in enumerate(((400, STEEL), (400, ORANGE))):
        y = 206 + i * 110
        o.append(f'<rect x="500" y="{y}" width="400" height="26" fill="none" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="6 5"></rect><rect class="eg-bar" x="500" y="{y}" width="{w}" height="26" fill="{c}" stroke="{N}" stroke-width="1.8"></rect>')
    return ''.join(o)


def loop():
    """Pressure against volume over one turn: compression, burning, expansion, and the change of air. Volume 1 to 16, pressure in bar."""
    p1, p2, _, k = AIR
    v2 = 16 / (p2 / p1) ** (1 / k)                       # the volume at which the air reaches p2
    X, Y = (lambda v: 540 + v * 24), (lambda p: 372 - p * 1.65)
    comp = [(v, p1 * (16 / v) ** k) for v in [16 - (16 - v2) * i / 40 for i in range(41)]]
    burn = [(v2, 175), (v2 * 1.6, 175)]
    exp = [(v, 175 * (v2 * 1.6 / v) ** k) for v in [v2 * 1.6 + (14.5 - v2 * 1.6) * i / 40 for i in range(41)]]
    q = [(X(v), Y(p)) for v, p in comp + burn + exp + [(16, p1)]]
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + ' Z'


def s4():
    sprays = ''.join(f'<path class="eg-spray" d="M{s * 28} 64 L{s * 4} 74 L{s * 14} 82 Z" fill="{YELLOW}"></path>' for s in (-1, 1))
    o = [bg(), '<g transform="translate(250 0)">' + engine(4, 95, 0, fill('#F3C9A5') + fill(ORANGE, .5, 'eg-fire') + sprays) + '</g>', arrow(130, 110, 130, 190, 'eg-bobd', RED, 7, 18)]
    o.append(f'<path d="{loop()}" fill="{YELLOW}" fill-opacity=".55" stroke="none" class="eg-pop"></path>' + line(loop(), RUST, 4, 'class="eg-draw" pathLength="1"'))
    o.append(arrow(540, 376, 540, 62, '', N, 2.6, 11) + arrow(540, 376, 950, 376, '', N, 2.6, 11))
    return ''.join(o)


def s5():
    o = [bg()]
    o.append(pipe('M200 28 H520 V104 H560', '#D9A07A') + pipe('M620 60 V24 H960', '#D9A07A', 14) + pipe('M812 104 H880 V236 H790', AIRC) + pipe('M640 236 H420 V172 H262', AIRC))
    o.append(rect(690, 92, 60, 24, IRON2, 2.2) + f'<path d="M560 70 L690 40 V168 L560 138 Z" fill="{ORANGE}" fill-opacity=".8" stroke="{N}" stroke-width="2.6"></path><path d="M750 40 L812 78 V130 L750 168 Z" fill="{AIRC}" stroke="{N}" stroke-width="2.6"></path>')
    for x in (625, 778):
        o.append(f'<g transform="translate({x} 104)"><g class="eg-spin"><path d="M0 -26 V26 M-22 -13 L22 13 M-22 13 L22 -13" stroke="{N}" stroke-width="4" stroke-linecap="round"></path></g></g>')
    o.append(rect(640, 206, 150, 60, CREAM, 2.6, 5) + line('M660 236 q8 -22 16 0 t16 0 t16 0 t16 0 t16 0 t16 0 t16 0', STEEL, 3.5))
    o.append('<g transform="translate(190 0)">' + engine(5, 200, 16, fill(GAS, .75) + f'<g class="eg-fresh">{fill(AIRC)}</g>') + '</g>')
    return ''.join(o)


def tank(x, y, w, h, level, c=OIL):
    return rect(x, y, w, h, CREAM, 2.6, 5) + f'<rect x="{x + 3}" y="{y + h - level}" width="{w - 6}" height="{level - 3}" fill="{c}"></rect>'


def s6():
    o = [bg(), pipe('M200 130 H400', OIL, 12), pipe('M560 130 H788', OIL, 12), pipe('M860 170 V226 H60 V320 H120', OIL, 12), pipe('M240 320 H420', OIL, 12), pipe('M580 320 H760', OIL, 12)]
    o.append(tank(70, 64, 160, 116, 84) + tank(400, 64, 160, 116, 92) + f'<rect x="403" y="164" width="154" height="13" fill="{AIRC}"></rect><path d="M403 164 H557" stroke="{N}" stroke-width="1.4"></path>')
    o.append(f'<path d="M780 60 H940 L926 176 H794 Z" fill="{IRON}" stroke="{N}" stroke-width="2.6"></path><g transform="translate(860 116)"><g class="eg-spin">' + ''.join(f'<path d="M0 0 L0 -40" transform="rotate({i * 60})" stroke="{STEEL}" stroke-width="6" stroke-linecap="round"></path>' for i in range(6)) + f'<circle r="12" fill="{CREAM}" stroke="{N}" stroke-width="2.4"></circle></g></g>')
    o.append(''.join(f'<circle class="eg-drip" style="animation-delay:{-i * .5}s" cx="{950 + i % 2 * 12}" cy="{120 + i * 8}" r="5" fill="{OIL if i % 2 else AIRC}" stroke="{N}" stroke-width="1.2"></circle>' for i in range(4)))
    o.append(tank(110, 262, 160, 116, 96) + rect(420, 278, 160, 84, CREAM, 2.6, 5) + line('M436 320 h14 l8 -24 l16 48 l16 -48 l16 48 l16 -48 l16 48 l8 -24 h14', RED, 5, 'class="eg-glow"'))
    o.append(rect(760, 270, 170, 100, '#94B29F', 2.6, 5) + ''.join(rect(774 + i * 50, 244, 36, 30, IRON2, 2.2, 3) for i in range(3)))
    return ''.join(o)


def s7():
    o = [bg()]
    # where the energy goes: 100 parts of fuel, 2.2 units of height for each part
    o.append(f'<g class="eg-pop"><path d="M40 90 H150 V310 H40 Z" fill="{OIL}" stroke="{N}" stroke-width="2.4"></path>'
             f'<path d="M150 90 H440 L470 145 L440 200 H150 Z" fill="{GREEN}" stroke="{N}" stroke-width="2.4"></path><path d="M150 200 C260 200 250 236 300 236 H440 L464 266 L440 296 H300 C250 296 260 258 150 258 Z" fill="{ORANGE}" stroke="{N}" stroke-width="2.4"></path>'
             f'<path d="M150 258 C230 258 230 334 300 334 H440 L464 362 L440 390 H300 C220 390 230 310 150 310 Z" fill="{AIRC}" stroke="{N}" stroke-width="2.4"></path></g>')
    o.append(f'<path d="M520 0 V440" stroke="{N}" stroke-width="2"></path>')
    o.append(line('M600 150 V330 H720 M600 150 V96 H790 V170', N, 18) + line('M600 150 V330 H720 M600 150 V96 H790 V170', '#D9A07A', 13) + line('M790 270 V330 H700', N, 18) + line('M790 270 V330 H700', AIRC, 13)
             + line('M700 330 H600 V96 H790 V330 Z', '#FFFFFF', 3, 'class="eg-flow" stroke-dasharray="6 16"'))
    o.append(rect(556, 170, 92, 120, '#94B29F', 2.6, 5) + rect(566, 146, 72, 28, IRON2, 2.2, 3))
    o.append(pipe('M980 196 H790 M790 246 H980', '#6FA3BC', 12) + rect(742, 170, 96, 100, CREAM, 2.6, 5) + ''.join(f'<path d="M{758 + i * 16} 180 V260" stroke="{STEEL}" stroke-width="4"></path>' for i in range(5)))
    return ''.join(o)


def s8():
    o = [bg(), f'<rect x="60" y="120" width="96" height="220" rx="46" fill="{AIRC}" stroke="{N}" stroke-width="2.8"></rect><path d="M66 180 H150 M66 280 H150" stroke="{N}" stroke-width="1.6"></path>', pipe('M108 120 V52 H318', AIRC, 12)]
    o.append('<g transform="translate(350 0)">' + engine(8, 80, 0, fill(AIRC)) + '</g>')
    o.append(f'<path d="M560 0 V440" stroke="{N}" stroke-width="2"></path>')
    for y, s, cl in ((122, 1, 'eg-prop'), (330, -1, 'eg-prop eg-rev')):
        a = [(680 + 78 * math.cos(math.radians(t)), y + 78 * math.sin(math.radians(t))) for t in (-150, -30)]
        (x1, y1), (x2, y2) = a if s > 0 else a[::-1]
        o.append(screw(680, y, .86, cl) + line(f'M{x1:.0f} {y1:.0f} A78 78 0 0 {1 if s > 0 else 0} {x2:.0f} {y2:.0f}', RED, 6) + f'<path d="M{x2:.0f} {y2 + 8:.0f} l{-s * 20} -4 l{s * 12} -18 Z" fill="{RED}"></path>')
    return ''.join(o)


def dial(x, y, a, c):
    t = ''.join(f'<path d="M{44 * math.cos(math.radians(q)):.1f} {44 * math.sin(math.radians(q)):.1f} L{36 * math.cos(math.radians(q)):.1f} {36 * math.sin(math.radians(q)):.1f}" stroke="{N}" stroke-width="2.4"></path>' for q in range(-225, 46, 45))
    return f'<g transform="translate({x} {y})"><circle r="50" fill="{CREAM}" stroke="{N}" stroke-width="3"></circle>{t}<g class="eg-needle" style="transform:rotate({a}deg)"><path d="M-10 0 H34" stroke="{c}" stroke-width="5" stroke-linecap="round"></path></g><circle r="6" fill="{N}"></circle></g>'


HOT = (3, 1.27)     # the cylinder that is too hot, and how much


def s9():
    o = [bg(), rect(40, 66, 500, 300, '#FFFFFF', 2.6, 8)]
    for i in range(6):
        h = 150 * (HOT[1] if i == HOT[0] else (1, .97, 1.02, 1, 1.01, .98)[i])
        o.append(f'<rect class="eg-up" x="{76 + i * 74}" y="{340 - h:.0f}" width="46" height="{h:.0f}" fill="{RED if i == HOT[0] else GREEN}" stroke="{N}" stroke-width="2"></rect>')
    o.append(f'<path d="M58 170 H522" stroke="{N}" stroke-width="2.4" stroke-dasharray="9 7"></path>')
    for y, a, c in ((82, -70, GREEN), (208, -100, GREEN), (334, 20, RED)):
        o.append(dial(620, y, a, c))
    return ''.join(o)


def svg():
    o = [f'<g class="eg-sc eg-s{i}">{f()}</g>' for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8, s9), 1)]
    o.append(labels('eg', [
        (160, 434, 'middle', 1, .3, 'prop'), (270, 312, 'middle', 1, 1, 'shaft'), (470, 408, 'middle', 1, 1.8, 'block'), (735, 106, 'middle', 1, 2.6, 'main'), (780, 408, 'middle', 1, 3.4, 'rpm'), (545, 266, 'end', 1, 4.2, 'push'),
        (474, 41, 'start', 2, .4, 'valve'), (474, 111, 'start', 2, .9, 'piston'), (474, 181, 'start', 2, 1.4, 'rod'), (474, 251, 'start', 2, 1.9, 'cross'), (474, 321, 'start', 2, 2.4, 'conn'), (474, 391, 'start', 2, 2.9, 'crank'), (90, 356, 'middle', 2, 3.6, 'you'),
        (500, 70, 'start', 3, .4, 'shut'), (500, 110, 'start', 3, 1.2, 'cover'), (500, 194, 'start', 3, 2, 'press'), (500, 304, 'start', 3, 2.8, 'temp'), (500, 400, 'start', 3, 4, 'nospark'),
        (556, 52, 'start', 4, .4, 'pr'), (950, 412, 'end', 4, .8, 'vol'), (640, 104, 'start', 4, 1.6, 'lit'), (735, 210, 'start', 4, 2.8, 'down'), (735, 250, 'start', 4, 3.8, 'area'),
        (300, 68, 'start', 5, .4, 'out'), (300, 126, 'start', 5, 3.8, 'in'), (625, 196, 'middle', 5, 1.4, 'turb'), (800, 196, 'middle', 5, 2, 'comp'), (715, 298, 'middle', 5, 2.8, 'cool'), (640, 370, 'middle', 5, 4.6, 'free'),
        (150, 46, 'middle', 6, .3, 'bunk'), (480, 46, 'middle', 6, 1, 'settle'), (860, 46, 'middle', 6, 1.7, 'purif'), (190, 412, 'middle', 6, 2.6, 'serv'), (500, 412, 'middle', 6, 3.3, 'heat'), (845, 412, 'middle', 6, 4, 'eng'), (480, 206, 'middle', 6, 2.2, 'dirt'),
        (95, 70, 'middle', 7, .3, 'fuel'), (170, 70, 'start', 7, 1, 'work'), (300, 228, 'start', 7, 1.8, 'exh'), (300, 326, 'start', 7, 2.6, 'wat'), (694, 66, 'middle', 7, 3.2, 'fresh'), (790, 380, 'middle', 7, 3.8, 'cooler'), (990, 156, 'end', 7, 4.4, 'sea'),
        (108, 384, 'middle', 8, .4, 'air'), (108, 416, 'middle', 8, .4, 'bar'), (774, 100, 'start', 8, 1.8, 'ahead'), (774, 140, 'start', 8, 1.8, 'fwd'), (774, 310, 'start', 8, 3, 'astern'), (774, 350, 'start', 8, 3, 'back'),
        (290, 44, 'middle', 9, .3, 'each'), (321, 128, 'middle', 9, 1.6, 'hot'), (690, 90, 'start', 9, 2.4, 'oil'), (690, 216, 'start', 9, 3, 'cw'), (690, 326, 'start', 9, 3.8, 'mist'), (690, 362, 'start', 9, 4.4, 'slow')]))
    return wrap_svg(''.join(o))


S = '.an.an-engine'
ST = range(1, 10)


def run(k, a, b, sec, hold=80):
    return ''.join(f'{S}.c{k} .eg-{q}{k}{{animation:eg-{q}{k} {sec}s linear infinite}}' for q in 'prk') + frames(k, a, b, hold)


CSS = ''.join([
    step_css(S, 9),
    f'{S} .eg-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .eg-s{i}' for i in ST) + '{opacity:1}',
    run(3, 180, 352, 5), run(4, 2, 95, 5), run(5, 110, 200, 6, 60), run(8, 8, 80, 4),
    f'{S} .eg-draw{{stroke-dasharray:1;stroke-dashoffset:0}}{S}.c4 .eg-draw{{animation:eg-draw 4s .6s ease-in-out both}}@keyframes eg-draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}',
    f'{S}.c4 .eg-pop{{animation:eg-pop 1s 3.6s ease-out both}}{S}.c7 .eg-pop{{animation:eg-pop 1s ease-out both}}@keyframes eg-pop{{from{{opacity:0}}to{{opacity:1}}}}',
    f'{S}.c3 .eg-heat{{animation:eg-heat 5s linear infinite}}@keyframes eg-heat{{0%,25%{{opacity:0}}80%,to{{opacity:1}}}}',
    f'{S} .eg-bar{{transform-box:fill-box;transform-origin:0 50%}}{S}.c3 .eg-bar{{animation:eg-bar 5s ease-in infinite}}@keyframes eg-bar{{0%{{transform:scaleX(.05)}}80%,to{{transform:none}}}}',
    f'{S} .eg-spray{{opacity:0}}{S}.c4 .eg-spray{{animation:eg-spray 5s linear infinite}}@keyframes eg-spray{{0%,18%{{opacity:1}}26%,to{{opacity:0}}}}{S}.c4 .eg-fire{{animation:eg-fire 5s linear infinite}}@keyframes eg-fire{{0%{{opacity:.2}}12%{{opacity:2;fill-opacity:1}}80%,to{{opacity:1}}}}',
    f'{S} .eg-fresh{{transform-box:view-box;transform-origin:0 {PORT[1]}px}}{S}.c5 .eg-fresh{{animation:eg-fresh 6s linear infinite}}@keyframes eg-fresh{{0%,30%{{transform:scaleY(0)}}75%,to{{transform:none}}}}',
    f'{S}.c5 .eg-v5{{animation:eg-v5 6s linear infinite}}@keyframes eg-v5{{0%{{transform:translate(0px,0px)}}12%,to{{transform:translate(0px,16px)}}}}',
    ','.join(f'{S}.c{i} .eg-s{i} .eg-flow' for i in (5, 6, 7, 8)) + '{animation:eg-flow 1.1s linear infinite}@keyframes eg-flow{to{stroke-dashoffset:-22}}',
    ','.join(f'{S}.c{i} .eg-s{i} .eg-spin' for i in (5, 6)) + '{animation:eg-spin 1.4s linear infinite}@keyframes eg-spin{to{transform:rotate(360deg)}}',
    f'{S}.c8 .eg-prop{{animation:eg-spin 5s linear infinite}}{S}.c8 .eg-rev{{animation-direction:reverse}}',
    f'{S}.c1 .eg-turn{{animation:eg-flow 1.1s linear infinite}}{S} .eg-side{{transform-box:view-box;transform-origin:160px 340px}}{S}.c1 .eg-side{{animation:eg-side 1.2s ease-in-out infinite alternate}}@keyframes eg-side{{from{{transform:none}}to{{transform:scaleX(.45)}}}}',
    f'{S}.c1 .eg-tap{{animation:eg-tap 1.6s ease-in-out infinite}}@keyframes eg-tap{{0%,60%,to{{transform:none}}30%{{transform:translateY(6px)}}}}{S}.c1 .eg-push{{animation:eg-push 1.6s ease-in-out infinite alternate}}@keyframes eg-push{{from{{transform:translateX(-12px)}}to{{transform:none}}}}',
    f'{S}.c3 .eg-bobu,{S}.c4 .eg-bobd{{animation:eg-bob 1.2s ease-in-out infinite alternate}}@keyframes eg-bob{{from{{transform:translateY(6px)}}to{{transform:translateY(-6px)}}}}',
    f'{S}.c6 .eg-drip{{animation:eg-drip 2s linear infinite}}@keyframes eg-drip{{from{{transform:none;opacity:1}}to{{transform:translateY(70px);opacity:0}}}}{S}.c6 .eg-glow{{animation:eg-glow 1.4s ease-in-out infinite alternate}}@keyframes eg-glow{{from{{stroke-opacity:.45}}to{{stroke-opacity:1}}}}',
    f'{S} .eg-up{{transform-box:fill-box;transform-origin:50% 100%}}{S}.c9 .eg-up{{animation:eg-up 1.4s ease-out both}}@keyframes eg-up{{from{{transform:scaleY(0)}}to{{transform:none}}}}{S}.c9 .eg-needle{{animation:eg-needle 1.6s 1.4s ease-out backwards}}@keyframes eg-needle{{from{{transform:rotate(-225deg)}}}}',
])

ENTRY = """{ id: 'engine', cls: 'an-engine', ms: 12000, words: ['two-stroke', 'crosshead', 'scavenging', 'turbocharger', 'purifier', 'thrust-block'], title: t('How a ship\\'s engine works'), steps: [
      [t('From engine to propeller'), t('Most large cargo ships have one big diesel engine near the stern. It is joined straight to the propeller shaft, without a gearbox, and makes only about 100 turns a minute. That is slow, but a large propeller works best when it turns slowly. The push of the propeller comes back along the shaft, and the thrust block passes it to the hull.')],
      [t('Inside one cylinder'), t('A large engine has five to twelve of these cylinders in a row. The piston goes up and down. Its rod ends at the crosshead, which slides between guides and takes all the sideways force, so the piston does not rub hard against the wall. Below it the connecting rod turns the crankshaft: up and down becomes round and round.')],
      [t('Up: squeezing the air'), t('A two-stroke needs only two strokes for one turn: up and down. On the way up the piston covers the ports and the exhaust valve closes. The air is trapped and squeezed from about 4 bar to about 160. Squeezing makes it hot: well over 500 °C. That is why a diesel needs no spark plug. Fuel that meets this air lights by itself.')],
      [t('Down: the power stroke'), t('Near the top, fuel is sprayed in as a fine mist and burns. The hot gas pushes the piston down with the weight of hundreds of cars. The curve shows how the pressure falls as the volume grows. The area inside it is the work of one turn. Every cylinder does this on every turn. In a car, a four-stroke engine, it happens only on every second turn.')],
      [t('Old gas out, fresh air in'), t('Near the bottom the exhaust valve opens and the burnt gas rushes out. Then the piston uncovers the ports, and fresh air sweeps the rest out through the top. This is called scavenging. The exhaust drives a turbine, which turns a compressor that presses in the air. A cooler makes that air denser, so more of it fits in the cylinder.')],
      [t('Clean fuel, warm fuel'), t('Heavy fuel oil is thick and dirty. In the settling tank water and dirt sink to the bottom. The purifier spins the rest out. When cold this oil hardly flows, so a heater brings it to about 140 °C before it is sprayed in. Light marine diesel needs no such heating. New ships may also burn gas or methanol, each with its own tanks and safety rules.')],
      [t('Where the heat goes'), t('About half of the energy in the fuel becomes work, which is very good for an engine. Most of the rest leaves with the exhaust gas, and some of its heat makes steam. Fresh water cools the cylinders and gives its heat to sea water in a cooler. Sea water stays out of the engine, because salt would eat the metal. Oil cools and lubricates the bearings.')],
      [t('Starting and going astern'), t('No electric motor could easily turn such an engine. Compressed air at about 30 bar pushes the pistons down until the engine turns fast enough to fire. To go astern, the engine is stopped and started again the other way round. That takes time and air. The bottles must hold enough for twelve starts without being filled again.')],
      [t('What the engineers watch'), t('Every cylinder should do the same work. One with hotter exhaust than the others may have a leaking valve or a bad injector. Oil pressure and cooling water must be right, or bearings and pistons are ruined within minutes. Oil mist in the crankcase is a warning of a hot bearing, and it can explode. Then the engine must slow down at once.')]] },"""

LAB = {
    'prop': 'Propeller', 'shaft': 'Shaft', 'block': 'Thrust block', 'main': 'Six cylinders in a row', 'rpm': 'About 100 turns a minute', 'push': 'Push on the hull',
    'valve': 'Exhaust valve', 'piston': 'Piston', 'rod': 'Piston rod', 'cross': 'Crosshead', 'conn': 'Connecting rod', 'crank': 'Crankshaft', 'you': 'A person',
    'shut': 'Exhaust valve closed', 'cover': 'Ports covered', 'press': f'Pressure: {AIR[0]} to {AIR[1]} bar', 'temp': 'Temperature: to over 500 °C', 'nospark': 'No spark plug needed',
    'pr': 'Pressure', 'vol': 'Volume', 'lit': 'The fuel lights by itself', 'down': 'The gas pushes down', 'area': 'Yellow area: work',
    'out': 'Burnt gas out', 'in': 'Fresh air in', 'turb': 'Turbine', 'comp': 'Compressor', 'cool': 'Air cooler', 'free': 'The exhaust drives the compressor',
    'bunk': 'Bunker tank', 'settle': 'Settling tank', 'purif': 'Purifier', 'serv': 'Service tank', 'heat': 'Heater: 140 °C', 'eng': 'To the engine', 'dirt': 'Water sinks',
    'fuel': 'Fuel', 'work': 'About half: work', 'exh': 'Exhaust gas', 'wat': 'Water and oil', 'fresh': 'Fresh water', 'cooler': 'Cooler', 'sea': 'Sea water',
    'air': 'Compressed air', 'bar': 'about 30 bar', 'ahead': 'Ahead', 'fwd': 'turns one way', 'astern': 'Astern', 'back': 'turns the other way',
    'each': 'Exhaust temperature of each cylinder', 'hot': 'Too hot: why?', 'oil': 'Oil pressure', 'cw': 'Cooling water', 'mist': 'Oil mist: alarm', 'slow': 'Slow down now'}
LABELS = ', '.join(f"eg_{k}: t('{v}')" for k, v in LAB.items())

if __name__ == '__main__':
    install('engine', 'navigation', svg(), CSS, ENTRY, LABELS, 9)
