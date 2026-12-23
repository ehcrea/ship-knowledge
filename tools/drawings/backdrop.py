"""Skies, seas and far coasts behind the ship drawings, and the plan-view ship of the mooring and docking lessons.

    python3 backdrop.py        (rerun-safe: it replaces what it finds, old or new)

Every ship drawing starts with a sky, two paths and the sea. The outline question of the quiz hides the first two
paths of each drawing, so this script keeps exactly two: the clouds and the coast.
The lessons get their skies and seas from CSS (gradients #anSky, #anSea and #anPlan), by the fill colour of the rects.
"""
import pathlib
import re

P = pathlib.Path(__file__).resolve().parents[2] / 'design' / 'project' / 'Main.dc.html'
s = P.read_text(encoding='utf-8')

SKY = '<stop offset="0" stop-color="#9FC6DB"></stop><stop offset=".62" stop-color="#D9E8EC"></stop><stop offset="1" stop-color="#F7ECD9"></stop>'
SEA = '<stop offset="0" stop-color="#5B95AE"></stop><stop offset=".3" stop-color="#3A7089"></stop><stop offset="1" stop-color="#17405A"></stop>'
s = s.replace('<stop offset="0" stop-color="#C9DAE3"></stop><stop offset="1" stop-color="#EEF3F2"></stop>', SKY)
s = s.replace('<stop offset="0" stop-color="#6F93A6"></stop><stop offset="1" stop-color="#2F5468"></stop>', SEA)


def cloud(x, y, k):
    """A fair-weather cloud with a flat base, left end at (x, y), k times 100 units wide."""
    q = [(4, -13, 17, -12), (6, -17, 25, -13), (13, -9, 25, 5), (17, -6, 24, 9), (9, 2, 9, 11)]
    return f'M{x} {y} ' + ' '.join('q' + ' '.join(f'{v * k:.1f}' for v in r) for r in q) + ' Z'


CLOUDS = [[(30, 62, .95), (150, 40, .5), (655, 44, .8), (800, 66, .5)],
          [(60, 48, .7), (250, 66, .5), (610, 60, .55), (850, 46, .95)],
          [(20, 44, .55), (330, 40, .6), (560, 56, .85), (900, 60, .6)]]
# Height of the coast above the water at each x; 0 = open sea.
COAST = [[(0, 9), (60, 16), (130, 8), (190, 11), (260, 0), (700, 0), (770, 6), (850, 13), (930, 7), (1000, 12)],
         [(0, 5), (90, 10), (170, 0), (620, 0), (690, 8), (760, 18), (830, 10), (900, 15), (1000, 6)],
         [(0, 14), (70, 7), (150, 12), (240, 4), (300, 0), (820, 0), (880, 7), (950, 12), (1000, 9)]]


def coast(n, wl):
    d = f'M0 {wl} '
    pts = COAST[n]
    d += f'L0 {wl - pts[0][1]} '
    for (x0, h0), (x1, h1) in zip(pts, pts[1:]):
        m = (x0 + x1) / 2
        d += f'C{m:g} {wl - h0} {m:g} {wl - h1} {x1} {wl - h1} '
    return d + f'L1000 {wl} Z'


OLD = (r'<path d="M0 60 Q60 52 [^>]*></path>(\s*)<path d="M640 30 Q700 22 [^>]*></path>'
       r'|<path class="bd-cl"[^>]*></path>(\s*)<path class="bd-co"[^>]*></path>')
n = 0


def put(m):
    global n
    before = s[max(0, m.start() - 400):m.start()]
    h = re.findall(r'<rect x="0" y="0" width="1000" height="([\d.]+)"', before)
    wl = float(h[-1]) if h else 222
    i = n % 3
    n += 1
    return (f'<path class="bd-cl" d="{" ".join(cloud(*c) for c in CLOUDS[i])}" fill="#FFFFFF" fill-opacity=".62"></path>' + (m.group(1) or m.group(2) or '')
            + f'<path class="bd-co" d="{coast(i, wl)}" fill="#7FA0AE" fill-opacity=".55"></path>')


s = re.sub(OLD, put, s)

# ---- the ship seen from above (mooring, docking) ----
N, W = '#0B2233', '#FFFDF8'
BOX = ['#C4552B', '#2F6F8F', '#E0B23C', '#5C8F73', '#D8D2C4', '#8A3A22', '#3E5C76']
HULL = 'M-270,-45 L180,-45 C240,-45 270,-21 290,0 C270,21 240,45 180,45 L-270,45 C-278,45 -282,35 -282,0 C-282,-35 -278,-45 -270,-45 Z'
DECK = 'M-268,-40 L179,-40 C234,-40 262,-19 281,0 C262,19 234,40 179,40 L-268,40 C-274,40 -277,32 -277,0 C-277,-32 -274,-40 -268,-40 Z'


def r(x, y, w, h, f, rx=0, st='', sw=1):
    return (f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"' + (f' rx="{rx:g}"' if rx else '') + f' fill="{f}"'
            + (f' stroke="{st}" stroke-width="{sw:g}"' if st else '') + '></rect>')


