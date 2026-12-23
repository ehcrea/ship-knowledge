"""How it works: container stowage (an-stow). Bay/row/tier numbers, cell guides, lashing on deck, the stow plan."""
from lessonkit import N, CREAM, RUST, STEEL, GREY, GREEN, sky_sea, labels, step_css, wrap_svg, install

WL = 340
COLS = ['10', '08', '06', '04', '02', '01', '03', '05', '07', '09']     # seen from astern: port on the left
W, H = 40, 34
X0 = 300
HOLD = [('08', 260), ('06', 294), ('04', 328), ('02', 362)]
DECK = [('82', 212), ('84', 178), ('86', 144)]
PICK = ('03', '84')                     # the container 14 03 84
DROP = ('01', '08')                     # lowered down the cell guides in step 2
REEFER = {('07', '82'), ('09', '82'), ('07', '84'), ('09', '84')}
PAL = [RUST, '#2F5E7A', GREEN, GREY, '#8A5A2B', STEEL]
BLUE = '#1F6FB2'


def colx(r): return X0 + COLS.index(r) * W


def box(x, y, fill, cls, reefer=False):
    o = [f'<g class="{cls}"><rect class="cs-b" x="{x + 1}" y="{y + 1}" width="{W - 2}" height="{H - 2}" fill="{fill}" stroke="{N}" stroke-width="1.2"></rect>',
         f'<path d="M{x + W / 2},{y + 3} V{y + H - 3} M{x + 11},{y + 4} V{y + H - 4} M{x + W - 11},{y + 4} V{y + H - 4}" stroke="{N}" stroke-opacity=".35" stroke-width="1"></path>']
    if reefer:
        o.append(f'<rect x="{x + 6}" y="{y + H - 12}" width="{W - 12}" height="8" fill="#9FB3BF" stroke="{N}" stroke-width=".8"></rect>')
    o.append('</g>')
    return ''.join(o)


def ship():
    o = ['<g class="cs-ship">',
         f'<path d="M262,264 V384 Q262,414 292,414 H708 Q738,414 738,384 V264 Z" fill="#3D5A6C" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M263,{WL} V384 Q263,413 292,413 H708 Q737,413 737,384 V{WL} Z" fill="{RUST}"></path>',
         f'<path d="M262,264 V384 Q262,414 292,414 H708 Q738,414 738,384 V264 Z" fill="none" stroke="{N}" stroke-width="2.4"></path>',
         f'<rect x="{X0}" y="258" width="{W * 10}" height="140" fill="#DCE6EA" stroke="{N}" stroke-width="1.6"></rect>']
    # hold: containers, then the cell guides between them
    k = 0
    for r in COLS:
        for t, y in HOLD:
            k += 1
            if (r, t) == DROP:
                continue
            o.append(box(colx(r), y, PAL[(k * 5) % 6], 'cs-w1'))
    o.append('<g class="cs-guide">' + ''.join(f'<path d="M{X0 + i * W},258 V398" stroke="{STEEL}" stroke-width="3.4"></path>' for i in range(11)) + '</g>')
    o.append(f'<g class="cs-drop"><path class="cs-wire" d="M{colx(DROP[0]) + 8},260 L{colx(DROP[0]) + 20},-200 L{colx(DROP[0]) + 32},260" stroke="{N}" stroke-width="1.6" fill="none"></path>'
             + box(colx(DROP[0]), 260, '#2F5E7A', 'cs-w1') + '</g>')
    # lashing bridges at the sides, hatch cover, deck stack
    lb = ''.join(f'<path d="M{a},264 V178 M{b},264 V178 M{a - 2},212 H{b + 2} M{a - 2},178 H{b + 2} M{a},212 L{b},246" stroke="{GREY}" stroke-width="4" fill="none"></path>'
                 for a, b in ((268, 292), (708, 732)))
    o.append(f'<g class="cs-bridge">{lb}</g>')
    o.append(f'<g class="cs-hatch"><rect x="296" y="247" width="408" height="12" fill="{STEEL}" stroke="{N}" stroke-width="1.6"></rect></g>')
    o.append('<g class="cs-deck">')
    for r in COLS:
        for t, y in DECK:
            if t == '86' and r in ('10', '09'):
                continue
            k += 1
            rf = (r, t) in REEFER
            cls = 'cs-rf' if rf else ('cs-w2' if t == '82' else 'cs-w3')
            if (r, t) == PICK:
                cls += ' cs-pick'
            o.append(box(colx(r), y, '#F4F6F7' if rf else PAL[(k * 5) % 6], cls, rf))
    o.append('<g class="cs-tl">' + ''.join(f'<rect x="{colx(r) + dx}" y="{y - 2}" width="7" height="4" fill="{N}"></rect>'
                                          for r in COLS for y in (247, 212, 178) for dx in (3, W - 10)) + '</g>')
    o.append('<g class="cs-lash">' + ''.join(f'<path d="M{colx(r) + 3},258 L{colx(r) + W - 3},180 M{colx(r) + W - 3},258 L{colx(r) + 3},180" stroke="#2F3B44" stroke-width="1.8"></path>'
                                            for r in COLS) + '</g>')
    o.append('</g></g>')
    return ''.join(o)


