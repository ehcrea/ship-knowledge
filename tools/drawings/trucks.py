"""Detailed trucks for the ferry's two vehicle decks (side view, bow to the right)."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import re

P = os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
N = '#0B2233'
TYRE, HUB, GREY, DARK = '#1E2B33', '#8E9CA5', '#4A5A66', '#2A3A44'


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def wheel(x, y, r=2.9):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{TYRE}"></circle>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*.45)}" fill="{HUB}"></circle>')


def trailer_axles(x, yb):
    r = 2.9
    return (f'<rect x="{f(x+3)}" y="{f(yb-6.4)}" width="22" height="1.6" fill="{DARK}"></rect>'
            + ''.join(wheel(x + 6.5 + i * 7, yb - r) for i in range(3)))


def landing_legs(x, yb):
    return (f'<rect x="{f(x)}" y="{f(yb-6)}" width="1.6" height="5" fill="{GREY}"></rect>'
            f'<rect x="{f(x-1)}" y="{f(yb-1.4)}" width="3.6" height="1.4" fill="{GREY}"></rect>')


def underrun(x1, x2, yb):
    return f'<rect x="{f(x1)}" y="{f(yb-6.2)}" width="{f(x2-x1)}" height="1.4" fill="{HUB}" stroke="{N}" stroke-width=".4"></rect>'


def rear_doors(x, yt, h):
    return (f'<line x1="{f(x+1.2)}" y1="{f(yt+1)}" x2="{f(x+1.2)}" y2="{f(yt+h-1)}" stroke="{N}" stroke-opacity=".55" stroke-width=".7"></line>'
            f'<rect x="{f(x-.6)}" y="{f(yt+h-2)}" width="1.6" height="2.6" fill="#D0453A"></rect>')


def box_body(x, yt, L, h, color, kind):
    o = [f'<rect x="{f(x)}" y="{f(yt)}" width="{f(L)}" height="{f(h)}" rx=".8" fill="{color}" stroke="{N}" stroke-width=".8"></rect>']
    if kind == 'curtain':   # curtain-sider: vertical straps and a sag line
        o.append(''.join(f'<line x1="{f(xx)}" y1="{f(yt+1)}" x2="{f(xx)}" y2="{f(yt+h-.6)}" stroke="{N}" stroke-opacity=".35" stroke-width=".6"></line>'
                         for xx in [x + 4 + i * 4.6 for i in range(int((L - 6) / 4.6))]))
        o.append(f'<path d="M{f(x+1)} {f(yt+h-3)} Q{f(x+L/2)} {f(yt+h-1.6)} {f(x+L-1)} {f(yt+h-3)}" fill="none" stroke="#FFFFFF" stroke-opacity=".35" stroke-width=".7"></path>')
    elif kind == 'reefer':  # insulated box: smooth panels, a logo band
        o.append(''.join(f'<line x1="{f(xx)}" y1="{f(yt+.6)}" x2="{f(xx)}" y2="{f(yt+h-.6)}" stroke="{N}" stroke-opacity=".18" stroke-width=".5"></line>'
                         for xx in [x + 10 + i * 10 for i in range(int((L - 12) / 10))]))
        o.append(f'<rect x="{f(x+8)}" y="{f(yt+h*.38)}" width="{f(L-20)}" height="{f(h*.24)}" fill="#2F5468" opacity=".85"></rect>')
    elif kind == 'box':     # dry van: corrugated side
        o.append(''.join(f'<line x1="{f(xx)}" y1="{f(yt+.6)}" x2="{f(xx)}" y2="{f(yt+h-.6)}" stroke="{N}" stroke-opacity=".28" stroke-width=".5"></line>'
                         for xx in [x + 2 + i * 2.2 for i in range(int((L - 3) / 2.2))]))
    o.append(f'<line x1="{f(x)}" y1="{f(yt+1)}" x2="{f(x+L)}" y2="{f(yt+1)}" stroke="#FFFFFF" stroke-opacity=".35" stroke-width=".8"></line>')
    o.append(rear_doors(x, yt, h))
    return ''.join(o)


def container_on_chassis(x, yt, L, h, color):
    o = [f'<rect x="{f(x)}" y="{f(yt)}" width="{f(L)}" height="{f(h)}" fill="{color}" stroke="{N}" stroke-width=".8"></rect>']
    o.append(''.join(f'<line x1="{f(xx)}" y1="{f(yt+1)}" x2="{f(xx)}" y2="{f(yt+h-1)}" stroke="{N}" stroke-opacity=".32" stroke-width=".55"></line>'
                     for xx in [x + 1.8 + i * 1.8 for i in range(int((L - 2.6) / 1.8))]))
    o.append(f'<rect x="{f(x)}" y="{f(yt)}" width="{f(L)}" height="1.4" fill="{N}" opacity=".25"></rect>')
    for cx in (x + .2, x + L - 1.6):  # corner castings
        o.append(f'<rect x="{f(cx)}" y="{f(yt+h-1.6)}" width="1.4" height="1.4" fill="{N}" opacity=".6"></rect>')
    return ''.join(o)


def tank_body(x, yt, L, h):
    o = [f'<rect x="{f(x)}" y="{f(yt+1)}" width="{f(L)}" height="{f(h-1)}" rx="{f((h-1)/2)}" fill="#D9DEE2" stroke="{N}" stroke-width=".8"></rect>',
         f'<path d="M{f(x+3)} {f(yt+3)} H{f(x+L-3)}" stroke="#FFFFFF" stroke-width="1.2" stroke-linecap="round"></path>',
         f'<line x1="{f(x+4)}" y1="{f(yt)}" x2="{f(x+L-4)}" y2="{f(yt)}" stroke="{GREY}" stroke-width=".8"></line>']
    for i in range(3):  # manholes on top and ring frames
        hx = x + 10 + i * (L - 20) / 2
        o.append(f'<rect x="{f(hx-2)}" y="{f(yt-1.4)}" width="4" height="1.6" fill="{GREY}"></rect>')
        o.append(f'<line x1="{f(hx+5)}" y1="{f(yt+1)}" x2="{f(hx+5)}" y2="{f(yt+h)}" stroke="{N}" stroke-opacity=".25" stroke-width=".6"></line>')
    o.append(f'<rect x="{f(x+L*.42)}" y="{f(yt+h*.55)}" width="7" height="3.6" fill="#E07B2A" stroke="{N}" stroke-width=".4"></rect>')  # hazard plate
    o.append(f'<rect x="{f(x+L*.42+1.4)}" y="{f(yt+h*.55+1.1)}" width="4.2" height="1.4" fill="{N}" opacity=".55"></rect>')
    return ''.join(o)


def tractor(x, yb, color):
    """Cab-over tractor unit, nose to the right, starting at x (the fifth wheel)."""
    yt = yb - 20
    o = [f'<rect x="{f(x-2)}" y="{f(yb-7)}" width="19" height="2" fill="{DARK}"></rect>',                         # chassis
         f'<rect x="{f(x)}" y="{f(yb-8.4)}" width="5" height="1.6" fill="{GREY}"></rect>',                         # fifth wheel
         f'<rect x="{f(x+4.6)}" y="{f(yt+2)}" width="1.6" height="11" rx=".6" fill="#C9D3DA" stroke="{N}" stroke-width=".4"></rect>',  # exhaust stack
         f'<path d="M{f(x+6.6)} {f(yb-5.2)} V{f(yt+2.6)} Q{f(x+6.6)} {f(yt)} {f(x+9)} {f(yt)} H{f(x+15.6)} Q{f(x+17.2)} {f(yt)} {f(x+17.2)} {f(yt+2)} V{f(yb-5.2)} Z" fill="{color}" stroke="{N}" stroke-width=".8"></path>',
         f'<path d="M{f(x+13.6)} {f(yt+2)} H{f(x+16.6)} V{f(yt+8.6)} H{f(x+12.6)} Z" fill="#7FA9C0" stroke="{N}" stroke-width=".5"></path>',   # windscreen
         f'<rect x="{f(x+8.2)}" y="{f(yt+2.4)}" width="3.6" height="4.6" rx=".6" fill="#7FA9C0" stroke="{N}" stroke-width=".4"></rect>',    # side window
         f'<line x1="{f(x+12.4)}" y1="{f(yt+2)}" x2="{f(x+12.4)}" y2="{f(yb-6)}" stroke="{N}" stroke-opacity=".45" stroke-width=".5"></line>',  # door
         f'<rect x="{f(x+17.2)}" y="{f(yt+3)}" width="1.2" height="4" fill="{N}"></rect>',                           # mirror
         f'<rect x="{f(x+15.8)}" y="{f(yb-7.6)}" width="2" height="2.4" fill="#F3F0E8" stroke="{N}" stroke-width=".3"></rect>',  # headlight/bumper
         f'<path d="M{f(x+9)} {f(yb-5.2)} h3 v1.4 h-3 Z" fill="{GREY}"></path>',                                     # step
         f'<path d="M{f(x+8.6)} {f(yt)} Q{f(x+12)} {f(yt-3.4)} {f(x+16)} {f(yt)} Z" fill="{color}" stroke="{N}" stroke-width=".5"></path>']  # roof deflector
    o.append(wheel(x + 3, yb - 2.9) + wheel(x + 14.2, yb - 2.9))
    return ''.join(o)


def lashing(x1, x2, yt, yb):
    return f'<path d="M{f(x1)} {f(yt)} L{f(x1-4)} {f(yb)} M{f(x2)} {f(yt)} L{f(x2+4)} {f(yb)}" stroke="#8E9CA5" stroke-width=".7" stroke-dasharray="1.2 .8"></path>'


def trestle(x, yb, ytop):
    return (f'<path d="M{f(x-3)} {f(yb)} L{f(x)} {f(ytop)} L{f(x+3)} {f(yb)}" fill="none" stroke="#E2B13C" stroke-width="1.4"></path>'
            f'<rect x="{f(x-2.4)}" y="{f(ytop-1)}" width="4.8" height="1.6" fill="#E2B13C" stroke="{N}" stroke-width=".3"></rect>')


def unit(x, yb, kind, color, cab=None, L=50):
    """One vehicle from its rear end x. Returns (svg, length)."""
    h = 15
    yt = yb - 6.4 - h
    o = []
    if kind == 'tank':
        o.append(f'<rect x="{f(x+2)}" y="{f(yb-7)}" width="{f(L-4)}" height="1.6" fill="{DARK}"></rect>')
        o.append(tank_body(x, yt + 1, L, h - 1))
    elif kind == 'container':
        o.append(f'<rect x="{f(x+1)}" y="{f(yb-7)}" width="{f(L-2)}" height="1.8" fill="{DARK}"></rect>')
        o.append(container_on_chassis(x, yt, L, h - .4, color))
    else:
        o.append(box_body(x, yt, L, h, color, kind))
        if kind == 'reefer':  # fridge unit on the front wall
            o.append(f'<rect x="{f(x+L)}" y="{f(yt+1)}" width="3" height="8" rx=".6" fill="#F3F0E8" stroke="{N}" stroke-width=".5"></rect>'
                     f'<line x1="{f(x+L+.6)}" y1="{f(yt+3)}" x2="{f(x+L+2.4)}" y2="{f(yt+3)}" stroke="{N}" stroke-opacity=".5" stroke-width=".4"></line>'
                     f'<line x1="{f(x+L+.6)}" y1="{f(yt+5)}" x2="{f(x+L+2.4)}" y2="{f(yt+5)}" stroke="{N}" stroke-opacity=".5" stroke-width=".4"></line>')
    o.append(trailer_axles(x, yb))
    o.append(underrun(x + 27, x + L - 14, yb))
    o.append(landing_legs(x + L - 10, yb))
    end = x + L + (3 if kind == 'reefer' else 0)
    if cab:
        o.append(tractor(x + L - 9, yb, cab))
        end = x + L + 9
    else:  # unaccompanied: front on a trestle, lashed to the deck
        o.append(trestle(x + L - 4, yb, yb - 6.4))
        o.append(lashing(x + 3, x + L - 3, yb - 6.4, yb))
    return ''.join(o), end - x


def van(x, yb, color):
    """A delivery van among the trucks, nose to the right."""
    yt = yb - 13
    o = (f'<path d="M{f(x)} {f(yb-3)} V{f(yt+1)} Q{f(x)} {f(yt)} {f(x+1.4)} {f(yt)} H{f(x+15)} L{f(x+19)} {f(yt+5)} L{f(x+20)} {f(yb-3)} Z" fill="{color}" stroke="{N}" stroke-width=".7"></path>'
         f'<path d="M{f(x+15.4)} {f(yt+1)} L{f(x+18.4)} {f(yt+5)} H{f(x+15.4)} Z" fill="#7FA9C0" stroke="{N}" stroke-width=".4"></path>'
         f'<line x1="{f(x+11)}" y1="{f(yt+1)}" x2="{f(x+11)}" y2="{f(yb-3)}" stroke="{N}" stroke-opacity=".4" stroke-width=".5"></line>'
         + wheel(x + 4, yb - 2.6, 2.6) + wheel(x + 16, yb - 2.6, 2.6))
    return o, 21


def deck(x0, x1, yb, plan):
    o, x = [], x0
    for item in plan:
        if item[0] == 'gap':
            x += item[1]
            continue
        if item[0] == 'van':
            s_, L = van(x, yb, item[1])
        else:
            s_, L = unit(x, yb, *item)
        if x + L > x1:
            break
        o.append(s_)
        x += L + 4
    vans = ('#F3F0E8', '#C9A34E', '#6E8796', '#E07B2A')
    i = 0
    while x + 21 <= x1:   # fill the rest of the lane up to the bow with vans
        s_, L = van(x, yb, vans[i % len(vans)])
        o.append(s_)
        x += L + 4
        i += 1
    return ''.join(o)


UPPER = [('curtain', '#B8441A', '#F3F0E8'), ('reefer', '#F3F0E8', '#2F5468'), ('container', '#4E6E84', None),
         ('box', '#C9A34E', '#B8441A'), ('tank', None, '#F3F0E8'), ('curtain', '#7F9A86', None),
         ('reefer', '#F3F0E8', '#1C3A4F'), ('container', '#A9886A', '#6E8796'), ('curtain', '#2F5468', None),
         ('box', '#6E8796', '#C9A34E'), ('curtain', '#B8441A', '#F3F0E8')]
MAIN = [('gap', 6), ('box', '#4E6E84', None), ('curtain', '#C9A34E', '#2F5468'), ('van', '#F3F0E8'), ('reefer', '#F3F0E8', '#B8441A'),
        ('container', '#B8441A', None), ('tank', None, '#1C3A4F'), ('curtain', '#7F9A86', '#F3F0E8'), ('van', '#E07B2A'),
        ('box', '#A9886A', None), ('reefer', '#F3F0E8', '#6E8796'), ('curtain', '#2F5468', '#C9A34E')]


def build():
    return ('<g class="sk-trucks">' + deck(146, 876, 206.6, UPPER) + deck(146, 876, 237.6, MAIN) + '</g>')


if __name__ == '__main__':
    s = open(P, encoding='utf-8').read()
    m = re.search(r'(<sc-if value="\{\{is\.ferry\}\}"[^>]*>\s*)(<svg.*?</svg>)', s, re.S)
    v = m.group(2)
    v = re.sub(r'<g class="sk-trucks">.*?</g><!--/trucks-->', '<rect x="140" y="180" width="740" height="58" fill="url(#tr)"></rect>', v, flags=re.S)
    old = '<rect x="140" y="180" width="740" height="58" fill="url(#tr)"></rect>'
    assert v.count(old) == 1
    v = v.replace(old, build() + '<!--/trucks-->')
    s = s[:m.start(2)] + v + s[m.end(2):]
    open(P, 'w', encoding='utf-8').write(s)
    print('ok')
