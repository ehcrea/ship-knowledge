"""Detailed part sketches for the ship drawings. Each function draws into a box (x, y, w, h)
in the 1000x340 drawing and returns an SVG string."""

S = 'stroke="#0B2233"'


def _f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def g(inner, extra=''):
    return f'<g {extra}>{inner}</g>'


def diesel(x, y, w, h, shaft='left'):
    """Diesel engine side view: bedplate, crankcase with doors, cylinder heads, exhaust manifold,
    turbocharger at the free end and flywheel at the shaft end."""
    n = max(3, int(w / 15))
    cw = w * 0.84 / n
    out = [
        f'<rect x="{_f(x)}" y="{_f(y+h*.84)}" width="{_f(w)}" height="{_f(h*.16)}" fill="#4A5A66" {S} stroke-width="1"></rect>',
        f'<rect x="{_f(x+w*.04)}" y="{_f(y+h*.52)}" width="{_f(w*.92)}" height="{_f(h*.32)}" rx="2" fill="#8E9CA5" {S} stroke-width="1.2"></rect>',
        f'<rect x="{_f(x+w*.08)}" y="{_f(y+h*.26)}" width="{_f(w*.84)}" height="{_f(h*.27)}" fill="#A9B5BD" {S} stroke-width="1.2"></rect>',
    ]
    for i in range(n):
        cx = x + w * .08 + i * cw
        out.append(f'<rect x="{_f(cx+cw*.12)}" y="{_f(y+h*.13)}" width="{_f(cw*.76)}" height="{_f(h*.14)}" rx="1.5" fill="#C6BFAF" {S} stroke-width="1"></rect>')
        out.append(f'<rect x="{_f(cx+cw*.25)}" y="{_f(y+h*.6)}" width="{_f(cw*.5)}" height="{_f(h*.15)}" rx="2" fill="#6F7F89"></rect>')
    out.append(f'<rect x="{_f(x+w*.1)}" y="{_f(y+h*.04)}" width="{_f(w*.72)}" height="{_f(h*.08)}" rx="2" fill="#D9D2C3" {S} stroke-width="1"></rect>')
    tx = x + w * .9 if shaft == 'left' else x + w * .1
    r = max(4, min(w, h) * .14)
    out.append(f'<circle cx="{_f(tx)}" cy="{_f(y+h*.14)}" r="{_f(r)}" fill="#C6BFAF" {S} stroke-width="1.2"></circle>')
    out.append(f'<path d="M{_f(tx)} {_f(y+h*.14)} m{_f(-r*.5)} 0 a{_f(r*.5)} {_f(r*.5)} 0 1 1 {_f(r*.5)} {_f(r*.5)}" fill="none" stroke="#4A5A66" stroke-width="1.2"></path>')
    fx = x - w * .05 if shaft == 'left' else x + w * .99
    out.append(f'<rect x="{_f(fx)}" y="{_f(y+h*.34)}" width="{_f(w*.06)}" height="{_f(h*.56)}" rx="2" fill="#4A5A66" {S} stroke-width="1"></rect>')
    return '<g>' + ''.join(out) + '</g>'


def gearbox(x, y, w, h):
    r1, r2 = h * .3, h * .2
    return ('<g>'
            f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(min(w,h)*.2)}" fill="#8E9CA5" {S} stroke-width="1.2"></rect>'
            f'<circle cx="{_f(x+w*.5)}" cy="{_f(y+h*.34)}" r="{_f(r2)}" fill="#C6BFAF" stroke="#4A5A66" stroke-width="2" stroke-dasharray="2 2"></circle>'
            f'<circle cx="{_f(x+w*.5)}" cy="{_f(y+h*.66)}" r="{_f(r1)}" fill="#C6BFAF" stroke="#4A5A66" stroke-width="2" stroke-dasharray="2 2"></circle>'
            f'<circle cx="{_f(x+w*.5)}" cy="{_f(y+h*.66)}" r="2.5" fill="#0B2233"></circle></g>')


def alternator(x, y, w, h):
    fins = ''.join(f'<line x1="{_f(x+w*i/7)}" y1="{_f(y+h*.15)}" x2="{_f(x+w*i/7)}" y2="{_f(y+h*.85)}" stroke="#4A5A66" stroke-width="1"></line>' for i in range(1, 7))
    return (f'<g><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(h*.3)}" fill="#7FA9C0" {S} stroke-width="1.2"></rect>{fins}'
            f'<rect x="{_f(x+w*.3)}" y="{_f(y-h*.22)}" width="{_f(w*.4)}" height="{_f(h*.24)}" fill="#4A5A66"></rect></g>')


def genset(x, y, w, h):
    """Diesel generator set: engine and alternator on one skid."""
    return ('<g>' + diesel(x, y, w * .6, h * .92, shaft='right')
            + alternator(x + w * .64, y + h * .3, w * .34, h * .52)
            + f'<rect x="{_f(x)}" y="{_f(y+h*.9)}" width="{_f(w)}" height="{_f(h*.1)}" fill="#4A5A66"></rect></g>')


