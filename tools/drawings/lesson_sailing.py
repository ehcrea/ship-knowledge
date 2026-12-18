"""How it works: how a yacht sails (an-sail). Five pictures, one for each step: the wind and the no-go zone, the sail as a
wing, sail and keel against each other, tacking and gybing, heeling and reefing. The wind comes from the top, or from the left."""
import math
from lessonkit import N, SEA, SKY, WAVE, CREAM, RUST, STEEL, GREEN, labels, step_css, wrap_svg, install, arrow

BLUE, SAIL = '#2F7FB0', '#FFFFFF'
r = lambda a: a * math.pi / 180


def yacht(boom, lee=1, k=1.0, cls=''):
    """A yacht from above, bow up, 60 long. boom: degrees from the centre line; lee: 1 sail out to the right, -1 to the left."""
    def sail(x0, y0, length, a, w):
        dx, dy = math.sin(r(a)) * lee, math.cos(r(a))
        nx, ny = math.cos(r(a)) * lee, -math.sin(r(a))
        x1, y1, b = x0 + dx * length, y0 + dy * length, length * .34
        return (f'<path d="M{x0:.1f},{y0:.1f} Q{x0 + dx * length * .4 + nx * b:.1f},{y0 + dy * length * .4 + ny * b:.1f} {x1:.1f},{y1:.1f}" '
                f'fill="none" stroke="{RUST}" stroke-width="{w}" stroke-linecap="round"></path>')
    return (f'<g transform="scale({k})"><path d="M0,-32 C9,-18 11,-4 10,10 L8,28 H-8 L-10,10 C-11,-4 -9,-18 0,-32 Z" fill="{CREAM}" stroke="{N}" stroke-width="{2 / k ** .5:.2f}"></path>'
            f'<path d="M-5,-6 H5 V10 H-5 Z" fill="#E8EEF1" stroke="{STEEL}" stroke-width="{1.2 / k ** .5:.2f}"></path>'
            f'<g class="{cls}">' + sail(0, -30, 25, min(boom * .9 + 6, 80), 3 / k ** .4) + sail(0, -8, 30, boom, 3.4 / k ** .4) + '</g></g>')


def waves(pts):
    return ''.join(f'<path d="M{x},{y} q8,-4 16,0 t16,0" stroke="{WAVE}" stroke-width="1.4" fill="none"></path>' for x, y in pts)


def wind(x, y1, y2, n=3, gap=26):
    """Blue arrows blowing down the picture."""
    return '<g class="sl-wind">' + ''.join(arrow(x + (i - (n - 1) / 2) * gap, y1, x + (i - (n - 1) / 2) * gap, y2, '', BLUE, 3, 10) for i in range(n)) + '</g>'


# ---- step 1: the clock of sailing directions
CX, CY, R = 500, 232, 138


def at(h, rad=R):
    return CX + rad * math.sin(r(h)), CY - rad * math.cos(r(h))


