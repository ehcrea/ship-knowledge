// Checks the questions under the lessons: nobody should be able to pick the right answer by its length or its place.
// Run: node tools/tests/questions.test.mjs
import fs from 'node:fs';
import assert from 'node:assert/strict';

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const PAGE = read('../../design/project/Main.dc.html');
const at = PAGE.indexOf('function chkOf(id) {'), code = PAGE.slice(at, PAGE.indexOf('\nfunction physOf', at));
const LESSONS = Object.keys(new Function('return ' + PAGE.match(/const LESSON_N = (\{[^}]*\})/)[1])());
const tsv = (l) => new Map(read(`../i18n/${l}.tsv`).split('\n').filter(Boolean).map((r) => r.split('\t')));
const en = tsv('en'), key = new Map([...en].map(([k, v]) => [v, k]));
let n = 0; const ok = (v, what) => { n++; assert.ok(v, what); };

for (const lang of ['en', 'tr', 'nl', 'de']) {
  const T = tsv(lang), t = (x) => { const v = T.get(key.get(x)); ok(v, `${lang}: "${x}" is translated`); return v; };
  const chkOf = new Function('t', code + '; return chkOf;')(t);
  let all = 0, longest = 0, shortest = 0; const place = [0, 0, 0];
  for (const id of LESSONS) {
    const Q = chkOf(id); ok(Q.length >= 3, id + ': at least three questions');
    for (const [q, opts, right, why] of Q) {
      const what = `${lang}, ${id}: ${q}`; ok(opts.length === 3 && new Set(opts).size === 3 && right >= 0 && right < 3 && why, what);
      const len = opts.map((o) => o.length), others = len.filter((_, i) => i !== right), max = Math.max(...others);
      ok(len[right] <= max * 1.35 + 4, `${what} The right answer stands out: ${len[right]} letters against ${max}`);
      all++; place[right]++; if (len[right] > max) longest++; if (len[right] < Math.min(...others)) shortest++;
    }
  }
  const pc = (x) => Math.round(100 * x / all) + '%';
  console.log(`${lang}: ${all} questions; the right answer is the longest in ${pc(longest)}, the shortest in ${pc(shortest)}; places ${place.join(', ')}`);
  ok(longest / all > 0.18 && longest / all < 0.45 && shortest / all < 0.45, lang + ': length gives nothing away'); ok(Math.min(...place) / all > 0.25, lang + ': all three places are used');
}
console.log(n + ' checks passed');
