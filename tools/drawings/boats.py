"""Detailed lifeboats, free-fall lifeboats and rescue boats (side view, bow to the right)."""
S = 'stroke="#0B2233"'
def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')

def lifeboat2(x, y, w, davit=True):
    """Enclosed lifeboat in box x..x+w, y..y+0.42w. Orange canopy with steering position,
    white hull with rubbing strake, hooks and falls, optional gravity davits."""
    h = w * .42
    o = []
    if davit:
        for ax, d in ((x + w * .16, -1), (x + w * .84, 1)):
            # gravity davit arm: curved arm leaning outboard over the boat end
            o.append(f'<path d="M{f(ax - d*w*.05)} {f(y + h*1.05)} Q{f(ax - d*w*.07)} {f(y - h*.55)} {f(ax + d*w*.02)} {f(y - h*.62)}" fill="none" stroke="#4A5A66" stroke-width="{f(max(1.6, w*.05))}" stroke-linecap="round"></path>')
            o.append(f'<line x1="{f(ax + d*w*.02)}" y1="{f(y - h*.6)}" x2="{f(ax + d*w*.02)}" y2="{f(y + h*.02)}" stroke="#0B2233" stroke-width=".8"></line>')
    # hull
    o.append(f'<path d="M{f(x)} {f(y+h*.55)} L{f(x+w)} {f(y+h*.55)} Q{f(x+w*.97)} {f(y+h*.92)} {f(x+w*.8)} {f(y+h)} L{f(x+w*.2)} {f(y+h)} Q{f(x+w*.04)} {f(y+h*.95)} {f(x)} {f(y+h*.55)} Z" fill="#F3F0E8" {S} stroke-width=".9"></path>')
    o.append(f'<path d="M{f(x+w*.02)} {f(y+h*.66)} H{f(x+w*.98)}" stroke="#0B2233" stroke-width="{f(max(1, w*.035))}"></path>')
    o.append(f'<path d="M{f(x+w*.25)} {f(y+h)} H{f(x+w*.75)}" stroke="#4A5A66" stroke-width="1.2"></path>')
    # canopy with a raised steering position aft
    o.append(f'<path d="M{f(x+w*.03)} {f(y+h*.55)} Q{f(x+w*.06)} {f(y+h*.2)} {f(x+w*.2)} {f(y+h*.16)} L{f(x+w*.22)} {f(y)} L{f(x+w*.36)} {f(y)} L{f(x+w*.38)} {f(y+h*.14)} L{f(x+w*.78)} {f(y+h*.14)} Q{f(x+w*.95)} {f(y+h*.18)} {f(x+w*.98)} {f(y+h*.55)} Z" fill="#E07B2A" {S} stroke-width=".9"></path>')
    o.append(f'<rect x="{f(x+w*.235)}" y="{f(y+h*.05)}" width="{f(w*.11)}" height="{f(h*.11)}" fill="#1C3A4F"></rect>')
    for t in (.44, .54, .64, .74, .84):
        o.append(f'<circle cx="{f(x+w*t)}" cy="{f(y+h*.34)}" r="{f(max(.8, w*.022))}" fill="#1C3A4F"></circle>')
    o.append(f'<rect x="{f(x+w*.1)}" y="{f(y+h*.24)}" width="{f(w*.07)}" height="{f(h*.26)}" rx="1" fill="none" stroke="#0B2233" stroke-width=".7"></rect>')
    # hooks
    for hx in (x + w*.18, x + w*.82):
        o.append(f'<path d="M{f(hx)} {f(y+h*.02)} v{f(h*.12)}" stroke="#0B2233" stroke-width="1"></path>')
    return '<g>' + ''.join(o) + '</g>'