def step1():
    a, b = at(-42, 176), at(42, 176)
    o = [f'<path d="M{CX},{CY} L{a[0]:.1f},{a[1]:.1f} A176,176 0 0 1 {b[0]:.1f},{b[1]:.1f} Z" fill="#E7A58F" fill-opacity=".55" stroke="{RUST}" stroke-width="1.6" stroke-dasharray="6 5"></path>',
         f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#7FA3B6" stroke-width="1.6" stroke-dasharray="3 7"></circle>', wind(CX, 8, 52)]
    for h, boom, d in ((45, 12, 1.5), (90, 42, 3), (135, 66, 4.5), (180, 84, 6), (225, 66, 4.5), (270, 42, 3), (315, 12, 1.5)):
        x, y = at(h)
        o.append(f'<g class="sl-in" style="--d: {d}s"><g transform="translate({x:.1f},{y:.1f}) rotate({h})">{yacht(boom, 1 if h <= 180 else -1)}</g></g>')
    return ''.join(o)


# ---- step 2: the sail as a wing, the wind from the left
def step2():
    o = []
    for k, y in enumerate((60, 100, 140, 178)):   # over the outside of the curve, then bent down behind the sail
        o.append(f'<path class="sl-flow" d="M60,{y + 46} C220,{y + 46} 300,{y + 8} 420,{y} S640,{y + 74} 900,{y + 152}" stroke="{BLUE}" stroke-width="2.6" fill="none"></path>')
    for y in (272, 312, 352):
        o.append(f'<path class="sl-flow sl-slow" d="M60,{y - 14} C240,{y - 14} 330,{y - 18} 450,{y + 4} S680,{y + 52} 900,{y + 88 - (y - 272) * .5:.0f}" stroke="{BLUE}" stroke-width="2.6" fill="none"></path>')
    o.append(f'<path d="M330,246 Q450,170 640,300" fill="none" stroke="{RUST}" stroke-width="9" stroke-linecap="round"></path><circle cx="330" cy="246" r="9" fill="{STEEL}" stroke="{N}" stroke-width="2"></circle>')
    o.append('<g class="sl-pop">' + arrow(474, 222, 522, 84, '', N, 6, 20) + '</g>')
    return ''.join(o)


# ---- step 3: the yacht from above, close-hauled, the wind from the top
H3, BX, BY, B3 = 48, 430, 250, 20


def vec(x, y, fx, fy, color, d, w=6):
    return f'<g class="sl-in" style="--d: {d}s">' + arrow(x, y, x + fx, y + fy, '', color, w, 17) + '</g>'


def step3():
    h = r(H3)
    fwd, side = (math.sin(h), -math.cos(h)), (math.cos(h), math.sin(h))          # ahead, and to leeward
    f, dr = 165 * math.cos(r(B3)), 165 * math.sin(r(B3))
    sx, sy = BX + side[0] * 16, BY + side[1] * 16
    o = [wind(BX - 200, 30, 100), f'<g transform="translate({BX},{BY}) rotate({H3})">{yacht(B3, 1, 3.4)}</g>',
         vec(sx, sy, side[0] * f + fwd[0] * dr, side[1] * f + fwd[1] * dr, RUST, 1),
         vec(BX - side[0] * 14, BY - side[1] * 14, -side[0] * f, -side[1] * f, BLUE, 3),
         vec(BX + fwd[0] * 112, BY + fwd[1] * 112, fwd[0] * 88, fwd[1] * 88, GREEN, 5, 8)]
    return ''.join(o)


# ---- step 4: a zigzag upwind on the left, a gybe on the right
def step4():
    o = [wind(500, 18, 78),
         f'<path d="M110,410 L235,285 L110,160 L195,75" fill="none" stroke="#7FA3B6" stroke-width="3" stroke-dasharray="7 6"></path>',
         f'<path d="M610,90 L735,215 L610,340" fill="none" stroke="#7FA3B6" stroke-width="3" stroke-dasharray="7 6"></path>',
         f'<path d="M206,64 l9,-22 l9,22 Z" fill="#E2B13C" stroke="{N}" stroke-width="2"></path><ellipse cx="215" cy="65" rx="15" ry="5" fill="#E2B13C" stroke="{N}" stroke-width="2"></ellipse>',
         '<g class="sl-tack">' + yacht(12, 1, .95, 'sl-flip1') + '</g>', '<g class="sl-gybe">' + yacht(62, 1, .95, 'sl-flip2') + '</g>']
    return ''.join(o)


# ---- step 5: two yachts from behind, the wind from the left
def astern(x, cls, top, label_reef):
    sail = (f'<path d="M2,{top} Q{44 if not label_reef else 40},{top * .5:.0f} 58,-34 L2,-34 Z" fill="{SAIL}" stroke="{RUST}" stroke-width="3" stroke-linejoin="round"></path>'
            + (f'<path d="M2,-34 q28,16 56,0" fill="{CREAM}" stroke="{RUST}" stroke-width="2.4"></path>' if label_reef else ''))
    return (f'<g transform="translate({x},300)"><g class="{cls}"><path d="M-4,18 L-3,92 H3 L4,18 Z" fill="{STEEL}" stroke="{N}" stroke-width="1.6"></path><ellipse cx="0" cy="96" rx="11" ry="8" fill="{N}"></ellipse>'
            f'<path d="M-40,-16 C-38,6 -22,20 0,22 C22,20 38,6 40,-16 Z" fill="{CREAM}" stroke="{N}" stroke-width="2.6"></path><path d="M-16,-16 V-26 H16 V-16" fill="#E8EEF1" stroke="{N}" stroke-width="2"></path>'
            f'<path d="M0,-18 V-222" stroke="{N}" stroke-width="4.5" stroke-linecap="round"></path>' + sail + '</g></g>')


def step5():
    o = [f'<rect x="0" y="0" width="1000" height="300" fill="{SKY}"></rect>',
         astern(300, 'sl-heel1', -214, False), astern(680, 'sl-heel2', -138, True),
         f'<rect x="0" y="300" width="1000" height="140" fill="{SEA}" fill-opacity=".62"></rect><path d="M0,300 ' + 'q12,-5 24,0 t24,0' * 21 + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>']
    for x in (60, 470):
        o += [f'<g class="sl-windx">' + ''.join(arrow(x, y, x + 80, y, '', BLUE, 4, 12) for y in (130, 165, 200)) + '</g>']
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SEA}"></rect>',
         waves(((60, 60), (180, 330), (860, 120), (900, 350), (700, 410), (330, 40), (820, 240), (40, 200)))]
    o += [f'<g class="sl-s{k}">{f()}</g>' for k, f in enumerate((step1, step2, step3, step4, step5), 1)]
    L = [(CX + 52, 34, 'start', 1, 0, 'wind'), (CX, 128, 'middle', 1, .5, 'nogo'),
         (CX + 140, 120, 'start', 1, 1.5, 'close'), (CX + R + 42, CY + 6, 'start', 1, 3, 'beam'),
         (CX + 142, CY + 122, 'start', 1, 4.5, 'broad'), (CX, 426, 'middle', 1, 6, 'run'),
         (60, 86, 'start', 2, .5, 'wind2'), (540, 78, 'start', 2, 3, 'force'), (600, 168, 'start', 2, 1.5, 'fast'), (330, 396, 'start', 2, 1.5, 'slow'),
         (330, 284, 'middle', 2, 1, 'luff'),
         (BX - 148, 60, 'start', 3, 0, 'wind'), (BX + 178, BY + 112, 'start', 3, 1, 'sail'), (BX - 130, BY - 92, 'end', 3, 3, 'keel'), (BX + 166, BY - 136, 'start', 3, 5, 'drive'),
         (552, 54, 'start', 4, 0, 'wind'), (256, 290, 'start', 4, 2, 'tack'), (720, 404, 'middle', 4, 2.5, 'gybe'), (244, 62, 'start', 4, .5, 'goal'),
         (300, 36, 'middle', 5, 1.5, 'full'), (680, 36, 'middle', 5, 3, 'reefed'), (40, 112, 'start', 5, .5, 'push'), (300, 428, 'middle', 5, 2.5, 'bulb')]
    o.append(labels('sl', L))
    return wrap_svg(''.join(o))


