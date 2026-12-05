"""How it works: pilot boarding (an-pilot). Ladder rigged, pilot boat alongside, the climb, flag H and away."""
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, ORANGE, labels, step_css, wrap_svg, install

WL, DECK = 300, 170
LX = 560                    # pilot ladder
BX = 412                    # pilot boat alongside (stern x)
MAST = 160


def flag(kind):
    x, y = MAST + 2, 34
    if kind == 'G':   # yellow and blue vertical stripes
        body = ''.join(f'<rect x="{x + k * 7}" y="{y}" width="7" height="24" fill="{"#E2B13C" if k % 2 == 0 else "#1F4E8C"}"></rect>' for k in range(6))
    else:             # white and red halves
        body = f'<rect x="{x}" y="{y}" width="21" height="24" fill="#FFFFFF"></rect><rect x="{x + 21}" y="{y}" width="21" height="24" fill="#C8102E"></rect>'
    return f'<g class="pb-{kind}">{body}<rect x="{x}" y="{y}" width="42" height="24" fill="none" stroke="{N}" stroke-width="1.2"></rect></g>'


def boat():
    return ('<g class="pb-boat">'
            f'<path d="M0,-12 H112 L152,-18 L142,8 H10 Q0,8 0,0 Z" fill="{ORANGE}" stroke="{N}" stroke-width="1.8"></path>'
            f'<path d="M0,0 H146" stroke="{N}" stroke-width="1"></path>'
            f'<rect x="26" y="-40" width="56" height="28" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>'
            + ''.join(f'<rect x="{32 + k * 16}" y="-34" width="11" height="8" fill="#9FB3BF"></rect>' for k in range(3))
            + f'<text x="54" y="-15" text-anchor="middle" class="pb-word">PILOT</text>'
            f'<path d="M140,-18 Q156,-14 150,6" stroke="{N}" stroke-width="5" fill="none"></path></g>')


def person():
    return ('<g class="pb-pilot"><circle cx="0" cy="-19" r="3.8" fill="' + N + '"></circle>'
            f'<path d="M-4,-15 h8 l1,9 h-10 Z" fill="{ORANGE}" stroke="{N}" stroke-width=".8"></path>'
            f'<path d="M-2,-6 V0 M2,-6 V0" stroke="{N}" stroke-width="1.6"></path></g>')


def svg():
    waves = ' '.join('q12,-5 24,0 t24,0' for _ in range(24))
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         f'<rect x="0" y="{WL}" width="1000" height="{440 - WL}" fill="{SEA}"></rect>',
         f'<path class="pb-wave" d="M0,{WL} {waves}" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         # ship: high side, superstructure aft (left), bow off to the right
         f'<path d="M40,{DECK} H1000 V350 H90 Q46,350 42,300 Z" fill="#3D5A6C" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M41,{WL + 6} H1000 V350 H90 Q46,350 42,{WL + 6} Z" fill="{RUST}"></path>',
         f'<path d="M40,{DECK} H1000 V350 H90 Q46,350 42,300 Z" fill="none" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M40,{DECK - 12} H1000" stroke="{N}" stroke-width="1.2"></path>' + ''.join(f'<path d="M{x},{DECK - 12} V{DECK}" stroke="{N}" stroke-width="1"></path>' for x in range(52, 1000, 24)),
         f'<rect x="90" y="70" width="150" height="{DECK - 70}" fill="{CREAM}" stroke="{N}" stroke-width="2"></rect>',
         ''.join(f'<rect x="{100 + k * 22}" y="{y}" width="13" height="9" fill="#9FB3BF"></rect>' for k in range(6) for y in (82, 110, 138)),
         f'<rect x="80" y="60" width="170" height="10" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>',
         f'<path d="M{MAST},60 V24 M{MAST - 14},34 H{MAST + 2}" stroke="{N}" stroke-width="2.4"></path>',
         flag('G'), flag('H'),
         # pilot ladder on the lee side
         '<g class="pb-ladder">' + f'<path d="M{LX - 8},{DECK} V{WL - 16} M{LX + 8},{DECK} V{WL - 16}" stroke="#8E6A3C" stroke-width="2.4"></path>'
         + ''.join(f'<path d="M{LX - 9},{y} H{LX + 9}" stroke="#C69A5B" stroke-width="3.4"></path>' for y in range(DECK + 12, WL - 14, 12)) + '</g>',
         f'<rect x="0" y="{WL}" width="1000" height="{440 - WL}" fill="{SEA}" opacity=".8"></rect>',
         f'<path class="pb-wave" d="M0,{WL} {waves}" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         f'<g class="pb-at">' + boat() + '</g>',
         f'<g class="pb-move">' + person() + '</g>']
    L = [(LX + 22, 236, 'start', 1, 3, 'ladder'), (MAST + 52, 52, 'start', 1, 1.5, 'flagG'),
         (BX + 70, 390, 'middle', 2, 3.5, 'boat'),
         (LX + 22, 214, 'start', 3, 1.5, 'climb'),
         (MAST + 52, 52, 'start', 4, 2, 'flagH')]
    o.append(labels('pb', L))
    return wrap_svg(''.join(o))


