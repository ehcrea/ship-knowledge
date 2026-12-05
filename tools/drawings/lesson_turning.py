"""How it works: turning (an-turn). Seen from above: rudder over, pivot point, advance and transfer, the turning circle."""
from lessonkit import N, SEA, WAVE, CREAM, RUST, STEEL, YELLOW, labels, step_css, wrap_svg, install

CX, CY, R = 430, 230, 130          # turning circle; the ship turns to port (anticlockwise on screen)
X0 = 140                           # where the approach starts
PIV = 22                           # pivot point, ahead of the ship's middle


def ship():
    return ('<g class="tn-ship">'
            f'<g class="tn-rud"><path d="M-62,0 H-76" stroke="{N}" stroke-width="4" stroke-linecap="round"></path></g>'
            f'<path d="M-62,-11 H28 Q58,-11 64,0 Q58,11 28,11 H-62 Q-65,0 -62,-11 Z" fill="#E8EEF1" stroke="{N}" stroke-width="2.2"></path>'
            f'<rect x="-56" y="-9" width="20" height="18" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>'
            + ''.join(f'<rect x="{-28 + k * 16}" y="-7" width="12" height="14" fill="#C9D3D8" stroke="{STEEL}" stroke-width="1"></rect>' for k in range(4))
            + f'<circle class="tn-pp" cx="{PIV}" cy="0" r="5" fill="{RUST}" stroke="{N}" stroke-width="1.4"></circle></g>')


def dim(x1, y1, x2, y2, cls):
    t = 7
    if y1 == y2:
        ticks = f'M{x1},{y1 - t} V{y1 + t} M{x2},{y2 - t} V{y2 + t}'
    else:
        ticks = f'M{x1 - t},{y1} H{x1 + t} M{x2 - t},{y2} H{x2 + t}'
    return f'<path class="{cls}" d="M{x1},{y1} L{x2},{y2} {ticks}" stroke="{N}" stroke-width="1.8" fill="none"></path>'


