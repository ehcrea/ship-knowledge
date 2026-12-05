"""How it works: rust, paint and anodes (an-rust). Paint layers, antifouling, sacrificial anodes, dry dock."""
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, GREY, labels, step_css, wrap_svg, install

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


def svg():
    o = [stern(), closeup()]
    L = [(260, 100, 'middle', 1, 0.8, 'bare'), (740, 100, 'middle', 1, 2.5, 'paint'), (500, 380, 'middle', 1, 5, 'oxygen'),
         (200, 382, 'middle', 2, 4, 'fouled'), (530, 382, 'middle', 2, 5.5, 'clean'),
         (470, 372, 'middle', 3, 1, 'anode'), (500, 412, 'middle', 3, 3.5, 'sacrifice'),
         (24, 30, 'start', 4, 0.5, 'drydock'), (300, 400, 'middle', 4, 4, 'repaint'), (760, 400, 'middle', 4, 6.5, 'renew')]
    o.append(labels('cr', L))
    return wrap_svg(''.join(o))


S = '.an.an-rust'
CSS = ''.join([
    step_css(S, 4),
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

ENTRY = """{ id: 'corrosion', cls: 'an-rust', ms: 10000, words: ['antifouling', 'anode', 'hull'], title: t('Rust, paint and anodes'), steps: [
      [t('Rust'), t('Steel rusts wherever water and oxygen reach it, and salty sea water makes it much faster. So the steel is blasted clean and given a system of paint: a primer, two or more thick coats of epoxy and a top coat, each sealing the one below.')],
      [t('Antifouling'), t('Under water, weed, shells and barnacles settle on the hull. A fouled hull is rough, and the ship may need a third more fuel for the same speed. Antifouling paint on the underwater hull keeps it smooth and clean.')],
      [t('Sacrificial anodes'), t('Where the paint is damaged, the steel would still corrode. Blocks of zinc or aluminium, the anodes, are fixed to the hull, the rudder and near the propeller. In sea water they corrode instead of the steel: they are sacrificed. Big ships may use a small electric current instead.')],
      [t('In dry dock'), t('Every few years the ship goes into dry dock. The water is pumped out and the ship settles on keel blocks. The hull is cleaned and repainted, worn anodes are replaced, and the propeller, rudder and valves are checked.')]] },"""

LABELS = ("cr_bare: t('Bare steel rusts'), cr_paint: t('Primer and coats of paint'), cr_oxygen: t('Rust needs water and oxygen'), "
          "cr_fouled: t('Fouled: rough and slow'), cr_clean: t('Antifouling keeps it smooth'), cr_anode: t('Zinc anodes'), "
          "cr_sacrifice: t('They corrode instead of the steel'), cr_drydock: t('In dry dock every few years'), cr_repaint: t('Cleaned and repainted'), "
          "cr_renew: t('New anodes')")

if __name__ == '__main__':
    install('corrosion', 'materials', svg(), CSS, ENTRY, LABELS, 4)