def gas_turbine(x, y, w, h):
    """Marine gas turbine: intake bell, compressor, combustor, turbine and exhaust collector."""
    cy = y + h * .55
    ribs = ''.join(f'<line x1="{_f(x+w*t)}" y1="{_f(cy-h*.26)}" x2="{_f(x+w*t)}" y2="{_f(cy+h*.26)}" stroke="#4A5A66" stroke-width="1"></line>' for t in (.3, .36, .42, .48))
    return ('<g>'
            f'<path d="M{_f(x)} {_f(cy-h*.4)} Q{_f(x+w*.12)} {_f(cy-h*.2)} {_f(x+w*.18)} {_f(cy-h*.2)} L{_f(x+w*.18)} {_f(cy+h*.2)} Q{_f(x+w*.12)} {_f(cy+h*.2)} {_f(x)} {_f(cy+h*.4)} Z" fill="#D9D2C3" {S} stroke-width="1.2"></path>'
            f'<path d="M{_f(x+w*.18)} {_f(cy-h*.28)} L{_f(x+w*.56)} {_f(cy-h*.22)} L{_f(x+w*.78)} {_f(cy-h*.3)} L{_f(x+w*.78)} {_f(cy+h*.3)} L{_f(x+w*.56)} {_f(cy+h*.22)} L{_f(x+w*.18)} {_f(cy+h*.28)} Z" fill="#C6BFAF" {S} stroke-width="1.2"></path>'
            f'{ribs}'
            f'<rect x="{_f(x+w*.56)}" y="{_f(cy-h*.14)}" width="{_f(w*.14)}" height="{_f(h*.28)}" fill="#E07B2A" opacity=".7"></rect>'
            f'<path d="M{_f(x+w*.78)} {_f(cy-h*.34)} L{_f(x+w)} {_f(cy-h*.34)} L{_f(x+w)} {_f(y)} L{_f(x+w*.86)} {_f(y)} L{_f(x+w*.86)} {_f(cy-h*.34)}" fill="#8E9CA5" {S} stroke-width="1.2"></path>'
            f'<rect x="{_f(x+w*.78)}" y="{_f(cy-h*.34)}" width="{_f(w*.22)}" height="{_f(h*.68)}" rx="3" fill="#8E9CA5" {S} stroke-width="1.2"></rect>'
            f'<line x1="{_f(x+w*.05)}" y1="{_f(cy)}" x2="{_f(x+w*.78)}" y2="{_f(cy)}" stroke="#4A5A66" stroke-width="1.5" stroke-dasharray="3 3"></line></g>')


def pump(x, y, w, h):
    """Centrifugal pump: volute casing with outlet, motor standing on top."""
    r = min(w * .42, h * .3)
    cx, cy = x + w * .45, y + h - r - 1
    return ('<g>'
            f'<rect x="{_f(cx-w*.2)}" y="{_f(y)}" width="{_f(w*.4)}" height="{_f(h-2*r-4)}" rx="3" fill="#7FA9C0" {S} stroke-width="1.2"></rect>'
            + ''.join(f'<line x1="{_f(cx-w*.2+w*.4*i/5)}" y1="{_f(y+3)}" x2="{_f(cx-w*.2+w*.4*i/5)}" y2="{_f(y+h-2*r-7)}" stroke="#4A5A66" stroke-width=".8"></line>' for i in range(1, 5))
            + f'<rect x="{_f(cx-3)}" y="{_f(y+h-2*r-4)}" width="6" height="6" fill="#4A5A66"></rect>'
            f'<path d="M{_f(cx+r)} {_f(cy)} A{_f(r)} {_f(r)} 0 1 1 {_f(cx)} {_f(cy-r)} L{_f(x+w)} {_f(cy-r)} L{_f(x+w)} {_f(cy-r*.3)} L{_f(cx+r)} {_f(cy-r*.3)} Z" fill="#8E9CA5" {S} stroke-width="1.2"></path>'
            f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r*.35)}" fill="#0B2233"></circle></g>')


