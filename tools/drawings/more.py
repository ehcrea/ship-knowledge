"""Ten more vessels: five ship types and five small craft (1000x340 side views, bow to the right)."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import sys, json, re
sys.path.insert(0, _HERE)
sys.path.insert(0, _HERE)
from offshore import lattice, windows, crane  # noqa
from cargo import hull, cut, prop, rudder, house, funnel, mast, anchor, car  # noqa
from other import masked, tbox  # noqa
from detail import diesel, gearbox, genset, pump, winch, pvessel, manifold, jackhouse, console, grain_heap, fueltank  # noqa
from boats import lifeboat2, freefall2, rib  # noqa

STK = 'stroke="#0B2233"'
N = '#0B2233'
R, P, B, T = 'RUDDER', 'PROP', 'BULB', 'BOWT'


def sea(svg, wl, stern=None, bow=None):
    """Same moving sea as the other drawings: rolling wave line, stern wake, bow wave."""
    w = re.search(r'<path( mask="url\(#\w+\)")? d="(M0 (\d+) Q10 [^"]*T1000 \d+)"([^>]*)>(</path>)', svg)
    mask, d, y, rest = w.group(1), w.group(2), int(w.group(3)), w.group(4)
    path = f'<path class="sk-wave" d="{d} Q1010 {y-4} 1020 {y} T1040 {y}"{rest}></path>'
    svg = svg[:w.start()] + (f'<g{mask}>{path}</g>' if mask else path) + svg[w.end():]
    extra = ''
    if stern is not None:
        sx = stern
        extra += '<g class="sk-wake" pointer-events="none">' + ''.join(
            f'<path d="M{sx-6} {wl+dy} h-{ln}" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" style="animation-delay:{dl}s"></path>'
            for dy, ln, dl in ((-1, 34, 0), (2, 26, -0.8), (0, 40, -1.6), (3, 22, -2.4)))
        extra += f'<path d="M{sx+4} {wl+1} Q{sx-20} {wl-3} {sx-50} {wl+1} Q{sx-80} {wl+4} {sx-120} {wl+1}" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="3" stroke-linecap="round"></path></g>'
    if bow is not None:
        bx = bow
        extra += (f'<g class="sk-bow" style="transform-origin:{bx}px {wl}px" pointer-events="none">'
                  f'<path d="M{bx-84} {wl+1} Q{bx-44} {wl-1} {bx-16} {wl-6} Q{bx-6} {wl-14} {bx+3} {wl-13} Q{bx+12} {wl-11} {bx+16} {wl-4} Q{bx+24} {wl+1} {bx+36} {wl+2} Q{bx} {wl+4} {bx-84} {wl+3} Z" fill="#FFFFFF" opacity=".9"></path>'
                  f'<g fill="#FFFFFF"><circle cx="{bx+10}" cy="{wl-17}" r="1.8"></circle><circle cx="{bx+18}" cy="{wl-12}" r="1.3"></circle><circle cx="{bx+1}" cy="{wl-20}" r="1.1"></circle></g></g>')
    k = svg.rindex('</svg>')
    return svg[:k] + extra + svg[k:]


def tunnel(x, y, r=9):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#0B2233" fill-opacity=".35" stroke="#F3F0E8" stroke-width="1.2" stroke-dasharray="4 2"></circle>'
            f'<ellipse cx="{x}" cy="{y}" rx="{r*.35}" ry="{r*.85}" fill="#C9A34E" stroke="#7A5E22" stroke-width=".7"></ellipse>')


def bridge(x, y, w, h, fill='#F3F0E8'):
    """Wheelhouse: box, dark raked window band, roof overhang."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {STK} stroke-width="1.5"></rect>'
            f'<path d="M{x+6} {y+5} H{x+w-4} L{x+w-6} {y+h*.6} H{x+6} Z" fill="#1C3A4F"></path>'
            + ''.join(f'<line x1="{xx}" y1="{y+5}" x2="{xx}" y2="{y+h*.6}" stroke="#F3F0E8" stroke-width="1"></line>' for xx in range(x + 20, x + w - 8, 16))
            + f'<rect x="{x-4}" y="{y-4}" width="{w+8}" height="5" fill="#4A5A66"></rect>')


def radar(x, y, w=30):
    return (f'<rect x="{x-2}" y="{y}" width="4" height="7" fill="#4A5A66"></rect>'
            f'<rect x="{x-w/2}" y="{y-4}" width="{w}" height="4" rx="2" fill="#F3F0E8" {STK} stroke-width=".8"></rect>')


def dome(x, y, r=8):
    return f'<path d="M{x-r} {y} A{r} {r} 0 0 1 {x+r} {y} Z" fill="#FFFFFF" {STK} stroke-width="1"></path><rect x="{x-2}" y="{y}" width="4" height="5" fill="#4A5A66"></rect>'


