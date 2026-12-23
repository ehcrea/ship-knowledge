"""How it works: load lines and draught marks (an-load). The Plimsoll mark, seasons, fresh water, reading the draught."""
from lessonkit import N, SEA, WAVE, labels, step_css, arrow, wrap_svg, install

HULL, MARK = '#33505F', '#F3F0E8'
DECK, CY, R = 90, 230, 56          # deck line top, Plimsoll ring centre and radius
VX = 404                           # load line marks: vertical line
MARKS = {'TF': (176, -1), 'F': (200, -1), 'T': (206, 1), 'S': (230, 1), 'W': (254, 1), 'WNA': (278, 1)}   # top edge, side
FRESH = '#B9CBB0'
SCALE = 150                        # px per metre on the bow; 8.0 m at y 380
def dy(m): return 380 - (m - 8.0) * SCALE


def left():
    o = ['<g class="ll-left">',
         f'<rect x="20" y="40" width="590" height="400" fill="{HULL}"></rect>',
         f'<rect x="120" y="{DECK}" width="150" height="9" fill="{MARK}"></rect>',
         f'<circle cx="195" cy="{CY}" r="{R}" fill="none" stroke="{MARK}" stroke-width="9"></circle>',
         f'<rect x="82" y="{CY}" width="226" height="9" fill="{MARK}"></rect>',
         f'<text x="{195 - R - 18}" y="{CY - 10}" text-anchor="middle" class="ll-m">L</text><text x="{195 + R + 18}" y="{CY - 10}" text-anchor="middle" class="ll-m">R</text>',
         f'<rect x="{VX}" y="166" width="9" height="122" fill="{MARK}"></rect>']
    for k, (y, side) in MARKS.items():
        if side > 0:
            o.append(f'<rect class="ll-{k}" x="{VX + 9}" y="{y}" width="106" height="8" fill="{MARK}"></rect>'
                     f'<text x="{VX + 121}" y="{y + 9}" class="ll-m">{k}</text>')
        else:
            o.append(f'<rect class="ll-{k}" x="{VX - 106}" y="{y}" width="106" height="8" fill="{MARK}"></rect>'
                     f'<text x="{VX - 112}" y="{y + 9}" text-anchor="end" class="ll-m">{k}</text>')
    o.append('<g class="ll-wl"><rect class="ll-water" x="20" y="0" width="590" height="460" fill="' + SEA + '" opacity=".9"></rect>'
             f'<path d="M20,0 ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(12)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path></g>')
    o.append(f'<path class="o1" style="--d: 3s" d="M56,{DECK} V{CY} M49,{DECK} H63 M49,{CY} H63" stroke="{MARK}" stroke-width="2.4"></path>')
    o.append('</g>')
    return ''.join(o)


def right():
    o = ['<g class="ll-right">',
         f'<path d="M640,40 H880 Q930,40 944,130 L958,300 Q962,390 920,440 H640 Z" fill="{HULL}"></path>']
    for m, lab in ((8.0, '8M'), (8.2, '2'), (8.4, '4'), (8.6, '6'), (8.8, '8'), (9.0, '9M')):
        o.append(f'<text x="880" y="{dy(m):.0f}" text-anchor="middle" class="ll-d">{lab}</text>')
    o.append(f'<g class="ll-bow"><rect x="640" y="{dy(8.4):.0f}" width="330" height="200" fill="{SEA}" opacity=".92"></rect>'
             f'<path d="M640,{dy(8.4):.0f} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(7)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path></g>')
    o.append(arrow(800, dy(8.4) - 2, 858, dy(8.4) - 2, 'o4', N, 2.4, 9).replace('class="o4"', 'class="o4" style="--d: 2.5s"'))
    o.append('</g>')
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="#EEF3F5"></rect>', left(), right(),
         '<text x="24" y="28" class="sm">{{an.l.ll_side}}</text><text x="644" y="28" class="sm">{{an.l.ll_bowSide}}</text>']
    L = [(282, DECK + 9, 'start', 1, 2, 'deckLine'), (66, 166, 'start', 1, 3, 'freeboard'), (195, 316, 'middle', 1, 4, 'plimsoll'),
         (VX + 4, 152, 'middle', 1, 5, 'marks'),
         (300, 340, 'middle', 2, 3, 'summer'),
         (300, 340, 'middle', 3, 3.5, 'fresh'),
         (770, 200, 'middle', 4, 1, 'draughtMarks'), (790, 410, 'middle', 4, 3, 'reading')]
    o.append(labels('ll', L, {'draughtMarks': 'll-dark', 'deckLine': 'll-dark', 'freeboard': 'll-dark', 'plimsoll': 'll-dark', 'marks': 'll-dark'}))
    return wrap_svg(''.join(o))


