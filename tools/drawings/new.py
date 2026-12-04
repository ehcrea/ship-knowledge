"""Aircraft carrier and cutter suction dredger drawings (1000x340)."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, _HERE)
from offshore import lattice, windows  # noqa: E402
from cargo import hull, cut, prop, rudder, house, mast, anchor  # noqa: E402
from other import masked, tbox  # noqa: E402
from detail import jet, helicopter, boiler, gas_turbine, diesel, gearbox, pump, winch  # noqa: E402

STK = 'stroke="#0B2233"'

# ---------- Aircraft carrier (CTOL) ----------
k = 'cvn'
W = 240
d = ('M64 112 L940 112 Q966 140 970 176 Q972 214 952 246 Q980 258 960 282 Q920 294 860 292 '
     'L170 292 Q120 290 104 266 L66 240 Q52 200 64 112 Z')
parked = ''.join(jet(x, 70, 62) for x in (290, 360, 430, 500))
hangar = ''.join(jet(x, 140, 70, '#A9B5BD') for x in (190, 400, 480)) + helicopter(280, 140, 80)
carrier = masked(k, W, d, f'''
{hull(k, d, W, top='#8E9CA5', bottom='#5A2A22', boot='#0B2233')}
<path d="M40 110 L64 112 L64 140 Z M970 110 L940 112 L966 150 Z" fill="#6F7F89"></path>
{cut(k, 150, 118, 680, 62)}
<rect x="150" y="174" width="680" height="6" fill="#4A5A66"></rect>
{hangar}
<rect x="600" y="118" width="66" height="62" fill="#C9D3DA"></rect>
{cut(k, 300, 196, 300, 88)}
{boiler(318, 212, 34, 62)}{boiler(362, 212, 34, 62)}
{gas_turbine(410, 224, 90, 46)}{gas_turbine(500, 224, 90, 46)}
<rect x="14" y="94" width="976" height="14" fill="#4A5A66" {STK} stroke-width="1.5"></rect>
<path d="M30 101 H980" stroke="#F3F0E8" stroke-width="1.5" stroke-dasharray="14 10"></path>
<path d="M780 98 H984" stroke="#E2B13C" stroke-width="2.5"></path>
<g stroke="#0B2233" stroke-width="2">''' + ''.join(f'<line x1="{x}" y1="90" x2="{x}" y2="96"></line>' for x in (120, 150, 180, 210)) + f'''</g>
<path d="M114 94 Q165 88 216 94" fill="none" stroke="#0B2233" stroke-width="1.2"></path>
<path d="M846 94 L856 76 L862 78 L854 94 Z" fill="#A9B5BD" {STK} stroke-width="1"></path>
{jet(862, 74, 92, '#8E9CA5')}
<g fill="#FFFFFF" opacity=".75"><circle cx="800" cy="90" r="7"></circle><circle cx="814" cy="86" r="5"></circle><circle cx="826" cy="90" r="4"></circle></g>
{parked}
<rect x="640" y="40" width="96" height="54" fill="#A9B5BD" {STK} stroke-width="1.5"></rect>
<rect x="648" y="48" width="80" height="10" fill="#0B2233"></rect>
{windows(648, 732, [66, 80], 10, 6, '#1C3A4F')}
<path d="M690 40 L686 8 L706 8 L702 40 Z" fill="#8E9CA5" {STK} stroke-width="1"></path>
<circle cx="696" cy="10" r="8" fill="#F3F0E8" {STK} stroke-width="1"></circle>
<rect x="670" y="24" width="52" height="5" fill="#4A5A66"></rect>
<g>{jet(604, 136, 58, '#A9B5BD')}</g>
<rect x="598" y="156" width="70" height="5" fill="#0B2233"></rect>
<g stroke="#4A5A66" stroke-width="2"><line x1="598" y1="108" x2="598" y2="156"></line><line x1="668" y1="108" x2="668" y2="156"></line></g>
<g fill="#F3F0E8" {STK} stroke-width="1"><path d="M70 120 l0 -6 q8 -8 16 0 l0 6 Z"></path><path d="M930 122 l0 -6 q8 -8 16 0 l0 6 Z"></path></g>
{jet(2, 52, 80, '#8E9CA5')}
<path d="M30 72 L44 80" stroke="#0B2233" stroke-width="1.5"></path>
{prop(132, 268)}{prop(176, 270, .9)}{rudder(84, 246, 42)}
''')

# ---------- Cutter suction dredger ----------
k = 'csd'
W = 226
d = 'M140 190 L866 190 L878 198 L878 262 L150 262 L140 250 Z'
floaters = ''.join(f'<ellipse cx="{x}" cy="226" rx="15" ry="7" fill="#E07B2A" {STK} stroke-width="1"></ellipse>' for x in range(24, 140, 34))
csd = masked(k, W, d, f'''
<path d="M820 340 L840 318 Q880 312 920 330 L960 318 Q980 300 1000 296 L1000 340 Z" fill="#9C8C70"></path>
<path d="M0 222 H140" stroke="#4A5A66" stroke-width="6"></path>
{floaters}
<g>
<rect x="172" y="56" width="12" height="276" fill="#4A5A66" {STK} stroke-width="1"></rect>
<rect x="206" y="24" width="12" height="230" fill="#4A5A66" {STK} stroke-width="1"></rect>
<g fill="#E2B13C">''' + ''.join(f'<rect x="172" y="{y}" width="12" height="6"></rect>' for y in range(64, 180, 22)) + ''.join(f'<rect x="206" y="{y}" width="12" height="6"></rect>' for y in range(32, 180, 22)) + f'''</g>
</g>
{hull(k, d, W, top='#E2B13C', bottom='#7A2E1F', boot='#0B2233')}
{cut(k, 250, 196, 290, 62)}
{diesel(262, 204, 92, 50, 'right')}{gearbox(362, 214, 22, 36)}
<line x1="384" y1="236" x2="404" y2="236" stroke="#4A5A66" stroke-width="4"></line>
{pump(404, 196, 56, 62)}
<path d="M460 214 H530 V176" fill="none" stroke="#4A5A66" stroke-width="5"></path>
<path d="M404 250 H150" fill="none" stroke="#4A5A66" stroke-width="5" clip-path="url(#hc{k})"></path>
<rect x="160" y="168" width="70" height="22" fill="#8E9CA5" {STK} stroke-width="1.5"></rect>
<g fill="#0B2233"><circle cx="178" cy="186" r="4"></circle><circle cx="212" cy="186" r="4"></circle></g>
<g stroke="#4A5A66" stroke-width="1.5"><line x1="160" y1="168" x2="230" y2="190"></line><line x1="230" y1="168" x2="160" y2="190"></line></g>
{tbox(430, 140, 150, 50)}
{windows(438, 576, [150, 166])}
<rect x="600" y="100" width="110" height="90" fill="#F3F0E8" {STK} stroke-width="1.5"></rect>
<path d="M604 106 H706 L712 130 H598 Z" fill="#0B2233"></path>
{windows(608, 704, [144, 160, 176])}
<rect x="594" y="96" width="122" height="6" fill="#4A5A66"></rect>
{mast(660, 66, 96)}
{winch(736, 164, 70, 26, 2)}
<g stroke="#E2B13C" stroke-width="7" fill="none"><path d="M820 190 L846 92 L872 190"></path></g>
<line x1="846" y1="92" x2="900" y2="270" stroke="#4A5A66" stroke-width="2"></line>
<g stroke="#0B2233" stroke-width="3"><line x1="790" y1="228" x2="950" y2="304"></line><line x1="800" y1="214" x2="960" y2="290"></line></g>
<g stroke="#0B2233" stroke-width="1.5">''' + ''.join(f'<line x1="{790+i*16}" y1="{228+i*7.6}" x2="{800+(i+1)*16}" y2="{214+(i+1)*7.6}"></line>' for i in range(9)) + f'''</g>
<circle cx="796" cy="222" r="9" fill="#4A5A66" {STK} stroke-width="1.5"></circle>
{pump(860, 236, 28, 40)}
<path d="M944 298 L994 312 L986 334 L944 316 Z" fill="#C9A34E" {STK} stroke-width="1.5"></path>
<g stroke="#0B2233" stroke-width="1.5" fill="none"><path d="M952 300 Q962 320 950 318 M966 304 Q976 324 964 322 M980 308 Q990 328 978 326"></path></g>
<circle cx="944" cy="306" r="8" fill="#4A5A66" {STK} stroke-width="1"></circle>
''', seabed=True)

NEW_SVGS = {'carrier': carrier, 'cutterdredger': csd}
