"""How it works: lifeboats and liferafts (an-lifeboats). Alarm, lifejacket and suit, boarding, free fall, davits, liferaft, getting in, cold water, waiting for help, drills.

Steps 1, 3, 4 and 6 share one picture of the ship; the others have their own scene (scene2 and so on).
The numbers that the drawings, texts and tests share are checked in tools/tests/lifeboats.test.mjs.
Sources: LSA Code (2017 edition), chapters II, IV and VI; 46 CFR 199.180 and 199.261, the United States rules that follow SOLAS chapter III.
"""
import json
import re
from lessonkit import P, N, SKY, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, GREEN, sky_sea, labels, step_css, wrap_svg, install
from lesson_engine import bg, rect, line
from lesson_fire import man, cross, tick

RED, SKIN, DARK, BLUE, CASE, WOOD = '#C0412A', '#E8C39E', '#24485F', '#3D6F8E', '#F4F6F7', '#C9A36A'
JACKET = (1, 12)            # minutes to put a lifejacket on; mouth above the water (cm)
SUIT = (2, 6, 2)            # minutes to put a suit on; hours of the test in water of 0 to 2 °C; most the body may cool (°C)
DAVIT = (10, 20)            # degrees of trim and of list at which a boat must still be launched
RAFT_N = (18, 1, 4)         # height of the drop test (m); minutes to inflate; greatest depth of the release (m)
COLD = (1, 10, 1)           # minute, minutes, hour
RATION = (1.5, 10000)       # litres of water and kilojoules of food for each person in a raft
DRILL = (1, 3)              # months between drills, and between launches of each lifeboat

WL, DECK = 300, 220
BOAT = (299, 161)          # free-fall boat on its ramp (centre), pointing aft and down
RAFT = 690


def person(x, cls):
    return (f'<g class="{cls}"><circle cx="{x}" cy="{DECK - 19}" r="3.6" fill="{N}"></circle>'
            f'<path d="M{x - 4},{DECK - 15} h8 l1,9 h-10 Z" fill="{ORANGE}" stroke="{N}" stroke-width=".8"></path>'
            f'<path d="M{x - 2},{DECK - 6} V{DECK} M{x + 2},{DECK - 6} V{DECK}" stroke="{N}" stroke-width="1.6"></path></g>')


def boat():
    return ('<g class="lb-boat">'
            f'<path d="M-46,2 Q-50,-8 -38,-14 H34 Q46,-14 46,-2 L42,10 H-36 Q-46,8 -46,2 Z" fill="{ORANGE}" stroke="{N}" stroke-width="1.8"></path>'
            f'<path d="M-30,-14 Q-26,-26 -10,-26 H22 Q32,-26 34,-14" fill="{ORANGE}" stroke="{N}" stroke-width="1.6"></path>'
            + ''.join(f'<rect x="{-20 + k * 12}" y="-22" width="7" height="5" fill="#9FB3BF"></rect>' for k in range(4))
            + f'<path d="M-44,2 H44" stroke="{CREAM}" stroke-width="1.4"></path></g>')


def fig(x, y, k, suit=False):
    """A standing person with feet at (x, y): in warm clothes with a lifejacket, or in an immersion suit."""
    c = ORANGE if suit else BLUE
    limb = 'M-15 -8 L-12 -112 M15 -8 L12 -112 M-30 -196 L-54 -122 M30 -196 L54 -122'
    o = [line(limb, N, 30), line(limb, c, 23), f'<rect x="-36" y="-216" width="72" height="116" rx="18" fill="{c}" stroke="{N}" stroke-width="4"></rect>']
    if suit:
        o += [f'<circle cy="-244" r="33" fill="{c}" stroke="{N}" stroke-width="4"></circle><ellipse cy="-242" rx="19" ry="22" fill="{SKIN}" stroke="{N}" stroke-width="2.4"></ellipse>', line('M0 -212 V-128', YELLOW, 6), line('M-28 -178 H28', '#E6ECEF', 9)]
    else:
        o += [f'<circle cy="-243" r="26" fill="{SKIN}" stroke="{N}" stroke-width="4"></circle><path d="M-27 -250 Q-26 -276 0 -276 Q26 -276 27 -250 Z" fill="{DARK}" stroke="{N}" stroke-width="3"></path>',
              f'<path d="M-42 -214 Q-30 -226 -14 -220 L-6 -190 V-116 H-42 Z M42 -214 Q30 -226 14 -220 L6 -190 V-116 H42 Z" fill="{ORANGE}" stroke="{N}" stroke-width="4" stroke-linejoin="round"></path>', line('M-42 -146 H42', N, 7), line('M-36 -188 H-14 M14 -188 H36', '#E6ECEF', 9), f'<circle class="lb-led" cx="32" cy="-208" r="6" fill="{YELLOW}" stroke="{N}" stroke-width="2"></circle>']
    o.append(f'<circle cx="-13" cy="-246" r="0"></circle><path d="M-8 -246 v1 M8 -246 v1 M-7 -233 Q0 -228 7 -233" stroke="{N}" stroke-width="4" stroke-linecap="round" fill="none"></path>')
    return f'<g transform="translate({x} {y}) scale({k})">' + ''.join(o) + '</g>'