S = '.an.an-pilot'
PB = (BX + 136, WL - 12)        # the pilot on the boat's foredeck
CSS = ''.join([
    step_css(S, 4),
    f'{S} text.pb-word{{font-size:11px;stroke:none;fill:{N};font-weight:800;letter-spacing:.06em}}',
    f'{S} .pb-wave{{animation:pb-wave 1.6s linear infinite}}@keyframes pb-wave{{to{{transform:translateX(-48px)}}}}',
    f'{S}.paused .pb-wave{{animation-play-state:paused}}',
    # flags: G until the pilot is on board, then H
    f'{S} .pb-H{{opacity:0}}{S}.r4 .pb-H{{opacity:1}}{S}.r4 .pb-G{{opacity:0}}{S}.c4 .pb-H{{animation:an-fade .6s 2s both}}{S}.c4 .pb-G{{animation:pb-down .6s 2s both}}@keyframes pb-down{{from{{opacity:1}}to{{opacity:0}}}}',
    f'{S} .pb-ladder{{opacity:0}}{S}.r1 .pb-ladder{{opacity:1}}{S}.c1 .pb-ladder{{animation:an-fade 1.5s 1s both}}',
    # the boat: alongside in step 2, away in step 4
    f'{S} .pb-at{{opacity:0;transform:translate(-220px,{WL}px)}}{S}.r2 .pb-at{{opacity:1;transform:translate({BX}px,{WL}px)}}',
    f'{S}.c2 .pb-at{{animation:pb-in 5s ease-out both}}@keyframes pb-in{{from{{transform:translate(-220px,{WL}px)}}to{{transform:translate({BX}px,{WL}px)}}}}',
    f'{S}.c2 .pb-boat,{S}.c3 .pb-boat{{animation:pb-bob 1.6s ease-in-out infinite}}@keyframes pb-bob{{0%,100%{{transform:none}}50%{{transform:translateY(5px)}}}}',
    f'{S}.r4 .pb-at{{opacity:0;transform:translate(1100px,{WL + 10}px)}}{S}.c4 .pb-at{{animation:pb-off 5s .5s ease-in both}}@keyframes pb-off{{from{{opacity:1;transform:translate({BX}px,{WL}px)}}99%{{opacity:1}}to{{opacity:0;transform:translate(1100px,{WL + 10}px)}}}}',
    # the pilot: rides in on the boat, climbs, goes to the bridge
    f'{S} .pb-move{{opacity:0;transform:translate({PB[0]}px,{PB[1]}px)}}{S}.r2 .pb-move{{opacity:1}}',
    f'{S}.c2 .pb-move{{animation:pb-ride 5s ease-out both}}@keyframes pb-ride{{from{{transform:translate({PB[0] - BX - 220}px,{PB[1]}px)}}to{{transform:translate({PB[0]}px,{PB[1]}px)}}}}',
    f'{S}.r3 .pb-move{{transform:translate({LX + 34}px,{DECK}px)}}',
    f'{S}.c3 .pb-move{{animation:pb-climb 6s .5s ease-in-out both}}@keyframes pb-climb{{0%{{transform:translate({PB[0]}px,{PB[1]}px)}}'
    f'12%{{transform:translate({LX}px,{WL - 22}px)}}82%{{transform:translate({LX}px,{DECK}px)}}100%{{transform:translate({LX + 34}px,{DECK}px)}}}}',
    f'{S}.r4 .pb-move{{opacity:0;transform:translate(236px,{DECK}px)}}',
    f'{S}.c4 .pb-move{{animation:pb-bridge 3s ease-in-out both}}@keyframes pb-bridge{{from{{opacity:1;transform:translate({LX + 34}px,{DECK}px)}}90%{{opacity:1}}to{{opacity:0;transform:translate(236px,{DECK}px)}}}}',
])

ENTRY = """{ id: 'pilot', cls: 'an-pilot', ms: 8500, words: ['freeboard', 'bridge', 'knot'], title: t('Pilot boarding'), steps: [
      [t('Ready for the pilot'), t('Near a port, a local pilot comes on board to guide the ship in. The ship slows down and turns, so that the pilot ladder hangs on the side away from the wind and waves: the lee side. Flag G means “I need a pilot”.')],
      [t('Alongside'), t('The pilot boat comes up from astern and runs alongside at the same speed, pressing its bow against the ship\\'s side right at the ladder.')],
      [t('Climbing aboard'), t('The pilot steps across at the top of a wave and climbs up. A pilot ladder alone may be used for a climb of up to 9 metres; when the side is higher, it is combined with the ship\\'s accommodation ladder.')],
      [t('Pilot on board'), t('The pilot boat peels away, and the ship hoists flag H: “I have a pilot on board”. The pilot goes up to the bridge to advise the captain, who stays in command of the ship.')]] },"""

LABELS = ("pb_ladder: t('Pilot ladder'), pb_flagG: t('Flag G'), pb_boat: t('Pilot boat'), pb_climb: t('The pilot climbs aboard'), pb_flagH: t('Flag H')")

if __name__ == '__main__':
    install('pilot', 'helideck', svg(), CSS, ENTRY, LABELS, 4)