def winch(x, y, w, h, drums=2, wire='#4A5A66'):
    """Winch: side frames, drums with wire wraps, flanges and drive motor."""
    out = [f'<rect x="{_f(x)}" y="{_f(y+h*.86)}" width="{_f(w)}" height="{_f(h*.14)}" fill="#4A5A66"></rect>']
    mw = w * .18
    dw = (w - mw) / drums
    for i in range(drums):
        dx = x + i * dw
        out.append(f'<rect x="{_f(dx+dw*.12)}" y="{_f(y+h*.2)}" width="{_f(dw*.76)}" height="{_f(h*.62)}" fill="#C9A34E" {S} stroke-width="1"></rect>')
        out.append(''.join(f'<line x1="{_f(dx+dw*.12)}" y1="{_f(y+h*(.26+.1*j))}" x2="{_f(dx+dw*.88)}" y2="{_f(y+h*(.3+.1*j))}" stroke="{wire}" stroke-width="1.4"></line>' for j in range(5)))
        for fx in (dx + dw * .06, dx + dw * .88):
            out.append(f'<rect x="{_f(fx)}" y="{_f(y+h*.08)}" width="{_f(dw*.06)}" height="{_f(h*.82)}" fill="#4A5A66" {S} stroke-width=".8"></rect>')
    out.append(f'<rect x="{_f(x+w-mw)}" y="{_f(y+h*.3)}" width="{_f(mw)}" height="{_f(h*.56)}" rx="3" fill="#7FA9C0" {S} stroke-width="1"></rect>')
    return '<g>' + ''.join(out) + '</g>'


def pvessel(x, y, w, h, fill='#D9D2C3', saddles=True):
    """Horizontal pressure vessel with dished ends, nozzles and saddles."""
    out = [f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h*.8)}" rx="{_f(h*.4)}" fill="{fill}" {S} stroke-width="1.2"></rect>',
           f'<line x1="{_f(x+h*.4)}" y1="{_f(y)}" x2="{_f(x+h*.4)}" y2="{_f(y+h*.8)}" stroke="#4A5A66" stroke-width=".8"></line>',
           f'<line x1="{_f(x+w-h*.4)}" y1="{_f(y)}" x2="{_f(x+w-h*.4)}" y2="{_f(y+h*.8)}" stroke="#4A5A66" stroke-width=".8"></line>',
           f'<rect x="{_f(x+w*.3)}" y="{_f(y-h*.14)}" width="{_f(max(3,w*.05))}" height="{_f(h*.16)}" fill="#4A5A66"></rect>',
           f'<rect x="{_f(x+w*.62)}" y="{_f(y-h*.14)}" width="{_f(max(3,w*.05))}" height="{_f(h*.16)}" fill="#4A5A66"></rect>']
    if saddles:
        out += [f'<path d="M{_f(x+w*.18)} {_f(y+h*.72)} L{_f(x+w*.14)} {_f(y+h)} L{_f(x+w*.3)} {_f(y+h)} L{_f(x+w*.26)} {_f(y+h*.72)} Z" fill="#4A5A66"></path>',
                f'<path d="M{_f(x+w*.74)} {_f(y+h*.72)} L{_f(x+w*.7)} {_f(y+h)} L{_f(x+w*.86)} {_f(y+h)} L{_f(x+w*.82)} {_f(y+h*.72)} Z" fill="#4A5A66"></path>']
    return '<g>' + ''.join(out) + '</g>'


def column(x, y, w, h, fill='#D9D2C3'):
    """Vertical process column / scrubber."""
    return ('<g>'
            f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(w*.5)}" fill="{fill}" {S} stroke-width="1.2"></rect>'
            + ''.join(f'<line x1="{_f(x)}" y1="{_f(y+h*t)}" x2="{_f(x+w)}" y2="{_f(y+h*t)}" stroke="#4A5A66" stroke-width=".8"></line>' for t in (.3, .5, .7))
            + '</g>')


def process_module(x, y, w, h, kind=0):
    """Steel-framed process module on an FPSO: two levels, vessels, pipes and a stair."""
    out = [f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="#E9E4D6" fill-opacity=".55" stroke="#4A5A66" stroke-width="2"></rect>',
           f'<line x1="{_f(x)}" y1="{_f(y+h*.5)}" x2="{_f(x+w)}" y2="{_f(y+h*.5)}" stroke="#4A5A66" stroke-width="2"></line>']
    for cx in (x + w * .5,):
        out.append(f'<line x1="{_f(cx)}" y1="{_f(y)}" x2="{_f(cx)}" y2="{_f(y+h)}" stroke="#4A5A66" stroke-width="1.2"></line>')
    if kind % 2 == 0:
        out.append(pvessel(x + w * .06, y + h * .62, w * .82, h * .36, '#C6BFAF'))
        out.append(column(x + w * .62, y + h * .06, w * .14, h * .42))
        out.append(pvessel(x + w * .08, y + h * .2, w * .44, h * .28, '#D9D2C3', saddles=False))
    else:
        out.append(column(x + w * .12, y + h * .54, w * .16, h * .44, '#C6BFAF'))
        out.append(column(x + w * .36, y + h * .54, w * .16, h * .44, '#C6BFAF'))
        out.append(pvessel(x + w * .58, y + h * .64, w * .36, h * .32, '#D9D2C3'))
        out.append(f'<rect x="{_f(x+w*.1)}" y="{_f(y+h*.14)}" width="{_f(w*.36)}" height="{_f(h*.32)}" fill="#8E9CA5" {S} stroke-width="1"></rect>')
    out.append(f'<path d="M{_f(x+w*.04)} {_f(y+h*.12)} H{_f(x+w*.96)} M{_f(x+w*.9)} {_f(y+h*.12)} V{_f(y+h*.58)}" fill="none" stroke="#E2B13C" stroke-width="2"></path>')
    out.append(f'<path d="M{_f(x+w*.96)} {_f(y+h)} L{_f(x+w*.8)} {_f(y+h*.5)}" stroke="#0B2233" stroke-width="1.5" stroke-dasharray="2 2"></path>')
    return '<g>' + ''.join(out) + '</g>'


