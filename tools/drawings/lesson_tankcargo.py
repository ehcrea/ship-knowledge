"""How it works: tanker cargo (an-tank). Discharging at a terminal: arm connected, pumps, inert gas, empty and higher."""
from lessonkit import N, SKY, SEA, WAVE, CREAM, RUST, STEEL, GREY, YELLOW, labels, step_css, wrap_svg, install

WL = 290
TANKS = [336 + 110 * i for i in range(5)]   # left edges, 100 wide
TY0, TY1 = 246, 312                         # tank top and bottom
PIPE = 100                                  # pipeline height
MX = 560                                    # manifold
OIL, GAS = '#5B3A1E', '#B9C0C6'
RISE = (12, 24)                             # ship rises after steps 2 and 3
LEVEL = (0.45, 0.06)                        # oil left in the tanks after steps 2 and 3


def ship():
    o = ['<g class="tk-ship">',
         f'<path d="M232,236 H900 L936,226 L922,300 Q915,320 890,320 H262 Q236,320 233,296 Z" fill="#3D5A6C" stroke="{N}" stroke-width="2.4"></path>',
         f'<path d="M233,{WL} H926 L922,300 Q915,320 890,320 H262 Q236,320 233,296 Z" fill="{RUST}"></path>',
         f'<path d="M232,236 H900 L936,226 L922,300 Q915,320 890,320 H262 Q236,320 233,296 Z" fill="none" stroke="{N}" stroke-width="2.4"></path>',
         # superstructure and funnel aft
         f'<rect x="242" y="160" width="58" height="76" fill="{CREAM}" stroke="{N}" stroke-width="2"></rect>',
         ''.join(f'<rect x="{248 + k * 13}" y="{y}" width="8" height="7" fill="#9FB3BF"></rect>' for k in range(4) for y in (170, 190, 210)),
         f'<rect x="236" y="150" width="70" height="10" fill="{CREAM}" stroke="{N}" stroke-width="1.8"></rect>',
         f'<path d="M262,150 V128 H282 V150" fill="{RUST}" stroke="{N}" stroke-width="1.8"></path>',
         # pump room
         f'<rect x="304" y="{TY0}" width="26" height="{TY1 - TY0}" fill="#E3E7EA" stroke="{N}" stroke-width="1.4"></rect>',
         ''.join(f'<circle class="tk-pump" cx="317" cy="{y}" r="7" fill="{STEEL}" stroke="{N}" stroke-width="1.4"></circle>' for y in (270, 296))]
    for x in TANKS:   # cut-away tanks: empty, inert gas, oil
        o.append(f'<rect x="{x}" y="{TY0}" width="100" height="{TY1 - TY0}" fill="#F4F6F7" stroke="{N}" stroke-width="1.4"></rect>'
                 f'<rect class="tk-gas" x="{x}" y="{TY0}" width="100" height="{TY1 - TY0}" fill="{GAS}"></rect>'
                 f'<rect class="tk-oil" x="{x}" y="{TY0}" width="100" height="{TY1 - TY0}" fill="{OIL}"></rect>'
                 f'<rect x="{x}" y="{TY0}" width="100" height="{TY1 - TY0}" fill="none" stroke="{N}" stroke-width="1.4"></rect>')
    # deck pipes: cargo line to the manifold, inert gas main with a branch into each tank
    o.append(f'<path d="M330,{TY1 - 6} H336 M317,{TY0} V230 H{MX}" stroke="{N}" stroke-width="3" fill="none"></path>')
    o.append(f'<path d="M290,226 H880 ' + ' '.join(f'M{x + 50},226 V{TY0}' for x in TANKS) + f'" stroke="#7D8A93" stroke-width="2.4" fill="none"></path>')
    o.append(f'<path class="tk-ig flow" d="M290,226 H880" stroke="#E8EDF0" stroke-width="1.4" fill="none"></path>')
    o.append(f'<rect x="{MX - 6}" y="212" width="12" height="24" fill="{STEEL}" stroke="{N}" stroke-width="1.6"></rect><path d="M{MX - 9},212 H{MX + 9}" stroke="{N}" stroke-width="3"></path>')
    o.append('</g>')
    return ''.join(o)


