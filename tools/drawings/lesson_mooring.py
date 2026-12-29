"""How it works: mooring lines (an-moor), steps 6 and 7: a line that breaks, and staying safe on the mooring deck.

Steps 1 to 5 are hand-written in Main.dc.html.
Sources: MAIB report 13/2017, 1.11.3 and synopsis (speed of a rope end, whole deck a danger zone, officer hurt in a place marked as safe, line broken below a quarter
of its rated strength, wear hidden by the jacket); IMO MSC.1/Circ.1619, 5.1.9 and 5.1.10 (mooring areas are potential snap-back zones).
"""
from lessonkit import N, SEA, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, arrow, labels, scene_css, wrap_svg, extend
from lesson_engine import bg, rect, line
from lesson_fire import cross, man

RED, DECK, ROPE = '#C0412A', '#D3DAD0', '#E8DDBF'
SNAP = 200          # metres a second: a rope end can go faster than this
WINCH, ROLLER, LEAD, POST = (190, 96), (640, 96), (560, 262), (300, 392)


def rope(d, w=9, c=ROPE, extra=''):
    return line(d, N, w + 5, extra) + line(d, c, w, extra)


def seen(x, y, c=ORANGE):
    """A person seen from above: shoulders and helmet."""
    return f'<g transform="translate({x} {y})"><ellipse rx="25" ry="13" fill="{c}" stroke="{N}" stroke-width="3"></ellipse><circle r="11" fill="{YELLOW}" stroke="{N}" stroke-width="3"></circle></g>'


def s6():
    wx, wy = WINCH
    rx, ry = ROLLER
    lx, ly = LEAD
    px, py = POST
    o = [f'<rect width="1000" height="440" fill="{DECK}"></rect><rect class="mr-red" width="1000" height="262" fill="{RED}"></rect>',
         f'<rect y="262" width="1000" height="12" fill="{N}"></rect><rect y="274" width="1000" height="66" fill="{SEA}"></rect><rect y="340" width="1000" height="100" fill="#CFC6B4"></rect><path d="M0 340 H1000" stroke="#8E8471" stroke-width="4"></path>']
    o.append(f'<g class="mr-fan"><path d="M{rx} {ry} L{lx} {ly} A182 182 0 0 0 {rx + 168} {ry + 70} Z" fill="{RED}" fill-opacity=".45"></path>' + line(f'M{lx + 22} {ly - 18} A160 160 0 0 0 {rx + 142} {ry + 66}', RED, 6) + arrow(rx + 134, ry + 84, rx + 146, ry + 56, color=RED, w=6, head=17) + '</g>')
    o.append(rect(wx - 74, wy - 38, 148, 76, STEEL, 3, 6) + rect(wx - 44, wy - 30, 88, 60, ROPE, 3) + line(' '.join(f'M{wx - 32 + i * 16} {wy - 28} V{wy + 28}' for i in range(5)), GREY, 2))
    o.append(rect(lx - 26, 252, 52, 30, GREY, 3, 8) + f'<circle cx="{px}" cy="{py}" r="21" fill="#33444F" stroke="{N}" stroke-width="3"></circle><circle cx="{px}" cy="{py}" r="9" fill="#6B7B86"></circle>')
    o.append(f'<g class="mr-tight">{rope(f"M{wx + 44} {wy - 20} H{rx} Q{rx + 26} {wy - 8} {rx + 12} {ry + 20} L{lx} {ly} L{px + 12} {py - 18}")}</g>')
    o.append(f'<g class="mr-free">{rope(f"M{wx + 44} {wy - 20} Q330 40 400 88 T520 60 Q590 70 {rx + 4} {ry - 24} Q700 60 740 118 T828 150")}{rope(f"M{px + 12} {py - 18} Q370 340 392 372 T470 366")}</g>')
    o.append(f'<circle cx="{rx}" cy="{ry}" r="19" fill="{GREY}" stroke="{N}" stroke-width="3"></circle><circle cx="{rx}" cy="{ry}" r="6" fill="{N}"></circle>')
    o.append(f'<g class="mr-man">{seen(760, 176)}</g>')
    return ''.join(o)


