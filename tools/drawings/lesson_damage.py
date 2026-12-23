"""How it works: damage stability (an-damage). A flooded hold, lost buoyancy against added weight, permeability, trim and heel, where the bulkheads are.

The numbers of steps 2 to 4 belong to a box 100 m x 20 m x 10 m, draught 6 m, KG 6.5 m, with a flooded space 20 m long amidships,
10 m long at the bow, or 20 m long and 5 m wide at one side. tools/tests/damage.test.mjs works them out again.
"""
import math
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, ORANGE, YELLOW, labels, step_css, arrow, wrap_svg, install

FLOOD, RED, PUSH, GREEN = '#5BA3C9', '#9A3A1E', '#1F6FB2', '#2E7D4F'
BOW, STERN, MEAN = 9.47, 4.38, 6.92     # draughts with the end space flooded (m)
HEEL, MID = 12.23, 6.40                 # heel (degrees) and depth on the centre line with the side space flooded (m)


def rect(x, y, w, h, f, extra=f'stroke="{N}" stroke-width="2"'):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{f}" {extra}></rect>'


def sea(y, h):
    return rect(0, y, 1000, h, SEA, '') + f'<path d="M0,{y} ' + ' '.join('q12,-4 24,0 t24,0' for _ in range(21)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>'


HULL = 'M100 -70 H908 L888 -8 Q925 2 918 32 Q912 58 884 60 H170 Q130 55 118 15 L100 -10 Z'
BH = (175, 290, 415, 540, 665, 822)     # bulkheads: aft peak, engine room, three between the holds, collision


def ship(inner='', bulkheads=True):
    """A ship cut open along her length, bow to the right; y = 0 is the waterline."""
    o = [rect(182, -142, 92, 72, CREAM), rect(168, -152, 116, 14, CREAM), rect(196, -178, 24, 26, RUST)]
    o += [rect(200 + i * 20, -124, 11, 9, '#9FB3BF', '') for i in range(4)] + [rect(200 + i * 20, -102, 11, 9, '#9FB3BF', '') for i in range(4)]
    o += [rect(x + 16, -80, w - 32, 10, STEEL) for x, w in ((290, 125), (415, 125), (540, 125), (665, 157))]
    o.append(f'<path d="{HULL}" fill="{CREAM}"></path>' + inner)
    o.append(f'<path d="M172 44 H912" stroke="{N}" stroke-width="2"></path>')
    if bulkheads:
        o += [bulkhead(x) for x in BH]
    o.append(f'<path d="{HULL}" fill="none" stroke="{N}" stroke-width="5" stroke-linejoin="round"></path>')
    return ''.join(o)


def bulkhead(x):
    return f'<path d="M{x} -70 V{57 if x > 170 else 50}" stroke="{N}" stroke-width="4"></path>'


def scene1():
    water = rect(540, -11, 125, 55, FLOOD, 'class="dm-fill"')
    hole = f'<path d="M588 10 l10 -9 l7 8 l12 -5 l-3 11 l10 7 l-13 3 l-4 10 l-9 -7 l-11 4 l3 -11 z" fill="{N}"></path>'
    return (sea(250, 190) + '<g transform="translate(0 250)"><g class="dm-sink">' + ship(water) + hole + '</g></g>'
            + '<g class="dm-pop" style="--d: .5s">' + arrow(604, 372, 604, 300, '', RUST, 4, 13) + '</g>')


def scene2():
    k, x0, o = 7.2, 140, []
    for i, wl in enumerate((132, 342)):
        top, bot, a, b = wl - 2.5 * k, wl + 7.5 * k, x0 + 40 * k, x0 + 60 * k
        o.append(sea(wl, 82 + 16 * i))
        if i == 0:      # the damaged part belongs to the sea
            o += [rect(x0, top, 40 * k, 10 * k, CREAM), rect(b, top, 40 * k, 10 * k, CREAM),
                  f'<path d="M{a} {top} H{b} M{a} {bot} H{b}" stroke="{N}" stroke-width="2" stroke-dasharray="7 6"></path>']
            o += ['<g class="dm-pop" style="--d: 1.2s">' + ''.join(arrow(x, bot + 24, x, bot - 14, '', GREEN, 4, 11) for x in (212, 284, 356, 644, 716, 788)) + '</g>']
        else:           # the water belongs to the ship
            o += [rect(x0, top, 100 * k, 10 * k, CREAM), rect(a, wl, 20 * k, 7.5 * k, FLOOD, ''),
                  f'<path d="M{a} {top} V{bot} M{b} {top} V{bot}" stroke="{N}" stroke-width="2"></path>', rect(x0, top, 100 * k, 10 * k, 'none')]
            o += ['<g class="dm-pop" style="--d: 3.2s">' + arrow(500, wl + 32, 500, bot + 24, '', RUST, 4, 11) + '</g>']
        o.append(arrow(880, wl + 27, 880, wl + 1, '', N, 2, 7) + arrow(880, wl + 27, 880, bot, '', N, 2, 7) + f'<path d="M864 {bot} H896" stroke="{N}" stroke-width="1.6"></path>')
    return ''.join(o)


def scene3():
    o, wl = [sea(124, 100)], 124
    for x0, T, cargo in ((50, 7.5, 0), (550, 6.98, 1)):
        top, bot, a = wl - (10 - T) * 10, wl + T * 10, x0 + 100
        o += [rect(x0, top, 400, 100, CREAM), rect(a, wl, 200, T * 10, FLOOD, '')]
        if cargo:
            o += [rect(a + 8 + c * 47, bot - 26 - r * 26, 42, 25, (ORANGE, YELLOW, STEEL)[(c + r) % 3], f'stroke="{N}" stroke-width="1.2"') for r, n in ((0, 4), (1, 3)) for c in range(n)]
        o.append(f'<path d="M{a} {top} V{bot} M{a + 200} {top} V{bot}" stroke="{N}" stroke-width="3"></path>' + rect(x0, top, 400, 100, 'none', f'stroke="{N}" stroke-width="3"'))
    o.append(rect(0, 224, 1000, 216, CREAM, '') + f'<path d="M0 224 H1000" stroke="{N}" stroke-width="1.4"></path>')
    for i, p in enumerate((95, 85, 70)):
        y = 284 + i * 48
        o.append(rect(500, y, 380, 30, '#FFFFFF', f'stroke="{N}" stroke-width="1.6"') + f'<g class="dm-pop" style="--d: {1.4 + i * .8:.1f}s">' + rect(500, y, 3.8 * p, 30, FLOOD)
                 + f'<text x="894" y="{y + 22}" class="dm-num">{p}%</text></g>')
    return ''.join(o)


def scene4():
    k, q, wl = 5.6, 13, 220
    tilt = math.degrees(math.atan((BOW - STERN) / 100))
    lev = lambda x, a: -x * math.tan(math.radians(a))
    side = [rect(-50 * k, -(10 - MEAN) * k, 100 * k, 10 * k, CREAM, ''),
            f'<path d="M{40 * k} {MEAN * k:.1f} V{lev(40 * k, tilt):.1f} L{50 * k} {lev(50 * k, tilt):.1f} V{MEAN * k:.1f} Z" fill="{FLOOD}"></path>',
            f'<path d="' + ' '.join(f'M{x * k:.1f} {-(10 - MEAN) * k:.1f} v{10 * k}' for x in (-20, 10, 40)) + f'" stroke="{N}" stroke-width="2.4"></path>',
            rect(-50 * k, -(10 - MEAN) * k, 100 * k, 10 * k, 'none', f'stroke="{N}" stroke-width="3"')]
    end = [rect(-10 * q, -(10 - MID) * q, 20 * q, 10 * q, CREAM, ''),
           f'<path d="M{5 * q} {MID * q:.1f} V{lev(5 * q, HEEL):.1f} L{10 * q} {lev(10 * q, HEEL):.1f} V{MID * q:.1f} Z" fill="{FLOOD}"></path>',
           f'<path d="M{5 * q} {-(10 - MID) * q:.1f} v{10 * q} M{-5 * q} {-(10 - MID) * q:.1f} v{10 * q}" stroke="{N}" stroke-width="2.4"></path>',
           rect(-10 * q, -(10 - MID) * q, 20 * q, 10 * q, 'none', f'stroke="{N}" stroke-width="3"')]
    return (sea(wl, 220) + f'<g transform="translate(320 {wl})"><g class="dm-trim" transform="rotate({tilt:.2f})">' + ''.join(side) + '</g></g>'
            + f'<g transform="translate(805 {wl})"><g class="dm-heel" transform="rotate({HEEL})">' + ''.join(end) + '</g></g>')


def scene5():
    lead = lambda x, y1, y2: f'<path d="M{x} {y1} V{y2}" stroke="{RUST}" stroke-width="2" stroke-dasharray="5 4"></path>'
    hot = lambda x: f'<path d="M{x} 192 V318" stroke="{RUST}" stroke-width="7"></path>'
    o = [sea(262, 178), '<g transform="translate(0 262)">' + ship(rect(175, -70, 115, 128, '#F1D9B8', ''), False) + '</g>']
    for d, xs, tail in ((.8, (822,), lead(822, 112, 190)), (2.4, (175,), lead(175, 320, 356)), (3.6, (290,), ''), (5, (415, 540, 665), ''.join(lead(x, 320, 356) for x in (415, 540, 665)))):
        o.append(f'<g class="dm-pop" style="--d: {d}s">' + ''.join(hot(x) for x in xs) + tail + '</g>')
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>']
    o += [f'<g class="dm-sc dm-s{i + 1}">{f()}</g>' for i, f in enumerate((scene1, scene2, scene3, scene4, scene5))]
    o.append(labels('dm', [
        (604, 400, 'middle', 1, .8, 'hole'), (940, 60, 'end', 1, 3, 'dry'),
        (140, 58, 'start', 2, .5, 'lost'), (140, 88, 'start', 2, 1.2, 'lost2'), (900, 164, 'start', 2, 2, 'd1'),
        (140, 268, 'start', 2, 2.6, 'add'), (140, 298, 'start', 2, 3.2, 'add2'), (900, 374, 'start', 2, 4, 'd2'),
        (250, 52, 'middle', 3, .5, 'empty'), (750, 52, 'middle', 3, .8, 'cargo'), (60, 262, 'start', 3, 1.2, 'fill'),
        (60, 306, 'start', 3, 1.4, 'p1'), (60, 354, 'start', 3, 2.2, 'p2'), (60, 402, 'start', 3, 3, 'p3'),
        (320, 70, 'middle', 4, .5, 'end'), (320, 330, 'middle', 4, 2, 'end2'), (805, 70, 'middle', 4, .8, 'side'), (805, 370, 'middle', 4, 2.4, 'side2'),
        (940, 100, 'end', 5, .8, 'coll'), (110, 382, 'start', 5, 2.4, 'peak'), (232, 262, 'middle', 5, 3.6, 'eng'), (540, 382, 'middle', 5, 5, 'hold')]))
    return wrap_svg(''.join(o))


S = '.an.an-damage'
CSS = ''.join([
    step_css(S, 5),
    f'{S} .dm-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .dm-s{i}' for i in range(1, 6)) + '{opacity:1}',
    f'{S} text.dm-num{{font-size:20px;font-weight:800}}',
    '@keyframes dm-in{from{opacity:0}to{opacity:1}}',
    ''.join(f'{S}.c{i} .dm-s{i} .dm-pop{{animation:dm-in .8s var(--d,0s) both}}' for i in (1, 2, 3, 5)),
    '@keyframes dm-rise{from{transform:scaleY(0)}to{transform:none}}@keyframes dm-down{from{transform:none}to{transform:translateY(11px)}}',
    f'{S} .dm-fill{{transform-origin:0 44px}}{S} .dm-sink{{transform:translateY(11px)}}{S}.c1 .dm-fill{{animation:dm-rise 5s 1.2s ease-out both}}{S}.c1 .dm-sink{{animation:dm-down 5s 1.2s ease-out both}}',
    '@keyframes dm-level{from{transform:translateY(-5px)}}',
    f'{S}.c4 .dm-trim,{S}.c4 .dm-heel{{animation:dm-level 4s .8s ease-in-out both}}',
])

