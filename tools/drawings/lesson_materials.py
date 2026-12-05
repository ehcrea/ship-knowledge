"""How it works: hull materials (an-mat). Steel, aluminium, composite, and steel with aluminium on top."""
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, ORANGE, labels, step_css, wrap_svg, install

SW = (50, 140, 340, 210)             # sample: x, y, w, h
WL = 300                             # waterline under the example vessel
BAR = (640, 382, 300)                # weight bar: x, y, full width
WEIGHT = {1: 1.0, 2: 0.5, 3: 0.45, 4: 0.8}
STEELC, ALU, BLUE, RED = '#5E6E78', '#C7CFD4', '#2F5E7A', '#9A3A1E'


def sample(k):
    x, y, w, h = SW
    o = [f'<clipPath id="mtclip{k}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"></rect></clipPath><g clip-path="url(#mtclip{k})">']
    if k == 1:      # steel plates with weld seams and a rust spot
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{STEELC}"></rect>')
        o += [f'<path d="M{x} {y + yy} H{x + w}" stroke="#8C9AA3" stroke-width="2"></path>' for yy in (70, 140)]
        o += [f'<path d="M{x + xx} {y} V{y + h}" stroke="#8C9AA3" stroke-width="2"></path>' for xx in (120, 240)]
        o.append('<g class="mt-rust">' + ''.join(f'<circle cx="{x + 290 + dx}" cy="{y + 170 + dy}" r="{r}" fill="#B4532A" opacity=".85"></circle>'
                                                for dx, dy, r in ((0, 0, 16), (16, 10, 10), (-14, 12, 9), (6, -14, 8), (24, -6, 6))) + '</g>')
    elif k == 2:    # aluminium: light, with a sheen
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{ALU}"></rect>')
        o += [f'<path d="M{x + xx} {y + h} L{x + xx + 120} {y}" stroke="#FFFFFF" stroke-opacity=".45" stroke-width="{sw}"></path>' for xx, sw in ((-40, 30), (60, 12), (200, 22))]
        o += [f'<path d="M{x} {y + yy} H{x + w}" stroke="#9AA6AD" stroke-width="2"></path>' for yy in (105,)]
    elif k == 3:    # composite: gel coat, glass fibre layers, foam core, glass fibre
        layers = [(10, '#FFFFFF', None), (40, '#EDE6D2', 'mtweave'), (80, '#E8C766', None), (40, '#EDE6D2', 'mtweave'), (40, '#DCD3BC', None)]
        yy = y
        for hh, c, pat in layers:
            o.append(f'<rect x="{x}" y="{yy}" width="{w}" height="{hh}" fill="{c}"></rect>')
            if pat:
                o.append(f'<rect x="{x}" y="{yy}" width="{w}" height="{hh}" fill="url(#{pat})"></rect>')
            o.append(f'<path d="M{x} {yy + hh} H{x + w}" stroke="{N}" stroke-opacity=".35" stroke-width="1"></path>')
            yy += hh
        o += [f'<circle cx="{x + cx}" cy="{y + 90 + (cx * 7) % 50}" r="3" fill="#C9A94F"></circle>' for cx in range(20, w, 26)]
    else:           # steel below, a bonded transition strip, aluminium above
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{ALU}"></rect>')
        o.append(f'<rect x="{x}" y="{y + 120}" width="{w}" height="{h - 120}" fill="{STEELC}"></rect>')
        o.append(f'<g class="mt-joint"><rect x="{x}" y="{y + 100}" width="{w}" height="20" fill="url(#mtbond)"></rect>'
                 f'<path d="M{x} {y + 100} H{x + w} M{x} {y + 120} H{x + w}" stroke="{ORANGE}" stroke-width="3"></path></g>')
    o.append('</g>')
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{N}" stroke-width="1.8"></rect>')
    return ''.join(o)


