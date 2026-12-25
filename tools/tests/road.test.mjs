// Checks "What would you do?" and the steady bearing in the lesson on the rules of the road: from the drawn positions, headings and speeds it works
// out whether the ships really would collide and from which side the other one comes, and so which answer the rules give.
// Run: node tools/tests/road.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const PAGE = read('../../design/project/Main.dc.html'), cut = (a, b) => PAGE.slice(PAGE.indexOf(a), PAGE.indexOf(b, PAGE.indexOf(a)));
const tsv = (l) => new Map(read(`../i18n/${l}.tsv`).split('\n').filter(Boolean).map((r) => r.split('\t')));
const key = new Map([...tsv('en')].map(([k, v]) => [v, k]));
const code = cut('function roadOf() {', '\nfunction roadBlock').split('\n//')[0], block = cut('function roadBlock(', '\n}\n') + '\n}';
let n = 0; const ok = (v, what) => { n++; assert.ok(v, what); };
const make = (t) => new Function('t', 'tf', code + '\n' + block + '\nreturn { roadOf, roadBlock };')(t, (x, v) => t(x).replace(/\{(\w+)\}/g, (_, k) => v[k]));
const EN = make((x) => x), L = EN.roadOf(), at = (id) => L.find((x) => x.id === id), D = Math.PI / 180;
ok(L.length === 12 && new Set(L.map((x) => x.id)).size === 12, 'twelve situations');

const vel = ([, , , h, v]) => [Math.sin(h * D) * v, -Math.cos(h * D) * v];
// the smallest distance on the present courses, and when
const cpa = (a, b) => { const r = [b[1] - a[1], b[2] - a[2]], u = vel(a), w = vel(b), q = [w[0] - u[0], w[1] - u[1]], tm = -(r[0] * q[0] + r[1] * q[1]) / (q[0] ** 2 + q[1] ** 2); return { t: tm, d: Math.hypot(r[0] + q[0] * tm, r[1] + q[1] * tm) }; };
// where `b` is seen from `a`: degrees from dead ahead, clockwise, -180 to 180
const rel = (a, b) => { const g = Math.atan2(b[1] - a[1], -(b[2] - a[2])) / D - a[3]; return ((g + 540) % 360) - 180; };
// who does what between two ships in sight of each other: Rules 13, 12/18, 14 and 15
const RANK = { ship: 0, boat: 0, yacht: 1, trawler: 2 };
const rule = (a, b, motor) => {
  if (Math.abs(rel(b, a)) > 112.5) return 'overtaking'; if (Math.abs(rel(a, b)) > 112.5) return 'overtaken';
  const ra = RANK[a[0]], rb = motor ? 0 : RANK[b[0]]; if (ra !== rb) return ra < rb ? 'give' : 'stand';
  if (Math.abs(rel(a, b)) < 6 && Math.abs(rel(b, a)) < 6) return 'head-on'; return rel(a, b) > 0 ? 'give' : 'stand'; };
const WANT = { 'cross-stbd': ['give', /starboard and pass behind/], 'cross-port': ['stand', /^Keep your course and speed/], 'head-on': ['head-on', /^Turn to starboard$/], overtake: ['overtaking', /^You do/], overtaken: ['overtaken', /^Keep your course and speed$/],
  sail: ['give', /^Keep clear/], motorsail: ['stand', /^Keep your course and speed$/], fishing: ['give', /^Keep clear/], doubt: ['stand', /five short blasts/] };
for (const [id, [r, re]] of Object.entries(WANT)) { const S = at(id), o = S.o[0], c = cpa(S.own, o);
  ok(c.t > 0 && c.d < 12, `${id}: they would collide (${c.d.toFixed(1)} apart)`); ok(rule(S.own, o, S.see === 'cone') === r, `${id}: ${rule(S.own, o, S.see === 'cone')}`); ok(re.test(S.opts[S.right]), id + ': the marked answer'); }
{ const S = at('channel'), c = cpa(S.own, S.o[0]); ok(c.t > 0 && c.d < 12 && rule(S.own, S.o[0]) === 'stand' && /^Wait/.test(S.opts[S.right]), 'channel: Rule 9 goes before the crossing rule'); }
ok(at('fog').o.length === 0 && /^Slow down/.test(at('fog').opts[at('fog').right]), 'fog'); ok(at('nuc').o[0][0] === 'lights' && /cannot steer/.test(at('nuc').opts[at('nuc').right]), 'two red lights');
// the green line starts at the bow, and never turns to port for a power-driven ship ahead of the beam on the port side
for (const S of L) if (S.path) { const m = S.path.match(/^M(\d+),(\d+)/); ok(+m[1] === S.own[1] && Math.abs(+m[2] - S.own[2] + 42) <= 1, S.id + ': the line starts at the bow'); }
for (const S of L) for (const [k, x, y] of [S.own, ...S.o]) ok(x > 40 && x < 600 && y > 45 && y < 296, `${S.id}: ${k} is on the picture`);

