"""How it works: hogging and sagging (an-hog). Weight and buoyancy, hogging, sagging, the hull girder."""
import math
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, ORANGE, labels, step_css, arrow, wrap_svg, install

X1, X2 = 110, 890                  # stern and bow
D, B, WL = 210, 270, 245           # deck, bottom, calm waterline
A, H = 22, 16                      # bend of the hull and height of the waves (both exaggerated)
BLUE, RED = '#2F5E7A', '#9A3A1E'
MID, HALF = (X1 + X2) / 2, (X2 - X1) / 2


def off(x, k):
    """Vertical shift of the hull at x: k = +1 hogging (ends drop), -1 sagging (ends rise), 0 straight."""
    return k * A * ((x - MID) / HALF) ** 2


def wave(x, k):
    return WL - k * H * math.cos(2 * math.pi * (x - MID) / (X2 - X1))


def hull_pts():
    top = [(x, D) for x in range(X1, X2 + 1, 20)]
    bow = [(X2 - 30 * t, D + (B - D) * t ** 0.7) for t in (0.25, 0.5, 0.75, 1)]
    bottom = [(x, B) for x in range(X2 - 40, X1 + 30, -20)]
    stern = [(X1 + 30, B), (X1 + 12, B - 14), (X1, WL - 4)]
    return top + bow + bottom + stern


def path(pts, k):
    return 'M' + ' L'.join(f'{x:.1f} {y + off(x, k):.1f}' for x, y in pts) + ' Z'


def ship(k):
    o = []
    pts = hull_pts()
    o.append(f'<path d="{path(pts, k)}" fill="{BLUE}" stroke="{N}" stroke-width="2.2"></path>')
    # red below the load waterline: a band along the hull
    lw = [(x, D + 34) for x in range(X1 + 4, X2 - 4, 20)] + [(x, B) for x in range(X2 - 40, X1 + 30, -20)]
    o.append(f'<path d="{path(lw, k)}" fill="{RED}"></path>')
    o.append(f'<path d="{path(pts, k)}" fill="none" stroke="{N}" stroke-width="2.2"></path>')
    # hatch covers on deck and the deckhouse aft
    for x in range(290, 840, 70):
        y = D + off(x + 25, k)
        o.append(f'<rect x="{x}" y="{y - 10:.1f}" width="50" height="10" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect>')
    hx = 185
    y = D + off(hx, k)
    slope = math.degrees(math.atan(2 * k * A * (hx - MID) / HALF ** 2))
    o.append(f'<g transform="rotate({slope:.2f} {hx} {y:.1f})"><rect x="140" y="{y - 64:.1f}" width="90" height="64" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>'
             + ''.join(f'<rect x="{150 + c * 18}" y="{y - 54 + r * 18:.1f}" width="11" height="8" fill="#9FB3BF"></rect>' for c in range(4) for r in range(3))
             + f'<rect x="132" y="{y - 72:.1f}" width="106" height="9" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>'
             f'<rect x="150" y="{y - 96:.1f}" width="20" height="24" fill="{RUST}" stroke="{N}" stroke-width="1.4"></rect></g>')
    return ''.join(o)


def sea(k, front):
    pts = [(x, wave(x, k)) for x in range(0, 1001, 10)]
    d = 'M' + ' L'.join(f'{x} {y:.1f}' for x, y in pts) + ' L1000 440 L0 440 Z'
    if front:
        return f'<path d="{d}" fill="{SEA}" opacity=".45"></path>'
    line = 'M' + ' L'.join(f'{x} {y:.1f}' for x, y in pts)
    return f'<path d="{d}" fill="{SEA}"></path><path d="{line}" fill="none" stroke="{WAVE}" stroke-width="2.4"></path>'


def scene(cls, k):
    return f'<g class="{cls}">' + sea(k, False) + ship(k) + sea(k, True) + '</g>'


def arrows():
    o = []
    # step 1: weights down on the holds, buoyancy up along the bottom
    o.append('<g class="o1" style="--d: 1s">' + arrow(160, 56, 160, 104, '', N, 3, 10) + ''.join(arrow(x, 130, x, 178, '', N, 3, 10) for x in (330, 470, 610, 750, 860)) + '</g>')
    o.append('<g class="o1" style="--d: 3s">' + ''.join(arrow(x, 345, x, 292, '', '#1F6FB2', 3, 10) for x in range(170, 860, 70)) + '</g>')
    # steps 2 and 3: the deck and the bottom stretched or squeezed
    for st, k in ((2, 1), (3, -1)):
        yd, yb = D - 26, B + 32
        if k > 0:   # hogging: deck pulled apart, bottom pushed together
            a = [arrow(470, yd, 380, yd, '', RUST, 3, 10), arrow(530, yd, 620, yd, '', RUST, 3, 10),
                 arrow(370, yb, 460, yb, '', '#1F6FB2', 3, 10), arrow(630, yb, 540, yb, '', '#1F6FB2', 3, 10)]
        else:
            a = [arrow(370, yd, 460, yd, '', '#1F6FB2', 3, 10), arrow(630, yd, 540, yd, '', '#1F6FB2', 3, 10),
                 arrow(470, yb, 380, yb, '', RUST, 3, 10), arrow(530, yb, 620, yb, '', RUST, 3, 10)]
        o.append(f'<g class="o{st}" style="--d: 3.5s">' + ''.join(a) + '</g>')
    return ''.join(o)


