"""How it works: locks (an-lock). A ship goes up through a lock: in, gate closed, filling, out at the top."""
from lessonkit import N, SKY, CREAM, RUST, GREEN, STEEL, WAVE, labels, step_css, arrow, wrap_svg, install

LOW, HIGH, BED0, BED1 = 300, 220, 360, 300     # water levels; lower and upper canal bed
G0, G1 = 326, 656                              # lower and upper gate (left edge, 16 wide)
WATER, GROUND, WALL = '#C8DBE4', '#D8CCB0', '#DAD3C4'


def ship():
    o = ['<g class="lk-ship">',
         f'<path d="M0,0 L176,0 L172,8 L12,8 Q4,8 0,0 Z" fill="{RUST}" stroke="{N}" stroke-width="1.6"></path>',
         f'<path d="M0,-16 L174,-16 L184,-22 L176,0 L0,0 Z" fill="#3D5A6C" stroke="{N}" stroke-width="2"></path>',
         f'<rect x="70" y="-24" width="92" height="8" fill="{GREEN}" stroke="{N}" stroke-width="1.4"></rect>',
         f'<rect x="12" y="-46" width="42" height="30" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>',
         ''.join(f'<rect x="{17 + k * 11}" y="-40" width="7" height="6" fill="#9FB3BF"></rect>' for k in range(3)),
         f'<rect x="8" y="-52" width="50" height="6" fill="{CREAM}" stroke="{N}" stroke-width="1.5"></rect>',
         f'<rect x="22" y="-66" width="12" height="14" fill="{RUST}" stroke="{N}" stroke-width="1.5"></rect>',
         '</g>']
    return ''.join(o)