def jackhouse(x, y, w, h):
    """Jack house around a leg: frame with pinion gears and drive motors climbing the rack."""
    out = [f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="#8E9CA5" {S} stroke-width="1.5"></rect>',
           f'<path d="M{_f(x)} {_f(y)} L{_f(x+w)} {_f(y+h)} M{_f(x+w)} {_f(y)} L{_f(x)} {_f(y+h)}" stroke="#4A5A66" stroke-width="1.2"></path>']
    for i in range(3):
        cy = y + h * (.2 + .3 * i)
        for cx, mx in ((x + w * .2, x - w * .02), (x + w * .8, x + w * .84)):
            out.append(f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(w*.12)}" fill="#E2B13C" {S} stroke-width="1" stroke-dasharray="2 1.5"></circle>')
            out.append(f'<rect x="{_f(mx)}" y="{_f(cy-w*.07)}" width="{_f(w*.18)}" height="{_f(w*.14)}" fill="#4A5A66"></rect>')
    return '<g>' + ''.join(out) + '</g>'


def batteries(x, y, w, h, cols=None):
    cols = cols or max(3, int(w / 16))
    rows = max(1, int(h / 16))
    cw, ch = w / cols, h / rows
    out = []
    for r in range(rows):
        for c in range(cols):
            bx, by = x + c * cw, y + r * ch
            out.append(f'<rect x="{_f(bx+1)}" y="{_f(by+3)}" width="{_f(cw-2)}" height="{_f(ch-4)}" rx="1.5" fill="#2F5468" {S} stroke-width=".8"></rect>'
                       f'<rect x="{_f(bx+cw*.22)}" y="{_f(by+1)}" width="{_f(cw*.16)}" height="3" fill="#B8441A"></rect>'
                       f'<rect x="{_f(bx+cw*.62)}" y="{_f(by+1)}" width="{_f(cw*.16)}" height="3" fill="#0B2233"></rect>')
    return '<g>' + ''.join(out) + '</g>'


def fridge_plant(x, y, w, h):
    """Refrigeration plant: two compressors, a condenser with fins and coolant pipes."""
    out = []
    for i in range(2):
        cx = x + w * (.08 + i * .42)
        out.append(f'<rect x="{_f(cx)}" y="{_f(y+h*.55)}" width="{_f(w*.36)}" height="{_f(h*.4)}" rx="{_f(w*.16)}" fill="#8E9CA5" {S} stroke-width="1.2"></rect>')
        out.append(f'<rect x="{_f(cx+w*.06)}" y="{_f(y+h*.5)}" width="{_f(w*.24)}" height="{_f(h*.06)}" fill="#4A5A66"></rect>')
    out.append(f'<rect x="{_f(x+w*.04)}" y="{_f(y+h*.08)}" width="{_f(w*.92)}" height="{_f(h*.22)}" rx="{_f(h*.1)}" fill="#C6BFAF" {S} stroke-width="1.2"></rect>')
    out.append(''.join(f'<line x1="{_f(x+w*t)}" y1="{_f(y+h*.08)}" x2="{_f(x+w*t)}" y2="{_f(y+h*.3)}" stroke="#4A5A66" stroke-width=".8"></line>' for t in (.2, .3, .4, .5, .6, .7, .8)))
    out.append(f'<path d="M{_f(x+w*.26)} {_f(y+h*.55)} V{_f(y+h*.3)} M{_f(x+w*.68)} {_f(y+h*.55)} V{_f(y+h*.3)} M{_f(x+w*.96)} {_f(y+h*.2)} H{_f(x+w*1.1)}" fill="none" stroke="#5FA8C8" stroke-width="2.5"></path>')
    return '<g>' + ''.join(out) + '</g>'


