"""How it works: ro-ro loading (an-roro). Stern ramp down, cars driven on, up the internal ramp, lashed and ramp up."""
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, GREY, YELLOW, labels, step_css, wrap_svg, install

WL, QUAY = 320, 296
D1, D2, TOP = 290, 235, 180          # main deck, upper deck, weather deck
HX = 260                             # stern, ramp hinge at (HX, D1)
MAIN = [300 + 46 * i for i in range(6)]   # main deck car slots (left x), filled from the front
UP = [872, 826, 780]                      # upper deck car centres
RAMP0, RAMP1 = (600, D1), (740, D2)       # internal ramp
COLS = ['#B8441A', '#4A86A8', '#E2B13C', '#5E7F6A', '#8E9CA5', '#FFFDF8', '#3D5A6C', '#C77D4E', '#9FB3BF']


def car(cls, col, x0=-19):
    """A car seen from the side, its bottom edge at y=0, from x0 to x0+38."""
    return (f'<g class="{cls}"><path d="M{x0},-5 L{x0},-10 L{x0 + 7},-11 L{x0 + 12},-16 H{x0 + 27} L{x0 + 33},-11 L{x0 + 38},-10 V-5 Z" fill="{col}" stroke="{N}" stroke-width="1.3"></path>'
            f'<circle cx="{x0 + 9}" cy="-4" r="3.6" fill="{N}"></circle><circle cx="{x0 + 29}" cy="-4" r="3.6" fill="{N}"></circle>'
            f'<path class="rr-lash" d="M{x0 + 3},-8 L{x0 - 3},0 M{x0 + 35},-8 L{x0 + 41},0" stroke="#D9601E" stroke-width="2.6"></path></g>')


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         f'<rect x="230" y="{WL}" width="770" height="{440 - WL}" fill="{SEA}"></rect>',
         f'<path d="M230,{WL} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(17)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         f'<path d="M0,{QUAY} H230 V440 H0 Z" fill="#C9C3B6" stroke="#8E8676" stroke-width="1.5"></path>',
         ''.join(f'<path d="M0,{y} H230" stroke="#B4AD9E" stroke-width="1"></path>' for y in range(316, 440, 26)),
         # hull with the side cut away
         f'<path d="M{HX},{TOP} H930 Q960,190 962,226 L955,330 Q950,370 920,370 H280 Q{HX + 2},370 {HX},350 Z" fill="#E8EEF1" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M{HX},{WL} H958 L955,330 Q950,370 920,370 H280 Q{HX + 2},370 {HX},350 Z" fill="{RUST}"></path>',
         f'<rect x="{HX + 18}" y="{TOP + 10}" width="{900 - HX - 18}" height="{340 - TOP - 10}" fill="#F7F4EC" stroke="{STEEL}" stroke-width="1.4"></rect>',
         f'<path d="M{HX},{D1} H900 M{HX + 18},{D2} H{RAMP0[0]} M{RAMP1[0]},{D2} H900 M{HX + 18},340 H900" stroke="{N}" stroke-width="3"></path>',
         f'<path d="M{RAMP0[0]},{RAMP0[1]} L{RAMP1[0]},{RAMP1[1]}" stroke="{N}" stroke-width="3"></path>',
         f'<path d="M{HX},{TOP} H930 Q960,190 962,226 L955,330 Q950,370 920,370 H280 Q{HX + 2},370 {HX},350 Z" fill="none" stroke="{N}" stroke-width="2.4"></path>',
         f'<rect x="858" y="150" width="76" height="30" fill="{CREAM}" stroke="{N}" stroke-width="2"></rect>',
         ''.join(f'<rect x="{864 + k * 14}" y="158" width="9" height="7" fill="#9FB3BF"></rect>' for k in range(5)),
         # stern ramp: hinged at the stern, lowered onto the quay
         f'<g class="rr-ramp"><rect x="{HX - 82}" y="{D1 - 4}" width="82" height="8" fill="{GREY}" stroke="{N}" stroke-width="1.6"></rect>'
         f'<path d="M{HX - 70},{D1 - 4} V{D1 + 4} M{HX - 50},{D1 - 4} V{D1 + 4} M{HX - 30},{D1 - 4} V{D1 + 4} M{HX - 10},{D1 - 4} V{D1 + 4}" stroke="{N}" stroke-width="1"></path></g>']
    for j, x in enumerate(UP):      # drawn first: they drive past behind the parked cars
        o.append(f'<g class="rr-u rr-u{j}">' + car('rr-car', COLS[6 + j]) + '</g>')
    for i, x in enumerate(MAIN):
        o.append(f'<g class="rr-m rr-m{i}">' + car('rr-car', COLS[i], 0) + '</g>')
    L = [(186, 262, 'middle', 1, 3, 'ramp'), (110, 340, 'middle', 1, 3.5, 'quay'), (440, 318, 'middle', 1, 4, 'mainDeck'), (440, 226, 'middle', 1, 4.5, 'upperDeck'),
         (560, 166, 'middle', 2, 1.5, 'drive'),
         (680, 318, 'middle', 3, 1, 'intRamp'),
         (560, 166, 'middle', 4, 1, 'lashed'), (236, 200, 'end', 4, 3.5, 'rampUp')]
    o.append(labels('rr', L))
    return wrap_svg(''.join(o))