def s7():
    o = [bg()] + [rect(12 + i * 330, 16, 316, 408, '#FFFFFF', 2.4, 10) + line(f'M{30 + i * 330} 316 H{310 + i * 330}', STEEL, 6) for i in range(3)]
    # a foot in a loop
    o.append(rope('M24 312 H120 Q96 280 170 276 Q250 280 216 306 Q190 322 128 312 H314', 8) + man(172, 302, 3, ORANGE) + rope('M118 306 Q160 326 222 302', 8) + f'<g class="mr-x">{cross(284, 68, 20)}</g>')
    # stepping over a tight line
    o.append(f'<g transform="translate(330 0)">{rect(28, 250, 34, 62, STEEL, 3, 5)}{rect(278, 250, 34, 62, STEEL, 3, 5)}{man(170, 302, 3, ORANGE)}<g class="mr-hum">{rope("M46 262 H296", 8, YELLOW)}</g><g class="mr-x">{cross(284, 68, 20)}</g></g>')
    # worn inside its cover
    strands = ''.join(line(f'M{774 + i * 3} {158 + i * 15} Q{800 + i * 6} {150 + i * 20} {826 - (i % 3) * 9} {146 + i * 19}', RUST if i % 2 else '#A98C5A', 6) + line(f'M{934 - i * 3} {158 + i * 15} Q{902 - i * 5} {166 + i * 12} {866 + (i % 3) * 9} {150 + i * 18}', RUST if i % 2 else '#A98C5A', 6) for i in range(5))
    o.append(rect(684, 146, 92, 86, ROPE, 3.4, 8) + rect(932, 146, 44, 86, ROPE, 3.4, 8) + line('M700 150 L736 228 M728 150 L764 228 M944 150 L970 206', GREY, 3) + strands
             + f'<g class="mr-lens"><circle cx="846" cy="190" r="70" fill="#FFFFFF" fill-opacity=".18" stroke="{N}" stroke-width="9"></circle>{line("M896 242 L936 288", N, 17)}</g>')
    return ''.join(o)


LAB = {'tight': 'Tight line', 'breaks': 'It breaks', 'fast': 'Faster than 200 m/s', 'zone': 'Whole deck: danger',
       'loop': 'Never in a loop', 'over': 'Not over a tight line', 'worn': 'Worn out inside'}
LABELS = ', '.join(f"mr_{k}: t('{v}')" for k, v in LAB.items())
TXT = labels('mr', [(400, 134, 'middle', 6, .3, 'tight'), (500, 330, 'start', 6, 3, 'breaks'), (984, 38, 'end', 6, 3.8, 'fast'), (30, 238, 'start', 6, 5, 'zone'),
                    (170, 390, 'middle', 7, .4, 'loop'), (500, 390, 'middle', 7, 2.6, 'over'), (830, 390, 'middle', 7, 5, 'worn')])
SVG = f'<g class="mr-sc mr-s6">{s6()}</g><g class="mr-sc mr-s7">{s7()}</g>' + TXT
S = '.an.an-moor'
CSS = (scene_css(S, 'mr', 6, 7, 7)
       + f'{S} .mr-tight{{opacity:0}}{S} .mr-red{{opacity:.22}}'
       + f'{S}.c6 .mr-tight{{animation:mr-tight 3s linear both}}@keyframes mr-tight{{0%,99%{{opacity:1}}100%{{opacity:0}}}}'
       + f'{S}.c6 .mr-free{{animation:an-fade .15s 3s both}}{S}.c6 .mr-fan{{animation:an-fade .5s 3.3s both}}{S}.c6 .mr-red{{animation:mr-red 1.4s 5s both}}@keyframes mr-red{{from{{opacity:0}}to{{opacity:.22}}}}'
       + f'{S}.c7 .mr-hum{{animation:mr-hum .16s linear infinite alternate}}@keyframes mr-hum{{from{{transform:translateY(-1.5px)}}to{{transform:translateY(1.5px)}}}}'
       + f'{S}.c7 .mr-lens{{animation:mr-lens 4s ease-in-out infinite alternate}}@keyframes mr-lens{{from{{transform:translateX(-46px)}}to{{transform:translateX(20px)}}}}')
STEPS = ["""[t('When a line breaks'), t('A tight line is stretched and full of energy. If it breaks, both ends whip back, and an end can go faster than 200 metres a second. This is called snap-back, and it can kill. Where the line runs around a roller, its end swings in a wide arc. Nobody can say exactly where it will go, so the whole mooring deck counts as a danger zone while lines are tight.')]""",
"""[t('Safe on the mooring deck'), t('Keep well away from tight lines, and never step over one or stand in a loop. In 2015 a mooring line broke on a gas tanker and badly hurt an officer, in a place that was marked as safe. The pull was less than a quarter of what the line was made for. It had worn out inside, where its cover hid the damage. So lines are checked, recorded and replaced in time.')]"""]
TERMS = ['{ id: "snap-back", cat: "Mooring and anchoring", term: "Snap-back", def: "The whip of a rope that breaks under load. Both ends fly back with great force and can kill, so everyone keeps away from tight lines.", kw: ["snap-back"] },']


def svg():
    return wrap_svg(SVG)


if __name__ == '__main__':
    extend('mooring', SVG, CSS, STEPS, LABELS, TERMS, 7, 11000, ('snap-back',))