def inset():
    """Step 4: the hull seen as a box girder next to an I-beam, flanges in orange."""
    o = ['<g class="o4" style="--d: 1.5s">',
         f'<rect x="290" y="16" width="440" height="168" rx="10" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>',
         # I-beam
         f'<rect x="350" y="34" width="100" height="14" fill="{ORANGE}" stroke="{N}" stroke-width="1.2"></rect>'
         f'<rect x="394" y="48" width="12" height="80" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect>'
         f'<rect x="350" y="128" width="100" height="14" fill="{ORANGE}" stroke="{N}" stroke-width="1.2"></rect>',
         # the hull as a box: thick deck and bottom, thinner sides
         f'<rect x="560" y="34" width="130" height="14" fill="{ORANGE}" stroke="{N}" stroke-width="1.2"></rect>'
         f'<rect x="560" y="128" width="130" height="14" fill="{ORANGE}" stroke="{N}" stroke-width="1.2"></rect>'
         f'<rect x="560" y="48" width="8" height="80" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect>'
         f'<rect x="682" y="48" width="8" height="80" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect>',
         f'<text x="505" y="100" text-anchor="middle" class="hs-eq">=</text>',
         '</g>']
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         scene('hs-calm', 0), scene('hs-hogg', 1), scene('hs-sagg', -1), arrows(), inset()]
    L = [(500, 40, 'middle', 1, 0.5, 'weight'), (500, 400, 'middle', 1, 3, 'buoy'),
         (500, 40, 'middle', 2, 1, 'hog'), (500, 150, 'middle', 2, 3.5, 'stretch'), (500, 340, 'middle', 2, 3.5, 'squeeze'),
         (500, 40, 'middle', 3, 1, 'sag'), (500, 150, 'middle', 3, 3.5, 'deckSq'), (500, 340, 'middle', 3, 3.5, 'botSt'),
         (510, 172, 'middle', 4, 2.5, 'flange'), (500, 360, 'middle', 4, 0.5, 'girder'), (500, 408, 'middle', 4, 4, 'calc')]
    o.append(labels('hs', L))
    return wrap_svg(''.join(o))


S = '.an.an-hog'
CSS = ''.join([
    step_css(S, 4),
    f'{S} text.hs-eq{{font-size:40px;font-weight:800;stroke:none}}',
    f'{S} .hs-hogg,{S} .hs-sagg{{opacity:0}}',
    f'@keyframes hs-in{{from{{opacity:0}}to{{opacity:1}}}}@keyframes hs-out{{from{{opacity:1}}to{{opacity:0}}}}',
    f'{S}.r2 .hs-calm{{opacity:0}}{S}.r2 .hs-hogg{{opacity:1}}{S}.c2 .hs-calm{{animation:hs-out 2.5s 1s both}}{S}.c2 .hs-hogg{{animation:hs-in 2.5s 1s both}}',
    f'{S}.r3 .hs-hogg{{opacity:0}}{S}.r3 .hs-sagg{{opacity:1}}{S}.c3 .hs-hogg{{animation:hs-out 2.5s 1s both}}{S}.c3 .hs-sagg{{animation:hs-in 2.5s 1s both}}',
    # step 4: the ship keeps flexing between the two, the way it does at sea
    f'{S}.r4 .hs-sagg{{opacity:0}}{S}.r4 .hs-calm{{opacity:1}}',
    f'{S}.c4 .hs-calm{{opacity:0}}{S}.c4 .hs-hogg{{animation:hs-flex 6s ease-in-out infinite}}{S}.c4 .hs-sagg{{animation:hs-flex 6s -3s ease-in-out infinite}}',
    f'@keyframes hs-flex{{0%,100%{{opacity:1}}40%,60%{{opacity:0}}}}',
])

ENTRY = """{ id: 'hogsag', cls: 'an-hog', ms: 9000, words: ['hogging-sagging', 'girder', 'longitudinal'], title: t('Hogging and sagging'), steps: [
      [t('Weight and buoyancy'), t('Along a ship, weight and buoyancy are never spread the same way. The engine and the cargo press down in some places, while the water pushes up all along the bottom. The difference tries to bend the hull, like a long beam.')],
      [t('Hogging'), t('With a wave crest under the middle and the ends over troughs, the bow and stern lose support and drop. The hull bends with its middle up: hogging. The deck is pulled apart and the bottom is pressed together.')],
      [t('Sagging'), t('With crests at both ends and a trough in the middle, the middle loses support and drops: sagging. Now the deck is squeezed and the bottom is stretched. At sea a ship goes from one to the other with every wave.')],
      [t('The hull girder'), t('The hull works as one long box girder. Like the flanges of an I-beam, the deck and the bottom carry most of the bending, so they get the thickest plates and run with longitudinals. Before sailing, the loading computer checks that the cargo does not bend the hull too far.')]] },"""

LABELS = ("hs_weight: t('Weight presses down'), hs_buoy: t('Buoyancy pushes up'), hs_hog: t('Hogging: a crest under the middle'), "
          "hs_stretch: t('Deck stretched'), hs_squeeze: t('Bottom squeezed'), hs_sag: t('Sagging: crests at both ends'), "
          "hs_deckSq: t('Deck squeezed'), hs_botSt: t('Bottom stretched'), hs_flange: t('Deck and bottom are the flanges'), "
          "hs_girder: t('The hull is a box girder'), hs_calc: t('The loading computer checks the bending')")

if __name__ == '__main__':
    install('hogsag', 'shipbuild', svg(), CSS, ENTRY, LABELS, 4)