def sea(y, c='#7FB2CC'):
    return f'<rect y="{y}" width="1000" height="{440 - y}" fill="{c}"></rect><path d="M0 {y} ' + 'q12 -6 24 0 t24 0 ' * 21 + f'" fill="none" stroke="{DARK}" stroke-width="2.6"></path>'


def raft(x, y, k=1.0, flip=False):
    tubes = f'<rect x="-96" y="-16" width="192" height="19" rx="9.500" fill="{N}"></rect><rect x="-96" y="1" width="192" height="19" rx="9.500" fill="#3A4C58" stroke="{N}" stroke-width="2"></rect>'
    if flip:
        return f'<g transform="translate({x} {y}) scale({k})">{tubes}<path d="M-60 -18 Q0 -26 60 -18" fill="none" stroke="{N}" stroke-width="3"></path></g>'
    return f'<g transform="translate({x} {y}) scale({k})"><path d="M-84 -14 Q-72 -104 0 -106 Q72 -104 84 -14 Z" fill="{ORANGE}" stroke="{N}" stroke-width="3.4"></path><path d="M-32 -14 Q-32 -68 0 -68 Q32 -68 32 -14 Z" fill="#7A3A12" stroke="{N}" stroke-width="2.4"></path>{tubes}</g>'


def head(x, y, k=1.0, extra=''):
    """Head and lifejacket collar of someone in the water, with the water at y."""
    return f'<g transform="translate({x} {y}) scale({k})"><path d="M-34 14 Q-36 -14 -18 -14 H18 Q36 -14 34 14 Z" fill="{ORANGE}" stroke="{N}" stroke-width="3"></path><circle cy="-28" r="21" fill="{SKIN}" stroke="{N}" stroke-width="3"></circle><path d="M-22 -34 Q-20 -54 0 -54 Q20 -54 22 -34 Z" fill="{DARK}"></path>{extra}</g>'


def scene2():
    o = [bg(), f'<rect y="392" width="1000" height="48" fill="#D3DDE2"></rect><path d="M0 392 H1000" stroke="{N}" stroke-width="3"></path>', fig(130, 392, 1.25), fig(610, 392, 1.25, True)]
    return ''.join(o)


def scene5():
    """A lifeboat lowered down the ship's side by two falls."""
    o = [f'<rect width="1000" height="440" fill="{SKY}"></rect><rect y="120" width="1000" height="320" fill="#3D5A6C"></rect><path d="M0 120 H1000" stroke="{N}" stroke-width="4"></path>', line('M0 96 H1000 ' + ' '.join(f'M{x} 96 V120' for x in range(20, 1000, 40)), N, 1.8)]
    for x in (200, 440):
        o += [line(f'M{x} 120 V52 Q{x} 34 {x + 16} 34 H{x + 24}', N, 17), line(f'M{x} 120 V52 Q{x} 34 {x + 16} 34 H{x + 24}', YELLOW, 11), f'<path class="lb-rope" pathLength="100" d="M{x + 24} 38 V304" fill="none" stroke="{CREAM}" stroke-width="4"></path>']
    o.append(f'<g class="lb-low"><path d="M192 318 H496 Q506 352 470 376 H220 Q184 356 192 318 Z" fill="{ORANGE}" stroke="{N}" stroke-width="4" stroke-linejoin="round"></path><path d="M214 318 Q218 284 260 284 H424 Q470 284 476 318 Z" fill="{ORANGE}" stroke="{N}" stroke-width="4"></path>' + ''.join(f'<rect x="{252 + i * 46}" y="296" width="26" height="12" rx="3" fill="{DARK}"></rect>' for i in range(4)) + line('M194 330 H496', CREAM, 4)
             + ''.join(f'<g class="lb-hook"><path d="M{x} 300 v12 a10 10 0 1 0 12 10" fill="none" stroke="{N}" stroke-width="7" stroke-linecap="round"></path></g>' for x in (224, 464)) + '</g>')
    o.append(sea(362))
    o.append(rect(610, 150, 366, 120, CREAM, 3, 8) + f'<g class="lb-heel" style="transform-origin:676px 214px"><path d="M634 196 H718 L706 238 H646 Z" fill="{RUST}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path><path d="M654 196 V176 H698 V196" fill="#FFFFFF" stroke="{N}" stroke-width="3"></path></g>')
    return ''.join(o)


