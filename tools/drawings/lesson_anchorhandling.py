"""How it works: anchor handling (an-ahts). An AHTS takes a rig's anchor, runs it out, lays it on the seabed; the rig tensions it."""
from lessonkit import N, CREAM, RUST, STEEL, GREY, YELLOW, sky_sea, labels, step_css, wrap_svg, install

WL, BED = 200, 400
FX, FY = 222, 230                 # fairlead on the rig's column
X1, X2, X4 = 262, 640, 330        # stern of the AHTS: at the rig, at the drop point, back again
AX, AY = X2 + 4, 384              # anchor on the seabed


def anchor_shape(x, y, cls=''):
    c = f' class="{cls}"' if cls else ''
    return (f'<g{c}><path d="M{x},{y} V{y + 22} M{x - 12},{y + 14} Q{x},{y + 28} {x + 12},{y + 14}" fill="none" stroke="{N}" stroke-width="3.2" stroke-linecap="round"></path>'
            f'<path d="M{x - 7},{y + 5} H{x + 7}" stroke="{N}" stroke-width="3" stroke-linecap="round"></path><circle cx="{x}" cy="{y - 2}" r="3" fill="none" stroke="{N}" stroke-width="2"></circle></g>')


def rig():
    o = [f'<rect x="40" y="250" width="210" height="26" rx="10" fill="{GREY}" stroke="{N}" stroke-width="2"></rect>',
         f'<rect x="70" y="128" width="30" height="124" fill="#C9D3D8" stroke="{N}" stroke-width="2"></rect>',
         f'<rect x="190" y="128" width="30" height="124" fill="#C9D3D8" stroke="{N}" stroke-width="2"></rect>',
         f'<rect x="36" y="98" width="218" height="32" fill="{CREAM}" stroke="{N}" stroke-width="2.2"></rect>',
         ''.join(f'<rect x="{46 + k * 18}" y="106" width="10" height="7" fill="#9FB3BF"></rect>' for k in range(4)),
         f'<polygon points="128,98 162,98 150,34 140,34" fill="none" stroke="{N}" stroke-width="2"></polygon>',
         f'<path d="M131,82 L159,66 M134,66 L156,50 M133,82 L157,82 M135,66 L155,66 M137,50 L153,50" stroke="{N}" stroke-width="1"></path>',
         f'<rect x="138" y="28" width="14" height="6" fill="{RUST}" stroke="{N}" stroke-width="1.2"></rect>',
         # crane, boom out over the AHTS deck
         f'<rect x="228" y="80" width="14" height="18" fill="{STEEL}" stroke="{N}" stroke-width="1.4"></rect>',
         f'<path d="M236,84 L304,40" stroke="{N}" stroke-width="7" stroke-linecap="round"></path><path d="M236,84 L304,40" stroke="{YELLOW}" stroke-width="4" stroke-linecap="round"></path>',
         f'<path class="ah-hook" d="M304,40 V150" stroke="{N}" stroke-width="1.2"></path>',
         # rig winch at the fairlead
         f'<rect class="ah-rwinch" x="204" y="214" width="18" height="18" fill="{STEEL}" stroke="{N}" stroke-width="1.4"></rect>']
    return ''.join(o)


def ahts():
    o = ['<g class="ah-ship">',
         f'<path d="M0,0 L204,0 L200,10 L8,10 Q0,10 0,0 Z" fill="{RUST}" stroke="{N}" stroke-width="1.6"></path>',
         f'<path d="M0,-8 L118,-8 L124,-26 L196,-26 L216,-30 L204,0 L0,0 Z" fill="#E8EEF1" stroke="{N}" stroke-width="2"></path>',
         f'<path d="M2,-8 H118" stroke="{RUST}" stroke-width="3"></path>',
         f'<rect x="132" y="-62" width="56" height="36" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>',
         ''.join(f'<rect x="{137 + k * 12}" y="-56" width="8" height="7" fill="#9FB3BF"></rect>' for k in range(4)),
         f'<path d="M160,-62 V-88 M150,-80 H170" stroke="{N}" stroke-width="2"></path>',
         f'<rect class="ah-winch" x="98" y="-26" width="22" height="18" fill="{STEEL}" stroke="{N}" stroke-width="1.4"></rect>',
         f'<circle cx="4" cy="-8" r="6" fill="{YELLOW}" stroke="{N}" stroke-width="1.6"></circle>',
         anchor_shape(42, -32, 'ah-danchor'),
         '</g>']
    return ''.join(o)