def lifeboat(x, y, w, davit=True):
    """Enclosed lifeboat seen from the side (box x, y, w, ~0.4w high), optionally hanging in davits."""
    h = w * .4
    out = []
    if davit:
        out.append(f'<path d="M{_f(x+w*.15)} {_f(y+h)} L{_f(x+w*.15)} {_f(y-h*.35)} L{_f(x+w*.3)} {_f(y-h*.35)} M{_f(x+w*.85)} {_f(y+h)} L{_f(x+w*.85)} {_f(y-h*.35)} L{_f(x+w*.7)} {_f(y-h*.35)}" fill="none" stroke="#4A5A66" stroke-width="2"></path>')
    out.append(f'<path d="M{_f(x)} {_f(y+h*.5)} L{_f(x+w)} {_f(y+h*.5)} Q{_f(x+w*.96)} {_f(y+h)} {_f(x+w*.78)} {_f(y+h)} L{_f(x+w*.18)} {_f(y+h)} Q{_f(x+w*.02)} {_f(y+h)} {_f(x)} {_f(y+h*.5)} Z" fill="#F3F0E8" {S} stroke-width="1"></path>')
    out.append(f'<path d="M{_f(x+w*.04)} {_f(y+h*.5)} Q{_f(x+w*.1)} {_f(y)} {_f(x+w*.4)} {_f(y)} L{_f(x+w*.7)} {_f(y)} Q{_f(x+w*.94)} {_f(y)} {_f(x+w*.97)} {_f(y+h*.5)} Z" fill="#E07B2A" {S} stroke-width="1"></path>')
    out.append(''.join(f'<rect x="{_f(x+w*t)}" y="{_f(y+h*.2)}" width="{_f(w*.07)}" height="{_f(h*.18)}" fill="#0B2233"></rect>' for t in (.2, .36, .52, .68)))
    return '<g>' + ''.join(out) + '</g>'