S = '.an.an-sail'


def path_anim(name, pts, heads, turns):
    """Key frames for a boat along a track: at each corner she turns on the spot of the line for a moment."""
    out, n = [], len(pts) - 1
    for i in range(n + 1):
        t = turns[i]
        if i == 0 or i == n:
            out.append(f'{t}%{{transform:translate({pts[i][0]}px,{pts[i][1]}px) rotate({heads[min(i, n - 1)]}deg)}}')
        else:
            (x0, y0), (x, y), (x1, y1) = pts[i - 1], pts[i], pts[i + 1]
            d0, d1 = math.hypot(x - x0, y - y0), math.hypot(x1 - x, y1 - y)
            ax, ay, bx, by = x - (x - x0) / d0 * 12, y - (y - y0) / d0 * 12, x + (x1 - x) / d1 * 12, y + (y1 - y) / d1 * 12
            out.append(f'{t - 4}%{{transform:translate({ax:.0f}px,{ay:.0f}px) rotate({heads[i - 1]}deg)}}{t + 4}%{{transform:translate({bx:.0f}px,{by:.0f}px) rotate({heads[i]}deg)}}')
    return f'@keyframes {name}{{' + ''.join(out) + '}'


CSS = ''.join([
    step_css(S, 5),
    ','.join(f'{S} .sl-s{k}' for k in range(1, 6)) + '{opacity:0}' + ','.join(f'{S}.c{k} .sl-s{k}' for k in range(1, 6)) + '{opacity:1}',
    ''.join(f'{S}.c{k} .sl-s{k}{{animation:an-fade .7s ease-out both}}{S}.c{k} .sl-s{k} .sl-in{{animation:an-fade .9s ease-out var(--d,0s) both}}' for k in range(1, 6)),
    f'{S} .sl-wind{{animation:sl-wind 2.4s ease-in-out infinite}}@keyframes sl-wind{{0%,100%{{transform:none}}50%{{transform:translateY(7px)}}}}',
    f'{S} .sl-windx{{animation:sl-windx 2.4s ease-in-out infinite}}@keyframes sl-windx{{0%,100%{{transform:none}}50%{{transform:translateX(9px)}}}}',
    f'{S} .sl-flow{{stroke-dasharray:26 14;animation:sl-flow 1s linear infinite}}{S} .sl-slow{{animation-duration:1.7s}}@keyframes sl-flow{{to{{stroke-dashoffset:-40}}}}',
    f'{S}.c2 .sl-pop{{animation:an-fade 1s 2.6s both}}',
    # step 4: at rest both boats stand at the end of their tracks, the sails on the new side
    f'{S} .sl-tack{{transform:translate(188px,82px) rotate(45deg)}}{S} .sl-gybe{{transform:translate(610px,340px) rotate(225deg)}}{S} .sl-flip2{{transform:scaleX(-1)}}',
    f'{S}.c4 .sl-tack{{animation:sl-tack 9s .4s linear both}}', path_anim('sl-tack', [(110, 410), (235, 285), (110, 160), (188, 82)], [45, -45, 45], [0, 40, 80, 100]),
    f'{S}.c4 .sl-flip1{{animation:sl-flip1 9s .4s linear both}}@keyframes sl-flip1{{0%,38%{{transform:none}}42%,78%{{transform:scaleX(-1)}}82%,100%{{transform:none}}}}',
    f'{S}.c4 .sl-gybe{{animation:sl-gybe 7s .4s linear both}}', path_anim('sl-gybe', [(610, 90), (735, 215), (610, 340)], [135, 225], [0, 50, 100]),
    f'{S}.c4 .sl-flip2{{animation:sl-flip2 7s .4s linear both}}@keyframes sl-flip2{{0%,48%{{transform:none}}51%,100%{{transform:scaleX(-1)}}}}',
    f'{S} .sl-heel1{{transform:rotate(27deg)}}{S} .sl-heel2{{transform:rotate(13deg)}}',
    f'{S}.c5 .sl-heel1{{animation:sl-heel1 3s .6s ease-in-out both}}@keyframes sl-heel1{{from{{transform:none}}60%{{transform:rotate(30deg)}}to{{transform:rotate(27deg)}}}}',
    f'{S}.c5 .sl-heel2{{animation:sl-heel2 3s .6s ease-in-out both}}@keyframes sl-heel2{{from{{transform:none}}60%{{transform:rotate(15deg)}}to{{transform:rotate(13deg)}}}}',
])

