"""The front page, the ship gallery (#ships) and the lesson gallery (#learn): template and logic, between HOME markers.

    python3 home.py        (rerun-safe)

The harbour scene of the front page is built around the container ship drawing, so it follows changes to that drawing.
The small pictures come from tools/pictures.py.
"""
import pathlib
import re

from backdrop import cloud

P = pathlib.Path(__file__).resolve().parents[2] / 'design' / 'project' / 'Main.dc.html'
s = P.read_text(encoding='utf-8')


def drawing(i):
    """The ship alone: its drawing without sky, clouds, coast, sea and waves."""
    a = s.index('<sc-if value="{{is.' + i + '}}"')
    g = s[s.index('<svg', a):s.index('</sc-if>', a)]
    g = g[g.index('>') + 1:g.rindex('</svg>')]
    for pat in (r'<rect x="0" y="0" width="1000" height="[\d.]+" fill="url\(#sky\w+\)"></rect>', r'<rect x="0" y="[\d.]+" width="1000" height="[\d.]+" fill="url\(#sea\w+\)"></rect>',
                r'<path class="bd-c[lo]"[^>]*></path>', r'<path class="sk-wave"[^>]*></path>', r'<ellipse cx="500"[^>]*></ellipse>'):
        g, n = re.subn(pat, '', g)
    return g.strip()


def waves(y, step, amp, color, w, cls):
    return f'<path class="{cls}" d="M-80 {y} ' + ' '.join(f'q{step / 2} {-amp} {step} 0 t{step} 0' for _ in range(int(1400 / step / 2) + 1)) + f'" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"></path>'


WL, K, OX = 356, .8, 384   # waterline in the scene, scale and left edge of the ship


def spot(x, y, lx, ly, part, anchor):
    """A dot on the ship that opens the part."""
    X, Y = OX + x * K, WL + (y - 222) * K
    return (f'<a class="hm-spot" href="#container/{part}" aria-label="{{{{hm.p{part}}}}}"><path d="M{X:.0f} {Y:.0f} L{lx} {ly - 5}" stroke="#FFFDF8" stroke-width="1.6"></path>'
            f'<circle class="hm-ring" cx="{X:.0f}" cy="{Y:.0f}" r="9" fill="none" stroke="#FFB067" stroke-width="2"></circle><circle cx="{X:.0f}" cy="{Y:.0f}" r="7" fill="#E07B2A" stroke="#FFFDF8" stroke-width="2.4"></circle>'
            f'<text x="{lx}" y="{ly + 12}" text-anchor="{anchor}">{{{{hm.p{part}}}}}</text></a>')


