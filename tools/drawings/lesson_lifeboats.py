"""How it works: lifeboats and liferafts (an-life). Alarm and muster, boarding, free fall, liferaft."""
from lessonkit import N, CREAM, RUST, STEEL, GREY, ORANGE, sky_sea, labels, step_css, wrap_svg, install

WL, DECK = 300, 220
BOAT = (299, 161)          # free-fall boat on its ramp (centre), pointing aft and down
RAFT = 690


def person(x, cls):
    return (f'<g class="{cls}"><circle cx="{x}" cy="{DECK - 19}" r="3.6" fill="{N}"></circle>'
            f'<path d="M{x - 4},{DECK - 15} h8 l1,9 h-10 Z" fill="{ORANGE}" stroke="{N}" stroke-width=".8"></path>'
            f'<path d="M{x - 2},{DECK - 6} V{DECK} M{x + 2},{DECK - 6} V{DECK}" stroke="{N}" stroke-width="1.6"></path></g>')


def boat():
    return ('<g class="lb-boat">'
            f'<path d="M-46,2 Q-50,-8 -38,-14 H34 Q46,-14 46,-2 L42,10 H-36 Q-46,8 -46,2 Z" fill="{ORANGE}" stroke="{N}" stroke-width="1.8"></path>'
            f'<path d="M-30,-14 Q-26,-26 -10,-26 H22 Q32,-26 34,-14" fill="{ORANGE}" stroke="{N}" stroke-width="1.6"></path>'
            + ''.join(f'<rect x="{-20 + k * 12}" y="-22" width="7" height="5" fill="#9FB3BF"></rect>' for k in range(4))
            + f'<path d="M-44,2 H44" stroke="{CREAM}" stroke-width="1.4"></path></g>')


def svg():
    o = [sky_sea(WL),
         # hull and deck
         f'<path d="M262,{DECK} H1000 V336 H304 Q274,336 266,304 Z" fill="#3D5A6C" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M264,{WL + 4} H1000 V336 H304 Q274,336 266,304 Z" fill="{RUST}"></path>',
         f'<path d="M262,{DECK} H1000 V336 H304 Q274,336 266,304 Z" fill="none" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M262,{DECK - 12} H1000" stroke="{N}" stroke-width="1.2"></path>' + ''.join(f'<path d="M{x},{DECK - 12} V{DECK}" stroke="{N}" stroke-width="1"></path>' for x in range(270, 1000, 22)),
         # accommodation and bridge
         f'<rect x="430" y="96" width="190" height="{DECK - 96}" fill="{CREAM}" stroke="{N}" stroke-width="2"></rect>',
         ''.join(f'<rect x="{442 + k * 22}" y="{y}" width="13" height="9" fill="#9FB3BF"></rect>' for k in range(8) for y in (110, 140, 170)),
         f'<rect x="420" y="84" width="210" height="12" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>',
         f'<rect x="452" y="194" width="14" height="26" fill="{STEEL}"></rect>',
         # free-fall ramp on a frame at the stern
         f'<path d="M352,140 L262,204 M296,180 V{DECK} M340,150 V{DECK}" stroke="{GREY}" stroke-width="6" stroke-linecap="round"></path>',
         f'<path d="M352,140 L262,204" stroke="{N}" stroke-width="1.6"></path>',
         # liferaft canister on the rail
         f'<g class="lb-can"><rect x="{RAFT - 16}" y="{DECK - 30}" width="32" height="16" rx="8" fill="#F4F6F7" stroke="{N}" stroke-width="1.6"></rect>'
         f'<path d="M{RAFT - 6},{DECK - 30} V{DECK - 14} M{RAFT + 6},{DECK - 30} V{DECK - 14}" stroke="{N}" stroke-width="1"></path></g>',
         f'<rect x="{RAFT - 18}" y="{DECK - 14}" width="36" height="6" fill="{STEEL}"></rect>',
         # the raft, inflated
         f'<g class="lb-raft"><ellipse cx="{RAFT}" cy="{WL + 4}" rx="40" ry="9" fill="#2F2F2F" stroke="{N}" stroke-width="1.4"></ellipse>'
         f'<path d="M{RAFT - 34},{WL} Q{RAFT - 32},{WL - 40} {RAFT},{WL - 42} Q{RAFT + 32},{WL - 40} {RAFT + 34},{WL} Z" fill="{ORANGE}" stroke="{N}" stroke-width="1.6"></path>'
         f'<path d="M{RAFT - 10},{WL - 4} Q{RAFT - 10},{WL - 22} {RAFT},{WL - 22} Q{RAFT + 10},{WL - 22} {RAFT + 10},{WL - 4} Z" fill="#7A3A12"></path></g>',
         f'<g class="lb-fall">' + boat() + '</g>',
         # alarm: seven short and one long
         '<g class="o1 lb-alarm" style="--d: 0s">' + ''.join(f'<rect x="{436 + k * 18}" y="50" width="10" height="10" rx="2" fill="{RUST}"></rect>' for k in range(7))
         + f'<rect x="{436 + 7 * 18}" y="50" width="48" height="10" rx="2" fill="{RUST}"></rect></g>']
    for i, x in enumerate((470, 486, 502, 518)):
        o.append(person(x, f'lb-p lb-p{i}'))
    L = [(528, 38, 'middle', 1, 0.5, 'alarm'), (16, 100, 'start', 1, 3, 'boat'), (380, 254, 'middle', 1, 5, 'muster'),
         (16, 100, 'start', 2, 1, 'board'),
         (24, 400, 'start', 3, 5, 'dropped'),
         (RAFT, 372, 'middle', 4, 4, 'raft'), (RAFT + 30, DECK - 42, 'start', 4, 0.5, 'canister')]
    o.append(labels('lb', L))
    return wrap_svg(''.join(o))