def svg():
    o = [sky_sea(WL, BED), rig(),
         # mooring line: rig to the stern roller (stretches as the AHTS moves away)
         f'<g class="ah-line"><path d="M{FX},{FY} L{X1 + 4},{WL - 8}" stroke="{N}" stroke-width="3" stroke-dasharray="5 3" fill="none" vector-effect="non-scaling-stroke"></path></g>',
         # chain sinking to the anchor, then pulled tight
         f'<path class="ah-sag" pathLength="100" d="M{FX},{FY} Q420,392 {AX},{AY - 2}" stroke="{N}" stroke-width="3" fill="none"></path>',
         f'<path class="ah-taut" d="M{FX},{FY} Q440,384 {AX - 30},{BED - 3} L{AX - 2},{AY}" stroke="{N}" stroke-width="3" fill="none"></path>',
         # work wire and anchor going down
         f'<path class="ah-wire" pathLength="100" d="M{X2 + 4},{WL - 6} V{AY - 4}" stroke="{N}" stroke-width="1.6" fill="none"></path>',
         anchor_shape(AX, WL - 4, 'ah-anc'),
         ahts()]
    L = [(145, 320, 'middle', 1, 3, 'rig'), (312, 52, 'start', 1, 3.5, 'crane'), (490, 150, 'start', 1, 4, 'ahts'),
         (430, 252, 'middle', 2, 3, 'chainOut'), (X2 + 100, 128, 'end', 2, 4.5, 'winch'),
         (AX + 14, 330, 'start', 3, 2, 'lowered'),
         (430, 292, 'middle', 4, 3, 'tight'), (556, 150, 'start', 4, 2, 'back')]
    o.append(labels('ah', L))
    return wrap_svg(''.join(o))