SCENE = ('<svg class="hm-scene" viewBox="0 0 1240 480" preserveAspectRatio="xMidYMax slice" role="img" aria-label="{{hm.sceneLabel}}"><defs>'
         '<linearGradient id="hmSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9CFE1"></stop><stop offset=".55" stop-color="#E3EBE6"></stop><stop offset="1" stop-color="#FBDDB4"></stop></linearGradient>'
         '<linearGradient id="hmSea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E9BB3"></stop><stop offset=".25" stop-color="#34708B"></stop><stop offset="1" stop-color="#0F3047"></stop></linearGradient>'
         '<radialGradient id="hmSun"><stop offset="0" stop-color="#FFF3D6"></stop><stop offset=".28" stop-color="#FFE0A3" stop-opacity=".85"></stop><stop offset="1" stop-color="#FFD48A" stop-opacity="0"></stop></radialGradient></defs>'
         f'<rect x="0" y="0" width="1240" height="{WL}" fill="url(#hmSky)"></rect><circle cx="900" cy="{WL - 60}" r="210" fill="url(#hmSun)"></circle>'
         f'<path class="hm-c1" d="{cloud(700, 70, 1.3)} {cloud(1010, 112, .9)} {cloud(560, 128, .6)}" fill="#FFFFFF" fill-opacity=".72"></path>'
         f'<path class="hm-c2" d="{cloud(860, 48, .7)} {cloud(1120, 60, .6)}" fill="#FFFFFF" fill-opacity=".5"></path>'
         f'<path d="M0 {WL} L0 {WL - 26} C80 {WL - 44} 150 {WL - 40} 220 {WL - 24} S330 {WL - 14} 400 {WL} Z" fill="#8FB0B8"></path><path d="M0 {WL} L0 {WL - 12} C60 {WL - 26} 120 {WL - 22} 190 {WL - 10} S270 {WL - 4} 310 {WL} Z" fill="#5F8A8C"></path>'
         f'<g transform="translate(74 {WL - 20})"><path d="M-8 0 L-5 -58 L5 -58 L8 0 Z" fill="#FFFDF8" stroke="#0B2233" stroke-width="1.2"></path><path d="M-7.100 -18 L7.100 -18 L6.300 -34 L-6.300 -34 Z" fill="#C4552B"></path><rect x="-6" y="-68" width="12" height="10" fill="#FFE0A3" stroke="#0B2233" stroke-width="1.2"></rect><path d="M-8 -68 L0 -76 L8 -68 Z" fill="#C4552B" stroke="#0B2233" stroke-width="1.2"></path></g>'
         f'<rect x="0" y="{WL}" width="1240" height="{480 - WL}" fill="url(#hmSea)"></rect>'
         f'<path d="M820 {WL + 5} h160 M850 {WL + 13} h110 M876 {WL + 22} h64" stroke="#FFE9C2" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"></path>'
         f'<clipPath id="hmDry"><rect x="0" y="0" width="1240" height="{WL + 5}"></rect></clipPath><g clip-path="url(#hmDry)"><g class="hm-bob" transform="translate(196 {WL + 2 - 222 * .13:.1f}) scale(.13)">{drawing("yacht")}</g></g>'
         + waves(WL + 6, 20, 5, '#CFE4EA', 1.6, 'sk-wave')
         + f'<g transform="translate({OX} {WL - 222 * K:.1f}) scale({K})">{drawing("container")}</g>'
         + waves(WL + 1, 20, 6, '#E9F3F3', 1.6, 'sk-wave').replace('fill="none"', 'fill="none" stroke-opacity=".6"') + waves(WL + 60, 40, 7, '#7FB0C5', 1.4, 'sk-wave').replace('fill="none"', 'fill="none" stroke-opacity=".35"')
         + spot(62, 262, 436, 446, 1, 'middle') + spot(472, 219, 700, 446, 8, 'middle') + spot(972, 262, 1120, 446, 22, 'middle') + '</svg>')

