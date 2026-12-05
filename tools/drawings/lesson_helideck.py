"""How it works: helicopter landing (an-heli). Helideck from above, approach into the wind, touchdown, passengers off."""
import math
from lessonkit import N, SKY, CREAM, RUST, STEEL, GREY, YELLOW, GREEN, sky_sea, labels, step_css, wrap_svg, install

CX, CY, RO = 500, 222, 168          # helideck seen from above
WL, DECK, PAD = 340, 150, 180       # side view: sea, helideck level, touchdown point


def octagon(r, rot=22.5):
    return ' '.join(f'{CX + r * math.cos(math.radians(rot + 45 * k)):.1f},{CY + r * math.sin(math.radians(rot + 45 * k)):.1f}' for k in range(8))


def top():
    o = ['<g class="hd-top">', f'<rect x="0" y="0" width="1000" height="440" fill="#DCE6EA"></rect>',
         f'<polygon points="{octagon(RO + 16)}" fill="none" stroke="{STEEL}" stroke-width="12" stroke-dasharray="4 4"></polygon>',
         f'<polygon points="{octagon(RO)}" fill="#4E5D57" stroke="{CREAM}" stroke-width="6"></polygon>',
         f'<circle cx="{CX}" cy="{CY}" r="88" fill="none" stroke="{YELLOW}" stroke-width="12"></circle>',
         f'<path d="M{CX - 30},{CY - 42} V{CY + 42} M{CX + 30},{CY - 42} V{CY + 42} M{CX - 30},{CY} H{CX + 30}" stroke="{CREAM}" stroke-width="14" fill="none"></path>']
    for k in range(16):
        a = math.radians(22.5 * k + 11.25)
        o.append(f'<circle class="hd-light" cx="{CX + (RO - 4) * math.cos(a):.1f}" cy="{CY + (RO - 4) * math.sin(a):.1f}" r="5" fill="#46C46A" stroke="{N}" stroke-width="1"></circle>')
    o.append('</g>')
    return ''.join(o)


def heli():
    return ('<g class="hd-heli">'
            f'<path d="M-62,-24 Q-66,-38 -46,-42 H26 L54,-34 H96 L100,-40 H106 L104,-28 H52 L34,-14 H-40 Q-60,-14 -62,-24 Z" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></path>'
            f'<path d="M-60,-28 Q-56,-38 -44,-38 L-36,-38 L-36,-24 H-58 Z" fill="#9FB3BF" stroke="{N}" stroke-width="1"></path>'
            f'<rect x="-22" y="-36" width="18" height="16" fill="#9FB3BF" stroke="{N}" stroke-width="1"></rect>'
            f'<path d="M-46,-42 H26" stroke="{RUST}" stroke-width="3"></path>'
            f'<path d="M-6,-42 V-50" stroke="{N}" stroke-width="3"></path>'
            f'<g class="hd-rotor"><path d="M-78,-51 H66" stroke="{N}" stroke-width="3" stroke-linecap="round"></path></g>'
            f'<circle class="hd-tail" cx="102" cy="-36" r="11" fill="none" stroke="{N}" stroke-width="1.2" stroke-dasharray="3 3"></circle>'
            f'<path d="M-36,-14 L-40,0 M22,-14 L26,0 M-52,0 H38" stroke="{N}" stroke-width="2.6" stroke-linecap="round" fill="none"></path></g>')


def person(x, i):
    return (f'<g class="hd-p hd-p{i}"><circle cx="{x}" cy="{DECK - 19}" r="3.6" fill="{N}"></circle>'
            f'<path d="M{x - 4},{DECK - 15} h8 l1,9 h-10 Z" fill="#D9601E" stroke="{N}" stroke-width=".8"></path>'
            f'<path d="M{x - 2},{DECK - 6} V{DECK} M{x + 2},{DECK - 6} V{DECK}" stroke="{N}" stroke-width="1.6"></path></g>')


def side():
    o = ['<g class="hd-side">', sky_sea(WL),
         # platform: legs, deck, the helideck on top with its net
         f'<path d="M110,{WL + 100} L130,250 M300,{WL + 100} L280,250 M120,330 L290,290 M120,290 L290,330" stroke="{GREY}" stroke-width="10" fill="none"></path>',
         f'<rect x="90" y="210" width="240" height="42" fill="{CREAM}" stroke="{N}" stroke-width="2"></rect>',
         ''.join(f'<rect x="{102 + k * 22}" y="222" width="13" height="9" fill="#9FB3BF"></rect>' for k in range(10)),
         f'<path d="M110,{DECK + 8} L130,210 M300,{DECK + 8} L280,210" stroke="{GREY}" stroke-width="7"></path>',
         f'<rect x="60" y="{DECK}" width="290" height="10" fill="#4E5D57" stroke="{N}" stroke-width="1.6"></rect>',
         f'<path d="M50,{DECK - 2} L60,{DECK + 4} M350,{DECK + 4} L360,{DECK - 2}" stroke="{STEEL}" stroke-width="3"></path>',
         f'<path d="M66,{DECK + 10} V210 M74,{DECK + 10} V210 M66,{DECK + 22} H74 M66,{DECK + 34} H74 M66,{DECK + 46} H74" stroke="{N}" stroke-width="1.6"></path>',
         # windsock: blowing from the left
         f'<path d="M372,{DECK + 10} V{DECK - 50}" stroke="{N}" stroke-width="2.4"></path>',
         f'<path class="hd-sock" d="M372,{DECK - 50} L418,{DECK - 44} L418,{DECK - 36} L372,{DECK - 30} Z" fill="{RUST}" stroke="{N}" stroke-width="1.4"></path>',
         f'<path d="M384,{DECK - 48} V{DECK - 32} M396,{DECK - 46} V{DECK - 34} M408,{DECK - 45} V{DECK - 35}" stroke="{CREAM}" stroke-width="2.4"></path>',
         f'<g class="hd-air">' + heli() + '</g>']
    for i, x in enumerate((176, 190, 204)):
        o.append(person(x, i))
    o.append('</g>')
    return ''.join(o)


