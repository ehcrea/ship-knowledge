// node tools/tests/progress.test.mjs: checks the progress store (tools/drawings/study_prog.py) as built into Main.dc.html, on a small
// stand-in for the browser: what is kept, when a lesson is ticked off, two tabs, damaged data, and a browser that refuses to store.
import fs from 'node:fs';
const s = fs.readFileSync(new URL('../../design/project/Main.dc.html', import.meta.url), 'utf8');
const src = s.match(/<script type="text\/x-dc"[^>]*>([\s\S]*?)<\/script>/)[1];
let n = 0, bad = 0;
const is = (name, a, b) => { n++; if (JSON.stringify(a) !== JSON.stringify(b)) { bad++; console.log('FAIL', name, JSON.stringify(a), 'expected', JSON.stringify(b)); } };
const disk = new Map(); let refuse = false, timers = [];
const guard = () => { if (refuse) throw new Error('SecurityError'); };
const localStorage = { getItem: (k) => { guard(); return disk.has(k) ? disk.get(k) : null; }, setItem: (k, v) => { guard(); disk.set(k, String(v)); }, removeItem: (k) => { guard(); disk.delete(k); } };
const stub = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => '' : stub), apply: () => stub });
const open = () => { const win = { addEventListener() {} };
  return new Function('document', 'history', 'localStorage', 'navigator', 'location', 'window', 'setTimeout', 'clearTimeout', 'requestAnimationFrame', 'DCLogic', src
    + ';return { PROG, LESSON_N, LESSON_ORDER, EX_IDS, chkOf, exOf, progWatch, progBar, progCard, progBlock, progNote, exBlock, hsBlock, studyBlock, readHash, hashOf };')(
    stub, stub, localStorage, { language: 'en' }, { hash: '', search: '' }, win, (f) => { timers.push(f); return timers.length; }, (i) => { if (i) timers[i - 1] = null; }, () => 0, class {}); };
const fake = (state) => { const c = { state, setState(f) { const o = typeof f === 'function' ? f(c.state) : f; c.state = Object.assign({}, c.state, o); } }; return c; };
const tick = () => { const q = timers; timers = []; q.forEach((f) => f && f()); };
const A = open(), KEY = 'sk-progress', saved = () => JSON.parse(disk.get(KEY));
is('nothing is stored before anything is done', disk.has(KEY), false); is('no progress line yet', A.progBar().on, false);
// a step counts only after it has stayed on screen
timers = []; let c = fake({ view: 'learn', lesson: 'mooring', lstep: 0 });
A.progWatch(c); is('not at once', disk.has(KEY), false); c.state.lstep = 1; A.progWatch(c); tick(); is('only the step that stayed', saved().s, { mooring: 2 });
c.state = { view: 'home' }; c.setState({ view: 'learn', lesson: 'mooring', lstep: 2 }); A.progWatch(c); c.state = { view: 'home' }; A.progWatch(c); tick(); is('leaving the lesson cancels it', saved().s, { mooring: 2 });
// every lesson: all steps and all right answers tick it off, and nothing less
for (const id of A.LESSON_ORDER) {
  const q = A.chkOf(id); is(id + ' has questions', q.length > 0, true);
  for (let i = 0; i < A.LESSON_N[id]; i++) A.PROG.step(id, i);
  is(id + ' seen is not done', [A.PROG.lesson(id).seen, A.PROG.lesson(id).done], [true, false]);
  c = fake({ view: 'learn', lesson: id, chk: {} });
  q.forEach((x, i) => { const wrong = (x[2] + 1) % x[1].length; A.hsBlock(c, c.state).chk.items[i].opts[wrong].pick(); });
  is(id + ' wrong answers do not count', A.PROG.lesson(id).qn, 0); A.hsBlock(c, c.state).chk.retry();
  q.forEach((x, i) => A.hsBlock(c, c.state).chk.items[i].opts[x[2]].pick());
  is(id + ' done', [A.PROG.lesson(id).done, A.progCard(id).done, A.progNote(id).mark], [true, true, '✓']);
}
is('all lessons done', A.progBlock(fake({}), {}).allDone, true);
// worked examples: right counts, but not after a look at the solution
const nf = (x, d) => x.toFixed(d), typed = (id, i) => A.exOf(id)[i]((d) => d, nf);
for (const id of A.EX_IDS) A.exOf(id).forEach((g, i) => { const k = id + '-' + i, P = typed(id, i), run = (look) => { const c = fake({ view: 'learn', lesson: id, ex: { ['all-' + id]: true } }), it = () => A.exBlock(c, c.state).items[i];
  if (look) { it().toggle(); it().toggle(); } it().onInput({ target: { value: String(+P.ans.toFixed(P.dec)) } }); it().check(); return it(); };
  run(true); is(k + ' after the solution', !!saved().x[k], false); run(false); is(k + ' right', saved().x[k], 1); });
// exams: the mark is kept once, and right answers tick off their examples
A.PROG.clear(); is('cleared', [disk.has(KEY), A.progBar().on], [false, false]);
c = fake({ view: 'study', sTab: 'exam', exam: null }); A.studyBlock(c, c.state).ex.starts[0].pick();
c.state.exam.items = [{ k: 'hydro', i: 0, seed: 0 }, { k: 'cargo', i: 0, seed: 0 }]; c.state.exam.v = [String(typed('hydro', 0).ans), 'x']; c.state.exam.open = [false, false];
const hand = A.studyBlock(c, c.state).ex.handIn; hand(); hand(); is('one exam', saved().e, { n: 1, best: 50, last: 50 }); is('its right answer', saved().x, { 'hydro-0': 1 });
A.PROG.exam(20); is('best and last', saved().e, { n: 2, best: 50, last: 20 });
// two tabs open: neither wipes what the other saved
const B = open(); B.PROG.get(); A.PROG.step('cargo', 0); B.PROG.step('locks', 1); is('two tabs', saved().s, { cargo: 1, locks: 2 });
// damaged or strange data never breaks the page
for (const t of ['', '{', 'null', '7', '[]', '{"s":7,"x":null}', '{"s":{"nope":3,"cargo":"a","locks":-1,"mooring":3},"x":{"<b>":1,"hydro-1":1},"e":{"n":2,"best":900}}']) {
  disk.set(KEY, t); const D = open(); const g = D.PROG.get(); is('damaged ' + t, [Object.keys(g.s).every((k) => k === 'mooring'), Object.keys(g.x).every((k) => k === 'hydro-1'), g.e.best <= 100, typeof D.progBar().on], [true, true, true, 'boolean']); }
// a browser that refuses: progress lasts for the visit, and the page says so
disk.clear(); refuse = true; const R = open(); R.PROG.step('cargo', 0); R.PROG.step('cargo', 1); is('kept for the visit', [R.PROG.lesson('cargo').sn, R.PROG.saved()], [2, false]); R.PROG.clear(); is('and cleared', R.PROG.lesson('cargo').sn, 0); refuse = false;
// addresses
is('address', A.hashOf({ view: 'study', sTab: 'progress' }), '#study/progress');
console.log(n - bad + ' passed, ' + bad + ' failed'); process.exit(bad ? 1 : 0);