ENTRY = """{ id: 'damage', cls: 'an-damage', ms: 11000, words: ['bulkhead', 'permeability', 'buoyancy', 'trim', 'list'], title: t('Damage stability'), steps: [
      [t('Water comes in'), t('A hole below the waterline lets the sea in. Watertight bulkheads keep the water in one space. That part of the hull no longer helps to carry the ship, so she sinks a little deeper until the rest of the hull carries her weight. Without bulkheads the water would run through the whole ship.')],
      [t('Two ways to work it out'), t('Take a box-shaped ship, 100 m long with a draught of 6 m. An empty space 20 m long floods amidships. Lost buoyancy: that space now belongs to the sea, and the other 80 m must carry the ship. Added weight: the hull is whole, but has 3,075 t of water on board. Both give the same new draught, 7.5 m.')],
      [t('Permeability'), t('A space with cargo or machines in it has less room for water. Permeability is the part of a space that water can fill. With cargo in the flooded space of our ship, 70% of it can fill, and she sinks to 7.0 m instead of 7.5 m. The safety rules give a value for each kind of space.')],
      [t('Trim and heel'), t('Water amidships makes her sink level. Water at one end tips her: here a flooded space of only 10 m takes the bow from 6 m to 9.5 m. Water at one side makes her heel. If the sea reaches the top of a bulkhead or an open door, the next space floods too. That is how the Titanic was lost in 1912.')],
      [t('Why the bulkheads are where they are'), t('The bow is hit most often, so the collision bulkhead stands close behind it, at about 5 to 8% of the length. The aft peak bulkhead guards the place where the propeller shaft leaves the hull. The engine room has a bulkhead at each end. The others keep each hold short enough that the ship can float with a space flooded.')]] },"""