def fishboxes(x, y, w, h):
    """Fish hold: insulated walls, crushed ice and stacked fish boxes."""
    out = [f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="#E8F1F4" stroke="#C9D3DA" stroke-width="5"></rect>']
    bw, bh = 24, 13
    cols, rows = int((w - 10) / (bw + 2)), int((h - 16) / (bh + 2))
    for r in range(rows):
        for c in range(cols):
            bx, by = x + 6 + c * (bw + 2), y + h - 4 - (r + 1) * (bh + 2)
            out.append(f'<rect x="{_f(bx)}" y="{_f(by)}" width="{bw}" height="{bh}" fill="#5FA8C8" {S} stroke-width=".8"></rect>'
                       f'<path d="M{_f(bx+4)} {_f(by+4)} q8 -3 14 0 l3 -2 v4 l-3 -2 q-6 3 -14 0 Z" fill="#C9D3DA"></path>'
                       f'<rect x="{_f(bx+2)}" y="{_f(by+8)}" width="{bw-4}" height="3" fill="#FFFFFF" opacity=".8"></rect>')
    return '<g>' + ''.join(out) + '</g>'


def fueltank(x, y, w, h, fill='#3B3226', level=.6):
    return ('<g>'
            f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="#C6BFAF" {S} stroke-width="1.2"></rect>'
            f'<rect x="{_f(x+1)}" y="{_f(y+h*(1-level))}" width="{_f(w-2)}" height="{_f(h*level-1)}" fill="{fill}"></rect>'
            f'<path d="M{_f(x+1)} {_f(y+h*(1-level))} q{_f(w*.12)} -3 {_f(w*.25)} 0 t{_f(w*.25)} 0 t{_f(w*.25)} 0 t{_f(w*.25)} 0" fill="none" stroke="#C9A34E" stroke-width="1"></path>'
            f'<line x1="{_f(x+w*.2)}" y1="{_f(y-6)}" x2="{_f(x+w*.2)}" y2="{_f(y+h-2)}" stroke="#4A5A66" stroke-width="2"></line>'
            f'<line x1="{_f(x+w*.8)}" y1="{_f(y-8)}" x2="{_f(x+w*.8)}" y2="{_f(y+4)}" stroke="#4A5A66" stroke-width="2"></line>'
            f'<path d="M{_f(x+w*.8-4)} {_f(y-8)} h8" stroke="#4A5A66" stroke-width="3"></path></g>')


def mudtank(x, y, w, h):
    """Mud tank with liquid mud and agitators driven by motors on top."""
    out = [f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="#D9D2C3" {S} stroke-width="1.2"></rect>',
           f'<path d="M{_f(x+1)} {_f(y+h*.3)} q{_f(w*.1)} -4 {_f(w*.2)} 0 t{_f(w*.2)} 0 t{_f(w*.2)} 0 t{_f(w*.2)} 0 t{_f(w*.2)} 0 V{_f(y+h-1)} H{_f(x+1)} Z" fill="#8B6A4E"></path>']
    for t in (.3, .7):
        cx = x + w * t
        out.append(f'<rect x="{_f(cx-6)}" y="{_f(y-10)}" width="12" height="12" rx="2" fill="#7FA9C0" {S} stroke-width="1"></rect>')
        out.append(f'<line x1="{_f(cx)}" y1="{_f(y)}" x2="{_f(cx)}" y2="{_f(y+h*.78)}" stroke="#4A5A66" stroke-width="2"></line>')
        out.append(f'<path d="M{_f(cx-10)} {_f(y+h*.74)} L{_f(cx+10)} {_f(y+h*.86)} M{_f(cx+10)} {_f(y+h*.74)} L{_f(cx-10)} {_f(y+h*.86)}" stroke="#4A5A66" stroke-width="2.5"></path>')
    return '<g>' + ''.join(out) + '</g>'


def drybulk(x, y, w, h, n=2):
    """Pressurised dry bulk (cement) tanks: domed top, cone bottom, fill and discharge pipes."""
    out = []
    tw = w / n
    for i in range(n):
        tx = x + i * tw + tw * .08
        ww = tw * .84
        out.append(f'<path d="M{_f(tx)} {_f(y+h*.2)} Q{_f(tx)} {_f(y)} {_f(tx+ww/2)} {_f(y)} Q{_f(tx+ww)} {_f(y)} {_f(tx+ww)} {_f(y+h*.2)} L{_f(tx+ww)} {_f(y+h*.7)} L{_f(tx+ww*.6)} {_f(y+h*.92)} L{_f(tx+ww*.4)} {_f(y+h*.92)} L{_f(tx)} {_f(y+h*.7)} Z" fill="#C6BFAF" {S} stroke-width="1.2"></path>')
        out.append(f'<path d="M{_f(tx+2)} {_f(y+h*.4)} L{_f(tx+ww-2)} {_f(y+h*.4)} L{_f(tx+ww-2)} {_f(y+h*.7)} L{_f(tx+ww*.6)} {_f(y+h*.9)} L{_f(tx+ww*.4)} {_f(y+h*.9)} L{_f(tx+2)} {_f(y+h*.7)} Z" fill="#A9A396"></path>')
        out.append(f'<line x1="{_f(tx+ww/2)}" y1="{_f(y+h*.92)}" x2="{_f(tx+ww/2)}" y2="{_f(y+h)}" stroke="#4A5A66" stroke-width="3"></line>')
        out.append(f'<line x1="{_f(tx+ww*.3)}" y1="{_f(y-6)}" x2="{_f(tx+ww*.3)}" y2="{_f(y+4)}" stroke="#4A5A66" stroke-width="3"></line>')
    out.append(f'<line x1="{_f(x)}" y1="{_f(y+h)}" x2="{_f(x+w)}" y2="{_f(y+h)}" stroke="#4A5A66" stroke-width="3"></line>')
    return '<g>' + ''.join(out) + '</g>'


def steering_gear(x, y, w, h):
    """Ram-type steering gear: two hydraulic cylinders acting on the tiller around the rudder stock."""
    cx, cy = x + w * .5, y + h * .55
    return ('<g>'
            f'<rect x="{_f(x)}" y="{_f(y+h*.38)}" width="{_f(w*.36)}" height="{_f(h*.34)}" rx="3" fill="#8E9CA5" {S} stroke-width="1"></rect>'
            f'<rect x="{_f(x+w*.64)}" y="{_f(y+h*.38)}" width="{_f(w*.36)}" height="{_f(h*.34)}" rx="3" fill="#8E9CA5" {S} stroke-width="1"></rect>'
            f'<line x1="{_f(x+w*.36)}" y1="{_f(cy)}" x2="{_f(x+w*.64)}" y2="{_f(cy)}" stroke="#C6BFAF" stroke-width="3"></line>'
            f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(h*.18)}" fill="#4A5A66" {S} stroke-width="1"></circle>'
            f'<rect x="{_f(x+w*.38)}" y="{_f(y)}" width="{_f(w*.24)}" height="{_f(h*.3)}" fill="#7FA9C0" {S} stroke-width="1"></rect></g>')


def manifold(x, y, w, h):
    """Cargo manifold: header pipes with valves (hand wheels) and flanged connections."""
    out = [f'<rect x="{_f(x)}" y="{_f(y+h*.75)}" width="{_f(w)}" height="{_f(h*.12)}" fill="#4A5A66"></rect>']
    n = 3
    for i in range(n):
        px = x + w * (.18 + .32 * i)
        out.append(f'<rect x="{_f(px-3)}" y="{_f(y+h*.3)}" width="6" height="{_f(h*.48)}" fill="#B8441A" {S} stroke-width=".8"></rect>')
        out.append(f'<rect x="{_f(px-5)}" y="{_f(y+h*.26)}" width="10" height="3" fill="#0B2233"></rect>')
        out.append(f'<circle cx="{_f(px)}" cy="{_f(y+h*.14)}" r="{_f(min(5,w*.08))}" fill="none" stroke="#0B2233" stroke-width="1.5"></circle>')
        out.append(f'<line x1="{_f(px)}" y1="{_f(y+h*.2)}" x2="{_f(px)}" y2="{_f(y+h*.3)}" stroke="#0B2233" stroke-width="1.5"></line>')
    return '<g>' + ''.join(out) + '</g>'


