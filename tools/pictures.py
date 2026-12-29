"""Small pictures made from the site's own drawings: one per ship, per lesson and per glossary word that points at a part.

    python3 tools/pictures.py          (needs Google Chrome and Pillow; writes pics/ships, pics/lessons and pics/words)

Run it after changing a drawing, then run tools/build.py. The pictures hold no words, so all languages share them.
"""
import io
import json
import pathlib
import re
import shutil
import subprocess
import tempfile

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'design' / 'project' / 'Main.dc.html'
OUT = ROOT / 'pics'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
s = SRC.read_text(encoding='utf-8')
css = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
defs = ''.join(re.search(f'<!--{k}-->.*?<!--end {k}-->', s, re.S).group(0) for k in ('bd', 'pg'))

# The step whose picture tells the lesson best; the others use step 3.
STEP = {'securing': 3, 'weather': 1, 'watch': 5, 'smart': 6, 'energy': 7, 'ocean': 5, 'dive': 3, 'lifeboats': 7, 'enclosed': 5, 'propeller': 4, 'radio': 7, 'fire': 7, 'lights': 2, 'cargo': 3, 'stability': 3, 'hydro': 3, 'damage': 1, 'environment': 5, 'tides': 3, 'motions': 4, 'resist': 2, 'loadline': 2, 'helideck': 3, 'materials': 2, 'sailing': 4, 'mooring': 5, 'shipbuild': 4, 'trawl': 3, 'magnet': 4, 'navigation': 6, 'engine': 5}

js = r"""
const fs=require('fs'),vm=require('vm');const src=fs.readFileSync(process.argv[1],'utf8');
const logic=src.match(/<script[^>]*data-dc-script[^>]*>([\s\S]*?)<\/script>/)[1];
const stub=new Proxy(function(){}, {get:(t,k)=>k===Symbol.toPrimitive?()=>'':stub,apply:()=>stub,construct:()=>stub});
const c={document:stub,history:stub,console,localStorage:{getItem(){return null},setItem(){}},navigator:{language:'en'},location:{hash:'',search:''},setTimeout(){},requestAnimationFrame(){},DCLogic:class{}};
c.window=c;vm.createContext(c);vm.runInContext(logic+';globalThis.K={SHIPS,GLOSS,L:lessonsData()}',c);
process.stdout.write(JSON.stringify({ships:c.K.SHIPS.map(x=>({id:x.id,spots:x.spots,views:x.views||{}})),gloss:c.K.GLOSS.map(g=>({id:g.id,see:g.see||null})),lessons:c.K.L.map(l=>({id:l.id,cls:l.cls,n:l.steps.length}))}))
"""
D = json.loads(subprocess.run(['node', '-e', js, str(SRC)], capture_output=True, text=True, check=True).stdout)


def svg(cond):
    a = s.index('<svg', s.index('<sc-if value="{{' + cond + '}}"'))
    depth = 0
    for m in re.finditer(r'<svg\b|</svg>', s[a:]):
        depth += 1 if m.group(0) == '<svg' else -1
        if not depth:
            return s[a:a + m.end()]


def shoot(cells, w, h, folder, q=78):
    """cells: [(name, html)], each drawn w x h CSS pixels at double size."""
    (OUT / folder).mkdir(parents=True, exist_ok=True)
    cols, size = 5, 0
    for at in range(0, len(cells), 25):
        part = cells[at:at + 25]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            (tmp / 'p.html').write_text('<!DOCTYPE html><meta charset="utf-8">' + css + '<style>body{margin:0;background:#fff}.c{position:absolute;overflow:hidden;width:' + f'{w}px;height:{h}px' + '}.c text,.c svg[data-flag]{display:none}</style>' + defs
                                        + ''.join(f'<div class="c" style="left:{(i % cols) * w}px;top:{(i // cols) * h}px">{re.sub(r"{{[^}]*}}", "", x)}</div>' for i, (_, x) in enumerate(part)), encoding='utf-8')
            subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=2', f'--user-data-dir={tmp}/c', f'--window-size={cols * w},{5 * h}',
                            '--virtual-time-budget=12000', f'--screenshot={tmp}/p.png', f'file://{tmp}/p.html'], capture_output=True, check=True)
            im = Image.open(io.BytesIO((tmp / 'p.png').read_bytes())).convert('RGB')
        for i, (name, _) in enumerate(part):
            x, y = (i % cols) * w * 2, (i // cols) * h * 2
            f = OUT / folder / (name + '.webp')
            im.crop((x, y, x + w * 2, y + h * 2)).save(f, 'WEBP', quality=q, method=6)
            size += f.stat().st_size
    print(f'{folder}: {len(cells)} pictures, {size // 1024} kB')


if __name__ == '__main__':
    if OUT.exists():
        shutil.rmtree(OUT)
    shoot([(x['id'], svg('is.' + x['id'])) for x in D['ships']], 240, 82, 'ships')
    les = []
    for x in D['lessons']:
        k = min(STEP.get(x['id'], 3), x['n'])
        cls = 'an ' + x['cls'] + ''.join(f' r{j}' for j in range(1, k + 1)) + f' c{k}'
        les.append((x['id'], svg('an.is.' + x['id']).replace('{{an.cls}}', cls)))
    shoot(les, 240, 106, 'lessons')
    ships = {x['id']: x for x in D['ships']}
    words = []
    for g in D['gloss']:
        if not g['see']:
            continue
        ship, view, n = g['see']
        spots = ships[ship]['spots'] if view == 'side' else ships[ship]['views'][view]
        p = next(z for z in spots if z[0] == n)
        x, y, w, h = p[2:6]
        W = max(w * 1.7, h * 1.5 * 2.5, 190)
        W = min(W, 850)
        H = W / 2.5
        X = min(max(x + w / 2 - W / 2, 0), 1000 - W)
        Y = min(max(y + h / 2 - H / 2, 0), 340 - H)
        k = W / 240
        ring = f'<rect x="{x - 2 * k:.1f}" y="{y - 2 * k:.1f}" width="{w + 4 * k:.1f}" height="{h + 4 * k:.1f}" rx="{5 * k:.1f}" fill="#E07B2A" fill-opacity=".10" stroke="#E07B2A" stroke-width="{2.6 * k:.1f}"></rect>'
        d = svg('is.' + ship + {'side': '', 'top': 'T', 'front': 'F', 'rear': 'R'}[view])
        d = re.sub(r'viewBox="(?:0 0 1000|220 0 560) 340"', f'viewBox="{X:.1f} {Y:.1f} {W:.1f} {H:.1f}"', d, count=1)   # front and rear views have a closer frame
        words.append((g['id'], d[:-6] + ring + '</svg>'))
    shoot(words, 240, 96, 'words')
