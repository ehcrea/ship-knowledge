"""How it works: steps 5 to 9 of 'Lights and rules of the road': the steady bearing, who gives way to whom, a narrow channel, whistle signals, fog.
The first four steps are written by hand in Main.dc.html; this puts its drawing, steps, labels and CSS between ROR markers. Run again to replace them.
The rules were read in the text of COLREGs 1972 on Wikisource (Rules 5 to 19 and 24 to 35); tools/tests/road.test.mjs checks the drawn bearings."""
import re
from lessonkit import P, labels, step_css, arrow

NIGHT, CR, OR, RED, GRN, BLK = '#0E2A3F', '#F3F0E8', '#E9A26B', '#FF4B4B', '#3BD16F', '#05121C'
HULL = 'M0,-30 C8,-21 9,-12 9,-3 L9,26 L-9,26 L-9,-3 C-9,-12 -8,-21 0,-30 Z'


def ship(x, y, h, c=CR, cls='', op=1, k=1, extra=''):
    return f'<g transform="translate({x} {y}) rotate({h}) scale({k})" opacity="{op}"{extra}><g class="{cls}"><path d="{HULL}" fill="#12304A" stroke="{c}" stroke-width="{2.6 / k:.2f}"></path></g></g>'


# step 5: own ship goes up, the other to the left; three moments in each panel. The test reads these numbers.
OWN5 = [[(220, 370), (220, 295), (220, 220)], [(720, 370), (720, 295), (720, 220)]]
OTH5 = [[(445, 145), (370, 145), (295, 145)], [(945, 145), (825, 145), (705, 145)]]


def bearing():
    o = ['<g class="rr-s rr-s5">', f'<path d="M500,20 V425" stroke="{CR}" stroke-width="1.4" stroke-dasharray="5 7" opacity=".5"></path>']
    for own, oth in zip(OWN5, OTH5):
        for i, ((a, b), (c, d)) in enumerate(zip(own, oth)):
            o.append(f'<g class="o5" style="--d: {.4 + i * 1.3:.1f}s"><path d="M{a},{b} L{c},{d}" stroke="#FFD166" stroke-width="2.4" stroke-dasharray="8 6"></path>'
                     + ship(a, b, 0, OR, op=.55 + .225 * i, k=.95) + ship(c, d, 270, CR, op=.55 + .225 * i, k=.95) + '</g>')
    return ''.join(o) + '</g>'


COL = [185, 362, 540, 717, 895]
dot = lambda x, y, c, r=9: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"></circle>'
ball = lambda x, y: f'<circle cx="{x}" cy="{y}" r="13" fill="{BLK}" stroke="{CR}" stroke-width="2"></circle>'
poly = lambda p: f'<path d="M{p} Z" fill="{BLK}" stroke="{CR}" stroke-width="2" stroke-linejoin="round"></path>'