BTN = 'display: inline-flex; align-items: center; justify-content: center; min-height: 48px; padding: 0 20px; border-radius: 10px; font: inherit; font-weight: 700; '
TPL = ('''<!--HOME--><sc-if value="{{isHome}}" hint-placeholder-val="{{ false }}">
<div class="hm">
<section class="hm-hero">
<div class="hm-text">
<p class="hm-kick">{{hm.kick}}</p>
<h1>{{hm.h1}}</h1>
<p class="hm-lede">{{hm.lede}}</p>
<div class="hm-btns"><a href="#ships" style="''' + BTN + '''background: #E07B2A; color: #0B2233; text-decoration: none">{{hm.explore}}</a><button onClick="{{hm.surprise}}" style="''' + BTN + '''border: 1.5px solid #0B2233; background: rgba(255,253,248,.75); color: #0B2233">{{hm.surpriseLabel}}</button></div>
</div>
''' + SCENE + '''
</section>
<section>
<h2 class="hm-h2">{{hm.startH}}</h2>
<div class="hm-paths">
<sc-for list="{{hm.paths}}" as="p" hint-placeholder-count="3">
<article class="hm-path"><img src="{{p.pic}}" alt="" width="480" height="164" loading="lazy"><div><h3>{{p.h}}</h3><p>{{p.p}}</p><ul>
<sc-for list="{{p.links}}" as="l" hint-placeholder-count="3"><li><a href="{{l.href}}"><span>{{l.label}}</span><span aria-hidden="true">→</span></a></li></sc-for>
</ul></div></article>
</sc-for>
</div>
</section>
<section>
<h2 class="hm-h2">{{hm.whyH}}</h2>
<p class="hm-sub">{{hm.whyP}}</p>
<div class="hm-whys">
<sc-for list="{{hm.whys}}" as="w" hint-placeholder-count="8">
<div class="{{w.cls}}"><button onClick="{{w.pick}}" aria-expanded="{{w.on}}"><span>{{w.q}}</span><span class="hm-sign" aria-hidden="true">{{w.sign}}</span></button>
<sc-if value="{{w.open}}" hint-placeholder-val="{{ false }}"><div class="hm-ans" role="status"><p>{{w.a}}</p><a href="{{w.href}}">{{w.more}} →</a></div></sc-if></div>
</sc-for>
</div>
</section>
<section>
<div class="hm-row"><h2 class="hm-h2">{{hm.shipsH}}</h2><a href="#ships">{{hm.allShips}} →</a></div>
<div class="sk-cards sk-c4">
<sc-for list="{{hm.ships}}" as="c" hint-placeholder-count="8"><a class="sk-card" href="{{c.href}}"><img src="{{c.pic}}" alt="" width="480" height="164" loading="lazy"><span class="sk-cname">{{c.name}}</span><span class="sk-cinfo">{{c.info}}</span></a></sc-for>
</div>
</section>
<section>
<div class="hm-row"><h2 class="hm-h2">{{hm.lessonsH}}</h2><a href="#learn">{{hm.allLessons}} →</a></div>
<div class="sk-cards sk-c4">
<sc-for list="{{hm.lessons}}" as="c" hint-placeholder-count="4"><a class="sk-card" href="{{c.href}}"><img src="{{c.pic}}" alt="" width="480" height="212" loading="lazy"><sc-if value="{{c.done}}" hint-placeholder-val="{{ false }}"><span class="sk-tick" aria-hidden="true">✓</span></sc-if><span class="sk-cname">{{c.name}}</span><span class="sk-cinfo">{{c.info}}</span></a></sc-for>
</div>
</section>
</div>
</sc-if>
<sc-if value="{{isShips}}" hint-placeholder-val="{{ false }}">
<div class="hm">
<div class="sk-chips" role="group" aria-label="{{fl.typeLabel}}"><sc-for list="{{fl.types}}" as="c" hint-placeholder-count="7"><button onClick="{{c.pick}}" aria-pressed="{{c.on}}">{{c.label}}</button></sc-for>
<button class="sk-sort" onClick="{{fl.sort}}" aria-pressed="{{fl.byLen}}">{{fl.sortLabel}}</button></div>
<sc-for list="{{fl.groups}}" as="gr" hint-placeholder-count="6">
<section><h2 class="hm-h2">{{gr.name}} <span class="hm-n">{{gr.n}}</span></h2>
<div class="sk-cards"><sc-for list="{{gr.items}}" as="c" hint-placeholder-count="8"><a class="sk-card" href="{{c.href}}"><img src="{{c.pic}}" alt="" width="480" height="164" loading="lazy"><span class="sk-cname">{{c.name}}</span><span class="sk-cinfo">{{c.info}}</span><span class="sk-cbar" style="{{c.bar}}"></span></a></sc-for></div></section>
</sc-for>
<p class="hm-sub">{{fl.note}}</p>
</div>
</sc-if>
<sc-if value="{{isLessons}}" hint-placeholder-val="{{ false }}">
<div class="hm">
<sc-if value="{{ll.prog.on}}" hint-placeholder-val="{{ false }}"><div class="sk-pbar"><span>{{ll.prog.label}}</span><span aria-hidden="true"><i style="{{ll.prog.bar}}"></i></span><a href="#study/progress">{{ll.prog.more}} →</a></div></sc-if>
<sc-for list="{{ll.groups}}" as="gr" hint-placeholder-count="5">
<section><h2 class="hm-h2">{{gr.name}}</h2>
<div class="sk-cards"><sc-for list="{{gr.items}}" as="c" hint-placeholder-count="6"><a class="sk-card" href="{{c.href}}"><img src="{{c.pic}}" alt="" width="480" height="212" loading="lazy"><sc-if value="{{c.done}}" hint-placeholder-val="{{ false }}"><span class="sk-tick" aria-hidden="true">✓</span></sc-if><span class="sk-cname">{{c.name}}</span><span class="sk-cinfo">{{c.info}}</span></a></sc-for></div></section>
</sc-for>
</div>
</sc-if><!--end HOME-->
''')