def scene7():
    o = [bg(), f'<rect width="150" height="440" fill="#3D5A6C"></rect><path d="M150 0 V440" stroke="{N}" stroke-width="5"></path>', line('M176 20 V318 M206 20 V318 ' + ' '.join(f'M176 {y} H206' for y in range(38, 318, 22)), N, 4), sea(330)]
    o += [f'<g class="lb-climb">{man(191, 250, 1.35, ORANGE)}</g>', raft(330, 326, 1.15), line('M150 150 Q200 250 224 314', RUST, 3), head(494, 338, .8, line('M-20 0 L-64 -22', N, 13) + line('M-20 0 L-64 -22', ORANGE, 8))]
    o.append(f'<rect x="572" y="0" width="428" height="440" fill="{SKY}"></rect><path d="M572 0 V440" stroke="{N}" stroke-width="3"></path><rect x="573" y="330" width="427" height="110" fill="#7FB2CC"></rect><path d="M573 330 ' + 'q12 -6 24 0 t24 0 ' * 8 + f'q12 -6 24 0 t18 0" fill="none" stroke="{DARK}" stroke-width="2.6"></path>')
    o.append(f'<g class="lb-turn" style="transform-origin:700px 324px">{raft(800, 324, 1.05, True)}<path d="M860 306 L728 262" stroke="{RUST}" stroke-width="5"></path></g>' + f'<g transform="rotate(-20 706 316)">{man(706, 312, 1.5, ORANGE)}</g>')
    return ''.join(o)


def scene8():
    o = []
    for i, c in enumerate((SKY, '#DCE7ED', '#CBD9E1')):
        o.append(f'<rect x="{i * 334}" width="334" height="440" fill="{c}"></rect>')
    o.append(sea(236) + line('M334 0 V440 M668 0 V440', N, 2.6))
    o.append(head(167, 236, 1.5, f'<ellipse cy="-20" rx="6" ry="8" fill="{N}"></ellipse>' + line('M-8 -33 v1 M8 -33 v1', N, 4)) + f'<g class="lb-puff">{line("M214 176 q14 -8 24 2 M222 196 q16 -6 28 4 M120 176 q-14 -8 -24 2 M112 196 q-16 -6 -28 4", STEEL, 5)}</g>')
    o.append(head(470, 236, 1.5, line('M-8 -30 h5 M4 -30 h5 M-6 -17 h12', N, 4)) + line('M516 246 q26 14 44 6', N, 17) + line('M516 246 q26 14 44 6', ORANGE, 11) + f'<g class="lb-ring"><circle cx="606" cy="238" r="24" fill="none" stroke="{N}" stroke-width="17"></circle><circle cx="606" cy="238" r="24" fill="none" stroke="{CREAM}" stroke-width="11"></circle><circle cx="606" cy="238" r="24" fill="none" stroke="{RED}" stroke-width="11" stroke-dasharray="19 18.700"></circle></g>')
    o.append(line('M812 262 L874 268 L850 316', N, 28) + line('M812 262 L874 268 L850 316', BLUE, 21) + head(834, 236, 1.5, line('M-10 -30 h7 M4 -30 h7 M-5 -16 h10', N, 4)) + line('M800 250 Q836 292 868 252', N, 18) + line('M800 250 Q836 292 868 252', ORANGE, 12))
    return ''.join(o)


