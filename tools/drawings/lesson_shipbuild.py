"""How it works: how a ship is built (an-build). Workshop, first block in the dock, blocks joined, float-out."""
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, GREY, ORANGE, YELLOW, SAND, labels, step_css, wrap_svg, install

GROUND, FLOOR = 300, 410            # ground level, dock floor
DECK, BOT = 300, 400                # ship's deck and bottom in the dock
EDGES = [158, 275, 390, 500, 615, 730, 864]
ORDER = [2, 3, 1, 4, 0, 5]          # the order the blocks go in: keel block first
BEAM = 66                           # underside of the crane beam
HULL = f'M160 {DECK} L860 {DECK} Q840 370 790 {BOT} L215 {BOT} Q175 370 160 340 Z'
LIFT = 210                          # how far above its place a block starts
BLUE, RED = '#2F5E7A', '#9A3A1E'


def shop():
    o = ['<g class="sb-shop">', f'<rect x="0" y="0" width="1000" height="440" fill="#E4E9EC"></rect>',
         f'<rect x="0" y="380" width="1000" height="60" fill="#B9C2C7"></rect>',
         f'<path d="M0 380 H1000" stroke="{N}" stroke-width="1.6"></path>']
    # a stack of plates
    for k in range(5):
        o.append(f'<rect x="{60 + k * 3}" y="{366 - k * 8}" width="160" height="7" fill="#6F7F89" stroke="{N}" stroke-width="1"></rect>')
    # the panel: a plate with stiffeners welded on one by one
    o.append(f'<rect x="300" y="360" width="260" height="10" fill="#6F7F89" stroke="{N}" stroke-width="1.2"></rect>')
    for i, x in enumerate(range(320, 560, 40)):
        o.append(f'<g class="sb-st sb-st{i}"><path d="M{x} 360 V322 M{x - 7} 322 H{x + 7}" stroke="{STEEL}" stroke-width="4"></path></g>')
    o.append('<g class="sb-spark"><path d="M0 -9 L2 -2 L9 0 L2 2 L0 9 L-2 2 L-9 0 L-2 -2 Z" fill="#FFD25A" stroke="#E07B2A" stroke-width="1"></path></g>')
    # the finished block, drawn in perspective
    o.append('<g class="sb-blk">'
             f'<path d="M660 380 L660 260 L860 260 L860 380 Z" fill="{BLUE}" stroke="{N}" stroke-width="1.8"></path>'
             f'<path d="M660 260 L710 228 L910 228 L860 260 Z" fill="#7C98AA" stroke="{N}" stroke-width="1.8"></path>'
             f'<path d="M860 260 L910 228 L910 348 L860 380 Z" fill="#244B62" stroke="{N}" stroke-width="1.8"></path>'
             + ''.join(f'<path d="M{x} 262 V378" stroke="#8FB0C2" stroke-width="1.4"></path>' for x in range(690, 860, 30))
             + f'<path d="M660 340 H860" stroke="{RED}" stroke-width="4"></path></g>')
    for x1, x2 in ((232, 286), (580, 640)):
        o.append(f'<path class="sb-arr" d="M{x1} 340 L{x2} 340 M{x2 - 9} 333 L{x2} 340 L{x2 - 9} 347" stroke="{N}" stroke-width="2.4" fill="none" stroke-linecap="round"></path>')
    o.append('</g>')
    return ''.join(o)


def block(i):
    x1, x2 = EDGES[i], EDGES[i + 1]
    return (f'<g clip-path="url(#sbhull)"><rect x="{x1}" y="{DECK}" width="{x2 - x1}" height="{BOT - DECK}" fill="{BLUE}"></rect>'
            f'<rect x="{x1}" y="362" width="{x2 - x1}" height="{BOT - 362}" fill="{RED}"></rect>'
            f'<path d="M{x1} {DECK + 8} H{x2}" stroke="#8FB0C2" stroke-width="1.2"></path></g>'
            f'<path d="M{x1} {DECK} V{BOT}" stroke="{N}" stroke-width="1" clip-path="url(#sbhull)"></path>'
            f'<path d="M{x2} {DECK} V{BOT}" stroke="{N}" stroke-width="1" clip-path="url(#sbhull)"></path>')


def house():
    return (f'<rect x="180" y="210" width="110" height="90" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>'
            f'<rect x="170" y="202" width="130" height="10" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>'
            + ''.join(f'<rect x="{190 + k * 18}" y="{y}" width="11" height="8" fill="#9FB3BF"></rect>' for k in range(5) for y in (222, 244, 266))
            + f'<rect x="252" y="176" width="22" height="26" fill="{RED}" stroke="{N}" stroke-width="1.4"></rect>')