CSS = ('/*HOME*/.hm{display:flex;flex-direction:column;gap:38px}.hm-hero{position:relative;overflow:hidden;border-radius:20px;background:#A9CFE1;height:clamp(440px,40vw,540px)}'
       '.hm-scene{position:absolute;inset:0;width:100%;height:100%;display:block}.hm-text{position:absolute;z-index:1;left:36px;top:30px;max-width:min(520px,44%);display:flex;flex-direction:column;gap:12px;pointer-events:none}.hm-text>*{pointer-events:auto}'
       '.hm-kick{margin:0;font-size:12px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:#7E3417}.hm h1{margin:0;font-family:Archivo,sans-serif;font-weight:800;font-size:clamp(32px,3.900vw,50px);line-height:1.04;letter-spacing:-.015em;text-wrap:balance}'
       '.hm-lede{margin:0;font-size:17px;line-height:1.5;color:#12303F}.hm-btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:4px}'
       '.hm-spot text{font:700 17px Inter,system-ui,sans-serif;fill:#FFFDF8;paint-order:stroke;stroke:#0F3047;stroke-width:5px;stroke-linejoin:round}.hm-spot:hover text,.hm-spot:focus-visible text{fill:#FFC58E}.hm-ring{transform-box:fill-box;transform-origin:center;animation:hm-ring 2.400s ease-out infinite}'
       '@keyframes hm-ring{from{transform:scale(1);opacity:1}to{transform:scale(2.600);opacity:0}}@keyframes hm-drift{to{transform:translateX(-60px)}}.hm-c1{animation:hm-drift 40s ease-in-out infinite alternate}.hm-c2{animation:hm-drift 60s ease-in-out infinite alternate-reverse}'
       '.hm-h2{margin:0 0 12px;font-family:Archivo,sans-serif;font-weight:800;font-size:26px;line-height:1.15}.hm-n{font-size:16px;color:#4A5A66;font-weight:600}.hm-sub{margin:-6px 0 14px;color:#33444F}'
       '.hm-row{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 16px}.hm-row a,.hm-ans a{color:#A63C14;font-weight:700;text-decoration:none}.hm-row a:hover,.hm-ans a:hover{text-decoration:underline}'
       '.hm-paths{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}.hm-path{background:#FFFDF8;border:1px solid #D6CFBF;border-radius:16px;overflow:hidden}.hm-path>img{display:block;width:100%;height:auto;aspect-ratio:480/164;object-fit:cover}.hm-path>div{padding:16px 20px 10px}.hm-path h3{margin:0 0 4px;font-family:Archivo,sans-serif;font-size:21px;font-weight:800}.hm-path p{margin:0 0 8px;color:#33444F}'
       '.hm-path ul{list-style:none;margin:0;padding:0}.hm-path li a{display:flex;justify-content:space-between;align-items:center;gap:10px;min-height:44px;border-top:1px solid #ECE6D8;color:#0B2233;font-weight:600;text-decoration:none}.hm-path li a:hover{color:#A63C14}'
       '.hm-whys{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;align-items:start}.hm-why{background:#0B2233;color:#F3F0E8;border-radius:14px}.hm-why.on{background:#FFFDF8;color:#0B2233;box-shadow:inset 0 0 0 2px #E07B2A}'
       '.hm-why>button{display:flex;justify-content:space-between;align-items:center;gap:12px;width:100%;min-height:84px;padding:14px 18px;border:0;background:none;color:inherit;font:700 17px/1.300 Archivo,sans-serif;text-align:left}.hm-sign{flex:none;font-size:26px;line-height:1;color:#E9A26B}.hm-why.on .hm-sign{color:#A63C14}.hm-ans{padding:0 18px 16px}.hm-ans p{margin:0 0 10px;color:#33444F}'
       '.sk-tick{position:absolute;top:8px;right:8px;width:30px;height:30px;border-radius:50%;background:#2E7D4F;color:#FFF;font-weight:800;font-size:17px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 2px #FFFDF8}.sk-pbar{display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;background:#FFFDF8;border:1px solid #D6CFBF;border-radius:14px;padding:10px 18px;color:#0B2233;font-weight:700}.sk-pbar>span:nth-child(2){flex:1 1 160px;height:8px;border-radius:4px;background:#DDD6C6;overflow:hidden}.sk-pbar i{display:block;height:100%;background:#2E7D4F}.sk-pbar a{color:#A63C14;text-decoration:none;min-height:40px;display:inline-flex;align-items:center}'
       '.sk-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}.sk-c4{grid-template-columns:repeat(4,minmax(0,1fr))}.sk-card{position:relative;display:flex;flex-direction:column;overflow:hidden;background:#FFFDF8;border:1px solid #D6CFBF;border-radius:14px;color:#0B2233;text-decoration:none;transition:transform .15s,box-shadow .15s}.sk-card:hover{transform:translateY(-3px);box-shadow:0 8px 22px rgba(11,34,51,.16)}'
       '.sk-card img{display:block;width:100%;height:auto}.sk-cname{padding:10px 14px 0;font-weight:700;line-height:1.3}.sk-cinfo{padding:1px 14px 12px;font-size:13px;color:#4A5A66}.sk-cbar{height:5px;margin-top:auto;background:#E07B2A;border-radius:0 3px 0 0}'
       '.sk-chips{display:flex;flex-wrap:wrap;gap:8px}.sk-chips button{min-height:42px;padding:0 16px;border-radius:999px;border:1px solid #D6CFBF;background:#FFFDF8;color:#0B2233;font:inherit;font-weight:600}.sk-chips button[aria-pressed=true]{background:#0B2233;border-color:#0B2233;color:#F3F0E8}.sk-chips .sk-sort{margin-left:auto;border-color:#0B2233}'
       '.sk-les{display:grid;grid-template-columns:minmax(0,1fr)}@media (min-width:1080px){.sk-les{grid-template-columns:minmax(0,1fr) 372px}.sk-les>*{grid-column:1/-1}.sk-les>.sk-lesA{grid-column:1}.sk-les>.sk-lesB{grid-column:2;flex-direction:column;flex-wrap:nowrap!important;justify-content:space-between;border-left:1px solid #ECE6D8}.sk-les>.sk-lesB>div:first-child{flex:0 1 auto!important}.sk-les>.sk-lesA+.sk-lesB+*{border-top:1px solid #ECE6D8;padding-top:16px!important}}'
       '.sk-next{display:flex;align-items:center;gap:16px;padding:10px;background:#0B2233;color:#F3F0E8;border-radius:16px;text-decoration:none}.sk-next img{width:170px;height:auto;border-radius:9px;flex:none}.sk-next small{display:block;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#E9A26B}.sk-next strong{font:800 21px/1.2 Archivo,sans-serif}.sk-next>span:last-child{margin-left:auto;padding-right:14px;font-size:24px}'
       '.sk-gsec{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}.sk-gpic{display:block;width:calc(100% + 36px);margin:-16px -18px 4px;height:auto;border-radius:11px 11px 0 0}'
       '.sk-qz{display:contents}.sk-qz>*{flex:none!important}.sk-qz>:first-child{order:-1}.sk-qz>:last-child{order:3}'
       '.sk-foot{background:#0B2233;color:#C9D3DA;font-size:14px}.sk-foot>div{max-width:1360px;margin:0 auto;padding:24px 32px;box-sizing:border-box;display:flex;flex-wrap:wrap;gap:8px 26px;align-items:center}.sk-foot a{color:#F3F0E8;font-weight:600;text-decoration:none;display:inline-flex;min-height:40px;align-items:center}.sk-foot a:hover{text-decoration:underline}.sk-foot p{margin:0;flex:1 1 300px;line-height:1.6}.sk-foot p a{min-height:0;display:inline;padding:8px 0;text-decoration:underline;text-underline-offset:3px}.sk-foot nav{display:flex;flex-wrap:wrap;gap:8px}.sk-foot nav a{gap:8px;min-height:44px;padding:0 14px;border:1px solid #4A6273;border-radius:999px}.sk-foot nav a:hover{background:#17364A;text-decoration:none}.sk-foot nav a.ic,.sk-foot a.kn{width:44px;height:44px;min-height:44px;padding:0;box-sizing:border-box;justify-content:center;border:1px solid #4A6273;border-radius:999px}.sk-foot a.kn:hover{background:#17364A;text-decoration:none}.sk-foot .sk-kn{display:flex;gap:8px}@media (max-width:480px){.sk-foot>div>a+a{flex:1 1 calc(100% - 120px)}}'
       '.sk-search input{text-overflow:ellipsis}@media (min-width:761px) and (max-width:1400px){.sk-nav button{padding:0 9px!important;font-size:15px}.sk-topin{gap:16px}.sk-topin>.sk-search{flex-basis:130px}}.sk-next>span:nth-child(2){min-width:0;overflow-wrap:anywhere;hyphens:auto}@media (max-width:760px){.sk-c4{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:900px){.hm{gap:30px}.hm-hero{height:auto;display:flex;flex-direction:column}.hm-text{position:static;max-width:none;padding:22px 20px 0}.hm-lede{font-size:16px}.hm-scene{position:static;height:270px;margin-top:-26px;-webkit-mask-image:linear-gradient(transparent,#000 64px);mask-image:linear-gradient(transparent,#000 64px)}.hm-spot text{font-size:20px}.sk-chips .sk-sort{margin-left:0}.sk-foot>div{padding:20px 18px}}'
       '@media (max-width:400px){.sk-brand{font-size:17px!important;gap:7px!important}.sk-langs{gap:3px!important}}@media (max-width:760px){.sk-page-quiz>p{display:none}.sk-qz .sk-opts{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:8px!important}.sk-qz .sk-opts button{padding:8px 10px!important;font-size:14px;hyphens:auto;overflow-wrap:anywhere}.sk-qz>:first-child{padding:16px!important;gap:12px!important}.sk-qz h3{font-size:21px!important}div:has(>.sk-qz)>div:has(>.sk-pickbtn){order:2}}@media (max-width:600px){.sk-cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.sk-cname{padding:8px 10px 0;font-size:14px;overflow-wrap:anywhere;hyphens:auto}.sk-cinfo{padding:1px 10px 10px;font-size:12px}.hm-why>button{min-height:64px}.sk-next img{width:110px}.sk-next strong{font-size:17px}}'
       '@media (prefers-reduced-motion:reduce){.hm-ring,.hm-c1,.hm-c2{animation:none}.sk-card{transition:none}.sk-card:hover{transform:none}}/*end HOME*/')