def scene9():
    o = [bg(), sea(300), line('M196 316 Q120 330 92 366', N, 3), f'<path d="M96 350 L112 386 L46 402 L36 380 Z" fill="{YELLOW}" stroke="{N}" stroke-width="3" stroke-linejoin="round"></path>']
    o.append(f'<path d="M196 296 Q212 116 356 112 Q500 116 516 296 Z" fill="#F6E3D2" stroke="{ORANGE}" stroke-width="13"></path>' + ''.join(man(x, 294, 1.35, c, f) for x, c, f in ((268, ORANGE, 1), (330, ORANGE, 1), (392, ORANGE, -1), (450, ORANGE, -1))))
    o.append(f'<rect x="176" y="288" width="360" height="25" rx="12" fill="{N}"></rect><rect x="176" y="311" width="360" height="25" rx="12" fill="#3A4C58" stroke="{N}" stroke-width="2.4"></rect><g class="lb-led"><circle cx="356" cy="98" r="9" fill="{YELLOW}" stroke="{N}" stroke-width="3"></circle></g>')
    for i in range(4):
        o.append(rect(570, 24 + i * 100, 412, 82, '#FFFFFF', 2.6, 8))
    o.append(f'<rect x="590" y="44" width="42" height="44" rx="8" fill="{CASE}" stroke="{N}" stroke-width="3"></rect><path d="M611 52 V80 M597 66 H625" stroke="{GREEN}" stroke-width="7"></path>')
    o.append(f'<path d="M611 142 Q632 168 632 176 A21 18 0 0 1 590 176 Q590 168 611 142 Z" fill="{BLUE}" stroke="{N}" stroke-width="3"></path>')
    o.append(rect(589, 246, 44, 40, WOOD, 3, 4) + line('M589 260 H633 M604 246 V286 M619 246 V286', N, 2))
    o.append(line('M603 390 L616 356', N, 13) + line('M603 390 L616 356', RED, 8) + f'<path class="lb-led" d="M616 356 l-8 -12 l9 3 l5 -11 l3 12 l10 1 l-10 8 Z" fill="{YELLOW}" stroke="{N}" stroke-width="2"></path>')
    return ''.join(o)


def scene10():
    o = [bg(), sea(366)]
    o += [line('M250 0 V74', N, 10) + line('M250 0 V74', CREAM, 5), f'<circle cx="250" cy="96" r="24" fill="none" stroke="{N}" stroke-width="16"></circle><circle cx="250" cy="96" r="24" fill="none" stroke="{GREY}" stroke-width="9"></circle>']
    hook = 'M250 214 V176 Q250 158 268 150 Q290 138 284 112 Q276 92 252 100'
    o += [line(hook, N, 30), line(hook, STEEL, 21), f'<circle cx="250" cy="182" r="8" fill="{CREAM}" stroke="{N}" stroke-width="3"></circle>', f'<path class="lb-led" d="M222 88 Q168 150 222 212" fill="none" stroke="{RED}" stroke-width="10" stroke-linecap="round"></path>']
    o.append(f'<path d="M80 250 Q90 208 150 208 H350 Q410 208 420 250 Z M52 250 H448 Q462 300 420 336 H92 Q42 306 52 250 Z" fill="{ORANGE}" stroke="{N}" stroke-width="4" stroke-linejoin="round"></path>' + ''.join(f'<rect x="{124 + i * 66}" y="222" width="38" height="15" rx="4" fill="{DARK}"></rect>' for i in range(4)))
    for i in range(3):
        y = 24 + i * 128
        o.append(rect(550, y, 432, 108, '#FFFFFF', 2.6, 8) + (rect(568, y + 26, 58, 56, CREAM, 3, 5) + f'<rect x="568" y="{y + 26}" width="58" height="16" fill="{RED}" stroke="{N}" stroke-width="3"></rect>' if i < 2 else f'<g>{tick(598, y + 56)}</g>'))
    return ''.join(o)