def svg():
    circ = f'M{CX},{CY + R} A{R},{R} 0 0 0 {CX + R},{CY} A{R},{R} 0 0 0 {CX},{CY - R} A{R},{R} 0 0 0 {CX - R},{CY} A{R},{R} 0 0 0 {CX},{CY + R}'
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SEA}"></rect>',
         ''.join(f'<path d="M{x},{y} q8,-4 16,0 t16,0" stroke="{WAVE}" stroke-width="1.4" fill="none"></path>'
                 for x, y in ((80, 60), (240, 150), (720, 90), (850, 260), (680, 380), (120, 250), (900, 400), (760, 200))),
         f'<path class="tn-app" pathLength="100" d="M{X0},{CY + R} H{CX}" stroke="#7FA3B6" stroke-width="3" stroke-dasharray="6 6" fill="none"></path>',
         f'<path class="tn-trace" pathLength="100" d="{circ}" stroke="#7FA3B6" stroke-width="3" fill="none"></path>',
         dim(CX, CY + R + 32, CX + R, CY + R + 32, 'o3'), dim(CX + R + 40, CY + R, CX + R + 40, CY, 'o3'), dim(CX - R - 40, CY + R, CX - R - 40, CY - R, 'o3'),
         f'<g class="tn-orbit"><g class="tn-pos">' + ship() + '</g></g>']
    L = [(CX, CY + R + 46, 'middle', 1, 3.5, 'rudder'),
         (CX, CY + R + 46, 'middle', 2, 1, 'sternOut'), (CX + R + 22, CY - PIV + 6, 'start', 2, 5, 'pivot'),
         ((CX + CX + R) // 2, CY + R + 66, 'middle', 3, 5, 'advance'), (CX + R + 54, CY + R // 2 + 6, 'start', 3, 5, 'transfer'),
         (CX - R - 54, CY + 6, 'end', 3, 5.5, 'tactical'),
         (CX, CY + 6, 'middle', 4, 4, 'circle'), (990, 52, 'end', 4, 2, 'slows')]
    o.append(labels('tn', L, {'tactical': 'tn-fit'}))
    return wrap_svg(''.join(o))


S = '.an.an-turn'
CSS = ''.join([
    step_css(S, 4),
    f'@media (max-width:600px){{{S} text.tn-fit{{font-size:18px}}}}',
    f'{S} .tn-orbit{{transform-origin:{CX}px {CY}px}}{S} .tn-pos{{transform:translate({CX}px,{CY + R}px)}}',
    # step 1: approach, rudder over
    f'{S}.c1 .tn-pos{{animation:tn-app 4.5s linear both}}@keyframes tn-app{{from{{transform:translate({X0}px,{CY + R}px)}}to{{transform:translate({CX}px,{CY + R}px)}}}}',
    f'{S} .tn-app{{stroke-dasharray:6 6}}',
    f'{S} .tn-rud{{transform-origin:-62px 0}}{S}.r1 .tn-rud{{transform:rotate(35deg)}}{S}.c1 .tn-rud{{animation:tn-rud 1.2s 4s ease-in-out both}}@keyframes tn-rud{{from{{transform:none}}to{{transform:rotate(35deg)}}}}',
    # the turn: a quarter in step 2, a half by step 3, the full circle in step 4
    f'{S} .tn-trace{{stroke-dasharray:100;stroke-dashoffset:100}}',
    f'{S}.r2 .tn-orbit{{transform:rotate(-90deg)}}{S}.c2 .tn-orbit{{animation:tn-o2 6s linear both}}@keyframes tn-o2{{from{{transform:none}}to{{transform:rotate(-90deg)}}}}',
    f'{S}.r2 .tn-trace{{stroke-dashoffset:75}}{S}.c2 .tn-trace{{animation:tn-t2 6s linear both}}@keyframes tn-t2{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:75}}}}',
    f'{S}.r2 .tn-ship{{transform:rotate(-10deg)}}{S}.c2 .tn-ship{{animation:tn-drift 2.5s ease-in-out both}}@keyframes tn-drift{{from{{transform:none}}to{{transform:rotate(-10deg)}}}}',
    f'{S}.r3 .tn-orbit{{transform:rotate(-180deg)}}{S}.c3 .tn-orbit{{animation:tn-o3 5s linear both}}@keyframes tn-o3{{from{{transform:rotate(-90deg)}}to{{transform:rotate(-180deg)}}}}',
    f'{S}.r3 .tn-trace{{stroke-dashoffset:50}}{S}.c3 .tn-trace{{animation:tn-t3 5s linear both}}@keyframes tn-t3{{from{{stroke-dashoffset:75}}to{{stroke-dashoffset:50}}}}',
    f'{S}.r4 .tn-orbit{{transform:rotate(-360deg)}}{S}.c4 .tn-orbit{{animation:tn-o4 8s linear both}}@keyframes tn-o4{{from{{transform:rotate(-180deg)}}to{{transform:rotate(-360deg)}}}}',
    f'{S}.r4 .tn-trace{{stroke-dashoffset:0}}{S}.c4 .tn-trace{{animation:tn-t4 8s linear both}}@keyframes tn-t4{{from{{stroke-dashoffset:50}}to{{stroke-dashoffset:0}}}}',
    # pivot point marker only in step 2
    f'{S} .tn-pp{{opacity:0}}{S}.c2 .tn-pp{{animation:an-fade .8s 2.5s both}}',
])

ENTRY = """{ id: 'turning', cls: 'an-turn', ms: 8000, words: ['rudder', 'loa', 'propeller'], title: t('Turning a ship'), steps: [
      [t('Rudder over'), t('A ship going ahead turns with her rudder. When the rudder is put hard over, the water flowing past it pushes the stern sideways, so at first the stern swings out, away from the turn.')],
      [t('The pivot point'), t('A ship does not turn about her middle. Going ahead, she turns about a point roughly a third of her length from the bow: the pivot point. The bow swings into the turn, the stern swings wide, and the ship slides a little sideways as she goes.')],
      [t('Advance and transfer'), t('By the time her heading has changed by 90°, the ship has gone a long way ahead: the advance. How far she has moved sideways by then is the transfer, and after 180° the tactical diameter. For a big ship each of these is several ship lengths.')],
      [t('The turning circle'), t('Kept turning, the ship sails a full circle and loses much of her speed. The officers know their ship\\'s turning circle from trials, and plan ahead: in narrow waters, a big ship cannot simply turn on the spot.')]] },"""

LABELS = ("tn_rudder: t('Rudder hard over'), tn_sternOut: t('The stern swings out'), tn_pivot: t('Pivot point'), tn_advance: t('Advance'), "
          "tn_transfer: t('Transfer'), tn_tactical: t('Tactical diameter'), tn_circle: t('Turning circle'), tn_slows: t('The ship slows down in the turn')")

if __name__ == '__main__':
    install('turning', 'roro', svg(), CSS, ENTRY, LABELS, 4)