def svg():
    o = [f'<rect x="0" y="0" width="1000" height="440" fill="{SKY}"></rect>',
         f'<rect x="200" y="{WL}" width="800" height="{440 - WL}" fill="{SEA}"></rect>',
         f'<path d="M200,{WL} ' + ' '.join('q12,-5 24,0 t24,0' for _ in range(17)) + f'" fill="none" stroke="{WAVE}" stroke-width="2"></path>',
         f'<path d="M0,250 H200 L214,440 H0 Z" fill="#D8CCB0" stroke="#8E7A50" stroke-width="1.5"></path>',
         # shore tank
         f'<rect x="30" y="160" width="140" height="90" fill="#E6EAEC" stroke="{N}" stroke-width="2"></rect>',
         f'<rect class="tk-shore" x="30" y="160" width="140" height="90" fill="{OIL}"></rect>',
         f'<rect x="30" y="160" width="140" height="90" fill="none" stroke="{N}" stroke-width="2"></rect><path d="M30,160 Q100,140 170,160" fill="#E6EAEC" stroke="{N}" stroke-width="2"></path>',
         # trestle pipeline and the loading arm tower (behind the ship)
         f'<path d="M120,{PIPE} V250 M190,{PIPE} V250" stroke="{GREY}" stroke-width="4"></path>',
         f'<rect x="592" y="{PIPE - 8}" width="16" height="190" fill="{GREY}" stroke="{N}" stroke-width="1.6"></rect>',
         f'<path d="M600,{PIPE} H100 V160" stroke="{N}" stroke-width="5" fill="none"></path>',
         f'<path class="tk-flow flow" d="M{MX},212 V{PIPE} H100 V160" stroke="#C08A4A" stroke-width="2.4" fill="none"></path>',
         ship(),
         # the arm's drop to the manifold: shortens as the ship rises, lifts off in step 4
         f'<path d="M600,{PIPE} H{MX}" stroke="{YELLOW}" stroke-width="7" stroke-linecap="round"></path>',
         f'<g class="tk-arm"><path d="M{MX},{PIPE} V212" stroke="{YELLOW}" stroke-width="7" vector-effect="non-scaling-stroke"></path>'
         f'<path class="tk-flow2 flow" d="M{MX},212 V{PIPE}" stroke="#C08A4A" stroke-width="2.4" fill="none" vector-effect="non-scaling-stroke"></path></g>']
    L = [(612, 84, 'start', 1, 3, 'arm'), (546, 204, 'end', 1, 3.5, 'manifold'), (605, 348, 'middle', 1, 4, 'tanks'), (100, 280, 'middle', 1, 4.5, 'shoreTank'),
         (317, 348, 'middle', 2, 1, 'pumps'), (350, 84, 'middle', 2, 2.5, 'ashore'),
         (760, 176, 'middle', 3, 1.5, 'inertGas'),
         (612, 84, 'start', 4, 1, 'off'), (605, 380, 'middle', 4, 3, 'higher')]
    o.append(labels('tk', L))
    return wrap_svg(''.join(o))