def order():
    o = ['<g class="rr-s rr-s6">']
    for i, x in enumerate(COL):
        o.append(f'<rect class="o6" style="--d: {.2 + i * .7:.1f}s" x="{x - 82}" y="80" width="164" height="284" rx="12" fill="#17384F" stroke="#35566B" stroke-width="1.5"></rect>')
    g = [ball(COL[0], 118) + ball(COL[0], 152) + dot(COL[0], 220, RED) + dot(COL[0], 250, RED),
         ball(COL[1], 106) + poly(f'{COL[1]},121 L{COL[1] + 12},137 L{COL[1]},153 L{COL[1] - 12},137') + ball(COL[1], 168) + dot(COL[1], 210, RED) + dot(COL[1], 236, '#FFFFFF') + dot(COL[1], 262, RED),
         poly(f'{COL[2] - 15},108 L{COL[2] + 15},108 L{COL[2]},135') + poly(f'{COL[2] - 15},162 L{COL[2] + 15},162 L{COL[2]},135') + dot(COL[2], 220, GRN) + dot(COL[2], 250, '#FFFFFF'),
         f'<path d="M{COL[3] - 10},135 h20" stroke="{CR}" stroke-width="3"></path>' + dot(COL[3] - 18, 236, GRN) + dot(COL[3] + 18, 236, RED),
         f'<path d="M{COL[4] - 10},135 h20" stroke="{CR}" stroke-width="3"></path>' + dot(COL[4], 210, '#FFFFFF') + dot(COL[4] - 18, 248, GRN) + dot(COL[4] + 18, 248, RED)]
    # the ships themselves, from the side
    hull = lambda x: f'<path d="M{x - 50},322 H{x + 54} L{x + 42},346 H{x - 44} Z" fill="#12304A" stroke="{CR}" stroke-width="2.2" stroke-linejoin="round"></path>'
    s = [hull(COL[0]) + f'<path d="M{COL[0] - 40},322 v-20 h26 v20" fill="none" stroke="{CR}" stroke-width="2.2"></path><path d="M{COL[0] + 6},302 l16,14 m0,-14 l-16,14" stroke="{RED}" stroke-width="4" stroke-linecap="round"></path>',
         hull(COL[1]) + f'<path d="M{COL[1] + 14},322 v-22 h26 v22 M{COL[1] - 30},322 L{COL[1] - 62},296 V340" fill="none" stroke="{CR}" stroke-width="2.2"></path>',
         hull(COL[2]) + f'<path d="M{COL[2] + 14},322 v-20 h24 v20 M{COL[2] - 34},322 v-28" fill="none" stroke="{CR}" stroke-width="2.2"></path><path d="M{COL[2] - 34},294 L{COL[2] - 74},340" stroke="{CR}" stroke-width="1.6" stroke-dasharray="4 3"></path>',
         hull(COL[3]) + f'<path d="M{COL[3]},322 V284 L{COL[3] + 36},318 Z M{COL[3] - 4},318 V288 L{COL[3] - 34},318 Z" fill="{CR}" stroke="{CR}" stroke-width="1.5"></path>',
         hull(COL[4]) + f'<path d="M{COL[4] - 40},322 v-30 h26 v30 M{COL[4] - 6},322 v-12 h40 v12" fill="none" stroke="{CR}" stroke-width="2.2"></path>']
    for i in range(5):
        o.append(f'<g class="o6" style="--d: {.4 + i * .7:.1f}s">{g[i]}{s[i]}</g>')
    o.append(arrow(970, 386, 460, 386, 'o6', OR, 4, 14))
    return ''.join(o) + '</g>'


def channel():
    o = ['<g class="rr-s rr-s7">', '<rect x="0" y="95" width="1000" height="200" fill="#1B4966"></rect>', f'<path d="M0,195 H1000" stroke="{CR}" stroke-width="1.6" stroke-dasharray="14 12" opacity=".5"></path>']
    # entering from sea at the left: red to port (above), green to starboard (below)
    for x in (120, 380, 640, 900):
        o.append(f'<rect x="{x - 9}" y="80" width="18" height="24" fill="{RED}" stroke="{CR}" stroke-width="1.5"></rect><path d="M{x},284 L{x + 12},308 H{x - 12} Z" fill="{GRN}" stroke="{CR}" stroke-width="1.5"></path>')
    o.append(f'<g class="rr-go">{ship(300, 255, 90, CR, k=1.9)}</g><g class="rr-back">{ship(700, 138, 270, CR, k=1.9)}</g>')
    o.append(f'<g transform="translate(640 372)"><path d="M0,-28 C10,-14 10,8 6,20 H-6 C-10,8 -10,-14 0,-28 Z" fill="#12304A" stroke="{OR}" stroke-width="2.6"></path><path d="M0,-12 C14,-4 16,8 12,20" fill="none" stroke="{OR}" stroke-width="4" stroke-linecap="round"></path></g>')
    return ''.join(o) + '</g>'


def blasts(x, y, code, d, cls):
    """code: s = a short blast (a dot), l = a long one (a bar), b = a bell. Each lights up in turn."""
    o = []
    for i, c in enumerate(code):
        w = {'s': 20, 'l': 84, 'b': 26}[c]
        st = f'class="{cls}" style="--d: {d + i * .45:.2f}s"'
        if c == 'b':
            o.append(f'<path {st} d="M{x + 13},{y - 15} C{x + 23},{y - 12} {x + 20},{y} {x + 27},{y + 9} H{x - 1} C{x + 6},{y} {x + 3},{y - 12} {x + 13},{y - 15} Z M{x + 9},{y + 11} a4,4 0 0 0 8,0 Z" fill="#FFD166"></path>')
        else:
            o.append(f'<rect {st} x="{x}" y="{y - 10}" width="{w}" height="20" rx="10" fill="#FFD166"></rect>')
        x += w + 12
    return ''.join(o)