def svg():
    o = [sky_sea(WL),
         # hull and deck
         f'<path d="M262,{DECK} H1000 V336 H304 Q274,336 266,304 Z" fill="#3D5A6C" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M264,{WL + 4} H1000 V336 H304 Q274,336 266,304 Z" fill="{RUST}"></path>',
         f'<path d="M262,{DECK} H1000 V336 H304 Q274,336 266,304 Z" fill="none" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M262,{DECK - 12} H1000" stroke="{N}" stroke-width="1.2"></path>' + ''.join(f'<path d="M{x},{DECK - 12} V{DECK}" stroke="{N}" stroke-width="1"></path>' for x in range(270, 1000, 22)),
         # accommodation and bridge
         f'<rect x="430" y="96" width="190" height="{DECK - 96}" fill="{CREAM}" stroke="{N}" stroke-width="2"></rect>',
         ''.join(f'<rect x="{442 + k * 22}" y="{y}" width="13" height="9" fill="#9FB3BF"></rect>' for k in range(8) for y in (110, 140, 170)),
         f'<rect x="420" y="84" width="210" height="12" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>',
         f'<rect x="452" y="194" width="14" height="26" fill="{STEEL}"></rect>',
         # free-fall ramp on a frame at the stern
         f'<path d="M352,140 L262,204 M296,180 V{DECK} M340,150 V{DECK}" stroke="{GREY}" stroke-width="6" stroke-linecap="round"></path>',
         f'<path d="M352,140 L262,204" stroke="{N}" stroke-width="1.6"></path>',
         # liferaft canister on the rail
         f'<g class="lb-can"><rect x="{RAFT - 16}" y="{DECK - 30}" width="32" height="16" rx="8" fill="#F4F6F7" stroke="{N}" stroke-width="1.6"></rect>'
         f'<path d="M{RAFT - 6},{DECK - 30} V{DECK - 14} M{RAFT + 6},{DECK - 30} V{DECK - 14}" stroke="{N}" stroke-width="1"></path></g>',
         f'<rect x="{RAFT - 18}" y="{DECK - 14}" width="36" height="6" fill="{STEEL}"></rect>',
         # the raft, inflated
         f'<g class="lb-raft"><ellipse cx="{RAFT}" cy="{WL + 4}" rx="40" ry="9" fill="#2F2F2F" stroke="{N}" stroke-width="1.4"></ellipse>'
         f'<path d="M{RAFT - 34},{WL} Q{RAFT - 32},{WL - 40} {RAFT},{WL - 42} Q{RAFT + 32},{WL - 40} {RAFT + 34},{WL} Z" fill="{ORANGE}" stroke="{N}" stroke-width="1.6"></path>'
         f'<path d="M{RAFT - 10},{WL - 4} Q{RAFT - 10},{WL - 22} {RAFT},{WL - 22} Q{RAFT + 10},{WL - 22} {RAFT + 10},{WL - 4} Z" fill="#7A3A12"></path></g>',
         f'<g class="lb-fall">' + boat() + '</g>',
         # alarm: seven short and one long
         '<g class="o1 lb-alarm" style="--d: 0s">' + ''.join(f'<rect x="{436 + k * 18}" y="50" width="10" height="10" rx="2" fill="{RUST}"></rect>' for k in range(7))
         + f'<rect x="{436 + 7 * 18}" y="50" width="48" height="10" rx="2" fill="{RUST}"></rect></g>']
    for i, x in enumerate((470, 486, 502, 518)):
        o.append(person(x, f'lb-p lb-p{i}'))
    scenes = ((2, scene2), (5, scene5), (7, scene7), (8, scene8), (9, scene9), (10, scene10))
    o = ['<g class="lb-sc lb-s0">' + ''.join(o) + '</g>'] + [f'<g class="lb-sc lb-s{i}">{f()}</g>' for i, f in scenes]
    o.append(labels('lb', [
        (528, 38, 'middle', 1, .5, 'alarm'), (16, 100, 'start', 1, 3, 'boat'), (380, 254, 'middle', 1, 5, 'muster'),
        (230, 60, 'start', 2, .4, 'jack'), (230, 120, 'start', 2, 1.4, 'jon'), (230, 180, 'start', 2, 2.4, 'jup'), (230, 214, 'start', 2, 2.4, 'jup2'), (710, 60, 'start', 2, 3.6, 'suit'), (710, 120, 'start', 2, 4.6, 'son'), (710, 180, 'start', 2, 5.6, 'swarm'), (710, 214, 'start', 2, 5.6, 'swarm2'),
        (16, 100, 'start', 3, 1, 'board'), (24, 400, 'start', 4, 5, 'dropped'),
        (490, 64, 'start', 5, .4, 'davits'), (740, 204, 'start', 5, 2, 'list'), (740, 240, 'start', 5, 2, 'list2'), (300, 420, 'middle', 5, 5.6, 'hooks'), (610, 420, 'start', 5, 4, 'gently'),
        (RAFT, 372, 'middle', 6, 4, 'raft'), (984, DECK - 42, 'end', 6, .5, 'canister'),
        (226, 60, 'start', 7, .5, 'ladder'), (226, 96, 'start', 7, 1.6, 'dry'), (340, 412, 'middle', 7, 3, 'pull'), (786, 60, 'middle', 7, 4.4, 'upside'), (786, 104, 'middle', 7, 5.6, 'stand'), (786, 140, 'middle', 7, 5.6, 'strap'), (786, 412, 'middle', 7, 7, 'lee'),
        (167, 58, 'middle', 8, .3, 'm1'), (167, 380, 'middle', 8, .8, 'c1'), (167, 416, 'middle', 8, .8, 'c1b'), (501, 58, 'middle', 8, 3, 'm10'), (501, 380, 'middle', 8, 3.5, 'c2'), (501, 416, 'middle', 8, 3.5, 'c2b'), (834, 58, 'middle', 8, 6, 'h1'), (834, 380, 'middle', 8, 6.5, 'c3'), (834, 416, 'middle', 8, 6.5, 'c3b'),
        (356, 66, 'middle', 9, .4, 'canopy'), (130, 422, 'start', 9, 1.6, 'drogue'), (650, 74, 'start', 9, 3, 'sick'), (650, 174, 'start', 9, 4, 'water'), (650, 274, 'start', 9, 5, 'food'), (650, 374, 'start', 9, 6, 'signal'),
        (646, 70, 'start', 10, .5, 'dm'), (646, 108, 'start', 10, .5, 'dm2'), (646, 198, 'start', 10, 2.4, 'dq'), (646, 236, 'start', 10, 2.4, 'dq2'), (646, 326, 'start', 10, 4.4, 'dh'), (646, 364, 'start', 10, 4.4, 'dh2'), (290, 60, 'start', 10, 1.4, 'hook'), (190, 150, 'end', 10, 5.4, 'strapsafe')]))
    return wrap_svg(''.join(o))