JS = r"""/*HOME*/
const picOf = (kind, id) => (typeof window !== 'undefined' && window.SK_BASE || '') + 'pics/' + kind + '/' + id + '.webp';
const LESSON_TOPICS = [
  ['Handling a ship', ['mooring', 'docking', 'engine', 'propulsion', 'propeller', 'resist', 'turning', 'anchoring', 'lights', 'locks', 'pilot', 'navigation', 'tides', 'motions', 'weather']],
  ['Cargo and stability', ['cargo', 'stability', 'hydro', 'damage', 'loadline', 'stowage', 'tankcargo', 'roro', 'securing']],
  ['Building and upkeep', ['shipbuild', 'hogsag', 'materials', 'corrosion', 'magnet']],
  ['Work and safety at sea', ['watch', 'fire', 'enclosed', 'lifeboats', 'radio', 'dive', 'ocean', 'jackup', 'anchorhandling', 'trawl', 'helideck', 'environment']],
  ['New energy and smart ships', ['energy', 'smart']],
  ['Sailing', ['sailing']]];
const topicName = (n) => [t('Handling a ship'), t('Cargo and stability'), t('Building and upkeep'), t('Work and safety at sea'), t('New energy and smart ships'), t('Sailing')][n];
const topicOf = (id) => LESSON_TOPICS.findIndex((x) => x[1].includes(id));
const LESSON_ORDER = LESSON_TOPICS.flatMap((x) => x[1]);
// Length overall in metres, from the size table or from the vessel details.
function lengthOf(sh){
  if (LEN[sh.id]) return LEN[sh.id][0];
  for (const [k, v] of sh.facts || []) if (/^length/i.test(k)) { const m = /(\d+(?:\.\d+)?)/.exec(v.replace(/,/g, '')); if (m) return +m[1]; }
  return null;
}
function shipCard(sh){
  const m = lengthOf(sh), loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase();
  return { id: sh.id, m: m || 0, group: groupOf(sh), name: t(sh.label), href: '#' + sh.id, pic: picOf('ships', sh.id), info: m ? tf('about {m} m long', { m: Math.round(m).toLocaleString(loc) }) : t('Drawing and 3D model'), bar: m ? 'width:' + Math.max(3, m / 3.3).toFixed(1) + '%' : 'display:none' };
}
const lessonCard = (L) => ({ id: L.id, name: L.title, href: '#learn/' + L.id, pic: picOf('lessons', L.id), ...progCard(L.id) });
function whyList(){
  return [
    [t('Why does a ship made of steel float?'), t('Because most of it is air. A ship sinks into the water until it has pushed aside its own weight in water. Then the push from below equals the weight, and it stops sinking.'), 'learn/cargo', t('Cargo and ballast')],
    [t('Why do big ships have a bulb under the bow?'), t('The bulb makes a wave of its own, just ahead of the wave of the bow. The two partly cancel each other. The ship pushes up less water, and burns less fuel.'), 'bulk', t('Bulk carrier')],
    [t('Why is the bottom of a ship often red?'), t('The paint under water keeps weed and barnacles away. For a long time that paint was made with red-brown copper compounds. Other colours exist now, but red has stayed common.'), 'learn/corrosion', t('Rust, paint and anodes')],
    [t('How does a ship stop without brakes?'), t('It turns its propeller the other way, or turns the blades. Even then a big loaded ship can need a few kilometres to stop, so the crew must think far ahead.'), 'learn/propulsion', t('Propulsion and steering')],
    [t('Is it the anchor or the chain that holds a ship?'), t('Both. A long part of the chain lies on the seabed, so it pulls the anchor flat along the bottom. That is how the anchor digs in. With too little chain, it breaks out.'), 'learn/anchoring', t('Anchoring')],
    [t('Can a yacht sail against the wind?'), t('Not straight into it. But it can sail at about 45° to the wind, first on one side and then on the other. In a zigzag it gets there.'), 'learn/sailing/4', t('How a yacht sails')],
    [t('What is the circle with a line on the side of a ship?'), t('It is the load line mark. It shows how deep the ship may lie in the water. Anyone on the quay can see whether too much has been loaded.'), 'learn/loadline', t('Load lines and draught marks')],
    [t('Why does an empty ship carry water?'), t('An empty ship floats too high: its propeller comes near the surface, and the wind catches it. Sea water in the ballast tanks brings it down and keeps it steady.'), 'glossary/ballast', t('Ballast')]];
}
function homeBlock(me, s){
  const by = (id) => SHIPS.find((x) => x.id === id), LS = lessonsData(), les = (id) => LS.find((x) => x.id === id), C = by('container'), part = (n) => t(C.list[n - 1]);
  const L = (href, label) => ({ href: '#' + href, label });
  return { kick: t('Free, in your browser, no account'), h1: t('See how ships work'), lede: tf('Open up {n} ships and boats, watch short animations, and take the wheel yourself.', { n: VESSELS }),
    explore: t('Explore the ships'), surpriseLabel: t('Surprise me'), surprise: () => { let i; do i = Math.floor(Math.random() * SHIPS.length); while (SHIPS[i].group === 'struct' || i === s.ship); me.setState({ view: 'ship', ship: i, part: SHIPS[i].spots[0][0], face: 'side', hover: null, query: '' }); },
    sceneLabel: t('A container ship, cut open to show the holds, off a coast with a lighthouse.'), p1: part(1), p8: part(8), p22: part(22),
    startH: t('Where do you want to start?'), paths: [
      { pic: picOf('ships', 'tallship'), h: t('Just curious'), p: t('Look around, guess and play.'), links: [L('ships', t('All ships in pictures')), L('sail', t('Sail a yacht in 3D')), L('quiz', t('Test yourself in the quiz'))] },
      { pic: picOf('lessons', 'stowage'), h: t('At school'), p: t('Short lessons with questions, and a worksheet to print.'), links: [L('learn/stability', les('stability').title), L('learn/sailing', les('sailing').title), L('learn', t('All lessons'))] },
      { pic: picOf('ships', 'engineroom'), h: t('Studying or working at sea'), p: t('Formulas, worked examples and the machinery itself.'), links: [L('study', t('Formula sheet')), L('study/exam', t('Exam mode')), L('engineroom/3d', t('An engine room in 3D'))] }],
    whyH: t('Why is that?'), whyP: t('Guess first, then open the answer.'),
    whys: whyList().map(([q, a, href, more], i) => { const on = s.why === i; return { q, a, href: '#' + href, more, open: on, on: on ? 'true' : 'false', sign: on ? '−' : '+', cls: on ? 'hm-why on' : 'hm-why', pick: () => me.setState({ why: on ? null : i }) }; }),
    shipsH: t('Look inside a ship'), allShips: tf('All {n} ships', { n: VESSELS }), ships: ['cruise', 'submarine', 'icebreaker', 'carrier', 'tug', 'fireboat', 'jackup', 'lng'].map((id) => shipCard(by(id))),
    lessonsH: t('Watch how it works'), allLessons: tf('All {n} lessons', { n: LS.length }), lessons: ['mooring', 'locks', 'pilot', 'shipbuild'].map((id) => lessonCard(les(id))) };
}
function fleetBlock(me, s, groups){
  const g = s.fGroup || 'all', all = SHIPS.map(shipCard), items = all.filter((c) => g === 'all' || c.group === g), by = (a, b) => b.m - a.m;
  const names = groups;
  return { typeLabel: t('Type of ship'), types: [['all', t('All ships')]].concat(names).map(([id, label]) => ({ label, on: g === id ? 'true' : 'false', pick: () => me.setState({ fGroup: id }) })),
    byLen: s.fLen ? 'true' : 'false', sortLabel: t('Longest first'), sort: () => me.setState({ fLen: !s.fLen }),
    groups: s.fLen ? [{ name: t('Longest first'), n: items.filter((c) => c.m).length, items: items.filter((c) => c.m).sort(by) }]
      : names.map(([id, name]) => ({ name, items: items.filter((c) => c.group === id) })).filter((x) => x.items.length).map((x) => ({ ...x, n: x.items.length })),
    note: t('The drawings are all the same width. The orange bar shows the real length: a full bar is an aircraft carrier of 330 m.') };
}
function lessonsBlock(){
  const LS = lessonsData();
  return { prog: progBar(), groups: LESSON_TOPICS.map(([, ids], n) => ({ name: topicName(n), items: ids.map((id) => lessonCard(LS.find((x) => x.id === id))) })) };
}
/*end HOME*/
"""

s = re.sub(r'<!--HOME-->.*?<!--end HOME-->\n', '', s, flags=re.S)
s = re.sub(r'/\*HOME\*/(?!\n).*?/\*end HOME\*/', '', s, flags=re.S)
s = re.sub(r'/\*HOME\*/\n.*?/\*end HOME\*/\n', '', s, flags=re.S)
s = s.replace('<sc-if value="{{isGloss}}"', TPL + '<sc-if value="{{isGloss}}"', 1)
i = s.index('</style>\n</helmet>')
s = s[:i].rstrip('\n') + CSS + '\n' + s[i:]
s = s.replace('class Component extends DCLogic', JS + 'class Component extends DCLogic', 1)
P.write_text(s, encoding='utf-8')
print('installed the front page and the galleries')