S = '.an.an-ahts'
k = (X2 + 4 - FX) / (X1 + 4 - FX)
CSS = ''.join([
    step_css(S, 4),
    # the AHTS: backs in, steams out, stays, comes back
    f'{S} .ah-ship{{transform:translate({X1}px,{WL}px)}}',
    f'{S}.c1 .ah-ship{{animation:ah-in 3.5s ease-out both}}@keyframes ah-in{{from{{transform:translate({X1 + 300}px,{WL}px)}}to{{transform:translate({X1}px,{WL}px)}}}}',
    f'{S}.r2 .ah-ship{{transform:translate({X2}px,{WL}px)}}{S}.c2 .ah-ship{{animation:ah-out 6s .5s ease-in-out both}}@keyframes ah-out{{from{{transform:translate({X1}px,{WL}px)}}to{{transform:translate({X2}px,{WL}px)}}}}',
    f'{S}.r4 .ah-ship{{transform:translate({X4}px,{WL}px)}}{S}.c4 .ah-ship{{animation:ah-back 5s 1.5s ease-in-out both}}@keyframes ah-back{{from{{transform:translate({X2}px,{WL}px)}}to{{transform:translate({X4}px,{WL}px)}}}}',
    # anchor on deck: lowered by the crane in step 1, off the deck from step 3
    f'{S} .ah-hook{{opacity:0}}{S}.c1 .ah-hook{{animation:ah-hook 4s 2.5s both}}@keyframes ah-hook{{0%,100%{{opacity:0}}15%,80%{{opacity:1}}}}',
    f'{S} .ah-danchor{{opacity:0}}{S}.r1 .ah-danchor{{opacity:1}}{S}.c1 .ah-danchor{{animation:an-fade .8s 4.5s both}}{S}.r3 .ah-danchor{{opacity:0}}',
    # mooring line rig to stern: steps 1-2, stretching with the ship
    f'{S} .ah-line{{transform-origin:{FX}px {FY}px;opacity:0}}{S}.r1 .ah-line{{opacity:1}}{S}.c1 .ah-line{{animation:an-fade .8s 5s both}}',
    f'{S}.r2 .ah-line{{transform:scaleX({k:.4f})}}{S}.c2 .ah-line{{animation:ah-stretch 6s .5s ease-in-out both}}@keyframes ah-stretch{{from{{transform:none}}to{{transform:scaleX({k:.4f})}}}}',
    f'{S}.r3 .ah-line{{opacity:0}}{S}.c3 .ah-line{{transform:scaleX({k:.4f});animation:ah-gone 1.2s 1s both}}@keyframes ah-gone{{from{{opacity:1}}to{{opacity:0}}}}',
    # step 3: wire and anchor go down together, the chain sinks
    f'{S} .ah-anc,{S} .ah-wire,{S} .ah-sag,{S} .ah-taut{{opacity:0}}',
    f'{S}.r3 .ah-anc{{opacity:1;transform:translateY({AY - WL + 4}px)}}{S}.c3 .ah-anc{{animation:ah-drop 5s 1s ease-in-out both}}@keyframes ah-drop{{from{{transform:none}}to{{transform:translateY({AY - WL + 4}px)}}}}',
    f'{S} .ah-wire{{stroke-dasharray:100}}{S}.c3 .ah-wire{{opacity:1;animation:an-draw 5s 1s ease-in-out both}}',
    f'{S} .ah-sag{{stroke-dasharray:100}}{S}.r3 .ah-sag{{opacity:1}}{S}.c3 .ah-sag{{animation:an-draw 5s 1s ease-in-out both}}',
    # step 4: the rig heaves the chain tight
    f'{S}.r4 .ah-sag{{opacity:0}}{S}.c4 .ah-sag{{animation:ah-gone 2s 2s both}}',
    f'{S}.r4 .ah-taut{{opacity:1}}{S}.c4 .ah-taut{{animation:an-fade 2s 2s both}}',
    f'{S}.c4 .ah-rwinch{{animation:an-pulse 1s ease-in-out 4}}{S}.c2 .ah-winch{{animation:an-pulse 1s ease-in-out 6}}',
])

ENTRY = """{ id: 'anchorhandling', cls: 'an-ahts', ms: 8500, words: ['anchor', 'mooring', 'stern'], title: t('Anchor handling'), steps: [
      [t('At the rig'), t('Many floating drilling rigs are held in place by eight or more anchors, spread out all around them. An anchor handling tug (AHTS) backs up to the rig, and the rig\\'s crane passes the anchor down to her open aft deck.')],
      [t('Running out'), t('With the anchor on her stern, the AHTS steams away from the rig, and the rig\\'s winch pays out the mooring chain behind her. Her powerful engines and winches take the strain.')],
      [t('Anchor down'), t('At the right spot, often more than a kilometre from the rig, the anchor goes over the stern roller and is lowered on a wire until it lies on the seabed.')],
      [t('Pulled tight'), t('The rig\\'s winch heaves in the chain until the anchor digs into the seabed and the line is tight. The AHTS takes her wire back on board and returns for the next anchor.')]] },"""

LABELS = ("ah_rig: t('Drilling rig'), ah_crane: t('Rig crane'), ah_ahts: t('Anchor handling tug'), ah_chainOut: t('Chain paid out from the rig'), "
          "ah_winch: t('Winch'), ah_lowered: t('Anchor lowered'), ah_tight: t('Chain pulled tight'), ah_back: t('Back for the next anchor')")

if __name__ == '__main__':
    install('anchorhandling', 'locks', svg(), CSS, ENTRY, LABELS, 4)