def crane_parts(cx, top):
    """Trolley under the beam and the cable down to a load whose top is at `top` when landed."""
    return (f'<rect x="{cx - 16}" y="{BEAM}" width="32" height="10" fill="{YELLOW}" stroke="{N}" stroke-width="1.2"></rect>'
            f'<path class="sb-cable" style="transform-origin:{cx}px {BEAM + 10}px" d="M{cx - 8} {BEAM + 10} L{cx - 8} {top} M{cx + 8} {BEAM + 10} L{cx + 8} {top}" stroke="{N}" stroke-width="1.6"></path>')


def dock():
    o = ['<g class="sb-dock">',
         f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         # land, the dock pit and the river beyond the gate
         f'<rect x="0" y="{GROUND}" width="1000" height="140" fill="{SAND}"></rect>',
         f'<rect x="90" y="{GROUND}" width="850" height="{FLOOR - GROUND}" fill="#BFC9CE"></rect>',
         f'<rect x="950" y="330" width="50" height="110" fill="{SEA}"></rect>',
         f'<g class="sb-water"><rect x="90" y="{GROUND}" width="860" height="{FLOOR - GROUND}" fill="{SEA}" opacity=".9"></rect>'
         f'<path d="M90 {GROUND} H950" stroke="{WAVE}" stroke-width="2"></path></g>',
         f'<path d="M90 {GROUND} V{FLOOR} H940" stroke="{N}" stroke-width="2" fill="none"></path>',
         ''.join(f'<rect x="{x}" y="{BOT}" width="22" height="{FLOOR - BOT}" fill="#8E7A50" stroke="{N}" stroke-width="1"></rect>' for x in range(230, 780, 70)),
         f'<g class="sb-gate"><rect x="938" y="{GROUND - 6}" width="14" height="{FLOOR - GROUND + 6}" fill="{STEEL}" stroke="{N}" stroke-width="1.6"></rect></g>',
         '<g class="sb-ship">']
    for k, i in enumerate(ORDER):
        cx = (EDGES[i] + EDGES[i + 1]) / 2
        o.append(f'<g class="sb-b sb-b{k}"><g class="sb-load">{block(i)}</g><g class="sb-hook">{crane_parts(cx, DECK)}</g></g>')
    o.append(f'<g class="sb-b sb-b6"><g class="sb-load">{house()}</g><g class="sb-hook">{crane_parts(235, 176)}</g></g>')
    o.append(f'<path d="{HULL}" fill="none" stroke="{N}" stroke-width="2.2" class="sb-outline"></path>')
    o.append('</g>')
    # gantry crane, in front
    o.append(f'<path d="M30 {GROUND} L44 50 M970 {GROUND} L956 50" stroke="{ORANGE}" stroke-width="10"></path>'
             f'<rect x="20" y="44" width="960" height="{BEAM - 44}" fill="{ORANGE}" stroke="{N}" stroke-width="1.6"></rect>'
             + ''.join(f'<path d="M{x} 46 L{x + 20} {BEAM - 2}" stroke="#B84F14" stroke-width="2"></path>' for x in range(30, 960, 40)))
    o.append('</g>')
    return ''.join(o)


def svg():
    o = [f'<defs><clipPath id="sbhull"><path d="{HULL}"></path></clipPath></defs>', dock(), shop()]
    L = [(24, 32, 'start', 1, 0.5, 'shop'), (140, 300, 'middle', 1, 1, 'plates'), (430, 296, 'middle', 1, 2.5, 'weld'), (785, 200, 'middle', 1, 6, 'block'),
         (500, 140, 'middle', 2, 0.5, 'dock'), (445, 284, 'middle', 2, 4.2, 'first'),
         (660, 140, 'middle', 3, 9, 'join'), (235, 160, 'middle', 3, 10.5, 'house'),
         (500, 140, 'middle', 4, 1, 'flood'), (560, 270, 'middle', 4, 4.5, 'float'), (930, 262, 'end', 4, 6.5, 'gate')]
    o.append(labels('sb', L))
    return wrap_svg(''.join(o))


S = '.an.an-build'


def drop(k, delay, dur):
    """Block k comes down from under the crane beam into its place."""
    c = 2 if k == 0 else 3
    top = 176 if k == 6 else DECK            # top of the load when it is down
    lift = top - BEAM - 12                   # starts just under the trolley
    a = 12 / (top - BEAM - 10)               # cable length at the start, as a fraction
    return (f'{S}.c{c} .sb-b{k} .sb-load{{animation:sb-drop{k} {dur}s {delay}s ease-in-out both}}'
            f'@keyframes sb-drop{k}{{0%{{opacity:0;transform:translateY(-{lift}px)}}8%{{opacity:1}}100%{{opacity:1;transform:none}}}}'
            f'{S}.c{c} .sb-b{k} .sb-hook{{animation:sb-hook {dur + 0.6}s {delay}s both}}'
            f'{S}.c{c} .sb-b{k} .sb-cable{{animation:sb-cable{k} {dur}s {delay}s ease-in-out both}}'
            f'@keyframes sb-cable{k}{{from{{transform:scaleY({a:.3f})}}to{{transform:none}}}}')


