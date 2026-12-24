"""Turns a drawing round, so that a ship drawn with her bow on the left looks to the right: every x becomes 1000 - x.
Colours, patterns and letters keep their own direction. Used for the FPSO."""
import re

F = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')


def path(d, W=1000):
    out, i, c, tok = [], 0, '', re.findall(r'[A-Za-z]|-?(?:\d+\.?\d*|\.\d+)', d)
    n = {'M': 2, 'L': 2, 'T': 2, 'H': 1, 'V': 1, 'Q': 4, 'S': 4, 'C': 6, 'A': 7}
    while i < len(tok):
        if tok[i].isalpha():
            c = tok[i]; i += 1; out.append(c)
            if c in 'Zz':
                continue
        u = c.upper(); v = [float(t) for t in tok[i:i + n[u]]]; i += n[u]; x = (lambda a: W - a) if c == u else (lambda a: -a)
        if u == 'H':
            v = [x(v[0])]
        elif u == 'A':
            v = [v[0], v[1], -v[2], v[3], 1 - v[4], x(v[5]), v[6]]
        elif u != 'V':
            v = [x(a) if k % 2 == 0 else a for k, a in enumerate(v)]
        out.append(' '.join(F(a) for a in v))
    return ' '.join(out)


def turn(svg, W=1000):
    """svg: the whole drawing or a part of it. Elements of the class sk-wave (the moving water line) stay as they are."""
    defs = []
    svg = re.sub(r'<defs.*?</defs>', lambda m: defs.append(m.group(0)) or f'<!--{len(defs) - 1}-->', svg, flags=re.S)
    num = lambda a, k: float(re.search(rf'\s{k}="(-?[\d.]+)"', a).group(1))

    def one(m):
        a = m.group(0); t = m.group(1)
        if 'sk-wave' in a:
            return a
        if t == 'rect':
            return re.sub(r'(\sx=")-?[\d.]+"', lambda q: q.group(1) + F(W - num(a, 'x') - num(a, 'width')) + '"', a, count=1)
        if t in ('circle', 'ellipse'):
            return re.sub(r'(\scx=")(-?[\d.]+)"', lambda q: q.group(1) + F(W - float(q.group(2))) + '"', a, count=1)
        if t == 'line':
            return re.sub(r'(\sx[12]=")(-?[\d.]+)"', lambda q: q.group(1) + F(W - float(q.group(2))) + '"', a)
        if t == 'text':
            return re.sub(r'(\sx=")(-?[\d.]+)"', lambda q: q.group(1) + F(W - float(q.group(2))) + '"', a, count=1)
        if t == 'path':
            return re.sub(r'(\sd=")([^"]+)"', lambda q: q.group(1) + path(q.group(2), W) + '"', a, count=1)
        if t in ('polygon', 'polyline'):
            return re.sub(r'(points=")([^"]+)"', lambda q: q.group(1) + ' '.join(F(W - float(p.split(',')[0])) + ',' + p.split(',')[1] for p in q.group(2).split()) + '"', a)
        return a
    svg = re.sub(r'<(rect|circle|ellipse|line|text|path|polygon|polyline)\b[^>]*>', one, svg)
    return re.sub(r'<!--(\d+)-->', lambda m: defs[int(m.group(1))], svg)
