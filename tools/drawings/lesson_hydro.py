"""How it works: the hull under water, or hydrostatics (an-hydro). Slices, tonnes per centimetre, trim about F, BM = I / volume, the curves.

The hull is the one of the hydrostatics lab (hyY in study_hydro.py): the same formula is repeated here, so the drawings and the lab agree.
"""
import math
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, ORANGE, labels, step_css, arrow, wrap_svg, install

L, BR, D = 180, 32, 18
BLUE, RED, PUSH = '#2F5E7A', '#9A3A1E', '#1F6FB2'


def half(s, z):
    """Half-breadth [m] at s = 0 (aft) .. 1 (fore), z [m] above the keel."""
    k = math.sin(math.pi / 2 * min(z / 15, 1))
    bilge = 1 if z >= 2 else (14 + math.sqrt(4 - (2 - z) ** 2)) / 16
    e, r, f = 0.25 - 0.05 * k, 0.42 - 0.17 * k, 1
    if s > 1 - e:
        f = 1 - ((s - 1 + e) / e) ** (1.9 + 0.7 * k)
    elif s < r:
        t = max(0, min(1, (z - 5) / 12))
        tr = 0.85 * t * t * (3 - 2 * t)
        f = 1 - (1 - tr) * ((r - s) / r) ** (1.9 + 0.7 * k)
    return BR / 2 * bilge * max(0, f)


def simp(y, h):
    return sum(v * (1 if i in (0, len(y) - 1) else 4 if i % 2 else 2) for i, v in enumerate(y)) * h / 3


def hydro(T, n=60, m=40):
    A, Mz, Y = [], [], []
    for i in range(n + 1):
        ys = [half(i / n, T * j / m) for j in range(m + 1)]
        A.append(2 * simp(ys, T / m))
        Mz.append(2 * simp([y * T * j / m for j, y in enumerate(ys)], T / m))
        Y.append(ys[-1])
    dx = L / n
    X = [i * dx - L / 2 for i in range(n + 1)]
    V, Aw = simp(A, dx), 2 * simp(Y, dx)
    LCF = 2 * simp([a * b for a, b in zip(Y, X)], dx) / Aw
    IL = 2 * simp([a * b * b for a, b in zip(Y, X)], dx) - Aw * LCF ** 2
    return {'D': V * 1.025, 'TPC': Aw * 1.025 / 100, 'KB': simp(Mz, dx) / V, 'BM': 2 / 3 * simp([y ** 3 for y in Y], dx) / V,
            'LCB': simp([a * b for a, b in zip(A, X)], dx) / V, 'LCF': LCF, 'MCTC': 1.025 * IL / (100 * L)}


K = 4.1                      # px a metre in the side view and the waterplane
X0 = 131                     # stern
WL, KEEL = 150, 191          # the water, and the keel at 10 m draught


def sx(s):
    return X0 + s * L * K


def poly(pts):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)


def side(extra=''):
    """The ship from the side, floating at 10 m, bow to the right."""
    dk = KEEL - D * K
    a, b = sx(0), sx(1)
    hull = f'M{a - 4:.1f} {dk:.1f} H{b + 12:.1f} L{b + 2:.1f} {WL - 8} Q{b + 12:.1f} {WL + 14} {b - 6:.1f} {KEEL} H{a + 70:.1f} Q{a + 40:.1f} {KEEL - 4} {a + 30:.1f} {WL + 14} L{a - 2:.1f} {WL - 6} Z'
    o = [f'<path d="{hull}" fill="{BLUE}"></path>',
         f'<path d="M{a - 2:.1f} {WL - 5} H{b + 3:.1f} Q{b + 12:.1f} {WL + 14} {b - 6:.1f} {KEEL} H{a + 70:.1f} Q{a + 40:.1f} {KEEL - 4} {a + 30:.1f} {WL + 14} Z" fill="{RED}"></path>',
         f'<path d="{hull}" fill="none" stroke="{N}" stroke-width="2"></path>']
    for i in range(7):
        o.append(f'<rect x="{a + 135 + i * 78:.0f}" y="{dk - 8:.1f}" width="60" height="8" fill="{STEEL}" stroke="{N}" stroke-width="1.2"></rect>')
    o.append(f'<rect x="{a + 28:.0f}" y="{dk - 44:.1f}" width="72" height="44" fill="{CREAM}" stroke="{N}" stroke-width="1.6"></rect>'
             + ''.join(f'<rect x="{a + 36 + c * 15:.0f}" y="{dk - 38 + r * 13:.1f}" width="9" height="6" fill="#9FB3BF"></rect>' for c in range(4) for r in range(3))
             + f'<rect x="{a + 34:.0f}" y="{dk - 62:.1f}" width="15" height="18" fill="{RUST}" stroke="{N}" stroke-width="1.2"></rect>')
    return ''.join(o) + extra


