"""How it works: trawl fishing (an-trawl). Shooting the net, towing, hauling, catch on board."""
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, GREY, YELLOW, SAND, labels, step_css, wrap_svg, install

WL, BED = 130, 400
SX, SY = 642, 124            # warps leave the stern here
DX, DY = 345, 330            # trawl doors on the bottom
K1, K3 = 0.15, 0.12          # how far out the gear is at the start of shooting / end of hauling
VX, VY = DX - SX, DY - SY


def trawler():
    return ('<g class="tw-boat">'
            f'<path d="M640,{WL - 14} H840 L880,{WL - 30} L866,{WL + 10} Q860,{WL + 18} 840,{WL + 18} H656 Q642,{WL + 18} 640,{WL + 4} Z" fill="#2F5E7A" stroke="{N}" stroke-width="2"></path>'
            f'<path d="M641,{WL} H872" stroke="{RUST}" stroke-width="5"></path>'
            f'<rect x="780" y="{WL - 62}" width="56" height="48" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>'
            + ''.join(f'<rect x="{786 + k * 16}" y="{WL - 54}" width="10" height="8" fill="#9FB3BF"></rect>' for k in range(3))
            + f'<path d="M808,{WL - 62} V{WL - 92} M650,{WL - 14} L662,{WL - 62} L690,{WL - 62} L700,{WL - 14}" stroke="{N}" stroke-width="3" fill="none"></path>'
            f'<rect x="720" y="{WL - 28}" width="26" height="14" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect>'
            # fish hold, cut away
            f'<rect x="700" y="{WL - 8}" width="72" height="22" fill="#DCE6EA" stroke="{N}" stroke-width="1.2"></rect>'
            '<g class="tw-hold">' + ''.join(f'<path d="M{704 + (k % 6) * 11},{WL + 10 - (k // 6) * 7} l7,-3 l0,6 Z" fill="#8E9CA5"></path>' for k in range(12)) + '</g>'
            '</g>')


def gear():
    o = ['<g class="tw-gear">',
         # net: headline with floats, groundrope on the bottom, tapering to the cod-end
         f'<path d="M286,300 L120,330 L60,346 L60,372 L120,388 L292,{BED - 2} Z" fill="#E8E2D2" fill-opacity=".55" stroke="{N}" stroke-width="1.6"></path>',
         ''.join(f'<path d="M{x},{300 + (286 - x) * 0.18:.0f} L{x + 6},{BED - 2 - (292 - x) * 0.07:.0f}" stroke="#8E7A50" stroke-width=".8"></path>' for x in range(130, 286, 20)),
         f'<path d="M286,300 L120,330 M292,{BED - 2} L120,388" stroke="{N}" stroke-width="2.4"></path>',
         ''.join(f'<circle cx="{286 - k * 34}" cy="{300 + k * 6}" r="5" fill="{YELLOW}" stroke="{N}" stroke-width="1"></circle>' for k in range(5)),
         f'<g class="tw-catch"><ellipse cx="84" cy="359" rx="30" ry="15" fill="#8E9CA5"></ellipse>'
         + ''.join(f'<path d="M{66 + k * 9},{356 + (k % 2) * 6} l7,-3 l0,6 Z" fill="#5B7380"></path>' for k in range(5)) + '</g>',
         f'<path d="M60,346 Q40,359 60,372" fill="none" stroke="{N}" stroke-width="1.6"></path>',
         # bridles to the doors, and the doors
         f'<path d="M286,300 L{DX},{DY} M292,{BED - 2} L{DX},{DY}" stroke="{N}" stroke-width="1.2"></path>',
         f'<g transform="rotate(-14 {DX} {DY})"><rect x="{DX - 4}" y="{DY - 14}" width="36" height="26" rx="3" fill="{RUST}" stroke="{N}" stroke-width="1.8"></rect></g>',
         '</g>']
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         f'<rect x="0" y="{WL}" width="1000" height="{BED - WL}" fill="{SEA}"></rect>',
         f'<path d="M0,{WL} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(21)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         f'<rect x="0" y="{BED}" width="1000" height="{440 - BED}" fill="{SAND}"></rect><path d="M0,{BED} H1000" stroke="#8E7A50" stroke-width="1.5"></path>',
         '<g class="tw-bed">' + ''.join(f'<ellipse cx="{x}" cy="{BED + 10 + (x * 7) % 18}" rx="{4 + x % 5}" ry="3" fill="#B9A57A"></ellipse>' for x in range(10, 2000, 37)) + '</g>',
         '<g class="tw-fish">' + ''.join(f'<path class="tw-f{k}" d="M{x},{y} q9,-6 18,0 q-9,6 -18,0 Z M{x + 18},{y} l7,-5 v10 Z" fill="#5B7380"></path>'
                                         for k, (x, y) in enumerate(((440, 340), (500, 366), (470, 384), (540, 350), (600, 376)))) + '</g>',
         f'<g class="tw-warp"><path d="M{SX},{SY} L{DX + 14},{DY - 6}" stroke="{N}" stroke-width="2" fill="none" vector-effect="non-scaling-stroke"></path></g>',
         gear(), trawler(),
         f'<g class="tw-bag"><path d="M650,{WL - 16} Q648,{WL - 40} 676,{WL - 40} Q706,{WL - 40} 704,{WL - 16} Z" fill="#8E9CA5" stroke="{N}" stroke-width="1.6"></path>'
         + ''.join(f'<path d="M{656 + k * 10},{WL - 26 - (k % 2) * 6} l7,-3 l0,6 Z" fill="#5B7380"></path>' for k in range(4)) + '</g>']
    L = [(620, 60, 'end', 1, 1, 'shoot'), (505, 250, 'start', 1, 4, 'warps'),
         (330, 60, 'middle', 2, 1, 'tow'), (DX + 30, 368, 'start', 2, 3, 'doors'),
         (620, 60, 'end', 3, 1, 'haul'), (330, 236, 'middle', 3, 6, 'codend'),
         (760, 40, 'middle', 4, 1.5, 'onboard'), (736, WL + 46, 'middle', 4, 3, 'hold')]
    o.append(labels('tw', L))
    return wrap_svg(''.join(o))


