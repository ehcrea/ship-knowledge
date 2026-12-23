"""Progress tracking, read by study.py: which lessons, questions and worked examples are done, and the exam marks.

Everything stays on the visitor's own device, in localStorage under 'sk-progress'. Nothing is sent anywhere.
What is kept: s = steps of a lesson that were on screen for a moment, c = questions answered right (both as bit masks per lesson),
x = worked examples answered right before their solution was opened ('lesson-number', so add new examples at the end of a
lesson's list), e = exams handed in, the best and the last mark in per cent.
A lesson is ticked off when every step has been seen and every question answered right; worked examples count apart.
"""

PROG_CODE = r"""
// ---------------- progress: what the visitor has done, kept on this device only
const PROG = (() => {
  const KEY = 'sk-progress', EMPTY = () => ({ v: 1, s: {}, c: {}, x: {}, e: { n: 0, best: 0, last: 0 } });
  let mem = null, ok = true;
  // read only what has the right shape, so a damaged or older entry can never break the page
  const clean = (o) => { const r = EMPTY(); if (!o || typeof o !== 'object') return r;
    for (const k of ['s', 'c']) for (const [id, m] of Object.entries(o[k] || {})) if (LESSON_N[id] && Number.isInteger(m) && m > 0 && m < 4096) r[k][id] = m;
    for (const id of Object.keys(o.x || {})) if (/^[a-z]+-\d+$/.test(id) && LESSON_N[id.split('-')[0]]) r.x[id] = 1;
    const e = o.e || {}, pc = (x) => (Number.isFinite(x) ? Math.max(0, Math.min(100, Math.round(x))) : 0); if (Number.isInteger(e.n) && e.n > 0) r.e = { n: e.n, best: pc(e.best), last: pc(e.last) };
    return r; };
  const load = () => { try { const t = localStorage.getItem(KEY); ok = true; return clean(t ? JSON.parse(t) : null); } catch (err) { if (!(err instanceof SyntaxError)) ok = false; return ok ? EMPTY() : mem || EMPTY(); } };
  const get = () => mem || (mem = load());
  // another tab may have saved in between: read again, change, write. f returns false when there is nothing new
  const put = (f) => { const d = load(); if (f(d) === false) { mem = d; return false; } mem = d; try { localStorage.setItem(KEY, JSON.stringify(d)); ok = true; } catch (err) { ok = false; } return true; };
  const bit = (k, id, n) => put((d) => { const m = d[k][id] || 0; if (m & (1 << n)) return false; d[k][id] = m | (1 << n); });
  const count = (m) => { let n = 0; for (; m; m &= m - 1) n++; return n; }, within = (m, n) => (m || 0) & ((1 << n) - 1);
  try { window.addEventListener('storage', (e) => { if (e.key === KEY || e.key === null) { mem = null; if (window.__skInst) window.__skInst.setState((p) => ({ prog: (p.prog || 0) + 1 })); } }); } catch (err) {}
  return { get, saved: () => { get(); return ok; }, clean,
    step: (id, n) => bit('s', id, n), right: (id, n) => bit('c', id, n),
    example: (k) => put((d) => { if (d.x[k]) return false; d.x[k] = 1; }),
    exam: (pct) => put((d) => { d.e = { n: d.e.n + 1, best: Math.max(d.e.best, pct), last: pct }; }),
    clear: () => { mem = EMPTY(); try { localStorage.removeItem(KEY); } catch (err) { ok = false; } },
    // one lesson: steps seen, questions right, examples right, and whether it is ticked off
    lesson: (id) => { const d = get(), n = LESSON_N[id] || 0, q = chkOf(id).length, x = EX_IDS.includes(id) ? exOf(id).length : 0, sn = count(within(d.s[id], n)), qn = count(within(d.c[id], q));
      let xn = 0; for (let i = 0; i < x; i++) if (d.x[id + '-' + i]) xn++;
      return { n, q, x, sn, qn, xn, seen: sn === n, done: n > 0 && sn === n && qn === q, any: sn + qn + xn > 0 }; } };
})();
// a step counts once it has been on screen for a second and a half, so clicking quickly past does not tick it off
let progTimer = 0, progAt = '';
function progWatch(comp) {
  const st = comp.state, at = st.view === 'learn' ? st.lesson + '/' + st.lstep : '';
  if (at === progAt) return;
  progAt = at; clearTimeout(progTimer); if (!at) return;
  const id = st.lesson, n = st.lstep;
  progTimer = setTimeout(() => { if (progAt === at && PROG.step(id, n)) comp.setState((p) => ({ prog: (p.prog || 0) + 1 })); }, 1500);
}
function progCard(id) {
  const P = PROG.lesson(id);
  if (P.done) return { done: true, info: t('Done') };
  if (!P.any) return { done: false, info: tf('{n} steps', { n: P.n }) };
  return { done: false, info: tf('{a} of {n} steps', { a: P.sn, n: P.n }) + (P.q ? ' · ' + tf('{a} of {n} questions', { a: P.qn, n: P.q }) : '') };
}
function progTotals() {
  const r = { l: 0, ln: 0, q: 0, qn: 0, x: 0, xn: 0, any: false };
  for (const id of LESSON_ORDER) { const P = PROG.lesson(id); r.ln++; if (P.done) r.l++; r.q += P.qn; r.qn += P.q; r.x += P.xn; r.xn += P.x; r.any = r.any || P.any; }
  r.e = PROG.get().e; r.any = r.any || r.e.n > 0;
  return r;
}
// under the questions of a lesson: what is still missing for the tick
function progNote(id) {
  const P = PROG.lesson(id), more = t('My progress');
  if (!P.any) return { on: false };
  return P.done ? { on: true, mark: '✓', more, x: t('This lesson is ticked off.') }
    : { on: true, mark: '', more, x: P.seen ? t('Every step seen. Answer all the questions right to tick off this lesson.') : tf('To tick off this lesson, look at every step ({a} of {n} so far) and answer all the questions right.', { a: P.sn, n: P.n }) };
}
// the line above the lesson gallery
function progBar() {
  const T = progTotals();
  return { on: T.any, label: tf('{a} of {n} lessons done', { a: T.l, n: T.ln }), more: t('My progress'), bar: 'width:' + (100 * T.l / T.ln).toFixed(1) + '%' };
}
// the "My progress" page in the Study tab
function progBlock(comp, s) {
  const T = progTotals(), LS = lessonsData(), by = (id) => LS.find((x) => x.id === id), all = LESSON_ORDER.map((id) => ({ id, P: PROG.lesson(id) }));
  const nxt = all.find((x) => x.P.any && !x.P.done) || all.find((x) => !x.P.any), w = (a, n) => 'height:100%;border-radius:4px;background:#2E7D4F;width:' + (n ? 100 * a / n : 0).toFixed(1) + '%';
  return { h: t('My progress'), intro: t('A lesson is ticked off when you have seen every step and answered every question right. A worked example counts when you get it right before you open its solution.'),
    totals: [[t('Lessons done'), T.l, T.ln], [t('Questions right'), T.q, T.qn], [t('Worked examples right'), T.x, T.xn]].map(([k, a, n]) => ({ k, v: tf('{a} of {n}', { a, n }), bar: w(a, n) })),
    examK: t('Exams'), examV: T.e.n ? tf('Best mark {b}%, last mark {l}%', { b: T.e.best, l: T.e.last }) : t('None handed in yet'), examN: T.e.n ? (T.e.n === 1 ? t('1 exam handed in') : tf('{n} exams handed in', { n: T.e.n })) : t('Try exam mode'),
    hasNext: !!nxt, nextLabel: nxt && nxt.P.any ? t('Go on with') : T.any ? t('Next for you') : t('Start here'), next: nxt ? { href: '#learn/' + nxt.id, name: by(nxt.id).title, pic: picOf('lessons', nxt.id) } : { href: '#learn', name: '', pic: '' },
    allDone: !nxt, allDoneText: t('You have ticked off every lesson. Well done!'),
    groups: LESSON_TOPICS.map(([, ids], n) => ({ name: topicName(n), items: ids.map((id) => { const P = PROG.lesson(id), c = progCard(id);
      return { name: by(id).title, href: '#learn/' + id, mark: P.done ? '✓' : P.any ? '◐' : '○', style: 'flex:none;width:22px;text-align:center;font-weight:800;color:' + (P.done ? '#2E7D4F' : P.any ? '#B8441A' : '#8E9CA5'),
        info: P.any ? c.info + (P.x ? ' · ' + tf('{a} of {n} examples', { a: P.xn, n: P.x }) : '') : t('Not started') }; }) })),
    where: PROG.saved() ? t('Your progress is kept only in this browser, on this device. It is never sent anywhere, and nobody else can see it unless they use this browser. Clearing the browser data removes it too.') : t('This browser does not let the site keep anything, so your progress is lost when you close the page.'),
    canClear: T.any && !s.progAsk, clearLabel: t('Clear my progress'), clear: () => comp.setState({ progAsk: true }),
    asking: T.any && !!s.progAsk, askText: t('Clear all ticks, answers and exam marks on this device? This cannot be undone.'), yes: t('Yes, clear it'), no: t('Keep it'),
    doClear: () => { PROG.clear(); comp.setState((p) => ({ progAsk: false, chk: {}, ex: {}, prog: (p.prog || 0) + 1 })); }, dontClear: () => comp.setState({ progAsk: false }) };
}
"""