S = '.an.an-lifeboats'
bx, by = BOAT
fall = [(0, bx, by, -35), (14, 262, 188, -35), (30, 214, 286, -58), (44, 178, 338, -42), (62, 132, 306, -8), (78, 104, 296, 0), (100, 70, 296, 0)]
CSS = [step_css(S, 10),
       f'{S}.c1 .lb-alarm{{animation:an-fade .3s both,an-pulse .9s .3s ease-in-out 5}}',
       f'{S} .lb-fall{{transform:translate({bx}px,{by}px) rotate(-35deg)}}',
       f'{S}.r4 .lb-fall{{transform:translate(70px,296px)}}',
       f'{S}.c4 .lb-fall{{animation:lb-fall 6s 1s both}}@keyframes lb-fall{{'
       + ''.join(f'{p}%{{transform:translate({x}px,{y}px) rotate({a}deg);animation-timing-function:{"ease-in" if p < 30 else "ease-out"}}}' for p, x, y, a in fall) + '}',
       # people: out of the accommodation to the muster station, then into the boat
       f'{S} .lb-p{{opacity:0}}{S}.r1 .lb-p{{opacity:1}}{S}.r3 .lb-p{{opacity:0}}',
       # raft: canister falls, raft inflates
       f'{S} .lb-raft{{opacity:0;transform-box:fill-box;transform-origin:50% 100%}}{S}.r6 .lb-raft{{opacity:1}}',
       f'{S}.c6 .lb-raft{{animation:lb-inflate 1.6s 2.4s ease-out both}}@keyframes lb-inflate{{from{{opacity:1;transform:scale(.15)}}to{{opacity:1;transform:none}}}}',
       f'{S}.r6 .lb-can{{opacity:0}}{S}.c6 .lb-can{{animation:lb-drop 2.4s ease-in both}}@keyframes lb-drop{{0%{{opacity:1;transform:none}}30%{{opacity:1;transform:translateY(-6px)}}95%{{opacity:1;transform:translateY({WL - DECK + 26}px)}}100%{{opacity:0;transform:translateY({WL - DECK + 26}px)}}}}']
for i, x in enumerate((470, 486, 502, 518)):
    to = 360 + i * 14 - x
    CSS.append(f'{S}.r1 .lb-p{i}{{transform:translateX({to}px)}}{S}.c1 .lb-p{i}{{animation:lb-walk{i} 3s {1 + i * 0.4:.1f}s ease-in-out both}}'
               f'@keyframes lb-walk{i}{{from{{opacity:0;transform:translateX(-20px)}}15%{{opacity:1}}to{{opacity:1;transform:translateX({to}px)}}}}'
               f'{S}.c3 .lb-p{i}{{animation:lb-board{i} 2s {0.8 + i * 0.6:.1f}s ease-in both}}'
               f'@keyframes lb-board{i}{{from{{opacity:1;transform:translateX({to}px)}}80%{{opacity:1}}to{{opacity:0;transform:translate({344 - x}px,-44px)}}}}')