S = '.an.an-roro'
ang = -19.65
CSS = [step_css(S, 4),
       f'{S} .rr-ramp{{transform-origin:{HX}px {D1}px;transform:rotate(90deg)}}',
       f'{S}.c1 .rr-ramp{{animation:rr-down 3s .5s ease-in-out both}}@keyframes rr-down{{from{{transform:rotate(90deg)}}to{{transform:rotate(-4deg)}}}}',
       f'{S}.r1 .rr-ramp{{transform:rotate(-4deg)}}',
       f'{S}.r4 .rr-ramp{{transform:rotate(90deg)}}{S}.c4 .rr-ramp{{animation:rr-up 3s 3.5s ease-in-out both}}@keyframes rr-up{{from{{transform:rotate(-4deg)}}to{{transform:rotate(90deg)}}}}',
       f'{S} .rr-m,{S} .rr-u{{opacity:0}}{S} .rr-lash{{opacity:0}}{S}.r4 .rr-lash{{opacity:1}}{S}.c4 .rr-lash{{animation:an-fade .6s 1s both}}']
for i, x in enumerate(reversed(MAIN)):     # the first car goes furthest forward
    k = MAIN.index(x)
    CSS.append(f'{S}.r2 .rr-m{k}{{opacity:1;transform:translate({x}px,{D1}px)}}'
               f'{S}.c2 .rr-m{k}{{animation:rr-m{k} 2.4s {0.3 + i * 0.95:.2f}s ease-out both}}'
               f'@keyframes rr-m{k}{{from{{opacity:1;transform:translate(-60px,{D1}px)}}to{{opacity:1;transform:translate({x}px,{D1}px)}}}}')
for j, x in enumerate(UP):
    a, b = RAMP0, RAMP1
    CSS.append(f'{S}.r3 .rr-u{j}{{opacity:1;transform:translate({x}px,{D2}px)}}'
               f'{S}.c3 .rr-u{j}{{animation:rr-u{j} 4.2s {0.3 + j * 1.5:.2f}s linear both}}'
               f'@keyframes rr-u{j}{{0%{{opacity:1;transform:translate(-40px,{D1}px)}}'
               f'48%{{transform:translate({a[0] - 14}px,{D1}px) rotate(0deg)}}52%{{transform:translate({a[0] + 10}px,{a[1] - 4}px) rotate({ang}deg)}}'
               f'74%{{transform:translate({b[0] - 12}px,{b[1] + 4}px) rotate({ang}deg)}}78%{{transform:translate({b[0] + 14}px,{b[1]}px) rotate(0deg)}}'
               f'100%{{opacity:1;transform:translate({x}px,{D2}px) rotate(0deg)}}}}')
CSS = ''.join(CSS)

ENTRY = """{ id: 'roro', cls: 'an-roro', ms: 9000, words: ['ro-ro', 'stern', 'deck'], title: t('Ro-ro loading'), steps: [
      [t('Stern ramp down'), t('A ro-ro ship (roll-on, roll-off) carries cargo on wheels: cars, trucks and trailers. Alongside the quay, her big stern ramp is lowered onto the quay like a drawbridge.')],
      [t('Driven on board'), t('The cars are driven up the ramp and parked close together, row by row, starting at the front. A large car carrier can take more than 6,000 cars.')],
      [t('Up the internal ramps'), t('Ramps inside the ship lead to the decks above and below. On many ships some decks can be raised or lowered, to make room for tall trucks and machinery.')],
      [t('Lashed and closed'), t('Every vehicle is lashed to the deck with straps or chains, so it cannot shift when the ship rolls at sea. Then the ramp is raised, closing the stern watertight, and the ship sails.')]] },"""

LABELS = ("rr_ramp: t('Stern ramp'), rr_quay: t('Quay'), rr_mainDeck: t('Main deck'), rr_upperDeck: t('Upper deck'), rr_drive: t('Driven on board'), "
          "rr_intRamp: t('Internal ramp'), rr_lashed: t('Lashed to the deck'), rr_rampUp: t('Ramp raised')")

if __name__ == '__main__':
    install('roro', 'tankcargo', svg(), CSS, ENTRY, LABELS, 4)
