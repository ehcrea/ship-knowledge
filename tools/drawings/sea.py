import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import re
P=os.path.join(_HERE, '..', '..', 'design', 'project', 'Main.dc.html')
s=open(P,encoding='utf-8').read()
POS={"capricorn":[222,57,965],"container":[232,50,957],"ferry":[240,43,960],"tanker":[236,50,957],"ahts":[230,40,959],"fishing":[240,62,908],"bulk":[226,66,950],"vlcc":[236,68,949],"lng":[228,66,950],"reefer":[224,66,950],"roro":[238,58,951],"heavylift":[236,40,954],"cruise":[244,50,957],"cattle":[232,61,950],"yacht":[258,174,869],"tug":[236,125,876],"icebreaker":[232,59,882],"dredger":[226,59,949],"cableship":[230,68,950],"frigate":[236,53,932],"carrier":[240,66,956]}

def bow(bx,wl):
    return (f'<g class="sk-bow" style="transform-origin:{bx}px {wl}px" pointer-events="none">'
        f'<path d="M{bx-84} {wl+1} Q{bx-44} {wl-1} {bx-16} {wl-6} Q{bx-6} {wl-14} {bx+3} {wl-13} Q{bx+12} {wl-11} {bx+16} {wl-4} Q{bx+24} {wl+1} {bx+36} {wl+2} Q{bx} {wl+4} {bx-84} {wl+3} Z" fill="#FFFFFF" opacity=".9"></path>'
        f'<path d="M{bx-70} {wl+1} Q{bx-36} {wl-1} {bx-12} {wl-6} M{bx+2} {wl-9} Q{bx+10} {wl-8} {bx+13} {wl-3}" fill="none" stroke="#C9D9E2" stroke-width="1.3" stroke-linecap="round"></path>'
        f'<g fill="#FFFFFF"><circle cx="{bx+10}" cy="{wl-17}" r="1.8"></circle><circle cx="{bx+18}" cy="{wl-12}" r="1.3"></circle><circle cx="{bx+1}" cy="{wl-20}" r="1.1"></circle><circle cx="{bx+22}" cy="{wl-6}" r="1"></circle></g>'
        '</g>')

def wake(sx,wl):
    o=[f'<g class="sk-wake" pointer-events="none">']
    for i,(dy,ln,dl) in enumerate(((-1,34,0),(2,26,-0.8),(0,40,-1.6),(3,22,-2.4))):
        o.append(f'<path d="M{sx-6} {wl+dy} h-{ln}" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" style="animation-delay:{dl}s"></path>')
    o.append(f'<path d="M{sx+4} {wl+1} Q{sx-20} {wl-3} {sx-50} {wl+1} Q{sx-80} {wl+4} {sx-120} {wl+1}" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="3" stroke-linecap="round"></path>')
    o.append('</g>'); return ''.join(o)

done=0
for m in list(re.finditer(r'<sc-if value="\{\{is\.(\w+)\}\}"[^>]*>\s*(<svg.*?</svg>)',s,re.S)):
    pass
def proc(sid,svg):
    global done
    w=re.search(r'<path( mask="url\(#\w+\)")? d="(M0 (\d+) Q10 [^"]*T1000 \d+)"([^>]*)>(</path>)',svg)
    assert w,sid
    mask,d,y,rest=w.group(1),w.group(2),int(w.group(3)),w.group(4)
    d2=d+f' Q1010 {y-4} 1020 {y} T1040 {y}'
    path=f'<path class="sk-wave" d="{d2}"{rest}></path>'
    new=f'<g{mask}>{path}</g>' if mask else path
    svg=svg[:w.start()]+new+svg[w.end():]
    if sid in POS:
        wl,lo,hi=POS[sid]
        k=svg.rindex('</svg>')
        svg=svg[:k]+wake(lo,wl)+bow(hi,wl)+svg[k:]
    done+=1
    return svg
out=[];last=0
for m in re.finditer(r'(<sc-if value="\{\{is\.(\w+)\}\}"[^>]*>\s*)(<svg.*?</svg>)',s,re.S):
    out.append(s[last:m.start(3)]); out.append(proc(m.group(2),m.group(3))); last=m.end(3)
out.append(s[last:]); s=''.join(out)
css=('@keyframes skwave{to{transform:translateX(-40px)}}'
     '@keyframes skbow{0%,100%{transform:scale(1,1)}50%{transform:scale(1.08,1.35)}}'
     '@keyframes skwake{0%{transform:translateX(0);opacity:0}15%{opacity:.9}100%{transform:translateX(-90px);opacity:0}}'
     '.sk-wave{animation:skwave 2.6s linear infinite}'
     '.sk-bow{animation:skbow 1.8s ease-in-out infinite}'
     '.sk-wake path[style]{opacity:.6;animation:skwake 3.2s linear infinite}'
     '@media (prefers-reduced-motion:reduce){.sk-wave,.sk-bow,.sk-wake path[style]{animation:none}}\n')
anchor='</style>\n</helmet>'
assert s.count(anchor)==1
s=s.replace(anchor,css+anchor)
open(P,'w',encoding='utf-8').write(s); print('drawings',done)