S = '.an.an-trawl'
def g(k): return f'translate({(k - 1) * VX:.1f}px,{(k - 1) * VY:.1f}px)'
def w(k): return f'scale({k})'
CSS = ''.join([
    step_css(S, 4),
    f'{S} .tw-warp{{transform-origin:{SX}px {SY}px}}',
    # shooting: the gear runs out along the warps
    f'{S}.c1 .tw-gear{{animation:tw-g1 6s .5s ease-in-out both}}@keyframes tw-g1{{from{{opacity:0;transform:{g(K1)}}}10%{{opacity:1}}to{{opacity:1;transform:none}}}}',
    f'{S}.c1 .tw-warp{{animation:tw-w1 6s .5s ease-in-out both}}@keyframes tw-w1{{from{{opacity:0;transform:{w(K1)}}}10%{{opacity:1}}to{{opacity:1;transform:none}}}}',
    # towing: the seabed and the fish go past
    f'{S}.c2 .tw-bed{{animation:tw-bed 6s linear infinite}}@keyframes tw-bed{{to{{transform:translateX(-370px)}}}}',
    f'{S} .tw-fish,{S} .tw-catch{{opacity:0}}{S}.r3 .tw-catch{{opacity:1}}',
    f'{S}.c2 .tw-fish{{animation:tw-fish 6s 1.5s ease-in both}}@keyframes tw-fish{{0%{{opacity:0;transform:none}}10%{{opacity:1}}80%{{opacity:1}}100%{{opacity:0;transform:translateX(-230px)}}}}',
    f'{S}.c2 .tw-catch{{animation:an-fade 2s 6s both}}',
    # hauling: the gear comes back up to the stern
    f'{S}.r3 .tw-gear{{transform:{g(K3)}}}{S}.c3 .tw-gear{{animation:tw-g3 6s .5s ease-in-out both}}@keyframes tw-g3{{from{{transform:none}}to{{transform:{g(K3)}}}}}',
    f'{S}.r3 .tw-warp{{transform:{w(K3)}}}{S}.c3 .tw-warp{{animation:tw-w3 6s .5s ease-in-out both}}@keyframes tw-w3{{from{{transform:none}}to{{transform:{w(K3)}}}}}',
    f'{S}.c3 .tw-boat .tw-winch{{animation:an-pulse 1s ease-in-out infinite}}',
    # on board: the net is in, the bag on deck, the catch goes below
    f'{S}.r4 .tw-gear,{S}.r4 .tw-warp{{opacity:0}}{S}.c4 .tw-gear{{transform:{g(K3)};animation:tw-gone 1s both}}{S}.c4 .tw-warp{{transform:{w(K3)};animation:tw-gone 1s both}}@keyframes tw-gone{{from{{opacity:1}}to{{opacity:0}}}}',
    f'{S} .tw-bag,{S} .tw-hold{{opacity:0}}{S}.r4 .tw-bag{{opacity:1}}{S}.c4 .tw-bag{{animation:an-fade 1s .6s both}}',
    f'{S}.r4 .tw-hold{{opacity:1}}{S}.c4 .tw-hold{{animation:an-fade 2s 3s both}}',
])

ENTRY = """{ id: 'trawl', cls: 'an-trawl', ms: 8500, words: ['stern', 'hold', 'knot'], title: t('Trawl fishing'), steps: [
      [t('Shooting the net'), t('A stern trawler lets its net slide down the ramp over the stern. Then come the two trawl doors, heavy steel boards, and the long warps that pull the whole trawl down to the seabed.')],
      [t('Towing'), t('The trawler tows the net slowly, at about 3 to 4 knots. Water pushing on the angled doors spreads them apart, and that holds the mouth of the net open. Floats lift the top of the net, the groundrope runs along the seabed, and fish are swept inside.')],
      [t('Hauling'), t('After a few hours of towing, the winches heave in the warps. The doors come up to the stern, and then the net, with the catch gathered in its narrow end, the cod-end.')],
      [t('Catch on board'), t('The cod-end is pulled up the stern ramp and emptied. The fish are sorted, cleaned and kept cold on ice or frozen in the fish hold, and the net is shot again.')]] },"""

LABELS = ("tw_shoot: t('Net shot over the stern'), tw_warps: t('Warps'), tw_tow: t('Towed along the seabed'), tw_doors: t('Doors spread the net'), "
          "tw_haul: t('Winches heave in'), tw_codend: t('Cod-end full of fish'), tw_onboard: t('Catch emptied on board'), tw_hold: t('Fish hold')")

if __name__ == '__main__':
    install('trawl', 'pilot', svg(), CSS, ENTRY, LABELS, 4)