def vessel(k):
    o = [f'<rect x="420" y="{WL}" width="580" height="{440 - WL}" fill="{SEA}"></rect>',
         f'<path d="M420 {WL} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(12)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>']
    if k == 1:      # bulk carrier
        o.append(f'<path d="M470 236 H930 L952 226 L938 {WL + 22} H500 Q478 {WL + 20} 472 {WL} Z" fill="{BLUE}" stroke="{N}" stroke-width="2"></path>'
                 f'<path d="M474 {WL - 6} H944 L938 {WL + 22} H500 Q478 {WL + 20} 474 {WL - 6} Z" fill="{RED}"></path>'
                 f'<path d="M470 236 H930 L952 226 L938 {WL + 22} H500 Q478 {WL + 20} 472 {WL} Z" fill="none" stroke="{N}" stroke-width="2"></path>'
                 + ''.join(f'<rect x="{x}" y="226" width="44" height="10" fill="{STEEL}" stroke="{N}" stroke-width="1"></rect>' for x in range(580, 880, 56))
                 + f'<rect x="490" y="172" width="64" height="64" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>'
                 + ''.join(f'<rect x="{498 + c * 16}" y="{184 + r * 16}" width="10" height="7" fill="#9FB3BF"></rect>' for c in range(3) for r in range(3)))
    elif k == 2:    # fast catamaran ferry, aluminium
        o.append(f'<path d="M480 238 H880 Q930 240 956 262 L940 {WL + 10} H500 Q484 {WL + 6} 480 {WL - 10} Z" fill="#E9EEF1" stroke="{N}" stroke-width="2"></path>'
                 f'<path d="M520 238 L560 196 H860 Q890 200 900 238 Z" fill="#DDE4E8" stroke="{N}" stroke-width="1.8"></path>'
                 f'<path d="M560 210 H880" stroke="#3F6E8C" stroke-width="9"></path>'
                 f'<path d="M486 260 H950" stroke="#1F6FB2" stroke-width="5"></path>')
    elif k == 3:    # sailing yacht, glass fibre
        o.append(f'<path d="M560 {WL - 22} H910 Q900 {WL + 4} 860 {WL + 10} H610 Q575 {WL + 4} 560 {WL - 22} Z" fill="#FFFFFF" stroke="{N}" stroke-width="2"></path>'
                 f'<path d="M700 {WL + 10} L720 {WL + 38} L746 {WL + 38} L744 {WL + 10} Z" fill="#FFFFFF" stroke="{N}" stroke-width="1.6"></path>'
                 f'<path d="M740 {WL - 22} V70" stroke="{N}" stroke-width="3"></path>'
                 f'<path d="M736 78 L736 {WL - 34} L610 {WL - 34} Z" fill="#F4F1E8" stroke="{N}" stroke-width="1.6"></path>'
                 f'<path d="M746 86 L746 {WL - 34} L880 {WL - 34} Z" fill="#FBFAF5" stroke="{N}" stroke-width="1.6"></path>'
                 f'<path d="M640 {WL - 22} V{WL - 36} H700 V{WL - 22}" fill="#E9EEF1" stroke="{N}" stroke-width="1.4"></path>')
    else:           # cruise ship: steel hull, aluminium superstructure
        o.append(f'<path d="M470 230 H930 L958 216 L942 {WL + 20} H500 Q476 {WL + 18} 470 {WL} Z" fill="{STEELC}" stroke="{N}" stroke-width="2"></path>'
                 f'<path d="M472 {WL - 4} H946 L942 {WL + 20} H500 Q476 {WL + 18} 472 {WL - 4} Z" fill="{RED}"></path>'
                 f'<path d="M470 230 H930 L958 216 L942 {WL + 20} H500 Q476 {WL + 18} 470 {WL} Z" fill="none" stroke="{N}" stroke-width="2"></path>'
                 f'<g class="mt-top"><path d="M500 230 V150 L540 130 H860 L900 170 V230 Z" fill="{ALU}" stroke="{N}" stroke-width="1.8"></path>'
                 + ''.join(f'<path d="M520 {y} H{880 if y > 160 else 860}" stroke="#4E6B7E" stroke-width="5" stroke-dasharray="10 6"></path>' for y in (150, 170, 190, 210))
                 + f'</g><path d="M470 230 H930" stroke="{ORANGE}" stroke-width="4" class="mt-seam"></path>')
    return ''.join(o)