BTN = 'min-height: 44px; padding: 0 18px; border-radius: 999px; font: inherit; font-weight: 700; '
PROG_TPL = """<sc-if value="{{st.isProg}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{st.pg.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{st.pg.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{st.pg.intro}}</p>
</div>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px">
<sc-for list="{{st.pg.totals}}" as="tt" hint-placeholder-count="3">
<div style="background: #F3F0E8; border-radius: 12px; padding: 12px 16px; display: flex; flex-direction: column; gap: 4px"><span style="font-size: 14px; color: #33444F">{{tt.k}}</span><strong style="font-family: Archivo, sans-serif; font-size: 22px; color: #0B2233">{{tt.v}}</strong><span aria-hidden="true" style="height: 8px; border-radius: 4px; background: #DDD6C6; overflow: hidden; margin-top: auto"><span style="display: block; {{tt.bar}}"></span></span></div>
</sc-for>
<a href="#study/exam" style="background: #F3F0E8; border-radius: 12px; padding: 12px 16px; display: flex; flex-direction: column; gap: 4px; color: #0B2233; text-decoration: none"><span style="font-size: 14px; color: #33444F">{{st.pg.examK}}</span><strong style="font-size: 16px; line-height: 1.3">{{st.pg.examV}}</strong><span style="font-size: 14px; color: #A63C14; font-weight: 700; margin-top: auto">{{st.pg.examN}} →</span></a>
</div>
<sc-if value="{{st.pg.hasNext}}" hint-placeholder-val="{{ true }}">
<a class="sk-next" href="{{st.pg.next.href}}"><img src="{{st.pg.next.pic}}" alt="" width="480" height="212"><span><small>{{st.pg.nextLabel}}</small><strong>{{st.pg.next.name}}</strong></span><span aria-hidden="true">→</span></a>
</sc-if>
<sc-if value="{{st.pg.allDone}}" hint-placeholder-val="{{ false }}"><p style="margin: 0; font-weight: 700; color: #2E7D4F">{{st.pg.allDoneText}}</p></sc-if>
<sc-for list="{{st.pg.groups}}" as="pgr" hint-placeholder-count="5">
<div style="display: flex; flex-direction: column">
<h3 style="margin: 0 0 4px; font-family: Archivo, sans-serif; font-weight: 800; font-size: 18px; color: #0B2233">{{pgr.name}}</h3>
<ul style="list-style: none; margin: 0; padding: 0">
<sc-for list="{{pgr.items}}" as="pi" hint-placeholder-count="4">
<li style="border-top: 1px solid #ECE6D8"><a href="{{pi.href}}" style="display: flex; align-items: center; gap: 10px; min-height: 44px; padding: 4px 0; box-sizing: border-box; color: #0B2233; text-decoration: none"><span aria-hidden="true" style="{{pi.style}}">{{pi.mark}}</span><span style="display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0 16px; flex: 1 1 auto; min-width: 0"><span style="font-weight: 600">{{pi.name}}</span><span style="font-size: 14px; color: #4A5A66">{{pi.info}}</span></span></a></li>
</sc-for>
</ul>
</div>
</sc-for>
<div style="display: flex; flex-direction: column; gap: 10px; align-items: flex-start; border-top: 1px solid #ECE6D8; padding-top: 14px">
<p style="margin: 0; font-size: 14px; color: #33444F; max-width: 760px">{{st.pg.where}}</p>
<sc-if value="{{st.pg.canClear}}" hint-placeholder-val="{{ false }}"><button onClick="{{st.pg.clear}}" style=\"""" + BTN + """border: 1px solid #B3261E; background: #FFFDF8; color: #B3261E">{{st.pg.clearLabel}}</button></sc-if>
<sc-if value="{{st.pg.asking}}" hint-placeholder-val="{{ false }}">
<div role="alert" style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px; background: #FBE9E7; border-radius: 12px; padding: 12px 16px"><span style="font-weight: 600; color: #0B2233; flex: 1 1 260px">{{st.pg.askText}}</span>
<button onClick="{{st.pg.doClear}}" style=\"""" + BTN + """border: 1px solid #B3261E; background: #B3261E; color: #FFFFFF">{{st.pg.yes}}</button><button onClick="{{st.pg.dontClear}}" style=\"""" + BTN + """border: 1px solid #0B2233; background: #FFFDF8; color: #0B2233">{{st.pg.no}}</button></div>
</sc-if>
</div>
</section>
</sc-if>
"""
