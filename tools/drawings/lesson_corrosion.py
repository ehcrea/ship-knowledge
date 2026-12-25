"""How it works: rust, paint and anodes (an-rust). Paint layers, antifouling, sacrificial anodes, dry dock, the battery in sea water,
impressed current, and the protection potential.

Figures of steps 5 to 7: ABS Guidance Notes on Cathodic Protection of Ships (2017), Section 2 Table 1 and Section 3 Table 2.
The potential of bare steel, about -0.65 V, is a common textbook value. tools/tests/protect.test.mjs checks the scale."""
from lessonkit import arrow, YELLOW, N, SKY, SEA, WAVE, CREAM, RUST, STEEL, GREY, labels, step_css, wrap_svg, install

WL, BOT, FLOOR = 150, 330, 352
HULL = f'M0 40 L800 40 L800 150 L690 210 Q662 {BOT} 600 {BOT} L0 {BOT} Z'
BLUE, RED, STEELC = '#2F5E7A', '#9A3A1E', '#5E6E78'
ANODES = [(420, 312), (520, 312), (636, 262), (762, 246)]


def closeup():
    o = ['<g class="cr-close">', f'<rect x="0" y="0" width="1000" height="440" fill="#E4E9EC"></rect>']
    # bare steel: drops of water, rust growing on top
    o.append(f'<rect x="60" y="230" width="400" height="70" fill="{STEELC}" stroke="{N}" stroke-width="1.6"></rect>')
    o.append('<g class="cr-rust"><path d="M60 230 ' + ' '.join(f'Q{70 + k * 40} {214 - (k % 3) * 5} {80 + k * 40} 230' for k in range(10)) + f' Z" fill="#B4532A" stroke="#7A3416" stroke-width="1.2"></path>'
             + ''.join(f'<circle cx="{90 + k * 37}" cy="{238 + (k % 2) * 8}" r="{4 + k % 3}" fill="#B4532A"></circle>' for k in range(10)) + '</g>')
    o.append('<g class="cr-drops">' + ''.join(f'<path d="M{x} {y} q6 10 0 14 q-6 -4 0 -14 Z" fill="#6F93A6"></path>' for x, y in ((120, 150), (210, 170), (300, 140), (380, 165))) + '</g>')
    # painted steel: primer, two coats, top coat
    o.append(f'<rect x="540" y="230" width="400" height="70" fill="{STEELC}" stroke="{N}" stroke-width="1.6"></rect>')
    for i, (h, c) in enumerate(((8, '#9C5A3C'), (12, '#9AAAB2'), (12, '#748B97'), (10, BLUE))):
        y = 230 - sum(x[0] for x in ((8, 0), (12, 0), (12, 0), (10, 0))[:i + 1])
        o.append(f'<rect class="cr-coat cr-coat{i}" x="540" y="{y}" width="400" height="{h}" fill="{c}" stroke="{N}" stroke-width=".8"></rect>')
    o.append('</g>')
    return ''.join(o)


def fouling():
    o = ['<g class="cr-foul">']
    for k in range(26):
        x, y = 40 + (k * 53) % 330, 175 + (k * 37) % 145
        o.append(f'<circle cx="{x}" cy="{y}" r="{4 + k % 4}" fill="#D8D2C4" stroke="#8E8678" stroke-width="1"></circle>')
    for k in range(14):
        x = 50 + k * 24
        o.append(f'<path d="M{x} {BOT - 4} q-8 -20 0 -36 q8 -16 0 -32" fill="none" stroke="#4F7A3A" stroke-width="3" stroke-linecap="round"></path>')
    o.append('</g>')
    return ''.join(o)