def numbers():
    o = ['<g class="o1" style="--d: 1s">']
    o += [f'<text x="{colx(r) + W / 2}" y="134" text-anchor="middle" class="cs-n">{r}</text>' for r in COLS]
    o += [f'<text x="258" y="{y + 23}" text-anchor="end" class="cs-n">{t}</text>' for t, y in HOLD + DECK]
    o.append('</g>')
    # the code, and the row and tier it points at
    x, y = colx(PICK[0]), dict(DECK)[PICK[1]]
    o.append(f'<g class="o1" style="--d: 2.5s"><rect x="{x - 3}" y="140" width="{W + 6}" height="262" fill="none" stroke="{BLUE}" stroke-width="4"></rect>'
             f'<rect x="296" y="{y - 3}" width="408" height="{H + 6}" fill="none" stroke="{GREEN}" stroke-width="4"></rect></g>')
    o.append(f'<g class="o1" style="--d: .5s"><rect x="24" y="46" width="222" height="96" rx="6" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>'
             + ''.join(f'<text x="{cx}" y="96" text-anchor="middle" class="cs-code">{d}</text><rect x="{cx - 28}" y="104" width="56" height="5" fill="{c}"></rect>'
                       for cx, d, c in ((62, '14', RUST), (135, PICK[0], BLUE), (208, PICK[1], GREEN))) + '</g>')
    return ''.join(o)


def svg():
    o = [sky_sea(WL), ship(), numbers()]
    L = [(24, 32, 'start', 1, 0.5, 'code'), (976, 32, 'end', 1, 1.5, 'view'),
         (62, 134, 'middle', 1, 0.8, 'bay'), (135, 134, 'middle', 1, 0.8, 'row'), (208, 134, 'middle', 1, 0.8, 'tier'),
         (24, 312, 'start', 1, 3, 'port'), (976, 312, 'end', 1, 3, 'stbd'),
         (500, 32, 'middle', 2, 0.5, 'lower'), (752, 340, 'start', 2, 3, 'guides'),
         (752, 168, 'start', 3, 1, 'twist'), (752, 204, 'start', 3, 2.5, 'lash'), (752, 240, 'start', 3, 4, 'bridge'), (752, 280, 'start', 3, 5, 'hatch'),
         (500, 36, 'middle', 4, 1, 'weight'), (752, 214, 'start', 4, 3, 'reefer'), (500, 76, 'middle', 4, 5, 'stab')]
    o.append(labels('cs', L))
    return wrap_svg(''.join(o))