CSS = ''.join([
    step_css(S, 4),
    # the workshop in step 1, the dock from step 2
    f'{S} .sb-shop{{opacity:0}}{S}.c1 .sb-shop{{opacity:1}}{S}.c2 .sb-shop{{animation:sb-out 1s both}}@keyframes sb-out{{from{{opacity:1}}to{{opacity:0}}}}',
    ''.join(f'{S}.c1 .sb-st{i}{{animation:an-fade .3s {1.5 + i * 0.55:.2f}s both}}' for i in range(6)),
    f'{S} .sb-spark{{opacity:0}}{S}.c1 .sb-spark{{animation:sb-spark 3.3s 1.5s steps(6) both}}'
    f'@keyframes sb-spark{{0%{{opacity:1;transform:translate(320px,360px)}}99%{{opacity:1;transform:translate(595px,360px)}}100%{{opacity:0;transform:translate(595px,360px)}}}}',
    f'{S}.c1 .sb-blk{{animation:an-fade 1s 5.2s both}}{S}.c1 .sb-arr{{animation:an-fade .6s 4.6s both}}',
    # blocks: hidden until their step, then lowered in; the hook and cable go away once a block is down
    f'{S} .sb-b{{opacity:0}}{S}.r2 .sb-b0{{opacity:1}}' + ''.join(f'{S}.r3 .sb-b{k}{{opacity:1}}' for k in range(1, 7)),
    f'{S} .sb-hook{{opacity:0}}',
    f'@keyframes sb-hook{{0%{{opacity:0}}8%{{opacity:1}}85%{{opacity:1}}100%{{opacity:0}}}}',
    drop(0, 0.8, 3),
    ''.join(drop(k, 0.6 + (k - 1) * 1.45, 1.6) for k in range(1, 7)),
    f'{S}.c3 .sb-outline{{opacity:0;animation:an-fade 1s 9s both}}{S}.c2 .sb-outline{{opacity:0}}',
    # step 4: the dock fills, the ship floats up, the gate opens and she is pulled out
    f'{S} .sb-water{{transform:translateY({FLOOR - GROUND}px)}}{S}.r4 .sb-water{{transform:translateY(30px)}}',
    f'{S}.c4 .sb-water{{animation:sb-fill 4s .5s ease-in-out both}}@keyframes sb-fill{{from{{transform:translateY({FLOOR - GROUND}px)}}to{{transform:translateY(30px)}}}}',
    f'{S}.r4 .sb-ship{{transform:translate(70px,-12px)}}',
    f'{S}.c4 .sb-ship{{animation:sb-float 9s .5s ease-in-out both}}@keyframes sb-float{{0%,30%{{transform:none}}50%,70%{{transform:translateY(-12px)}}100%{{transform:translate(70px,-12px)}}}}',
    f'{S}.r4 .sb-gate{{opacity:0}}{S}.c4 .sb-gate{{animation:sb-gate 1.5s 5.5s both}}@keyframes sb-gate{{from{{opacity:1;transform:none}}to{{opacity:0;transform:translateY(60px)}}}}',
])

ENTRY = """{ id: 'shipbuild', cls: 'an-build', ms: 12000, words: ['block', 'welding', 'keel'], title: t('How a ship is built'), steps: [
      [t('Plates become blocks'), t('A steel ship starts as flat plates. Machines cut them to shape, and welders join them into panels with stiffeners on one side. The panels are welded together into blocks, big box-shaped pieces of the hull, already fitted with pipes and cables.')],
      [t('The first block'), t('In the building dock, a gantry crane lowers the first block onto rows of keel blocks. This is the keel laying, often marked with a ceremony and a coin placed under the block for luck.')],
      [t('Joining the blocks'), t('Block by block the hull grows, each one welded to the next. Last comes the superstructure, built as one large block. A big ship is put together from a few hundred blocks in a few months.')],
      [t('Afloat'), t('The dock is flooded and the ship floats for the first time. The dock gate opens and tugs pull her out to the fitting-out quay. Other yards build on a sloping slipway and let the hull slide into the water.')]] },"""

LABELS = ("sb_shop: t('In the workshop'), sb_plates: t('Steel plates'), sb_weld: t('Stiffeners welded on'), sb_block: t('A finished block'), "
          "sb_dock: t('The building dock'), sb_first: t('First block: keel laying'), sb_join: t('Blocks welded together'), sb_house: t('Superstructure block'), "
          "sb_flood: t('The dock is flooded'), sb_float: t('Afloat for the first time'), sb_gate: t('Dock gate')")

if __name__ == '__main__':
    install('shipbuild', 'stowage', svg(), CSS, ENTRY, LABELS, 4)