def plan_ship():
    o = [f'<path d="{HULL}" transform="translate(5 8)" fill="{N}" opacity=".22"></path>',
         f'<path d="{HULL}" fill="#1C3A4F" stroke="{N}" stroke-width="2"></path>', f'<path d="{DECK}" fill="#A95B43"></path>',
         f'<path d="M181,-37 C230,-37 257,-18 276,0 C257,18 230,37 181,37 Z" fill="#B86B52"></path>']
    k = 0
    for x in (-150, -88, -26, 36, 98):   # five hatches, two bays of six boxes each
        o.append(r(x - 2, -34, 56, 68, '#7E3E2C', 2))
        for bay in (0, 1):
            for row in range(6):
                k += 1
                c = BOX[(k * 5 + row * 3 + bay) % 7]
                o.append(r(x + bay * 26.5, -33 + row * 11, 25.5, 10, c) + f'<path d="M{x + bay * 26.5 + 1:g},{-28 + row * 11} h23.5" stroke="#FFFFFF" stroke-opacity=".28" stroke-width="1.2"></path>')
    o += [r(-252, -31, 64, 62, '#E9E2D3', 3, N, 1.2), r(-246, -24, 50, 48, W, 3), r(-194, -47, 16, 94, W, 3, N, 1.4), r(-181, -43, 3.5, 86, '#1C3A4F', 1),   # house, bridge with wings, windows
          r(-238, -9, 26, 18, '#1C3A4F', 4, N, 1), r(-232, -9, 7, 18, '#E07B2A'), '<circle cx="-219" cy="0" r="4" fill="#0B2233"></circle>',                 # funnel
          r(-238, -39, 26, 7, '#E07B2A', 3.5, N, .8), r(-238, 32, 26, 7, '#E07B2A', 3.5, N, .8)]                                                            # lifeboats
    for x, y in ((-264, -24), (-264, 24), (196, -20), (196, 20)):   # winches
        o.append(r(x - 5, y - 6, 10, 12, '#5B7380', 2, N, .8) + f'<path d="M{x},{y - 6} v12" stroke="{N}" stroke-width="1.2"></path>')
    o += ['<path d="M206,-10 L244,-13 M206,10 L244,13" stroke="#33444F" stroke-width="2.4" stroke-dasharray="3 2"></path>',         # anchor chains
          f'<circle cx="222" cy="0" r="4.5" fill="{W}" stroke="{N}" stroke-width="1.4"></circle>',                                 # foremast
          '<path d="M-262,-38.5 L178,-38.5 M-262,38.5 L178,38.5" stroke="#F3F0E8" stroke-opacity=".5" stroke-width="1" stroke-dasharray="2 5"></path>']
    return '<g class="bd-ship">' + ''.join(o) + '</g>'


for lesson in ('mooring', 'docking'):
    a = s.index('<sc-if value="{{an.is.' + lesson + '}}"')
    b = s.index('</sc-if>', a)
    g = s[a:b]
    if '<g class="bd-ship">' in g:
        g = re.sub(r'<g class="bd-ship">.*?</g>', lambda m: plan_ship(), g, count=1, flags=re.S)
    else:
        i = g.index('<path d="M-270,-45')
        j = g.index('<text', i)
        g = g[:i] + plan_ship() + g[j:]
    quay = ('<g class="bd-quay"><rect x="0" y="331.5" width="1000" height="5" fill="#E0B23C" fill-opacity=".85"></rect>'
            '<path d="' + ' '.join(f'M{x} 337 V440' for x in range(100, 1000, 100)) + '" stroke="#B7AD99" stroke-width="1.2"></path>'
            '<path d="M0 361.5 H1000 M0 368 H1000" stroke="#7D7566" stroke-width="2"></path></g>')
    g = re.sub(r'<g class="bd-quay">.*?</g>|<path d="M0,372 L40,372".*?<path d="M960,372 L1000,372"[^>]*></path>', lambda m: quay, g, count=1, flags=re.S)
    s = s[:a] + g + s[b:]

# ---- water, sky and quay for all lessons: CSS picks the rects by their colour ----
DEFS = ('<!--bd--><svg width="0" height="0" aria-hidden="true" style="position: absolute"><defs>'
        '<linearGradient id="anSky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="300"><stop offset="0" stop-color="#B4D3E2"></stop><stop offset=".6" stop-color="#E2ECEC"></stop><stop offset="1" stop-color="#F7EEDF"></stop></linearGradient>'
        '<linearGradient id="anSea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B4D5E1"></stop><stop offset="1" stop-color="#7FB0C5"></stop></linearGradient>'
        '<linearGradient id="anPlan" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="620" y2="440"><stop offset="0" stop-color="#C9E0E8"></stop><stop offset="1" stop-color="#9CC4D4"></stop></linearGradient>'
        '</defs></svg><!--end bd-->')
CSS = ('/*bd*/.an rect[fill="#EEF3F5"][width="1000"]{fill:url(#anSky)}.an rect[fill="#C8DBE4"],.an path[fill="#C8DBE4"]{fill:url(#anSea)}'
       '.an rect[fill="#DCE6EA"][height="440"],.an rect[fill="#C8DBE4"][height="440"]{fill:url(#anPlan)}/*end bd*/')
s = re.sub(r'<!--bd-->.*?<!--end bd-->\n?', '', s, flags=re.S)
s = re.sub(r'/\*bd\*/.*?/\*end bd\*/', '', s, flags=re.S)
s = s.replace('<header class="sk-top"', DEFS + '\n<header class="sk-top"', 1)
i = s.index('</style>\n</helmet>')
s = s[:i].rstrip('\n') + CSS + '\n' + s[i:]
P.write_text(s, encoding='utf-8')
print(n, 'side views with new clouds and coast')
