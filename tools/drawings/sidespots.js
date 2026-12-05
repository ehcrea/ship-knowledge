// Writes out/side.json: every ship's side-view spots [n, x, y, w, h], its part list, and the parts of its front/rear views.
const fs = require('fs'), path = require('path');
const s = fs.readFileSync(path.join(__dirname, '..', '..', 'design', 'project', 'Main.dc.html'), 'utf8');
const a = s.indexOf('const SPOTS'), b = s.indexOf('SHIPS.forEach((sh) => { if (!sh.views)');
eval(s.slice(a, b).replace(/^const /gm, 'var '));
const out = {};
for (const sh of SHIPS) out[sh.id] = { list: sh.list, side: sh.spots.map((z) => [z[0], z[2], z[3], z[4], z[5]]),
  ends: Object.fromEntries(Object.entries(sh.views || {}).filter(([k]) => k !== 'top').map(([k, v]) => [k, v.map((z) => [z[0], z[5]])])) };
fs.mkdirSync(path.join(__dirname, 'out'), { recursive: true });
fs.writeFileSync(path.join(__dirname, 'out', 'side.json'), JSON.stringify(out));
console.log(Object.keys(out).length, 'ships');
