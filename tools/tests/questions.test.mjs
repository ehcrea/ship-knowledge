// Checks the questions under the lessons: nobody should be able to pick the right answer by its length or its place.
// Questions that a sum or a direction decides also have their right answer written out here, so that a wrong mark is noticed.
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

// Worked out apart from the page: [lesson, start of the question, right answer].
const FACTS = [
  ['dive', 'She sinks very slowly', 'Pumping some water out of the trim tank'],
  ['dive', 'How strongly does the water press at 200 m', 'With about 20 bar'],
  ['propeller', 'A propeller has a pitch of 5 m', '10%'],
  ['propeller', 'A ship sails into a strong headwind', 'It grows, because she sails more slowly'],
  ['navigation', 'The compass shows 100°', '105°'],
  ['tides', 'The chart shows 8 m', '11 m'],
  ['loadline', 'The water just touches the bottom', '8.40 m'],
  ['environment', 'A ship sails 10% slower', 'About 19%'],
  ['resist', 'A ship doubles her speed', 'About 8 times as much'],
  ['motions', 'Which ship rolls back and forth most quickly', 'One with a large GM'],
  ['motions', 'A ship sails into the waves', 'More often'],
  ['damage', 'The same hold floods twice', 'When the hold is empty'],
  ['ocean', 'Two layers of water are equally salty', 'The colder one'],
  ['hogsag', 'A wave crest is under the middle', 'Hogging: the middle up'],
  ['cargo', 'Too much cargo in the middle', 'Sagging'],
  ['lights', 'At night you see only another ship', 'Her port side'],
  ['lights', 'You hear one short blast', 'Turning to starboard'],
  ['stability', 'A wide tank is half full', 'A wall that splits its breadth in two'],
  ['stability', 'The wind heels a ship slowly', 'She first swings well past 12°'],
  ['stability', 'Where on the GZ curve', 'Where it falls back to zero'],
  ['stability', 'G lies just above M', 'Fill a low tank on the starboard side'],
  ['mooring', 'Lines are being pulled tight', 'All of it, wherever you stand'],
];
{
  const chkOf = new Function('t', code + '; return chkOf;')((x) => x);
  for (const [id, start, answer] of FACTS) {
    const Q = chkOf(id).filter((q) => q[0].startsWith(start)); ok(Q.length === 1, `${id}: one question starts with "${start}"`);
    assert.equal(Q[0][1][Q[0][2]], answer, `${id}: ${start}`); n++;
  }
}
console.log(n + ' checks passed');