Y8 = (105, 180, 255, 330)
Y9 = (112, 184, 256, 328)


def whistle():
    o = ['<g class="rr-s rr-s8">'] + [f'<rect x="40" y="{y - 30}" width="920" height="60" rx="12" fill="#17384F"></rect>' for y in Y8]
    return ''.join(o) + ''.join(blasts(66, y, c, .4 + i * 1.6, 'o8') for i, (y, c) in enumerate(zip(Y8, ('s', 'ss', 'sss', 'sssss')))) + '</g>'


def fog():
    o = ['<g class="rr-s rr-s9">'] + [f'<rect x="40" y="{y - 30}" width="920" height="60" rx="12" fill="#2B4A5C"></rect>' for y in Y9]
    o.append('<g class="rr-fog" fill="#C9D3DA" opacity=".10"><ellipse cx="200" cy="70" rx="330" ry="50"></ellipse><ellipse cx="820" cy="210" rx="360" ry="70"></ellipse><ellipse cx="330" cy="390" rx="420" ry="60"></ellipse></g>')
    return ''.join(o) + ''.join(blasts(66, y, c, .4 + i * 1.6, 'o9') for i, (y, c) in enumerate(zip(Y9, ('l', 'll', 'lss', 'bbbbb')))) + '</g>'


L = [(250, 44, 'middle', 5, .3, 'same'), (750, 44, 'middle', 5, .3, 'other'), (250, 88, 'middle', 5, 3.6, 'hit'), (750, 88, 'middle', 5, 3.6, 'clear'), (196, 376, 'end', 5, .3, 'you'), (696, 376, 'end', 5, .3, 'you2'),
     (COL[0], 34, 'middle', 6, .2, 'nuc'), (COL[1], 64, 'middle', 6, .9, 'ram'), (COL[2], 34, 'middle', 6, 1.6, 'fish'), (COL[3], 64, 'middle', 6, 2.3, 'sail'), (COL[4], 34, 'middle', 6, 3, 'pow'),
     (12, 141, 'start', 6, .4, 'day'), (12, 242, 'start', 6, .4, 'night'), (640, 422, 'middle', 6, 4, 'gives'),
     (300, 212, 'middle', 7, .4, 'keep'), (700, 188, 'middle', 7, .4, 'keep2'), (680, 384, 'start', 7, 1.6, 'wait'), (30, 60, 'start', 7, .8, 'red'), (30, 344, 'start', 7, .8, 'green'),
     (500, 46, 'middle', 8, .2, 'short')] + [(270, y + 7, 'start', 8, .6 + i * 1.6, f'w{i + 1}') for i, y in enumerate(Y8)] + [(500, 408, 'middle', 8, 7, 'long')] \
    + [(500, 58, 'middle', 9, .2, 'every')] + [(270, y + 7, 'start', 9, .6 + i * 1.6, f'f{i + 1}') for i, y in enumerate(Y9)] + [(500, 408, 'middle', 9, 7, 'noright')]
SVG = '<g class="rr">' + bearing() + order() + channel() + whistle() + fog() + labels('rr', L) + '</g>'

S = '.an.an-lights'
CSS = (step_css(S, 9) + f'{S} .rr-s{{display:none}}' + ''.join(f'{S}.c{i} .rr-s{i}{{display:inline}}' for i in range(5, 10))
       + f'{S}.c7 .rr-go{{animation:rr-go 9s linear infinite}}{S}.c7 .rr-back{{animation:rr-back 9s linear infinite}}'
       '@keyframes rr-go{from{transform:translateX(-330px)}to{transform:translateX(330px)}}@keyframes rr-back{from{transform:translateX(330px)}to{transform:translateX(-330px)}}'
       f'{S}.c9 .rr-fog{{animation:rr-fog 9s ease-in-out infinite alternate}}@keyframes rr-fog{{from{{transform:translateX(-60px)}}to{{transform:translateX(60px)}}}}')