def stern():
    o = ['<g class="cr-stern">', f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         # dock floor and keel blocks, seen once the water is gone
         f'<g class="cr-blocks"><rect x="0" y="{FLOOR}" width="1000" height="{440 - FLOOR}" fill="#BFC4C6"></rect>' + ''.join(f'<rect x="{x}" y="{BOT}" width="34" height="{FLOOR - BOT}" fill="#8E7A50" stroke="{N}" stroke-width="1"></rect>' for x in range(40, 600, 90)) + '</g>',
         f'<g class="cr-sea"><rect x="0" y="{WL}" width="1000" height="{440 - WL}" fill="{SEA}"></rect></g>',
         f'<clipPath id="crhull"><path d="{HULL}"></path></clipPath>',
         f'<path d="{HULL}" fill="{BLUE}"></path>',
         f'<g clip-path="url(#crhull)"><rect x="0" y="{WL + 6}" width="900" height="300" fill="{RED}"></rect>'
         f'<rect class="cr-dull" x="0" y="{WL + 6}" width="900" height="300" fill="#6E5A4C"></rect>'
         f'<rect class="cr-fresh" x="0" y="{WL + 6}" width="900" height="300" fill="#C0412A"></rect>' + fouling() + '</g>',
         f'<path d="{HULL}" fill="none" stroke="{N}" stroke-width="2.2"></path>',
         # propeller and rudder
         f'<path d="M640 270 H712" stroke="{N}" stroke-width="6"></path>',
         f'<ellipse cx="712" cy="246" rx="7" ry="22" fill="#C9A34E" stroke="{N}" stroke-width="1.4"></ellipse><ellipse cx="712" cy="294" rx="7" ry="22" fill="#C9A34E" stroke="{N}" stroke-width="1.4"></ellipse>',
         f'<path d="M746 178 H784 V318 Q766 330 746 318 Z" fill="{RED}" stroke="{N}" stroke-width="1.8"></path>']
    # anodes, and the current from them into the hull
    for i, (x, y) in enumerate(ANODES):
        o.append(f'<g class="cr-an cr-an{i}"><rect x="{x - 20}" y="{y - 8}" width="40" height="16" rx="3" fill="#E4E7E9" stroke="{N}" stroke-width="1.6"></rect><path d="M{x - 12} {y} H{x + 12}" stroke="#9AA3A8" stroke-width="2"></path></g>')
        o.append(f'<g class="cr-e">' + ''.join(f'<circle class="cr-e{j}" cx="{x}" cy="{y}" r="4.5" fill="#E2B13C" stroke="{N}" stroke-width=".8"></circle>' for j in range(3)) + '</g>')
    o.append(f'<g class="cr-sea"><rect x="0" y="{WL}" width="1000" height="{440 - WL}" fill="{SEA}" opacity=".45"></rect>'
             f'<path d="M0 {WL} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(21)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path></g>')
    o.append('</g>')
    return ''.join(o)


def block(x, w, c, cls=''):
    return f'<rect class="{cls}" x="{x}" y="200" width="{w}" height="120" rx="4" fill="{c}" stroke="{N}" stroke-width="2"></rect>'


def eflow(x1, x2, y=166):
    """A wire between two metals with electrons running along it from x1 to x2."""
    return (f'<path d="M{x1} 200 V{y} H{x2} V200" fill="none" stroke="{N}" stroke-width="5"></path>'
            + ''.join(f'<circle class="cr-run" cx="{x1 + 10}" cy="{y}" r="7" fill="#E2B13C" stroke="{N}" stroke-width="1.2" style="--x:{x2 - x1 - 20}px;--d:{j * 0.6:.1f}s"></circle>' for j in range(3)))


