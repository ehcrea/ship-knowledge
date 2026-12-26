"""The finish of all ship drawings: light and shadow on houses, glass, posts, pipes, tanks and domes, a detailed engine, and stern gear that is right.

    python3 polish.py        (rerun-safe; finedetail.py undoes the light first and calls this at its end)

Two kinds of work:
- `stern()` and `engines()` change the drawing itself, once: the single propeller turns in an opening behind the hull, its shaft runs to the
  engine, and every diesel gets the drawing of `engine()`. A drawing that already has them is left alone.
- `light()` swaps plain colours for shared gradients (`fill="url(#pgv-4A5A66)"`), and `plain()` puts the colours back, so other scripts can
  first undo it, work with plain colours, and do it again. The gradients stand once in the page, between the pg markers.
"""
import json
import pathlib
import re

P = pathlib.Path(__file__).resolve().parents[2] / 'design' / 'project' / 'Main.dc.html'
N, GREY, STEEL, GOLD, RUST = '#0B2233', '#4A5A66', '#8E9CA5', '#C9A34E', '#B8441A'
F = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')

# ---- light -------------------------------------------------------------------------------------------------------------------------------
HOUSE, GLASS = {'F3F0E8', 'FFFDF8'}, '1C3A4F'
SOFT = {'4A5A66', '8E9CA5', '6F7F89', 'E2B13C', 'B8441A', 'C9A24A', 'C9A34E', 'B8432C', 'A9B5BD', 'C9D0D3', 'C6BFAF', 'D9D2C3', '7FA9C0', '2F6E92', '5A4632', '7FB3C8', '5FA8C8',
        '7FA0B3', 'E07A2E', 'E07B2A', 'C55A2A', '4A7A5C', '5E7F6A', 'A9886A', 'B7A88C', '8A6E52', '3B4650', '2A3A44', '6E8796', '4E6E84', '7D8F9A', '6E7E88', 'C2412B', 'A03A18', '2F5468', 'C9D3DA'}


def mix(c, t, k):
    a, b = [[int(v[i:i + 2], 16) for i in (0, 2, 4)] for v in (c, t)]
    return '#' + ''.join(f'{round(p + (q - p) * k):02X}' for p, q in zip(a, b))


def kind(c, w, h):
    """Which light a flat shape gets: g glass, w house wall, v lying pipe or bar, h standing post, b box; None: leave it."""
    if w < 2.4 or h < 2.4 or w >= 990:
        return None
    if c == '0B2233':                                   # the long window of a bridge
        return 'g' if 60 <= w <= 300 and 8 <= h <= 13 else None
    if c == GLASS and w <= 72 and h <= 30:
        return 'g' if h < w * 2.2 else 'h'
    if c in HOUSE:
        return 'w' if w > 26 and h > 12 else None
    if c == GLASS or c not in SOFT:
        return None
    return 'h' if h >= 2 * w and w <= 46 else 'v' if w >= 2 * h and h <= 16 else 'b' if w >= 7 and h >= 5 else None


def ref(k, c):
    return f'url(#pg{k}-{c})'


def light(g, used):
    def put(tag, c, k):
        used.add((k, c)); return tag.replace(f'fill="#{c}"', f'fill="{ref(k, c)}"', 1)

    def rect(m):
        t = m.group(0); a = dict(re.findall(r'\b([\w-]+)="([^"]*)"', t)); c = a.get('fill', '')[1:]
        if len(c) != 6 or 'opacity' in t or 'mask' in a:
            return t
        k = kind(c, float(a.get('width', 0)), float(a.get('height', 0)))
        if k == 'w' and float(a.get('rx', 0)) >= 5:      # an information panel, not a wall
            return t
        return put(t, c, k) if k else t

    def path(m):
        t, d, c = m.group(0), m.group(1), m.group(2)
        n = [float(v) for v in re.findall(r'-?[\d.]+', d)]; w, h = max(n[::2]) - min(n[::2]), max(n[1::2]) - min(n[1::2])
        k = 'h' if c == GLASS and 10 < w < 90 and h > w * .55 and h < 110 else kind(c, w, h) if c != GLASS and w < 420 else None
        return t if 'opacity' in t or not k else put(t, c, k)

    def circle(m):
        t, r, c = m.group(0), float(m.group(1)), m.group(2)
        return put(t, c, 'o') if r >= 3.4 and 'opacity' not in t and (c in SOFT or c in HOUSE or c == 'E8E2D4') else t

    def group(m):                                       # windows and the like, coloured by their group
        c = m.group(1); r = [(float(a), float(b)) for a, b in re.findall(r'width="([\d.]+)" height="([\d.]+)"', m.group(3))]
        if not r or 'opacity' in m.group(2):
            return m.group(0)
        ks = {kind(c, *q) for q in r}
        if len(ks) != 1 or None in ks:
            return m.group(0)
        k = ks.pop(); used.add((k, c)); return f'<g fill="{ref(k, c)}"' + m.group(2) + m.group(3)
    keep = []                                           # masks and clip paths need their own black and white

    def aside(m):
        keep.append(m.group(0)); return f'\0{len(keep) - 1}\0'
    g = re.sub(r'<(mask|clipPath|pattern|defs)\b.*?</\1>', aside, g, flags=re.S)
    g = re.sub(r'<g fill="#([0-9A-F]{6})"([^>]*>)((?:<rect [^>]*></rect>)+)(?=</g>)', group, g)
    g = re.sub(r'<rect [^>]*>', rect, g)
    g = re.sub(r'<path d="(M ?-?[\d.]+ -?[\d.]+(?: L ?-?[\d.]+ -?[\d.]+){2,7} Z)" fill="#([0-9A-F]{6})"[^>]*>', path, g)
    g = re.sub(r'<circle cx="[^"]*" cy="[^"]*" r="([\d.]+)" fill="#([0-9A-F]{6})"[^>]*>', circle, g)
    g = eaves(g)
    while '\0' in g:
        g = re.sub('\0(\\d+)\0', lambda m: keep[int(m.group(1))], g)
    return g