STEPS = """
      [t('Is there a risk?'), t('Take the compass bearing of the other ship a few times. If it hardly changes while she comes closer, you will collide. If you are not sure, act as if there is a risk. The ship that gives way acts early and with one large turn that the other can see. The other keeps her course and speed, but if nothing happens she must act herself.')],
      [t('Who gives way to whom'), t('The ship that can move most freely keeps clear. A power-driven ship gives way to a sailing vessel, both give way to a vessel that is fishing, and all three to a ship that cannot steer or is held by her work, such as laying a cable. Between those last two there is no order. Shapes by day and lights at night tell you which is which. Two rules go first: whoever overtakes keeps clear, and in a narrow channel step 7 counts.')],
      [t('In a narrow channel'), t('Every ship keeps close to the edge on her own starboard side. Boats shorter than 20 m and sailing vessels must not hinder a ship that can sail safely only inside the channel. Vessels that are fishing must not hinder anyone who sails in it. So here the yacht waits, even under sail. At a bend where you cannot see round the corner, sound one long blast. A ship coming the other way answers with one.')],
      [t('Talking with the whistle'), t('Ships that can see each other tell with the whistle what they are doing. A short blast lasts about one second, a long one four to six seconds. Five or more short, quick blasts mean: I do not understand you, or I doubt that you are doing enough to avoid a collision.')],
      [t('In fog'), t('In fog ships cannot see each other, and then the order of step 6 does not count: everybody is careful. All sail at a safe speed, with the engine ready, and sound a signal. If you hear one from ahead, slow down until you can only just steer. If you see a ship ahead only on the radar, do not turn to port for her, unless you are overtaking her.')]"""

LABELS = ("rr_same: t('The bearing stays the same'), rr_other: t('The bearing changes'), rr_hit: t('They will collide'), rr_clear: t('She passes ahead'), rr_you: t('You'), rr_you2: t('You'), "
          "rr_nuc: t('Cannot steer'), rr_ram: t('Held by her work'), rr_fish: t('Fishing'), rr_sail: t('Sailing'), rr_pow: t('Under engine'), rr_day: t('By day'), rr_night: t('At night'), rr_gives: t('These three give way to everyone further left'), "
          "rr_keep: t('Keep to starboard'), rr_keep2: t('Keep to starboard'), rr_wait: t('The yacht waits'), rr_red: t('Red buoys'), rr_green: t('Green buoys'), "
          "rr_short: t('Ships in sight of each other'), rr_w1: t('I am turning to starboard'), rr_w2: t('I am turning to port'), rr_w3: t('My engines are going astern'), rr_w4: t('I doubt what you are doing'), rr_long: t('Dot: 1 second. Bar: 4 to 6 seconds.'), "
          "rr_every: t('Ships that cannot see each other'), rr_f1: t('Under engine, moving: every 2 minutes'), rr_f2: t('Under engine, stopped: every 2 minutes'), rr_f3: t('Sailing, fishing or towing: every 2 minutes'), rr_f4: t('At anchor: bell for 5 seconds, every minute'), "
          "rr_noright: t('In fog nobody has right of way')")


def sub1(s, pat, rep):
    s, n = re.subn(pat, lambda m: rep(m), s, count=1, flags=re.S)
    assert n == 1, pat
    return s


if __name__ == '__main__':
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'<!--ROR-->.*?<!--end ROR-->', '', s, flags=re.S)
    s = re.sub(r'(\n    )?/\*ROR\*/.*?/\*end ROR\*/', '', s, flags=re.S)
    s = sub1(s, r'(\{\{an\.is\.lights\}\}.*?)(</svg>)', lambda m: m[1] + '<!--ROR-->' + SVG + '<!--end ROR-->' + m[2])
    s = sub1(s, r'(<style id="sklearn">.*?)(</style>)', lambda m: m[1] + '/*ROR*/' + CSS + '/*end ROR*/' + m[2])
    s = sub1(s, r"(\{ id: 'lights', cls: 'an-lights dark'.*?\)\])(\] \},)", lambda m: m[1] + '/*ROR*/,' + STEPS + '/*end ROR*/' + m[2])
    s = sub1(s, r'(function anLabels\(\)\{.*?)( \};\n\}\n)', lambda m: m[1] + '\n    /*ROR*/' + LABELS + ',/*end ROR*/' + m[2])
    s = sub1(s, r'(const LESSON_N = \{[^}]*?lights: )\d+', lambda m: m[1] + '9')
    open(P, 'w', encoding='utf-8').write(s)
    print('rules of the road steps written')