S = '.an.an-tank'
h = TY1 - TY0
a2, a3 = (212 - RISE[0] - PIPE) / (212 - PIPE), (212 - RISE[1] - PIPE) / (212 - PIPE)
CSS = ''.join([
    step_css(S, 4),
    f'{S} .tk-oil{{transform-box:fill-box;transform-origin:50% 100%}}{S} .tk-shore{{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(.12)}}',
    f'{S} .tk-gas,{S} .tk-flow,{S} .tk-flow2,{S} .tk-ig{{opacity:0}}',
    f'{S} .tk-arm{{transform-origin:{MX}px {PIPE}px}}',
    # step 2: pumps run, oil goes ashore, ship rises a little
    f'{S}.r2 .tk-oil{{transform:scaleY({LEVEL[0]})}}{S}.c2 .tk-oil{{animation:tk-o2 6s 1s ease-in-out both}}@keyframes tk-o2{{from{{transform:none}}to{{transform:scaleY({LEVEL[0]})}}}}',
    f'{S}.r2 .tk-shore{{transform:scaleY(.55)}}{S}.c2 .tk-shore{{animation:tk-s2 6s 1s ease-in-out both}}@keyframes tk-s2{{from{{transform:scaleY(.12)}}to{{transform:scaleY(.55)}}}}',
    f'{S}.r2 .tk-ship{{transform:translateY(-{RISE[0]}px)}}{S}.c2 .tk-ship{{animation:tk-r2 6s 1s ease-in-out both}}@keyframes tk-r2{{from{{transform:none}}to{{transform:translateY(-{RISE[0]}px)}}}}',
    f'{S}.r2 .tk-arm{{transform:scaleY({a2:.4f})}}{S}.c2 .tk-arm{{animation:tk-a2 6s 1s ease-in-out both}}@keyframes tk-a2{{from{{transform:none}}to{{transform:scaleY({a2:.4f})}}}}',
    f'{S}.c2 .tk-flow,{S}.c3 .tk-flow{{opacity:1}}'
    f'{S}.c2 .tk-pump,{S}.c3 .tk-pump{{animation:an-pulse 1s ease-in-out infinite}}',
    f'{S}.c2 .tk-flow2,{S}.c3 .tk-flow2{{opacity:1}}',
    # step 3: inert gas fills the space; more oil out
    f'{S}.r3 .tk-gas{{opacity:1}}{S}.c3 .tk-gas{{animation:an-fade 3s 1s both}}{S}.c3 .tk-ig{{animation:an-flow .6s linear infinite,an-fade .5s .5s both}}',
    f'{S}.r3 .tk-oil{{transform:scaleY({LEVEL[1]})}}{S}.c3 .tk-oil{{animation:tk-o3 6s 1s ease-in-out both}}@keyframes tk-o3{{from{{transform:scaleY({LEVEL[0]})}}to{{transform:scaleY({LEVEL[1]})}}}}',
    f'{S}.r3 .tk-shore{{transform:scaleY(.9)}}{S}.c3 .tk-shore{{animation:tk-s3 6s 1s ease-in-out both}}@keyframes tk-s3{{from{{transform:scaleY(.55)}}to{{transform:scaleY(.9)}}}}',
    f'{S}.r3 .tk-ship{{transform:translateY(-{RISE[1]}px)}}{S}.c3 .tk-ship{{animation:tk-r3 6s 1s ease-in-out both}}@keyframes tk-r3{{from{{transform:translateY(-{RISE[0]}px)}}to{{transform:translateY(-{RISE[1]}px)}}}}',
    f'{S}.r3 .tk-arm{{transform:scaleY({a3:.4f})}}{S}.c3 .tk-arm{{animation:tk-a3 6s 1s ease-in-out both}}@keyframes tk-a3{{from{{transform:scaleY({a2:.4f})}}to{{transform:scaleY({a3:.4f})}}}}',
    # step 4: the arm lifts off and swings clear
    f'{S}.r4 .tk-arm{{transform:scaleY(.3)}}{S}.c4 .tk-arm{{animation:tk-off 2.5s .5s ease-in-out both}}@keyframes tk-off{{from{{transform:scaleY({a3:.4f})}}to{{transform:scaleY(.3)}}}}',
    f'{S}.r4 .tk-oil{{transform:scaleY(0)}}{S}.c4 .tk-oil{{animation:tk-o4 1s both}}@keyframes tk-o4{{from{{transform:scaleY({LEVEL[1]})}}to{{transform:scaleY(0)}}}}',
])

ENTRY = """{ id: 'tankcargo', cls: 'an-tank', ms: 8500, words: ['draught', 'deck', 'ballast'], title: t('Tanker cargo'), steps: [
      [t('At the terminal'), t('An oil tanker lies alongside a terminal. A loading arm, or a cargo hose, is connected to the manifold in the middle of the deck. From there, pipes run to every cargo tank.')],
      [t('Pumping ashore'), t('To discharge, the ship\\'s own cargo pumps, low down in the pump room, push the oil up through the pipes and the loading arm into the tanks ashore. To load, it works the other way round: pumps ashore push the oil on board.')],
      [t('Inert gas'), t('The space the oil leaves in a tank must not fill with air, because oil vapour mixed with air can explode. So inert gas, cleaned exhaust gas with very little oxygen in it, is blown in to fill that space.')],
      [t('Empty and light'), t('The last oil is drained from the bottom of each tank, and the arm is disconnected. An empty tanker floats much higher, so she has been taking on ballast water while the oil was pumped out. She needs it for the voyage to her next cargo.')]] },"""

LABELS = ("tk_arm: t('Loading arm'), tk_manifold: t('Manifold'), tk_tanks: t('Cargo tanks'), tk_shoreTank: t('Shore tank'), tk_pumps: t('Cargo pumps'), "
          "tk_ashore: t('Oil pumped ashore'), tk_inertGas: t('Inert gas fills the tanks'), tk_off: t('Arm disconnected'), tk_higher: t('The empty ship floats higher')")

if __name__ == '__main__':
    install('tankcargo', 'anchorhandling', svg(), CSS, ENTRY, LABELS, 4)