every = lambda c, ks: ','.join(f'{S}.c{i} .{c}' for i in ks)
CSS += [f'{S} .lb-sc{{opacity:0}}' + ','.join(f'{S}.c{i} .lb-s{0 if i in (1, 3, 4, 6) else i}' for i in range(1, 11)) + '{opacity:1}',
        every('lb-led', (2, 9, 10)) + '{animation:lb-led 1.3s ease-in-out infinite alternate}@keyframes lb-led{from{opacity:1}to{opacity:.35}}',
        f'{S}.c5 .lb-low{{animation:lb-low 5s .4s ease-in-out both}}@keyframes lb-low{{from{{transform:translateY(-190px)}}to{{transform:none}}}}',
        f'{S} .lb-rope{{stroke-dasharray:100}}{S}.c5 .lb-rope{{animation:lb-rope 5s .4s ease-in-out both}}@keyframes lb-rope{{from{{stroke-dashoffset:71.4}}to{{stroke-dashoffset:0}}}}',
        f'{S} .lb-heel{{transform:rotate(12deg)}}{S}.c5 .lb-heel{{animation:lb-heel 2.4s ease-in-out infinite alternate}}@keyframes lb-heel{{from{{transform:rotate(-20deg)}}to{{transform:rotate(20deg)}}}}',
        f'{S}.c7 .lb-climb{{animation:lb-climb 6s ease-in-out both}}@keyframes lb-climb{{from{{transform:translateY(-160px)}}to{{transform:none}}}}',
        f'{S} .lb-turn{{transform:rotate(-16deg)}}{S}.c7 .lb-turn{{animation:lb-turn 2.6s 5s ease-in-out both}}@keyframes lb-turn{{from{{transform:none}}to{{transform:rotate(-16deg)}}}}',
        f'{S}.c8 .lb-puff{{animation:lb-puff .5s ease-in-out infinite alternate}}@keyframes lb-puff{{from{{opacity:.2;transform:none}}to{{opacity:1;transform:translateY(-6px)}}}}',
        f'{S}.c8 .lb-ring{{animation:lb-ring 5s ease-in-out both}}@keyframes lb-ring{{from{{transform:translateX(-22px)}}to{{transform:none}}}}']
CSS = ''.join(CSS)

ENTRY = """{ id: 'lifeboats', cls: 'an-lifeboats', ms: 12000, words: ['muster-station', 'immersion-suit', 'davit', 'sea-anchor', 'stern'], title: t('Lifeboats and liferafts'), steps: [
      [t('General alarm'), t('Seven or more short blasts and one long blast, on the ship\\'s whistle and the alarm bells: the general alarm. Everyone puts on warm clothes and a lifejacket and goes to their muster station, where people are counted. Passengers practise this before the ship leaves, or just as she does. The ship is the best lifeboat, so only the master gives the order to leave her.')],
      [t('Dress for the water'), t('A lifejacket must be easy to put on in 1 minute. It turns you onto your back and holds your mouth about 12 cm above the water, even if you have passed out. An immersion suit covers the whole body except the face, and goes on in 2 minutes. In a test at 0 to 2 °C, a warm suit must keep the body from cooling by more than 2 °C in 6 hours.')],
      [t('Into the lifeboat'), t('A cargo ship has lifeboat places for everyone on each side, because a ship that leans over may be able to use only one side. Or she has one free-fall boat at the stern, and liferafts for everyone on each side. In a free-fall boat everyone sits facing aft, strapped in tight, with the head against the seat.')],
      [t('Free fall'), t('Released from inside, the boat slides off its ramp and drops into the sea. It dives under, comes up again clear of the ship and motors away. It can be launched quickly, even while the ship is still moving. Its engine must run for 24 hours at 6 knots.')],
      [t('Down on two wires'), t('Other lifeboats hang from davits, two arms that swing the boat out over the side. Its weight alone takes it down, held back by a brake. This must still work when the ship leans over by 20°. The boat hangs on two hooks. Both must open together, and only when the boat is afloat: if one opens early, the boat falls.')],
      [t('Liferafts'), t('Inflatable liferafts are packed in canisters on deck. First their line is tied to the ship. Thrown over the side, the raft inflates within about 1 minute when that line is pulled hard. If the ship sinks first, a hydrostatic release sets the canister free before it is 4 metres under water, and the raft floats up and inflates by itself.')],
      [t('Getting in'), t('Climb down a ladder into the raft if you can. Whoever stays dry stays warm. Those already on board pull in the others, and then cut the line to the ship. A raft may land upside down. One person can turn it: stand on the edge where the gas bottle is, hold the strap and lean back, with the wind blowing towards you from the other side.')],
      [t('Cold water: 1, 10, 1'), t('In very cold water you gasp and cannot control your breath for about 1 minute. Hold on, float, and wait until it passes. Then you have about 10 minutes in which your hands and legs still work: use them to get out. It takes about 1 hour before the cold makes you pass out. Pull up your knees, keep your arms close, and stay still. The times differ from person to person.')],
      [t('Waiting for help'), t('Put out the sea anchor, so that the raft drifts slowly and does not turn over. Close the canopy and dry the floor. Take tablets against seasickness at once, because vomiting costs water. A raft carries 1.5 litres of water and 10,000 kJ of food for each person. Never drink seawater. Save the flares until you see a ship or an aircraft.')],
      [t('Practise, with care'), t('Every crew member takes part in a drill each month, and each lifeboat goes into the water every 3 months. These drills have killed people, often because a hook was not fully closed. So the crew check both hooks, a safety strap can hold the boat while it hangs, and it is first lowered with nobody on board.')]] },"""