def freefall2(cx, cy, L, angle):
    """Free-fall lifeboat: long fully enclosed boat, bow pointing down the ramp (left), rotated."""
    h = L * .34; x = cx - L/2; y = cy - h/2
    o = [f'<g transform="rotate({f(angle)} {f(cx)} {f(cy)})">']
    o.append(f'<path d="M{f(x)} {f(y+h*.62)} Q{f(x+L*.12)} {f(y+h*1.02)} {f(x+L*.35)} {f(y+h)} L{f(x+L)} {f(y+h*.92)} L{f(x+L)} {f(y+h*.5)} L{f(x+L*.05)} {f(y+h*.5)} Z" fill="#F3F0E8" {S} stroke-width="1"></path>')
    o.append(f'<path d="M{f(x+L*.02)} {f(y+h*.58)} L{f(x+L)} {f(y+h*.58)}" stroke="#0B2233" stroke-width="1.4"></path>')
    o.append(f'<path d="M{f(x+L*.02)} {f(y+h*.52)} Q{f(x+L*.1)} {f(y+h*.08)} {f(x+L*.4)} {f(y+h*.04)} L{f(x+L*.62)} {f(y+h*.04)} L{f(x+L*.66)} {f(y-h*.16)} L{f(x+L*.84)} {f(y-h*.16)} L{f(x+L*.87)} {f(y+h*.04)} L{f(x+L)} {f(y+h*.06)} L{f(x+L)} {f(y+h*.52)} Z" fill="#E07B2A" {S} stroke-width="1"></path>')
    o.append(f'<rect x="{f(x+L*.68)}" y="{f(y-h*.1)}" width="{f(L*.14)}" height="{f(h*.12)}" fill="#1C3A4F"></rect>')
    for t in (.2, .3, .4, .5):
        o.append(f'<circle cx="{f(x+L*t)}" cy="{f(y+h*.28)}" r="{f(L*.022)}" fill="#1C3A4F"></circle>')
    o.append(f'<path d="M{f(x+L)} {f(y+h*.62)} l{f(L*.05)} 0 M{f(x+L*1.0)} {f(y+h*.8)} l{f(L*.04)} {f(h*.1)}" stroke="#4A5A66" stroke-width="1.2"></path>')
    o.append('</g>')
    return ''.join(o)

def rib(x, y, w):
    """Rescue boat (RIB): grey hull, orange inflatable tube, console with windscreen, outboard engine aft (left)."""
    h = w * .5
    o = ['<g>']
    o.append(f'<path d="M{f(x+w*.06)} {f(y+h*.62)} L{f(x+w*.92)} {f(y+h*.62)} Q{f(x+w*.9)} {f(y+h*.95)} {f(x+w*.7)} {f(y+h)} L{f(x+w*.1)} {f(y+h)} Z" fill="#6F7F89" {S} stroke-width=".9"></path>')
    o.append(f'<path d="M{f(x+w*.08)} {f(y+h*.46)} L{f(x+w*.86)} {f(y+h*.46)} Q{f(x+w*1.02)} {f(y+h*.46)} {f(x+w*1.0)} {f(y+h*.62)} Q{f(x+w*.98)} {f(y+h*.78)} {f(x+w*.84)} {f(y+h*.78)} L{f(x+w*.08)} {f(y+h*.78)} Q{f(x+w*.02)} {f(y+h*.62)} {f(x+w*.08)} {f(y+h*.46)} Z" fill="#E07B2A" {S} stroke-width=".9"></path>')
    o.append(f'<path d="M{f(x+w*.2)} {f(y+h*.62)} H{f(x+w*.8)}" stroke="#B8441A" stroke-width=".8" stroke-dasharray="2 2"></path>')
    o.append(f'<path d="M{f(x+w*.42)} {f(y+h*.46)} L{f(x+w*.46)} {f(y+h*.14)} L{f(x+w*.6)} {f(y+h*.14)} L{f(x+w*.64)} {f(y+h*.46)} Z" fill="#C6BFAF" {S} stroke-width=".8"></path>')
    o.append(f'<path d="M{f(x+w*.6)} {f(y+h*.14)} L{f(x+w*.68)} {f(y+h*.3)}" stroke="#7FA9C0" stroke-width="1.6"></path>')
    o.append(f'<rect x="{f(x)}" y="{f(y+h*.3)}" width="{f(w*.1)}" height="{f(h*.3)}" rx="1.5" fill="#0B2233"></rect>')
    o.append(f'<path d="M{f(x+w*.04)} {f(y+h*.6)} v{f(h*.4)}" stroke="#0B2233" stroke-width="1.4"></path>')
    o.append(f'<path d="M{f(x+w*.5)} {f(y+h*.14)} v-{f(h*.3)}" stroke="#0B2233" stroke-width=".9"></path>')
    o.append('</g>')
    return ''.join(o)