def eaves(g):
    """The shadow that a roof or a bridge wing throws on the wall below it."""
    walls = [(m.end(), *map(float, m.groups())) for m in re.finditer(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"[^>]*url\(#pgw-[^>]*></rect>', g)]
    slabs = [tuple(map(float, m)) for m in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="(?:url\(#pgv-|#)4A5A66', g)]
    for end, x, y, w, h in reversed(walls):
        if w > 40 and h > 22 and any(2 < q[3] < 10 and q[0] <= x + 4 and q[0] + q[2] >= x + w - 4 and abs(q[1] + q[3] - y) < 3 for q in slabs):
            g = g[:end] + f'<rect class="pg-e" x="{F(x)}" y="{F(y)}" width="{F(w)}" height="4" fill="#04121C" fill-opacity=".24"></rect>' + g[end:]
    return g


def plain(g):
    g = re.sub(r'<rect class="pg-e"[^>]*></rect>', '', g)
    return re.sub(r'url\(#pg\w-([0-9A-F]{6})\)', r'#\1', g)


def grads(used):
    st = lambda o, c: f'<stop offset="{o}" stop-color="{c}"></stop>'
    out = []
    for k, c in sorted(used):
        up, dn = mix(c, 'FFFFFF', .34), mix(c, '04121C', .34)
        if k == 'g':
            s, box = st(0, '#7FA8BC') + st('.34', '#3F6A82') + st('.36', '#24485F') + st(1, '#142E40'), ' x2=".35" y2="1"'
        elif k == 'w':
            s, box = st(0, '#C9C8C2') + st('.16', '#' + c) + st('.8', '#FFFEFA') + st(1, '#E6E3DA'), ' x2="1" y2=".18"'
        elif k == 'v':
            s, box = st(0, mix(c, 'FFFFFF', .14)) + st('.3', up) + st('.62', '#' + c) + st(1, dn), ' x2="0" y2="1"'
        elif k == 'h':
            s, box = st(0, dn) + st('.38', '#' + c) + st('.68', up) + st(1, mix(c, '04121C', .16)), ''
        elif k == 'o':
            s, box = st(0, mix(c, 'FFFFFF', .6)) + st('.55', '#' + c) + st(1, mix(c, '04121C', .32)), ' cx=".62" cy=".32" r=".74"'
        else:
            s, box = st(0, mix(c, 'FFFFFF', .16)) + st('.55', '#' + c) + st(1, mix(c, '04121C', .24)), ' x2="0" y2="1"'
        t = 'radialGradient' if k == 'o' else 'linearGradient'
        out.append(f'<{t} id="pg{k}-{c}"{box}>{s}</{t}>')
    return '<!--pg--><svg width="0" height="0" aria-hidden="true" style="position: absolute"><defs>' + ''.join(out) + '</defs></svg><!--end pg-->'


# ---- the engine --------------------------------------------------------------------------------------------------------------------------
def engine(x, y, w, h, left=True):
    """A diesel seen from the side: bedplate, crankcase with doors, cylinder block, covers with valves, exhaust pipe, turbocharger, gallery."""
    n = max(4, min(9, round(w / (9 if w < 90 else 11)))); a, b = x + w * .05, x + w * .95; k = (b - a) / n
    S = f'stroke="{N}" stroke-width=".9"'; at = [a + k * (i + .5) for i in range(n)]; Y = lambda t: F(y + h * t)
    many = lambda f: ' '.join(f(c) for c in at)
    o = [f'<path d="M{F(x)} {Y(1)} V{Y(.9)} L{F(x + 3)} {Y(.84)} H{F(x + w - 3)} L{F(x + w)} {Y(.9)} V{Y(1)} Z" fill="{GREY}" {S}></path>',
         f'<rect x="{F(a - 1)}" y="{Y(.55)}" width="{F(b - a + 2)}" height="{F(h * .3)}" fill="{STEEL}" {S}></rect>',
         f'<path d="{many(lambda c: f"M{F(c - k * .3)} {Y(.62)} h{F(k * .6)} v{F(h * .16)} h{F(-k * .6)} Z")}" fill="#6F7F89" stroke="{N}" stroke-opacity=".6" stroke-width=".7" stroke-linejoin="round"></path>',
         f'<rect x="{F(a + 1)}" y="{Y(.28)}" width="{F(b - a - 2)}" height="{F(h * .27)}" fill="#A9B5BD" {S}></rect>',
         f'<path d="{" ".join(f"M{F(a + k * i)} {Y(.29)} V{Y(.54)}" for i in range(1, n))}" stroke="{N}" stroke-opacity=".3" stroke-width=".8"></path>',
         f'<path d="{many(lambda c: f"M{F(c - k * .34)} {Y(.29)} V{Y(.17)} H{F(c + k * .34)} V{Y(.29)} Z")}" fill="#C6BFAF" {S}></path>',
         f'<path d="{many(lambda c: f"M{F(c)} {Y(.17)} V{Y(.09)}")}" stroke="{GREY}" stroke-width="1.8"></path>',
         f'<path d="M{F(a + 1)} {Y(.36)} H{F(b - 1)}" stroke="{RUST}" stroke-width="1"></path><path d="M{F(a + 1)} {Y(.41)} H{F(b - 1)}" stroke="#2F6E92" stroke-width="1"></path>',
         f'<path d="M{F(x + 1)} {Y(.54)} H{F(x + w - 1)} M{F(x + 1)} {Y(.46)} H{F(x + w - 1)} ' + ' '.join(f'M{F(x + 1 + (w - 2) * i / 6)} {Y(.46)} V{Y(.54)}' for i in range(7)) + f'" stroke="#E2B13C" stroke-width=".8"></path>']
    r = max(4, min(w, h) * .13); t = x + w - r - 1 if left else x + r + 1; q = 1 if left else -1
    p0, p1 = (a + 1, t) if left else (t, b - 1)
    o += [f'<rect x="{F(p0)}" y="{Y(.02)}" width="{F(p1 - p0)}" height="{F(max(2.6, h * .085))}" rx="1.300" fill="#D9D2C3" {S}></rect>',
          f'<path d="M{F(t)} {Y(.15)} h{F(q * (r + 1))} v{F(r * .85)} h{F(-q * (r + 1))} Z" fill="{GREY}" {S}></path>',
          f'<circle cx="{F(t)}" cy="{Y(.15)}" r="{F(r)}" fill="#C6BFAF" {S}></circle><circle cx="{F(t)}" cy="{Y(.15)}" r="{F(r * .45)}" fill="{GREY}"></circle>']
    f = x - 4 if left else x + w - .5
    o.append(f'<rect x="{F(f)}" y="{Y(.48)}" width="4.500" height="{F(h * .44)}" rx="1.200" fill="{GREY}" {S}></rect>')
    return '<g data-engine="1">' + ''.join(o) + '</g>'


OLD = re.compile(r'<g><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="#4A5A66" stroke="#0B2233" stroke-width="1"></rect><rect x="[\d.]+" y="[\d.]+" width="[\d.]+" height="[\d.]+" rx="2" fill="#8E9CA5"'
                 r'(?:(?!</?g[ >]).)*?</g>', re.S)


def engines(g):
    def one(m):
        x, y, w, b = map(float, m.groups()); h = b / .16; f = float(re.findall(r'<rect x="([\d.]+)"', m.group(0))[-1])
        return engine(x, y - h * .84, w, h, f < x + w / 2)
    return OLD.sub(one, g)


# ---- the stern ---------------------------------------------------------------------------------------------------------------------------
GEAR = re.compile(r'<g fill="#C9A34E" stroke="#0B2233" stroke-width="1.5"><ellipse class="sk-sprop" style="transform-origin:([\d.]+)px ([\d.]+)px" cx="[\d.]+" cy="[\d.]+" rx="[\d.]+" ry="([\d.]+)"></ellipse><ellipse[^>]*></ellipse></g>'
                  r'<circle cx="[\d.]+" cy="[\d.]+" r="[\d.]+" fill="#4A5A66"></circle>')
RUDDER = re.compile(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="[\d.]+" y2="([\d.]+)" stroke="#4A5A66" stroke-width="4"></line><path d="M([\d.]+) [\d.]+ L([\d.]+) [\d.]+ L[\d.]+ ([\d.]+) L[\d.]+ [\d.]+ Z" fill="#4A5A66" stroke="#0B2233" stroke-width="1.5"></path>')


def screw(x, y, r):
    """A propeller seen from the side: an upper and a lower blade that turn, one towards us, and the cap on the end of the shaft."""
    k = r / 26; T = f'class="sk-sprop" style="transform-origin:{F(x)}px {F(y)}px"'
    blade = lambda s: f'<path {T} d="M{F(x - 2.5 * k)} {F(y - 3 * s * k)} C{F(x - 9 * k)} {F(y - 9 * s * k)} {F(x - 9 * k)} {F(y - 22 * s * k)} {F(x - 1.5 * k)} {F(y - 26 * s * k)} C{F(x + 5 * k)} {F(y - 24 * s * k)} {F(x + 6.5 * k)} {F(y - 10 * s * k)} {F(x + 3 * k)} {F(y - 3 * s * k)} Z"></path>'
    return (f'<g data-screw="1"><g fill="{GOLD}" stroke="{N}" stroke-width="1.1" stroke-linejoin="round">{blade(1)}{blade(-1)}</g><path d="M{F(x - 3 * k)} {F(y - 9 * k)} Q{F(x - 4 * k)} {F(y - 17 * k)} {F(x)} {F(y - 21 * k)} M{F(x - 3 * k)} {F(y + 9 * k)} Q{F(x - 4 * k)} {F(y + 17 * k)} {F(x)} {F(y + 21 * k)}" stroke="#F0DCA4" stroke-width="{F(1.6 * k)}" fill="none" stroke-linecap="round"></path>'
            f'<ellipse cx="{F(x)}" cy="{F(y + k)}" rx="{F(5 * k)}" ry="{F(7.5 * k)}" fill="#D8B864" stroke="{N}" stroke-width=".9" transform="rotate(24 {F(x)} {F(y)})"></ellipse>'
            f'<path d="M{F(x + 5 * k)} {F(y - 4.5 * k)} H{F(x - 4 * k)} Q{F(x - 11 * k)} {F(y - 3 * k)} {F(x - 12 * k)} {F(y)} Q{F(x - 11 * k)} {F(y + 3 * k)} {F(x - 4 * k)} {F(y + 4.5 * k)} H{F(x + 5 * k)} Z" fill="{GREY}" stroke="{N}" stroke-width=".9"></path></g>')


def rudder(x, t, b, w=25, top=None):
    """A rudder: the stock into the hull, the part fixed to the hull (horn) and the blade that turns."""
    top = t - 12 if top is None else top; m = t + (b - t) * .42
    return (f'<g data-rudder="1"><rect x="{F(x + w * .42)}" y="{F(top)}" width="5" height="{F(t - top + 3)}" fill="{GREY}" stroke="{N}" stroke-width=".8"></rect>'
            f'<path d="M{F(x)} {F(t + 1)} L{F(x + w)} {F(t)} L{F(x + w)} {F(b - 3)} L{F(x + w - 3)} {F(b)} L{F(x + 3)} {F(b)} L{F(x + 1)} {F(b - 3)} Z" fill="{GREY}" stroke="{N}" stroke-width="1.2" stroke-linejoin="round"></path>'
            f'<path d="M{F(x + w * .64)} {F(t)} V{F(m)} H{F(x + w)} M{F(x + w * .3)} {F(t + 1)} V{F(b)} M{F(x + 1)} {F(t + (b - t) * .7)} H{F(x + w)}" stroke="{N}" stroke-opacity=".45" stroke-width=".9" fill="none"></path><path d="M{F(x + w - 2)} {F(t + 2)} V{F(b - 4)}" stroke="#A9B5BD" stroke-width="1.1"></path></g>')


# Ships whose one propeller was drawn over the engine room: x of the propeller, its height and radius, x and width of the engine, how much lower the cut-out goes
SINGLE = {'bulk': (114, 263, 20, 142, 62, 0), 'vlcc': (102, 264, 21, 127, 45, 0), 'lng': (106, 261, 20, 131, 47, 0), 'reefer': (101, 259, 20, 126, 45, 0), 'roro': (128, 271, 17, 156, 72, 0),
          'pctc': (122, 271, 18, 168, 60, 0), 'cattle': (112, 261, 20, 138, 54, 0), 'coaster': (106, 264, 18, 132, 54, 14), 'lpg': (112, 262, 20, 156, 66, 24), 'hopper': (106, 254, 19, 130, 78, 12)}
TWIN = {'dredger': (118, 264, 19, 146, 62, 0)}                    # two propellers beside each other: the hull stays closed behind them
MOVED = {}                                                        # how far the parts went, for the boxes you can click


def stern(i, g):
    if 'data-screw' in g:
        return g
    one = {**SINGLE, **TWIN}.get(i)
    if not one:
        g = GEAR.sub(lambda m: screw(float(m.group(1)), float(m.group(2)), float(m.group(3)) * 1.75), g)
        return RUDDER.sub(lambda m: rudder(float(m.group(4)), float(m.group(3)), float(m.group(6)), float(m.group(5)) - float(m.group(4)), float(m.group(2))), g)
    px, sy, r, ex, ew, low = one
    p, q, e = GEAR.search(g), RUDDER.search(g), OLD.search(g)
    x0, y0, w0, b0 = map(float, e.groups()); h = b0 / .16
    keel = 0
    hull = re.search(r'<clipPath id="hc\w*"><path d="([^"]+)"', g).group(1)
    tail = list(re.finditer(r'(?:L|H) ?([\d.]+) ([\d.]+ )?Q ?[\d.]+ ([\d.]+) [\d.]+ [\d.]+ L ?([\d.]+) ([\d.]+)', hull))[-1]
    keel, cx, cy = float(tail.group(3)), float(tail.group(4)), float(tail.group(5)); ct = max(cy + 3, sy - r - 4)
    if i in SINGLE:                                               # the hull ends ahead of the propeller, and arches over it
        new = f'L{F(px + 44)} {F(keel)} Q{F(px + 15)} {F(keel)} {F(px + 12)} {F(keel - 7)} L{F(px + 8)} {F(sy + 4)} L{F(px + 8)} {F(sy - 4)} Q{F(px + 9)} {F(ct + 2)} {F(px - 8)} {F(ct)} L{F(cx)} {F(cy)}'
        g = g.replace(hull, hull.replace(tail.group(0), new))
    if low:                                                       # a deeper cut-out, so that engine and shaft are in line
        a = next(m for m in re.finditer(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" fill="#EDE6D6">', g) if float(m.group(1)) < 125 and float(m.group(3)) < 160)
        old = re.match(r'<rect x="[\d.]+" y="[\d.]+" width="[\d.]+" height="', a.group(0)).group(0)
        g = g.replace(old + a.group(4) + '"', old + F(float(a.group(4)) + low) + '"')
    elif i in TWIN:
        g = re.sub(r'<rect x="70" y="156" width="690"', '<rect x="134" y="156" width="626"', g)
    y = min(sy - h * .7, keel - 7 - h)
    e, before = OLD.search(g), ''
    g = g[:e.start()] + '\1' + g[e.end():]
    g = re.sub(r'<line x1="[\d.]+" y1="[\d.]+" x2="[\d.]+" y2="[\d.]+" stroke="#4A5A66" stroke-width="4"></line>\s*\x01', '\1', g)
    if i == 'cattle':                                             # the engine room takes the after end of the two lowest decks
        before = f'<path d="M121 220 H203 V285 H121 Z" fill="#EDE6D6"></path><path d="M203 219 V286" stroke="{GREY}" stroke-width="3"></path>'
    box = re.search(r'<g><rect x="(196|208)" y="([\d.]+)" width="14" height="([\d.]+)" rx="2.8" fill="#8E9CA5"', g) if i in ('pctc', 'lpg') else None
    if box:                                                       # the gearbox belongs between the engine and the propeller
        end = g.index('</g>', box.start()) + 4; gb = g[box.start():end]; g = g[:box.start()] + g[end:]
        dx, dy = px + 22 - float(box.group(1)), sy - float(box.group(2)) - float(box.group(3)) * .66
        before = f'<g transform="translate({F(dx)} {F(dy)})">{gb[3:]}'
    shaft = (f'<rect x="{F(px)}" y="{F(sy - 2)}" width="{F(ex - px)}" height="4" fill="{STEEL}" stroke="{N}" stroke-width=".7"></rect><rect x="{F(px + 9)}" y="{F(sy - 4)}" width="7" height="8" rx="1.500" fill="{GREY}" stroke="{N}" stroke-width=".8"></rect>')
    g = g.replace('\1', before + shaft + engine(ex, y, ew, h, True))
    g = GEAR.sub(lambda m: screw(px, sy, r), g)
    rx = px - 41; g = RUDDER.sub(lambda m: rudder(rx, ct + 2, min(sy + r, keel - 1), 25, ct - 11), g)
    g = g.replace('<g data-rudder="1">', f'<g data-rudder="1"><rect x="{F(rx + 3)}" y="{F(ct - 17)}" width="20" height="7" rx="1.500" fill="#5E7F6A" stroke="{N}" stroke-width=".9"></rect>', 1)
    MOVED[i] = {'p': (px - 14, sy - r - 1, 26, 2 * r + 2), 'r': (rx - 2, ct - 8, 30, min(sy + r, keel - 1) - ct + 10), 'e': (ex - 4, y - 3, ew + 6, h + 4)}
    return g


STUB = 'cruise icebreaker frigate minehunter tallship errv seismic research carrier cableship'.split()


def stubs(i, g):
    """On ships with a propeller beside the hull: the end of the shaft and the bracket that carries it."""
    if i not in STUB or 'data-stub' in g:
        return g

    def one(m):
        x, y = float(m.group(1)), float(m.group(2))
        return (f'<g data-stub="1"><path d="M{F(x + 13)} {F(y)} L{F(x + 18)} {F(y - 15)} h7 L{F(x + 19)} {F(y)} Z" fill="{GREY}" stroke="{N}" stroke-width=".9"></path><path d="M{F(x)} {F(y - 2)} H{F(x + 34)} L{F(x + 40)} {F(y)} L{F(x + 34)} {F(y + 2)} H{F(x)} Z" fill="{STEEL}" stroke="{N}" stroke-width=".8"></path></g>' + m.group(0))
    return re.sub(r'<g data-screw="1"><g [^>]*><path class="sk-sprop" style="transform-origin:([\d.]+)px ([\d.]+)px"', one, g)


def carrier(g):
    """The aircraft stand on their wheels: the parked ones came down, the one on the catapult came up."""
    if 'data-deck' in g:
        return g
    for x, dy in (('290 80.2', 5.6), ('360 80.2', 5.6), ('430 80.2', 5.6), ('500 80.2', 5.6), ('862 89.2', -5.6), ('190 151.6', 3), ('400 151.6', 3), ('690 151.6', 3)):
        a = f'<g><path d="M{x}'
        assert g.count(a) == 1, x
        if x.endswith('151.6'):
            continue
        g = g.replace(a, f'<g data-deck="1" transform="translate(0 {dy})"><path d="M{x}')
    return g


def pushboat(g):
    """The engines stand ahead of the propellers, not above them; a shaft joins each pair."""
    if 'x="120" y="208" width="200"' not in g:
        return g
    g = g.replace('x="120" y="208" width="200"', 'x="196" y="208" width="200"').replace('<g data-engine="1">', '<g data-engine="1" transform="translate(76 0)">')
    MOVED['pushboat'] = {'e': (200, 210, 176, 44)}
    return g.replace('<g data-screw="1">', f'<path d="M132 252 L200 243" stroke="{N}" stroke-width="4.6"></path><path d="M132 252 L200 243" stroke="{STEEL}" stroke-width="3"></path><g data-screw="1">', 1)


def steam(g):
    """The LNG carrier's machinery: boiler gas and steam pipes, a high and a low pressure turbine, the condenser and the gearbox on the shaft."""
    if 'data-steam' in g:
        return g
    S = f'stroke="{N}" stroke-width=".9"'
    pipe = lambda d, c, w: f'<path d="{d}" fill="none" stroke="{N}" stroke-width="{w + 1.2}" stroke-linejoin="round"></path><path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"></path>'
    o = [pipe('M197 196 V165 H110 V156', '#8E9CA5', 7),                                        # the boiler's gases go to the funnel
         pipe('M187 219 H154.500 V230', RUST, 2),                                                  # hot steam to the first turbine
         f'<path d="M183 243.500 H221" stroke="{GREY}" stroke-width="2.4"></path><path d="M186 244 V282 M218 244 V282" stroke="{STEEL}" stroke-width="1.6"></path>',
         f'<rect x="149" y="263" width="32" height="15" rx="2" fill="#7FA9C0" {S}></rect><path d="M152 267 H178 M152 270.500 H178 M152 274 H178" stroke="{N}" stroke-opacity=".35" stroke-width=".8"></path>',
         f'<rect x="132" y="282" width="88" height="3.500" fill="{STEEL}"></rect>',
         f'<rect x="146" y="278" width="38" height="4" fill="{GREY}" {S}></rect>',
         f'<path d="M150 247 L157 244 H173 L180 241 V265 H150 Z" fill="#A9B5BD" {S}></path><path d="M157 244 V265 M165 244 V265 M173 244 V265" stroke="{N}" stroke-opacity=".4" stroke-width=".8"></path>',
         f'<path d="M150 231 L168 228 V241 L150 238 Z" fill="#C6BFAF" {S}></path><path d="M155 230.500 V239 M160 229.700 V239.700 M164 229 V240.300" stroke="{N}" stroke-opacity=".4" stroke-width=".8"></path>',
         pipe('M168 233 H176 V242', '#D9D2C3', 2.6),                                               # and on to the second one
         f'<rect x="146" y="233" width="4" height="3" fill="{STEEL}"></rect><rect x="146" y="251" width="4" height="3.500" fill="{STEEL}"></rect>',
         f'<path d="M130 282 V240 Q130 229 138 229 Q147 229 147 240 V282 Z" fill="#5E7F6A" {S}></path><circle cx="138.500" cy="261" r="6.500" fill="{GREY}" {S}></circle><circle cx="138.500" cy="261" r="2.400" fill="#D9D2C3"></circle><circle cx="138.500" cy="239" r="3" fill="{GREY}" {S}></circle>']
    g, k = re.subn(r'<g data-engine="1">.*?</g>', lambda m: '<g data-steam="1">' + ''.join(o) + '</g>', g, count=1, flags=re.S)
    assert k == 1, 'no engine to replace on the LNG carrier'
    return g


SECTIONS = json.loads((pathlib.Path(__file__).parent / 'sections.json').read_text())      # cut from the 3D hulls by sections.mjs
LEVELS = [(.02, 0), (.1, 0), (.22, 0), (.36, 0), (.52, 0), (.68, 0), (.84, 0), (1, 0), (1, .33), (1, .67), (1, 1)]
BULBS = {}


def bodies(i, g):
    """The true shape of the ship's ends: sections of the 3D hull, one ahead of the other, shaded from far to near. Made once."""
    ship, v = i[:-1], i[-1]
    if v not in 'FR' or ship not in SECTIONS or 'data-body' in g:
        return g
    m = re.search(r'<clipPath id="(hc\w+)"><path d="([^"]+)"></path></clipPath>', g)
    wl = re.search(r'<path d="M[\d.]+ ([\d.]+) H[\d.]+" stroke="#E9E4D6"', g)
    face = re.search(r'<path d="M[^"]*" fill="#FFFFFF" fill-opacity="\.09"></path><path d="[^"]*" fill="none" stroke="#0B2233" stroke-opacity="\.45" stroke-width="1"></path><path d="M500 ([\d.]+) V[\d.]+" stroke="#0B2233" stroke-width="2"></path>', g) if v == 'F' \
        else re.search(r'<path d="M[^"]*Z" fill="#FFFFFF" fill-opacity="\.08" stroke="#0B2233" stroke-opacity="\.5" stroke-width="1"></path>', g)
    if ship == 'tallship' and v == 'F':                           # her bow had no lines of its own
        face = re.search(r'(?<=</clipPath>)(?=<path d="M402 246)', g)
    if not (m and wl and face):
        print('ends: no common hull on', i, bool(m), bool(wl), bool(face)); return g
    clip, d, wl = m.group(1), m.group(2), float(wl.group(1))
    p = [(abs(float(a) - 500), float(b)) for a, b in re.findall(r'(-?[\d.]+) (-?[\d.]+)', d)]
    yd, yk = p[0][1], max(b for a, b in p); top, low = p[0][0], p[1][0] if p[1][1] > yd else p[0][0]; yl = p[1][1] if p[1][1] > yd else yd + 1
    wide = lambda y: low if y >= yl else low + (top - low) * (yl - y) / (yl - yd)
    ys = [yk - a * (yk - wl) - b * (wl - yd) for a, b in LEVELS]; r2 = lambda x: round(x * 2) / 2

    def half(row):                                                # one side as a smooth line from the keel to the deck
        q = [(row[k] / 1000 * wide(y), y) for k, y in enumerate(ys)]; q[0] = (q[0][0], yk); o, k = [], 0
        while k < len(q) - 1 and q[k][0] == 0 and q[k + 1][0] == 0:
            k += 1
        return q[k:]

    def path(row):                                                # written short: relative steps in half units, the port side as the mirror image
        q = half(row); at = [500.0, r2(q[0][1])]; out = [f'M500 {F(at[1])}']

        def to(c, *pts):
            t = []
            for x, y in pts:
                t += [r2(x) - at[0], r2(y) - at[1]]
            out.append(c + ''.join(('' if k == 0 or n < 0 else ' ') + F(n).replace('0.', '.', 1) if abs(n) < 1 and n else ('' if k == 0 or n < 0 else ' ') + F(n) for k, n in enumerate(t))); at[:] = [r2(pts[-1][0]), r2(pts[-1][1])]
        for s, pts in ((1, q), (-1, q[::-1])):
            P2 = [(500 + s * w, y) for w, y in pts]; to('l', P2[0])
            for a, b in zip(P2[1:-1], P2[2:]):
                to('q', a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
            to('l', P2[-1])
        return ''.join(out) + 'z'
    rows = SECTIONS[ship][v]; white = re.search(r'<path d="' + re.escape(d) + r'" fill="#(F3F0E8|FFFDF8|E8E2D4)"', g); o = []
    c = re.search(r'<path d="' + re.escape(d) + r'" fill="#(\w\w)(\w\w)(\w\w)"', g); pale = c and sum(int(x, 16) * q for x, q in zip(c.groups(), (.3, .59, .11))) > 110
    for k, row in enumerate(rows):                                # all that lies behind a section is a little darker, so the nearest part keeps the ship's own colour
        last = v == 'R' and k == len(rows) - 1; q = path(row)
        o.append(f'<path d="M0 0H999V400H0Z{q}" fill="#04121C" fill-opacity="{".18" if last else ".07" if pale else ".1"}" fill-rule="evenodd" stroke="{N if last or pale else "#FFFFFF"}" stroke-opacity="{".7" if last else ".22" if pale else ".2"}" stroke-width="{"1.2" if last else ".8"}"></path>')
    if v == 'F':
        o.append(f'<path d="M500 {F(yd)} V{F(yk - .1 * (yk - wl))}" stroke="{N}" stroke-width="1.6"></path>')
    g = g[:face.start()] + f'<g data-body="1" clip-path="url(#{clip})">' + ''.join(o) + '</g>' + g[face.end():]
    g = re.sub(r'<path d="(?:M[\d.]+ [\d.]+ Q[\d.]+ [\d.]+ (?:49|50)[\d.]+ [\d.]+ ?){2,}"[^>]*></path>', '', g)      # the old fan of straight lines
    if white and v == 'R':
        g = re.sub(r'(<text (?:data-name="1" )?x="500"[^>]*)fill="#F3F0E8"', rf'\1fill="{N}"', g)
        g = g.replace('stroke="#F3F0E8" stroke-width="1.4" stroke-dasharray="5 3"', f'stroke="{N}" stroke-opacity=".6" stroke-width="1.4" stroke-dasharray="5 3"')
        for name, y, y2, size in (('SEA SPIRIT', '215', '218', 10), ('POLAR FRUIT', '210.5', '213', 9.5)):       # clear of the vents and of the band under the deck
            g = re.sub(rf'y="{y}"([^>]*)font-size="1[23]" letter-spacing="2.5">{name}', rf'y="{y2}"\1font-size="{size}" letter-spacing="1.6">{name}', g)
    b = re.search(r'<ellipse cx="500" cy="([\d.]+)" rx="([\d.]+)" ry="([\d.]+)" fill="(#\w+)" stroke="#0B2233" stroke-width="1.4"></ellipse><ellipse [^>]*fill-opacity="\.14"></ellipse>', g) if v == 'F' else None
    if b:                                                         # the bulb: taller than wide, and grown out of the stem
        rx, h = low * .145, yk - wl; t, e, w = yk - .76 * h, yk - .02 * h, yk - .4 * h
        q = f'M500 {F(t - .12 * h)} C{F(500 + rx * .35)} {F(t)} {F(500 + rx)} {F(t + .1 * h)} {F(500 + rx)} {F(w)} C{F(500 + rx)} {F(w + .24 * h)} {F(500 + rx * .55)} {F(e)} 500 {F(e)} C{F(500 - rx * .55)} {F(e)} {F(500 - rx)} {F(w + .24 * h)} {F(500 - rx)} {F(w)} C{F(500 - rx)} {F(t + .1 * h)} {F(500 - rx * .35)} {F(t)} 500 {F(t - .12 * h)} Z'
        g = g.replace(b.group(0), f'<path d="{q}" fill="{b.group(4)}" fill-opacity=".8" stroke="{N}" stroke-opacity=".7" stroke-width="1.2"></path><ellipse cx="{F(500 - rx * .3)}" cy="{F(w - .1 * h)}" rx="{F(rx * .3)}" ry="{F(.13 * h)}" fill="#FFFFFF" fill-opacity=".16"></ellipse>', 1)
        BULBS[ship] = (float(b.group(1)), float(b.group(2)), [round(500 - rx - 3), round(t - .1 * h), round(2 * rx + 6), round(e - t + .1 * h + 2)])
    return g


def ends(i, g):
    """The end views: caption inside its box, the name clear of rail, stern light and spray, and dark on a white hull."""
    if '>REAR VIEW<' in g or '>TOP VIEW<' in g:
        g = g.replace('<rect x="12" y="12" width="236" height="46" rx="8"', '<rect x="12" y="12" width="266" height="46" rx="8"')
    if '>REAR VIEW<' in g:
        g = g.replace('<g transform="translate(8 0)"><path d="M26 40', '<g transform="translate(17 0)"><path d="M26 40')
    name = re.compile(r'<text x="500" y="([\d.]+)"([^>]*) font-size="13" letter-spacing="2.5">')
    lamp = re.search(r'<circle class="sk-eh" cx="500" cy="([\d.]+)" r="7"', g)
    if i[-1] != 'R' or 'data-name' in g or not lamp or not name.search(g):
        return g
    top = float(lamp.group(1)) - 4; wl = float(re.search(r'<path d="M\d+ ([\d.]+) H\d+" stroke="#E9E4D6"', g).group(1))
    home = re.search(r'(</text><text x="500" y=")([\d.]+)("[^>]*font-size=")9(" letter-spacing="2">)', g)
    g = g.replace(f'cx="500" cy="{lamp.group(1)}"', f'cx="500" cy="{F(top - 9)}"')
    if home:
        g = g.replace(home.group(0), home.group(1) + F(min(top + 26, wl - 4) + max(0, wl - top - 34) * .4) + home.group(3) + '8' + home.group(4))
    more = max(0, wl - top - 34) * .4; y = min(top + 16.5, wl - 13.5) + more if home else (top + wl) / 2 + 4 if i != 'pilotboatR' else float(name.search(g).group(1))
    g = name.sub(lambda m: f'<text data-name="1" x="500" y="{F(y)}"{m.group(2)} font-size="{12 if home else 13}" letter-spacing="2.5">', g, count=1)
    g = re.sub(r'<g fill="#FFFFFF"><circle cx="4\d\d[\d.]*" cy="[\d.]+" r="1.8"></circle><circle[^>]*></circle><circle[^>]*></circle></g>', '', g)
    if re.search(r'Z" fill="#(?:F3F0E8|FFFDF8|E8E2D4)"></path><path d="[^"]+" fill="#7A2E1F" clip-path', g):
        for t in re.findall(r'<text (?:data-name="1" )?x="500"[^>]*>', g):
            g = g.replace(t, t.replace('fill="#F3F0E8"', f'fill="{N}"'))
    return g


def boxes(s):
    """Move the boxes of propeller, rudder and engine room with the parts."""
    for i, mv in MOVED.items():
        a = s.index('spots: [', s.index("{ id: '" + i + "'")); b = s.find("{ id: '", a); b = b if b > 0 else a + 9000
        part = s[a:b]
        for words, k in (('PROP', 'p'), ('RUDDER', 'r'), (r'(?:The machinery space|One diesel engine turns|The engine, with the hydraulic|The main engine and g|Two or three diesels)', 'e')):
            if k not in mv:
                continue
            text = r"['\"](?:" + words + r")(?:(?!\]|, ?\[).)*" if k == 'e' else words
            m = re.search(r"\[\d+, ?\d+, ?[\d.]+, ?[\d.]+, ?[\d.]+, ?[\d.]+, ?" + text + r"(?:, ?\[[\d.]+, ?[\d.]+\])?\]", part)
            if not m:                                             # the ro-ro ship has no number on its engine room
                continue
            x, y, w, h = mv[k]; t = re.sub(r'(\[\d+, ?\d+, ?)[\d.]+, ?[\d.]+, ?[\d.]+, ?[\d.]+', lambda q: q.group(1) + ','.join(str(round(v)) for v in (x, y, w, h)), m.group(0), count=1)
            dot = (x + w / 2, y + h / 2)
            if k == 'r':                                          # its number a little lower, clear of the propeller's
                dot = (dot[0], mv['p'][1] + mv['p'][3] / 2 + 14)
            t = re.sub(r'(?:, ?\[[\d.]+, ?[\d.]+\])?\]$', f',[{round(dot[0])},{round(dot[1])}]]', t)
            dx = TOPS.get(i, {}).get(k)
            if dx:
                n = re.match(r'\[(\d+)', m.group(0)).group(1); v = s.index('/*views*/', s.index("{ id: '" + i + "'")); e = s.index('/*end*/', v); views = s[v:e]
                top = views.index('"top":')
                new = re.sub(r'(\[' + n + r',)([\d.]+)(,[\d.]+,[\d.]+,[\d.]+)(?:(,null,\[)([\d.]+))?', lambda q: q.group(1) + F(float(q.group(2)) + dx) + q.group(3) + (q.group(4) + F(float(q.group(5)) + dx) if q.group(4) else ''), views[top:], count=1)
                if i == 'coaster' and k == 'p':
                    new = new.replace('[106,226]', '[106,244]')
                s = s[:v] + views[:top] + new + s[e:]; a += len(new) - len(views[top:]); b += len(new) - len(views[top:])
            part = part.replace(m.group(0), t)
        s = s[:a] + part + s[b:]
    return s


def bulb_boxes(s):
    """The numbered boxes of the bulbs in the front views, after bodies() has given them their true shape."""
    for i, (cy, r, box) in BULBS.items():
        a = s.index('"front":', s.index("{ id: '" + i + "'")); b = s.index('"rear":', a)

        def one(m):
            x, y, w, h = map(float, m.group(2, 3, 4, 5))
            return m.group(1) + ','.join(map(str, box)) if x < 500 < x + w and y < cy < y + h and w <= 2 * r + 14 else m.group(0)
        s = s[:a] + re.sub(r'(\[\d+,)([\d.]+),([\d.]+),([\d.]+),([\d.]+)', one, s[a:b]) + s[b:]
    return s


TOPS = {}                                                         # the same in the top views: ship -> how far propeller, rudder and engine room went


def follow(i, g):
    """The dashed propeller, rudder and engine room in the top view keep the place they have in the side view."""
    if 'data-moved' in g:
        return g
    if i == 'pushboat':
        a = re.search(r'<rect x="120" y="[\d.]+" width="200"(?=[^>]*stroke-dasharray="6 4")', g)
        TOPS[i] = {'e': 76}
        return g.replace(a.group(0), a.group(0).replace('x="120"', 'data-moved="1" x="196"'))
    one = {**SINGLE, **TWIN}.get(i)
    if not one:
        return g
    prop = re.compile(r'<path d="M([\d.]+) ([\d.]+) Q[\d.]+ ([\d.]+) [\d.]+ ([\d.]+) Q[^"]*"(?=[^>]*sk-tprop)'); old = float(prop.search(g).group(1)); x = one[0]
    g = prop.sub(lambda m: f'<path data-moved="1" d="M{F(x)} {m.group(2)} Q{F(x + 7)} {m.group(3)} {F(x)} {m.group(4)} Q{F(x - 7)} {m.group(3)} {F(x)} {m.group(2)} Z"', g)
    bar = re.compile(r'<path d="M([\d.]+) ([\d.]+) H[\d.]+"(?=[^>]*stroke-width="5" stroke-linecap="round" stroke-dasharray="7 4")'); ob = float(bar.search(g).group(1)); rx = x - 41
    TOPS[i] = {'p': x - old, 'r': rx - ob}
    return bar.sub(lambda m: f'<path d="M{F(rx)} {m.group(2)} H{F(rx + 27)}"', g)


def shape(i, g):
    """The corrections to the drawing itself; each is made once. finedetail.py calls this before it adds its own lines."""
    if i[-1] in 'TR':
        return ends(i, follow(i[:-1], g) if i[-1] == 'T' else bodies(i, g))
    if i[-1] == 'F':
        return bodies(i, g)
    g = stubs(i, engines(stern(i, g)))
    g = carrier(g) if i == 'carrier' else pushboat(g) if i == 'pushboat' else steam(g) if i == 'lng' else g
    if i == 'roro':
        g = g.replace('<rect x="62" y="252" width="780" height="34" fill', '<rect clip-path="url(#hcrro)" x="62" y="252" width="780" height="34" fill')
    return re.sub(r'<text [^>]*fill="#E2B13C"[^>]*>H</text>', '', g)      # a helideck's letter cannot be seen from the side


def finish(s):
    s = re.sub(r'<!--pg-->.*?<!--end pg-->', '', s, flags=re.S); used = set()
    s = re.sub(r'(<sc-if value="\{\{is\.(\w+)\}\}"[^>]*>\s*)(<svg.*?</svg>)', lambda m: m.group(1) + light(shape(m.group(2), plain(m.group(3))), used), s, flags=re.S)
    s = bulb_boxes(s)
    if MOVED:
        s = boxes(s)
    return s.replace('<!--end bd-->', '<!--end bd-->' + grads(used), 1)


if __name__ == '__main__':
    s = P.read_text(encoding='utf-8'); n = len(s); s = finish(s); P.write_text(s, encoding='utf-8')
    print(f'finish: {len(re.findall(r"id=.pg", s))} gradients, stern gear corrected on {len(MOVED)} ships, {(len(s) - n) / 1000:+.0f} kB')