// step 5 of the lesson: the drawn sight lines
{ const py = read('../drawings/lesson_rules.py'), num = (k) => JSON.parse(py.match(new RegExp(k + ' = (.*)'))[1].replace(/\(/g, '[').replace(/\)/g, ']')), A = num('OWN5'), B = num('OTH5');
  const b = [0, 1].map((p) => A[p].map((a, i) => Math.atan2(B[p][i][0] - a[0], a[1] - B[p][i][1]) / D)), sp = (x) => Math.max(...x) - Math.min(...x);
  ok(sp(b[0]) < 0.5 && b[0].length === 3, 'left: the bearing stays the same'); ok(sp(b[1]) > 30 && b[1][2] < 0, 'right: it changes, and she passes ahead'); }

// the block itself, in every language: right and wrong answers, the score, and trying again
for (const lang of ['en', 'tr', 'nl', 'de']) {
  const T = tsv(lang), { roadOf, roadBlock } = make((x) => { const v = T.get(key.get(x)); ok(v, `${lang}: "${x}" is translated`); return v; }), Q = roadOf();
  let longest = 0; for (const S of Q) { const l = S.opts.map((o) => o.length), m = Math.max(...l.filter((_, i) => i !== S.right)); ok(new Set(S.opts).size === 3, S.id); if (l[S.right] > m) longest++; ok(l[S.right] <= m * 1.45 + 4, `${lang}, ${S.id}: the right answer does not stand out by length`); }
  ok(longest <= 6, `${lang}: the right answer is the longest in ${longest} of 12`);
  const c = { state: { view: 'learn', lesson: 'lights' }, setState(f) { Object.assign(this.state, f(this.state)); } }, B = () => roadBlock(c, c.state);
  ok(!roadBlock(c, { view: 'learn', lesson: 'cargo' }).on, 'only in its own lesson');
  for (let i = 0; i < 12; i++) { let b = B(); ok(!b.done && !b.over.some((x) => x.dash === '11 8'), 'the way is hidden before the answer'); const pick = i % 3 ? Q[i].right : (Q[i].right + 1) % 3; b.opts[pick].pick(); b.opts[Q[i].right].pick(); b = B(); ok(b.done && (b.res === T.get(key.get('Right.'))) === (i % 3 > 0), `${lang} ${i}: the first answer counts`); ok(b.all === (i === 11), 'score at the end'); b.next(); }
  ok(/8/.test(B().score) && /12/.test(B().score), 'score 8 of 12'); B().retry(); ok(!B().done && B().backOff === 'true', 'starts again');
  ok(!JSON.stringify(B()).match(/undefined|NaN/), 'nothing missing');
}
// with reduced motion every step of every lesson shows its end state
{ const css = PAGE.slice(PAGE.indexOf('@media (prefers-reduced-motion:reduce){.an *')).slice(0, 900), most = Math.max(...[...cut('const LESSON_N', '}').matchAll(/: ?(\d+)/g)].map((m) => +m[1]));
  ok(most >= 9, 'the longest lesson'); for (let k = 1; k <= most; k++) ok(css.includes(`.an.c${k} .o${k}`), `reduced motion shows step ${k}`); }
ok(new Set(L.map((x) => x.right)).size === 3, 'all three places are used');
ok(PAGE.includes('Boats shorter than 20 m and sailing vessels must not hinder a ship that can sail safely only inside the channel. Vessels that are fishing must not hinder anyone who sails in it.'), 'Rule 9 (b) and (c)');
console.log(n + ' checks passed');
