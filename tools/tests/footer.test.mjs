// node tools/tests/footer.test.mjs: every icon link in the footer has a name, a round border and a size, and the script that writes the page styles
// (tools/drawings/home.py) knows those rules, so that running it again cannot remove them.
import fs from 'node:fs';
const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8'), s = read('../../design/project/Main.dc.html'), py = read('../drawings/home.py');
let n = 0, bad = 0; const ok = (name, c) => { n++; if (!c) { bad++; console.log('FAIL', name); } };
const at = s.indexOf('<footer class="sk-foot">'), foot = s.slice(at, s.indexOf('</footer>', at));
const icons = [...foot.matchAll(/<a\b[^>]*class="(kn|ic)"[^>]*>/g)];
ok('two sister sites and three social links', icons.filter((m) => m[1] === 'kn').length === 2 && icons.filter((m) => m[1] === 'ic').length === 3);
for (const [a] of icons) ok('name for screen readers ' + a, /aria-label="[^"]+"/.test(a) && /title="[^"]+"/.test(a));
for (const [where, css] of [['page', s], ['home.py', py]]) {
  const i = css.indexOf('.sk-foot nav a.ic,.sk-foot a.kn{'), rule = i < 0 ? '' : css.slice(i, css.indexOf('}', i));
  for (const q of ['width:44px', 'height:44px', 'padding:0;', 'border:1px solid', 'border-radius:999px']) ok(`${where}: icons have ${q}`, rule.includes(q));
  ok(`${where}: space between the sister sites`, css.includes('.sk-foot .sk-kn{display:flex;gap:8px}'));
  ok(`${where}: hover`, css.includes('.sk-foot a.kn:hover{'));
}
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