LAB = {
    'alarm': 'General alarm', 'boat': 'Free-fall lifeboat', 'muster': 'Muster station',
    'jack': 'Lifejacket', 'jon': 'On in 1 minute', 'jup': 'Holds your mouth', 'jup2': '12 cm above the water', 'suit': 'Immersion suit', 'son': 'On in 2 minutes', 'swarm': 'Tested for 6 hours', 'swarm2': 'at 0 to 2 °C',
    'board': 'Crew board the lifeboat', 'dropped': 'Dropped into the sea',
    'davits': 'Davits', 'list': 'Must work with', 'list2': 'the ship at 20°', 'hooks': 'Both hooks open together, afloat', 'gently': 'Its own weight, and a brake',
    'raft': 'Liferaft inflates', 'canister': 'Liferaft canister',
    'ladder': 'Down the ladder', 'dry': 'Dry means warm', 'pull': 'Pull in the others', 'upside': 'Upside down?', 'stand': 'Stand on the edge,', 'strap': 'pull the strap', 'lee': 'Let the wind help',
    'm1': '1 minute', 'c1': 'You gasp:', 'c1b': 'float and hold on', 'm10': '10 minutes', 'c2': 'Hands still work:', 'c2b': 'get out', 'h1': '1 hour', 'c3': 'Knees up,', 'c3b': 'stay still',
    'canopy': 'Close the canopy', 'drogue': 'Sea anchor', 'sick': 'Seasickness tablets', 'water': '1.5 litres of water each', 'food': '10,000 kJ of food each', 'signal': 'Save the flares',
    'dm': 'Every month:', 'dm2': 'a drill for everyone', 'dq': 'Every 3 months:', 'dq2': 'each boat in the water', 'dh': 'Check both hooks', 'dh2': 'before anyone boards', 'hook': 'Hook', 'strapsafe': 'Safety strap'}
LABELS = ', '.join(f"lb_{k}: t('{v}')" for k, v in LAB.items())

TERMS = [
    ('muster-station', 'Muster station', 'The place on board where people gather and are counted when the general alarm sounds. Signs show the way.', ['muster station', 'muster stations']),
    ('immersion-suit', 'Immersion suit', 'A waterproof suit that covers the body except the face. It keeps out cold water, and a warm one slows the cooling of the body for hours.', ['immersion suit', 'immersion suits']),
    ('davit', 'Davit', 'An arm on deck that swings a boat out over the side and lowers it. A lifeboat usually hangs from two.', ['davit', 'davits']),
    ('sea-anchor', 'Sea anchor', 'A small cone of cloth on a line, towed in the water. It slows the drift of a raft or boat and keeps it from turning over.', ['sea anchor', 'sea anchors']),
]


def glossary():
    """Words on lifeboats, after the words on enclosed spaces, between markers."""
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:lifeboats\*/.*?/\*end G:lifeboats\*/', '', s, flags=re.S)
    m = '/*end G:enclosed*/'
    e = s.index(m) + len(m)
    rows = '\n'.join('  { id: "%s", cat: "Safety on board", term: "%s", def: "%s", kw: %s },' % (i, a, d, json.dumps(k)) for i, a, d, k in TERMS)
    open(P, 'w', encoding='utf-8').write(s[:e] + '\n  /*G:lifeboats*/\n' + rows + '\n  /*end G:lifeboats*/' + s[e:])


if __name__ == '__main__':
    glossary()
    install('lifeboats', 'loadline', svg(), CSS, ENTRY, LABELS, 10)