ENTRY = """{ id: 'sailing', cls: 'an-sail', ms: 11000, words: ['close-hauled', 'sheet', 'leeway', 'tack', 'gybe', 'reef'], title: t('How a yacht sails'), steps: [
      [t('The wind and the no-go zone'), t('A sailing boat cannot sail straight into the wind. Within about 40° to 45° of it, on either side, the sails only flap: that is the no-go zone. Close-hauled, she sails as close to the wind as she can. With the wind from the side she is usually fastest. Running, she has it behind her.')],
      [t('The sail is a wing'), t('Except when running, a sail works like an aeroplane wing standing on end. It bends the wind, and the wind pushes back on the sail. To trim it, let the sheet out until the front edge, the luff, begins to flap, then pull in until it just stops.')],
      [t('Why she does not slide sideways'), t('Close to the wind, the sail pulls much more sideways than forwards. The keel is a wing too, under water: it holds against the sideways pull, and the forward part that is left drives the yacht. She still slips a few degrees sideways, away from the wind: the leeway.')],
      [t('Tacking and gybing'), t('To reach a place upwind she sails a zigzag. Each time she turns her bow through the wind, she tacks, and the sails change sides. Turning the stern through the wind is a gybe: the boom can sweep across fast and hard, so the sheet is pulled in first and everyone keeps their head down.')],
      [t('Heeling and reefing'), t('The wind pushes high up in the sails and the keel holds low in the water, so the yacht leans over: she heels. The heavy bulb under the keel pulls her upright again. In a strong wind the crew takes in a reef, which makes the sail smaller. She then sails more upright, is easier to steer and loses little speed.')]] },"""

LABELS = ("sl_wind: t('Wind'), sl_nogo: t('No-go zone'), sl_close: t('Close-hauled'), sl_beam: t('Beam reach'), sl_broad: t('Broad reach'), sl_run: t('Running'), "
          "sl_wind2: t('Wind'), sl_force: t('Force on the sail'), sl_fast: t('Faster air, lower pressure'), sl_slow: t('Slower air, higher pressure'), sl_luff: t('Luff'), "
          "sl_sail: t('Pull of the sail'), sl_keel: t('Hold of the keel'), sl_drive: t('What is left: forwards'), "
          "sl_tack: t('Tack: bow through the wind'), sl_gybe: t('Gybe: stern through the wind'), sl_goal: t('Goal'), "
          "sl_full: t('Full sail: she heels far over'), sl_reefed: t('Reefed: more upright'), sl_push: t('Push of the wind'), sl_bulb: t('The heavy bulb pulls her upright')")

if __name__ == '__main__':
    install('sailing', 'corrosion', svg(), CSS, ENTRY, LABELS, 5)