S = '.an.an-life'
bx, by = BOAT
fall = [(0, bx, by, -35), (14, 262, 188, -35), (30, 214, 286, -58), (44, 178, 338, -42), (62, 132, 306, -8), (78, 104, 296, 0), (100, 70, 296, 0)]
CSS = [step_css(S, 4),
       f'{S}.c1 .lb-alarm{{animation:an-fade .3s both,an-pulse .9s .3s ease-in-out 5}}',
       f'{S} .lb-fall{{transform:translate({bx}px,{by}px) rotate(-35deg)}}',
       f'{S}.r3 .lb-fall{{transform:translate(70px,296px)}}',
       f'{S}.c3 .lb-fall{{animation:lb-fall 6s 1s both}}@keyframes lb-fall{{'
       + ''.join(f'{p}%{{transform:translate({x}px,{y}px) rotate({a}deg);animation-timing-function:{"ease-in" if p < 30 else "ease-out"}}}' for p, x, y, a in fall) + '}',
       # people: out of the accommodation to the muster station, then into the boat
       f'{S} .lb-p{{opacity:0}}{S}.r1 .lb-p{{opacity:1}}{S}.r2 .lb-p{{opacity:0}}',
       # raft: canister falls, raft inflates
       f'{S} .lb-raft{{opacity:0;transform-box:fill-box;transform-origin:50% 100%}}{S}.r4 .lb-raft{{opacity:1}}',
       f'{S}.c4 .lb-raft{{animation:lb-inflate 1.6s 2.4s ease-out both}}@keyframes lb-inflate{{from{{opacity:1;transform:scale(.15)}}to{{opacity:1;transform:none}}}}',
       f'{S}.r4 .lb-can{{opacity:0}}{S}.c4 .lb-can{{animation:lb-drop 2.4s ease-in both}}@keyframes lb-drop{{0%{{opacity:1;transform:none}}30%{{opacity:1;transform:translateY(-6px)}}95%{{opacity:1;transform:translateY({WL - DECK + 26}px)}}100%{{opacity:0;transform:translateY({WL - DECK + 26}px)}}}}']
for i, x in enumerate((470, 486, 502, 518)):
    to = 360 + i * 14 - x
    CSS.append(f'{S}.r1 .lb-p{i}{{transform:translateX({to}px)}}{S}.c1 .lb-p{i}{{animation:lb-walk{i} 3s {1 + i * 0.4:.1f}s ease-in-out both}}'
               f'@keyframes lb-walk{i}{{from{{opacity:0;transform:translateX(-20px)}}15%{{opacity:1}}to{{opacity:1;transform:translateX({to}px)}}}}'
               f'{S}.c2 .lb-p{i}{{animation:lb-board{i} 2s {0.8 + i * 0.6:.1f}s ease-in both}}'
               f'@keyframes lb-board{i}{{from{{opacity:1;transform:translateX({to}px)}}80%{{opacity:1}}to{{opacity:0;transform:translate({344 - x}px,-44px)}}}}')
CSS = ''.join(CSS)

ENTRY = """{ id: 'lifeboats', cls: 'an-life', ms: 9000, words: ['stern', 'superstructure', 'deck'], title: t('Lifeboats and liferafts'), steps: [
      [t('General alarm'), t('Seven or more short blasts and one long blast, on the ship\\'s whistle and the alarm bells: the general alarm. Everyone puts on warm clothes and a lifejacket and goes to their muster station, where the crew are counted. Crews practise this in regular drills.')],
      [t('Into the lifeboat'), t('Many ships carry an enclosed lifeboat big enough for the whole crew. In a free-fall boat everyone sits facing aft, strapped in tight. Other ships lower their lifeboats to the water from davits.')],
      [t('Free fall'), t('Released from inside, the boat slides off its ramp and drops into the sea. It dives under, comes up again clear of the ship and motors away. It can be launched quickly, even while the ship is still moving.')],
      [t('Liferafts'), t('Inflatable liferafts are packed in canisters on deck. Thrown over the side, the raft inflates in seconds when its line is pulled. If the ship sinks first, a hydrostatic release sets the canister free a few metres under water, and the raft floats up and inflates by itself.')]] },"""

LABELS = ("lb_alarm: t('General alarm'), lb_boat: t('Free-fall lifeboat'), lb_muster: t('Muster station'), lb_board: t('Crew board the lifeboat'), "
          "lb_dropped: t('Dropped into the sea'), lb_raft: t('Liferaft inflates'), lb_canister: t('Liferaft canister')")

if __name__ == '__main__':
    install('lifeboats', 'loadline', svg(), CSS, ENTRY, LABELS, 4)