def svg():
    defs = ('<defs><pattern id="mtweave" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M0 3 H12 M0 9 H12 M3 0 V12 M9 0 V12" stroke="#B9AE8E" stroke-width="2.4"></path></pattern>'
            f'<pattern id="mtbond" width="16" height="20" patternUnits="userSpaceOnUse"><rect width="8" height="20" fill="{STEELC}"></rect><rect x="8" width="8" height="20" fill="{ALU}"></rect></pattern></defs>')
    o = [defs, f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>']
    for k in range(1, 5):
        bx, by, bw = BAR
        o.append(f'<g class="mt-s mt-s{k}">' + sample(k) + vessel(k)
                 + f'<rect x="{bx}" y="{by}" width="{bw}" height="20" rx="4" fill="#FFFFFF" stroke="{N}" stroke-width="1.2"></rect>'
                 f'<rect class="mt-bar" x="{bx}" y="{by}" width="{bw * WEIGHT[k]:.0f}" height="20" rx="4" fill="{ORANGE}"></rect></g>')
    L = []
    for k, (name, plus, minus, use) in enumerate([('steel', 'steelPlus', 'steelMinus', 'steelUse'), ('alu', 'aluPlus', 'aluMinus', 'aluUse'),
                                                    ('comp', 'compPlus', 'compMinus', 'compUse'), ('mix', 'mixPlus', 'mixJoint', 'mixUse')], 1):
        L += [(50, 60, 'start', k, 0.3, name), (50, 100, 'start', k, 1.5, plus), (50, 128, 'start', k, 3, minus),
              (700, 364, 'middle', k, 2, use), (620, 399, 'end', k, 4, 'weight')]
    o.append(labels('mt', L, {f'{n}': 'mt-h' for n in ('steel', 'alu', 'comp', 'mix')}))
    return wrap_svg(''.join(o))


S = '.an.an-mat'
CSS = ''.join([
    step_css(S, 4),
    f'{S} text.mt-h{{font-size:26px;font-weight:800}}',
    f'@media (max-width:600px){{{S} text.mt-h{{font-size:30px}}}}',
    f'{S} .mt-s{{opacity:0}}' + ''.join(f'{S}.c{k} .mt-s{k}{{animation:an-fade .8s both}}' for k in range(1, 5)),
    f'{S} .mt-bar{{transform-box:fill-box;transform-origin:0 50%}}' + ''.join(f'{S}.c{k} .mt-s{k} .mt-bar{{animation:mt-bar 1.6s 4s ease-out both}}' for k in range(1, 5)),
    f'@keyframes mt-bar{{from{{transform:scaleX(0)}}to{{transform:none}}}}',
    f'{S} .mt-rust{{transform-box:fill-box;transform-origin:50% 50%}}{S}.c1 .mt-rust{{animation:mt-rust 4s 3s ease-out both}}@keyframes mt-rust{{from{{transform:scale(.1)}}to{{transform:none}}}}',
    f'{S}.c4 .mt-joint,{S}.c4 .mt-seam{{animation:an-pulse 1s 3s ease-in-out 3}}',
])

ENTRY = """{ id: 'materials', cls: 'an-mat', ms: 9000, words: ['aluminium', 'composite', 'welding'], title: t('Hull materials'), steps: [
      [t('Steel'), t('Almost every large ship is built of steel. It is strong, cheap and easy to weld, and a shipyard can repair it almost anywhere. Its weak points are its weight and rust: sea water and air attack it, so it must be painted and protected.')],
      [t('Aluminium'), t('Aluminium weighs roughly half as much as steel for the same strength, so it is used where speed matters: fast ferries, patrol boats and racing yachts. It does not rust, but it costs more, is harder to weld and loses its strength sooner in a fire.')],
      [t('Composite'), t('Composite, or GRP, is glass or carbon fibre set in resin, often around a light foam core. It is light, never rusts and can be moulded into any shape, which suits yachts, lifeboats and rescue boats. Minehunters use it because it is not magnetic. It burns, though, and old hulls are hard to recycle.')],
      [t('Steel and aluminium together'), t('Many cruise ships, ferries and warships have a steel hull with an aluminium superstructure: less weight high up makes the ship more stable. The two metals cannot simply be welded together, and touching in sea water they corrode, so they are joined with a special bonded strip of steel and aluminium.')]] },"""

LABELS = ("mt_steel: t('Steel'), mt_steelPlus: t('Strong, cheap, easy to weld'), mt_steelMinus: t('Heavy, and it rusts'), mt_steelUse: t('Almost all large ships'), "
          "mt_alu: t('Aluminium'), mt_aluPlus: t('Half the weight of steel'), mt_aluMinus: t('Costly, weaker in a fire'), mt_aluUse: t('Fast ferries and patrol boats'), "
          "mt_comp: t('Composite (GRP)'), mt_compPlus: t('Light, no rust, any shape'), mt_compMinus: t('Burns, hard to recycle'), mt_compUse: t('Yachts, lifeboats, minehunters'), "
          "mt_mix: t('Steel and aluminium'), mt_mixPlus: t('Lighter on top: more stable'), mt_mixJoint: t('Joined by a bonded strip'), mt_mixUse: t('Cruise ships and warships'), "
          "mt_weight: t('Hull weight')")

if __name__ == '__main__':
    install('materials', 'hogsag', svg(), CSS, ENTRY, LABELS, 4)