def deepwell_pump(x, top, bottom, w=10):
    """Deepwell cargo pump: hydraulic motor on deck, column pipe, pump at the tank bottom."""
    return ('<g>'
            f'<rect x="{_f(x-w*.3)}" y="{_f(top)}" width="{_f(w*.6)}" height="{_f(bottom-top)}" fill="#8E9CA5" {S} stroke-width=".8"></rect>'
            f'<rect x="{_f(x-w*.6)}" y="{_f(top-8)}" width="{_f(w*1.2)}" height="10" rx="2" fill="#7FA9C0" {S} stroke-width="1"></rect>'
            f'<path d="M{_f(x-w*.8)} {_f(bottom)} L{_f(x+w*.8)} {_f(bottom)} L{_f(x+w*.6)} {_f(bottom-w*1.1)} L{_f(x-w*.6)} {_f(bottom-w*1.1)} Z" fill="#B8441A" {S} stroke-width="1"></path></g>')


def co2_bottles(x, y, w, h):
    n = max(3, int(w / 8))
    bw = w / n
    out = [f'<line x1="{_f(x)}" y1="{_f(y+2)}" x2="{_f(x+w)}" y2="{_f(y+2)}" stroke="#4A5A66" stroke-width="2"></line>']
    for i in range(n):
        bx = x + i * bw
        out.append(f'<rect x="{_f(bx+bw*.15)}" y="{_f(y+h*.18)}" width="{_f(bw*.7)}" height="{_f(h*.8)}" rx="{_f(bw*.35)}" fill="#B8441A" {S} stroke-width=".8"></rect>')
        out.append(f'<rect x="{_f(bx+bw*.35)}" y="{_f(y+2)}" width="{_f(bw*.3)}" height="{_f(h*.18)}" fill="#4A5A66"></rect>')
    return '<g>' + ''.join(out) + '</g>'


def grain_heap(x, y, w, h, fill='#C9A34E'):
    dots = ''.join(f'<circle cx="{_f(x+w*((i*37)%100)/100)}" cy="{_f(y+h*(.55+((i*53)%40)/100))}" r="1.2" fill="#8B6A2E"></circle>' for i in range(28))
    return (f'<g><path d="M{_f(x)} {_f(y+h)} Q{_f(x+w*.25)} {_f(y+h*.1)} {_f(x+w*.5)} {_f(y)} Q{_f(x+w*.75)} {_f(y+h*.1)} {_f(x+w)} {_f(y+h)} Z" fill="{fill}" {S} stroke-width="1"></path>{dots}</g>')


def transformer(x, y, w, h):
    """Project cargo: a large power transformer on its transport skid."""
    out = [f'<rect x="{_f(x)}" y="{_f(y+h*.86)}" width="{_f(w)}" height="{_f(h*.14)}" fill="#8B5E3C"></rect>',
           f'<rect x="{_f(x+w*.12)}" y="{_f(y+h*.28)}" width="{_f(w*.66)}" height="{_f(h*.58)}" fill="#7F9A86" {S} stroke-width="1.2"></rect>']
    out.append(''.join(f'<line x1="{_f(x+w*(.15+.06*i))}" y1="{_f(y+h*.34)}" x2="{_f(x+w*(.15+.06*i))}" y2="{_f(y+h*.8)}" stroke="#4A5A66" stroke-width="1"></line>' for i in range(10)))
    for t in (.25, .45, .65):
        out.append(f'<rect x="{_f(x+w*t)}" y="{_f(y)}" width="{_f(w*.05)}" height="{_f(h*.3)}" fill="#C6BFAF" {S} stroke-width=".8"></rect>')
    out.append(f'<rect x="{_f(x+w*.8)}" y="{_f(y+h*.4)}" width="{_f(w*.16)}" height="{_f(h*.46)}" rx="4" fill="#7F9A86" {S} stroke-width="1"></rect>')
    return '<g>' + ''.join(out) + '</g>'


def boiler(x, y, w, h):
    return ('<g>'
            f'<rect x="{_f(x)}" y="{_f(y+h*.1)}" width="{_f(w)}" height="{_f(h*.9)}" rx="{_f(w*.3)}" fill="#C6BFAF" {S} stroke-width="1.2"></rect>'
            f'<rect x="{_f(x+w*.35)}" y="{_f(y-h*.3)}" width="{_f(w*.3)}" height="{_f(h*.42)}" fill="#4A5A66"></rect>'
            f'<circle cx="{_f(x+w*.5)}" cy="{_f(y+h*.7)}" r="{_f(w*.16)}" fill="#E07B2A" {S} stroke-width="1"></circle></g>')