S = '.an.an-stow'
CSS = ''.join([
    step_css(S, 4),
    f'{S} text.cs-n{{font-size:17px;fill:{N};stroke:none;font-weight:700}}',
    f'{S} text.cs-code{{font-size:40px;fill:{N};stroke:none;font-weight:800;letter-spacing:.02em}}',
    f'@media (max-width:600px){{{S} text.cs-n{{font-size:23px}}{S} text.cs-code{{font-size:44px}}}}',
    f'{S}.c1 .cs-pick{{animation:an-pulse 1s 4s ease-in-out 3}}',
    # step 2: the deck stack and the hatch cover come off, a container goes down the guides
    f'{S}.c2 .cs-deck,{S}.c2 .cs-hatch,{S}.c2 .cs-bridge{{animation:cs-off 1s both}}@keyframes cs-off{{to{{opacity:.12}}}}',
    f'{S}.c2 .cs-drop{{animation:cs-drop 5s 1s ease-in-out both}}@keyframes cs-drop{{from{{transform:translateY(-340px)}}to{{transform:none}}}}',
    f'{S} .cs-wire{{opacity:0}}{S}.c2 .cs-wire{{opacity:1}}',
    f'{S}.c2 .cs-guide{{animation:an-pulse 1.2s 3s ease-in-out 3}}',
    # step 3: twistlocks, lashing bars, lashing bridges
    f'{S} .cs-lash{{opacity:0}}{S}.r3 .cs-lash{{opacity:1}}{S}.c3 .cs-lash{{animation:an-fade 1.5s 2.5s both}}',
    f'{S}.c3 .cs-tl{{animation:an-pulse 1s 1s ease-in-out 3}}{S}.c3 .cs-bridge{{animation:an-pulse 1s 4s ease-in-out 3}}{S}.c3 .cs-hatch{{animation:an-pulse 1s 5s ease-in-out 2}}',
    # step 4: heavy low, light high; reefers; the ship rolls a little
    f'{S}.r4 .cs-w1 .cs-b{{fill:#34424C}}{S}.r4 .cs-w2 .cs-b{{fill:#76868F}}{S}.r4 .cs-w3 .cs-b{{fill:#C3CED4}}{S}.c4 .cs-b{{transition:fill 1.5s .5s}}',
    f'{S}.c4 .cs-rf{{animation:an-pulse 1s 3s ease-in-out 3}}',
    f'{S} .cs-ship{{transform-origin:500px 340px}}{S}.c4 .cs-ship{{animation:cs-roll 5s 5s ease-in-out infinite}}'
    f'@keyframes cs-roll{{0%,100%{{transform:none}}25%{{transform:rotate(-1.5deg)}}75%{{transform:rotate(1.5deg)}}}}',
    f'{S}.paused .cs-ship{{animation-play-state:paused}}',
])

ENTRY = """{ id: 'stowage', cls: 'an-stow', ms: 9000, words: ['teu', 'lashing', 'hatch', 'hold'], title: t('Container stowage'), steps: [
      [t('Bay, row and tier'), t('Every container slot on board has a six-digit number. The bay counts along the ship, the row across it from the centre line, odd numbers to starboard and even to port, and the tier upwards: 02, 04, 06 in the hold, 82 and up on deck. So 140384 is bay 14, row 03, tier 84.')],
      [t('Cell guides'), t('Below deck, the hold is divided into cells by upright steel rails, the cell guides. The crane lowers each container straight down its cell, and the guides hold the stack in place, so containers in the hold need no lashing. Then the hatch covers go back on.')],
      [t('Lashing on deck'), t('On deck, the containers stand on the hatch covers. Twistlocks lock each corner to the container below, and lashing bars tie the lower tiers down. The crew fit them from the lashing bridges, steel walkways between the bays.')],
      [t('The stow plan'), t('Before the ship arrives, a planner decides where every box goes. Heavy containers go low and light ones high, to keep the ship stable. Reefers, refrigerated containers, need a power socket, and boxes for the next port must come off first. A loading computer checks stability and strength before she sails.')]] },"""

LABELS = ("cs_code: t('Every slot has a number'), cs_view: t('Bay 14, seen from astern'), cs_bay: t('Bay'), cs_row: t('Row'), cs_tier: t('Tier'), "
          "cs_port: t('Port'), cs_stbd: t('Starboard'), cs_lower: t('Lowered into the hold'), cs_guides: t('Cell guides'), "
          "cs_twist: t('Twistlocks'), cs_lash: t('Lashing bars'), cs_bridge: t('Lashing bridge'), cs_hatch: t('Hatch cover'), "
          "cs_weight: t('Heavy low, light high'), cs_reefer: t('Reefers plugged in'), cs_stab: t('Stability checked')")

if __name__ == '__main__':
    install('stowage', 'trawl', svg(), CSS, ENTRY, LABELS, 4)