def svg():
    o = [top(), side()]
    L = [(24, 32, 'start', 1, 0.5, 'above'), (690, 130, 'start', 1, 2, 'circle'), (690, 330, 'start', 1, 3, 'lights'), (310, 70, 'end', 1, 4, 'net'),
         (760, 190, 'middle', 2, 1, 'approach'), (392, 194, 'start', 2, 3, 'windsock'),
         (200, 290, 'middle', 3, 5, 'touchdown'),
         (200, 70, 'middle', 4, 1, 'clear')]
    o.append(labels('hd', L))
    return wrap_svg(''.join(o))


S = '.an.an-heli'
CSS = [step_css(S, 4),
       f'{S} .hd-side{{opacity:0}}{S}.r2 .hd-side{{opacity:1}}{S}.r2 .hd-top{{opacity:0}}',
       f'{S}.c2 .hd-side{{animation:an-fade 1s both}}{S}.c2 .hd-top{{animation:hd-out 1s both}}@keyframes hd-out{{from{{opacity:1}}to{{opacity:0}}}}',
       f'{S}.c1 .hd-light{{animation:an-pulse 1.4s ease-in-out infinite}}',
       # the helicopter: in from the right into the wind, down onto the deck
       f'{S} .hd-air{{transform:translate({PAD}px,{DECK}px)}}',
       f'{S}.c2 .hd-air{{animation:hd-in 6s 1s ease-out both}}@keyframes hd-in{{from{{transform:translate(1080px,40px)}}to{{transform:translate(520px,108px)}}}}',
       f'{S}.c3 .hd-air{{animation:hd-land 5s ease-in-out both}}@keyframes hd-land{{0%{{transform:translate(520px,108px)}}70%{{transform:translate({PAD}px,{DECK - 26}px)}}100%{{transform:translate({PAD}px,{DECK}px)}}}}',
       f'{S}.r2 .hd-rotor{{animation:hd-spin .18s linear infinite}}@keyframes hd-spin{{0%,100%{{transform:scaleX(1)}}50%{{transform:scaleX(.15)}}}}',
       f'{S} .hd-rotor{{transform-box:fill-box;transform-origin:52% 50%}}',
       f'{S}.c4 .hd-rotor{{animation-duration:.3s}}',
       f'{S}.c2 .hd-sock,{S}.c3 .hd-sock{{animation:hd-flap 1.2s ease-in-out infinite;transform-box:fill-box;transform-origin:0 50%}}@keyframes hd-flap{{0%,100%{{transform:none}}50%{{transform:scaleY(.8) rotate(3deg)}}}}',
       f'{S} .hd-p{{opacity:0}}']
for i, x in enumerate((176, 190, 204)):
    CSS.append(f'{S}.r4 .hd-p{i}{{opacity:1;transform:translateX({84 - x + i * 10}px)}}'
               f'{S}.c4 .hd-p{i}{{animation:hd-walk{i} 3.5s {2 + i * 0.7:.1f}s ease-in-out both}}'
               f'@keyframes hd-walk{i}{{from{{opacity:0;transform:none}}15%{{opacity:1}}to{{opacity:1;transform:translateX({84 - x + i * 10}px)}}}}')
CSS = ''.join(CSS)

ENTRY = """{ id: 'helideck', cls: 'an-heli', ms: 8500, words: ['deck', 'superstructure'], title: t('Helicopter landing'), steps: [
      [t('The helideck'), t('Offshore platforms and many ships have a helideck. Seen from above, the yellow circle shows the pilot where to set the helicopter down, and the big H helps to line it up. Green lights mark the edge at night, and a safety net runs all around.')],
      [t('Approach into the wind'), t('The helicopter comes in against the wind, because flying into the wind gives its rotor extra lift at low speed over the ground. The windsock shows the pilot which way the wind is blowing.')],
      [t('Touchdown'), t('The helicopter settles onto the circle. The rotors keep turning, and the deck crew, with firefighters standing by, wait until the pilot signals that they may come forward.')],
      [t('Passengers off'), t('Passengers leave towards the front, where the pilot can see them, and never walk towards the tail rotor. They follow the deck crew to the stairs, holding on to anything the rotor wash could blow away.')]] },"""

LABELS = ("hd_above: t('Seen from above'), hd_circle: t('Touchdown circle'), hd_lights: t('Perimeter lights'), hd_net: t('Safety net'), "
          "hd_approach: t('Approach into the wind'), hd_windsock: t('Windsock'), hd_touchdown: t('Touchdown'), hd_clear: t('Away from the tail rotor')")

if __name__ == '__main__':
    install('helideck', 'lifeboats', svg(), CSS, ENTRY, LABELS, 4)