def rails(x1, x2, y, h=8):
    return (f'<g stroke="#4A5A66" stroke-width="1.2"><line x1="{x1}" y1="{y-h}" x2="{x2}" y2="{y-h}"></line><line x1="{x1}" y1="{y-h/2}" x2="{x2}" y2="{y-h/2}"></line>'
            + ''.join(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y-h}"></line>' for x in range(x1, x2 + 1, 12)) + '</g>')


def searchlight(x, y):
    return (f'<rect x="{x-2}" y="{y}" width="4" height="6" fill="#4A5A66"></rect>'
            f'<path d="M{x-6} {y} h12 l-2 -6 h-8 Z" fill="#FFF6C9" {STK} stroke-width=".8"></path>')


def waterjet(x, y, s=1):
    return (f'<path d="M{x} {y} h{-26*s} q{-8*s} 0 {-8*s} {8*s} v{4*s} q0 {6*s} {8*s} {6*s} h{26*s} Z" fill="#8E9CA5" {STK} stroke-width="1"></path>'
            f'<path d="M{x-34*s} {y+2*s} q{-10*s} {6*s} 0 {14*s}" fill="none" stroke="#4A5A66" stroke-width="{3*s}"></path>')


SVGS, ENTRIES = {}, []


def ship(sid, group, label, title, kicker, intro, facts, parts, svg):
    """parts: [(name, ch, x, y, w, h, purpose[, dot])]. Purpose may be R/P/B/T for the shared texts."""
    SVGS[sid] = svg
    ENTRIES.append((sid, group, label, title, kicker, intro, facts, parts))


# ---------------------------------------------------------------- car carrier
k, W = 'pct', 244
d = 'M44 60 L900 60 Q936 60 950 92 L962 200 Q968 232 956 252 Q986 262 964 284 Q928 296 868 294 L156 294 Q112 292 98 268 L54 244 Q40 220 44 60 Z'
cols = ['#B8441A', '#2F5468', '#E2B13C', '#F3F0E8', '#7FA65A', '#8E9CA5', '#C55A2A']
cars = ''.join(car(x, y - 13, cols[(x // 30 + y // 25) % 7]) for y in (115, 140, 165, 190, 215, 240) for x in range(196, 730, 30)
               if not (y == 215 and 596 <= x <= 690) and not (y == 190 and 620 <= x <= 690))
pct = masked(k, W, d, f'''
{hull(k, d, W, top='#F3F0E8', bottom='#7A2E1F', boot='#1C3A4F')}
<path d="M44 236 H962" stroke="#1C3A4F" stroke-width="6" clip-path="url(#hc{k})"></path>
<g fill="#8E9CA5" {STK} stroke-width=".8">''' + ''.join(f'<rect x="{x}" y="68" width="22" height="10"></rect>' for x in range(200, 820, 80)) + f'''</g>
<g stroke="#0B2233" stroke-width=".7">''' + ''.join(f'<line x1="{x+3}" y1="70" x2="{x+3}" y2="76"></line><line x1="{x+11}" y1="70" x2="{x+11}" y2="76"></line><line x1="{x+19}" y1="70" x2="{x+19}" y2="76"></line>' for x in range(200, 820, 80)) + f'''</g>
{cut(k, 190, 90, 560, 154)}
<g stroke="#4A5A66" stroke-width="3">''' + ''.join(f'<line x1="190" y1="{y}" x2="750" y2="{y}"></line>' for y in (115, 140, 165, 190, 215)) + f'''</g>
<rect x="400" y="138" width="160" height="5" fill="#E2B13C" {STK} stroke-width=".8"></rect>
<g stroke="#0B2233" stroke-width=".8"><line x1="406" y1="90" x2="406" y2="138"></line><line x1="554" y1="90" x2="554" y2="138"></line></g>
{cars}
<path d="M600 215 L690 190" stroke="#6F7F89" stroke-width="5"></path>
<path d="M620 190 L700 165" stroke="#6F7F89" stroke-width="5" opacity=".0"></path>
{cut(k, 120, 246, 120, 40)}
{diesel(128, 250, 64, 34, 'left')}{gearbox(196, 256, 14, 24)}
<rect x="48" y="146" width="44" height="90" fill="#8E9CA5" {STK} stroke-width="1.5"></rect>
<g stroke="#0B2233" stroke-opacity=".5">''' + ''.join(f'<line x1="48" y1="{y}" x2="92" y2="{y}"></line>' for y in range(156, 236, 12)) + f'''</g>
<path d="M40 146 L48 146 M40 236 L48 236" stroke="#4A5A66" stroke-width="3"></path>
<line x1="70" y1="146" x2="70" y2="96" stroke="#0B2233" stroke-width="1"></line><rect x="66" y="88" width="8" height="10" fill="#4A5A66"></rect>
<rect x="760" y="194" width="44" height="42" fill="#8E9CA5" {STK} stroke-width="1.5"></rect>
<path d="M764 232 H800" stroke="#0B2233" stroke-width="2"></path>
{bridge(830, 36, 100, 24)}
{funnel(118, 28, 38, 60)}
{freefall2(90, 50, 46, -12)}
<path d="M60 60 L118 46 L120 60" fill="none" stroke="#4A5A66" stroke-width="2"></path>
{tunnel(900, 262)}
{prop(132, 268)}{rudder(84, 246, 42)}
''')
pct = sea(pct, W, stern=60, bow=962)
ship('pctc', 'cargo', 'Car carrier', 'Pure car and truck carrier (PCTC)', 'Car carriers',
     'A floating multi-storey car park. Up to 14 decks hold thousands of cars, driven on and off over a big stern ramp and a side ramp. The slab-sided hull is tall and light, so wind is a big issue when manoeuvring.',
     [['Capacity', 'up to about 10,800 cars on the largest'], ['Decks', 'up to 14, some of them hoistable'], ['Loading', 'stern quarter ramp and side ramp']],
     [('Rudder', 12, 84, 232, 28, 58, R),
      ('Propeller', 12, 116, 240, 32, 56, P),
      ('Stern quarter ramp', 8, 48, 88, 44, 150, 'A long, heavy ramp at the starboard quarter, angled so ships can berth at an ordinary quay. Here it is folded up against the stern for the voyage.'),
      ('Side ramp', 8, 760, 194, 44, 44, 'A smaller ramp in the ship’s side for quays without room at the stern, and for faster loading.'),
      ('Car decks', 3, 190, 90, 200, 154, 'Low, fixed decks stacked one above the other, each with lashing points in the floor to tie the cars down.'),
      ('Hoistable deck', 7, 400, 132, 160, 14, 'A deck panel that can be raised on wires to make room for high trucks, buses or machinery below.'),
      ('Internal ramp', 7, 596, 186, 96, 32, 'Fixed ramps between the decks, so the drivers can reach every deck from the stern ramp.'),
      ('Wheelhouse', 13, 826, 30, 108, 32, 'The bridge on top of the box-shaped hull, the only place with windows. It looks over the whole length of the ship.'),
      ('Funnel', 11, 116, 34, 32, 28, 'The exhaust pipes of the main engine and generators, led up through the decks.'),
      ('Free-fall lifeboat', 15, 62, 34, 58, 34, 'An enclosed lifeboat on a ramp at the stern. The crew strap in and the boat slides off and drops into the sea.'),
      ('Engine room', 11, 120, 246, 120, 40, 'The main engine and gearbox sit low in the stern, below the lowest car deck.'),
      ('Ventilation louvres', 7, 196, 64, 614, 16, 'Big fans change the air on the car decks many times an hour, to clear exhaust fumes when cars are driven on and off.'),
      ('Bulbous bow', 2, 940, 250, 50, 44, B),
      ('Bow thruster', 12, 888, 250, 24, 24, T)], pct)

# ---------------------------------------------------------------- LPG carrier
k, W = 'lpc', 232
d = 'M50 150 L940 150 Q962 176 966 200 Q968 222 956 244 Q984 256 962 280 Q926 292 866 290 L160 290 Q116 288 100 264 L56 240 Q42 210 50 150 Z'
domes = ''.join(f'<rect x="{x-9}" y="136" width="18" height="14" fill="#C9D3DA" {STK} stroke-width="1"></rect><rect x="{x-4}" y="128" width="8" height="8" fill="#C2412B" {STK} stroke-width=".8"></rect>' for x in (377, 561, 745))
lpc = masked(k, W, d, f'''
{hull(k, d, W, top='#1C3A4F', bottom='#7A2E1F')}
{cut(k, 280, 158, 560, 128)}
<rect x="280" y="268" width="560" height="18" fill="#7FA0B3"></rect>
<g stroke="#0B2233" stroke-opacity=".5"><line x1="280" y1="268" x2="840" y2="268"></line></g>
{pvessel(292, 168, 170, 98, '#D9D2C3')}{pvessel(476, 168, 170, 98, '#D9D2C3')}{pvessel(660, 168, 170, 98, '#D9D2C3')}
<g stroke="#4A5A66" stroke-width="3"><line x1="290" y1="140" x2="840" y2="140"></line></g>
<g stroke="#4A5A66" stroke-width="2">''' + ''.join(f'<line x1="{x}" y1="140" x2="{x}" y2="150"></line>' for x in range(300, 840, 40)) + f'''</g>
{domes}
{manifold(486, 118, 40, 32)}
<rect x="648" y="66" width="6" height="84" fill="#4A5A66" {STK} stroke-width=".8"></rect><path d="M644 66 h14 l-3 -8 h-8 Z" fill="#8E9CA5" {STK} stroke-width=".8"></path>
{crane(548, 110, 600, 84)}
<rect x="232" y="118" width="44" height="32" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
<g fill="#8E9CA5" {STK} stroke-width=".7"><rect x="238" y="126" width="14" height="10"></rect><rect x="256" y="126" width="14" height="10"></rect></g>
{funnel(196, 28, 32, 62)}
{house(116, 110, 62, 150, [92, 110, 128])}
<rect x="120" y="44" width="56" height="18" fill="#F3F0E8" {STK} stroke-width="1.5"></rect><rect x="124" y="48" width="48" height="7" fill="#0B2233"></rect>
<line x1="150" y1="44" x2="150" y2="22" stroke="#0B2233" stroke-width="2.4"></line>{radar(150, 26, 26)}
{cut(k, 120, 172, 130, 86)}
{diesel(128, 196, 76, 54, 'left')}{gearbox(208, 212, 14, 32)}
<line x1="128" y1="236" x2="100" y2="236" stroke="#4A5A66" stroke-width="4"></line>
{freefall2(78, 132, 44, -14)}
<path d="M56 150 L104 128" stroke="#4A5A66" stroke-width="2"></path>
{prop(132, 262)}{rudder(84, 240, 40)}
''')
lpc = sea(lpc, W, stern=58, bow=962)
ship('lpg', 'cargo', 'LPG carrier', 'Liquefied petroleum gas carrier', 'Gas carriers',
     'A gas tanker for propane and butane. Small LPG carriers keep the gas liquid under pressure in round steel tanks; larger ones cool it to about −45 °C. A reliquefaction plant on deck turns boil-off gas back into liquid.',
     [['Cargo', 'propane, butane, ammonia'], ['Kept liquid by', 'pressure (small ships) or cooling to −45 °C'], ['Tanks', 'independent, not part of the hull']],
     [('Rudder', 12, 84, 226, 28, 56, R),
      ('Propeller', 12, 116, 236, 32, 54, P),
      ('Pressure tank', 3, 292, 168, 170, 98, 'A round steel tank that keeps the gas liquid under pressure. It is not part of the hull: it rests on saddles and can move a little as it cools and warms.'),
      ('Tank dome', 9, 366, 126, 22, 24, 'The top of the tank sticking through the deck, with the valves, gauges and pump connections.'),
      ('Compressor house', 11, 230, 116, 48, 36, 'The reliquefaction plant: compressors suck off the gas that boils off in the tanks, cool it and send it back as liquid.'),
      ('Pipe rack', 9, 600, 134, 240, 12, 'Pipes for liquid, vapour and nitrogen running along the deck from the tanks to the manifold.'),
      ('Manifold', 9, 484, 116, 44, 36, 'The connections midships where the shore hoses or loading arms are coupled for loading and discharging.'),
      ('Vent mast', 15, 640, 56, 22, 94, 'A tall pipe that lets gas escape high above the deck if a safety valve opens, well away from people and sparks.'),
      ('Hose crane', 9, 540, 80, 66, 30, 'A small crane that lifts the cargo hoses to the manifold.'),
      ('Accommodation', 7, 108, 40, 126, 110, 'Cabins, galley and mess, with the wheelhouse on top. On gas carriers it is kept well aft of the cargo area.'),
      ('Engine room', 11, 120, 172, 130, 86, 'The main engine and generators, below the accommodation.'),
      ('Free-fall lifeboat', 15, 54, 114, 50, 36, 'An enclosed lifeboat on a ramp at the stern, launched by letting it slide and drop into the sea.'),
      ('Double bottom ballast tank', 7, 280, 266, 560, 20, 'Seawater ballast under the cargo tanks keeps the ship deep enough when it sails empty.'),
      ('Bulbous bow', 2, 940, 246, 50, 44, B)], lpc)

# ---------------------------------------------------------------- fast ferry catamaran
k, W = 'ffc', 246
d = 'M70 196 L900 196 Q950 198 972 220 Q960 240 930 262 L140 262 Q100 262 80 250 L70 196 Z'
ffc = masked(k, W, d, f'''
{hull(k, d, W, top='#E9E4D6', bottom='#2F5468', boot='#B8441A')}
<path d="M70 210 H966" stroke="#B8441A" stroke-width="5" clip-path="url(#hc{k})"></path>
{cut(k, 96, 214, 150, 40)}
{gearbox(101, 224, 16, 24)}{diesel(122, 218, 66, 32, 'right')}
<line x1="188" y1="238" x2="246" y2="238" stroke="#4A5A66" stroke-width="3"></line>
<path d="M140 196 L140 132 Q140 120 160 120 L790 120 Q846 124 880 160 L904 196 Z" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<path d="M150 140 H820 Q846 144 862 162 H150 Z" fill="#1C3A4F"></path>
<g stroke="#F3F0E8" stroke-width="1">''' + ''.join(f'<line x1="{x}" y1="140" x2="{x}" y2="162"></line>' for x in range(180, 840, 30)) + f'''</g>
<path d="M150 176 H880" stroke="#B8441A" stroke-width="3"></path>
<path d="M620 120 L640 94 L790 94 Q824 98 846 120 Z" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<path d="M650 100 H790 Q814 104 828 116 H640 Z" fill="#1C3A4F"></path>
<rect x="400" y="104" width="190" height="16" fill="#F3F0E8" {STK} stroke-width="1.2"></rect>
<g fill="#1C3A4F">''' + ''.join(f'<rect x="{x}" y="108" width="12" height="6"></rect>' for x in range(408, 586, 20)) + f'''</g>
<line x1="720" y1="94" x2="720" y2="58" stroke="#0B2233" stroke-width="2.4"></line>{radar(720, 62, 34)}{dome(744, 94, 7)}
<rect x="160" y="104" width="34" height="16" rx="2" fill="#E07B2A" {STK} stroke-width="1"></rect>
<g stroke="#F3F0E8" stroke-width="1"><line x1="166" y1="108" x2="188" y2="108"></line><line x1="166" y1="113" x2="188" y2="113"></line></g>
<g>''' + ''.join(f'<rect x="{x}" y="108" width="10" height="12" rx="4" fill="#F3F0E8" {STK} stroke-width=".8"></rect>' for x in (220, 234, 248, 262)) + f'''</g>
{waterjet(72, 238)}
<rect x="66" y="252" width="14" height="4" fill="#4A5A66"></rect>
<path d="M860 262 V276 M846 278 H874" stroke="#4A5A66" stroke-width="3" stroke-linecap="round"></path>
''')
ffc = sea(ffc, W, stern=40, bow=968)
ship('fastcat', 'pass', 'Fast ferry', 'High-speed catamaran ferry', 'Fast ferries',
     'A light aluminium ferry on two slender hulls that cruises at 35 to 40 knots. Waterjets instead of propellers push it, and a ride-control system with foils and interceptors damps the motion in waves.',
     [['Speed', '35 to 40 knots'], ['Hull', 'two slender aluminium hulls joined by a bridging deck'], ['Propulsion', 'high-speed diesels driving waterjets']],
     [('Waterjets', 12, 28, 230, 56, 28, 'Pumps that suck water in under the hull and blast it out at the stern. A steering bucket swings the jet sideways or reverses it.'),
      ('Demi-hull', 2, 260, 200, 560, 60, 'One of the two slender hulls. Two narrow hulls make far less wave than one wide hull, which allows the high speed.'),
      ('Engine room', 11, 118, 214, 74, 40, 'High-speed diesel engines, one in each hull, small and light for their power.'),
      ('Gearbox', 11, 98, 220, 22, 32, 'Reduces the engine speed to the speed of the waterjet pump.'),
      ('Passenger saloon', 3, 150, 136, 470, 30, 'Rows of aircraft-style seats with big windows. Passengers must stay seated at speed.'),
      ('Upper deck lounge', 3, 400, 102, 190, 18, 'A smaller lounge on the upper deck, often with a bar and better seats.'),
      ('Wheelhouse', 13, 622, 92, 222, 28, 'The bridge with a wide view forward. At 40 knots everything happens fast, so the controls are like an aircraft cockpit.'),
      ('Radar mast', 13, 700, 50, 54, 44, 'Radar scanner and antennas. Radar is vital when crossing busy shipping lanes at high speed.'),
      ('Marine evacuation system', 15, 158, 102, 38, 20, 'A packed inflatable slide and raft. In an emergency it unfolds down the ship’s side so passengers slide straight into the raft.'),
      ('Life rafts', 15, 216, 104, 60, 18, 'Inflatable life rafts in canisters that float free and open if the ship sinks.'),
      ('Ride control foil', 12, 842, 260, 36, 22, 'A T-shaped foil under each bow. It moves up and down automatically to damp the pitching in waves.'),
      ('Interceptors', 12, 62, 250, 22, 10, 'Thin plates that slide down at the stern to trim the ship and steady it at speed.')], ffc)

# ---------------------------------------------------------------- research vessel
k, W = 'rsv', 236
d = 'M40 176 L620 176 L620 150 L940 150 Q962 150 964 172 Q966 226 944 262 Q920 280 860 282 L160 282 Q112 280 98 258 L56 236 Q38 214 40 176 Z'
rosette = ('<g>' + '<rect x="328" y="292" width="26" height="30" rx="3" fill="none" stroke="#4A5A66" stroke-width="2"></rect>'
           + ''.join(f'<rect x="{x}" y="295" width="5" height="18" rx="2" fill="#8E9CA5" {STK} stroke-width=".6"></rect>' for x in (331, 337, 343, 349))
           + '<rect x="336" y="314" width="10" height="6" fill="#E2B13C"></rect></g>')
rsv = masked(k, W, d, f'''
{hull(k, d, W, top='#F3F0E8', bottom='#1C3A4F', boot='#B8441A')}
<path d="M40 190 H620 M620 166 H962" stroke="#1C3A4F" stroke-width="4" clip-path="url(#hc{k})"></path>
{cut(k, 120, 184, 110, 46)}{winch(124, 188, 96, 38, 2)}
{cut(k, 240, 196, 170, 74)}{genset(246, 214, 72, 44)}{genset(326, 214, 72, 44)}
{cut(k, 420, 180, 30, 102)}
<rect x="420" y="236" width="30" height="46" fill="#7FA0B3"></rect>
<path d="M420 236 q7 -3 15 0 t15 0" fill="none" stroke="#FFFFFF" stroke-width="1"></path>
{cut(k, 640, 156, 120, 40)}{console(648, 170, 30, 20)}{console(686, 170, 30, 20)}{console(724, 170, 30, 20)}
<rect x="508" y="282" width="26" height="30" fill="#4A5A66" {STK} stroke-width="1.2"></rect>
<g fill="#E2B13C"><circle cx="515" cy="305" r="3"></circle><circle cx="527" cy="305" r="3"></circle></g>
<ellipse cx="780" cy="284" rx="34" ry="7" fill="#8E9CA5" {STK} stroke-width="1"></ellipse>
{tbox(240, 140, 92, 36)}{windows(248, 328, [152])}
<path d="M70 176 L46 74 L60 72 L86 176 Z" fill="#E07B2A" {STK} stroke-width="1.5"></path>
<circle cx="50" cy="78" r="7" fill="#4A5A66" {STK} stroke-width="1"></circle>
<path d="M44 82 L30 240" stroke="#0B2233" stroke-width="1"></path>
<path d="M18 238 h22 l6 4 l-6 4 h-22 Z" fill="#E2B13C" {STK} stroke-width="1"></path>
<path d="M300 176 V108 H344" fill="none" stroke="#E07B2A" stroke-width="6"></path>
<path d="M300 176 V108 H344" fill="none" stroke="#0B2233" stroke-width="1" stroke-opacity=".4"></path>
<circle cx="344" cy="112" r="4" fill="#4A5A66"></circle>
<line x1="341" y1="114" x2="341" y2="292" stroke="#0B2233" stroke-width="1"></line>
{rosette}
{house(628, 216, 96, 150, [110, 128])}
{bridge(672, 66, 150, 30)}
<line x1="760" y1="62" x2="760" y2="16" stroke="#0B2233" stroke-width="2.6"></line>
<line x1="748" y1="24" x2="772" y2="24" stroke="#0B2233" stroke-width="2"></line>
{radar(760, 34, 34)}{dome(708, 62, 8)}
<g stroke="#0B2233" stroke-width="1"><line x1="772" y1="24" x2="780" y2="18"></line><circle cx="782" cy="16" r="2" fill="#F3F0E8"></circle><line x1="748" y1="24" x2="740" y2="18"></line><path d="M736 18 h8" stroke-width="2"></path></g>
{tunnel(910, 236)}
{prop(132, 262)}{rudder(84, 240, 40)}
''')
rsv = sea(rsv, W, stern=56, bow=962)
ship('research', 'work', 'Research vessel', 'Oceanographic research vessel', 'Research vessels',
     'A floating laboratory for scientists who study the sea, the seabed and the weather. It carries winches and gantries to lower instruments deep into the water, sonars to map the seabed, and labs where samples are examined at once.',
     [['Work', 'water sampling, seabed mapping, fisheries research'], ['Propulsion', 'quiet diesel-electric'], ['Crew', 'sailors plus up to about 30 scientists']],
     [('Rudder', 12, 84, 226, 28, 56, R),
      ('Propeller', 12, 116, 236, 32, 54, P),
      ('Stern A-frame', 9, 40, 66, 52, 110, 'A big hinged frame at the stern that swings heavy instruments, nets and coring tubes over the stern and into the sea.'),
      ('Towed sonar', 3, 14, 232, 36, 18, 'An instrument towed behind the ship on a long cable, for example a side-scan sonar that images the seabed.'),
      ('Side gantry', 9, 294, 102, 56, 74, 'A frame on the ship’s side that lowers instruments straight down, close to the hull.'),
      ('CTD rosette', 3, 326, 290, 30, 34, 'A frame of sampling bottles with sensors for conductivity (salt), temperature and depth. It closes the bottles at chosen depths on the way up.'),
      ('Winch room', 9, 120, 184, 110, 46, 'Winches with kilometres of cable for the A-frame and gantry, controlled to keep the instruments steady while the ship rolls.'),
      ('Wet lab', 3, 240, 140, 92, 36, 'A lab next to the working deck where wet samples are sorted, rinsed and stored straight from the sea.'),
      ('Dry lab', 3, 640, 156, 120, 40, 'A lab with computers and instruments for the measurements and data from sensors and sonars.'),
      ('Moon pool', 3, 420, 180, 30, 102, 'A shaft open to the sea through the bottom of the ship. Instruments can be lowered through it in rough weather.'),
      ('Drop keel', 3, 504, 276, 34, 40, 'A keel that is lowered below the hull, carrying sensors in quiet water away from the bubbles under the ship.'),
      ('Multibeam echosounder', 13, 744, 276, 72, 16, 'A sonar in a blister under the hull that sends a fan of sound beams to map a wide strip of the seabed.'),
      ('Engine room', 11, 240, 196, 170, 74, 'Generators make electricity for electric propulsion motors, which are quieter and disturb measurements less.'),
      ('Accommodation', 7, 620, 96, 104, 54, 'Cabins for the crew and the scientists, with a mess and a meeting room.'),
      ('Bridge', 13, 668, 60, 158, 36, 'Besides the usual controls it has a dynamic positioning system to hold the ship still over a sampling spot.'),
      ('Weather mast', 13, 732, 8, 56, 30, 'A mast with wind, temperature and humidity sensors, plus radar and antennas.'),
      ('Bow thruster', 12, 898, 224, 24, 24, T)], rsv)

# ---------------------------------------------------------------- wind turbine installation vessel
k, W = 'wti', 226
d = 'M60 150 L930 150 Q956 150 962 176 L962 232 Q958 260 930 268 L90 268 Q64 266 60 240 Z'


def leg(x):
    return (lattice(k, f'{x},4 {x+36},4 {x+36},270 {x},270')
            + f'<path d="M{x-8} 270 H{x+44} L{x+38} 292 H{x-2} Z" fill="#4A5A66" {STK} stroke-width="1.5"></path>')


blades = ''.join(f'<path d="M250 {y} Q330 {y-6} 600 {y+2} Q330 {y+8} 250 {y+6} Z" fill="#F3F0E8" {STK} stroke-width="1"></path>' for y in (110, 124, 138))
wti = masked(k, W, d, f'''
{leg(120)}{leg(820)}
{hull(k, d, W, top='#E2B13C', bottom='#1C3A4F', boot='#0B2233')}
{cut(k, 200, 180, 170, 70)}{genset(206, 196, 76, 44)}{genset(288, 196, 76, 44)}
<g fill="#4A5A66">''' + ''.join(f'<rect x="{x}" y="120" width="6" height="30"></rect>' for x in (262, 420, 560)) + f'''</g>
{blades}
<g>''' + ''.join(f'<rect x="{x}" y="58" width="24" height="92" fill="#F3F0E8" {STK} stroke-width="1.2"></rect><path d="M{x} 104 h24" stroke="#0B2233" stroke-width="1"></path>' for x in (630, 662)) + f'''</g>
<g>''' + ''.join(f'<rect x="{x}" y="124" width="50" height="26" rx="5" fill="#F3F0E8" {STK} stroke-width="1.2"></rect><circle cx="{x+50}" cy="137" r="6" fill="#8E9CA5" {STK} stroke-width="1"></circle>' for x in (700, 760)) + f'''</g>
{jackhouse(108, 116, 60, 34)}{jackhouse(808, 116, 60, 34)}
<rect x="96" y="86" width="84" height="30" fill="#E2B13C" {STK} stroke-width="1.5"></rect>
<rect x="160" y="90" width="16" height="10" fill="#1C3A4F"></rect>
<line x1="170" y1="96" x2="580" y2="14" stroke="#0B2233" stroke-width="9"></line>
<line x1="170" y1="96" x2="580" y2="14" stroke="#E2B13C" stroke-width="6"></line>
<g stroke="#0B2233" stroke-width=".8">''' + ''.join(f'<line x1="{170+i*41}" y1="{96-i*8.2-3}" x2="{170+(i+1)*41}" y2="{96-(i+1)*8.2+3}"></line>' for i in range(10)) + f'''</g>
<line x1="180" y1="78" x2="576" y2="12" stroke="#0B2233" stroke-width="1"></line>
<line x1="578" y1="16" x2="578" y2="60" stroke="#0B2233" stroke-width="1"></line><path d="M572 60 h12 l-3 8 h-6 Z" fill="#0B2233"></path>
{house(872, 76, 76, 150, [92, 110, 128])}
{bridge(872, 50, 76, 26)}
{lattice(k, '880,48 880,44 950,44 950,48')}
<rect x="868" y="36" width="108" height="6" fill="#4A5A66"></rect>
<path d="M878 42 L922 52 L966 42" fill="none" stroke="#4A5A66" stroke-width="2"></path>
<text x="914" y="34" fill="#E2B13C" font-family="Archivo, sans-serif" font-weight="800" font-size="11">H</text>
<g fill="#4A5A66" {STK} stroke-width="1"><rect x="176" y="268" width="8" height="10"></rect><rect x="256" y="268" width="8" height="10"></rect></g>
<g fill="#6F7F89" {STK} stroke-width="1"><rect x="166" y="278" width="28" height="12" rx="6"></rect><rect x="246" y="278" width="28" height="12" rx="6"></rect></g>
{prop(162, 284, .45)}{prop(242, 284, .45)}
{tunnel(930, 240, 8)}
''')
wti = sea(wti, W, stern=60, bow=962)
ship('wtiv', 'off', 'Wind turbine installer', 'Wind turbine installation vessel', 'Offshore wind',
     'A self-propelled jack-up ship that builds offshore wind farms. It sails to the site with towers, nacelles and blades on deck, lowers its four legs to the seabed and lifts itself clear of the waves. Then its giant crane sets the parts on the foundation.',
     [['Legs', 'four, up to about 100 m long'], ['Crane', 'wrapped around one leg, lifts over 1,000 t'], ['Carries', 'parts for several turbines per trip']],
     [('Jack-up leg', 4, 120, 4, 36, 266, 'A lattice leg that is lowered to the seabed. With all four legs down, the hull is jacked up out of the water to make a stable crane platform.'),
      ('Spud can', 4, 112, 268, 52, 26, 'The wide foot at the bottom of each leg that spreads the load on the seabed.'),
      ('Jacking system', 4, 806, 112, 64, 40, 'Racks on the legs and hydraulic or electric pinions in the jack house climb the hull up and down the legs.'),
      ('Leg-encircling crane', 9, 96, 10, 490, 100, 'The main crane, built around the aft leg to save deck space. It lifts tower sections, nacelles and blades high above the sea.'),
      ('Blades in rack', 3, 250, 104, 352, 44, 'Turbine blades over 100 m long, stacked in racks on deck for the voyage.'),
      ('Tower sections', 3, 626, 56, 62, 94, 'Steel tower sections, transported standing up and bolted on top of each other at the site.'),
      ('Nacelles', 3, 698, 120, 120, 32, 'The housing on top of the tower with the generator and the hub where the blades are fixed.'),
      ('Accommodation', 7, 866, 72, 88, 78, 'Cabins for the crew and turbine technicians, more than a hundred people on the largest ships.'),
      ('Helideck', 15, 866, 26, 112, 18, 'A landing deck for helicopters that fly technicians and supplies in and out.'),
      ('Azimuth thrusters', 12, 160, 268, 120, 24, 'Propellers that turn all the way round, for sailing and for holding position before the legs go down.'),
      ('Bow thruster', 12, 918, 228, 24, 24, T),
      ('Engine room', 11, 200, 180, 170, 70, 'Diesel generators supply the power for the thrusters, the jacking system and the crane.')], wti)

# ================================================================ SMALL CRAFT
# ---------------------------------------------------------------- pilot boat
k, W = 'plt', 236
d = 'M90 170 L560 170 Q800 166 950 132 L914 226 Q900 248 846 254 L170 262 Q120 262 100 250 L90 170 Z'   # straight stem, a hard chine and a deck that rises to the bow
plt = masked(k, W, d, f'''
{hull(k, d, W, top='#1C3A4F', bottom='#7A2E1F', boot='#E9E4D6')}
{cut(k, 170, 186, 250, 54)}{diesel(178, 192, 104, 42, 'left')}{diesel(296, 192, 104, 42, 'left')}
<line x1="178" y1="226" x2="150" y2="248" stroke="#4A5A66" stroke-width="4"></line>
<path d="M98 224 H560 Q780 222 930 182" fill="none" stroke="#F3F0E8" stroke-opacity=".5" stroke-width="2.4" clip-path="url(#hc{k})"></path>
<path d="M88 170 H560 Q800 166 950 132" fill="none" stroke="#0B2233" stroke-width="12" stroke-linecap="round"></path>
<path d="M88 168 H560 Q800 164 948 130" fill="none" stroke="#3B4650" stroke-width="5" stroke-linecap="round"></path>
<path d="M420 170 L420 96 Q420 86 432 86 L690 86 Q716 88 740 120 L760 170 Z" fill="#E07B2A" {STK} stroke-width="1.5"></path>
<path d="M432 100 H690 Q712 102 730 126 H432 Z" fill="#1C3A4F"></path>
<g stroke="#E07B2A" stroke-width="3">''' + ''.join(f'<line x1="{x}" y1="100" x2="{x}" y2="126"></line>' for x in range(480, 720, 50)) + f'''</g>
<text x="470" y="158" fill="#FFFFFF" font-family="Archivo, sans-serif" font-weight="800" font-size="26" letter-spacing="4">PILOT</text>
<rect x="440" y="82" width="250" height="5" fill="#4A5A66"></rect>
{rails(420, 690, 82, 10)}
<line x1="560" y1="72" x2="560" y2="36" stroke="#0B2233" stroke-width="2.6"></line>{radar(560, 44, 40)}
<path d="M560 36 h-14 M560 50 h14" stroke="#0B2233" stroke-width="1.6"></path>
<rect x="566" y="46" width="6" height="6" fill="#E2B13C"></rect>
{searchlight(668, 76)}
<path d="M764 144 H886 V146 L764 162 Z" fill="#B7A88C" {STK} stroke-width="1"></path>
{rails(764, 886, 144, 14)}
<path d="M70 196 H96 V204 H70 Z" fill="#8E9CA5" {STK} stroke-width="1"></path>
<g stroke="#E2B13C" stroke-width="1.2">''' + ''.join(f'<line x1="{x}" y1="204" x2="{x}" y2="232"></line>' for x in (74, 82, 90)) + ''.join(f'<line x1="72" y1="{y}" x2="92" y2="{y}"></line>' for y in (212, 220, 228)) + f'''</g>
{rails(100, 410, 170, 10)}
{prop(150, 252, .7)}{rudder(108, 238, 26)}
''')
plt = sea(plt, W, stern=86, bow=934)
ship('pilotboat', 'small', 'Pilot boat', 'Pilot boat', 'Pilot boats',
     'A fast, very seaworthy boat that brings the pilot out to a ship and takes another one home. It runs alongside the moving ship, and the pilot climbs over from the foredeck onto the pilot ladder.',
     [['Length', 'about 15 to 25 m'], ['Speed', 'about 25 knots'], ['Works in', 'any weather, day and night']],
     [('Propeller', 12, 136, 232, 30, 40, P),
      ('Rudder', 12, 106, 224, 28, 42, R),
      ('Fender collar', 7, 120, 160, 760, 18, 'A thick rubber fender all round the hull. The boat leans against the ship’s side while the pilot climbs over.'),
      ('Boarding platform', 3, 760, 140, 130, 24, 'A flat, non-slip foredeck where the pilot waits and steps onto the pilot ladder of the ship.'),
      ('Handrails', 15, 696, 140, 64, 22, 'Strong rails to hold on to on the way to the bow, also on the wheelhouse roof.'),
      ('Wheelhouse', 13, 430, 92, 306, 40, 'The helmsman steers from here with an all-round view, keeping the boat exactly alongside the moving ship.'),
      ('Searchlight', 13, 658, 66, 22, 18, 'A powerful light to see the pilot ladder and the ship’s side at night.'),
      ('Radar', 13, 534, 32, 52, 22, 'The radar for finding the ship in fog and darkness.'),
      ('Twin engines', 11, 170, 186, 250, 54, 'Two powerful diesels, so the boat can keep up with ships at full speed and still has power if one fails.'),
      ('PILOT marking', 6, 460, 128, 130, 36, 'Pilot boats must show the word PILOT in big letters, and at night a white light over a red one.'),
      ('Recovery platform', 15, 64, 192, 36, 44, 'A platform and ladder at the stern to pull someone out of the water if they fall in.')], plt)

# ---------------------------------------------------------------- SAR lifeboat
k, W = 'sar', 240
d = 'M70 180 L700 180 Q860 178 964 136 Q954 214 880 256 L150 266 Q100 264 84 248 Z'
sar = masked(k, W, d, f'''
{hull(k, d, W, top='#1C3A4F', bottom='#7A2E1F', boot='#E9E4D6')}
{cut(k, 190, 196, 180, 50)}{diesel(196, 202, 78, 40, 'left')}{diesel(284, 202, 78, 40, 'left')}
<path d="M742 178 Q766 146 836 144 Q910 142 958 136 Q860 176 742 178 Z" fill="#2F5468" {STK} stroke-width="1.4"></path>
<path d="M68 180 H700 Q860 178 962 136" fill="none" stroke="#0B2233" stroke-width="9" stroke-linecap="round"></path>
<path d="M380 180 L380 118 Q380 100 400 98 L660 96 Q700 98 720 130 L740 180 Z" fill="#E07B2A" {STK} stroke-width="1.5"></path>
<g fill="#1C3A4F"><circle cx="560" cy="150" r="6"></circle><circle cx="590" cy="150" r="6"></circle><circle cx="620" cy="150" r="6"></circle><circle cx="650" cy="150" r="6"></circle></g>
<path d="M470 110 H660 Q690 112 706 132 H470 Z" fill="#1C3A4F"></path>
<rect x="396" y="112" width="60" height="58" rx="4" fill="#F3F0E8" {STK} stroke-width="1"></rect><rect x="402" y="118" width="48" height="20" fill="#1C3A4F"></rect>
<path d="M500 96 L520 74 H640 L650 96 Z" fill="#E07B2A" {STK} stroke-width="1.2"></path>
<path d="M600 74 L624 64" stroke="#7FA9C0" stroke-width="3"></path>
<line x1="560" y1="74" x2="560" y2="34" stroke="#0B2233" stroke-width="2.6"></line>{radar(560, 46, 34)}
<path d="M548 38 h24" stroke="#0B2233" stroke-width="1.6"></path>
<rect x="556" y="26" width="8" height="8" rx="2" fill="#3F7FD0" {STK} stroke-width=".8"></rect>
{searchlight(530, 68)}
{rails(160, 372, 180, 12)}
<rect x="250" y="168" width="40" height="12" fill="#0B2233" fill-opacity=".55"></rect>
<g stroke="#E2B13C" stroke-width="1">''' + ''.join(f'<line x1="{x}" y1="180" x2="{x}" y2="208"></line>' for x in (254, 262, 270, 278, 286)) + ''.join(f'<line x1="250" y1="{y}" x2="290" y2="{y}"></line>' for y in (188, 196, 204)) + f'''</g>
<rect x="176" y="164" width="10" height="16" fill="#3B4650" {STK} stroke-width=".8"></rect><rect x="172" y="162" width="18" height="4" fill="#3B4650"></rect>
{waterjet(84, 240, .9)}
''')
sar = sea(sar, W, stern=50, bow=954)
ship('sarboat', 'small', 'Rescue lifeboat', 'All-weather search and rescue lifeboat', 'Rescue boats',
     'A rescue boat that goes out when everyone else comes in. It is built to survive breaking seas: if it capsizes, it rights itself in seconds. Volunteer crews launch it day and night to help ships, yachts and people in the water.',
     [['Self-righting', 'comes upright again after capsizing'], ['Speed', 'about 25 knots'], ['Crew', 'about 6, often volunteers']],
     [('Waterjets', 12, 40, 232, 52, 26, 'Waterjets have no propeller sticking out, so they are safe close to people in the water and work in very shallow water.'),
      ('Twin engines', 11, 190, 196, 180, 50, 'Two diesels: if one fails or takes in water, the other brings the boat and the survivors home.'),
      ('Self-righting wheelhouse', 2, 470, 96, 270, 84, 'A watertight superstructure with a lot of buoyancy high up. If the boat rolls over, it comes upright again by itself.'),
      ('Survivors’ cabin', 15, 540, 140, 124, 22, 'A cabin with seats and a stretcher where rescued people are kept warm and given first aid.'),
      ('Recovery deck', 15, 240, 160, 60, 52, 'A low deck with a door and a net in the side, to pull people out of the water close to the surface.'),
      ('Flying bridge', 13, 500, 64, 154, 32, 'An open steering position on top, for a clear view when searching or coming alongside.'),
      ('Searchlight', 13, 520, 58, 22, 18, 'A powerful light for searching the water at night.'),
      ('Radar and antennas', 13, 540, 36, 40, 20, 'Radar, radio antennas and a direction finder that points to a distress radio signal.'),
      ('Blue flashing light', 6, 550, 20, 20, 16, 'Shows that the lifeboat is on a rescue mission.'),
      ('Towing post', 10, 168, 158, 26, 22, 'A strong post on the aft deck to tow a disabled boat to port.'),
      ('Fender', 7, 700, 172, 180, 16, 'A heavy rubbing band along the hull for going alongside other boats in a swell.')], sar)

# ---------------------------------------------------------------- motor yacht
k, W = 'myt', 246
d = 'M60 172 L840 172 Q920 168 966 140 Q950 214 880 254 L190 262 Q120 262 100 250 L60 230 Z'
myt = masked(k, W, d, f'''
{hull(k, d, W, top='#F3F0E8', bottom='#1C3A4F', boot='#B8441A')}
<path d="M600 214 Q780 200 940 168 M620 228 Q790 214 920 190" fill="none" stroke="#0B2233" stroke-opacity=".35" stroke-width="1.4" clip-path="url(#hc{k})"></path>
<g fill="#1C3A4F"><rect x="380" y="192" width="70" height="8" rx="4"></rect><rect x="460" y="192" width="40" height="8" rx="4"></rect><rect x="510" y="192" width="40" height="8" rx="4"></rect></g>
{cut(k, 140, 186, 170, 54)}{diesel(148, 194, 72, 40, 'left')}{diesel(228, 194, 72, 40, 'left')}
<line x1="148" y1="230" x2="196" y2="262" stroke="#4A5A66" stroke-width="3"></line>
<rect x="36" y="226" width="30" height="6" fill="#B7A88C" {STK} stroke-width="1"></rect>
<rect x="62" y="186" width="70" height="36" fill="none" stroke="#F3F0E8" stroke-width="1.4" stroke-dasharray="5 3"></rect>
<path d="M70 210 L120 210 L126 202 L76 202 Z" fill="#E07B2A" {STK} stroke-width=".8"></path>
<path d="M250 172 L250 120 H660 Q700 124 730 172 Z" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<path d="M262 130 H650 Q680 134 700 160 H262 Z" fill="#1C3A4F"></path>
<path d="M330 120 V96 H600 L620 120" fill="#F3F0E8" {STK} stroke-width="1.5"></path>
<path d="M300 70 H600" stroke="#F3F0E8" stroke-width="6"></path><path d="M300 70 H600" stroke="#0B2233" stroke-width="1"></path>
<g stroke="#4A5A66" stroke-width="2"><line x1="330" y1="72" x2="330" y2="96"></line><line x1="590" y1="72" x2="590" y2="96"></line></g>
<path d="M530 96 L540 80 H580 L588 96 Z" fill="#7FA9C0" {STK} stroke-width=".8"></path>
<path d="M420 70 L430 40 H470 L480 70" fill="none" stroke="#F3F0E8" stroke-width="5"></path><path d="M420 70 L430 40 H470 L480 70" fill="none" stroke="#0B2233" stroke-width="1"></path>
{radar(450, 32, 32)}{dome(474, 40, 6)}
<rect x="720" y="160" width="90" height="10" rx="4" fill="#B7A88C" {STK} stroke-width="1"></rect>
{rails(740, 930, 168, 10)}
{anchor(912, 176)}
{tunnel(880, 226, 7)}
{prop(200, 268, .55)}{rudder(150, 254, 22)}
''')
myt = sea(myt, W, stern=40, bow=950)
ship('motoryacht', 'small', 'Motor yacht', 'Motor yacht with flybridge', 'Yachts',
     'A private motor yacht for cruising in comfort. Big windows, a saloon and cabins make it a floating holiday home. A planing or semi-planing hull lets it run fast when the owner is in a hurry.',
     [['Length', 'about 15 to 40 m'], ['Speed', '20 to 30 knots'], ['Hull', 'GRP or aluminium, semi-planing']],
     [('Propeller', 12, 186, 252, 30, 32, P),
      ('Rudder', 12, 148, 240, 28, 40, R),
      ('Flybridge', 3, 326, 64, 280, 34, 'An open upper deck with a second steering position under a hardtop, with the best view and the sun.'),
      ('Main saloon', 3, 256, 122, 300, 50, 'The living room with sofas, dining table and big windows all round.'),
      ('Lower helm', 13, 560, 122, 160, 50, 'The inside steering position at the front of the saloon, for bad weather.'),
      ('Owner’s cabin', 3, 376, 186, 180, 18, 'The main cabin in the hull, lit by long windows in the topsides.'),
      ('Engine room', 11, 140, 186, 170, 54, 'Two diesels under the aft deck, each driving its own propeller through a long inclined shaft.'),
      ('Radar arch', 13, 418, 24, 70, 48, 'An arch over the flybridge carrying the radar, antennas and lights.'),
      ('Bow thruster', 12, 868, 214, 24, 24, T),
      ('Tender garage', 8, 60, 184, 74, 40, 'A garage in the stern for a small motorboat or jet ski, launched through a door in the transom.'),
      ('Swim platform', 3, 30, 220, 40, 14, 'A low platform at the stern to swim from and to step into the tender.'),
      ('Anchor', 10, 900, 168, 24, 32, 'The anchor in its bow roller, lowered by an electric windlass.'),
      ('Spray rails', 2, 620, 196, 300, 36, 'Narrow strips along the bow that throw the spray sideways, keeping the boat drier and helping it plane.'),
      ('Sun deck', 3, 716, 152, 100, 20, 'Cushions on the foredeck for sunbathing.')], myt)

# ---------------------------------------------------------------- fireboat
k, W = 'fib', 240


def spray(x, y, dx, h):
    return (f'<path d="M{x} {y} Q{x+dx*.5} {y-h} {x+dx} {y+60}" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity=".85" stroke-dasharray="14 6"></path>'
            f'<path d="M{x} {y} Q{x+dx*.5} {y-h} {x+dx} {y+60}" fill="none" stroke="#BFE0EE" stroke-width="2" stroke-linecap="round"></path>')


d = 'M70 176 L800 176 Q900 174 954 144 Q962 200 930 242 Q918 256 886 257 L160 262 Q110 262 92 248 Z'
fib = masked(k, W, d, f'''
{hull(k, d, W, top='#B8241A', bottom='#1C3A4F', boot='#E9E4D6')}
{cut(k, 150, 190, 300, 56)}
{diesel(156, 196, 70, 42, 'right')}{gearbox(230, 204, 14, 28)}{pump(250, 196, 40, 46)}
{fueltank(304, 198, 60, 40, '#E2B13C', .7)}
{diesel(370, 196, 70, 42, 'left')}
<g fill="#0B2233" fill-opacity=".45">''' + ''.join(f'<rect x="{x}" y="252" width="5" height="8"></rect>' for x in range(256, 296, 8)) + f'''</g>
<rect x="380" y="110" width="300" height="66" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>{windows(392, 672, [134, 152])}
{bridge(460, 80, 200, 30)}
<g fill="#7FB8D9">''' + ''.join(f'<circle cx="{x}" cy="108" r="2"></circle>' for x in range(386, 680, 20)) + f'''</g>
<path d="M290 176 L300 70 H330 L340 176" fill="#B8241A" {STK} stroke-width="1.5"></path>
<g stroke="#F3F0E8" stroke-width="1"><line x1="296" y1="130" x2="334" y2="130"></line><line x1="298" y1="100" x2="332" y2="100"></line></g>
<rect x="292" y="62" width="46" height="8" fill="#4A5A66"></rect>
<path d="M314 62 V50 L344 40 L346 46 L320 56" fill="#C9A34E" {STK} stroke-width="1"></path>
{spray(346, 42, 380, 70)}
<path d="M800 176 V160 L822 150 L825 156 L806 164" fill="#C9A34E" {STK} stroke-width="1"></path>
<rect x="794" y="170" width="16" height="6" fill="#4A5A66"></rect>
<path d="M716 176 L728 163 Q880 162 955 134 L954 145 Q900 174 800 176 Z" fill="#B8241A" {STK} stroke-width="1.4"></path>
{spray(824, 152, 150, 40)}
<g fill="#E2B13C" {STK} stroke-width=".8"><rect x="200" y="166" width="8" height="10"></rect><rect x="216" y="166" width="8" height="10"></rect><rect x="720" y="166" width="8" height="10"></rect></g>
{searchlight(640, 74)}
<line x1="560" y1="76" x2="560" y2="40" stroke="#0B2233" stroke-width="2.6"></line>{radar(560, 50, 34)}
{rails(80, 280, 176, 10)}
{prop(150, 254, .7)}{rudder(104, 238, 26)}
''')
fib = sea(fib, W, stern=70, bow=952)
ship('fireboat', 'small', 'Fireboat', 'Harbour fireboat', 'Fireboats',
     'A floating fire engine for ports and rivers. Its engines drive big pumps that suck up seawater and shoot it through monitors high over a burning ship or quay. A water curtain protects the boat itself from the heat.',
     [['Pumps', 'several thousand m³ of water an hour'], ['Throw', 'over 100 m from the tower monitor'], ['Water supply', 'unlimited: it pumps the sea']],
     [('Tower monitor', 15, 286, 36, 60, 140, 'A water cannon on a tall tower, aimed by remote control to throw water high over a ship’s side or into a warehouse.'),
      ('Bow monitor', 15, 790, 140, 40, 36, 'A smaller water cannon on the foredeck for close work.'),
      ('Fire pump', 15, 248, 194, 44, 50, 'A big centrifugal pump driven by the main engine, pushing seawater to the monitors at high pressure.'),
      ('Engines', 11, 154, 194, 290, 46, 'Diesels that drive both the propellers and the fire pumps, through a gearbox with a clutch.'),
      ('Sea chest', 11, 250, 248, 50, 14, 'A grated opening in the bottom where the pumps take in seawater.'),
      ('Foam tank', 15, 302, 196, 64, 44, 'Foam concentrate is mixed into the water for oil and chemical fires, smothering the flames.'),
      ('Water curtain', 15, 380, 100, 300, 14, 'Sprinkler nozzles all round the superstructure that cover the boat in a curtain of water against the heat.'),
      ('Hydrants', 15, 196, 160, 36, 20, 'Outlets on deck where fire hoses can be coupled to fight fires ashore.'),
      ('Propeller', 12, 136, 234, 30, 40, P),
      ('Rudder', 12, 102, 224, 28, 42, R),
      ('Wheelhouse', 13, 456, 74, 208, 36, 'The control position, where the master steers and also controls the monitors and pumps.'),
      ('Searchlight', 13, 630, 64, 22, 18, 'A strong light for working at night, often in thick smoke.')], fib)

# ---------------------------------------------------------------- push boat with barge
k, W = 'psh', 240
d = 'M60 200 L470 200 L470 262 L110 262 Q80 260 70 240 Z M500 196 L1000 196 L1000 266 L520 266 Q500 264 496 246 Z'
psh = masked(k, W, d, f'''
{hull(k, d, W, top='#1C3A4F', bottom='#7A2E1F', boot='#E9E4D6')}
<path d="M500 196 H1000 V214 H500 Z" fill="#3B4650"></path>
<path d="M520 196 Q600 150 720 164 Q820 140 920 160 Q970 168 1000 172 V196 Z" fill="#2B2A28" {STK} stroke-width="1"></path>
<path d="M560 186 Q640 168 700 176 M760 172 Q840 158 900 172" fill="none" stroke="#5A5650" stroke-width="2"></path>
<rect x="500" y="190" width="500" height="8" fill="#4A5A66" {STK} stroke-width="1"></rect>
<rect x="472" y="164" width="24" height="86" rx="3" fill="#0B2233"></rect>
<g stroke="#3B4650" stroke-width="2">''' + ''.join(f'<line x1="474" y1="{y}" x2="494" y2="{y}"></line>' for y in range(172, 248, 10)) + f'''</g>
{winch(416, 182, 50, 18, 1)}
<path d="M440 184 L560 190 M440 186 L620 192" stroke="#0B2233" stroke-width="1.2"></path>
{cut(k, 120, 208, 200, 46)}{diesel(126, 212, 80, 38, 'left')}{diesel(214, 212, 80, 38, 'left')}
<rect x="150" y="152" width="150" height="48" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>{windows(160, 296, [166, 182])}
<rect x="320" y="96" width="16" height="104" fill="#8E9CA5" {STK} stroke-width="1"></rect>
<g stroke="#4A5A66" stroke-width="1"><line x1="320" y1="120" x2="336" y2="120"></line><line x1="320" y1="150" x2="336" y2="150"></line><line x1="320" y1="180" x2="336" y2="180"></line></g>
{bridge(270, 60, 120, 36)}
<path d="M330 56 L346 24" stroke="#0B2233" stroke-width="2.4"></path>{radar(346, 26, 30)}
{rails(70, 140, 200, 10)}
<g>{prop(130, 252, .55)}</g>
{rudder(84, 238, 24)}{rudder(156, 238, 20)}
<path d="M110 242 Q130 228 152 242" fill="none" stroke="#0B2233" stroke-width="1.5" stroke-dasharray="3 2"></path>
''')
psh = sea(psh, W, stern=56)
ship('pushboat', 'small', 'Push boat', 'Inland push boat with barge', 'Inland shipping',
     'A river tug that pushes instead of pulls. One push boat can move a convoy of up to six barges with coal, ore or containers along the big rivers. The barges are lashed tightly to its square bow, so the whole convoy steers like one ship.',
     [['Pushes', 'up to six barges, over 10,000 t'], ['Draught', 'shallow, for rivers'], ['Steering', 'steering rudders plus flanking rudders']],
     [('Push knees', 10, 470, 160, 28, 92, 'Tall, padded pushing posts on the square bow that rest against the stern of the barge.'),
      ('Coupling winches', 10, 412, 172, 58, 28, 'Winches that pull the coupling wires tight, so the barges and the push boat cannot move against each other.'),
      ('Lifting wheelhouse', 13, 266, 54, 128, 44, 'The wheelhouse sits on a hydraulic column. It goes up to see over the barges and down to pass under low bridges.'),
      ('Lifting column', 7, 318, 96, 20, 104, 'The hydraulic column that raises and lowers the wheelhouse.'),
      ('Radar', 13, 328, 16, 36, 20, 'Radar for sailing at night and in fog. The mast folds down for low bridges.'),
      ('Flanking rudders', 12, 150, 226, 30, 40, 'Rudders in front of the propellers. They steer the stream going backwards, so the convoy can be steered while slowing down.'),
      ('Steering rudders', 12, 82, 226, 30, 40, 'Rudders behind the propellers for normal steering ahead.'),
      ('Propellers in tunnels', 12, 112, 236, 40, 30, 'Propellers set in tunnels in the flat bottom, so they can be large while the boat stays shallow.'),
      ('Engines', 11, 120, 208, 200, 46, 'Two or three diesels, one for each propeller.'),
      ('Accommodation', 7, 150, 152, 150, 48, 'Cabins and galley. The crew often lives on board for weeks.'),
      ('Barge', 3, 520, 196, 470, 70, 'A box-shaped hull with no engine, pushed by the push boat. Barges are coupled together in a convoy.'),
      ('Cargo of coal', 3, 560, 150, 420, 42, 'Bulk cargo such as coal, ore or sand, carried in open barges.')], psh)


def js():
    out = []
    for sid, group, label, title, kicker, intro, facts, parts in ENTRIES:
        lst = [p[0] for p in parts]
        sp = []
        for i, p in enumerate(parts):
            name, ch, x, y, w, h, purpose = p[:7]
            pur = purpose if purpose in ('RUDDER', 'PROP', 'BULB', 'BOWT') else json.dumps(purpose, ensure_ascii=False)
            sp.append(f'[{i+1},{ch},{x},{y},{w},{h},{pur}' + (f',{json.dumps(p[7])}' if len(p) > 7 else '') + ']')
        out.append(f"{{ id: '{sid}', group: '{group}', label: {json.dumps(label, ensure_ascii=False)}, title: {json.dumps(title, ensure_ascii=False)}, kicker: {json.dumps(kicker, ensure_ascii=False)},\n"
                   f"  intro: {json.dumps(intro, ensure_ascii=False)},\n  facts: {json.dumps(facts, ensure_ascii=False)},\n  list: {json.dumps(lst, ensure_ascii=False)},\n"
                   f"  spots: [\n  " + ',\n  '.join(sp) + "] }")
    return ',\n' + ',\n'.join(out)


if __name__ == '__main__':
    json.dump({'svgs': SVGS, 'js': js()}, open(os.path.join(_HERE, 'out', 'more.json'), 'w'))
    print({k: len(v) for k, v in SVGS.items()})