def motor(x, y, w, h):
    """Large electric propulsion motor."""
    fins = ''.join(f'<line x1="{_f(x+w*i/9)}" y1="{_f(y+h*.12)}" x2="{_f(x+w*i/9)}" y2="{_f(y+h*.88)}" stroke="#4A5A66" stroke-width="1"></line>' for i in range(1, 9))
    return (f'<g><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(h*.3)}" fill="#7FA9C0" {S} stroke-width="1.2"></rect>{fins}'
            f'<rect x="{_f(x-w*.12)}" y="{_f(y+h*.4)}" width="{_f(w*.12)}" height="{_f(h*.2)}" fill="#4A5A66"></rect></g>')


def console(x, y, w, h):
    """Control room: consoles with screens and operators' chairs."""
    out = [f'<path d="M{_f(x)} {_f(y+h)} L{_f(x)} {_f(y+h*.45)} L{_f(x+w*.08)} {_f(y+h*.3)} L{_f(x+w)} {_f(y+h*.3)} L{_f(x+w)} {_f(y+h)} Z" fill="#4A5A66" {S} stroke-width="1"></path>']
    n = max(2, int(w / 14))
    for i in range(n):
        out.append(f'<rect x="{_f(x+w*.1+i*w*.85/n)}" y="{_f(y)}" width="{_f(w*.7/n)}" height="{_f(h*.28)}" fill="#5FA8C8" {S} stroke-width=".8"></rect>')
    return '<g>' + ''.join(out) + '</g>'


def jet(x, y, w, color='#8E9CA5', folded=False):
    """Carrier jet in side view, nose to the right; box (x, y, w, ~0.3w)."""
    h = w * .3
    out = [f'<path d="M{_f(x)} {_f(y+h*.55)} L{_f(x+w*.72)} {_f(y+h*.5)} Q{_f(x+w*.92)} {_f(y+h*.5)} {_f(x+w)} {_f(y+h*.62)} Q{_f(x+w*.9)} {_f(y+h*.75)} {_f(x+w*.7)} {_f(y+h*.74)} L{_f(x+w*.06)} {_f(y+h*.74)} Z" fill="{color}" {S} stroke-width="1"></path>',
           f'<path d="M{_f(x+w*.02)} {_f(y+h*.56)} L{_f(x+w*.1)} {_f(y)} L{_f(x+w*.2)} {_f(y)} L{_f(x+w*.22)} {_f(y+h*.55)} Z" fill="{color}" {S} stroke-width="1"></path>',
           f'<path d="M{_f(x+w*.66)} {_f(y+h*.5)} Q{_f(x+w*.74)} {_f(y+h*.3)} {_f(x+w*.86)} {_f(y+h*.52)} Z" fill="#5FA8C8" {S} stroke-width=".8"></path>',
           f'<path d="M{_f(x+w*.3)} {_f(y+h*.66)} L{_f(x+w*.56)} {_f(y+h*.66)} L{_f(x+w*.36)} {_f(y+h*.82)} Z" fill="#6F7F89"></path>',
           f'<g fill="#0B2233"><circle cx="{_f(x+w*.3)}" cy="{_f(y+h*.86)}" r="{_f(w*.03)}"></circle><circle cx="{_f(x+w*.78)}" cy="{_f(y+h*.86)}" r="{_f(w*.025)}"></circle></g>']
    return '<g>' + ''.join(out) + '</g>'


def helicopter(x, y, w, color='#6F7F89'):
    h = w * .4
    return ('<g>'
            f'<path d="M{_f(x+w*.3)} {_f(y+h*.4)} Q{_f(x+w*.5)} {_f(y+h*.2)} {_f(x+w*.85)} {_f(y+h*.45)} Q{_f(x+w)} {_f(y+h*.7)} {_f(x+w*.8)} {_f(y+h*.85)} L{_f(x+w*.35)} {_f(y+h*.85)} Z" fill="{color}" {S} stroke-width="1"></path>'
            f'<path d="M{_f(x+w*.32)} {_f(y+h*.55)} L{_f(x)} {_f(y+h*.5)} L{_f(x)} {_f(y+h*.38)} L{_f(x+w*.06)} {_f(y+h*.38)} L{_f(x+w*.32)} {_f(y+h*.45)}" fill="{color}" {S} stroke-width="1"></path>'
            f'<line x1="{_f(x+w*.15)}" y1="{_f(y+h*.18)}" x2="{_f(x+w*.95)}" y2="{_f(y+h*.18)}" stroke="#0B2233" stroke-width="2"></line>'
            f'<line x1="{_f(x+w*.6)}" y1="{_f(y+h*.18)}" x2="{_f(x+w*.6)}" y2="{_f(y+h*.32)}" stroke="#0B2233" stroke-width="2"></line>'
            f'<path d="M{_f(x+w*.72)} {_f(y+h*.45)} Q{_f(x+w*.82)} {_f(y+h*.45)} {_f(x+w*.88)} {_f(y+h*.6)} L{_f(x+w*.72)} {_f(y+h*.6)} Z" fill="#5FA8C8"></path></g>')