def gate(x, top, bot, cls):
    return (f'<g class="{cls}"><rect x="{x}" y="{top}" width="16" height="{bot - top}" fill="#6E5A3C" stroke="{N}" stroke-width="2"></rect>'
            f'<path d="M{x},{top + 20} H{x + 16} M{x},{top + 60} H{x + 16} M{x},{top + 100} H{x + 16} M{x},{top} L{x + 16},{bot}" stroke="#A08860" stroke-width="1.4"></path></g>')


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         # banks behind the water
         f'<rect x="0" y="272" width="{G0}" height="{LOW - 272}" fill="#CFDCC8"></rect><rect x="{G1 + 16}" y="192" width="{1000 - G1 - 16}" height="{HIGH - 192}" fill="#CFDCC8"></rect>',
         f'<rect x="{G0 + 16}" y="196" width="{G1 - G0 - 16}" height="{BED0 - 196}" fill="{WALL}"></rect>',
         ''.join(f'<path d="M{G0 + 16},{y} H{G1}" stroke="#C4BCAB" stroke-width="1"></path>' for y in range(216, BED0, 24)),
         # water: lower canal, chamber (rises), upper canal
         f'<rect x="0" y="{LOW}" width="{G0}" height="{BED0 - LOW}" fill="{WATER}"></rect>',
         f'<path d="M0,{LOW} ' + ' '.join('q12,-4 24,0 t24,0' for _ in range(7)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         f'<rect class="lk-water" x="{G0 + 16}" y="{HIGH}" width="{G1 - G0 - 16}" height="{BED0 - HIGH}" fill="{WATER}"></rect>',
         f'<rect x="{G1 + 16}" y="{HIGH}" width="{1000 - G1 - 16}" height="{BED1 - HIGH}" fill="{WATER}"></rect>',
         f'<path d="M{G1 + 16},{HIGH} ' + ' '.join('q12,-4 24,0 t24,0' for _ in range(7)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         # ground, with the filling tunnel from the upper canal into the chamber floor
         f'<path d="M0,{BED0} H{G1 + 16} V{BED1} H1000 V440 H0 Z" fill="{GROUND}" stroke="#8E7A50" stroke-width="1.5"></path>',
         f'<path d="M730,{BED1} V392 H500 V{BED0}" fill="none" stroke="#B4A684" stroke-width="18" stroke-linejoin="round"></path>',
         f'<path class="lk-flow flow" d="M730,{BED1} V392 H500 V{BED0}" fill="none" stroke="#4A86A8" stroke-width="5" stroke-linejoin="round"></path>',
         f'<g class="lk-valve"><rect x="720" y="326" width="20" height="14" fill="{STEEL}" stroke="{N}" stroke-width="1.4"></rect></g>',
         ship(),
         gate(G0, 196, BED0 + 2, 'lk-g0'), gate(G1, 196, BED1 + 2, 'lk-g1'),
         f'<path d="M{G0 - 6},196 H{G0 + 22} M{G1 - 6},196 H{G1 + 22}" stroke="{N}" stroke-width="3"></path>',
         arrow(640, 290, 640, 220, 'o3', N, 2.6, 10).replace('class="o3"', 'class="o3" style="--d: 1.5s"')]
    L = [(G0 + 8, 182, 'middle', 1, 3, 'lowerGate'), (G1 + 8, 182, 'middle', 1, 3, 'upperGate'), (499, 140, 'middle', 1, 3.5, 'chamber'),
         (16, 342, 'start', 1, 3.5, 'lowLevel'), (988, 268, 'end', 1, 3.5, 'highLevel'),
         (G0 + 8, 182, 'middle', 2, 1.5, 'closed'),
         (750, 360, 'start', 3, 0.5, 'flowsIn'), (499, 140, 'middle', 3, 2, 'rises'),
         (G1 + 8, 182, 'middle', 4, 0.3, 'opens')]
    o.append(labels('lk', L))
    return wrap_svg(''.join(o))


S = '.an.an-lock'
CSS = ''.join([
    step_css(S, 4),
    # ship in, up, out
    f'{S} .lk-ship{{transform:translate(400px,{LOW}px)}}',
    f'{S}.c1 .lk-ship{{animation:lk-in 5s ease-out both}}@keyframes lk-in{{from{{transform:translate(-220px,{LOW}px)}}to{{transform:translate(400px,{LOW}px)}}}}',
    f'{S}.r3 .lk-ship{{transform:translate(400px,{HIGH}px)}}{S}.c3 .lk-ship{{animation:lk-up 6s 1s ease-in-out both}}@keyframes lk-up{{from{{transform:translate(400px,{LOW}px)}}to{{transform:translate(400px,{HIGH}px)}}}}',
    f'{S}.r4 .lk-ship{{transform:translate(790px,{HIGH}px)}}{S}.c4 .lk-ship{{animation:lk-out 4.5s 1.5s ease-in-out both}}@keyframes lk-out{{from{{transform:translate(400px,{HIGH}px)}}to{{transform:translate(790px,{HIGH}px)}}}}',
    # chamber water
    f'{S} .lk-water{{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY({(BED0 - LOW) / (BED0 - HIGH):.4f})}}',
    f'{S}.r3 .lk-water{{transform:none}}{S}.c3 .lk-water{{animation:lk-fill 6s 1s ease-in-out both}}@keyframes lk-fill{{from{{transform:scaleY({(BED0 - LOW) / (BED0 - HIGH):.4f})}}to{{transform:none}}}}',
    # gates: faint while open
    f'{S} .lk-g0{{opacity:.2}}{S}.r2 .lk-g0{{opacity:1}}{S}.c2 .lk-g0{{animation:lk-shut 1.4s ease-in-out both}}@keyframes lk-shut{{from{{opacity:.2}}to{{opacity:1}}}}',
    f'{S}.r4 .lk-g1{{opacity:.2}}{S}.c4 .lk-g1{{animation:lk-open 1.4s ease-in-out both}}@keyframes lk-open{{from{{opacity:1}}to{{opacity:.2}}}}',
    # filling tunnel
    f'{S} .lk-flow{{opacity:0}}{S}.c3 .lk-flow{{animation:an-flow .6s linear infinite,lk-on 7s linear both}}@keyframes lk-on{{0%{{opacity:0}}8%,85%{{opacity:1}}100%{{opacity:0}}}}',
    f'{S}.c3 .lk-valve{{animation:an-pulse 1s ease-in-out 3}}',
])

ENTRY = """{ id: 'locks', cls: 'an-lock', ms: 8000, words: ['waterline', 'draught', 'mooring'], title: t('Locks'), steps: [
      [t('Into the lock'), t('A canal or river can climb in steps, from one water level to the next. A ship going up sails into the lock chamber through the open lower gate, and makes fast to the wall.')],
      [t('Gate closed'), t('The lower gate closes behind the ship. Now the chamber is shut off from both canals. The gates are built to hold back the whole difference in water level.')],
      [t('Filling the chamber'), t('Valves open, and water from the higher canal runs into the chamber through tunnels in the floor or walls. No pumps are needed: the water flows downhill by itself. The ship floats up with it, while the crew tend the mooring lines.')],
      [t('Out at the top'), t('When the water in the chamber is level with the higher canal, the upper gate opens and the ship sails on. Going down works the other way round: the chamber is emptied into the lower canal.')]] },"""

LABELS = ("lk_lowerGate: t('Lower gate'), lk_upperGate: t('Upper gate'), lk_chamber: t('Lock chamber'), lk_lowLevel: t('Lower level'), lk_highLevel: t('Higher level'), "
          "lk_closed: t('Gate closed'), lk_flowsIn: t('Water flows in'), lk_rises: t('The ship rises'), lk_opens: t('Upper gate opens')")

if __name__ == '__main__':
    install('locks', 'jackup', svg(), CSS, ENTRY, LABELS, 4)