LABELS = ("dm_hole: t('The sea comes in here'), dm_dry: t('The other spaces stay dry'), "
          "dm_lost: t('Lost buoyancy: the damaged part belongs to the sea'), dm_lost2: t('80 m of hull carries the ship'), dm_d1: t('7.5 m'), "
          "dm_add: t('Added weight: the water belongs to the ship'), dm_add2: t('3,075 t more on board'), dm_d2: t('7.5 m'), "
          "dm_empty: t('Empty space: draught 7.5 m'), dm_cargo: t('With cargo: draught 7.0 m'), dm_fill: t('How much of a space can water fill?'), "
          "dm_p1: t('Empty tank'), dm_p2: t('Engine room'), dm_p3: t('Hold with dry cargo, fully loaded ship'), "
          "dm_end: t('Water at one end: she trims'), dm_end2: t('Stern 4.4 m, bow 9.5 m deep'), dm_side: t('Water at one side: she heels'), dm_side2: t('Heel 12°'), "
          "dm_coll: t('Collision bulkhead'), dm_peak: t('Aft peak bulkhead'), dm_eng: t('Engine room'), dm_hold: t('Bulkheads between the holds')")

if __name__ == '__main__':
    install('damage', 'hydro', svg(), CSS, ENTRY, LABELS, 5)