S = '.an.an-load'
CSS = ''.join([
    step_css(S, 4),
    f'{S} text.ll-m{{font-size:15px;fill:{MARK};stroke:none;font-weight:700}}{S} text.ll-d{{font-size:21px;fill:{MARK};stroke:none;font-weight:700}}',
    f'@media (max-width:600px){{{S} text.ll-m{{font-size:19px}}{S} text.ll-d{{font-size:26px}}}}',
    # labels on the dark hull: light text
    f'{S} text.ll-dark{{fill:{MARK};stroke:{HULL}}}',
    # water on the ship's side: below the marks, at S, then fresh water up to F
    f'{S} .ll-wl{{transform:translateY(330px)}}',
    f'{S}.c1 .ll-wl{{animation:ll-w1 3s ease-out both}}@keyframes ll-w1{{from{{transform:translateY(420px)}}to{{transform:translateY(330px)}}}}',
    f'{S}.r2 .ll-wl{{transform:translateY({MARKS["S"][0]}px)}}{S}.c2 .ll-wl{{animation:ll-w2 5s .5s ease-in-out both}}@keyframes ll-w2{{from{{transform:translateY(330px)}}to{{transform:translateY({MARKS["S"][0]}px)}}}}',
    f'{S}.c2 .ll-S{{animation:an-pulse 1s 5.5s ease-in-out 3}}',
    f'{S}.r3 .ll-wl{{transform:translateY({MARKS["F"][0]}px)}}{S}.c3 .ll-wl{{animation:ll-w3 5s 1s ease-in-out both}}@keyframes ll-w3{{from{{transform:translateY({MARKS["S"][0]}px)}}to{{transform:translateY({MARKS["F"][0]}px)}}}}',
    f'{S}.r3 .ll-water{{fill:{FRESH}}}{S}.c3 .ll-water{{animation:ll-fresh 2s .5s both}}@keyframes ll-fresh{{from{{fill:{SEA}}}to{{fill:{FRESH}}}}}',
    f'{S}.c3 .ll-F{{animation:an-pulse 1s 6s ease-in-out 3}}',
    # the side not being talked about is dimmed
    f'{S} .ll-right{{opacity:.4}}{S}.r4 .ll-right{{opacity:1}}{S}.r4 .ll-left{{opacity:.4}}{S}.c4 .ll-left,{S}.c4 .ll-right{{transition:opacity 1s}}',
    f'{S}.c4 .ll-bow{{animation:ll-swell 3s ease-in-out infinite}}@keyframes ll-swell{{0%,100%{{transform:translateY(-4px)}}50%{{transform:translateY(4px)}}}}',
])

ENTRY = """{ id: 'loadline', cls: 'an-load', ms: 9000, words: ['load-line', 'freeboard', 'draught'], title: t('Load lines and draught marks'), steps: [
      [t('The Plimsoll mark'), t('Painted on both sides of a ship, midships, the load line marks show how deep she may be loaded. The ring with a line through it is the Plimsoll mark. The height of the side from the deck line down to it is the freeboard: hull kept above the water, as a reserve.')],
      [t('Summer and winter'), t('A ship may be loaded until the water reaches the right mark, and no deeper. S is the summer mark. In winter, when storms are more likely, she must keep more freeboard: W. Ships up to 100 m long have one more mark, WNA, for winter in the North Atlantic. In the tropics she may load a little deeper: T.')],
      [t('Fresh water'), t('Fresh water is less dense than sea water, so a ship floats deeper in a river. In fresh water she may load down to the F mark (TF in the tropics), because she will rise back to her sea water mark once she reaches the sea.')],
      [t('Reading the draught'), t('Draught marks at the bow and the stern show how deep the ship floats. The figures are 10 cm high and 20 cm apart. Where the water touches the bottom of a figure, the draught is that figure: here 8.40 m. Bow and stern readings together show whether she floats level.')]] },"""

LABELS = ("ll_side: t('Ship\\'s side, midships'), ll_bowSide: t('Bow'), ll_deckLine: t('Deck line'), ll_freeboard: t('Freeboard'), ll_plimsoll: t('Plimsoll mark'), "
          "ll_marks: t('Load line marks'), ll_summer: t('Loaded to the summer mark'), ll_fresh: t('In fresh water she floats deeper'), "
          "ll_draughtMarks: t('Draught marks'), ll_reading: t('Draught 8.40 m')")

if __name__ == '__main__':
    install('loadline', 'turning', svg(), CSS, ENTRY, LABELS, 4)