def front_sea():
    return f'<rect x="0" y="{WL}" width="1000" height="66" fill="{SEA}" opacity=".45"></rect>'


def sea():
    return (f'<rect x="0" y="{WL}" width="1000" height="66" fill="{SEA}"></rect><path d="M0,{WL} ' + ' '.join('q12,-4 24,0 t24,0' for _ in range(21))
            + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>')


PANEL = f'<rect x="0" y="216" width="1000" height="224" fill="{CREAM}"></rect><path d="M0 216 H1000" stroke="{N}" stroke-width="1.4"></path>'


def section(cx, base, s, T, k, fill=SEA):
    zs = [i * 0.3 for i in range(int(D / 0.3) + 1)]
    out = [(cx + half(s, z) * k, base - z * k) for z in zs]
    full = out + [(2 * cx - x, y) for x, y in reversed(out)]
    wet = [(cx + half(s, T * i / 24) * k, base - T * i / 24 * k) for i in range(25)]
    wet += [(2 * cx - x, y) for x, y in reversed(wet)]
    return (f'<polygon points="{poly(full)}" fill="#FFFFFF" stroke="{N}" stroke-width="1.8"></polygon>'
            f'<polygon points="{poly(wet)}" fill="{fill}" stroke="{PUSH}" stroke-width="1.6"></polygon>')


def scene1():
    """Slices: the wet part of the side view cut up, and four of the sections."""
    o = [sea(), side(), front_sea(), PANEL]
    for i in range(3, 20):
        x = sx(i / 20)
        top = WL
        o.append(f'<path class="hy-cut" style="--d: {0.6 + i * 0.12:.2f}s" d="M{x:.1f} {top} V{KEEL}" stroke="#FFFFFF" stroke-width="1.8"></path>')
    for j, (s, cx) in enumerate(((0.1, 170), (0.25, 390), (0.55, 610), (0.93, 830))):
        d = 3 + j * 0.5
        o.append(f'<g class="hy-pop" style="--d: {d}s"><path d="M{sx(s):.1f} {WL} V{KEEL}" stroke="{ORANGE}" stroke-width="4"></path>'
                 f'<path d="M{sx(s):.1f} {KEEL + 3} L{cx} 268" stroke="{ORANGE}" stroke-width="1.4" stroke-dasharray="4 4"></path>'
                 + section(cx, 372, s, 10, 5.4) + '</g>')
    return ''.join(o)


def waterplane(T, cy, k=K, fill=SEA):
    up = [(sx(i / 60), cy - half(i / 60, T) * k) for i in range(61)]
    return f'<polygon points="{poly(up + [(x, 2 * cy - y) for x, y in reversed(up)])}" fill="{fill}" stroke="{PUSH}" stroke-width="2"></polygon>'


def dot(x, y, c, t, dx=10, dy=-8):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{c}" stroke="#FFFFFF" stroke-width="2"></circle>'
            f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" class="hy-pt" style="fill: {c}">{t}</text>')


def scene2():
    """One more layer of water: the ship sinks a little, and the layer has the shape of the waterplane."""
    o = [sea(), '<g class="hy-sink">' + side() + f'<rect x="{sx(0):.1f}" y="{WL - 7}" width="{sx(1) - sx(0):.1f}" height="7" fill="{ORANGE}"></rect></g>', front_sea(), PANEL,
         '<g class="hy-drop">' + arrow(500, 34, 500, 92, '', N, 4, 13) + '</g>',
         '<g class="hy-pop" style="--d: 2.5s">' + waterplane(10, 338, fill='#F3C9A8') + f'<path d="M{sx(0) - 20:.0f} 338 H{sx(1) + 20:.0f}" stroke="{N}" stroke-width="1.2" stroke-dasharray="14 5 3 5"></path></g>']
    return ''.join(o)


def scene3(h):
    """Trim: the ship turns about F, the centre of the waterplane."""
    f = 0.5 + h['LCF'] / L
    o = [sea(), f'<g class="hy-trim" style="transform-origin: {sx(f):.1f}px {WL}px">' + side() + f'<g class="hy-w"><rect x="{sx(0.42):.0f}" y="87" width="34" height="22" fill="{ORANGE}" stroke="{N}" stroke-width="1.6"></rect></g></g>', front_sea(), PANEL,
         waterplane(10, 338), f'<path d="M{sx(0) - 20:.0f} 338 H{sx(1) + 20:.0f}" stroke="{N}" stroke-width="1.2" stroke-dasharray="14 5 3 5"></path>',
         f'<path d="M{sx(f):.1f} {WL} V338" stroke="{RUST}" stroke-width="1.8" stroke-dasharray="5 4"></path>', dot(sx(f), 338, RUST, 'F', 12, -10), dot(sx(f), WL, RUST, '')]
    return ''.join(o)


def scene4():
    """BM: the midship section heeled, a wedge out on one side and in on the other, B moves to B1, M above."""
    k, cx, wy, T, ph = 11, 290, 232, 10, math.radians(15)
    sn, cs = math.sin(ph), math.cos(ph)

    def E(p):          # ship axes (y to starboard, z from the waterline on the centreline) to the screen
        y, z = p[0], p[1] - T
        return cx + (y * cs + z * sn) * k, wy - (-y * sn + z * cs) * k
    zs = [i * 0.25 for i in range(73)]
    right = [(half(.5, z), z) for z in zs]
    hull = right + [(-y, z) for y, z in reversed(right)]

    def clip(level):   # part of the section below the level water
        P, o = [E(p) for p in hull], []
        for i, p in enumerate(P):
            q = P[(i + 1) % len(P)]
            a, b = p[1] - level, q[1] - level
            if a >= 0:
                o.append(p)
            if (a >= 0) != (b >= 0):
                t = a / (a - b)
                o.append((p[0] + (q[0] - p[0]) * t, level))
        return o
    wet = clip(wy)
    a = x = y = 0
    for i, p in enumerate(wet):
        q = wet[(i + 1) % len(wet)]
        c = p[0] * q[1] - q[0] * p[1]
        a, x, y = a + c, x + (p[0] + q[0]) * c, y + (p[1] + q[1]) * c
    b1 = (x / (3 * a), y / (3 * a))
    zb = sum(half(.5, z) * z for z in [i * .05 for i in range(201)]) / sum(half(.5, z) for z in [i * .05 for i in range(201)])
    b0, top, keel = E((0, zb)), E((0, 21)), E((0, -1))
    o0 = E((0, T))
    t = (b1[0] - o0[0]) / (top[0] - o0[0])
    m = (b1[0], o0[1] + (top[1] - o0[1]) * t)
    tn = math.tan(ph)
    inn = [E((0, T)), E((16, T)), E((16, T + 16 * tn))]
    out = [E((0, T)), E((-16, T)), E((-16, T - 16 * tn))]
    c = lambda P: (sum(p[0] for p in P) / 3, sum(p[1] for p in P) / 3)
    ci, co = c(inn), c(out)
    o = [f'<rect x="0" y="{wy}" width="560" height="{440 - wy}" fill="{SEA}"></rect>',
         f'<polygon points="{poly([E(p) for p in hull])}" fill="{CREAM}" stroke="{N}" stroke-width="2.4"></polygon>',
         f'<polygon points="{poly(wet)}" fill="#A9C6D4"></polygon>',
         f'<path d="M0 {wy} H560" stroke="{PUSH}" stroke-width="2"></path>',
         f'<path d="M{keel[0]:.1f} {keel[1]:.1f} L{top[0]:.1f} {top[1]:.1f}" stroke="{N}" stroke-width="1.3" stroke-dasharray="14 5 3 5"></path>',
         f'<g class="hy-pop" style="--d: 1.2s"><polygon points="{poly(out)}" fill="#F3C9A8" stroke="{ORANGE}" stroke-width="2"></polygon><polygon points="{poly(inn)}" fill="{ORANGE}" stroke="{N}" stroke-width="1.4"></polygon></g>',
         '<g class="hy-pop" style="--d: 2.6s">' + arrow(co[0], co[1] - 34, ci[0], ci[1] - 38, '', RUST, 3, 11) + '</g>',
         dot(b0[0], b0[1], PUSH, 'B', -26, 4),
         '<g class="hy-pop" style="--d: 4s">' + arrow(b0[0] + 8, b0[1], b1[0] - 9, b1[1], '', PUSH, 3, 8) + dot(b1[0], b1[1], PUSH, 'B₁', 12, 6) + '</g>',
         f'<g class="hy-pop" style="--d: 5.4s"><path d="M{b1[0]:.1f} {b1[1]:.1f} V{m[1]:.1f}" stroke="{PUSH}" stroke-width="2.4"></path>' + dot(m[0], m[1], RUST, 'M', 12, -4) + '</g>',
         f'<rect x="560" y="0" width="440" height="440" fill="{CREAM}"></rect><path d="M560 0 V440" stroke="{N}" stroke-width="1.4"></path>']
    for i, (key, eq) in enumerate((('w1', '½ · y² · φ'), ('w2', '4/3 · y'), ('w3', 'BB₁ = I · φ / ∇'), ('w4', 'BM = I / ∇'))):
        o.append(f'<text x="600" y="{94 + i * 98 + (8 if i == 3 else 0)}" class="hy-eq hy-pop{" hy-big" if i == 3 else ""}" style="--d: {1.4 + i * 1.4}s">{eq}</text>')
    return ''.join(o)


def scene5():
    """The hydrostatic curves of this hull, the draught upwards, and a line that sweeps over them."""
    x0, x1, y0, y1 = 120, 880, 392, 50
    Y = lambda T: y0 - (T - 3) / 10 * (y0 - y1)
    Ts = [3 + i * .5 for i in range(21)]
    H = [hydro(T, 40, 20) for T in Ts]
    rng = {'D': (0, 90000), 'TPC': (30, 60), 'KB': (0, 28), 'KM': (0, 28), 'MCTC': (200, 760)}
    col = {'D': N, 'TPC': ORANGE, 'KB': PUSH, 'KM': RUST, 'MCTC': '#5E7F6A'}
    name = {'D': 'Δ', 'TPC': 'TPC', 'KB': 'KB', 'KM': 'KM', 'MCTC': 'MCTC'}
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{CREAM}"></rect><rect x="{x0}" y="{y1}" width="{x1 - x0}" height="{y0 - y1}" fill="#FFFFFF" stroke="{N}" stroke-width="1.4"></rect>']
    for T in range(3, 14, 2):
        o.append(f'<path d="M{x0} {Y(T):.1f} H{x1}" stroke="#E2DCCD"></path><text x="{x0 - 12}" y="{Y(T) + 6:.1f}" text-anchor="end" class="hy-ax">{T} m</text>')
    for i, k in enumerate(rng):
        a, b = rng[k]
        v = [h['KB'] + h['BM'] if k == 'KM' else h[k] for h in H]
        p = [(x0 + (q - a) / (b - a) * (x1 - x0), Y(T)) for q, T in zip(v, Ts)]
        o.append(f'<polyline pathLength="1" class="hy-draw" style="--d: {0.5 + i * .7}s" points="{poly(p)}" fill="none" stroke="{col[k]}" stroke-width="3.4"></polyline>')
        ex, ey = p[-1]
        o.append(f'<text x="{ex:.1f}" y="{y1 - 12}" text-anchor="middle" class="hy-pt" style="fill: {col[k]}">{name[k]}</text>')
    o.append(f'<g class="hy-sweep"><path d="M{x0} {Y(9):.1f} H{x1}" stroke="{PUSH}" stroke-width="3" stroke-dasharray="9 6"></path><circle cx="{x0}" cy="{Y(9):.1f}" r="8" fill="{PUSH}"></circle></g>')
    return ''.join(o)


def svg():
    h = hydro(10)
    sc = [scene1(), scene2(), scene3(h), scene4(), scene5()]
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>']
    o += [f'<g class="hy-sc hy-s{i + 1}">{x}</g>' for i, x in enumerate(sc)]
    o.append(labels('hy', [
        (500, 40, 'middle', 1, .5, 'slice'), (500, 412, 'middle', 1, 5, 'sum'),
        (520, 58, 'start', 2, .5, 'load'), (500, 346, 'middle', 2, 3, 'layer'), (500, 252, 'middle', 2, 3, 'tpc'),
        (500, 40, 'middle', 3, .5, 'move'), (500, 252, 'middle', 3, 2, 'turn'),
        (600, 62, 'start', 4, 1.4, 'w1'), (600, 160, 'start', 4, 2.8, 'w2'), (600, 258, 'start', 4, 4.2, 'w3'), (600, 356, 'start', 4, 5.6, 'w4'),
        (500, 428, 'middle', 5, 1, 'read')]))
    return wrap_svg(''.join(o))


S = '.an.an-hydro'
CSS = ''.join([
    step_css(S, 5),
    f'{S} .hy-sc{{opacity:0}}{S}.c1 .hy-s1,{S}.c2 .hy-s2,{S}.c3 .hy-s3,{S}.c4 .hy-s4,{S}.c5 .hy-s5{{opacity:1}}',
    f'{S} text.hy-pt{{font-size:22px;font-weight:800}}{S} text.hy-ax{{font-size:16px;font-weight:600}}',
    f'{S} text.hy-eq{{font-size:27px;font-weight:800;stroke:none}}{S} text.hy-big{{font-size:34px;fill:{RUST}}}',
    '@keyframes hy-in{from{opacity:0}to{opacity:1}}@keyframes hy-line{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}',
    ''.join(f'{S}.c{i} .hy-s{i} .hy-pop{{animation:hy-in .8s var(--d,0s) both}}' for i in (1, 2, 3, 4)),
    f'{S}.c1 .hy-cut{{animation:hy-in .4s var(--d,0s) both}}',
    '@keyframes hy-sink{from{transform:translateY(-7px)}to{transform:none}}@keyframes hy-drop{from{opacity:0;transform:translateY(-26px)}to{opacity:1;transform:none}}',
    f'{S}.c2 .hy-sink{{animation:hy-sink 1.6s 1s ease-in-out both}}{S}.c2 .hy-drop{{animation:hy-drop 1s .2s both}}',
    '@keyframes hy-trim{from{transform:none}to{transform:rotate(1.6deg)}}@keyframes hy-w{from{transform:none}to{transform:translateX(300px)}}',
    f'{S} .hy-trim{{transform:rotate(1.6deg)}}{S} .hy-w{{transform:translateX(300px)}}',
    f'{S}.c3 .hy-trim{{animation:hy-trim 3s 1.4s ease-in-out both}}{S}.c3 .hy-w{{animation:hy-w 3s 1s ease-in-out both}}',
    f'{S} .hy-draw{{stroke-dasharray:1}}{S}.c5 .hy-draw{{animation:hy-line 1.4s var(--d,0s) both}}',
    '@keyframes hy-sweep{0%,100%{transform:translateY(150px)}50%{transform:translateY(-110px)}}',
    f'{S}.c5 .hy-sweep{{animation:hy-sweep 9s 4s ease-in-out infinite}}',
])

ENTRY = """{ id: 'hydro', cls: 'an-hydro', ms: 11000, words: ['draught', 'displacement', 'tpc', 'trim', 'block-coefficient'], title: t('The hull under water'), steps: [
      [t('Cut the hull into slices'), t('A ship is not a box, so no simple formula gives her underwater volume. Naval architects cut the hull into slices, measure the wet area of each one, and add them up. The result is the volume ∇. Multiplied by the density of the water, it gives the displacement Δ.')],
      [t('One centimetre deeper'), t('Load a little more and the ship sinks until she pushes aside the same weight of extra water. That water is a thin layer in the shape of the waterplane, the cut through the hull at the water surface. The load that sinks her one centimetre is called TPC, tonnes per centimetre.')],
      [t('The ship trims about F'), t('Move a weight forward and the bow goes down while the stern comes up. The ship turns about F, the centre of the waterplane, and F is rarely exactly at midships. The moment that changes the trim by one centimetre is called MCTC.')],
      [t('Why BM = I / ∇'), t('Heel the ship by a small angle φ. A wedge of hull comes out of the water on one side and an equal wedge goes in on the other. That moves the centre of buoyancy from B to B₁. The wider the waterplane, the further it moves, and the higher the metacentre M lies above B.')],
      [t('The hydrostatic curves'), t('Repeat the sums for every draught and draw the results as curves. The officer reads the draught marks, goes across at that draught and finds the displacement, TPC, KM and the other values. Try it in the lab below.')]] },"""

LABELS = ("hy_slice: t('Each slice has its own wet area'), hy_sum: t('Add up the slices: the underwater volume ∇'), hy_load: t('A little more cargo'), "
          "hy_layer: t('Waterplane area × 1 cm'), hy_tpc: t('The extra layer, seen from above'), hy_move: t('A weight moves forward'), hy_turn: t('F: the centre of the waterplane'), "
          "hy_w1: t('Size of the wedge, per metre'), hy_w2: t('Distance it moves'), hy_w3: t('Added up over the ship'), hy_w4: t('Height of M above B'), "
          "hy_read: t('Go across at the draught and read the values')")

if __name__ == '__main__':
    install('hydro', 'hogsag', svg(), CSS, ENTRY, LABELS, 5)