def battery():
    """Step 5: steel and bronze in sea water, without and with zinc."""
    o = ['<g class="cr-sc cr-s5">', f'<rect width="1000" height="440" fill="{SKY}"></rect><rect y="112" width="1000" height="328" fill="{SEA}"></rect>',
         f'<path d="M0 112 ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(21)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         f'<path d="M500 20 V420" stroke="{N}" stroke-width="1.5" stroke-dasharray="6 6"></path>']
    o.append(eflow(150, 390) + block(80, 150, STEELC) + block(320, 140, '#C9A34E'))
    o.append('<g class="cr-pits">' + ''.join(f'<path d="M{84 + k * 24} 200 q12 {16 + (k % 3) * 9} 24 0 Z" fill="{SEA}" stroke="#7A3416" stroke-width="3"></path>' for k in range(6))
             + ''.join(f'<circle cx="{232}" cy="{218 + k * 30}" r="{9 - k % 2 * 3}" fill="#B4532A"></circle>' for k in range(4)) + '</g>')
    o.append(eflow(585, 735) + eflow(585, 895, 146) + block(535, 100, '#E4E7E9', 'cr-zn') + block(670, 130, STEELC) + block(840, 110, '#C9A34E'))
    return ''.join(o) + '</g>'


def powered():
    """Step 6: impressed current on a whole ship, bow to the right."""
    hull = 'M110 110 H930 Q915 190 850 290 Q835 318 780 318 H250 Q205 318 190 250 L120 205 Z'
    o = ['<g class="cr-sc cr-s6">', f'<rect width="1000" height="440" fill="{SKY}"></rect><rect y="165" width="1000" height="275" fill="{SEA}"></rect>',
         f'<path d="M150 110 V40 H250 V110 Z" fill="{CREAM}" stroke="{N}" stroke-width="2"></path><path d="M165 58 H235" stroke="{N}" stroke-width="7"></path>',
         f'<clipPath id="crh6"><path d="{hull}"></path></clipPath><path d="{hull}" fill="{BLUE}"></path><rect clip-path="url(#crh6)" y="172" width="1000" height="200" fill="{RED}"></rect>',
         f'<path d="{hull}" fill="none" stroke="{N}" stroke-width="2.5"></path><path d="M0 165 ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(21)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         # shaft, propeller and rudder; a loose cable to the rudder, a brush on the shaft
         f'<path d="M150 262 H330" stroke="{N}" stroke-width="7"></path><ellipse cx="150" cy="240" rx="7" ry="22" fill="#C9A34E" stroke="{N}" stroke-width="1.5"></ellipse><ellipse cx="150" cy="284" rx="7" ry="22" fill="#C9A34E" stroke="{N}" stroke-width="1.5"></ellipse>',
         f'<path d="M84 216 H124 V308 H90 Z" fill="{RED}" stroke="{N}" stroke-width="2"></path><path d="M108 216 V190 q12 -26 34 -4" fill="none" stroke="{YELLOW}" stroke-width="4"></path>',
         f'<path d="M290 262 V232" stroke="{YELLOW}" stroke-width="5"></path><rect x="276" y="250" width="28" height="9" fill="#2B2B2B"></rect>',
         # control unit and cables
         f'<g stroke="{YELLOW}" stroke-width="4" fill="none"><path d="M500 190 H380 V258"></path><path d="M570 190 H700 V258"></path></g><path d="M535 210 V250" stroke="#fff" stroke-width="3" stroke-dasharray="6 5"></path>',
         f'<rect x="480" y="132" width="110" height="78" rx="6" fill="{CREAM}" stroke="{N}" stroke-width="2.2"></rect><path d="M505 188 A32 32 0 0 1 565 188" fill="none" stroke="{N}" stroke-width="2.5"></path><path class="cr-needle" d="M535 190 V160" stroke="{RUST}" stroke-width="4" stroke-linecap="round"></path>']
    for x in (380, 700):
        o.append(f'<circle cx="{x}" cy="270" r="26" fill="{CREAM}" stroke="{N}" stroke-width="1.5"></circle><circle cx="{x}" cy="270" r="11" fill="#7D8890" stroke="{N}" stroke-width="2"></circle>')
        o.append(''.join(f'<circle class="cr-ring" cx="{x}" cy="270" r="{r}" fill="none" stroke="{YELLOW}" stroke-width="3" style="--d:{j * 0.7:.1f}s"></circle>' for j, r in enumerate((48, 76, 104))))
    o.append(f'<rect x="526" y="250" width="18" height="30" rx="4" fill="#fff" stroke="{N}" stroke-width="2"></rect>')
    return ''.join(o) + '</g>'


VX = lambda v: round(100 + (-v - 0.5) * 1000)      # potential in volts -> place on the scale


def scale():
    """Step 7: the potential of the hull, from rusting to too much protection."""
    o = ['<g class="cr-sc cr-s7">', f'<rect width="1000" height="440" fill="{SKY}"></rect>']
    for a, b, c in ((-0.5, -0.8, '#C9714A'), (-0.8, -1.1, '#6FA583'), (-1.1, -1.3, '#8C6BA8')):
        o.append(f'<rect x="{VX(a)}" y="170" width="{VX(b) - VX(a)}" height="62" fill="{c}" stroke="{N}" stroke-width="2"></rect>')
    o.append(''.join(f'<path d="M{VX(v)} 232 V252" stroke="{N}" stroke-width="2.5"></path>' for v in (-0.65, -0.8, -0.95, -1.1)))
    o.append(f'<g class="cr-hand"><path d="M{VX(-0.95)} 170 l-15 -28 h30 Z" fill="{RUST}" stroke="{N}" stroke-width="2"></path></g>')
    # paint lifting off by gas bubbles
    o.append(f'<rect x="700" y="372" width="200" height="34" fill="{STEELC}" stroke="{N}" stroke-width="1.5"></rect><path d="M700 368 h50 q30 -44 62 0 h20 q20 -30 40 0 h28" fill="none" stroke="{RED}" stroke-width="8"></path>'
             + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{N}" stroke-width="1.2"></circle>' for x, y, r in ((776, 360, 6), (790, 358, 5), (852, 362, 4))))
    o.append(f'<rect x="150" y="372" width="200" height="34" fill="{STEELC}" stroke="{N}" stroke-width="1.5"></rect>' + ''.join(f'<circle cx="{165 + k * 21}" cy="{370 - k % 2 * 4}" r="{8 + k % 3}" fill="#B4532A"></circle>' for k in range(9)))
    o.append(f'<rect x="450" y="372" width="200" height="34" fill="{STEELC}" stroke="{N}" stroke-width="1.5"></rect><path d="M450 368 H650" stroke="{RED}" stroke-width="8"></path>')
    return ''.join(o) + '</g>'


def svg():
    o = [stern(), closeup(), battery(), powered(), scale()]
    L = [(260, 100, 'middle', 1, 0.8, 'bare'), (740, 100, 'middle', 1, 2.5, 'paint'), (500, 380, 'middle', 1, 5, 'oxygen'),
         (200, 382, 'middle', 2, 4, 'fouled'), (530, 382, 'middle', 2, 5.5, 'clean'),
         (470, 372, 'middle', 3, 1, 'anode'), (500, 412, 'middle', 3, 3.5, 'sacrifice'),
         (24, 30, 'start', 4, 0.5, 'drydock'), (300, 400, 'middle', 4, 4, 'repaint'), (760, 400, 'middle', 4, 6.5, 'renew'),
         (260, 56, 'middle', 5, .2, 'pair'), (755, 56, 'middle', 5, .8, 'withzn'), (155, 352, 'middle', 5, .2, 'st'), (390, 352, 'middle', 5, .2, 'br'), (270, 142, 'middle', 5, .8, 'el'),
         (585, 352, 'middle', 5, .8, 'zn'), (735, 352, 'middle', 5, .8, 'st2'), (895, 352, 'middle', 5, .8, 'br2'), (260, 404, 'middle', 5, 2, 'steelgoes'), (755, 404, 'middle', 5, 2.8, 'zincgoes'),
         (535, 90, 'middle', 6, .3, 'unit'), (700, 350, 'middle', 6, 1, 'ia'), (540, 382, 'middle', 6, 1.8, 'ref'), (24, 350, 'start', 6, 2.6, 'brush'), (540, 420, 'middle', 6, 3.6, 'more'),
         (500, 48, 'middle', 7, .2, 'pot'), (250, 126, 'middle', 7, .6, 'little'), (550, 126, 'middle', 7, 1.2, 'good'), (815, 126, 'middle', 7, 1.8, 'much'),
         (VX(-0.65), 280, 'middle', 7, .6, 'v65'), (VX(-0.8), 280, 'middle', 7, 1.2, 'v80'), (VX(-1.1), 280, 'middle', 7, 1.8, 'v110'), (VX(-0.95), 280, 'middle', 7, 1.2, 'v95'),
         (250, 336, 'middle', 7, .8, 'rusts'), (550, 336, 'middle', 7, 1.4, 'safe'), (800, 322, 'middle', 7, 2, 'loose')]
    o.append(labels('cr', L))
    return wrap_svg(''.join(o))


S = '.an.an-rust'
CSS = ''.join([
    step_css(S, 7),
    f'{S} .cr-sc{{opacity:0}}' + ''.join(f'{S}.c{i} .cr-s{i}{{opacity:1}}' for i in (5, 6, 7)),
    f'{S}.c5 .cr-run{{animation:cr-run 1.8s var(--d) linear infinite}}@keyframes cr-run{{to{{transform:translateX(var(--x))}}}}',
    f'{S}.c5 .cr-pits{{animation:cr-gone 6s 1s both}}@keyframes cr-gone{{from{{opacity:0}}to{{opacity:1}}}}',
    f'{S} .cr-zn{{transform-box:fill-box;transform-origin:50% 0;transform:scale(.72,.62)}}{S}.c5 .cr-zn{{animation:cr-zn 7s 1s both}}@keyframes cr-zn{{from{{transform:none}}to{{transform:scale(.72,.62)}}}}',
    f'{S}.c6 .cr-ring{{animation:cr-ring 2.1s var(--d) linear infinite}}@keyframes cr-ring{{0%,100%{{opacity:.1}}40%{{opacity:1}}}}',
    f'{S} .cr-needle{{transform-box:fill-box;transform-origin:50% 100%;transform:rotate(30deg)}}{S}.c6 .cr-needle{{animation:cr-needle 3s ease-in-out infinite alternate}}@keyframes cr-needle{{from{{transform:rotate(-40deg)}}to{{transform:rotate(40deg)}}}}',
    f'{S}.c7 .cr-hand{{animation:cr-hand 6s .4s ease-in-out both}}@keyframes cr-hand{{0%{{transform:translateX(-300px)}}55%{{transform:translateX(230px)}}100%{{transform:none}}}}',
    f'{S} .cr-close{{opacity:0}}{S}.c1 .cr-close{{opacity:1}}{S}.c2 .cr-close{{animation:cr-out 1s both}}@keyframes cr-out{{from{{opacity:1}}to{{opacity:0}}}}',
    f'{S} .cr-rust{{transform-box:fill-box;transform-origin:50% 100%}}{S}.c1 .cr-rust{{animation:cr-grow 5s 1s ease-out both}}@keyframes cr-grow{{from{{transform:scaleY(.05);opacity:0}}to{{transform:none;opacity:1}}}}',
    f'{S}.c1 .cr-drops{{animation:cr-drip 1.6s linear infinite}}@keyframes cr-drip{{from{{transform:none;opacity:1}}to{{transform:translateY(50px);opacity:0}}}}',
    ''.join(f'{S}.c1 .cr-coat{i}{{animation:an-fade .7s {2.8 + i * 0.8:.1f}s both}}' for i in range(4)),
    # fouling: only in step 2, growing on the part without antifouling
    f'{S} .cr-foul,{S} .cr-dull,{S} .cr-fresh{{opacity:0}}{S}.c2 .cr-foul{{transform-box:fill-box;transform-origin:50% 100%;animation:cr-foul 5s 1s ease-out both}}'
    f'@keyframes cr-foul{{from{{opacity:0;transform:scaleY(.2)}}to{{opacity:1;transform:none}}}}',
    # anodes: they wear away while the current runs from them into the hull
    f'{S} .cr-an{{transform-box:fill-box;transform-origin:50% 50%}}{S} .cr-e{{opacity:0}}',
    f'{S}.c3 .cr-an{{animation:cr-wear 8s 1s linear both}}@keyframes cr-wear{{from{{transform:none}}to{{transform:scale(.55,.7)}}}}',
    f'{S}.c3 .cr-e{{opacity:1}}' + ''.join(f'{S}.c3 .cr-e{j}{{animation:cr-flow 1.8s {j * 0.6:.1f}s linear infinite}}' for j in range(3)),
    f'@keyframes cr-flow{{0%{{opacity:0;transform:none}}20%{{opacity:1}}100%{{opacity:0;transform:translate(-46px,-26px)}}}}',
    f'{S}.c3 .cr-an,{S}.r4 .cr-an{{fill:#D6D9DB}}',
    # dry dock: the water goes, the hull is dull and worn, then cleaned and repainted, new anodes
    f'{S} .cr-blocks{{opacity:0}}{S}.r4 .cr-blocks{{opacity:1}}',
    f'{S}.r4 .cr-sea{{transform:translateY({450 - WL}px)}}{S}.c4 .cr-sea{{animation:cr-drain 3s .5s ease-in both}}@keyframes cr-drain{{from{{transform:none}}to{{transform:translateY({450 - WL}px)}}}}',
    f'{S}.c4 .cr-dull{{animation:cr-dull 6s both}}@keyframes cr-dull{{0%,55%{{opacity:1}}100%{{opacity:0}}}}',
    f'{S}.c4 .cr-fresh{{transform-box:fill-box;transform-origin:0 50%;animation:cr-paint 3s 4s ease-in-out both}}@keyframes cr-paint{{0%{{opacity:1;transform:scaleX(0)}}100%{{opacity:1;transform:none}}}}',
    f'{S}.c4 .cr-an{{animation:cr-new 1s 7s both}}@keyframes cr-new{{from{{transform:scale(.55,.7)}}to{{transform:none}}}}',
    f'{S}.c4 .cr-an rect{{animation:an-pulse 1s 7.5s ease-in-out 2}}',
])

ENTRY = """{ id: 'corrosion', cls: 'an-rust', ms: 10000, words: ['antifouling', 'anode', 'cathodic-protection', 'impressed-current', 'hull'], title: t('Rust, paint and anodes'), steps: [
      [t('Rust'), t('Steel rusts wherever water and oxygen reach it, and salty sea water makes it much faster. So the steel is blasted clean and given a system of paint: a primer, two or more thick coats of epoxy and a top coat, each sealing the one below.')],
      [t('Antifouling'), t('Under water, weed, shells and barnacles settle on the hull. A fouled hull is rough, and the ship may need a third more fuel for the same speed. Antifouling paint on the underwater hull keeps it smooth and clean.')],
      [t('Sacrificial anodes'), t('Where the paint is damaged, the steel would still corrode. Blocks of zinc or aluminium, the anodes, are fixed to the hull, the rudder and near the propeller. In sea water they corrode instead of the steel: they are sacrificed. Most big ships use a small electric current instead.')],
      [t('In dry dock'), t('Every few years the ship goes into dry dock. The water is pumped out and the ship settles on keel blocks. The hull is cleaned and repainted, worn anodes are replaced, and the propeller, rudder and valves are checked.')],
      [t('A battery in sea water'), t('Two different metals that touch in sea water form a battery. Electrons flow from the steel hull to the bronze propeller, and the steel dissolves. Zinc gives up its electrons even more easily. Join zinc to the steel and the zinc dissolves, while the steel stays whole. The protected metal is then the cathode, so this is called cathodic protection.')],
      [t('Impressed current'), t('Most big ships make the current themselves. A power unit sends a low, steady voltage to a few anodes that hardly wear. A reference electrode measures how well the hull is protected, and the control unit turns the current up when she sails faster. Brushes on the shaft and a cable to the rudder protect them too. Closed ballast tanks get only sacrificial anodes, because this system could make too much explosive hydrogen there.')],
      [t('Not too little, not too much'), t('Divers and sensors measure the potential of the hull in volts, against a silver electrode in the water. Bare steel shows about −0.65 V and rusts. Between −0.80 and −1.10 V it is protected. Beyond that, hydrogen forms: it lifts the paint and can crack strong steel. In port, a welding cable connected the wrong way can send current out through the hull and eat into it.')]] },"""

LABELS = ("cr_bare: t('Bare steel rusts'), cr_paint: t('Primer and coats of paint'), cr_oxygen: t('Rust needs water and oxygen'), "
          "cr_fouled: t('Fouled: rough and slow'), cr_clean: t('Antifouling keeps it smooth'), cr_anode: t('Zinc anodes'), "
          "cr_sacrifice: t('They corrode instead of the steel'), cr_drydock: t('In dry dock every few years'), cr_repaint: t('Cleaned and repainted'), "
          "cr_renew: t('New anodes'), "
          "cr_pair: t('Steel and bronze touch'), cr_withzn: t('With zinc added'), cr_st: t('Steel'), cr_st2: t('Steel'), cr_br: t('Bronze'), cr_br2: t('Bronze'), cr_zn: t('Zinc'), cr_el: t('Electrons'), "
          "cr_steelgoes: t('The steel dissolves'), cr_zincgoes: t('Only the zinc dissolves'), cr_unit: t('Control unit'), cr_ia: t('Anode with shield'), cr_ref: t('Reference electrode'), "
          "cr_brush: t('Brush and rudder cable'), cr_more: t('Faster ship, more current'), cr_pot: t('Potential of the hull'), cr_little: t('Too little'), cr_good: t('Protected'), cr_much: t('Too much'), "
          "cr_v65: t('−0.65 V'), cr_v80: t('−0.80 V'), cr_v95: t('−0.95 V'), cr_v110: t('−1.10 V'), cr_rusts: t('Bare steel rusts'), cr_safe: t('Steel and paint stay whole'), cr_loose: t('Paint comes loose')")

if __name__ == '__main__':
    install('corrosion', 'materials', svg(), CSS, ENTRY, LABELS, 7)
